"""Keep every prediction with its date, then grade it once Alvin rates the title.
score.py calls log(). Run  python3 predlog.py  to grade (step 5 of the runbook)."""
import csv, os, re, statistics as st, unicodedata
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/predictions.csv")
COLS = ["logged", "method", "list", "title", "pred", "low", "high", "chance_8plus", "public_part", "taste_part", "tier", "group"]
METHOD = "v5"      # change this when the scoring method changes, so methods can be compared
nz = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
def read():
    if not os.path.exists(F): return []
    with open(F, encoding="utf-8") as f: return list(csv.DictReader(f))
def write(rows):
    with open(F, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
UPDATES = os.path.join(os.path.dirname(F), "updates.json")      # the days on which new ratings came in
def note_update(day):
    import hashlib, json
    h = hashlib.sha256(open(os.path.join(os.path.dirname(F), "alvin-all-rankings.csv"), "rb").read()).hexdigest()[:16]; u = json.load(open(UPDATES)) if os.path.exists(UPDATES) else []
    if not u or u[-1]["ratings"] != h: json.dump(u + [dict(day=day, ratings=h)], open(UPDATES, "w"), indent=1)
def log(full, day):
    note_update(day)
    rows = [r for r in read() if not (r["logged"] == day and r["method"] == METHOD)]      # a second run on the same day replaces the first
    for k, v in full.items():
        for r in v:
            rows.append(dict(logged=day, method=METHOD, list=k, title=r["t"], group=r["group"], **(dict(pred=r["score"], tier=r["tier"]) if k == "travel" else
                dict(pred=r["exact"], low=r["lo"], high=r["hi"], chance_8plus=r["p8"], public_part=r["q"], taste_part=r["fit"]))))
    write(rows)
def grade():
    import ratings
    R, tiers = ratings.load(); now = {}
    for lst, c in dict(switch="games", ios="games", other="games", movies="movies", tv="tv", board="board", bga="board").items():
        now[lst] = {nz(t): v for t, v in R[c].items()}
    city = {nz(c): t for t, cs in tiers.items() for c in cs}
    last = {}
    for r in read(): last[(r["method"], r["list"], nz(r["title"]))] = r    # titles leave the lists once rated, so the last entry is always from before the rating
    out = {}
    for (m, l, t), r in last.items():
        if l == "ios" and (m, "switch", t) in last and last[(m, "switch", t)]["logged"] >= r["logged"]: continue      # on both lists with one score, so it counts once
        if l == "travel":
            hit = next((city[nz(x)] for x in [r["title"]] + re.split(r"\s*(?:&|\(|\)|,)\s*", r["title"]) if nz(x) and nz(x) in city), None)
            if hit: out.setdefault((m, "travel"), []).append((r["tier"], hit, r))
        elif t in now[l]: out.setdefault((m, "titles"), []).append((float(r["pred"]), now[l][t], r))
    if not out: print("nothing to grade yet: he hasn't rated any title that was predicted"); return
    for (m, w), v in sorted(out.items()):
        if w == "travel": print(m, "travel:", len(v), "visited;", sum(a == b for a, b, _ in v), "tiers right;", sum(abs("SABCDF".index(a) - "SABCDF".index(b)) <= 1 for a, b, _ in v), "within one"); continue
        print(m, "titles:", len(v), "| typical miss %.2f" % st.mean(abs(a - b) for a, b, _ in v), "| too high by %.2f" % st.mean(a - b for a, b, _ in v),
              "| inside the range: %d%% (aim: 80%%)" % (100 * st.mean(float(r["low"]) <= b <= float(r["high"]) for _, b, r in v)))
        p8 = [(float(r["chance_8plus"]), b >= 8) for _, b, r in v if r["chance_8plus"]]
        if p8: print("   8+ expected %.1f, got %d" % (sum(p for p, _ in p8) / 100, sum(b for _, b in p8)))
        for g in ("Best bets", "Strong", "Worth a look", "Wildcard", "Below top 50"):
            x = [b for _, b, r in v if r["group"] == g]
            if x: print("   %-13s %d rated, average %.1f" % (g, len(x), st.mean(x)))
if __name__ == "__main__": grade()
