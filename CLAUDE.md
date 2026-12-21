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
- Write `why` and `risk` as plain, specific sentences, and don't overclaim awards or rankings.

Re-run step 3 until `short` is empty and `warnings` is empty.

## 5. Check, ship, report
- Check that every category in `data/recs.json` has 50 picks, and that `index.html` builds.
- Commit with a message summarizing the new ratings, the dropped picks and the added picks. Push to `main`. GitHub Pages redeploys automatically.
- Run `python3 export_csv.py` (in `scripts/`) to rebuild `data/claude-recs.csv`. It lists every scored title in rank order per category (the site shows only the top 50), including the "probably not for you" titles merged in by score. Alvin asked for the full ranking, so don't cut it to 50. A new "probably not for you" game needs an entry in `SKIP_LIST` in that script. Upload it to Alvin's Google Drive as `claude-recs.csv`, in the same folder as `alvin-all-rankings.csv` (raw CSV, no conversion to Sheets). Drive can't replace a file's contents, so upload the new file first, then trash the old `claude-recs.csv`. The connector created it, so it's allowed to.
- Also update the claude.ai artifact copy (slug `4c4d31ec-a680-4ada-971c-2ffabbfa3632`, title "Claude Recs for Alvin") with the new `index.html`, if the artifact tools are available.
- Report to Alvin: how many new ratings came in, which picks dropped out (rated or visited), which new picks were added, how many candidates were screened, and anything you couldn't verify.
