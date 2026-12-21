"""Board game prescreen: train on Alvin's rated games, test it, then score every game on BoardGameGeek he hasn't rated.
Run from pool/:  python3 board_pool.py [YYYY-MM-DD]
Needs pandas, scikit-learn, scipy. Data comes from GitHub, so it works without a browser. Downloads go to pool/cache/ (not committed).
Writes data/model_scores.json (board part) and pool/board_screened.csv."""
import ast, csv, datetime, json, os, sys, urllib.request, warnings
from collections import Counter
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "../data"); CACHE = os.path.join(HERE, "cache"); os.makedirs(CACHE, exist_ok=True)
def get(url, name):
    f = os.path.join(CACHE, name)
    if not os.path.exists(f): urllib.request.urlretrieve(url, f)
    return f
def latest_ranks():
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
    for back in range(45):
        d = (day - datetime.timedelta(back)).isoformat()
        try: return get(f"https://raw.githubusercontent.com/beefsack/bgg-ranking-historicals/master/{d}.csv", f"rank-{d}.csv"), d
        except Exception: continue
    raise SystemExit("no BGG rank file found")
toks = lambda s: ast.literal_eval(s) if isinstance(s, str) else []
rankf, day = latest_ranks()
det = pd.read_csv(get("https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2022/2022-01-25/details.csv", "details.csv"), usecols=["id", "boardgamecategory", "boardgamemechanic"])
r = pd.read_csv(rankf).rename(columns={"ID": "id", "Bayes average": "bayes", "Users rated": "n", "Average": "comm", "Year": "year"})
c = pd.read_csv(os.path.join(DATA, "alvin-all-rankings.csv"), encoding="utf-8-sig"); c.columns = c.columns.str.strip()
b = c[c.category == "Board Games"].copy(); b["id"] = pd.to_numeric(b.source_id, errors="coerce"); b["y"] = b.alvin_rating.astype(float)
m = b[["id", "title", "y", "genres_or_tags"]].merge(r[["id", "bayes", "n", "comm", "year"]], on="id").merge(det, on="id", how="left").reset_index(drop=True)
m["tags"] = [["c:" + t.strip() for t in str(a).split(",") if t.strip() != "nan"] + ["m:" + x for x in toks(k)] for a, k in zip(m.genres_or_tags, m.boardgamemechanic)]
def fit(T):
    num = lambda q: pd.DataFrame({"comm": q.comm, "bayes": q.bayes, "ln": np.log10(q.n), "yr": q.year})
    v = [t for t, k in Counter(t for a in T.tags for t in a).items() if k >= 5]; ix = {t: i for i, t in enumerate(v)}
    mu, sd = num(T).mean(), num(T).std()
    def f(q):
        X = np.zeros((len(q), len(v)))
        for i, a in enumerate(q.tags):
            for t in a:
                if t in ix: X[i, ix[t]] = 1
        return np.hstack([((num(q) - mu) / sd).clip(-3, 3).fillna(0).values * 3, X])
    mdl = Ridge(alpha=30).fit(f(T), T.y); return lambda q: mdl.predict(f(q))
P = np.zeros(len(m))
for s in range(5):
    for tr, te in KFold(5, shuffle=True, random_state=s).split(m): P[te] += fit(m.iloc[tr])(m.iloc[te]) / 5
print(f"trained on {len(m)} rated games, ranks from {day}")
print(f"test: rank correlation {spearmanr(P, m.y)[0]:.2f}, typical miss {np.sqrt(((P - m.y) ** 2).mean()):.2f} (always guessing his average: {m.y.std():.2f})")
for q in (.3, .4, .5):
    cut = np.quantile(P, q); print(f"cutting the bottom {q:.0%} would lose {((P < cut) & (m.y >= 9)).sum()} of his {(m.y >= 9).sum()} 9s and 10s")
p = r[~r.id.isin(b.id)].merge(det, on="id", how="left").reset_index(drop=True)
p["tags"] = [["c:" + x for x in toks(a)] + ["m:" + x for x in toks(k)] for a, k in zip(p.boardgamecategory, p.boardgamemechanic)]
adj = {int(k): v for k, v in json.load(open(os.path.join(HERE, "board_tag_adjust.json"))).items()}   # recent games missing from the details file, read from BGG
p["no_details"] = p.boardgamecategory.isna() & p.boardgamemechanic.isna() & ~p.id.isin(adj)
p["pred"] = fit(m)(p) + [adj.get(i, 0) for i in p.id]
sys.path.insert(0, os.path.join(HERE, "../scripts")); os.chdir(os.path.join(HERE, "../scripts")); import bgg
have = {v[0]: k for k, v in bgg.BGG.items()}; pr = dict(zip(p.id, p.pred))
f = os.path.join(DATA, "model_scores.json"); old = json.load(open(f)) if os.path.exists(f) else {}
old["board"] = {t: round(float(np.clip(pr[i], 1, 9.3)), 2) for i, t in have.items() if i in pr}
json.dump(old, open(f, "w"), ensure_ascii=False, indent=0)
q = p[(p.n >= 1500) & (p.pred >= 7.0)].sort_values("pred", ascending=False)
with open(os.path.join(HERE, "board_screened.csv"), "w", newline="") as o:
    w = csv.writer(o); w.writerow(["bgg_id", "name", "year", "bgg_rank", "prescreen_score", "on_a_list", "missing_details"])
    for a in q.itertuples(): w.writerow([a.id, a.Name, a.year, a.Rank, round(a.pred, 1), "yes" if a.id in have else "", "yes" if a.no_details else ""])
print(f"{len(p)} unrated games -> {(p.n >= 1500).sum()} with 1,500+ raters -> {len(q)} at 7.0+, {(~q.id.isin(have)).sum()} of them not on a list yet (pool/board_screened.csv)")
