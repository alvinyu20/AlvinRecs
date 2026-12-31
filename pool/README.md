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

**Gaps found in the December 2026 movie search:** it returned almost nothing from 2024-2026 and no documentary films from any year. Alvin noticed because *You Can See Everything* was missing. The original filter code wasn't saved, so which step dropped them is unknown. A second pass on December 22 blind-judged 115 films from those two groups and wrote up the 49 predicted at about 7.25+ (`scripts/sweep_movies.py`). The rejected ones keep their rows in `blind/movies.tsv`, so they needn't be judged again. Not judged: concert films, nature films, campaigning films, superhero and anime-series films, and Indian films with few or suspiciously high votes. *Punjab '95* (renamed *Satluj*) scored about 7.7 but was pulled from streaming in July 2026; add it if it becomes watchable.

**Do this every quarter for movies.** From IMDb's files (address below), list films from the last two years with a rating of 7.4+ and 4,000+ votes, plus any documentary at 7.6+ with 8,000+ votes. Drop what he has rated or what already has a blind row. **Blind-judge first, write up after:** public scores barely separate good films, so his taste decides. Save the filter in the repo. Also check what's new from people behind his 10s: the taste score compares films only with films, so it can't see that he loves a director's TV shows.

**Same gap in TV, fixed December 22, 2026.** The first TV search had no 2026 shows, few documentary series and missed some older classics. 125 were judged by two blind judges and 38 at about 8.1+ were written up (`scripts/sweep_tv.py`). The others keep their rows in `blind/tv.tsv`. Every quarter, list shows from the last two years rated 7.6+ with 5,000+ votes, check seasons on TVmaze first (IMDb counts announced seasons too), then judge them the same way.

**Judges differ in generosity.** Always mix in 20 titles that already have a row. The TV judges scored those 1.0 higher than the original judge, and a movie judge 0.4 higher, which would have lifted every new title. `blind/inputs.py merge` now measures and removes that shift.

## Steam sweep
Alvin asked on December 25, 2026 that every game rated 90%+ on Steam be analyzed, for Switch, iOS or Other. He'd found six on sale that weren't on the site (Ib, In Stars And Time, Two Point Museum, Death Howl, Caves of Qud, Denshattack!), and nothing recorded why: the December search never logged what it cut. The floor is 1,000 reviews. He has rated no game 7+ that has fewer (the smallest is Pipistrello, about 2,100).

**First run, December 26, 2026:** 11,340 games at 90%+, 3,192 of them with 1,000+ reviews. 104 were adult-only games and 172 were already rated, already on the site, VR-only, demos or not games (a few more were editions of those). 2,772 were scored, 874 of them by a blind judge, and 70 reached a top 50 (`scripts/steam_games.py`). **Every score and the reason a game isn't on the site is in `steam_scored.csv`**, so check that first when he asks about a missing game.

**Every quarter:** run the four steps of `steam_sweep.py` (delete `pool/cache/steam_all.json` first, to get a fresh list). Then:
1. Give `pool/cache/to_judge.txt` to blind judges, about 190 titles each, with 25 repeats that already have a row (`blind/PROMPT.md`). The judges came out 1.0 to 1.9 more generous than the original, so the correction matters. Their match with the old answers was 0.87 to 0.94.
2. **Check platforms by hand for every game near the cutoff.** Names mislead: Switch sells Deep Rock Galactic: *Survivor*, not Deep Rock Galactic; the plain "Resident Evil 4" there is the 2005 game, and the 2023 remake is the "Gold Edition"; Resident Evil 2, Devil May Cry 5 and Batman: Arkham Asylum hide behind edition names; Borderlands 2 only comes in a collection. The App Store has copycats (People Playground, Dressmaker): compare the seller and the number of ratings.
3. Apple refuses about a third of searches. Look up only games that could plausibly be on a phone, and those near the cutoff.
4. Critic scores, English support, dates and pictures: `store.steampowered.com/api/appdetails?appids=ID`, one a second. Steam lists a critic score for fewer than half. The new portrait covers need `GetItems` with `include_assets` in a browser.
5. Write up what reaches a top 50 in `steam_games.py`, add everything else to `steam_scored.csv` with its critic score in the `critic` column (the first run used some but didn't save them, so the scores couldn't be repeated; all were looked up again on December 31, 2026). For iOS games, never let popularity go below 0 ("Public scores" below): the first run forgot that, so its iOS games scored too low and about 24 of them belong in the top 50. `scripts/swept.py` puts those in the site's search and in `claude-recs.csv`, and a page test looks up every one. Mark their platform as not double-checked unless you checked it by hand, and leave adult games out of that file, since the repo is public.

**A Steam score alone says little about his taste.** Among games he rated, those at 95%+ average 7.1 and those at 90-94% average 6.2 (match 0.17, against 0.41 for critics). So a game with only a Steam score isn't given the weight of a critic score (`est` in `model.py`): with that rule, the match for such games rose from 0.43 to 0.48 in testing.

query.wikidata.org turned the cloud browser away on December 26, 2026 because it wants AI tools to name themselves. Don't work around that. The Wikipedia API still answered.

## Files
- `steam_sweep.py` and `steam_scored.csv`: see above.
- `bgg_names.py`: writes `bgg.tsv`, the board games the site's search can find.
- `new_scores.py`: public scores for things he rated that weren't on the site. For movies and shows TMDB's rating stands in for IMDb's, marked `"from": "tmdb"` in `public.json`. Replace those with IMDb's when a browser is at hand.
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
