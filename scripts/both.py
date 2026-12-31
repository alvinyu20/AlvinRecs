"""A game that's playable on both Switch and iOS goes on both lists (Alvin asked on January 1, 2027). score.py runs this.
The pick files keep one entry per game, with either list. The proof decides the rest: check/evidence.json has what Nintendo's and Apple's stores answered, and check/facts.py stores() reads it.
The score is the same on both lists. Only the tag changes: 'Switch · also PC · puzzle' becomes 'iOS · also Switch, PC · puzzle'."""
import datetime, json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/../"; sys.path.append(D + "check"); import facts
def tag(old, dev, other):
    """dev: what it runs on in this list. other: what it also runs on."""
    parts = old.split(" · "); also = [x for p in parts if p.startswith("also ") for x in p[5:].split(", ")]
    rest = [p for p in parts[1:] if not p.startswith("also ")]; also = [other] + [x for x in also if x not in ("iOS", "iPad", "Switch", "Switch 2")]
    return " · ".join([dev, "also " + ", ".join(also)] + rest)
def add(switch, ios):
    """Both lists with the shared games on each. A copy has 'home': the list its entry in the pick files names."""
    ev = json.load(open(D + "check/evidence.json", encoding="utf-8"))["games"]; known = json.load(open(D + "check/known.json", encoding="utf-8")); today = datetime.date.today()
    out = {"switch": [], "ios": []}
    for home, rows in (("switch", switch), ("ios", ios)):
        away = "ios" if home == "switch" else "switch"
        for p in rows:
            e = ev.get(p["t"], {}); out[home].append(p)
            if away not in facts.stores(home, p["t"], e, known, today): continue
            old = p["tag"]; first = old.split(" · ")[0]
            app = facts.best(e.get("app", []), p["t"], 1) or e.get("app", []); pad = bool(app) and all("iPad" in a[4:] for a in app); shop = facts.best(e.get("eshop", []), p["t"], 0)
            sw = first if home == "switch" else "Switch 2" if shop and not any(re.search(r"Switch$", s[1]) for s in shop) and "Switch" not in e.get("wiki_platforms", []) else "Switch"; ap = first if home == "ios" else "iOS (Netflix)" if any("Netflix" in a[3] for a in app) else "iPad" if pad else "iOS"
            p["tag"] = tag(old, first, ap if home == "switch" else sw); out[away].append({**p, "tag": tag(old, *((ap, sw) if away == "ios" else (sw, ap))), "home": home})
    for rows in out.values(): rows.sort(key=lambda r: -r["exact"])
    return out["switch"], out["ios"]
