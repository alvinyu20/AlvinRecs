"""Predicted rating = public quality + how much Alvin's taste should move it.

  quality : public scores (data/public.json), pulled toward average when there are few votes, on a common scale.
            Games combine critics, IMDb and Steam. Movies and TV use IMDb. Board games use BoardGameGeek.
  popular : how many people rated it, compared with titles of the same age (`pop` in data/public.json, see pool/README.md). Alvin
            suggested this. It is part of quality, for video games and board games only: in testing it helped there, did nothing
            for TV, and for movies it pointed the other way (he likes widely seen movies less than their scores suggest).
  similar : how far above or below its public score he rated the 5 closest titles he knows (blind/<cat>.tsv).
  taste   : 0-10 match with his stated taste (blind/<cat>.tsv).
The judges who filled in blind/*.tsv never saw his ratings, so testing on his ratings is fair. Nobody who has seen the
ratings may add rows there (see blind/PROMPT.md). The balance is learned from his ratings; nothing is hand-tuned per title.

python3 model.py   -> retests everything on held-out titles and rewrites data/model_report.json"""
import collections, csv, json, os, re, unicodedata
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "../data/"); B = os.path.join(HERE, "../blind/")
CATS = ("games", "movies", "tv", "board")
SRC = {"games": ("critic", "imdb", "steam"), "movies": ("imdb",), "tv": ("imdb",), "board": ("bgg",)}
VOTES = {("steam", "games"): 200, ("bgg", "board"): 300}  # votes at which a score counts half
USE_POP = {"games": True, "movies": False, "tv": False, "board": True}
USE_TASTE = {"games": True, "movies": True, "tv": True, "board": False}   # for board games the taste match added nothing in testing
POOL = {"movies": ("movies", "tv"), "tv": ("movies", "tv")}               # 69 shows are too few alone, so TV and movies share one balance
SHARE = {"critic": 1, "imdb": .8, "steam": .4}                              # for games: in proportion to how well each one matches his ratings (0.41, 0.34, 0.17)
RIDGE, ZCAP, REUSE = 5.0, 2.5, 0.08
PUB = json.load(open(D + "public.json"))
# Old games. Alvin says his high ratings of old games are partly nostalgia, and the data agrees: games from 2007 or earlier sit about
# +0.5 above what their public scores predict, and no later era does. So those ratings aren't used as evidence of taste.
CHILDHOOD = 2007
HALF = {"Skyrim", "Zelda: Skyward Sword", "Skyward Sword"}      # 2011 games he calls "somewhat" nostalgic: half weight as comparisons
# He's unlikely to be interested in games from before 2010, but doesn't want them removed: they lose 1 point per decade before 2010.
# The size is an ASSUMPTION; check it with predlog.py once he rates old games he played recently.
AGE_FROM, AGE_STEP, AGE_MAX = 2010, 0.1, 2.0
# Ports and remasters that keep the old look count from their original year. Full remakes (Riven 2024, Super Mario RPG 2023) count as new.
ORIG_YEAR = {"Okami HD": 2006, "Phoenix Wright: Ace Attorney Trilogy": 2001, "Mass Effect Legendary Edition": 2007, "Batman: Arkham Asylum": 2009, "Day of the Tentacle Remastered": 1993}
def age_cut(c, t, year):
    y = ORIG_YEAR.get(t) or int(year or 0)
    return round(min(AGE_MAX, max(0, AGE_FROM - y) * AGE_STEP), 2) if c == "games" and y else 0.0
def _childhood():
    import ratings
    known = {ratings_nz(t): t for t in ratings.parse()["games"]}; out = set()
    for r in ratings.rows():
        if r["category"] == "Video Games" and (r["year"] or "9999")[:4].isdigit() and int((r["year"] or "9999")[:4]) <= CHILDHOOD:
            n = ratings._alias(r["title"]); out.add(known.get(ratings_nz(n), n))
    return out
