# AlvinRecs: quarterly update runbook

This repo is Alvin's personal recommendations site (https://alvinyu20.github.io/AlvinRecs/). Every quarter, his ratings are re-exported to Google Drive and the site has to be rescored. Follow these steps in order.

**Lookups.** A trial on December 22, 2026 showed that scheduled runs have **no cloud browser** (chats with Alvin do: `mcp__remote-browser__*`). So first try the sandbox: `curl -s https://api.tvmaze.com/shows/64`. It works if Alvin has allowed the lookup sites (listed in `check/README.md`). If neither works, refill lists only from picks that are already proven, and tell him. Where this file says "needs Chrome", the cloud browser can do it for a few titles; Claude in Chrome is only faster for hundreds. If neither is there, finish what doesn't need one and say so in the report. **Never push unless `python3 check/run.py` says it's safe.**

## 1. Get the latest ratings
- In Google Drive, find `alvin-all-rankings.csv` (owner alvinyu20@gmail.com; search `title contains 'alvin-all-rankings'`).
- Download the raw file with the Drive download tool, not the "read content" tool, which escapes underscores. Save it over `data/alvin-all-rankings.csv`.
- Columns: `category` (Movies, TV Shows, Video Games, Board Games, Travel), `title`, `alvin_rating` (1–10), `alvin_tier` (Travel: S/A/B/C/D/F), plus metadata.
- **Grade the old predictions first:** after saving the new file, run `cd scripts && python3 predlog.py`. It compares every logged prediction with what he actually rated, for each method (v1 = hand-picked comparisons, v2 = public quality + blind taste, v3 = v2 plus the old-games rule, v4 = v3 plus popularity, v5 = v4 with less trust in a Steam score that stands alone), and by group, wildcards included. Put the result in the report.
- If the file can't be found, or it is identical to the committed copy (`git diff --quiet data/alvin-all-rankings.csv`), don't rescore. Run `python3 check/facts.py`, fix only what it asks for (a show with a new season, a game that came to Switch), and report that there were no new ratings.

## 2. Look for new candidates (prescreen first, analyze second)
Alvin worried that good titles were missing, so every update checks the wider pool, not just the existing lists. Read `pool/README.md` first.
- `cd pool && python3 board_pool.py` (needs pandas, scikit-learn, scipy). It retrains on his new ratings, refreshes `data/model_scores.json`, and writes `board_screened.csv`. Consider rows with a blank `on_a_list` and a score of about 7.5+, newest first. Skip editions and reimplementations of games he has rated.
- **Movies:** follow "Do this every quarter for movies" in `pool/README.md`. The first search missed recent films and all documentaries. Do the same for TV.
- **Video games:** run the Steam sweep (`pool/README.md`, "Steam sweep"). Alvin wants every game with 90%+ and 1,000+ reviews on Steam scored, and a record of what didn't make it (`pool/steam_scored.csv`). If he asks why a game is missing, look there first. The first run left about 250 games for Other unjudged that have only a tiny chance of a top 50; `screen` lists them, so judge them in the next update.
- For movies, TV and video games, look for well-reviewed releases since the last update (and anything the pool README lists as browser-only, if a browser is available). Without a browser, use web search, and say in the report that the full database pull was skipped.
- BGA: check the catalog for newly added games if a browser is available.
- `python3 check/facts.py` also shows games that have come to Switch since last time, and running shows to look at again.
- Travel: add any missing city to `pool/travel_quick.py` with 8 quick scores. Only 7.25+ gets a write-up.
- Only survivors get the full write-up, following the rules in step 4.

