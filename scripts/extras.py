"""Two things the page needs beyond the picks: what changed since the last update, and which picks are closest to each title he rated."""
import csv, json, math, os
import predlog
D = os.path.dirname(os.path.abspath(__file__)) + "/../"
TOP, MOVE = 50, 10      # a move of fewer than 10 places is mostly noise, so it isn't shown
LISTS = ("travel", "switch", "ios", "other", "board", "bga", "movies", "tv")
def changes(data, rated):
    """Compares the current top 50 with the last one logged before Alvin's newest ratings came in (or the first log, if there is none), so fixes in between don't clear the New marks.
    Uses data/predictions.csv, which is in rank order, and data/updates.json."""
    snaps = {}
    for r in predlog.read(): snaps.setdefault((r["logged"], r["method"]), {}).setdefault(r["list"], []).append(r["title"])
    keys = sorted(snaps, key=lambda k: (k[0], k[1])); now = keys[-1]; older = [k for k in keys if k[0] < json.load(open(predlog.UPDATES))[-1]["day"]]
    base = older[-1] if older else keys[0]
    out = {"since": base[0]}
    for l in LISTS:
        new, old = snaps[now][l][:TOP], snaps[base].get(l, [])[:TOP]
        assert set(new) == {p["t"] for p in data[l] if p["group"] not in ("Wildcard", "Below top 50")}, f"{l}: the last log differs from recs.json, so run score.py"
        o = {t: i for i, t in enumerate(old)}
        out[l] = dict(new=[t for t in new if t not in o], gone=[t for t in old if t not in new and predlog.nz(t) not in rated[l]],
                      moved={t: o[t] - i for i, t in enumerate(new) if t in o and abs(o[t] - i) >= MOVE}) if base != now else dict(new=[], gone=[], moved={})
    return out
def like(data, R, tiers):
    """For each title he rated: up to 6 picks closest to it, from the blind judges' lists (cities: from the blind scores). Two titles are close when judges name the same neighbours."""
    import model
    vec = lambda cs: {x: 5 - i for i, x in enumerate(cs)}
    def cos(a, b):
        d = sum(v * b.get(k, 0) for k, v in a.items())
        return d / math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values())) if d else 0
    out = {}
    for c, ls in dict(games=("switch", "ios", "other"), movies=("movies",), tv=("tv",), board=("board", "bga")).items():
        B = model.BLIND[c]; P = {}
        for l in ls:
            for p in data[l]:
                if p["t"] in B: P.setdefault(p["t"], (l, vec(B[p["t"]][1])))
        out[c] = {}
        for t in R[c]:
            v = {**(vec(B[t][1]) if t in B else {}), t: 6}
            s = sorted(((cos(v, w), l + "|" + n) for n, (l, w) in P.items()), reverse=True)
            s = [k for x, k in s if x >= .2][:6]
            if s: out[c][t] = s
    with open(D + "blind/cities.tsv", encoding="utf-8") as f:
        C = {l[0]: [float(v) for v in l[1:]] for l in (x.rstrip("\n").split("\t") for x in list(f)[1:])}
    out["travel"] = {t: ["travel|" + n for _, n in sorted((math.dist(C[t], C[p["t"]]), p["t"]) for p in data["travel"])[:6]] for cs in tiers.values() for t in cs if t in C}
    return out
