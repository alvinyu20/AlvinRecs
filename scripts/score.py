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

# The score: public quality + how much his taste moves it. Learned from his ratings and tested on held-out titles (model.py).
import model as _model
M = _model.Model(R)
json.dump(M.report, open("../data/model_report.json", "w"), indent=1)
def predict(item, cat):
    p = M.predict(cat, item["t"], item.get("y"))
    if not p["judged"]: WARN.append(f"needs blind judging (blind/PROMPT.md): {cat} | {item['t']}")
    if not set(p["pub"]) - {"id"}: NOPUB.append(item["t"])
    return p
NOPUB = []

for _c in _model.CATS:
    _n = [t for t in R[_c] if t not in _model.PUB[_c] and not t.startswith("BM: ")]
    if _n: print(f"rated, but not counted until they have a public score (pool/new_scores.py): {_c}", _n)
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
        hits = already_rated(it["t"], cat)
        if any(norm(h) == norm(it["t"]) for h in hits):
            DROPPED.append((key, it["t"], "already rated"))
            continue
        if cat == "board" and it["t"] in BGG_IDS and BGG_IDS[it["t"]] in RATED_BGG:
            DROPPED.append((key, it["t"], "already rated (same BGG game)"))
            continue
        rows.append({**{k: v for k, v in it.items() if k not in ("comps", "comp_extra", "comp_cat", "adj", "fixed")}, **p, "dupe": hits})
    rows.sort(key=lambda r: -r["exact"])
    out[key] = rows
    return rows

games = run(C.GAMES, "games", "games_all")
out["switch"] = [g for g in games if g["plat"] == "switch"]
out["ios"] = [g for g in games if g["plat"] == "ios"]
out["other"] = [g for g in games if g["plat"] == "other"]
import both; out["switch"], out["ios"] = both.add(out["switch"], out["ios"])      # playable on both, so on both lists
del out["games_all"]
run(C.MOVIES, "movies", "movies")
check_seasons()
run(C.TV, "tv", "tv")
run(C.BOARD, "board", "board")
run(C.BGA, "board", "bga")
out["skip"] = dict(
    games=[{"t": s["t"], "why": s["why"], **predict(s, "games")} for s in C.PROBABLY_SKIP_GAMES],
    movies=[{"t": s["t"], "why": s["why"], **predict(s, "movies")} for s in C.PROBABLY_SKIP_MOVIES],
    tv=[{"t": s["t"], "why": s["why"], **predict(s, "tv")} for s in C.PROBABLY_SKIP_TV],
)
# travel: weighted criteria score -> 10-pt scale -> predicted tier
keys = list(C.TRAVEL_WEIGHTS)
W = {k: round(1.1 ** (-i) * (2 if k == "food" else 1), 3) for i, k in enumerate(keys)}  # food doubled per Alvin; Spearman 0.88 on 23 visited cities
def tscore(sub):
    return sum(W[k] * v for k, v in zip(keys, sub)) / sum(W.values())
# Scores come from blind/cities.tsv: judges who didn't know his tiers scored visited and new cities together.
CITY = {l[0]: [float(v) for v in l[1:]] for l in (x.rstrip("\n").split("\t") for x in list(open("../blind/cities.tsv", encoding="utf-8"))[1:])}
VIS = sorted(((tscore(CITY[c]), t) for t, cs in TIERS_CSV.items() for c in cs if c in CITY), reverse=True)
for t, cs in TIERS_CSV.items():
    for c in cs:
        if c not in CITY: WARN.append(f"needs blind judging (blind/PROMPT.md): city | {c}")
CUT, _n = {}, 0
for t in "SABCD":     # each tier gets the same share of scores that he gave it, so S stays as rare as it is on his own list
    _n += sum(x == t for _, x in VIS); CUT[t] = (VIS[_n - 1][0] + VIS[_n][0]) / 2
def tier(s): return next((t for t in "SABCD" if s >= CUT[t]), "F")
def chance_sa(s):     # of the 15 visited cities that score closest, how many did he put in S or A
    near = sorted(VIS, key=lambda v: abs(v[0] - s))[:15]; return sum(t in "SA" for _, t in near)
