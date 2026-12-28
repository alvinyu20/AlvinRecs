"""Where each movie and show streams in the US, for the filter. It never affects the ranking.   python3 streaming.py   saves ../data/streaming.json (about 5 minutes)
TMDB's watch providers, which are JustWatch's data (credit both). The TMDB token lives in the rating server on Alvin's Cloudflare account, which passes on a few read-only lookups.
Movies are found by title and year, shows by the IMDb id that TVmaze gives. Only subscriptions and free services count, not renting or buying."""
import datetime, json, os, re, subprocess, sys, time, unicodedata, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)) + "/../data/"; F = D + "streaming.json"; API = "https://alvinrecs-rate.alvinyu20.workers.dev/tmdb"
nz = lambda s: re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "and"))
# TMDB id where the title and year don't find it, or find the wrong one: {"movies|Title": id}
FIX = {"movies|Seven": 807, "movies|A Silent Voice": 378064, "movies|Dear Zachary": 15584, "movies|Paradise Lost": 17204, "movies|The King of Kong": 13958, "movies|Taare Zameen Par": 7508, "movies|Laapataa Ladies": 1163194,
       "tv|Cunk on Earth": 79063, "tv|Taste the Nation": 104201}
# live TV bundles and JustWatch's own channels: nobody would pick a film by them
SKIP = {"Philo", "Sling TV", "fuboTV", "YouTube TV", "Spectrum On Demand", "JustWatch TV+", "JustWatch TV Free", "JustWatch TV"}
# the ones the filter offers, in this order. The popup names the others too
MAIN = ["Netflix", "HBO Max", "Hulu", "Prime Video", "Disney+", "Apple TV", "Paramount+", "Peacock", "Crunchyroll", "Criterion", "MUBI", "Kanopy", "Hoopla", "Tubi", "Roku Channel", "Pluto TV", "Plex", "YouTube"]
def attach(data):
    if not os.path.exists(F): return
    S = json.load(open(F)); at = lambda n: (MAIN.index(n) if n in MAIN else 99)
    for k in ("movies", "tv"):
        for p in data[k]:
            x = S[k].get(p["t"])
            if x and x.get("imdb"): p["imdb"] = x["imdb"]
            if x: p.update({"on": sorted(x["on"], key=at)} if x["on"] else {"rent": 1} if x.get("rent") else {})
def get(url):
    for wait in (0, 3, 10, 30):
        time.sleep(wait); r = subprocess.run(["curl", "-s", "-m", "30", "-w", "\n%{http_code}", url], capture_output=True, text=True); body, _, code = r.stdout.rpartition("\n")
        if code == "200": return json.loads(body)
        if code == "404" and "status_code" in body: return {}
        if code == "503" and "no tmdb" in body: sys.exit("The rating server has no TMDB token yet, so nothing was changed.")
        if code == "401": sys.exit("TMDB refused the token, so nothing was changed.")
    sys.exit(f"No answer ({code}) from {url}, so nothing was changed.")
def name(n):
    """One name per service: 'Netflix Standard with Ads', 'Max Amazon Channel' and so on are the same service to him."""
    n = re.sub(r"\s+(Amazon Channel|Apple TV Channel|Roku Premium Channel)\s*$", "", n.strip(), flags=re.I); n = re.sub(r"\s+((Standard|Basic|Free|Premium|Essential)\s+)?with Ads$", "", n, flags=re.I); n = re.sub(r" ?(Plus|\+)(?= |$)", "+", n)
    return {"Amazon Prime Video": "Prime Video", "Max": "HBO Max", "Apple TV+": "Apple TV", "Paramount+ Premium": "Paramount+", "Paramount+ Essential": "Paramount+", "Peacock Premium": "Peacock", "Peacock Premium+": "Peacock", "The Roku Channel": "Roku Channel", "Criterion Channel": "Criterion",
            "Tubi TV": "Tubi", "Fandango at Home Free": "Fandango at Home", "Rakuten Viki": "Viki", "Britbox": "BritBox", "AcornTV": "Acorn TV", "Broadway HD": "BroadwayHD", "Hidive": "HiDive", "YouTube Free": "YouTube"}.get(n, n)
