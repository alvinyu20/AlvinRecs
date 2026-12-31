"""Monthly platform check: looks up every Switch, iOS and Other pick again, and lists the ones whose platform changed.

    python3 check/platforms.py                       look everything up (about 45 minutes: Apple refuses a third or more of the searches, and each is tried again). Changes no files. Stopped halfway? Run it again the same day and it carries on
    python3 check/platforms.py --accept "Title" ...  after confirming a change by hand, save its new lookup in check/evidence.json

facts.py only rereads saved proof, so it can't see a game that comes to Switch, or an app that Apple removes. This can.
Nintendo's European store and Apple's US store answer from the sandbox. Exit code: 0 nothing changed, 1 changes to look at, 2 the lookups can't be trusted, so change nothing."""
import datetime, json, os, re, subprocess, sys, tempfile, time
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import best, load, norm, same, ROOT
CACHE = os.path.join(tempfile.gettempdir(), "alvinrecs-platforms.json"); MANY = 6      # this many games vanishing at once is a broken lookup, not news
NIN = "https://searching.nintendo-europe.com/en/select?fq=type:GAME&rows=20&wt=json&fl=title,system_names_txt,dates_released_dts,publisher&q="

def get(url, ok):
    """The parsed answer, or None if the store didn't really answer. An empty answer is still an answer."""
    for wait in (0, 5, 20, 60):
        time.sleep(wait); r = subprocess.run(["curl", "-s", "--fail", "-m", "30", url], capture_output=True, text=True)
        try: d = json.loads(r.stdout); return d if ok in d else None
        except ValueError: pass

def remember(f):
    """Keep today's answers, so a run that was cut off carries on where it stopped."""
    def g(x):
        c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
        if c.get("day") != datetime.date.today().isoformat() or "answers" not in c: c = {"day": datetime.date.today().isoformat(), "answers": {}}
        k = f.__name__ + "|" + (x if isinstance(x, str) else "all")
        if k not in c["answers"]:
            v = f(x)
            if v is None: return None
            c["answers"][k] = v; json.dump(c, open(CACHE, "w"))
        return c["answers"][k]
    return g

@remember
def nintendo(t):
    q = re.sub(r"[^\w\s']", " ", t); d = get(NIN + quote(q), "response")
    if d is None: return None
    out = []
    for g in d["response"]["docs"]:
        day = (g.get("dates_released_dts") or ["9999-12-31"])[0][:10]
        for s in g.get("system_names_txt", []):
            if "Switch" in s and same(g["title"], t): out.append([g["title"], s, int(day[:4]), day, g.get("publisher", "")])
    return best(out, t, 0)

@remember
def apple(t):
    for _ in range(3):
        d = get("https://itunes.apple.com/search?country=us&entity=software&limit=10&term=" + quote(t), "results"); time.sleep(3.2)      # Apple allows about 20 searches a minute
        if d and d["results"]: break      # an empty answer can be a refusal, so ask again: on December 31, 2026 it said so about What the Golf? and Skul, which are there
    if d is None: return None
    return best([[a["trackId"], a["trackName"], int(a["releaseDate"][:4]), a["sellerName"]] + ([] if any("iPhone" in x for x in a.get("supportedDevices", [])) else ["iPad"]) for a in d["results"] if a.get("primaryGenreName") == "Games" or "Games" in a.get("genres", [])], t, 1)

@remember
def on_sale(ids):
    """Which of these App Store ids can still be bought in the US."""
    live = set()
    for i in range(0, len(ids), 50):
        d = get("https://itunes.apple.com/lookup?country=us&id=" + ",".join(map(str, ids[i:i + 50])), "results"); time.sleep(3.2)
        if d is None: return None
        live |= {a["trackId"] for a in d["results"] if "trackId" in a}
    return sorted(live)

