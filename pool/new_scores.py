"""Public scores for things he rated that weren't on the site, so they can count.   python3 pool/new_scores.py     (after scripts/site_ratings.py)
Board games: BoardGameGeek's ranking file, by id. Movies and shows: IMDb can't be read from here, so TMDB's rating stands in, put on IMDb's scale with titles
that have both (checked on every run, and only used if the two agree well enough). Video games from the Steam sweep use its numbers. For any other game there is no source: it lists them, look up the critic score and
Steam's by hand (pool/README.md) and add them with public_scores.py. Until a title has a public score, model.py leaves it out."""
import json, os, sys
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/../scripts"); sys.path[:0] = [".", "../pool"]
import ratings, streaming
API = streaming.API; PB = json.load(open("../data/public.json")); R, _ = ratings.load(); name = ratings._namer(ratings.parse())
new = {c: [] for c in ("games", "movies", "tv", "board")}
for r in ratings.rows():
    c = ratings.CSV_CATS.get(r["category"])
    if c and r["alvin_rating"]:
        t = name(c, r["title"])
        if t not in PB[c] and not t.startswith("BM: ") and t not in [x[0] for x in new[c]]: new[c].append((t, r["source_id"], int(r["year"][:4]) if r["year"][:4].isdigit() else 0))
if not any(new.values()): sys.exit("every rated title has a public score")
def tmdb(k, i):      # votes are few for some titles, so the average is pulled towards 6.8
    d = streaming.get(f"{API}/{'movie' if k == 'movies' else 'tv'}/{i}"); n = d.get("vote_count") or 0
    return ((n * (d.get("vote_average") or 0) + 100 * 6.8) / (n + 100)) if n >= 20 else None
import swept; SW = {swept.nz(r["title"]): r for r in swept.sheet()}
for t, _, y in list(new["games"]):
    r = SW.get(swept.nz(t))
    if r and (not y or abs(y - int(r["year"])) <= 1): PB["games"][t] = swept.public(r); new["games"] = [x for x in new["games"] if x[0] != t]; print("from the Steam sweep:", t, PB["games"][t])
json.dump(PB, open("../data/public.json", "w"), ensure_ascii=False, indent=0)
add = {}; hand = [f"game: {t} ({y or '?'})" for t, _, y in new["games"]]
if new["board"]:
    import subprocess; subprocess.run([sys.executable, "../pool/bgg_names.py"], check=True)
    add["board"] = {t: {"id": int(i), **({"year": y} if y else {})} for t, i, y in new["board"] if i.isdigit()}; hand += [f"board game without an id: {t}" for t, i, _ in new["board"] if not i.isdigit()]
if add:
    json.dump(add, open("/tmp/new_board.json", "w")); subprocess.run([sys.executable, "../pool/public_scores.py", "/tmp/new_board.json"], check=True); PB = json.load(open("../data/public.json"))
S = json.load(open("../data/streaming.json"))
for k in ("movies", "tv"):
    if not new[k]: continue
    both = [(tmdb(k, v["id"]), PB[k][t]["imdb_z"]) for t, v in S[k].items() if "imdb_z" in PB[k].get(t, {})]; both = np.array([b for b in both if b[0]]); fit = np.polyfit(both[:, 0], both[:, 1], 1); m = np.corrcoef(both.T)[0, 1]
    print(f"{k}: TMDB agrees with IMDb at {m:.2f} on {len(both)} titles (1 is perfect)")
    for t, i, y in new[k]:
        f = (streaming.get(f"{API}/find/{i}?external_source=imdb_id").get("movie_results" if k == "movies" else "tv_results") or []) if i else []; v = tmdb(k, f[0]["id"]) if f else None
        if v and m >= .6: PB[k][t] = {"imdb_z": round(float(np.clip(np.polyval(fit, v), -2.5, 2.5)), 2), "from": "tmdb"}; print("  ", t, PB[k][t]["imdb_z"])
        else: hand.append(f"{k}: {t} ({y or '?'}) {i}")
json.dump(PB, open("../data/public.json", "w"), ensure_ascii=False, indent=0)
print("look these up by hand:" if hand else "nothing left to look up", *hand, sep="\n  " if hand else "")
