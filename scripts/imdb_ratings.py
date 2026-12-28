"""Alvin's own IMDb ratings export (Export button on his IMDb Ratings page), which he sends in a chat. It has what his CSV lacks: the day he rated each title.
    python3 imdb_ratings.py FILE [YYYY-MM-DD]    the day he exported it, today if left out. It replaces ../data/imdb_ratings.json
Titles are matched by IMDb id. Only his own ratings and dates are saved: IMDb's scores and vote counts can't be republished, so the export itself stays out of the repo.
ratings.rows() adds them to his CSV. Whichever is newer wins, by the day of the export for the CSV and by the day he rated it for the site."""
import csv, datetime, json, os, re, sys
F = os.path.dirname(os.path.abspath(__file__)) + "/../data/imdb_ratings.json"
KIND = {"Movie": "Movies", "TV Movie": "Movies", "Short": "Movies", "TV Short": "Movies", "Video": "Movies", "TV Special": "Movies",
        "TV Series": "TV Shows", "TV Mini Series": "TV Shows", "TV Episode": "TV Shows", "Video Game": "Video Games"}
def load(): return json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"exported": "", "ratings": []}
def add(rows):
    """The CSV's rows with the date he rated them (`rated`), newer ratings, and the titles the CSV doesn't have yet."""
    d = load(); out = list(rows); at = {r["source_id"]: i for i, r in enumerate(out) if r.get("source_id")}
    for x in d["ratings"]:
        i = at.get(x["id"])
        if i is None:
            out.append({**dict.fromkeys(rows[0], ""), "category": x["cat"], "title": x["t"], "year": str(x["y"] or ""), "alvin_rating": str(x["v"]), "rank_within_rating_or_tier": "999", "source": "IMDb", "updated": d["exported"], "source_id": x["id"], "rated": x["at"]}); continue
        same = float(out[i]["alvin_rating"] or 0) == x["v"]
        if same or d["exported"] >= out[i]["updated"]: out[i] = {**out[i], "alvin_rating": str(x["v"]), "rated": x["at"]}      # a newer CSV with another rating wins, and then the day isn't known
    return out
def take(path, day):
    assert re.fullmatch(r"\d{4}-\d\d-\d\d", day), "the day must look like 2026-12-28"
    with open(path, encoding="utf-8-sig", newline="") as f: got = list(csv.DictReader(f))
    if not got or not {"Const", "Your Rating", "Date Rated", "Title", "Title Type", "Year"} <= set(got[0]): sys.exit("This isn't an IMDb ratings export. Nothing was changed.")
    old = load()
    if day < old["exported"]: sys.exit(f"An export from {old['exported']} is already in, which is newer. Nothing was changed.")
    out, bad = [], []
    for r in got:
        ok = re.fullmatch(r"tt\d+", r["Const"]) and re.fullmatch(r"[1-9]|10", r["Your Rating"]) and re.fullmatch(r"\d{4}-\d\d-\d\d", r["Date Rated"]) and r["Title Type"] in KIND
        if not ok: bad.append(f"{r['Const']} {r['Title']} ({r['Title Type']})"); continue
        out.append(dict(id=r["Const"], cat=KIND[r["Title Type"]], t=r["Title"], y=int(r["Year"]) if r["Year"].isdigit() else None, v=int(r["Your Rating"]), at=r["Date Rated"]))
    import ratings
    was = {r["source_id"]: r for r in ratings.rows() if r["source_id"].startswith("tt")}; ids = {x["id"] for x in out}
    gone = [r["title"] for k, r in was.items() if k not in ids]
    if len(gone) > 20: sys.exit(f"{len(gone)} titles he rated aren't in this export, so it may be cut off. Nothing was changed. Ask Alvin.")
    out.sort(key=lambda x: (x["at"], x["id"]))
    with open(F, "w", encoding="utf-8") as f: f.write('{"exported": "%s", "ratings": [\n' % day + ",\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n]}\n")
    new = [(x["t"], x["v"]) for x in out if x["id"] not in was]; ch = [(x["t"], was[x["id"]]["alvin_rating"], x["v"]) for x in out if x["id"] in was and float(was[x["id"]]["alvin_rating"]) != x["v"]]
    print(f"{len(out)} ratings from IMDb. New: {new or 'none'}. Changed: {ch or 'none'}. Rated before, but not in this export: {gone or 'none'}. Ignored: {bad or 'none'}")
if __name__ == "__main__": take(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat())
