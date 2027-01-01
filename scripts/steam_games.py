"""Games from the Steam sweep of December 26, 2026: every game with 90%+ positive reviews and 1,000+ reviews was scored, and these reached a top 50.
Everything else that was scored, and why it isn't here, is in pool/steam_scored.csv, which swept.py puts in the site's search. How to repeat it: pool/README.md.
Line format as in wide_games.py: title | year | platform list | tag | comps | adj | why | risk"""
from wide_media import P
GAMES = []
def add(txt):
    for ln in txt.strip().splitlines():
        t, y, plat, tag, comps, adj, why, risk = [x.strip() for x in ln.split("|")]
        GAMES.append(dict(t=t, y=int(y), plat=plat, tag=tag, comps=P(comps), adj=float(adj), why=why, risk=risk))
add("""
Portal|2007|switch|Switch · in the Companion Collection · first-person puzzle|Portal 2:1|0|The short, sharp original. One gun, two holes, and rooms that keep teaching you to think sideways.|You've already played Portal 2, which is bigger, so some of the surprise is gone.
Big Walk|2026|switch|Switch 2 · also PC · co-op puzzle exploration|Untitled Goose Game:1|0|A big open world to wander, talk and solve puzzles in with friends, from the makers of Untitled Goose Game.|It's built for playing online with friends.
Factorio|2020|switch|Switch · also PC · factory-building strategy|Baba Is You:1|0|You automate everything, then find the one belt that slows it all down. Each fix opens the next puzzle.|It eats evenings, and it's fiddlier on a controller than with a mouse.
PEAK|2025|switch|Switch 2 · also PC · co-op climbing|Celeste:1|0|A scout troop climbs a mountain by planning every grip and sharing stamina. The mountain changes daily.|It's much better with friends than alone.
PRAGMATA|2026|switch|Switch 2 · also PC, PS5, Xbox · sci-fi action-adventure|The Last of Us:1|0|You shoot and hack at the same time: solve a small grid puzzle to open up a robot, then fire.|It's a third-person shooter at heart.
Bloons TD 6|2018|switch|Switch · also PC, iOS · tower defense strategy|Into the Breach:1|0|Monkeys pop balloons, with a huge number of towers, maps and upgrades behind the silly look.|It has in-game purchases, and late rounds are mostly watching.
Among Us|2018|switch|Switch · also PC, iOS · social deduction party game|Overcooked 2:1|0|Pure deduction and lying, in rounds of about ten minutes.|You need a group, and it's only as good as the people in it.
MECCHA CHAMELEON|2026|switch|Switch 2 · also PC · hide-and-seek party action|Overcooked 2:1|0|Hide-and-seek where you paint your own body to match the wall behind you.|Online with other people only.
Brotato|2023|switch|Switch · also PC, iOS · arena shooter roguelike|Vampire Survivors:1|0|A potato with six weapons. Waves are under two minutes, with real build decisions in between.|Vampire Survivors was a 5 for you, and this is in the same family.
Vampire Crawlers: The Turbo Wildcard from Vampire Survivors|2026|switch|Switch · also PC · deckbuilder roguelike|Slay the Spire:1|0|The Vampire Survivors team made a deckbuilder: first-person dungeons and card chains that you play at full speed.|You gave Vampire Survivors a 5, though this one plays more like a card game.
Öoo|2025|switch|Switch · also PC · puzzle platformer|Animal Well:1|0|You're a caterpillar who can only place bombs, and the whole game is finding out what that lets you do.|It's short.
Devil May Cry 5|2019|switch|Switch 2 · also PC, PS5, Xbox · stylish action|Hades:1|0|One of the deepest combat systems in action games, with three very different characters.|The story is thin, and mastering it takes practice.
Order of the Sinking Star|2026|switch|Switch 2 · also PC · puzzle adventure|Baba Is You:1|0|Over 1,000 connected puzzles from the director of Braid and The Witness, with heroes whose rules start to mix.|It's enormous, and all of it is block-pushing puzzles.
Resident Evil 4 Gold Edition|2023|switch|Switch 2 · also PC, PS5, iOS · survival action remake|The Last of Us:1|0|The 2023 remake of a classic: tense fights, smart upgrades and great pacing.|It's horror, which usually costs a game points with you.
Dispatch|2025|switch|Switch · also PC, PS5 · superhero comedy, narrative|Papers Please:1|0|You run a call desk for washed-up heroes: send the right one to each emergency, then live with it.|There's more watching and choosing than playing.
DOOM Eternal|2020|switch|Switch · also PC, PS5, Xbox · FPS|Neon White:1|0|A shooter that works like a fast puzzle: each enemy has a right answer, and standing still kills you.|It's intense and gory, and it looks softer on Switch.
Terraria|2011|switch|Switch · also PC, iOS · 2D survival adventure|Stardew Valley:1|0|Dig, build and fight through a 2D world with a huge amount to find and many good bosses.|It explains little, so expect to use a wiki.
Batman: Arkham Asylum|2010|switch|Switch · also PC, PS, Xbox · stealth action-adventure|Metroid Prime Remastered:1|0|Tight, Metroid-style exploration of one island, with stealth rooms that feel like puzzles.|It's from 2009 and shows its age, mostly in the boss fights.
A Dance of Fire and Ice|2019|switch|Switch · also PC, iOS · one-button rhythm|Crypt of the NecroDancer:1|0|One button, two orbiting planets, and rhythms you can see as shapes in the path.|It's strict: one missed beat restarts the level.
Mark of the Ninja: Remastered|2018|switch|Switch · also PC, PS4, Xbox · 2D stealth platformer|Shogun Showdown:1|0|A stealth game where you can see every sound and sight line, so a perfect run feels like a solved puzzle.|The story is forgettable.
Besiege|2020|switch|Switch · also PC, Xbox · physics engineering puzzle|Tinykin:1|0|Build a ridiculous siege machine, then watch it work or fall apart.|Building is slower with a controller.
SANABI|2023|switch|Switch · also PC · cyberpunk action platformer|Katana Zero:1|0|A grappling-hook arm makes moving feel great, and players often praise the story.|It has long dialogue scenes.
Denshattack!|2026|switch|Switch 2 · also PC, PS5, Xbox · arcade action platformer|Neon White:1|0|Tony Hawk with a train: flip, grind and trick through short levels in a bright, dystopian Japan.|It's on rails, so there's little freedom. Try the free demo first.
Queen's Domain|2026|switch|Switch 2 · also PC · first-person dungeon crawler|Tunic:1|0|A retro fantasy island full of secrets, where getting around is half the challenge.|Its makers call the combat brutal.
Castle Crashers Remastered|2019|switch|Switch · also PC, PS4, Xbox · co-op beat 'em up|Cuphead:1|0|A funny co-op brawler with light RPG upgrades and a very silly sense of humor.|It repeats itself, and playing alone is much duller.
TCG Card Shop Simulator|2026|switch|Switch · also PC · shop-management strategy|Moonlighter:1|0|Run a card shop: stock shelves, set prices, and open the rare packs yourself.|It gets repetitive once the shop runs itself.
Ultimate Chicken Horse|2016|switch|Switch · also PC, PS4, Xbox · party platformer|Overcooked 2:1|0|Everyone adds one trap to the level, then everyone has to beat it. The level gets nastier every round.|It's for groups.
Minishoot' Adventures|2024|switch|Switch · also PC · twin-stick shooter metroidvania|Tunic:1|0|Old Zelda if Link were a tiny spaceship: an open map, dungeons, upgrades and good shooting.|The story barely exists.
Resident Evil 2|2019|switch|Switch 2 · also PC, PS5, iOS · survival horror action remake|The Last of Us:1|0|One police station that you slowly unlock like a puzzle box while something hunts you.|It's proper horror, and a tense one.
Geometry Dash|2014|ios|iOS · also PC · rhythm platformer|Celeste:1|0|One-tap platforming locked to the music, plus millions of levels made by players.|It's hard, and it's all about retrying.
Plants vs. Zombies|2009|ios|iOS · tower defense strategy|Into the Breach:1|0|Still one of the best-paced strategy games: a new plant or zombie in nearly every level.|The iPhone version is free with ads and in-app purchases, and it's from 2009.
Gunfire Reborn|2021|ios|iOS · also PC · co-op shooter roguelike|Hades:1|0|Hades-style runs as a shooter, with animal heroes and guns that change how you play.|Aiming by touch is hard, so use a controller.
Nubby's Number Factory|2025|ios|iOS · also PC · pachinko arcade roguelike|Balatro:1|0|Balatro's "make the number bigger" idea with a pegboard and a very strange factory.|A lot depends on luck.
Halls of Torment|2024|ios|iOS · also PC · survival action roguelike|Vampire Survivors:1|0|Vampire Survivors with the look and gear of the first Diablo, plus quests that give each run a goal.|You gave Vampire Survivors a 5. Get the Premium version, not the free one.
Backpack Battles|2025|ios|iOS · also PC · inventory puzzle strategy|Balatro:1|0|You shop for items and pack them so they boost each other, then the bags fight on their own.|You don't control the fights.
The Mr. Rabbit Magic Show|2025|ios|iOS · also PC · short escape puzzle|Gorogoa:1|0|Twenty odd little puzzle acts from the Rusty Lake team. It's free.|It's short, and it's creepy in places.
Underground Blossom|2023|ios|iOS · also PC · escape puzzle adventure|Gorogoa:1|0|Each metro station is a small escape room and a piece of one woman's life.|The story means more if you know the other Rusty Lake games, and it's unsettling.
Super Auto Pets|2021|ios|iOS · also PC · auto-battler strategy|Balatro:1|0|Draft a team of pets, line them up, and watch. There's no timer, so it suits short breaks.|You only build the team. The fights play themselves.
Rhythm Doctor|2025|other|PC, Mac · one-button rhythm|Crypt of the NecroDancer:1|0|You hit one button on the seventh beat, and the game finds endless clever ways to mess with that.|It asks for good timing.
Buckshot Roulette|2024|other|PC · tabletop strategy|Inscryption:1|0|Russian roulette with a shotgun, where counting shells and using items makes it a real deduction game.|It's tiny and grim.
The Incident at Galley House|2026|other|PC · deduction mystery|Return of the Obra Dinn:1|0|A 1936 murder you solve through echoes of the past, from the creators of The Roottrees Are Dead.|There's a fair amount of reading.
Megabonk|2025|other|PC · 3D survival action roguelike|Vampire Survivors:1|0|Vampire Survivors in 3D, with jumping, sliding and silly builds.|You gave Vampire Survivors a 5.
MONOMOON|2026|other|PC · puzzle metroidvania|Animal Well:1|0|A tiny open world where what you know, not what you carry, opens the way.|It's brand new, so it's less proven than most picks here.
Dead as Disco|2026|other|PC · early access · rhythm beat 'em up|Sayonara Wild Hearts:1|0|A brawler where every hit lands on the beat of the song.|It's still in early access, so it isn't finished.
Satisfactory|2024|other|PC, PS5, Xbox · 3D factory-building strategy|Outer Wilds:1|0|Factory building in first person on a beautiful alien planet you can explore.|It's a very long game.
Halo: The Master Chief Collection|2019|other|PC, Xbox · FPS collection|BioShock:1|0|Six Halo campaigns in one package, all playable in co-op.|The oldest ones feel old.
Sephiria|2026|other|PC · action roguelike|Hades:1|0|A fast top-down roguelike where arranging your artifacts is a puzzle of its own.|Your bar for roguelikes is high.
Deep Rock Galactic|2020|other|PC, PS5, Xbox · co-op mining shooter|Overcooked 2:1|0|Four dwarves with different jobs dig through random caves, then race back out.|It needs a team. The Switch and iOS game called Survivor is a different one.
Garry's Mod|2006|other|PC · physics sandbox, comedy|Untitled Goose Game:1|0|A toy box with no goals, plus thousands of modes that players made.|There's no game here until you or your friends pick one.
Teardown|2022|other|PC, PS5, Xbox · destruction heist puzzle action|Hotline Miami:1|0|Everything can be broken. You carve your own route, then do the heist in one timed run.|The setup takes longer than the escape.
BeamNG.drive|2015|other|PC · early access · driving sport|Rocket League:1|0|Some of the most convincing car crashes in games, with missions around them.|It's a sandbox more than a game.
Fields of Mistria|2026|other|PC · farming life sim|Stardew Valley:1|0|A farm sim with 90s anime looks, magic and a town worth getting to know.|You gave Stardew Valley a 5.
How to Fish|2026|other|PC · co-op fishing comedy|Dave the Diver:1|0|You're drunk, shipwrecked and learning to fish with physics that hate you.|It's a joke best shared with friends.
Team Fortress 2|2007|other|PC · team FPS|Rocket League:1|0|Nine classes that all play differently, and it's still funny. Free.|It's an old online shooter.
Left 4 Dead 2|2009|other|PC, Xbox · co-op zombie FPS|Overcooked 2:1|0|A hidden director changes each run, so the campaigns stay tense.|It's old, and it's made for four players.
Your Only Move Is HUSTLE|2023|other|PC · turn-based fighter strategy|Into the Breach:1|0|A fighting game played in turns: plan each move, then watch the replay as a stylish fight.|It's mostly for playing against people.
Schedule I|2025|other|PC · early access · crime management strategy|Moonlighter:1|0|Build a drug business from one apartment, with real production lines and suspicious cops.|It's in early access, and the start is slow.
The Artisan of Glimmith|2026|other|PC · logic puzzle|Baba Is You:1|0|Stained-glass logic puzzles across a small world, with rules you learn by doing.|It's calm and nothing but puzzles.
ENA: Dream BBQ|2025|other|PC · surreal adventure|Undertale:1|0|A very strange, very stylish trip where nobody makes sense. Free.|Only the first chapter was out at launch.
Lethal Company|2023|other|PC · early access · co-op horror comedy|Overcooked 2:1|0|You collect scrap from haunted moons with friends, and it's funniest when it goes wrong.|You need friends for it, and it's in early access.
Palworld|2026|other|PC, PS5, Xbox · creature survival adventure|TotK:1|0|Catch creatures, then put them to work in your base. The 1.0 version came out in 2026.|A lot of it is gathering and crafting.
Subnautica 2|2026|other|PC, Xbox · early access · underwater survival adventure|Outer Wilds:1|0|A new alien ocean to explore, build in and be scared by, now with co-op.|It's in early access, so the story isn't finished.
The Message from Deep Space|2026|other|PC · cipher puzzle|Chants of Sennaar:1|0|You translate a message from aliens using only maths and science.|It's text-based, and brand new.
R.E.P.O.|2025|other|PC · early access · co-op horror comedy|Overcooked 2:1|0|Carry fragile loot out of haunted houses with friends, while the physics fight you.|You need friends for it, and it's in early access.
Kerbal Space Program|2015|other|PC, PS, Xbox · space engineering|Outer Wilds:1|0|Build a rocket, crash it, learn some real orbital physics, try again.|It has a steep start.
Database Detective: Minor Crimes Division|2026|other|PC · programming mystery|The Case of the Golden Idol:1|0|You solve crimes by writing database queries.|It's close to work if you write code all day.
Sid Meier's Civilization V|2010|other|PC, Mac · 4X strategy|Into the Breach:1|0|The classic "one more turn" game, and a friendly place to start with Civ.|Games take many hours, and it's from 2010.
Phasmophobia|2020|other|PC, PS5, Xbox · early access · co-op ghost investigation|Overcooked 2:1|0|Work out which kind of ghost haunts a house from the clues it leaves, then get out.|It's horror, it's best with friends, and it's in early access.
Strange Jigsaws|2025|other|PC · jigsaw puzzle|Gorogoa:1|0|Jigsaw puzzles that keep breaking the rules of jigsaw puzzles.|It's short.
Crab Game|2021|other|PC · party action|Overcooked 2:1|0|Free, chaotic rounds of playground games with online strangers.|It's rough and all online.
Zoombinis|2015|ios|iOS · also PC, Mac · logic puzzle|Baba Is You:1|0|Twelve logic puzzles about spotting the hidden rule, each with four levels that get properly hard.|It's a remake of a 90s kids' game, so it looks young and starts easy.
Detective Grimoire|2014|ios|iOS · also PC · point-and-click detective mystery|The Case of the Golden Idol:1|0|Question everyone about a murder in a swamp, then put the detective's thoughts together into conclusions.|You gave Crow Country a 4. Same team, but this one is a light, funny mystery.
Unboxing the Cryptic Killer|2023|ios|iOS · also PC, Mac · two-player co-op puzzle|Portal 2:1|0|Two detectives, one sinister puzzle box. You solve it by describing to each other what you see.|It only works with a second person, and you each need a copy.
Cube Escape: Paradox|2018|ios|iOS · also PC, Mac · escape-room puzzle|Gorogoa:1|0|A detective wakes up in a strange room and has to solve his way out. It ties into a short film.|It's the tenth in its series, so start with the Cube Escape Collection. It's also creepy.
Cube Escape Collection|2020|ios|iOS · also PC, Mac · escape-room puzzle anthology|Gorogoa:1|0|Nine small escape rooms that add up to one odd mystery, inspired by Twin Peaks.|They began as free browser games, so they're simpler than the later Rusty Lake ones.
South Park: The Stick of Truth|2014|switch|Switch · also PC, PS4, Xbox · turn-based comedy RPG|West of Loathing:1|0|You're the new kid in town, and the whole neighborhood is playing at a fantasy war. It looks just like the show.|The jokes are as crude as the show's, and turn-based RPGs have to be great to land with you.
Borderlands 2|2012|switch|Switch · in the Legendary Collection · also PC, PS, Xbox · looter shooter RPG|Hades:1|0|Four classes, endless strange guns and a very funny villain. It's at its best in co-op.|It's from 2012, and it drags when you play alone.
Rusty Lake Paradise|2018|ios|iOS · also PC, Mac · dark puzzle adventure|Gorogoa:1|0|A family island is hit by the ten plagues of Egypt, and each plague brings its own set of puzzles.|It's macabre.
No Case Should Remain Unsolved|2024|switch|Switch · also PC, Mac · deduction|The Case of the Golden Idol:1|0|You rebuild a missing-child case from scattered memories: who said what, and in which order. Everyone lied.|It's nearly all reading, and it's short.
CloverPit|2025|switch|Switch · also PC · slot-machine roguelike|Balatro:1|0|Balatro's rule-breaking applied to a slot machine: stack charms until the odds get silly, and pay your debt or fall.|A lot depends on luck.
The Mermaid Mask|2026|switch|Switch · also PC, Mac · deduction point-and-click|The Rise of the Golden Idol:1|0|A locked-room murder on a strange submarine, with clues you turn over in your hands and a fully voiced cast.|There's a lot of talking. You gave Crow Country a 4: same team, very different game.
DOOM|2016|switch|Switch · also PC, PS4, Xbox · FPS|Neon White:1|0|The one that made shooters fast again: no hiding, just keep moving and keep shooting.|DOOM Eternal ranks higher here, and it looks softer on Switch.
HoloCure - Save the Fans!|2023|other|PC · survival action roguelike|Vampire Survivors:1|0|A free fan game that builds on Vampire Survivors, with lots of characters and builds to try.|You gave Vampire Survivors a 5, and the whole cast is VTubers.
Black Myth: Wukong|2024|other|PC, PS5, Xbox · action RPG|Hades II:1|0|A gorgeous trip through Journey to the West, built around one big boss fight after another.|It's close to a soulslike, and you gave Dark Souls a 4.
Picross Touch|2016|ios|iOS · also PC, Mac · picross logic puzzle|Baba Is You:1|0|Free, with no ads: picture-logic puzzles that never need a guess.|It's plain to look at, and it's nothing but picross.
Samsara Room|2020|ios|iOS · also PC, Mac · escape-room puzzle|Gorogoa:1|0|One room that keeps turning into something else as you solve it. It's free, and a good first taste of Rusty Lake.|It's short and very odd.
""")

