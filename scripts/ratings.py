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

def _alias(title):
    from aliases import ALIASES
    if title in ALIASES:
        return ALIASES[title]
    if title.startswith("Black Mirror: "):
        return "BM: " + title[len("Black Mirror: "):]
    return title

def load():
    """Ratings + travel tiers. The CSV (Alvin's quarterly export) wins; categories it lacks fall back to ratings.md."""
    import csv, os
    base = parse()
    tiers = None
    if os.path.exists(CSV):
        rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
        rows = [{k.strip().replace("\\_", "_"): (v or "").strip() for k, v in r.items()} for r in rows]
        import unicodedata
        nz = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
        known = {c: {nz(t): t for t in base[c]} for c in base}
        got = {}
        for r in rows:
            cat = CSV_CATS.get(r.get("category", ""))
            if cat and r.get("alvin_rating"):
                name = _alias(r["title"])
                name = known.get(cat, {}).get(nz(name), name)   # same title, different punctuation -> keep the existing name
                got.setdefault(cat, {})[name] = int(round(float(r["alvin_rating"])))
        for cat, d in got.items():
            base[cat] = d
        trav = [r for r in rows if r.get("category") == "Travel" and r.get("alvin_tier")]
        if trav:
            tiers = {t: [r["title"] for r in sorted(trav, key=lambda r: int(r.get("rank_within_rating_or_tier") or 0)) if r["alvin_tier"] == t] for t in "SABCDF"}
    return base, tiers

def rated_bgg_ids():
    """BoardGameGeek IDs of every board game Alvin has rated (from the CSV's source_id column)."""
    import csv, os
    if not os.path.exists(CSV):
        return set()
    return {int(r["source_id"]) for r in csv.DictReader(open(CSV, encoding="utf-8-sig"))
            if CSV_CATS.get((r.get("category") or "").strip()) == "board" and (r.get("source_id") or "").strip().isdigit()}

if __name__ == "__main__":
    r = parse()
    for k, v in r.items():
        print(k, len(v))
