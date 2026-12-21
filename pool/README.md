# Candidate pool and prescreen

Goal: look at everything, but only do the full analysis (comparisons, why, watch out, fact checks) on titles with a real chance of making a top 50.

**1. Pull the pool → 2. Hard rules → 3. Cheap score → 4. Full analysis of what's left**

Hard rules cut first: already rated or visited, DLC and expansions, more than 3 seasons out, wrong platform, US cities. New editions of a game Alvin has rated don't count as new.

| Category | Pool (Dec 2026) | Cheap score | Works without a browser? |
|---|---|---|---|
| Board | 31,569 unrated BGG games → 2,905 with 1,500+ raters → 614 at 7.0+ | `board_pool.py`, trained on his 421 matched games. Rank correlation 0.59 in testing. | Yes |
| BGA | 1,493-game catalog, matched to BGG by name | Same model, but only cut the clearly low ones. It is worst at light games: it disliked Hellapagos, Applejack and Boggle, all 9s. | Catalog needs a browser |
| Movies | 8,897 widely seen films → 859 at 7.3+, plus 104 famous near misses read by hand | Ridge model on IMDb rating, votes, year, genre, region. Correlation about 0.35. | No |
| TV | 21,451 shows → 3,277 with an audience and 3 seasons or fewer → 584 above a quality floor | Model too weak (about 0.2). Rules and quality floor only, then judge each one. | No |
| Video games | 2,033 Switch, 2,743 iOS, 2,897 other in Wikidata | Model too weak (0.2–0.3). Review score floor (Switch 82+, iOS 80+, other 84+), then judge each one. | No |
| Travel | 1,596 cities → 754 after cutting the US and low-food countries → 123 quick-scored | `travel_quick.py`: 8 quick numbers per city. Only 7.25+ gets a write-up. | Yes |

What cutting costs, tested on his own ratings: dropping the bottom 40% of board games would lose 5 of his 58 games rated 9–10. For movies it would lose 3 of 21. So the famous near misses always get a look by hand.

## Files
- `board_pool.py`: downloads the newest BGG ranks from GitHub, retests the model, updates `data/model_scores.json`, writes `board_screened.csv`. The `on_a_list` column shows what has been fully analyzed.
- `board_tag_adjust.json`: tag adjustments for 225 recent games that the 2022 details file lacks. Read from `boardgamegeek.com/api/geekitems?objectid=ID&objecttype=thing&nosession=1`.
- `travel_quick.py`: the quick-scored cities. Add rows to it to widen the search.
- Picks that came out of this live in `scripts/wide_media.py`, `wide_games.py`, `wide_travel.py`, with metadata in `wide_meta.py`.

## Browser-only sources
The cloud sandbox can't reach these. With Claude in Chrome, run `fetch` from a tab on the same site:
- **IMDb**: `datasets.imdbws.com` (`title.basics`, `title.ratings`, `title.episode`, gzipped TSV). Count aired seasons from `title.episode`. IMDb has weak coverage of indie games.
- **Wikidata**: `query.wikidata.org/sparql` for games by platform (P400) with review scores (P444), and cities (Q515) by sitelinks.
- **BGA**: open `boardgamearena.com/gamepanel?game=hive`; the page source holds the whole catalog (`display_name_en`, `status` public or beta, `games_played`).
- **Wikipedia API**: `action=query&prop=description` to confirm titles, and the infobox `platforms` field to confirm platforms.
