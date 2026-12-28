"""Ratings Alvin gives with the Rate button on the site. The server in ../rate-server checks his PIN and keeps them.
    python3 site_ratings.py FILE    FILE is the answer of https://alvinrecs-rate.alvinyu20.workers.dev/ratings, saved as is. It replaces ../data/site_ratings.json
ratings.rows() adds them to his CSV, so everything downstream sees them. They win over the CSV, whose dates only say when it was exported, and over IMDb unless he rated the title there on a later day."""
import json, os, re, sys, unicodedata
D = os.path.dirname(os.path.abspath(__file__)) + "/../data/"; F = D + "site_ratings.json"
CAT = {"games": "Video Games", "movies": "Movies", "tv": "TV Shows", "board": "Board Games", "travel": "Travel"}
LISTS = {"travel": "travel", "switch": "games", "ios": "games", "other": "games", "board": "board", "bga": "board", "movies": "movies", "tv": "tv"}
nz = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
def load(): return json.load(open(F, encoding="utf-8")) if os.path.exists(F) else []
def add(rows):
    """The CSV's rows plus the site's. The page knows some titles by a short name (aliases.py), so both names are compared."""
    from ratings import _alias
    out = list(rows); at = {}
    for i, r in enumerate(out): at[r["category"].lower(), nz(r["title"])] = at[r["category"].lower(), nz(_alias(r["title"]))] = i
    for s in load():
        new = {"updated": s["at"], "rated": s["at"], "alvin_rating": "" if s["rk"] == "travel" else str(s["v"]), "alvin_tier": s["v"] if s["rk"] == "travel" else ""}; i = at.get((CAT[s["rk"]].lower(), nz(s["t"])))
        if i is not None and out[i].get("rated", "") > s["at"]: continue
        if i is not None: out[i] = {**out[i], **new}
        else: out.append({**dict.fromkeys(rows[0], ""), "category": CAT[s["rk"]], "title": s["t"], "year": str(s.get("y") or ""), "source": "Rated on the site", "source_id": str(s.get("bgg") or ""), "rank_within_rating_or_tier": "999", **new})
    return out
def take(path, really=False):
    known = {(rk, p["t"]): p for l, rk in LISTS.items() for p in json.load(open(D + "all_ranked.json", encoding="utf-8"))[l]}
    import bgg, ratings; R, T = ratings.load(); rated = {(k, t) for k, v in R.items() for t in v} | {("travel", t) for v in T.values() for t in v}
    got = json.load(open(path, encoding="utf-8"))["ratings"]; old = {(s["rk"], s["t"]): s for s in load()}; out, bad = [], []
    if not got and old and not really: sys.exit(f"The server has no ratings, but {len(old)} were saved before. Nothing was changed. Ask Alvin; if he removed them all, add --really.")
    for x in got:
        k = (x.get("rk"), x.get("t")); v = x.get("v")
        ok = (v in list("SABCDF") if k[0] == "travel" else type(v) is int and 1 <= v <= 10) and re.fullmatch(r"\d{4}-\d\d-\d\d", str(x.get("at")))
        if not ok or k not in known and k not in old and k not in rated: bad.append(str(x)[:120]); continue      # only titles that are or were on the site
        p = known.get(k) or old.get(k) or {}; out.append({"rk": k[0], "t": k[1], "v": v, "at": x["at"], **({"y": p["y"]} if p.get("y") else {}), **({"bgg": bgg.BGG[k[1]][0]} if k[0] == "board" and k[1] in bgg.BGG else {})})
    out.sort(key=lambda s: (s["at"], s["rk"], s["t"])); now = {(s["rk"], s["t"]) for s in out}
    with open(F, "w", encoding="utf-8") as f: f.write("[\n" + ",\n".join(json.dumps(s, ensure_ascii=False) for s in out) + "\n]\n")
    new = [(s["t"], s["v"]) for s in out if old.get((s["rk"], s["t"]), {}).get("v") != s["v"]]; gone = [s["t"] for k, s in old.items() if k not in now]
    print(f"{len(out)} ratings from the site. New or changed: {new or 'none'}. Taken back: {gone or 'none'}. Ignored: {bad or 'none'}")
if __name__ == "__main__": take(sys.argv[1], "--really" in sys.argv)
