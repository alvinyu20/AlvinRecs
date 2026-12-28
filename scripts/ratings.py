"""Parse Alvin's ratings from the notes scraped off the Muse page."""
import re

SRC = "../data/ratings.md"

def clean(name):
    name = re.sub(r"\s*\([^)]*\)", "", name).strip()
    return name.strip(" .")

def parse():
    text = open(SRC).read()
    sections = {"GAMES": "games", "MOVIES": "movies", "TV": "tv", "BOARD GAMES": "board"}
    out = {v: {} for v in sections.values()}
    cur = None
    lines = text.splitlines()
    buf_score = None
    for line in lines:
        m = re.match(r"## (GAMES|MOVIES|TV|BOARD GAMES)", line)
        if m:
            cur = sections[m.group(1)]
            buf_score = None
            continue
        if line.startswith("## "):
            cur = None
            continue
        if not cur:
            continue
        m = re.match(r"^(\d+)(?: \(\d+\))?:\s*(.*)$", line)
        if m:
            buf_score = int(m.group(1))
            rest = m.group(2)
        elif line.startswith(" ") and buf_score is not None:
            rest = line
        else:
            continue
        if cur == "games" and line.startswith("Wishlist"):
            continue
        if cur == "tv" and line.startswith("Disliked"):
            continue
        for item in re.split(r",\s+(?![^()]*\))", rest):
            item = clean(item)
            if item:
                out[cur][item] = buf_score
    return out

CSV = "../data/alvin-all-rankings.csv"
CSV_CATS = {"Video Games": "games", "Movies": "movies", "TV Shows": "tv", "Board Games": "board", "Board games": "board"}

# Titles his export files under the wrong category, by IMDb id. Fixed here because the CSV is his and never edited.
REFILE = {"tt32060762": "Video Games"}   # Dredge came through as a movie (Alvin, December 26, 2026)
# Two different games with the same title, by IMDb id. A full remake counts as new, so it needs a name of its own (Alvin, December 28, 2026)
RENAME = {"tt41167551": "Zelda: Ocarina of Time 2026 remake"}
def rows(site=True):
    """The rows of the CSV, each in its right category, plus his ratings from IMDb and from the site. Read the CSV through this, never directly."""
    import csv
    with open(CSV, encoding="utf-8-sig") as f: out = [{k.strip().replace("\\_", "_"): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    import imdb_ratings, site_ratings
    out = imdb_ratings.add(out)                            # his IMDb export: newer ratings, and the day he rated each title
    for r in out: r["category"] = REFILE.get(r.get("source_id"), r["category"]); r["title"] = RENAME.get(r.get("source_id"), r["title"])
    return site_ratings.add(out) if site else out                           # what he rated with the button on the site

def _alias(title):
    from aliases import ALIASES
    if title in ALIASES:
        return ALIASES[title]
    if title.startswith("Black Mirror: "):
        return "BM: " + title[len("Black Mirror: "):]
    return title

def _namer(base):
    """The name each rated title goes by on the site: function (category, title in the CSV) -> name."""
    import unicodedata
    nz = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
    known = {c: {nz(t): t for t in base[c]} for c in base}
    return lambda cat, title: known.get(cat, {}).get(nz(_alias(title)), _alias(title))      # same title, different punctuation -> keep the existing name

def dates():
    """When he rated each title, where that's known: {"games|Celeste": "2026-12-11"}."""
    name = _namer(parse()); out = {}
    for r in rows():
        cat = "travel" if r["category"] == "Travel" else CSV_CATS.get(r["category"])
        if cat and r.get("rated"):
            k = cat + "|" + (r["title"] if cat == "travel" else name(cat, r["title"])); out[k] = max(out.get(k, ""), r["rated"])
    return out

def elsewhere():
    """What IMDb and BoardGameGeek already have: {"games|Celeste": [their id, year, his score there]}. The page's Catch up list leaves these out."""
    name = _namer(parse()); out = {}
    for r in rows(site=False):
        cat = CSV_CATS.get(r["category"])
        if cat and r["source_id"] and r["alvin_rating"]: out[cat + "|" + name(cat, r["title"])] = [r["source_id"], int(r["year"][:4]) if r["year"][:4].isdigit() else 0, int(round(float(r["alvin_rating"])))]
    return out

def load():
    """Ratings + travel tiers. The CSV (Alvin's quarterly export) wins; categories it lacks fall back to ratings.md."""
    import csv, os
    base = parse()
    tiers = None
    if os.path.exists(CSV):
        R0 = rows()
        name_of = _namer(base); got = {}
        for r in R0:
            cat = CSV_CATS.get(r.get("category", ""))
            if cat and r.get("alvin_rating"):
                name = name_of(cat, r["title"])
                got.setdefault(cat, {})[name] = int(round(float(r["alvin_rating"])))
        for cat, d in got.items():
            base[cat] = d
        trav = [r for r in R0 if r.get("category") == "Travel" and r.get("alvin_tier")]
        if trav:
            tiers = {t: [r["title"] for r in sorted(trav, key=lambda r: int(r.get("rank_within_rating_or_tier") or 0)) if r["alvin_tier"] == t] for t in "SABCDF"}
    return base, tiers

def rated_bgg_ids():
    """BoardGameGeek IDs of every board game Alvin has rated (from the CSV's source_id column)."""
    import csv, os
    if not os.path.exists(CSV):
        return set()
    return {int(r["source_id"]) for r in rows()
            if CSV_CATS.get((r.get("category") or "").strip()) == "board" and (r.get("source_id") or "").strip().isdigit()}

if __name__ == "__main__":
    r = parse()
    for k, v in r.items():
        print(k, len(v))