from scipy.stats import spearmanr
M.report["travel"] = dict(n=len(VIS), match=round(float(spearmanr([s for s, _ in VIS], ["FDCBAS".index(t) for _, t in VIS])[0]), 2), cut={t: round(v, 2) for t, v in CUT.items()})
json.dump(M.report, open("../data/model_report.json", "w"), indent=1)
trav = []
import re as _re
VISITED = {norm(c) for cs in (TIERS_CSV or {}).values() for c in cs for c in _re.split(r"\s*/\s*", c)}
for name, country, lat, lon, sub, months, comp, why in C.TRAVEL:
    parts = [p for p in _re.split(r"\s*(?:&|\(|\)|,)\s*", name) if p]
    if any(norm(p) in VISITED for p in parts + [name]):
        DROPPED.append(("travel", name, "visited"))
        continue
    if name not in CITY:
        WARN.append(f"needs blind judging (blind/PROMPT.md): city | {name}"); continue
    sub = CITY[name]; s = round(tscore(sub), 3)
    trav.append(dict(t=name, country=country, lat=lat, lon=lon, sub=dict(zip(keys, sub)), score=round(s, 2), exact=s, tier=tier(s), sa=chance_sa(s), months=months, comp=comp, why=why))
trav.sort(key=lambda x: -x["exact"])
out["travel"] = trav
out["skip"]["travel"] = [dict(t=n, country=c, score=round(tscore(CITY.get(n, s)), 2), tier=tier(tscore(CITY.get(n, s))), why=w) for n, c, s, w in C.PROBABLY_SKIP_TRAVEL]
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
# Groups instead of exact ranks, relative to the rest of the same top 50 (Alvin's rule: not a fixed top 10):
# Best bets = at least one standard deviation above the list's average, Strong = above average, Worth a look = the rest.
# Uses the score as shown, so titles with the same score are never split.
def group_cuts(rows):
    v = [r.get("pred", r["score"] if "score" in r else 0) for r in rows[:TOP]]; m = statistics.mean(v)
    return m + statistics.pstdev(v), m
import statistics
import datetime, random
TODAY = datetime.date.today(); QUARTER = f"{TODAY.year}Q{(TODAY.month + 2) // 3}"
for k in FULL:
    best, avg = group_cuts(FULL[k])
    for i, r in enumerate(FULL[k]):
        v = r.get("pred", r.get("score")); r["group"] = "Below top 50" if i >= TOP else "Best bets" if v >= best else "Strong" if v >= avg else "Worth a look"
    # 3 random titles from below the top 50. Rating them shows whether the ranking misses things he'd love.
    wild = random.Random(QUARTER + k).sample(FULL[k][TOP:], min(3, len(FULL[k][TOP:])))
    for r in wild: r["group"] = "Wildcard"
    out[k] = out[k][:TOP] + sorted(wild, key=lambda r: -r["exact"])
for k in ("switch", "ios", "other", "movies", "tv", "board", "bga"):
    print(k, [(r["t"], r["pred"]) for r in out[k]])
print([(t["t"], t["score"], t["tier"]) for t in trav])
short = {k: len(FULL[k][:TOP]) for k in ("travel", "switch", "ios", "other", "movies", "tv", "board", "bga") if len(FULL[k]) < TOP}
print("dropped:", DROPPED)
print("NEEDS BACKFILL:" if short else "all categories at 50", short)
# his export once filed a game as a movie, so the site kept recommending it: same title and year, rated under another category
import ratings as _r
_K = {"Video Games": "games", "Movies": "movies", "TV Shows": "tv"}; _L = dict(switch="games", ios="games", other="games", movies="movies", tv="tv")
for _x in _r.rows():
    for _k, _c in _L.items():
        if _K.get(_x["category"], _c) != _c and _x["alvin_rating"]:
            for _p in FULL[_k]:
                if norm(_p["t"]) == norm(_x["title"]) and abs(int(_p.get("y") or 0) - int(_x["year"][:4] or 0)) <= 1: WARN.append(f"rated as {_x['category']}, recommended on {_k}: {_x['title']} ({_x['source_id']}). Same thing? Then add the id to REFILE in ratings.py")
print("warnings:", WARN)
json.dump(dict(dropped=DROPPED, warnings=WARN, short=short), open("../data/last_run.json", "w"), indent=1)
json.dump(out, open("../data/recs.json", "w"), ensure_ascii=False, indent=0)
json.dump(FULL, open("../data/all_ranked.json", "w"), ensure_ascii=False, indent=0)
json.dump(R, open("../data/ratings.json", "w"), ensure_ascii=False)
print("no public score, so quality is assumed average:", NOPUB)
import swept; swept.build(M, R, FULL)
import predlog; predlog.log(FULL, TODAY.isoformat())
for c, r in M.report.items(): print("tested match", c, r["match"], "typical miss", r.get("typical_miss", ""))
