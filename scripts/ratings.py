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

if __name__ == "__main__":
    r = parse()
    for k, v in r.items():
        print(k, len(v))
