"""Every game with 90%+ positive reviews and 1,000+ reviews on Steam, scored for Switch, iOS and Other. Alvin asked for this on December 25, 2026, so none is missed.
Works without a browser. Files go to pool/cache/ (not in the repo). Run in this order; each step carries on where it stopped:
    python3 pool/steam_sweep.py pull       Steam's own search, best reviewed first (about 10 minutes)
    python3 pool/steam_sweep.py details    total reviews in all languages, and up to 20 tags per game (about 25 minutes)
    python3 pool/steam_sweep.py nintendo   Nintendo's whole European catalogue (1 minute)
    python3 pool/steam_sweep.py screen     which games still need a blind judge -> pool/cache/to_judge.txt
What follows is by hand: pool/README.md, "Steam sweep"."""
import collections, csv, html, json, math, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + "/../"; C = HERE + "/cache/"; os.makedirs(C, exist_ok=True)
MIN_PCT, MIN_REVIEWS = 90, 1000
MARGIN = 0.75      # a blind judge has never lifted a game more than 0.57 above its tag score (828 games)
load = lambda f, d: json.load(open(C + f)) if os.path.exists(C + f) else d
def get(u, waits=(0, 10, 40, 90)):
    for w in waits:
        time.sleep(w); r = subprocess.run(["curl", "-s", "-g", "-m", "60", u], capture_output=True, text=True).stdout
        if r: return r
    return ""
def pull():
    D = load("steam_all.json", {"next": 0, "g": {}, "last": []})
    while not D.get("done"):
        try: x = json.loads(get(f"https://store.steampowered.com/search/results/?query&start={D['next']}&count=100&sort_by=Reviews_DESC&category1=998&infinite=1&cc=US&l=english&ndl=1"))["results_html"]
        except ValueError: print("Steam stopped answering at", D["next"]); break
        ok = n = 0
        for r in re.split(r'(?=<a href="https://store.steampowered.com/)', x)[1:]:
            n += 1; a = re.search(r'data-ds-appid="(\d+)"', r); t = re.search(r'class="title">(.*?)</span>', r); v = re.search(r"(\d+)% of the ([\d,]+) user reviews", r)
            if a and v and int(v[1]) >= MIN_PCT:
                y = re.search(r"search_released[^>]*>\s*(.*?)\s*</div>", r, re.S); y = re.search(r"\d{4}", y[1]) if y else None
                ok += 1; D["g"][a[1]] = [html.unescape(t[1]), int(y[0]) if y else None, int(v[1]), int(v[2].replace(",", ""))]
        D["next"] += 100; D["last"] = (D["last"] + [ok])[-6:]; D["done"] = n == 0 or D["last"] == [0] * 6
        json.dump(D, open(C + "steam_all.json", "w")); time.sleep(1.1)
    print(len(D["g"]), "games at", MIN_PCT, "%+")
def details():
    """The search counts reviews in English only. In December 2026 no game with under 200 of those had 1,000 in total."""
    G = load("steam_all.json", {})["g"]; F = C + "steam_details.jsonl"; done = {json.loads(l)["id"] for l in open(F)} if os.path.exists(F) else set()
    P = json.load(open(ROOT + "data/public.json"))["games"]; ids = [a for a, v in sorted(G.items(), key=lambda x: -x[1][3]) if v[3] >= 200] + [str(e["steam"][2]) for e in P.values() if "steam" in e]
    ids = [a for a in dict.fromkeys(ids) if a not in done]; print(len(ids), "to look up", flush=True)
    def one(a): r = get(f"https://store.steampowered.com/apphover/{a}?review_score_preference=1&l=english&pagev6=true", (0, 30)); time.sleep(.35); return a, r
    with ThreadPoolExecutor(3) as ex, open(F, "a") as out:
        for a, r in ex.map(one, ids):
            n = re.search(r"\(([\d,]+) reviews?\)", r); rel = re.search(r"Released:\s*([^<]+)", r)
            if n: out.write(json.dumps(dict(id=a, n=int(n[1].replace(",", "")), rel=rel[1].strip() if rel else "", tags=[html.unescape(x) for x in re.findall(r'class="app_tag"[^>]*>\s*(.*?)\s*<', r, re.S)])) + "\n"); out.flush()
def nintendo():
    out, s, n = [], 0, 1
    while s < n:
        d = json.loads(get(f"https://searching.nintendo-europe.com/en/select?q=*&fq=type:GAME&fq=system_names_txt:*Switch*&rows=1000&start={s}&wt=json&sort=fs_id+asc&fl=title,system_names_txt,dates_released_dts,publisher"))["response"]; n = d["numFound"]; out += d["docs"]; s += 1000; time.sleep(1)
    json.dump(out, open(C + "nintendo.json", "w")); print(len(out), "Switch games")
