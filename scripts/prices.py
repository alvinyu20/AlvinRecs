"""US store prices for the picks.   python3 prices.py [ios] [switch]   looks them up and saves them in ../data/prices.json (both if none is named; Switch takes about 4 minutes)
assemble.py calls attach(). Alvin lives in the US, so never use Nintendo's European prices.
iOS: Apple gives today's price only. The regular price is the one that held for most of the last 180 days: our own log, plus price_seeds.json for the time before it.
Free downloads: Apple's lookup leaves out in-app purchases, so what the full game costs is looked up by hand and kept in ../data/ios_unlocks.json (CLAUDE.md, Prices).
Switch: Deku Deals (www.dekudeals.com) has the US eShop price, the regular price, the eShop's price history and the day a sale ends. One page per game, a second or two apart."""
import datetime, html, json, os, re, subprocess, sys, time, unicodedata
D = os.path.dirname(os.path.abspath(__file__)) + "/../data/"; F = D + "prices.json"; WINDOW, SEED_DAYS = 180, 120
_nz = lambda s: re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
def app_ids(rows):
    ev = json.load(open(D + "../check/evidence.json"))["games"]; out = {}
    for p in rows:
        a = sorted((ev.get(p["t"]) or {}).get("app") or [], key=lambda r: _nz(r[1]) != _nz(p["t"]))
        if a: out[p["t"]] = a[0][0]
    return out
def summary(log, seed, today):
    """log: [[day, price], ...], oldest first, an entry per change; price None = Apple Arcade. Gives now, usual (only when now is a sale) and low (only when now is the lowest seen)."""
    now = log[-1][1]
    if now is None: return {"a": 1}
    if not now: return {"n": 0}
    day = datetime.date.fromisoformat; end = day(today); start = end - datetime.timedelta(days=WINDOW); held = {}; first = day(log[0][0])
    def hold(price, a, b):
        n = (min(b, end) - max(a, start)).days
        if price and n > 0: held[price] = held.get(price, 0) + n
    if seed: hold(seed["reg"], first - datetime.timedelta(days=SEED_DAYS), first)
    for i, (d, p) in enumerate(log): hold(p, day(d), day(log[i + 1][0]) if i + 1 < len(log) else end + datetime.timedelta(days=1))
    usual = max(held, key=lambda p: (held[p], p)) if held else now; out = {"n": now}
    if now < usual * .97:
        out["u"] = usual
        if now <= min([p for _, p in log if p] + ([seed["low"]] if seed else [])): out["l"] = 1
    return out
def unlock(t, log, seed):
    """For a game that's free to download: f = what the whole game costs, x = the game is free but sells extras, q = nobody has looked yet."""
    u = json.load(open(D + "ios_unlocks.json", encoding="utf-8")).get(t)
    if u: return {"f": u["full"]} if "full" in u else {"x": 1} if "extras" in u else {}
    return {} if seed or any(p for _, p in log) else {"q": 1}      # a paid game that's given away for now is really free
def attach(data):
    if not os.path.exists(F): return
    P = json.load(open(F)); S = json.load(open(D + "price_seeds.json"))["ios"]
    for p in data["ios"]:
        r = P["ios"].get(p["t"])
        if not r or "Netflix" in p["tag"]: continue      # Netflix games cost nothing extra, and the tag already says so
        p["pr"] = summary(r, S.get(p["t"]), P["checked"])
        if p["pr"].get("n") == 0: p["pr"].update(unlock(p["t"], r, S.get(p["t"])))
        if "q" in p["pr"]: print("free to download, but what does the full game cost? Add it to data/ios_unlocks.json:", p["t"], p.get("app"))
    for p in data["switch"]:
        r = P.get("switch", {}).get(p["t"])
        if not r or p["tag"].startswith("Switch Online"): continue
        over = r.get("ends") and r["ends"] < datetime.date.today().isoformat()      # a sale that has ended since the last look
        p["pr"] = {"n": r["reg"] if over else r["now"]}; p["nin"] = r["url"]
        if p["t"] in SOLD_AS: p["pr"]["as"] = SOLD_AS[p["t"]]
        if r["now"] < r["reg"] and not over: p["pr"].update(u=r["reg"], **({"l": 1} if r["now"] <= r["low"] else {}), **({"e": r["ends"]} if r.get("ends") else {}))
