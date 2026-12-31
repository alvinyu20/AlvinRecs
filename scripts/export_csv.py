"""Write ../data/claude-recs.csv: every scored title in rank order, per category.
The website shows only the top 50; this file also has everything ranked below that, including the
"probably not for you" titles, merged in by score."""
import csv, json, re, urllib.parse
import wiki, bgg, travel_extra, ratings

data = json.load(open("../data/recs.json"))
full = json.load(open("../data/all_ranked.json"))
TOP = 50
_, tiers = ratings.load()
tier_of = {c: t for t, cs in (tiers or {}).items() for c in cs}
NAMES = {"travel": "Travel", "switch": "Games: Switch", "ios": "Games: iOS", "other": "Games: PC & other",
         "board": "Board games", "bga": "Board Game Arena", "movies": "Movies", "tv": "TV"}
CRIT = ["food", "culture", "untouched", "pretty", "activities", "nature", "arch", "history"]
LAB = {"W": "Won", "N": "Nominated", "R": "Recommended"}
wurl = lambda t: "https://en.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
cols = ["category", "list", "rank", "title", "year", "country", "platforms_tags", "group", "predicted_score", "range_low", "range_high", "chance_8plus_pct",
        "quality_part", "taste_part", "public_scores",
        "predicted_tier", "travel_score", "similar_cities_you_gave_s_or_a", "best_months", "closest_you_rated", "why", "watch_out", "eat", "criteria_scores",
        "awards", "wikipedia", "boardgamegeek", "updated"]
def pubtxt(u):     # IMDb is used in the score, but its numbers aren't republished
    b = [f"Critics {u['critic']}"] if "critic" in u else []
    if "bgg" in u: b.append(f"BGG {u['bgg'][0]} ({u['bgg'][1]} ratings)")
    if "steam" in u: b.append(f"Steam {u['steam'][0]}% ({u['steam'][1]} reviews)")
    return "; ".join(b)
rows = []
upd = __import__("datetime").date.today().isoformat()
# "Probably not for you" titles: which list each game belongs in (platforms checked Dec 21, 2026), and release years
SKIP_LIST = {"Elden Ring": "switch", "Mixtape": "switch", "Baldur's Gate 3": "other"}
SKIP_TAG = {"Elden Ring": "Switch 2 (Tarnished Edition) · also PC, PS, Xbox", "Mixtape": "Switch 2 · also PC, PS5, Xbox", "Baldur's Gate 3": "PC, PS5, Xbox"}
SKIP_YEAR = {"Elden Ring": 2022, "Mixtape": 2026, "Baldur's Gate 3": 2023, "Perfect Days": 2023, "All of a Sudden (2026)": 2026,
             "Burning": 2018, "A Knight of the Seven Kingdoms": 2026, "Reply 1997": 2012}
merged = {k: [dict(p, _list="Top 50" if i < TOP else "Below top 50") for i, p in enumerate(v)] for k, v in full.items()}
for sk, lst in data["skip"].items():
    for s in lst:
        k = SKIP_LIST[s["t"]] if sk == "games" else sk   # KeyError here = a new skip game needs a platform list
        merged[k].append(dict(s, _list="Probably not for you", tag=SKIP_TAG.get(s["t"], ""), y=SKIP_YEAR.get(s["t"], "")))
swept = json.load(open("../data/swept.json"))      # games scored in the Steam sweep, without a write-up
for p in swept["judged"]: merged[p["plat"]].append(dict(p, _list="Top 50 score, no write-up yet" if p["up"] else "Below top 50, no write-up", tag="", why="", risk=""))
for k in ["travel", "switch", "ios", "other", "board", "bga", "movies", "tv"]:
    # the website's top 50 first, then everything else by score, "probably not for you" titles included
    merged[k].sort(key=lambda p: (p["_list"] != "Top 50", -p.get("exact", p.get("score", 0))))
    assert [p["t"] for p in merged[k][:TOP]] == [p["t"] for p in data[k][:TOP]], f"{k}: top 50 differs from the website"
    for i, p in enumerate(merged[k], 1):
        r = dict(category=NAMES[k], list=p["_list"], rank=i, title=p["t"], updated=upd, why=p["why"], group=p.get("group", p["_list"]))
        if k == "travel":
            r.update(country=p["country"], predicted_tier=p["tier"], travel_score=p["score"])
            if "sub" in p:
                r.update(best_months=p["months"], similar_cities_you_gave_s_or_a=f"{p['sa']} of 15", closest_you_rated=f"{p['comp']} ({tier_of.get(p['comp'], '?')} tier)",
                         eat=travel_extra.EXTRA[p["t"]][1], platforms_tags=travel_extra.EXTRA[p["t"]][0],
                         criteria_scores="; ".join(f"{c} {p['sub'][c]}" for c in CRIT),
                         wikipedia=" | ".join(wurl(w) for w in wiki.WIKI_TRAVEL[p["t"]]))
        else:
            r.update(year=p.get("y") or "", platforms_tags=p.get("tag", ""), predicted_score=p["pred"], range_low=p["lo"], range_high=p["hi"],
                     chance_8plus_pct=p["p8"], quality_part=p["q"], taste_part=p["fit"], public_scores=pubtxt(p["pub"]), closest_you_rated="; ".join(f"{c['t']} ({c['s']})" for c in p["comps"]), watch_out=p.get("risk", ""))
            if p["t"] in bgg.BGG:
                bid, hon = bgg.BGG[p["t"]]
                r["boardgamegeek"] = f"https://boardgamegeek.com/boardgame/{bid}"
                r["awards"] = "; ".join(f"{LAB[w]}: {a} {y}" for y, a, w in hon)
            elif wiki.WIKI.get(p["t"]):
                r["wikipedia"] = wurl(wiki.WIKI[p["t"]])
                if p["_list"] == "Top 50":
                    r["awards"] = "See site (pulled live from Wikidata)"
        rows.append(r)
for k in ("switch", "ios", "other"):
    for p in (p for p in swept["rough"] if p["plat"] == k): rows.append(dict(category=NAMES[k], list="Rough score", group="Rough score", title=p["t"], year=p["y"], predicted_score=p["pred"], updated=upd, why="Guessed from Steam tags, not judged"))
with open("../data/claude-recs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