def find(k, p, tv):
    t = p["t"]
    if f"{k}|{t}" in FIX: return FIX[f"{k}|{t}"], "fixed"
    if k == "tv" and tv.get(t):
        time.sleep(.55); x = (get(f"https://api.tvmaze.com/shows/{tv[t]}").get("externals") or {}).get("imdb")
        if x:
            r = get(f"{API}/find/{x}?external_source=imdb_id").get("tv_results") or []
            if r: return r[0]["id"], "imdb"
    q = re.sub(r" \((UK|US|anime|\d{4})\)$", "", t); kind = "movie" if k == "movies" else "tv"; date = "release_date" if kind == "movie" else "first_air_date"
    r = get(f"{API}/search/{kind}?query=" + urllib.parse.quote(q)).get("results") or []
    for y in (p["y"], p["y"] - 1, p["y"] + 1): # films often reach cinemas the year after their festival
        r += [x for x in get(f"{API}/search/{kind}?query={urllib.parse.quote(q)}&{'year' if kind == 'movie' else 'first_air_date_year'}={y}").get("results") or [] if x not in r]
        ok = [x for x in r if abs(int((x.get(date) or "0")[:4] or 0) - p["y"]) <= 1 and nz(q) in {nz(x.get(f) or "") for f in ("title", "name", "original_title", "original_name")}]
        if ok: return max(ok, key=lambda x: x.get("vote_count") or 0)["id"], "exact"
    r = [x for x in r if abs(int((x.get(date) or "0")[:4] or 0) - p["y"]) <= 1]
    return (None, "no match" + (f", closest: {[(x['id'], x.get('title') or x.get('name'), (x.get(date) or '')[:4]) for x in r[:3]]}" if r else ""))
def main():
    A = json.load(open(D + "all_ranked.json")); tv = json.load(open(D + "images.json"))["tv"]; old = json.load(open(F)) if os.path.exists(F) else {}; out = {"checked": datetime.date.today().isoformat(), "movies": {}, "tv": {}}; miss = []
    for k in ("movies", "tv"):
        for p in A[k]:
            i = FIX.get(f"{k}|{p['t']}") or (old.get(k, {}).get(p["t"]) or {}).get("id"); why = ""
            if not i: i, why = find(k, p, tv)
            if not i: miss.append((k, p["t"], p["y"], why)); continue
            us = (get(f"{API}/{'movie' if k == 'movies' else 'tv'}/{i}/watch/providers").get("results") or {}).get("US") or {}; on = []
            for g in ("flatrate", "free", "ads"):
                for x in sorted(us.get(g) or [], key=lambda x: x.get("display_priority", 999)):
                    if (n := name(x["provider_name"])) not in on and n not in SKIP: on.append(n)
            e = old.get(k, {}).get(p["t"]) or {}; im = e.get("imdb") if e.get("id") == i else None      # its IMDb page, for the Catch up list
            if im is None: im = get(f"{API}/" + (f"movie/{i}" if k == "movies" else f"tv/{i}/external_ids")).get("imdb_id") or ""
            out[k][p["t"]] = {"id": i, "imdb": im, "on": on, **({"rent": 1} if us.get("rent") or us.get("buy") else {})}
    n = sum(len(A[k]) for k in ("movies", "tv")); assert len(miss) < n * .1, f"too many not found, so nothing was changed: {miss[:8]}"
    with open(F, "w", encoding="utf-8") as f: f.write('{"checked":"%s",\n' % out["checked"] + ",\n".join(f'"{k}":{{\n' + ",\n".join(f"{json.dumps(t, ensure_ascii=False)}:{json.dumps(v, ensure_ascii=False)}" for t, v in sorted(out[k].items())) + "\n}" for k in ("movies", "tv")) + "}\n")
    print(f"{n - len(miss)} of {n} found. Not found: {miss or 'none'}. Changed: {sum(old.get(k, {}).get(t, {}).get('on') != v['on'] for k in ('movies', 'tv') for t, v in out[k].items())}")
    L = json.load(open(D + "lengths.json")) # the wrong film with the same title usually has another length
    new = [t for t in out["movies"] if (old.get("movies", {}).get(t) or {}).get("id") != out["movies"][t]["id"]]; odd = [(t, L.get(t), d) for t in new if t in L and abs((d := get(f"{API}/movie/{out['movies'][t]['id']}").get("runtime") or L[t]) - L[t]) > 12]
    if odd: print("look at these new matches, their length differs (ours, TMDB's):", odd)
if __name__ == "__main__": main()
