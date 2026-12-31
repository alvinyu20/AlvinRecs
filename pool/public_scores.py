"""Add or refresh public scores in data/public.json:  python3 pool/public_scores.py NEW.json [--test]
NEW.json holds what was looked up (pool/README.md says where), and stays OUT of the repo because IMDb numbers can't be republished:
  {"games": {"Title": {"year": 2024, "critic": 88, "steam": [97, 12345, 504230], "imdb": [8.1, 2274]}},
   "movies": {"Title": {"imdb": [8.2, 117004]}}, "tv": {...}, "board": {"Title": {"id": 224517}}}
Only our own standardized numbers are saved: imdb_z, and pop (how many people rated it, for its age). Board scores come from
the newest pool/cache/rank-*.csv, so an id is enough. Titles already in public.json are updated, the rest are left alone."""
import glob, json, math, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = "../data/public.json"
PB = json.load(open(F)); REF, POP = PB["_imdb_ref"], PB["_pop_ref"]
ROWS = json.load(open("../data/all_ranked.json")); IOS = {p["t"] for p in ROWS["ios"] if "home" not in p}      # not the Switch picks that are on iOS too: one game, one score
YEAR = {p["t"]: p["y"] for l in ("switch", "ios", "other", "board", "bga") for p in ROWS[l] if p.get("y")}
CAP, NO_COUNTS = 1.5, -0.3      # no counts at all: the median of the other picks

def imdb_z(c, r, n): mu, sd, k = REF[c]; return round(((n * r + k * mu) / (n + k) - mu) / sd, 2)
def pop(c, t, e, year):
    z = lambda src, n: (math.log10(n) - POP[c][src][0] * math.log(max(1, 2027 - year)) - POP[c][src][1]) / POP[c][src][2]
    v = [z("imdb votes", e["imdb"][1])] if c == "games" and "imdb" in e else []
    if c == "games" and "steam" in e: v.append(z("steam reviews", e["steam"][1]))
    if c == "board" and "bgg" in e: v = [z("bgg ratings", e["bgg"][1])]
    if c == "games" and t in IOS: return round(min(CAP, max([0] + v)), 2)      # few votes elsewhere say nothing about a phone game
    return round(max(-CAP, min(CAP, sum(v) / len(v))), 2) if v else (NO_COUNTS if c == "games" else None)

def convert(new, rank=None):
    out = {}
    for c, titles in new.items():
        for t, raw in titles.items():
            e = {k: raw[k] for k in ("critic", "steam", "id", "bgg") if k in raw}
            if c == "board" and rank is not None and raw.get("id") in rank.index: r = rank.loc[raw["id"]]; e["bgg"] = [round(float(r["Average"]), 2), int(r["Users rated"])]
            if "imdb" in raw: e["imdb_z"] = imdb_z(c, *raw["imdb"][:2])
            y = raw.get("year") or YEAR.get(t)
            if c in POP and y:
                p = pop(c, t, {**raw, **e}, y)
                if p is not None: e["pop"] = p
            out.setdefault(c, {})[t] = e
    return out

if __name__ == "__main__":
    new = json.load(open(sys.argv[1])); import pandas as pd
    f = sorted(glob.glob("cache/rank-*.csv")); out = convert(new, pd.read_csv(f[-1]).set_index("ID") if f else None)
    if "--test" in sys.argv:   # does it give the numbers already in public.json?
        for k in ("imdb_z", "pop"):
            d = [(abs(e[k] - PB[c][t][k]), c, t, e[k], PB[c][t][k]) for c in out for t, e in out[c].items() if k in e and k in PB[c].get(t, {})]
            print(k, len(d), "compared,", sum(x[0] <= .011 for x in d), "match; largest gaps", sorted(d, reverse=True)[:8])
    else:
        for c in out:
            for t, e in out[c].items(): PB[c][t] = {**PB[c].get(t, {}), **e}
        json.dump(PB, open(F, "w"), ensure_ascii=False, indent=0); print("updated", {c: len(v) for c, v in out.items()})
