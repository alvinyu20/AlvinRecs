"""Fact checker: every pick's platform, year, season count and availability, compared with what stores and databases say.

    python3 check/facts.py           report, exit code 1 if anything is wrong or unproven
    python3 check/facts.py --todo    the lookups still needed, as addresses to open in a browser

It works offline. The proof lives in check/evidence.json, collected from the App Store, Nintendo's store, Steam, Wikipedia, Wikidata,
TVmaze, BoardGameGeek and Board Game Arena (how: check/README.md). scripts/assemble.py runs this and refuses to build the page if it fails.
A claim that is right although a source disagrees goes in check/known.json with the reason and where that was confirmed."""
import csv, datetime, glob, json, os, re, sys, unicodedata
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
load = lambda f, d=None: json.load(open(os.path.join(ROOT, f))) if os.path.exists(os.path.join(ROOT, f)) else d
RECHECK_DAYS = 120          # a show that is still running can gain a season, so its proof goes stale
MAX_SEASONS = 3

def norm(s):
    s = unicodedata.normalize("NFKD", s.replace("™", "").replace("®", "")).replace("&", " and ")
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", s.encode("ascii", "ignore").decode()).lower()).strip()
EDITION = r"(by|collection|hd|remaster\w*|definitive|complete|deluxe|nintendo|switch|edition|goty|game of the year|ultimate|anniversary|directors cut|enhanced|premium|legacy|gold|devil hunter)\b"
def same(a, b):
    """The same title, allowing a subtitle or an edition name on either: 'Hades' is 'Hades - Switch Edition', but not 'Hades II' or 'Hades Star'."""
    if norm(a) == norm(b): return True
    short, long = sorted((a, b), key=lambda x: len(norm(x))); n = norm(short)
    if any(norm(long[:m.start()]) == n for m in re.finditer(r"[:\u2013\u2014(]| - ", long)): return True
    return bool(norm(long).startswith(n + " ") and re.match(EDITION, norm(long)[len(n) + 1:]))
def best(hits, t, name):
    """Exact titles if there are any, otherwise the ones with a subtitle ('Subnautica' before 'Subnautica: Below Zero')."""
    ok = [h for h in hits if same(h[name], t)]; return [h for h in ok if norm(h[name]) == norm(t)] or ok

def stores(lst, t, e, known, today):
    """Which of his two devices a game on the Switch or iOS list runs on. An app or listing that isn't really the game goes in known.json: {"ios|X": {"both": why}} means X isn't on iOS."""
    sold = [s for s in best(e.get("eshop", []), t, 0) if (s[3] <= today.isoformat() if len(s) > 3 else s[2] <= today.year)]; on = {lst}
    if (sold or {"Switch", "Switch 2"} & set(e.get("wiki_platforms", []))) and "both" not in known.get(f"switch|{t}", {}): on.add("switch")
    k = known.get(f"ios|{t}", {})      # "platform" there: the app has another name, confirmed by hand
    if (best(e.get("app", []), t, 1) or "platform" in k and e.get("app")) and "both" not in k: on.add("ios")
    return on

def check(rows, ev, known, today):
    """rows: {list: [picks]}. Returns [(level, list, title, problem)], level 'wrong' or 'unproven'."""
    out = []; has = {l: {p["t"] for p in rows.get(l, [])} for l in ("switch", "ios")}
    for lst, picks in rows.items():
        for p in picks:
            t, tag, y = p["t"], p.get("tag") or "", p.get("y")
            for level, kind, msg in one(lst, p, t, tag, y, ev, today):
                if kind in known.get(f"{lst}|{t}", {}): continue
                out.append((level, lst, t, kind, msg))
            if lst in has and t in ev["games"]:      # playable on both: on both lists (Alvin, January 1, 2027)
                for l in stores(lst, t, ev["games"][t], known, today) - {lst}:
                    if t not in has[l]: out.append(("wrong", lst, t, "both", f"it's on {'Switch' if l == 'switch' else 'iOS'} too, so it belongs on both lists"))
    return out