NOT_GAMES = {"Aimlabs", "Aimbeast", "KovaaK's", "Virtual Cottage", "Dungeon Alchemist", "DFHack - Dwarf Fortress Modding Engine", "Google Earth VR", "VPet-Simulator", "Chill with You : Lo-Fi Story", "On-Together: Virtual Co-Working", "The Lab"}
def screen():
    import numpy as np
    os.chdir(ROOT + "scripts"); sys.path[:0] = [".", "../check"]
    import model, ratings; from facts import norm, same
    R = ratings.load()[0]; M = model.Model(R); k = M.k["games"]; P, B, f = model.PUB["games"], model.BLIND["games"], M.fit["games"]
    G = load("steam_all.json", {})["g"]; H = {d["id"]: d for d in map(json.loads, open(C + "steam_details.jsonl"))}; A = json.load(open("../data/all_ranked.json"))
    # what the blind judges would probably say about the taste match, from Steam's tags (agreement 0.76, tested on held-out games)
    J = [t for t in B if "steam" in P.get(t, {}) and str(P[t]["steam"][2]) in H]; cnt = collections.Counter(g for t in J for g in H[str(P[t]["steam"][2])]["tags"]); V = {g: i for i, g in enumerate(g for g, c in cnt.items() if c >= 5)}
    def vec(tags):
        x = np.zeros(len(V))
        for i, g in enumerate(tags):
            if g in V: x[V[g]] = 1 - i * .03
        return x
    X = np.array([vec(H[str(P[t]["steam"][2])]["tags"]) for t in J]); y = np.array([B[t][0] for t in J]); m = X.mean(0); b = np.linalg.solve((X - m).T @ (X - m) + 10 * np.eye(len(V)), (X - m).T @ (y - y.mean()))
    seen = {str(P[t]["steam"][2]) for t in list(R["games"]) + [p["t"] for l in ("switch", "ios", "other") for p in A[l]] if "steam" in P.get(t, {})}
    names = {norm(t) for t in list(R["games"]) + [p["t"] for l in ("switch", "ios", "other") for p in A[l]]} | {norm(r["title"]) for r in csv.DictReader(open("../data/alvin-all-rankings.csv", encoding="utf-8-sig")) if r["category"] == "Video Games"}
    logged = {r["steam_id"]: r for r in csv.DictReader(open(HERE + "/steam_scored.csv", encoding="utf-8"))} if os.path.exists(HERE + "/steam_scored.csv") else {}
    N = collections.defaultdict(list)
    for g in load("nintendo.json", []): N[norm(g["title"]).split(" ")[0]].append(g)
    a, bb, _ = model.PUB["_pop_ref"]["games"]["steam reviews"]; sd = model.PUB["_pop_ref"]["games"]["steam reviews"][2]; bar = {l: A[l][49]["exact"] for l in ("switch", "ios", "other")}; out = []
    for i, d in H.items():
        if i not in G or d["n"] < MIN_REVIEWS or i in seen: continue
        t, yr, pct, _ = G[i]; tags = d["tags"]; n0 = norm(t); yr = int((re.findall(r"\d{4}", d["rel"]) or [yr or 2024])[0])
        if n0 and n0 in names or t in NOT_GAMES or "VR" in tags[:4] or re.search(r"\b(demo|prologue|playtest|soundtrack)\b", t, re.I): continue
        if "Hentai" in tags[:8] or "Sexual Content" in tags[:6] and {"Dating Sim", "Visual Novel", "NSFW", "Hentai"} & set(tags[:12]): continue
        sw = [g for g in N[n0.split(" ")[0]] if n0 and same(g["title"], t)]
        pop = max(-1.5, min(1.5, (math.log10(d["n"]) - a * math.log(max(1, 2027 - yr)) - bb) / sd)); mu, s = k.ref["steam"]; z = max(-2.5, min(2.5, ((d["n"] * pct / 10 + 200 * mu) / (d["n"] + 200) - mu) / s))
        q = k.est[0] + k.est[1] * z + k.est[2] * pop; fit = B[t][0] if t in B else float(y.mean() + (vec(tags) - m) @ b)
        sc = f[0] + f[1] * q + f[4] * pop + f[3] * (fit - 5) / 2 - model.age_cut("games", t, yr); lst = "switch" if sw else "other"
        out.append((sc, i, t, yr, pct, d["n"], lst, [g["title"] for g in sw[:2]], t in B or i in logged and logged[i]["judged"] == "blind judge", tags))
    out.sort(reverse=True); need = [r for r in out if not r[8] and r[0] >= bar[r[6]] - MARGIN]
    with open(C + "to_judge.txt", "w") as g: g.writelines(f"{r[2]} ({r[3]})\t{', '.join(r[9][:9])}\t\n" for r in need)
    print(len(out), "games scored from Steam numbers and tags;", len(need), "need a blind judge (pool/cache/to_judge.txt)")
    for r in need[:40]: print(f"  {r[0]:.2f} {r[2]} ({r[3]}) {r[4]}% of {r[5]:,} | {r[6]} {r[7] or ''}")
if __name__ == "__main__": {"pull": pull, "details": details, "nintendo": nintendo, "screen": screen}[sys.argv[1]]()