# Deku Deals' page names, where neither the title nor the name in the store (check/evidence.json) leads there
SLUG = {"Super Mario 3D World + Bowser's Fury": ["super-mario-3d-world-plus-bowsers-fury"], "Batman: Arkham Asylum": ["batman-arkham-trilogy"], "BOXBOY! + BOXGIRL!": ["boxboy-and-boxgirl"], "N++": ["n-plus-plus"],
        "Hyper Light Drifter": ["hyper-light-drifter-special-edition"], "Invisible, Inc.": ["invisible-inc-nintendo-switch-edition"], "Resident Evil 2": ["resident-evil-2-deluxe-edition"],
        "Framed": ["framed-collection"], "Alto's Odyssey": ["the-alto-collection"], "Reigns": ["reigns-kings-and-queens"], "Reigns: Her Majesty": ["reigns-kings-and-queens"], "Kathy Rain": ["kathy-rain-directors-cut"], "Plague Inc.": ["plague-inc-evolved"], "Monument Valley 2": ["monument-valley-2-panoramic-edition"], "Bad North": ["bad-north"], "Borderlands 2": ["borderlands-legendary-collection"]}
SOLD_AS = {"Batman: Arkham Asylum": "Batman: Arkham Trilogy", "Framed": "FRAMED Collection", "Alto's Odyssey": "The Alto Collection", "Reigns": "Reigns: Kings & Queens", "Reigns: Her Majesty": "Reigns: Kings & Queens"}      # sold only together with other games, so the popup says what the price is for, unless the tag does (Portal)
def slugs(t, store):
    """Page names to try, each with the titles that prove it's the right page (None: checked by hand)."""
    f = lambda x: re.sub("[^a-z0-9]+", "-", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().replace("&", " and ").replace("'", "").replace(".", "")).strip("-"); b = f(t)
    return [(x, None) for x in SLUG.get(t, [])] or [(x, {_nz(t), *map(_nz, store)}) for x in dict.fromkeys([b, *map(f, store), b + "-switch", b + "-game", b + "-console-edition"])]
def nin(page, today):
    """The US eShop's digital price on a Deku Deals page, or None if the eShop doesn't sell it there."""
    i = page.find("item-price-table"); table = page[i:page.find("</table>", i)] if i > 0 else ""; best = None
    for m in re.finditer(r"outAnalytics\['(eshop:\d+)'\] = (\{.*?\})\s*</script>(.*?)(?=<script>|$)", table, re.S):
        a = json.loads(m[2]); x = a["items"][0]
        if a["currency"] == "USD" and x["item_variant"] == "digital" and (best is None or x["price"] < best[0]): best = (x["price"], x["price"] + x.get("discount", 0), m[3])
    if not best: return
    now, reg, row = best[0] / 100, best[1] / 100, html.unescape(re.sub(r"\s+", " ", best[2])); low = now
    h = re.search(r"id='price_history_data' type='application/json'>(.*?)</script>", page, re.S)
    if h:
        h = json.loads(h[1]); c = [k + 2 for k, n in enumerate(h["headers"]) if n.startswith("Nintendo eShop")]; v = [r[k] for r in h["data"] for k in c]      # a row is [day, null, one price per shop]
        v = [x for x in v if isinstance(x, (int, float)) and x >= 0]; low = min(v + [now])
    e = re.search(r"Sale ends ([A-Z]\w+) (\d+)", row); ends = ""; soon = re.search(r"Sale ends in (?:about )?(\d+|an?) (minute|hour|day)", row)      # "in 33 hours" when it's close
    if soon: ends = (datetime.datetime.now() + datetime.timedelta(**{soon[2] + "s": int(soon[1]) if soon[1].isdigit() else 1})).date().isoformat()
    if e:
        d = datetime.datetime.strptime(f"{e[1]} {e[2]} {today.year}", "%B %d %Y").date(); ends = (d if d >= today - datetime.timedelta(days=7) else d.replace(year=today.year + 1)).isoformat()
    u = re.search(r"https://www\.nintendo\.com/us/store/products/[a-z0-9-]+/", row)
    return {"now": now, "reg": reg, "low": low, **({"ends": ends} if ends else {}), "url": u[0] if u else ""}
