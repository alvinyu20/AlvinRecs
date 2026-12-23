"""Prepare and merge blind judging (blind/PROMPT.md).
    python3 blind/inputs.py make FOLDER            FOLDER/<category>/pool.txt and targets.txt for every category with unjudged titles
    python3 blind/inputs.py merge FOLDER           read FOLDER/<category>/out.txt (title, fit, five closest) and append new rows to blind/*.tsv
FOLDER must be outside the repo, so the judge can't come across the ratings. Only titles and years go in it, never scores."""
import csv, json, os, random, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/../scripts"); sys.path.insert(0, ".")
import ratings
from model import ratings_nz as nz
CATS = {"Video Games": ("games", ["switch", "ios", "other"]), "Movies": ("movies", ["movies"]), "TV Shows": ("tv", ["tv"]), "Board Games": ("board", ["board", "bga"])}
R, _ = ratings.load(); base = ratings.parse(); F = json.load(open("../data/all_ranked.json")); mode, D = sys.argv[1], os.path.abspath(sys.argv[2])
assert not D.startswith(os.path.abspath("..")), "use a folder outside the repo"
judged = lambda c: {l.split("\t")[0] for l in open(f"../blind/{c}.tsv")}; label = lambda t, y: f"{t} ({y})" if y else t; rnd = random.Random()
for cat, (c, lists) in CATS.items():
    known = {nz(t): t for t in base[c]}; pool = []
    for r in csv.DictReader(open("../data/alvin-all-rankings.csv", encoding="utf-8-sig")):
        if r["category"] != cat or not r["alvin_rating"] or c == "tv" and r["title"].startswith("Black Mirror: "): continue
        n = ratings._alias(r["title"]); pool.append((r["title"], r["year"][:4], known.get(nz(n), n)))
    cand = {p["t"]: p.get("y") for l in lists for p in F[l]}; done = judged(c)
    if mode == "make":
        # board games he has rated are only judged as a sample, so a missing rated board game is normal
        new = [(t, y, t) for t, y in cand.items() if t not in done] + ([] if c == "board" else [x for x in pool if x[2] not in done])
        if not new: print(c, "nothing to judge"); continue
        old = [(t, y, t) for t, y in cand.items() if t in done]; T = new + rnd.sample(old, min(20, len(old))); rnd.shuffle(T); P = pool[:]; rnd.shuffle(P); os.makedirs(f"{D}/{c}", exist_ok=True)
        open(f"{D}/{c}/pool.txt", "w").write("\n".join(label(a, b) for a, b, _ in P)); open(f"{D}/{c}/targets.txt", "w").write("\n".join(label(a, b) for a, b, _ in T)); print(c, len(new), "new titles,", len(T) - len(new), "repeats to check the judge")
    elif os.path.exists(f"{D}/{c}/out.txt"):
        strip = lambda s: re.sub(r" \(\d{4}\)$", "", s.strip()); names = {strip(a): n for a, _, n in pool}; add = []; same = []
        rows = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in open(f"../blind/{c}.tsv")}
        for l in open(f"{D}/{c}/out.txt"):
            if not l.strip(): continue
            t, fit, near = l.rstrip("\n").split("\t"); t = names.get(strip(t), strip(t)); near = [strip(x) for x in near.split("|")]
            assert len(near) == 5 and all(x in names for x in near), f"{c}: closest titles must be copied from pool.txt: {l}"; assert 0 <= float(fit) <= 10
            if t in rows: same.append(float(fit) - float(rows[t][1])); continue
            add.append((t, float(fit), "|".join(names[x] for x in near)))
        # some judges are more generous than others, which would lift every new title, so new scores are moved back onto the old scale
        shift = sum(same) / len(same) if len(same) >= 10 else 0; left = [abs(x - shift) for x in same]
        open(f"../blind/{c}.tsv", "a").writelines(f"{t}\t{min(10, max(0, round(fit - shift, 1)))}\t{near}\n" for t, fit, near in add)
        print(c, "added", len(add), "rows;", f"this judge scored repeats {shift:+.1f} compared with before (corrected), and after that they differ by {sum(left) / len(left):.1f} on average (under 1 is good)" if same else "no repeats, so generosity can't be corrected")
