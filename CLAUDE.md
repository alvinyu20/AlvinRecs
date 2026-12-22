# AlvinRecs: quarterly update runbook

This repo is Alvin's personal recommendations site (https://alvinyu20.github.io/AlvinRecs/). Every quarter, his ratings are re-exported to Google Drive and the site has to be rescored. Follow these steps in order.

## 1. Get the latest ratings
- In Google Drive, find `alvin-all-rankings.csv` (owner alvinyu20@gmail.com; search `title contains 'alvin-all-rankings'`).
- Download the raw file with the Drive download tool, not the "read content" tool, which escapes underscores. Save it over `data/alvin-all-rankings.csv`.
- Columns: `category` (Movies, TV Shows, Video Games, Board Games, Travel), `title`, `alvin_rating` (1–10), `alvin_tier` (Travel: S/A/B/C/D/F), plus metadata.
- If the file can't be found, or it is identical to the committed copy (`git diff --quiet data/alvin-all-rankings.csv`), stop. Report that there were no new ratings, and change nothing.

## 2. Look for new candidates (prescreen first, analyze second)
Alvin worried that good titles were missing, so every update checks the wider pool, not just the existing lists. Read `pool/README.md` first.
- `cd pool && python3 board_pool.py` (needs pandas, scikit-learn, scipy). It retrains on his new ratings, refreshes `data/model_scores.json`, and writes `board_screened.csv`. Consider rows with a blank `on_a_list` and a score of about 7.5+, newest first. Skip editions and reimplementations of games he has rated.
- For movies, TV and video games, look for well-reviewed releases since the last update (and anything the pool README lists as browser-only, if a browser is available). Without a browser, use web search, and say in the report that the full database pull was skipped.
- BGA: check the catalog for newly added games if a browser is available.
- Travel: add any missing city to `pool/travel_quick.py` with 8 quick scores. Only 7.25+ gets a write-up.
- Only survivors get the full write-up, following the rules in step 4. New movies should get a data-model score in `data/model_scores.json` if you can compute one. Without one, scoring uses the typical score, so they don't get an unfair edge.

## 3. Rescore
```
cd scripts && python3 score.py && python3 assemble.py
```
- `ratings.py` reads the CSV first. Categories the CSV lacks fall back to `data/ratings.md`. Board games carry BGG IDs (`source_id`), so a board or BGA pick with a rated BGG ID is dropped even if its title is spelled differently.
- `aliases.py` maps CSV titles to the short names the picks' comparisons use. Titles that differ only in punctuation are matched automatically.
- `score.py` drops picks Alvin has now rated and travel picks he has now visited. It refills each list from spare candidates and writes `data/last_run.json` with `dropped`, `warnings` and `short`.
- Board, BGA and movie scores blend the comparisons with the data model (50%, 35%, 30%). TV and video games don't, because the model failed its test there. If a retest changes that, change `MODEL_WEIGHT` and the site's method notes together.
- Read `warnings`. A "comp missing" warning means a comparison title no longer matches a rating. Fix it with an alias, or by editing that pick's comps. Don't ignore it.

## 4. Backfill any category in `short` back to 50
Add new candidates to `scripts/more_games.py`, `more_media.py` or `more_travel.py`, following the existing format. Write a few more than needed, since only the top 50 by score are kept. Every new pick must follow Alvin's rules:
- **Nothing he's already rated.** This is checked automatically.
- **No DLC and no board game expansions.** Standalone sequels are fine.
- **TV:** no show with more than 3 seasons already released. Put the season count in the tag ("· 2 seasons"); `score.py` refuses to build otherwise.
- **Platforms:** Switch picks must be on Switch or Switch 2. iOS picks must be on iOS. "Other" picks must not be on Switch or iOS. He doesn't play on PC or PS5, but a general list is fine.
- **BGA picks** must be in Board Game Arena's catalog. The catalog is embedded in any `boardgamearena.com/gamepanel?game=hive` page as `"display_name_en"`, and beta games should be tagged "BGA (beta)".
- **Ignore** player count, group size and streaming services.
- **Travel:** food counts double, but a true S tier must be strong across many criteria. No US cities, and nowhere he has visited.
- **Taste notes** are in `data/ratings.md` under `## TASTE`. They include penalties for reading-heavy games, horror, soulslike and slow pacing, and boosts for deduction, originality and puzzle density.
- **Comps** must use his exact rating names, chosen for what actually drives his taste, not surface genre.
- **Never copy picks from Muse.**
- **Verify** every new pick's platform, year and season count with Wikidata, BoardGameGeek, or the store page. Drop anything you can't verify.
- **Photos and awards:** add Wikipedia titles to `more_meta.py` (`WIKI_OVERRIDE` / `NO_PAGE`) and BGG IDs and honors to `more_meta.BGG`. For travel, add `WIKI_TRAVEL` and `EXTRA` entries in `more_travel.py`.
- **Pictures:** add entries to `data/images.json` (see "Pictures" below).
- Write `why` and `risk` as plain, specific sentences, and don't overclaim awards or rankings.

