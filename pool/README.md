# Candidate pool and prescreen

Goal: look at everything, but only do the full analysis (comparisons, why, watch out, fact checks) on titles with a real chance of making a top 50.

**1. Pull the pool → 2. Hard rules → 3. Cheap score → 4. Full analysis of what's left**

Hard rules cut first: already rated or visited, DLC and expansions, more than 3 seasons out, wrong platform, US cities. New editions of a game Alvin has rated don't count as new.

"Needs a browser" below includes the cloud browser, which needs no computer.

| Category | Pool (Dec 2026) | Cheap score | Works without a browser? |
|---|---|---|---|
| Board | 31,569 unrated BGG games → 2,905 with 1,500+ raters → 614 at 7.0+ | `board_pool.py`, trained on his 421 matched games. Rank correlation 0.59 in testing. | Yes |
| BGA | 1,493-game catalog, matched to BGG by name | Same model, but only cut the clearly low ones. It is worst at light games: it disliked Hellapagos, Applejack and Boggle, all 9s. | Catalog needs a browser |
| Movies | 8,897 widely seen films → 859 at 7.3+, plus 104 famous near misses read by hand | Ridge model on IMDb rating, votes, year, genre, region. Correlation about 0.35. | No |
| TV | 21,451 shows → 3,277 with an audience and 3 seasons or fewer → 584 above a quality floor | Model too weak (about 0.2). Rules and quality floor only, then judge each one. | No |
| Video games | 2,033 Switch, 2,743 iOS, 2,897 other in Wikidata | Model too weak (0.2–0.3). Review score floor (Switch 82+, iOS 80+, other 84+), then judge each one. | No |
| Travel | 1,596 cities → 754 after cutting the US and low-food countries → 123 quick-scored | `travel_quick.py`: 8 quick numbers per city. Only 7.25+ gets a write-up. | Yes |

What cutting costs, tested on his own ratings: dropping the bottom 40% of board games would lose 5 of his 58 games rated 9–10. For movies it would lose 3 of 21. So the famous near misses always get a look by hand.

**Known gaps in the December 2026 movie search:** Alvin noticed that *You Can See Everything* was missing. The search had returned nothing from 2026 and no documentary films from any year, even ones with huge audiences. The original filter code wasn't saved, so which step dropped them is unknown. Until those two groups are searched, treat the movie list as incomplete. Every quarter, list IMDb films from the last two years rated 7.4+ with 4,000+ votes, plus documentaries at 7.8+ with 15,000+, and judge each by hand. Also check what's new from people behind his 10s (Nathan Fielder, for example): the taste score compares films only with films, so it can't see that he loves a director's TV shows.

## Files
- `board_pool.py`: downloads the newest BGG ranks from GitHub, retests the model, updates `data/model_scores.json`, writes `board_screened.csv`. The `on_a_list` column shows what has been fully analyzed.
- `board_tag_adjust.json`: tag adjustments for 225 recent games that the 2022 details file lacks. Read from `boardgamegeek.com/api/geekitems?objectid=ID&objecttype=thing&nosession=1`.
- `travel_quick.py`: the quick-scored cities. Add rows to it to widen the search.
- Picks that came out of this live in `scripts/wide_media.py`, `wide_games.py`, `wide_travel.py`, with metadata in `wide_meta.py`.

## Browser-only sources
The sandbox can't reach these. For a few titles, open the address in the cloud browser. For bulk pulls, use Claude in Chrome and run `fetch` from a tab on the same site (`check/collect.js` shows how, including how to get the results out):
- **IMDb**: `datasets.imdbws.com` (`title.basics`, `title.ratings`, `title.episode`, gzipped TSV). Count aired seasons from `title.episode`. IMDb has weak coverage of indie games.
- **Wikidata**: `query.wikidata.org/sparql` for games by platform (P400) with review scores (P444), and cities (Q515) by sitelinks.
- **BGA**: open `boardgamearena.com/gamepanel?game=hive`; the page source holds the whole catalog (`display_name_en`, `status` public or beta, `games_played`).
- **Wikipedia API**: `action=query&prop=description` to confirm titles, and the infobox `platforms` field to confirm platforms.

## Public scores (`data/public.json`)
One entry per rated title and per candidate, under `games`, `movies`, `tv` or `board`. Refresh every quarter, and check name and year on every match.

| Field | Source | How |
|---|---|---|
| `bgg` `[average, ratings]`, `id` | BGG ranks file on GitHub (`pool/cache/rank-*.csv`) | Works without a browser |
| `steam` `[% positive, reviews, app id]` | `api.steampowered.com/IStoreBrowseService/GetItems/v1?input_json=` with `{"ids":[{"appid":1}],"context":{"language":"english","country_code":"US"},"data_request":{"include_reviews":true}}`; read `reviews.summary_filtered`. Up to about 80 games a call. | Chrome, from a store.steampowered.com tab. Don't use `/appreviews/`: it rate-limits quickly. |
| `critic` | Wikidata P444 reviewed by (P447) Metacritic Q150248, or OpenCritic Q21039459 if missing. Ask for labels in both `en` and `mul`: most game names moved to `mul`. | Chrome |
| `imdb_z` | IMDb's daily files at datasets.imdbws.com (`title.ratings`, `title.basics`). For a few titles, the title's own IMDb page. | Chrome or cloud browser |
| `pop` | How many people rated it, for its age. Games: IMDb votes and Steam reviews. Board: BGG ratings. | Work it out from the counts above |

**`python3 pool/public_scores.py NEW.json` works out `imdb_z` and `pop` and saves them.** The formulas, for reference. `pop` (games and board only): for each count `n`, `z = (log10(n) - a*ln(max(1, 2027 - year)) - b) / sd`, with `[a, b, sd]` for that source in `_pop_ref`. Average the sources and keep it between -1.5 and 1.5. Keep 2027 fixed, or refit `_pop_ref` for every title at once. Special cases:
- iOS picks: use the higher of 0 and each source's `z`. Few Steam or IMDb votes say nothing about a phone game, so they never count against it.
- Re-releases with few votes of their own (Donkey Kong Country: Tropical Freeze, Captain Toad): use the original release's votes and year.
- Other games with no counts: use the median of the non-iOS picks (-0.3).

**IMDb numbers must not be committed.** The licence allows personal use but not republishing, and this repo is public. Store only our standardized number: `((n*r + k*mu)/(n+k) - mu)/sd`, with `mu`, `sd` and `k` from `_imdb_ref` in the same file (`r` is the rating, `n` the votes).

How well each source matches his ratings: BGG 0.59 (all 439 matched games). Games: critics 0.41, IMDb 0.34, Steam 0.17. IMDb for TV 0.22, for movies 0.18.

`board_pool.py` is now only a prescreen. Its scores in `data/model_scores.json` no longer feed the site.
