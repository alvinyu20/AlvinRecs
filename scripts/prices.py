"""US store prices for the picks.   python3 prices.py   looks them up and adds what changed to ../data/prices.json
assemble.py calls attach(). Only iOS for now: Apple's US store answers from the sandbox. Switch needs www.dekudeals.com (US prices and all-time lows);
Nintendo's European search has prices too, but Alvin lives in the US, so never use those.
Apple gives today's price only. The regular price is the one that held for most of the last 180 days: our own log, plus price_seeds.json for the time before it."""
import datetime, json, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/../data/"; F = D + "prices.json"; WINDOW, SEED_DAYS = 180, 120
_nz = lambda s: re.sub("[^a-z0-9]", "", s.lower())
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
def attach(data):
    if not os.path.exists(F): return
    P = json.load(open(F)); S = json.load(open(D + "price_seeds.json"))["ios"]
    for p in data["ios"]:
        r = P["ios"].get(p["t"])
        if not r or "Netflix" in p["tag"]: continue      # Netflix games cost nothing extra, and the tag already says so
        p["pr"] = summary(r, S.get(p["t"]), P["checked"])
def update():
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
    with open(F, "w", encoding="utf-8") as f:
        f.write('{"checked":"%s","ios":{\n' % today + ",\n".join(f"{json.dumps(t, ensure_ascii=False)}:{json.dumps(l)}" for t, l in sorted(P["ios"].items())) + "\n}}\n")
    S = json.load(open(D + "price_seeds.json"))["ios"]; s = {t: summary(P["ios"][t], S.get(t), today) for t in ids if t in P["ios"]}
    print(f"{len(got)} of {len(ids)} prices. Changed: {changed or 'none'}. Not found: {miss or 'none'}")
    print("on sale:", [f"{t} {x['n']} (was {x['u']}{', lowest seen' if 'l' in x else ''})" for t, x in s.items() if "u" in x])
if __name__ == "__main__": update()
