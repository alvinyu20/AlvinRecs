"""Merge lookups into check/evidence.json:  python3 check/import_evidence.py FOLDER
FOLDER holds any of: wiki.json {g,m,t} and app.json (from collect.js on the live site), eshop.json (Nintendo tab), steam.json (Steam tab),
bga.json (Board Game Arena tab). BoardGameGeek years and names come from pool/cache/rank-*.csv, which needs no browser.
Only names, years, platforms and season counts are kept, so nothing here is covered by a source's licence limits."""
import datetime, glob, json, os, re, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../scripts"]; D = sys.argv[1]
os.chdir(HERE + "/../scripts"); from facts import norm, same
import bgg
get = lambda n: json.load(open(f"{D}/{n}.json")) if os.path.exists(f"{D}/{n}.json") else None
F = HERE + "/evidence.json"; ev = json.load(open(F)) if os.path.exists(F) else {}
for k in ("games", "tv", "movies", "board"): ev.setdefault(k, {})
day = datetime.date.today().isoformat(); wiki, app, shop, steam, cat = map(get, ("wiki", "app", "eshop", "steam", "bga"))
rows = json.load(open("../data/all_ranked.json")); img = json.load(open("../data/images.json"))
KEEP = {"Switch", "Switch 2", "iOS", "Android", "PC", "Mac", "PS5", "PS4", "PS3", "Vita", "Xbox", "3DS", "Wii U"}
for t in {p["t"]: 1 for l in ("switch", "ios", "other") for p in rows[l]}:
    e = ev["games"].setdefault(t, {})
    if wiki and t in wiki["g"]:
        w = wiki["g"][t]
        if w[1] or w[3] or w[2]: e.update(wiki=w[0], wiki_platforms=sorted(set(w[1]) | set(w[3]) & KEEP), wiki_years=sorted(set(w[2] + w[4])))
    if shop and t in shop: e["eshop"] = [s for s in shop[t] if "Switch" in s[1] and same(s[0], t)][:3]
    if app and t in app: e["app"] = [a for a in app[t] if same(a[1], t)][:2]
    a = str((img["steam"].get(t) or [""])[0])
    if steam and a in steam: s = steam[a]; e["steam"] = [int(a), s[0], min(y for y in s[1:3] if y) if any(s[1:3]) else 0]
    e["checked"] = day
if wiki:
    for t, w in wiki["t"].items(): ev["tv"][t] = dict(name=w[0], id=w[1], year=w[2], aired=w[3], coming=w[4], country=w[5], status=w[6], checked=day)
    for t, w in wiki["m"].items(): ev["movies"][t] = dict(wiki=w[0], years=w[1] or w[2], checked=day)
r = pd.read_csv(sorted(glob.glob("../pool/cache/rank-*.csv"))[-1]).set_index("ID"); C = {norm(k): (k, v) for k, v in (cat or {}).items()}
for l in ("board", "bga"):
    for p in rows[l]:
        t = p["t"]; i = bgg.BGG.get(t, [0])[0]; e = ev["board"].get(t, {})
        if i in r.index: e = {**e, "id": int(i), "name": r.Name[i], "year": int(r.Year[i]), "checked": day}
        if l == "bga" and cat:
            hit = C.get(norm(t)) or next((v for k, v in C.items() if same(v[0], t) or e.get("name") and same(v[0], e["name"])), None)
            if hit: e["bga"] = "beta" if hit[1] else "public"
        if e: ev["board"][t] = e
json.dump(ev, open(F, "w"), ensure_ascii=False, indent=0, sort_keys=True); print({k: len(v) for k, v in ev.items()})
