# AlvinRecs

My personal recommendations site, a replacement for Muse. Every pick is scored from my own ratings, not from anyone else's list.

**Live site:** https://alvinyu20.github.io/AlvinRecs/

## Categories

Travel (top 50 places I haven't been, best-month filter, map, my tier list), Switch, iOS, PC & other, Board, BGA, Movies and TV. Each category has picks and a "My ratings" view.

## How picks are scored

- Each pick is compared with 2–5 things I've already rated. The weighted average of those ratings is pulled toward my overall average for that category, so one lucky comparison can't make a pick look too good.
- Every pick shows a "likely" range. The range is wider when the comparisons disagree or there are fewer of them.
- Travel scores 8 criteria in my order of importance (food, culture, untouched, pretty, activities, nature, architecture, history). Food counts double. The weights were checked against 23 cities I've visited.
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
- `data/all_ranked.json`: every scored candidate before the top-50 cut
- `data/claude-recs.csv`: the full ranking per category, also saved to Google Drive (built by `scripts/export_csv.py`)
- `scripts/candidates.py`: picks, comparison titles and notes
- `scripts/score.py`: the scoring model
- `scripts/calib.py`: travel weight calibration
- `scripts/template.html`, `scripts/assemble.py`: builds the page
- `scripts/mkland.js`, `scripts/land.txt`: world map outline