Re-run step 3 until `short` is empty and `warnings` is empty.

## 5. Check, ship, report
- Check that every category in `data/recs.json` has 50 picks, and that `index.html` builds.
- Commit with a message summarizing the new ratings, the dropped picks and the added picks. Push to `main`. GitHub Pages redeploys automatically.
- Run `python3 export_csv.py` (in `scripts/`) to rebuild `data/claude-recs.csv`. It lists every scored title in rank order per category (the site shows only the top 50), including the "probably not for you" titles merged in by score. Alvin asked for the full ranking, so don't cut it to 50. A new "probably not for you" game needs an entry in `SKIP_LIST` in that script. Upload it to Alvin's Google Drive as `claude-recs.csv`, in the same folder as `alvin-all-rankings.csv` (raw CSV, no conversion to Sheets). Drive can't replace a file's contents, so upload the new file first, then trash the old `claude-recs.csv`. The connector created it, so it's allowed to.
- Also update the claude.ai artifact copy (slug `4c4d31ec-a680-4ada-971c-2ffabbfa3632`, title "Claude Recs for Alvin") with the new `index.html`, if the artifact tools are available.
- Report to Alvin: how many new ratings came in, which picks dropped out (rated or visited), which new picks were added, how many candidates were screened, and anything you couldn't verify.

## Pictures
Addresses live in `data/images.json`, and `scripts/assemble.py` attaches them to each pick. A pick with no entry falls back to Wikipedia, so a missing entry never breaks the build. `assemble.py` prints the picks that only have Wikipedia pictures. Every quarter, add entries for new picks.

| Key | For | Source | How to get it |
|---|---|---|---|
| `bgg` | Board, BGA | BoardGameGeek box art and banner | Needs Chrome. Open a BGG page and read the `cf.geekdo-images.com` addresses (`previewthumb` and `itemheader` sizes). The signature in the address is per size, so it can't be made up. |
| `steam` | Games | Steam header and 3 screenshots | Needs Chrome, on a store.steampowered.com tab: `api/appdetails?appids=ID`. Check the app name and year by hand: search returns sequels (TOEM gave TOEM 2, N++ gave NBA 2K27). |
| `ios` | iOS games not on Steam | App Store id | The page looks up the pictures itself (`itunes.apple.com/lookup?id=`). **Also use this lookup to confirm an iOS pick is really sold there.** Hexcells Infinite was wrongly listed on iOS until this check. |
| `tv` | TV | TVmaze show id (CC BY-SA) | `api.tvmaze.com/search/shows?q=`. Check the country and year: "Crashing" returns the US show. |
| `anime` | Anime films | AniList id | Search on anilist.co. |
| `travel` | Travel | Hand-picked Wikimedia Commons photos: `[file, artist, licence]` | Search Commons and look at every photo before adding it. Search results are often the wrong place. |
| `food` | Travel | `[dish, Wikipedia title]` | Use only titles whose lead photo shows the dish, not an animal or a plant. |

Movies other than anime use the Wikipedia poster. IMDb isn't used because its terms don't allow automated collection. TMDB would add stills but needs a free API key from Alvin, stored as a GitHub Actions secret and never pasted in chat.
BoardGameGeek and Steam can't be looked up by the live page or from the sandbox, only from a browser tab on their own site. If Chrome isn't available, skip them and say so in the report.