## 3. Rescore
```
cd scripts && python3 score.py && python3 assemble.py
```
- **Misfiled titles:** the export filed the game Dredge as a movie, so the site kept recommending it. `REFILE` in `ratings.py` corrects such titles by IMDb id. Read the CSV only through `ratings.rows()`, and never edit it. `score.py` warns when something rated in one category is recommended in another; look at the year before adding it.
- `ratings.py` reads the CSV first. Categories the CSV lacks fall back to `data/ratings.md`. Board games carry BGG IDs (`source_id`), so a board or BGA pick with a rated BGG ID is dropped even if its title is spelled differently.
- `aliases.py` maps CSV titles to the short names the picks' comparisons use. Titles that differ only in punctuation are matched automatically.
- `score.py` drops picks Alvin has now rated and travel picks he has now visited. It refills each list from spare candidates and writes `data/last_run.json` with `dropped`, `warnings` and `short`.
- **The score is public quality plus his taste** (`model.py`). Quality comes from `data/public.json`. Taste comes from `blind/*.tsv`: the 5 closest titles he has rated and a 0–10 match with his taste notes. The balance is relearned from his ratings on every run and tested on held-out titles; results go to `data/model_report.json`, and the typical miss shows on the site. Never adjust a single title's score by hand.
- **Never pick comparisons or city scores yourself.** Anyone who has seen his ratings leans toward the ones he loved: the old hand-picked method used 9s and 10s for 78% of the top board games' comparisons, and only 13% of his ratings are that high. Judges are started inside this repo, so this file loads into their context by itself: never write any of his ratings here, and tell them to ignore it. New titles need a blind judge: `python3 blind/inputs.py make /tmp/blind` writes the input files, `blind/PROMPT.md` has the instructions for the judge, and `python3 blind/inputs.py merge /tmp/blind` adds the answers. `score.py` warns "needs blind judging" for any title without one, and scores it on quality alone until then.
- **Old games:** Alvin probably won't want video games from before 2010, but asked not to remove them. They stay eligible and lose 1 point per decade before 2010 (`age_cut` in `model.py`; the size is an assumption, so check it once he rates some). Full remakes count as new. Ports and remasters that keep the old look count from their original year: add them to `ORIG_YEAR`. His own ratings of games from 2007 or earlier are ignored as nostalgia (`CHILDHOOD`), and Skyrim and Skyward Sword count half (`HALF`).
- **Popularity:** Alvin asked for quality to count rating and popularity. For video and board games it does (`pop` in `data/public.json`, `USE_POP` in `model.py`): the number of raters compared with titles of the same age. It clearly helped for board games (match 0.49 to 0.53) and barely for video games (0.43 to 0.44). It's off for TV (no help) and movies (it pointed the other way: he rates widely seen films lower than expected). Retest all four when many new ratings arrive.
- **Public scores:** new picks and newly rated titles need an entry in `data/public.json`: look the numbers up (where: `pool/README.md`), then run `python3 pool/public_scores.py NEW.json`. Titles without one count as average quality, and `score.py` lists them.
- **What he wants from it:** Alvin said on December 25, 2026 that the exact score matters less than a good ranking, so that what he plays or watches next is something he likes. Judge changes by whether the top picks are better, not by the typical miss.
- **Groups, not ranks, set by relative score:** Best bets are at least one standard deviation above their own top 50's average, Strong is above average, Worth a look is the rest, plus 3 wildcards per list drawn at random from below the top 50. The wildcards change each quarter and show what the ranking misses. Don't replace them with better-looking picks, because then they'd stop being a fair test.
- **Travel:** `blind/cities.tsv` holds blind scores for visited and new cities. Tier cutoffs follow the shares he gave out himself (S is 5 of 63).
- `predlog.py` saves every prediction with its date in `data/predictions.csv`. If the scoring method changes, bump `METHOD` there. Never edit old rows.
- If a retest changes the numbers or the method, update `METHOD.md` (the full version, with the table of test results) and the short notes in `scripts/template.html` too. Keep the IMDb line in both.
- **The site shows every scored pick** (`data/all_ranked.json`), not only the top 50. The top 50 still sets the groups, the wildcards and ✨ New, and everything below it sits under a line. So every candidate needs a full write-up, genre, picture and links, not just the ones near the top.
- **Popup buttons:** App Store and Steam pages come from `check/evidence.json`, Board Game Arena pages from `data/bga_names.json` (the `name` next to `display_name_en` in the catalog; add every new BGA pick). `assemble.py` lists any that are missing. Check that a new App Store entry is the right game: *The Room* once pointed to its sequel. The other buttons open a search.
- **Movie lengths** for the length filter are in `data/lengths.json` (minutes, from the Wikipedia infobox). Add every new movie. `assemble.py` lists the ones without a length, and the filter leaves those out.
- **Page extras, built by `assemble.py`:** genres for the filter (`genres.py`, from each pick's tag; the build stops if a pick has no genre), ✨ New (`extras.py` compares the current top 50 with the last one logged before the newest ratings came in, so always run `score.py` before `assemble.py`; `data/updates.json` remembers when that was), and the picks closest to each rated title (from `blind/`). A rated title or visited city without a row in `blind/` finds fewer or no close picks, so include newly rated titles when you run a blind judge.
- Read `warnings`. "Needs blind judging" means the title has no row in `blind/`. Don't ignore warnings.

## 4. Backfill any category in `short` back to 50
Add new candidates to `scripts/more_games.py`, `more_media.py` or `more_travel.py`, following the existing format. Write a few more than needed, since only the top 50 by score are kept. Every new pick must follow Alvin's rules:
- **Nothing he's already rated.** This is checked automatically.
- **No DLC and no board game expansions.** Standalone sequels are fine.
- **TV:** no show with more than 3 seasons already released. Put the season count in the tag ("· 2 seasons"); `score.py` refuses to build otherwise.
- **Platforms:** Switch picks must be on Switch or Switch 2. iOS picks must be on iOS. "Other" picks must not be on Switch or iOS. He doesn't play on PC or PS5, but a general list is fine.
- **BGA picks** must be in Board Game Arena's catalog. The catalog is embedded in any `boardgamearena.com/gamepanel?game=hive` page as `"display_name_en"`, and beta games should be tagged "BGA (beta)".
- **Ignore** player count, group size and streaming services.
- **Travel:** food counts double, but a true S tier must be strong across many criteria. A new city also needs a blind row in `blind/cities.tsv`. No US cities, and nowhere he has visited.
- **Taste notes** are in `data/ratings.md` under `## TASTE`. They include penalties for reading-heavy games, horror, soulslike and slow pacing, and boosts for deduction, originality and puzzle density.
- The `comps` and adjustment numbers in the pick files are left over from the old method and no longer affect scores. New entries still need them to load, so use one plausible comparison and 0.
- **Never copy picks from Muse.**
- **Verify** every new pick's platform, year and season count. `python3 check/facts.py --todo` lists the lookups, and the proof goes in `check/evidence.json` (how: `check/README.md`). The page won't build until every pick is proven. Drop anything you can't prove.
- **Photos and awards:** add Wikipedia titles to `more_meta.py` (`WIKI_OVERRIDE` / `NO_PAGE`) and BGG IDs and honors to `more_meta.BGG`. For travel, add `WIKI_TRAVEL` and `EXTRA` entries in `more_travel.py`.
- **Pictures:** add entries to `data/images.json` (see "Pictures" below).
- Write `why` and `risk` as plain, specific sentences, and don't overclaim awards or rankings.

Re-run step 3 until `short` is empty and `warnings` is empty.

## 5. Check, ship, report
- If `scripts/template.html` changed, check it at phone width too (390px): four tabs (Travel, Games, Board, Watch, plus Saved) with icon and word at the bottom of the screen on phones and at the top on computers, where tapping the current tab again goes to the top, a bar above the list with the list switch, the view switch (always with words, never icons alone; Travel has the same two switches as the rest, List / Map and Recs / Rated, and Rated is his tier list on a page of its own, not on a map) and one Filter button, which hides on the way down and returns on the way up, a filter sheet (sort, genre, length, seasons, year, score; month and tier for travel) whose choices show above the list with an x each, a sideways swipe on a list for the next list, tap targets of about 44px, 20 picks and then a "Show more" button, search that covers every list and his own ratings, the top pick as a big picture card, a small cover on every card (a letter tile if there's no picture), popup photos that run edge to edge and fade out under the title, tiers shown by card tint with no headings and no outlines, thin rings for predictions and solid badges for his own ratings, line icons instead of emoji, dark mode that follows the device until he taps the button, few words (Alvin finds wordy UI annoying), nothing said twice (he had these removed on December 24, 2026: the platform on a card when the tab already says it, score badges on each Rated row, number boxes and bars on Rated, the section tag in a popup opened from its own list, stock sentences under "See the math", the Wikipedia summary, dishes in the Eat text that already have a photo, "the formula says" in the Hyped box, and the long method text, now in `METHOD.md`), popup details folded under "See the math", two useful buttons right under the reason in the popup (Where to watch and Trailer, App Store, Nintendo store, Steam, Play on BGA, How to play, Map and Flights), the messages for Claude folded under "Tell Claude", a slim bar at the bottom of the popup (previous, Save, next) that never covers anything, three genre shortcuts next to Filter that replace each other, movie length on the card, a short guide with only two items, New and Best bet, that shows until he taps Got it (`hint` in `alvin-recs2`), a link preview and icon (`preview.png` and `icon-180.png`, drawn by `scripts/mkpreview.py`), map clusters that zoom on tap (country shapes are in `scripts/world.json`, built by `mkworld.js`, and need no outside map service), a Saved tab that only shows once something is saved (kept in the browser as `alvin-saved`; don't change that format, or he loses his list), a swipe or arrow key to the next pick in the popup (on the photo, a swipe changes the photo), the list landing on the pick he ended on, and a popup that closes by the X, a tap above it, a swipe down, or the back button.
- Run `python3 check/run.py`. It checks the facts, builds the page, checks the lists and tests the page on phone and computer screens (about 3 minutes; setup in `check/README.md`). Fix what fails. Don't push around it, and don't loosen a test to make it pass.
- Commit with a message summarizing the new ratings, the dropped picks and the added picks. Push to `main`. GitHub Pages redeploys automatically.
- **Keep the empty `.nojekyll` file at the top of the repo.** GitHub Actions has been blocked for Alvin's account since December 22, 2026, and without this file Pages needs Actions to run a Jekyll build, so the site would stop publishing. No run shows in the Actions tab; check the live site instead.
- Run `python3 export_csv.py` (in `scripts/`) to rebuild `data/claude-recs.csv`. It lists every scored title in rank order per category, including the "probably not for you" titles merged in by score. Alvin asked for the full ranking, so don't cut it to 50. A new "probably not for you" game needs an entry in `SKIP_LIST` in that script. Upload it to Alvin's Google Drive as `claude-recs.csv`, in the same folder as `alvin-all-rankings.csv` (raw CSV, no conversion to Sheets). Drive can't replace a file's contents, so upload the new file first, then trash the old `claude-recs.csv`. The connector created it, so it's allowed to.
- Also update the claude.ai artifact copy (slug `4c4d31ec-a680-4ada-971c-2ffabbfa3632`, title "Claude Recs for Alvin") with the new `index.html`, if the artifact tools are available.
- Report to Alvin: how last quarter's predictions did, how many new ratings came in, which picks dropped out (rated or visited), which new picks were added, how many candidates were screened, and anything you couldn't verify.

- **Design traps:** don't animate `#out` itself: Chrome then keeps old colors and ignores taps when a popup opens mid-slide. The slide runs on a fresh layer inside it. Every picture goes through `pic()`, so it shimmers while loading, fades in once, and is dropped if it fails. The popup's tint is the cover itself, blurred, because most picture sites don't let a page read their pixels.

## Monthly platform check (the 15th)
Alvin asked on December 23, 2026 for a monthly look at which platforms the games are on. It changes lists only when a platform really changed. No rescoring for its own sake, no new candidates, nothing outside the three game lists.
1. `python3 check/platforms.py` looks up all Switch, iOS and Other picks in Nintendo's and Apple's stores. It takes about 20 minutes, so run it in the background and wait, or run it again if it gets cut off: it carries on. If it says the lookups can't be trusted, change nothing and tell him.
2. **Confirm every change by hand** before acting: same developer or publisher, same game (not a sequel, a remake or a namesake), and really out, not just announced. Nintendo's search is the European store, so for a move also check that it's sold in the US if you can.
3. Act on it, in the pick files (`grep -n "^TITLE|" scripts/wide_games.py`, or the title in `candidates.py` / `more_games.py`):
   - Other, now on Switch: change the list to `switch` and the "PC only" part of the tag to `Switch` (or `Switch 2` if it's only on that).
   - Other, now on iOS: change the list to `ios` and the tag to `iOS` (`iPad only` if so). The App Store id comes from the evidence.
   - iOS, removed from the App Store: move it to `switch` if it's sold there, otherwise to `other`.
   - Switch, gone from Nintendo's store: only tell him. It may be a glitch or a renamed listing.
   - Tagged Switch 2, but now on the original Switch too: fix the tag.
4. `python3 check/platforms.py --accept "Title"` saves the new proof. Then `cd scripts && python3 score.py && python3 assemble.py`, `python3 check/run.py`, and the shipping steps in 5 (push, CSV to Drive, artifact copy). Compare `data/all_ranked.json` with the old one: only the moved games should differ, apart from wildcards in a new quarter. If a list falls below 50, refill it only from picks that are already proven.
5. If nothing changed, push nothing.
Not covered: Board Game Arena's catalog, which the sandbox can't reach.

## Pictures
Addresses live in `data/images.json`, and `scripts/assemble.py` attaches them to each pick. A pick with no entry falls back to Wikipedia, so a missing entry never breaks the build. `assemble.py` prints the picks that only have Wikipedia pictures. Every quarter, add entries for new picks.

| Key | For | Source | How to get it |
|---|---|---|---|
| `bgg` | Board, BGA | BoardGameGeek box art and banner | Needs Chrome. Open a BGG page and read the `cf.geekdo-images.com` addresses (`previewthumb` and `itemheader` sizes). The signature in the address is per size, so it can't be made up. |
| `steam` | Games | Steam header and 3 screenshots | Needs Chrome, on a store.steampowered.com tab: `api/appdetails?appids=ID`. Check the app name and year by hand: search returns sequels (TOEM gave TOEM 2, N++ gave NBA 2K27). |
| `ios` | iOS games not on Steam | App Store id | The page looks up the pictures itself (`itunes.apple.com/lookup?id=`). **Also use this lookup to confirm an iOS pick is really sold there.** Hexcells Infinite was wrongly listed on iOS until this check. |
| `steam_cover` | Games | Steam's portrait cover, for the cards. Only games whose cover isn't at the usual `ID/library_600x900.jpg` need an entry | Needs Chrome, on a Steam tab: `IStoreBrowseService/GetItems/v1` with `"include_assets":true`, field `library_capsule`. Up to about 60 games a call. |
| `tv_poster` | TV | TVmaze poster, `folder/number`, keyed by show id | `api.tvmaze.com/shows/ID`, field `image.medium`. About 2 shows a second at most. |
| `tv` | TV | TVmaze show id (CC BY-SA) | `api.tvmaze.com/search/shows?q=`. Check the country and year: "Crashing" returns the US show. |
| `anime` | Anime films | AniList id | Search on anilist.co. |
| `travel` | Travel | Hand-picked Wikimedia Commons photos: `[file, artist, licence]` | Search Commons and look at every photo before adding it. Search results are often the wrong place. |
| `food` | Travel | `[dish, Wikipedia title]` | Use only titles whose lead photo shows the dish, not an animal or a plant. |

Movies other than anime use the Wikipedia poster. IMDb pictures aren't used because its terms don't allow automated collection. TMDB would add stills but needs a free API key from Alvin, stored as a GitHub Actions secret and never pasted in chat.
BoardGameGeek and Steam can't be looked up by the live page or from the sandbox, only from a browser tab on their own site. If Chrome isn't available, skip them and say so in the report.