# Wikipedia pages, checked December 26, 2026. "Sanabi" and "How to Fish" there are old films, so those two have none.
_W = {"Portal": "Portal (video game)", "PEAK": "Peak (video game)", "PRAGMATA": "Pragmata", "MECCHA CHAMELEON": "Meccha Chameleon",
 "Vampire Crawlers: The Turbo Wildcard from Vampire Survivors": "Vampire Crawlers", "Resident Evil 4 Gold Edition": "Resident Evil 4 (2023 video game)", "Resident Evil 2": "Resident Evil 2 (2019 video game)",
 "Dispatch": "Dispatch (video game)", "DOOM Eternal": "Doom Eternal", "Mark of the Ninja: Remastered": "Mark of the Ninja", "Besiege": "Besiege (video game)", "Castle Crashers Remastered": "Castle Crashers",
 "Plants vs. Zombies": "Plants vs. Zombies (video game)", "Teardown": "Teardown (video game)", "Your Only Move Is HUSTLE": "Your Only Move Is Hustle", "Schedule I": "Schedule I (video game)",
 "Sid Meier's Civilization V": "Civilization V", "Phasmophobia": "Phasmophobia (video game)", "DOOM": "Doom (2016 video game)", "HoloCure - Save the Fans!": "HoloCure – Save the Fans!",
 "The Mermaid Mask": "Detective Grimoire", "Cube Escape Collection": "Cube Escape", "Samsara Room": "Cube Escape"}
_NONE = {"A Dance of Fire and Ice", "SANABI", "TCG Card Shop Simulator", "The Mr. Rabbit Magic Show", "Underground Blossom", "MONOMOON", "Sephiria", "How to Fish", "The Message from Deep Space", "Database Detective: Minor Crimes Division",
 "Unboxing the Cryptic Killer", "Cube Escape: Paradox", "Picross Touch"}
WIKI = {g["t"]: None if g["t"] in _NONE else _W.get(g["t"], g["t"]) for g in GAMES}