def main():
    today = datetime.date.today().isoformat(); rows = load("data/all_ranked.json"); ev = load("check/evidence.json")["games"]; known = load("check/known.json", {})
    out, failed, gone, seen = [], [], 0, {}
    skip = lambda l, t: "platform" in known.get(f"{l}|{t}", {})
    for l in ("switch", "other"):
        for p in rows[l]:
            t = p["t"]; shop = nintendo(t); old = best(ev[t].get("eshop", []), t, 0)
            if shop is None: failed.append(f"Nintendo: {t}"); continue
            seen[t] = dict(eshop=shop); now = [s for s in shop if s[3] <= today]; soon = [s for s in shop if s[3] > today]
            if skip(l, t): continue
            if l == "other" and now: out.append((l, t, "is on Switch now", now))
            elif l == "other" and soon: out.append((l, t, "is coming to Switch" + ("" if any(s[-1] == soon[0][3] for s in old) else ", and the date is new or changed"), soon))
            elif l == "switch" and not shop and old: gone += 1; out.append((l, t, "is no longer in Nintendo's store", old))
            elif l == "switch" and "Switch 2" in p["tag"] and any(s[1] == "Nintendo Switch" for s in now): out.append((l, t, "is tagged Switch 2, but the original Switch has it too", now))
    ids = {t: [a[0] for a in best(ev[t].get("app", []), t, 1)] or [a[0] for a in ev[t].get("app", [])] for t in (p["t"] for p in rows["ios"])}
    live = on_sale([i for v in ids.values() for i in v])
    if live is None: failed.append("Apple: the lookup of all iOS picks")
    else:
        for t, v in ids.items():
            if v and not set(v) & set(live) and not skip("ios", t): gone += 1; out.append(("ios", t, "is no longer on the US App Store" + (", so it stays on Switch only" if any(p["t"] == t for p in rows["switch"]) else ""), ev[t]["app"])); seen.setdefault(t, {})["app"] = []
    for p in rows["other"]:
        t = p["t"]; app = apple(t)
        if app is None: failed.append(f"Apple: {t}"); continue
        seen.setdefault(t, {})["app"] = app; had = {a[0] for a in ev[t].get("app", [])}
        if app and not skip("other", t) and not {a[0] for a in app} & had: out.append(("other", t, "may be on iOS now", app))
    both = {p["t"] for p in rows["switch"]} & {p["t"] for p in rows["ios"]}      # playable on both means on both lists (Alvin, January 1, 2027), so look for the other one too
    for l, other, find, name in (("ios", "switch", nintendo, "Switch"), ("switch", "ios", apple, "iOS")):
        for p in rows[l]:
            t = p["t"]
            if t in both or "both" in known.get(f"{other}|{t}", {}): continue
            hit = find(t)
            if hit is None: failed.append(f"{name}: {t}"); continue
            if other == "switch": hit = [s for s in hit if s[3] <= today]
            if hit: seen.setdefault(t, {})["eshop" if other == "switch" else "app"] = hit; out.append((l, t, f"may be on {name} too, so on both lists", hit))
    c = json.load(open(CACHE)); c["seen"] = seen; json.dump(c, open(CACHE, "w"))
    for l, t, what, proof in out: print(f"{l:7}{t}: {what}  {proof}")
    n = sum(len(rows[l]) for l in ("switch", "ios", "other")); print(f"\n{n} games looked up on {today}: {len(out)} to look at, {len(failed)} lookups failed")
    if failed: print("no answer for: " + "; ".join(failed[:12]))
    if gone >= MANY or len(failed) > n * .1: print("CAN'T BE TRUSTED: too many failed or vanished at once. Change nothing and try again later."); return 2
    return int(bool(out))

def accept(titles):
    c = json.load(open(CACHE)); f = os.path.join(ROOT, "check/evidence.json"); raw = open(f, encoding="utf-8").read(); ev = json.loads(raw)
    for t in titles:
        new = c["seen"][t]; e = ev["games"][t]
        if "eshop" in new: e["eshop"] = [s[:4] if s[3] > c["day"] else s[:3] for s in new["eshop"]]
        if "app" in new: e["app"] = new["app"]
        e["checked"] = c["day"]; print("saved:", t, json.dumps(e))
    style = next((k for k in (dict(ensure_ascii=False, indent=i, separators=s, sort_keys=o) for i in (None, 0, 1, 2) for s in (None, (",", ":")) for o in (False, True)) if json.dumps(json.loads(raw), **k) == raw.rstrip("\n")), dict(ensure_ascii=False, indent=1))
    open(f, "w", encoding="utf-8").write(json.dumps(ev, **style) + ("\n" if raw.endswith("\n") else ""))

if __name__ == "__main__":
    if "--accept" in sys.argv: accept(sys.argv[sys.argv.index("--accept") + 1:])
    else: sys.exit(main())