def one(lst, p, t, tag, y, ev, today):
    if lst in ("switch", "ios", "other"):
        e = ev["games"].get(t)
        if not e: yield "unproven", "missing", "no lookup yet"; return
        wiki = set(e.get("wiki_platforms", [])); sold = best(e.get("eshop", []), t, 0); shop = [s for s in sold if (s[3] <= today.isoformat() if len(s) > 3 else s[2] <= today.year)]; soon = bool(sold) and not shop   # soon: announced, not out. The 4th value is the date of a game that wasn't out when it was looked up
        app = best(e.get("app", []), t, 1)
        onwiki = bool({"Switch", "Switch 2"} & wiki); onios = bool(app)
        if lst == "switch" and soon: yield "wrong", "platform", f"not out on Switch until {sold[0][-1]}"
        elif lst == "switch" and not shop and not onwiki:
            yield ("wrong" if wiki else "unproven"), "platform", f"not found in Nintendo's store; Wikipedia lists {sorted(wiki) or 'nothing'}"
        if lst == "switch" and "Switch 2" not in tag and shop and not any(re.search(r"Switch(?! 2)", s[1]) for s in shop) and "Switch" not in wiki:
            yield "wrong", "switch2", "only sold for Switch 2, and the tag doesn't say so"
        if lst == "ios" and not onios:
            yield ("wrong" if wiki and "iOS" not in wiki else "unproven"), "platform", "not found on the US App Store" + ("; Wikipedia says it came to iOS, so it may have been removed" if "iOS" in wiki else "")
        if lst == "switch" and "Switch 2" in tag and any(re.search(r"Switch$", s[1]) for s in shop): yield "wrong", "switch2", "the tag says Switch 2, but the original Switch has it too"
        if lst == "ios" and app and all("iPad" in a[4:] for a in app) and "iPad" not in tag: yield "wrong", "ipad", "it only runs on iPad, and the tag doesn't say so"
        if lst == "other" and not soon and (onwiki or any(norm(s[0]) == norm(t) for s in shop) and not wiki): yield "wrong", "platform", f"it is on Switch {shop[:1]}, so it belongs in that list"
        if lst == "other" and "iOS" in wiki and onios: yield "wrong", "platform", f"it is on iOS {app[:1]}, so it belongs in that list"
        years = (set(e.get("wiki_years", [])) | {s[2] for s in shop} | {a[2] for a in e.get("app", []) if same(a[1], t)} | ({e["steam"][2]} if e.get("steam") else set())) - {0}
        if not years: yield "unproven", "year", "no source gives a year"
        elif y not in years: yield "wrong", "year", f"we say {y}, sources say {sorted(years)}"
        if e.get("steam") and not same(e["steam"][1], t): yield "wrong", "steam", f"its Steam page is for '{e['steam'][1]}'"
    elif lst == "tv":
        e = ev["tv"].get(t); m = re.search(r"(\d+) (?:seasons?|series)", tag)
        if not e: yield "unproven", "missing", "no lookup yet"; return
        if not m: yield "wrong", "seasons", "the tag has no season count"; return
        if e["aired"] > MAX_SEASONS: yield "wrong", "limit", f"{e['aired']} seasons are out, over Alvin's limit of {MAX_SEASONS}"
        if int(m[1]) != e["aired"]: yield "wrong", "seasons", f"we say {m[1]}, TVmaze says {e['aired']} aired"
        if y != e["year"]: yield "wrong", "year", f"we say {y}, TVmaze says {e['year']}"
        if e["status"] != "Ended" and (today - datetime.date.fromisoformat(e["checked"])).days > RECHECK_DAYS: yield "unproven", "stale", f"still running and last checked {e['checked']}"
    elif lst == "movies":
        e = ev["movies"].get(t)
        if not e: yield "unproven", "missing", "no lookup yet"; return
        if not e["years"]: yield "unproven", "year", "no source gives a year"
        elif y not in e["years"] or y > min(e["years"]) + 1: yield "wrong", "year", f"we say {y}, sources say {e['years']}"   # a festival year and a cinema year are both fine
    elif lst in ("board", "bga"):
        e = ev["board"].get(t)
        if not e: yield "unproven", "missing", "no lookup yet"; return
        if "year" not in e: yield "unproven", "missing", "not in BoardGameGeek's ranking file, which leaves out expansions, so check it by hand"; return
        if e.get("expansion"): yield "wrong", "expansion", "BoardGameGeek calls it an expansion"
        if y != e["year"]: yield "wrong", "year", f"we say {y}, BoardGameGeek says {e['year']}"
        if not same(e["name"], t): yield "wrong", "name", f"its BoardGameGeek page is '{e['name']}'"
        if lst == "bga":
            if not e.get("bga"): yield "unproven", "platform", "not found in Board Game Arena's catalog"
            elif (e["bga"] != "public") != ("beta" in tag.lower()): yield "wrong", "beta", f"Board Game Arena lists it as {e['bga']}, our tag says '{tag}'"
    elif lst == "travel":
        if re.search(r"\b(USA|United States|U\.S\.)\b", str(p.get("country"))): yield "wrong", "country", "US cities are off the list"

def run(rows=None, today=None):
    ev = load("check/evidence.json"); known = load("check/known.json", {})
    return check(rows or load("data/all_ranked.json"), ev, known, today or datetime.date.today())

def todo(bad):
    for level, lst, t, kind, msg in bad:
        q = quote(t); print(f"\n{lst} | {t}: {msg}")
        if lst in ("switch", "ios", "other"):
            print("  https://searching.nintendo-europe.com/en/select?fq=type:GAME&rows=5&wt=json&fl=title,system_names_txt,dates_released_dts&q=" + q)
            print(f"  https://itunes.apple.com/search?country=us&entity=software&limit=3&term={q}\n  https://en.wikipedia.org/w/index.php?search={q}+video+game")
        elif lst == "tv": print(f"  https://api.tvmaze.com/singlesearch/shows?q={q}&embed=seasons")
        elif lst == "movies": print(f"  https://en.wikipedia.org/w/index.php?search={q}+film+{t and ''}")
        elif lst in ("board", "bga"): print(f"  https://boardgamegeek.com/search/boardgame?q={q}   https://boardgamearena.com/gamelist?section=all")

if __name__ == "__main__":
    bad = run()
    if "--todo" in sys.argv: todo(bad)
    else:
        for b in bad: print(f"{b[0].upper():9}{b[1]:8}{b[2]} [{b[3]}]: {b[4]}")
    n = sum(map(len, load("data/all_ranked.json").values())); print(f"\n{n} picks checked: {sum(b[0]=='wrong' for b in bad)} wrong, {sum(b[0]=='unproven' for b in bad)} unproven")
    sys.exit(bool(bad))
