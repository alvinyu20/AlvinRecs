"""Games the Steam sweep scored that never got a write-up (pool/steam_scored.csv). Alvin couldn't find them on the site or in the CSV (December 30, 2026).
score.py runs this, so they follow his ratings like every other pick. It writes ../data/swept.json, which the site's search and claude-recs.csv read:
  judged : a blind judge looked at them, so they get the real score, exactly like the lists
  rough  : ruled out early, with a guess from Steam's tags only. The site always marks these as rough
They stay off the lists: their Switch and iOS versions were matched by name and not double-checked (pool/README.md, step 2).
    python3 swept.py     on its own, when only the sweep changed"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); F = HERE + "/../data/swept.json"; CSV = HERE + "/../pool/steam_scored.csv"
BELOW, ROUGH = "below the top 50", "screened out: too low to reach the top 50"
nz = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()) or s
def sheet(): return list(csv.DictReader(open(CSV, encoding="utf-8")))
def public(r):
    """The public scores of one row, worked out as in pool/public_scores.py."""
    cwd = os.getcwd(); sys.path.append(HERE + "/../pool"); import public_scores as ps; os.chdir(cwd)
    e = {**({"critic": int(r["critic"])} if r.get("critic") else {}), "steam": [int(r["steam_pct"]), int(r["reviews"]), int(r["steam_id"])]}; p = ps.pop("games", r["title"], e, int(r["year"]))
    return {**e, "pop": round(max(0, p), 2) if r["list"] == "ios" else p}      # few votes elsewhere say nothing about a phone game
def build(M, R, FULL):
    import model
    here = {nz(p["t"]) for k in ("switch", "ios", "other") for p in FULL[k]} | {nz(t) for t in R["games"]}; out = {"judged": [], "rough": []}; P = model.PUB["games"]
    for r in sheet():
        if r["result"] not in (BELOW, ROUGH) or nz(r["title"]) in here: continue
        t, y = r["title"], int(r["year"])
        if r["result"] == ROUGH: out["rough"].append(dict(t=t, y=y, plat=r["list"], pred=round(float(r["score"]), 1), id=int(r["steam_id"]))); continue
        had = P.get(t); P[t] = had or public(r)
        try: p = M.predict("games", t, y)
        finally:
            if had is None: del P[t]
        assert p["judged"], f"no blind row for {t}"
        out["judged"].append(dict(t=t, y=y, plat=r["list"], **p))
    BR = {nz(t): v for t, v in R["board"].items()}      # the app of a board game he has rated: he already knows it, so his own rating says more than a prediction, and it needs no write-up
    for p in out["judged"]:
        if nz(p["t"]) in BR: p["br"] = BR[nz(p["t"])]
        p["up"] = int("br" not in p and p["exact"] >= FULL[p["plat"]][49]["exact"])      # high enough for a top 50, but not checked or written up yet
    for k in out: out[k].sort(key=lambda p: -p.get("exact", p["pred"]))
    with open(F, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, indent=0)
    up = [(p["plat"], p["t"], p["pred"]) for p in out["judged"] if p["up"]]
    print(f"swept games: {len(out['judged'])} scored, {len(out['rough'])} rough.", f"These now reach a top 50, so check the platform and write them up (pool/README.md): {up}" if up else "None reaches a top 50.")
    return out
def compact(names):
    """What the page needs, as short rows. names = his rated games, so a closest game is just its number."""
    d = json.load(open(F, encoding="utf-8")); at = {t: i for i, t in enumerate(names)}
    return {"j": [[p["t"], p["y"], p["plat"], p["pred"], p["lo"], p["hi"], p["p8"], p["q"], p["fit"], p["pub"]["steam"], p["pub"].get("critic", 0), p["pub"].get("pop", 0), p.get("age", 0), [at[c["t"]] for c in p["comps"] if c["t"] in at], p["up"], p.get("br", 0)] for p in d["judged"]],
            "r": [[p["t"], p["y"], p["plat"], p["pred"]] for p in d["rough"]]}
if __name__ == "__main__":
    os.chdir(HERE); import ratings, model
    R = ratings.load()[0]; build(model.Model(R), R, json.load(open("../data/all_ranked.json")))
