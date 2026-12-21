"""Write ../data/claude-recs.csv: every pick with its rank, scores and info (uses the same data as index.html)."""
import csv, json, re, urllib.parse
import wiki, bgg, travel_extra, ratings

data = json.load(open("../data/recs.json"))
_, tiers = ratings.load()
tier_of = {c: t for t, cs in (tiers or {}).items() for c in cs}
NAMES = {"travel": "Travel", "switch": "Games: Switch", "ios": "Games: iOS", "other": "Games: PC & other",
         "board": "Board games", "bga": "Board Game Arena", "movies": "Movies", "tv": "TV"}
CRIT = ["food", "culture", "untouched", "pretty", "activities", "nature", "arch", "history"]
LAB = {"W": "Won", "N": "Nominated", "R": "Recommended"}
wurl = lambda t: "https://en.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
cols = ["category", "list", "rank", "title", "year", "country", "platforms_tags", "predicted_score", "likely_low", "likely_high",
        "predicted_tier", "travel_score", "best_months", "because_you_rated", "why", "watch_out", "eat", "criteria_scores",
        "awards", "wikipedia", "boardgamegeek", "updated"]
rows = []
upd = __import__("datetime").date.today().isoformat()
for k in ["travel", "switch", "ios", "other", "board", "bga", "movies", "tv"]:
    for i, p in enumerate(data[k], 1):
        r = dict(category=NAMES[k], list="Top 50", rank=i, title=p["t"], updated=upd)
        if k == "travel":
            r.update(country=p["country"], predicted_tier=p["tier"], travel_score=p["score"], best_months=p["months"],
                     because_you_rated=f"{p['comp']} ({tier_of.get(p['comp'], '?')} tier)", why=p["why"],
                     eat=travel_extra.EXTRA[p["t"]][1], platforms_tags=travel_extra.EXTRA[p["t"]][0],
                     criteria_scores="; ".join(f"{c} {p['sub'][c]}" for c in CRIT),
                     wikipedia=" | ".join(wurl(w) for w in wiki.WIKI_TRAVEL[p["t"]]))
        else:
            r.update(year=p.get("y") or "", platforms_tags=p.get("tag", ""), predicted_score=p["pred"], likely_low=p["lo"], likely_high=p["hi"],
                     because_you_rated="; ".join(f"{c['t']} ({c['s']})" for c in p["comps"]), why=p["why"], watch_out=p.get("risk", ""))
            if p["t"] in bgg.BGG:
                bid, hon = bgg.BGG[p["t"]]
                r["boardgamegeek"] = f"https://boardgamegeek.com/boardgame/{bid}"
                r["awards"] = "; ".join(f"{LAB[w]}: {a} {y}" for y, a, w in hon)
            elif wiki.WIKI.get(p["t"]):
                r["wikipedia"] = wurl(wiki.WIKI[p["t"]])
                r["awards"] = "See site (pulled live from Wikidata)"
        rows.append(r)
skipnames = {"games": "Games", "movies": "Movies", "tv": "TV", "travel": "Travel"}
for k, lst in data["skip"].items():
    for i, s in enumerate(lst, 1):
        rows.append(dict(category=skipnames.get(k, k), list="Probably not for you", rank=i, title=s["t"], updated=upd,
                         predicted_score=s.get("pred", ""), predicted_tier=s.get("tier", "") if k == "travel" else "",
                         travel_score=s.get("score", "") if k == "travel" else "", why=s.get("why", "")))
with open("../data/claude-recs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
