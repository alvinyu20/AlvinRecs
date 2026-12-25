# AlvinRecs

My personal recommendations site, a replacement for Muse. Every pick is scored from my own ratings, not from anyone else's list.

**Live site:** https://alvinyu20.github.io/AlvinRecs/

Every pick's platform, year and season count is checked against store pages and databases before the site can be built (`check/`).

## Categories

Travel (places I haven't been, best-month filter, map, my tier list), Switch, iOS, PC & other, Board, BGA, Movies and TV. Each category has picks and a "My ratings" view.

## How picks are scored

The full version is in [METHOD.md](METHOD.md).

- Every score has two parts. **Quality** is what the public thinks (BoardGameGeek; critics, IMDb and Steam for games; IMDb for movies and TV), plus popularity for board and video games. **Taste** is how much I tend to like the closest titles more or less than the public does, plus how well the title fits my taste notes.
- The balance between the two is learned from my own ratings and tested on ratings it hasn't seen (`data/model_report.json`).
- Video games from before 2010 lose 1 point per decade unless they've been fully remade. My ratings of games from 2007 or earlier aren't used (nostalgia).
- The closest titles and city scores were chosen by AI judges who never saw my ratings (`blind/`), so they can't lean toward my favorites.
- Candidates come from a wide pool (31,600 board games, 8,900 movies, 21,500 shows, 7,700 video games, 1,600 cities). A quick prescreen drops likely low scores before the full analysis. See `pool/README.md`.
- Every pick shows an 80% range and the chance I'd rate it 8 or higher. Picks are in groups, because exact ranks are mostly noise.
- Each list has 3 random wildcards from below the top 50, to test what the ranking misses.
- Every prediction is saved with its date (`data/predictions.csv`) and graded once I rate the title (`scripts/predlog.py`).
- Travel scores 8 criteria in my order of importance (food, culture, untouched, pretty, activities, nature, architecture, history). Food counts double. Scored blind, it matches my tiers for 63 visited cities at 0.68 (1 is perfect).
- Rules: no DLC or board game expansions (standalone sequels are fine), nothing I've already rated, no TV shows with more than 3 seasons released (the build checks this), and player count and streaming services don't affect picks.

## Updating

Ratings come from `alvin-all-rankings.csv` in Google Drive (movies, TV, video games, board games, travel tiers). A quarterly scheduled Claude task pulls it into `data/alvin-all-rankings.csv`, rescores everything, drops anything newly rated or visited, backfills each list to 50, and pushes. See `CLAUDE.md` for the exact steps.

To run it by hand from `scripts/`:

```
python3 score.py
python3 assemble.py
```

## Files

- `index.html`: the whole site in one file
- `data/alvin-all-rankings.csv`: my ratings (source of truth, synced quarterly)
- `data/ratings.md`: taste notes (and the original Muse ratings, used only as a fallback)
- `data/last_run.json`: what the last rescore dropped or flagged
- `data/recs.json`, `data/ratings.json`: generated data
- `data/all_ranked.json`: every scored candidate, which is what the site shows
- `data/claude-recs.csv`: the full ranking per category, also saved to Google Drive (built by `scripts/export_csv.py`)
- `data/public.json`: public scores. IMDb's raw numbers aren't included, because its licence doesn't allow republishing
- `blind/`: blind judgments and how to add to them
- `scripts/genres.py`, `scripts/extras.py`: genre chips, what's new since the last update, and the closest picks to each title I've rated
- `scripts/model.py`: the scoring model and its test
- `pool/`: the wide candidate pool and prescreen
- `data/model_scores.json`: data-model scores for board games and movies
- `scripts/candidates.py`: picks, comparison titles and notes
- `scripts/score.py`: the scoring model
- `scripts/calib.py`: travel weight calibration
- `scripts/template.html`, `scripts/assemble.py`: builds the page
- `scripts/mkland.js`, `scripts/land.txt`: world map outline

## Picture credits
BoardGameGeek, Steam, TVmaze (CC BY-SA), the App Store, AniList, Wikimedia Commons and Wikipedia. Each picture in a popup is captioned with its source, and travel photos with the photographer and licence.
