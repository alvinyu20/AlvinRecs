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

1. Edit `data/ratings.md` (my ratings) or `scripts/candidates.py` (the picks).
2. Run from `scripts/`:

   ```
   python3 score.py
   python3 assemble.py
   ```

3. This rebuilds `index.html`. Commit and push.

## Files

- `index.html`: the whole site in one file
- `data/ratings.md`: my ratings and taste notes
- `data/recs.json`, `data/ratings.json`: generated data
- `scripts/candidates.py`: picks, comparison titles and notes
- `scripts/score.py`: the scoring model
- `scripts/calib.py`: travel weight calibration
- `scripts/template.html`, `scripts/assemble.py`: builds the page
- `scripts/mkland.js`, `scripts/land.txt`: world map outline
