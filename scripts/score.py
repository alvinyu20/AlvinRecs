import json, math, re, unicodedata
import ratings, candidates as C

R, TIERS_CSV = ratings.load()
import bgg as _bgg
BGG_IDS = {t: v[0] for t, v in _bgg.BGG.items()}
RATED_BGG = ratings.rated_bgg_ids()
WARN = []

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^the ", "", s)
    return re.sub(r"[^a-z0-9]", "", s)

def lookup(name, cat, extra=None):
    c = (extra or {}).get(name, cat)
    if name not in R[c]:
        found = [k for k in R if name in R[k]]
        if len(found) != 1:
            raise KeyError(f"comp '{name}' not found in {c}")
        c = found[0]
    return R[c][name], c

SHRINK = 0.65

def predict(item, cat):
    if "fixed" in item:
        return dict(pred=item["fixed"], lo=item["fixed"]-1, hi=item["fixed"]+1, comps=[])
    cc = item.get("comp_cat", cat)
    comps, tw, s = [], 0, 0
    for name, w in item["comps"]:
        if w <= 0: continue
        try:
            sc, used = lookup(name, cc, item.get("comp_extra"))
        except KeyError:
            WARN.append(f"comp missing (skipped): {item['t']} -> {name}")
            continue
        comps.append(dict(t=name, s=sc, w=w, cat=used))
        tw += w; s += w * sc
    if tw == 0:
        return None
    mean = s / tw
    var = sum(c["w"] * (c["s"] - mean) ** 2 for c in comps) / tw
    base = sum(R[cc].values()) / len(R[cc]) if cc in R else 7
    shrunk = base + SHRINK * (mean - base)
    pred = max(1, min(10, shrunk + item.get("adj", 0)))
    unc = 0.5 + 0.45 * math.sqrt(var) + (0.35 if len(comps) < 3 else 0) + 0.15 * abs(item.get("adj", 0))
    return dict(pred=round(pred, 1), lo=round(max(1, pred - unc), 1), hi=round(min(10, pred + unc), 1), comps=comps)

# Data models tested on Alvin's own ratings (pool/README.md). Blended with the hand-picked comparisons only where the
# test showed they work: board games and movies. For TV and video games they barely beat guessing, so they aren't used.
import os, statistics
MODEL = json.load(open("../data/model_scores.json")) if os.path.exists("../data/model_scores.json") else {}
MODEL_WEIGHT = {"board": 0.5, "bga": 0.35, "movies": 0.3}   # lower on BGA: light games are what the board model predicts worst
def blend(p, key, title):
    w = MODEL_WEIGHT.get(key, 0); m = MODEL.get("movies" if key == "movies" else "board", {}).get(title)
    if not w: return p
    shown = m is not None
    if m is None:   # too obscure or too new for the data model: use its typical score, so these don't get an edge
        m = statistics.median(MODEL["movies" if key == "movies" else "board"].values()) if MODEL else None
        if m is None: return p
    d = w * (m - p["pred"])
    q = lambda x: round(max(1, min(10, x + d)), 1)
    return {**p, "pred": q(p["pred"]), "lo": q(p["lo"]), "hi": q(p["hi"]), **({"model": round(m, 1)} if shown else {})}

def already_rated(title, cat):
    pools = {"games": ["games"], "movies": ["movies"], "tv": ["tv"], "board": ["board"]}[cat]
    n = norm(title)
    hits = []
    for p in pools:
        for k in R[p]:
            nk = norm(k)
            if nk == n or (len(nk) > 5 and (nk in n or n in nk)):
                hits.append(k)
    return hits

out = {}
DROPPED = []
MAX_SEASONS = 3  # Alvin's rule: don't start shows with more than 3 seasons released
def check_seasons():
    import re
    for d in C.TV:
        m = re.search(r"(\d+) (?:seasons?|series)", d["tag"])
        assert m, f"TV pick missing a season count: {d['t']}"
        assert int(m.group(1)) <= MAX_SEASONS, f"{d['t']} has {m.group(1)} seasons"
def run(items, cat, key):
    rows = []
    for it in items:
        p = predict(it, cat)
        if p is None:
            WARN.append(f"dropped (no usable comps): {it['t']}")
            continue
        p = blend(p, key, it["t"])
        hits = already_rated(it["t"], cat)
        if any(norm(h) == norm(it["t"]) for h in hits):
            DROPPED.append((key, it["t"], "already rated"))
            continue
        if cat == "board" and it["t"] in BGG_IDS and BGG_IDS[it["t"]] in RATED_BGG:
            DROPPED.append((key, it["t"], "already rated (same BGG game)"))
            continue
        rows.append({**{k: v for k, v in it.items() if k not in ("comps", "comp_extra", "comp_cat")}, **p, "dupe": hits})
    rows.sort(key=lambda r: (-r["pred"], -(r["hi"] - r["lo"]) * -1))
    out[key] = rows
    return rows

