"""The board games he can find in the site's search and rate: ../bgg.tsv (id, name, year), every game with 50+ ratings on BoardGameGeek, best known first.
    python3 bgg_names.py     run it with every quarterly update. Uses the same ranking file as board_pool.py, from GitHub. Expansions aren't in it."""
import csv, datetime, os, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("cache", exist_ok=True)
for back in range(45):
    d = (datetime.date.today() - datetime.timedelta(back)).isoformat(); f = f"cache/rank-{d}.csv"
    try:
        if not os.path.exists(f): urllib.request.urlretrieve(f"https://raw.githubusercontent.com/beefsack/bgg-ranking-historicals/master/{d}.csv", f)
        break
    except Exception: continue
else: raise SystemExit("no BGG ranking file found, so nothing was changed")
R = sorted((r for r in csv.DictReader(open(f, encoding="utf-8")) if int(r["Users rated"]) >= 50), key=lambda r: -int(r["Users rated"])); assert len(R) > 20000, "the ranking file looks cut off"
with open("../bgg.tsv", "w", encoding="utf-8") as o: o.write("\n".join("\t".join((r["ID"], " ".join(r["Name"].split()), r["Year"] if r["Year"] != "0" else "")) for r in R) + "\n")
print(len(R), "board games from", d)