def ratings_nz(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
# A full remake he has rated stands in for the old game wherever a judge named the old one as a comparison: same game, but a rating from now
# instead of from childhood (Alvin, December 28, 2026: his rating of the 2026 remake should count).
REMAKE = {"Zelda: Ocarina of Time": "Zelda: Ocarina of Time 2026 remake"}
def _blind(c):
    with open(B + c + ".tsv", encoding="utf-8") as f:
        rows = {l[0]: (float(l[1]), l[2].split("|")) for l in (x.rstrip("\n").split("\t") for x in list(f)[1:]) if len(l) == 3}
    if c == "games": rows = {t: (fit, list(dict.fromkeys(REMAKE.get(x, x) if REMAKE.get(x) != t else x for x in cs))) for t, (fit, cs) in rows.items()}
    return rows
BLIND = {c: _blind(c) for c in CATS}
def ridge(X, y, l=RIDGE):
    A = np.c_[np.ones(len(X)), X]; P = np.eye(A.shape[1]) * l; P[0, 0] = 0
    return np.linalg.solve(A.T @ A + P, A.T @ y)

class Cat:
    def __init__(s, c, ratings):
        s.c = c; s.r = {t: float(v) for t, v in ratings.items() if not (c == "tv" and t.startswith("BM: "))}   # single Black Mirror episodes aren't shows
        s.r = {t: v for t, v in s.r.items() if t in PUB[c]}      # something he rated that wasn't on the site counts once it has a public score (pool/new_scores.py)
        if c == "games": s.r = {t: v for t, v in s.r.items() if t not in _childhood()}
        s.ref = {}
        for src in SRC[c]:
            if src == "imdb": continue      # stored already standardized, see pool/README.md
            v = [s.raw(t, src)[0] for t in s.r if s.raw(t, src)]; s.ref[src] = (np.mean(v), np.std(v))
        s.q = {t: s.quality(t) for t in s.r}
        use = collections.Counter(x for _, cs in BLIND[c].values() for x in cs); cap = REUSE * len(BLIND[c])
        s.w = {t: min(1, cap / n) * (.5 if c == "games" and t in HALF else 1) for t, n in use.items()}      # a title used as a comparison too often counts less each time
        s.p = {t: s.popular(t) for t in s.r}
        # Only a Steam score? It says much less than critics do (match 0.17 against 0.41), so it doesn't get their weight. Quality is then what the full
        # mix usually comes to for a game with that Steam score and popularity, learned from the games he rated that have all three sources.
        if c == "games":
            T = [t for t in s.r if {"critic", "steam", "imdb_z"} <= set(PUB[c].get(t, {}))]; s.est = (0.0, 1.0, 0.0)
            s.est = tuple(np.linalg.lstsq(np.array([[1, s.steam_z(t), s.p[t]] for t in T]), np.array([s.q[t] for t in T]), rcond=None)[0]); s.q = {t: s.quality(t) for t in s.r}
        s.base = ridge(np.array([[s.q[t], s.p[t]] for t in s.r]), np.array(list(s.r.values())), 1)
    def raw(s, t, src):
        e = PUB[s.c].get(t, {})
        if src not in e: return None
        return (e[src] / 10, 1e9) if src == "critic" else (e[src][0] / 10, e[src][1]) if src == "steam" else tuple(e[src][:2])
    def popular(s, t): return PUB[s.c].get(t, {}).get("pop", 0.0) if USE_POP[s.c] else 0.0      # unknown counts as average
    def steam_z(s, t):
        v = s.raw(t, "steam"); mu, sd = s.ref["steam"]; k = VOTES[("steam", "games")]; return float(np.clip(((v[1] * v[0] + k * mu) / (v[1] + k) - mu) / sd, -ZCAP, ZCAP))
    def quality(s, t):
        if s.c == "games" and hasattr(s, "est") and "steam" in PUB[s.c].get(t, {}) and not {"critic", "imdb_z"} & set(PUB[s.c][t]): return float(np.clip(s.est[0] + s.est[1] * s.steam_z(t) + s.est[2] * s.popular(t), -ZCAP, ZCAP))
        z, w = [], []
        for src in SRC[s.c]:
            if src == "imdb":
                e = PUB[s.c].get(t, {})
                if "imdb_z" in e: z.append(e["imdb_z"]); w.append(SHARE["imdb"])
                continue
            v = s.raw(t, src)
            if v:
                mu, sd = s.ref[src]; k = VOTES.get((src, s.c), 0)
                z.append(((v[1] * v[0] + k * mu) / (v[1] + k) - mu) / sd); w.append(SHARE.get(src, 1))
        return float(np.clip(np.average(z, weights=w), -ZCAP, ZCAP)) if z else 0.0
    def similar(s, t, hide=(), base=None):
        if t not in BLIND[s.c]: return 0.0
        b = s.base if base is None else base
        v = [(s.r[x] - b[0] - b[1] * s.q[x] - b[2] * s.p[x], s.w.get(x, 1)) for x in BLIND[s.c][t][1] if x in s.r and x not in hide and x != t]
        return sum(a * w for a, w in v) / (sum(w for _, w in v) + 1)
    def taste(s, t): return (BLIND[s.c][t][0] - 5) / 2 if t in BLIND[s.c] else 0.0
    def x(s, t, hide=(), base=None): return [s.q.get(t, s.quality(t)), s.similar(t, hide, base), s.taste(t) if USE_TASTE[s.c] else 0.0, s.popular(t)]

class Model:
    def __init__(s, R):
        s.k = {c: Cat(c, R[c]) for c in CATS}; s.names = {c: [t for t in s.k[c].r if t in BLIND[c]] for c in CATS}; s.fit = {}; s.res = {}; s.report = {}
        X = {c: np.array([s.k[c].x(t) for t in s.names[c]]) for c in CATS}; Y = {c: np.array([s.k[c].r[t] for t in s.names[c]]) for c in CATS}
        for c in CATS: s.fit[c] = s._fit(c, X, Y)
        for c in CATS: s._test(c, X, Y)
    def _fit(s, c, X, Y):
        ps = POOL.get(c, (c,)); b = ridge(np.vstack([X[p] for p in ps]), np.concatenate([Y[p] - Y[p].mean() for p in ps]))
        return np.r_[Y[c].mean() - X[c].mean(0) @ b[1:], b[1:]]
    def _test(s, c, X, Y, reps=20):
        k, names, y = s.k[c], s.names[c], Y[c]; n = len(y); P = np.zeros(n); P0 = np.zeros(n)
        for seed in range(reps):
            p = np.random.default_rng(seed).permutation(n)
            for i in range(5):
                te = p[i::5]; tr = np.setdiff1d(np.arange(n), te); hide = {names[j] for j in te}
                ok = [t for t in k.r if t not in hide]; b = ridge(np.array([[k.q[t], k.p[t]] for t in ok]), np.array([k.r[t] for t in ok]), 1)
                Xh = np.array([k.x(t, hide, b) for t in names])                 # hidden titles are also removed from everyone's comparisons
                X2, Y2 = {**X, c: Xh[tr]}, {**Y, c: y[tr]}; f = s._fit(c, X2, Y2)
                P[te] += (f[0] + Xh[te] @ f[1:]) / reps; P0[te] += (b[0] + b[1] * Xh[te, 0] + b[2] * Xh[te, 3]) / reps
        r = y - P; s.res[c] = np.sort(r)
        rho = lambda a: float(np.corrcoef(np.argsort(np.argsort(a)), _rank(y))[0, 1])
        top = np.argsort(-P)[:max(10, n // 5)]; p8 = np.array([(p + r >= 7.5).mean() for p in P])
        s.report[c] = dict(n=n, match=round(rho(P), 2), match_public_only=round(rho(P0), 2), typical_miss=round(float(np.sqrt((r ** 2).mean())), 2), guess_miss=round(float(y.std()), 2),
            top_fifth_8plus=round(float((y[top] >= 8).mean()), 2), all_8plus=round(float((y >= 8).mean()), 2), low=round(float(np.quantile(r, .1)), 2), high=round(float(np.quantile(r, .9)), 2),
            yours={src: round(float(np.mean([PUB[c][t][src] if src == "critic" else PUB[c][t][src][0] for t in k.r if src in PUB[c].get(t, {})])), 1) for src in SRC[c] if src != "imdb"},
            balance=dict(zip(("start", "quality", "similar", "taste", "popular"), map(lambda v: round(float(v), 2), s.fit[c]))),
            chance_check=[[round(float(p8[a].mean()), 2), round(float((y[a] >= 8).mean()), 2)] for a in np.array_split(np.argsort(p8), 3)])
    def predict(s, c, t, year=None):
        k, f = s.k[c], s.fit[c]; q, m, ta, po = k.x(t); cut = age_cut(c, t, year); raw = f[0] + f[1] * q + f[2] * m + f[3] * ta + f[4] * po - cut; p = float(np.clip(raw, 1, 10))
        lo, hi = np.quantile(s.res[c], [.1, .9]); start = f[0] + f[1] * q + f[4] * po - cut
        return dict(pred=round(p, 1), exact=round(raw, 3), lo=round(max(1, p + lo), 1), hi=round(min(10, p + hi), 1), p8=round(100 * float((p + s.res[c] >= 7.5).mean())),
            q=round(float(start), 1), fit=round(round(p, 1) - round(float(start), 1), 1), pub=PUB[c].get(t, {}), judged=t in BLIND[c], **({"age": cut} if cut else {}), 
            comps=[dict(t=x, s=int(k.r[x]), cat=c) for x in BLIND[c].get(t, (0, []))[1] if x in k.r])
def _rank(v):
    from scipy.stats import rankdata
    return rankdata(v)
if __name__ == "__main__":
    os.chdir(HERE); import ratings
    m = Model(ratings.load()[0]); json.dump(m.report, open(D + "model_report.json", "w"), indent=1)
    for c, r in m.report.items(): print(c, r)
