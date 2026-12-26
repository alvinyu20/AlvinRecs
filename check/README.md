# Checks before anything goes live

`python3 check/run.py` runs everything and says whether it's safe to push. Setup: `pip install --break-system-packages playwright pandas pillow numpy scipy scikit-learn` (the cloud workspace already has Chrome).

| File | What it does |
|---|---|
| `facts.py` | Compares every pick's platform, year, season count and availability with `evidence.json`. `assemble.py` runs it too and **won't build the page** if a pick is wrong or unproven. |
| `evidence.json` | What the stores and databases said, with the date. Names, years, platforms and season counts only. |
| `known.json` | Claims that are right although a source disagrees, each with the reason. |
| `page_test.py` | Pass/fail tests of the finished page on phone and computer screens. `--shots FOLDER` saves screenshots; look at them if the design changed. |
| `platforms.py` | Monthly: looks up every game pick in the stores again and lists the ones whose platform changed. `facts.py` only rereads saved proof, so it can't see that. |
| `test_facts.py` | Makes sure the fact checker catches the mistakes that really happened. |
| `collect.js`, `read_grid.py`, `import_evidence.py` | Refresh all the evidence at once with Claude in Chrome. Once a year is enough. |

## Proving a new pick
**From the sandbox (best for scheduled runs):** works once Alvin has added these under claude.ai > Settings > Capabilities > allowed domains: `api.tvmaze.com`, `store.steampowered.com`, `api.steampowered.com`, `boardgamegeek.com`, `searching.nintendo-europe.com`, `itunes.apple.com`, `en.wikipedia.org`, `www.dekudeals.com` (prices), `alvinrecs-rate.alvinyu20.workers.dev` (his ratings from the site), `api.themoviedb.org` (streaming). Then fetch the addresses below with `curl`. On December 23, 2026 the first, second, fifth and sixth worked. BoardGameGeek answered with a bot check, so it still needs a browser, and `api.steampowered.com` and `en.wikipedia.org` weren't on the list yet.

**From a chat with Alvin:** `python3 check/facts.py --todo` lists the addresses. Without sandbox access, open them in the **cloud browser** (`mcp__remote-browser__browser_navigate`): it runs on Claude's servers and reached Steam, BoardGameGeek, TVmaze and Apple in December 2026. Don't use WebFetch for this. It can return copies that are months old, which is how season counts go wrong.

Then add an entry to `evidence.json`:

| List | Entry |
|---|---|
| `games` | `{"eshop": [["Title", "Nintendo Switch", 2024]], "app": [[id, "Title", 2020, "seller"]], "steam": [appid, "Name", 2023], "wiki_platforms": ["PC", "Switch"], "wiki_years": [2023], "checked": "2027-01-03"}`. Leave out what doesn't apply. Add the exact date as a 4th value to an `eshop` entry that isn't out yet, and `"iPad"` as a 5th to an iPad-only app. |
| `tv` | `{"name", "id", "year", "aired": seasons that have premiered, "coming", "status", "checked"}` from TVmaze |
| `movies` | `{"years": [2023, 2024], "checked"}`: festival and cinema years |
| `board` | `{"id", "name", "year", "bga": "public" or "beta", "checked"}`. With a BGG id in the pick files, `import_evidence.py` fills id, name and year from the ranking file without a browser. |

- An App Store page is the only proof for iOS. Wikipedia also lists games that Apple has since removed.
- "Other" means he can't play it on Switch or iOS, so those picks are checked for both. When a game comes to Switch, move it.
- If lookups are impossible, 26 running shows go stale on April 21, 2027, and the page won't build after that. The April 3 run is still fine, the July 3 run isn't.
- `git push --dry-run` can't tell you whether you may push when there is nothing to push.
- `stale` means a show is still running and was last checked over 120 days ago. Look at TVmaze again and update `aired` and `checked`.
- Only use `known.json` when you have confirmed the claim somewhere, and write down where. If you can't prove a new pick, drop it.

## First run, December 22, 2026
868 picks. Fixed: four games on the Other list that are sold on Switch (Can of Wormholes, Taiji, The Pedestrian, Understand), 14 wrong or missing years, one season count (Weak Hero has 2), one missing beta label (Azul: Stained Glass of Sintra), Metroid Prime 4 labelled Switch 2 only, and Desktop Dungeons not labelled iPad only. StarVaders comes to Switch on January 14, 2027, and the checker will ask to move it then.