def switch():
    P = json.load(open(F)) if os.path.exists(F) else {"ios": {}}; old = P.get("switch", {}); new, bad, today = {}, [], datetime.date.today(); EV = json.load(open(D + "../check/evidence.json"))["games"]; rows = [p for p in json.load(open(D + "all_ranked.json"))["switch"] if not p["tag"].startswith("Switch Online")]
    for p in rows:
        t, got, why = p["t"], None, "no page"
        for s, names in [(old[t]["slug"], None)] if t in old else slugs(t, [e[0] for e in (EV.get(t) or {}).get("eshop") or []]):
            time.sleep(1.2); r = subprocess.run(["curl", "-s", "--fail", "-m", "40", "https://www.dekudeals.com/items/" + s], capture_output=True, text=True)
            if r.returncode: continue
            n = re.search(r"item-title'>\s*(.*?)\s*</span>", r.stdout, re.S); n = html.unescape(n[1]) if n else ""
            x = nin(r.stdout, today); why = f"{n!r}: " + ("not the same title" if x else "not on the eShop")
            if x and (names is None or _nz(n) in names): got = {"slug": s, **x, "name": n}; break
        if got: new[t] = got
        else: bad.append((t, why))
    if len(bad) > len(rows) * .15: sys.exit(f"Only {len(new)} of {len(rows)} Switch prices were found, so nothing was changed: {bad[:5]}")
    P["switch"] = new; P["switch_checked"] = today.isoformat(); save(P)
    print(f"{len(new)} of {len(rows)} Switch prices. Changed: {[(t, old[t]['now'], x['now']) for t, x in new.items() if t in old and old[t]['now'] != x['now']] or 'none'}. Not found: {bad or 'none'}")
    print("on sale:", [f"{t} {x['now']} (was {x['reg']}{', lowest ever' if x['now'] <= x['low'] else ''}{', until ' + x['ends'] if 'ends' in x else ''})" for t, x in new.items() if x["now"] < x["reg"]])
def save(P):
    L = lambda d: "{\n" + ",\n".join(f"{json.dumps(t, ensure_ascii=False)}:{json.dumps(v, ensure_ascii=False)}" for t, v in sorted(d.items())) + "\n}"
    with open(F, "w", encoding="utf-8") as f: f.write("{" + ",\n".join(f'"{k}":' + (L(v) if isinstance(v, dict) else json.dumps(v)) for k, v in P.items()) + "}\n")
def ios():
    ids = app_ids(json.load(open(D + "all_ranked.json"))["ios"]); today = datetime.date.today().isoformat()
    r = subprocess.run(["curl", "-s", "--fail", "-m", "60", "https://itunes.apple.com/lookup?country=us&id=" + ",".join(map(str, ids.values()))], capture_output=True, text=True)
    try: got = {x["trackId"]: x for x in json.loads(r.stdout)["results"] if x.get("currency") == "USD"}
    except (ValueError, KeyError): got = {}
    miss = [t for t, i in ids.items() if i not in got]
    if len(miss) > len(ids) * .1: sys.exit(f"Apple answered for only {len(ids) - len(miss)} of {len(ids)} games, so nothing was changed. Try again later.")
    P = json.load(open(F)) if os.path.exists(F) else {"ios": {}}; changed = []
    for t, i in ids.items():
        if i not in got: continue
        now, log = got[i].get("price"), P["ios"].setdefault(t, [])
        if not log or log[-1][1] != now:
            if log and log[-1][0] == today: log.pop()
            if log: changed.append(f"{t}: {log[-1][1]} -> {now}")
            log.append([today, now])
    P["checked"] = today
    save(P)
    S = json.load(open(D + "price_seeds.json"))["ios"]; s = {t: summary(P["ios"][t], S.get(t), today) for t in ids if t in P["ios"]}
    print(f"{len(got)} of {len(ids)} prices. Changed: {changed or 'none'}. Not found: {miss or 'none'}")
    print("on sale:", [f"{t} {x['n']} (was {x['u']}{', lowest seen' if 'l' in x else ''})" for t, x in s.items() if "u" in x])
if __name__ == "__main__":
    w = sys.argv[1:] or ["ios", "switch"]
    if "ios" in w: ios()
    if "switch" in w: switch()
