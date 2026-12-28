# How the picks are made

The short version is at the bottom of [the site](https://alvinyu20.github.io/AlvinRecs/). This is the full one. "You" is Alvin.

## Two parts: quality and your taste

1. **Quality.** What the public thinks, with scores from few voters pulled toward average. Board games use BoardGameGeek. Games combine critics, IMDb and Steam, weighted by how well each has matched you (critics most, Steam least). A game that only has a Steam score is pulled well toward average, because Steam scores alone say little about your taste. Movies and TV use IMDb. For board and video games, popularity counts too: how many people rated it, compared with games its age. The result is on your own rating scale, so an average pick lands near your average, not near its public score.
2. **Your taste.** How much better or worse than the public you rated the five closest titles you know, including ones you disliked. For games, movies and TV, how well the title fits your taste notes also counts (`data/ratings.md`, under TASTE).
3. **Older games.** Video games from before 2010 lose 1 point per decade, unless they've been fully remade. Your ratings of games from 2007 or earlier aren't used, since they're mostly nostalgia.
4. **The balance is learned.** Your own ratings decide how much each part counts. Quality matters most for board and video games; for movies and TV, your taste matters more.
5. **Judged blind.** The closest titles and taste matches were chosen by AI judges who never saw your ratings, so they couldn't lean toward your favorites.

## How good is it?

Tested on ratings it hadn't seen. A match of 1 is perfect and 0 is random. The current numbers are in `data/model_report.json`; these are from December 2026.

| | Match | Typical miss | 8+ in its top fifth | 8+ overall |
|---|---|---|---|---|
| Board games | 0.53 | ±1.3 | 70% | 33% |
| Video games | 0.43 | ±1.6 | 73% | 38% |
| Movies | 0.38 | ±1.2 | 59% | 42% |
| TV | 0.21 | ±1.2 | 71% | 73% |

The likely range under "See the math" is wide on purpose: it should contain your real rating about 8 times in 10.

## What the page shows

- A trophy marks a major award, a die marks a wildcard and a dot marks what's new.
- Tinted cards score well above the average of their list's top 50, raised white cards are above it, and faint ones are outside the top 50.
- Wildcards are random picks that test what the ranking misses.
- **New** shows what joined the top 50, moved 10 or more places in it, or left it since the last update.
- Search looks through every list and your own ratings. Tap anything under Rated to see the picks closest to it.
- Genres come from each pick's description, so a pick can have several. Movie lengths come from Wikipedia.
- Trailer, Where to watch, How to play and the Nintendo and PlayStation buttons open a search for that title.
- Lists start with the first 20 picks, and the button below them shows the rest. Saved picks stay in the browser only.

## Rules

DLC and board game expansions are never eligible (standalone sequels are). Nothing you've already rated appears. TV shows with more than three seasons already out are excluded, and every TV pick shows its season count. Player count and streaming service are ignored.

## Where the candidates come from

The December 2026 search covered about 31,600 board games, Board Game Arena's 1,493-game catalog, 8,900 movies, 21,500 TV shows, 7,700 video games and 1,600 cities. On December 26 every game rated 90% or higher on Steam with at least 1,000 reviews was added: 2,772 were scored and 70 reached a top 50. The rest, with their scores, are in `pool/steam_scored.csv`. A quick screen drops anything that breaks your rules or is very likely to score low, and only what's left gets a full write-up. A second pass added documentaries and recent films and shows, which the first one missed. The screen isn't perfect: cutting the bottom 40% of board games would have lost 5 of your 58 games rated 9 or 10.

## Travel

Eight criteria in your order of importance, with food counted double. AI judges scored all 63 cities you've visited and every new one together, without knowing your tiers. The scores match your real tiers at 0.68. Tiers follow your own habits: S goes only to scores as rare as your own S cities.

## Sources

Public scores were collected on December 21, 2026: BoardGameGeek and Steam directly, critic scores (Metacritic or OpenCritic) through Wikidata. IMDb ratings are used in the calculation but not shown. Information courtesy of IMDb (https://www.imdb.com). Used with permission.

Awards come live from Wikidata for games, films and TV, and from BoardGameGeek for board games (pulled December 19–21, 2026). Only major awards are shown, and anything Wikidata doesn't record isn't shown. Pictures come from BoardGameGeek, Steam, TVmaze, the App Store, AniList, Wikimedia Commons and Wikipedia, credited on each one. Where movies and shows stream in the US comes from JustWatch through TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB. Streaming never affects a score. The map's country shapes are from Natural Earth. Platforms were checked against store listings. iPhone game prices are from Apple's US store. Switch prices are the US eShop's, from Deku Deals. The usual prices and past lows from before December 26, 2026 are from 9to5Toys.
