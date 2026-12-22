# Blind judging

The comparisons and city scores must come from a judge who has never seen Alvin's ratings or tiers. Start a **fresh** agent (not a fork) for each category, and give it only the text below plus two input files made for the job, in a folder outside this repo. Leave out ratings, tiers and anything that hints which titles he has rated.

- `pool.txt`: every title he has rated in the category, as `title (year)`, shuffled, **without scores**. For TV, leave out single Black Mirror episodes.
- `targets.txt`: the titles to judge, shuffled. Mix in about 20 titles that already have a row, and check that the new answers roughly agree with the old ones.

Afterwards, change pool titles to the names in `data/ratings.json` and append the rows to `blind/<category>.tsv` (`games`, `movies`, `tv`, `board`). Titles he rated after they were judged keep their old row; that's the fairest kind. Redo a whole category about once a year, so new ratings can become comparisons for old picks.

## Titles
> You are a blind judge in a statistical test. It only works if you never see the person's ratings. Open only pool.txt and targets.txt. No other files, memory, Projects, Drive or web.
> For every target write one line: title, TAB, fit, TAB, five closest pool titles separated by |.
> - Closest five: the pool titles whose EXPERIENCE is most like the target's, closest first (games: core loop, pacing, mood; film and TV: emotional effect, storytelling, tone; board games: weight, mechanism, interaction, feeling at the table). Copy titles exactly, never the target itself or an edition of it. Choose purely by closeness, don't guess what the person liked, and don't lean on the same few titles.
> - Fit: 0 to 10 in steps of 0.5, how well the KIND of title matches the stated taste, not how acclaimed it is. 5 is neutral, the average should be about 5.
> - Stated taste: [the matching part of `## TASTE` in data/ratings.md, without any mention of specific titles, scores or places]
> Judge each title with real thought, not a script. Reply with the number of lines and any titles you didn't recognise.

## Cities
> Same rules, with cities.txt (`place | country`, visited and new mixed). For every place give 8 scores from 0 to 10 in steps of 0.5, for a visitor staying about 3 days: food (for someone who loves bold, spicy, sour, fermented, umami, noodle, street-food and seafood cooking), culture, untouched (by American and mass Western tourism), pretty, activities, nature, arch, history (20th century and recent; ancient counts when it is Asian, African or Indigenous American).
> 5 is an average well-known destination, 9+ is among the best few in the world, 2 or less is really weak.

Include about 20 cities that already have a row, so new scores stay on the same scale. `cities.tsv` holds the average of two judges. They agreed at about 0.96, but both were the same AI model, so treat that as consistency, not independent proof.

## Results, December 21, 2026
Rank match with his real ratings, from blind judgments alone: closest titles 0.45 board, 0.30 games, 0.26 movies, 0.23 TV. Taste fit 0.25 board, 0.30 games, 0.32 movies, 0.19 TV. Travel 0.68 over all 63 visited cities (it looked like 0.9 when the scorer knew his tiers).