games = run(C.GAMES, "games", "games_all")
out["switch"] = [g for g in games if g["plat"] == "switch"]
out["ios"] = [g for g in games if g["plat"] == "ios"]
out["other"] = [g for g in games if g["plat"] == "other"]
del out["games_all"]
run(C.MOVIES, "movies", "movies")
check_seasons()
run(C.TV, "tv", "tv")
run(C.BOARD, "board", "board")
run(C.BGA, "board", "bga")
out["skip"] = dict(
    games=[{**s, **predict(s, "games")} for s in C.PROBABLY_SKIP_GAMES],
    movies=[{**s, **predict(s, "movies")} for s in C.PROBABLY_SKIP_MOVIES],
    tv=[{**s, **predict(s, "tv")} for s in C.PROBABLY_SKIP_TV],
)
for k in ("games", "movies", "tv"):
    for s in out["skip"][k]:
        s.pop("comp_extra", None)

# travel: weighted criteria score -> 10-pt scale -> predicted tier
keys = list(C.TRAVEL_WEIGHTS)
W = {k: round(1.1 ** (-i) * (2 if k == "food" else 1), 3) for i, k in enumerate(keys)}  # food doubled per Alvin; Spearman 0.88 on 23 visited cities
def tscore(sub):
    return sum(W[k] * v for k, v in zip(keys, sub)) / sum(W.values())
def tier(s):
    return "S" if s >= 7.7 else "A" if s >= 7.0 else "B" if s >= 6.4 else "C" if s >= 5.7 else "D" if s >= 4.5 else "F"
trav = []
import re as _re
VISITED = {norm(c) for cs in (TIERS_CSV or {}).values() for c in cs for c in _re.split(r"\s*/\s*", c)}
for name, country, lat, lon, sub, months, comp, why in C.TRAVEL:
    parts = [p for p in _re.split(r"\s*(?:&|\(|\)|,)\s*", name) if p]
    if any(norm(p) in VISITED for p in parts):
        DROPPED.append(("travel", name, "visited"))
        continue
    s = round(tscore(sub), 2)
    trav.append(dict(t=name, country=country, lat=lat, lon=lon, sub=dict(zip(keys, sub)), score=s, tier=tier(s), months=months, comp=comp, why=why))
trav.sort(key=lambda x: -x["score"])
out["travel"] = trav
out["skip"]["travel"] = [dict(t=n, country=c, score=round(tscore(s), 2), tier=tier(tscore(s)), why=w) for n, c, s, w in C.PROBABLY_SKIP_TRAVEL]
out["weights"] = W

# sanity
problems = []
for k in ("switch", "ios", "other", "movies", "tv", "board", "bga"):
    for r in out[k]:
        if r["dupe"]:
            problems.append((k, r["t"], r["dupe"]))
print("possible dupes:", problems)
TOP = 50
FULL = {k: list(out[k]) for k in ("travel", "switch", "ios", "other", "movies", "tv", "board", "bga")}  # every scored candidate, before the top-50 cut
for k in ("switch", "ios", "other", "movies", "tv", "board", "bga"):
    names = [r["t"] for r in out[k]]
    assert len(names) == len(set(names)), f"duplicate title in {k}"
    print(k, "candidates:", len(out[k]))
    out[k] = out[k][:TOP]
print("travel candidates:", len(out["travel"]))
out["travel"] = out["travel"][:TOP]
trav = out["travel"]
for k in ("switch", "ios", "other", "movies", "tv", "board", "bga"):
    print(k, [(r["t"], r["pred"]) for r in out[k]])
print([(t["t"], t["score"], t["tier"]) for t in trav])
short = {k: len(out[k]) for k in ("travel", "switch", "ios", "other", "movies", "tv", "board", "bga") if len(out[k]) < TOP}
print("dropped:", DROPPED)
print("warnings:", WARN)
print("NEEDS BACKFILL:" if short else "all categories at 50", short)
json.dump(dict(dropped=DROPPED, warnings=WARN, short=short), open("../data/last_run.json", "w"), indent=1)
json.dump(out, open("../data/recs.json", "w"), ensure_ascii=False, indent=0)
json.dump(FULL, open("../data/all_ranked.json", "w"), ensure_ascii=False, indent=0)
json.dump(R, open("../data/ratings.json", "w"), ensure_ascii=False)
