"""Genre chips for every list. Genres come from each pick's tag; ADD fills in what a tag doesn't say.
assemble.py stops if a pick has no genre, so add a word to RULES or a line to ADD when that happens."""
import re
GAMES = {
 "Puzzle": r"puzzle|sudoku|logic|escape|hidden-object|perspective|diorama|sliding|word",
 "Mystery": r"deduction|detective|mystery|investigation|courtroom|cipher",
 "Roguelike": r"rogue",
 "Cards": r"deckbuild|\bcard|solitaire",
 "Metroidvania": r"metroidvania",
 "Platformer": r"platform(?! fighter)|runner|3D movement|climbing",
 "Action": r"action(?!-)|action-adventure|shooter|FPS|beat 'em|fighter|shoot 'em|parry|stealth|samurai|western|open.world(?! puzzle| investigation)|arcade|immersive sim|boss",
 "Adventure": r"adventure|Zelda|exploration|point-and-click|survival|companion|fishing|meta genre",
 "RPG": r"RPG|dungeon crawler",
 "Strategy": r"strategy|tactic|city-builder|4X|chess|traffic|transit|engineering|programming",
 "Story": r"narrative|interactive|visual novel|drama|storybook|FMV|footage|video-search|cinematic|thriller",
 "Sports & music": r"racing|soccer|skate|rhythm|sport|pool|musical",
 "Cozy & funny": r"life sim|cozy|comedy|parody|photo",
}
SCREEN = {
 "Drama": r"drama|dramedy|melodrama|coming.of.age|slice of life",
 "Comedy": r"comedy|dramedy|comedies|mock|rom-?com|satire|farce|sketch|con artists",
 "Animation": r"anim|Pixar|stop-motion",
 "Thriller": r"thriller|survival|spy|horror|conspiracy|heist|zombie",
 "Mystery": r"mystery|detective|whodunit|twist|puzzle|noir|investigation|cat-and-mouse",
 "Crime": r"crime|cop show|mafia|prison|serial-killer|legal|courtroom|con artists|heist|revenge",
 "Romance": r"roman|rom-?com|love",
 "Sci-fi": r"sci-fi|time-|loop|alt-history|near-future|multiverse|dystop|apocalyp|space|\bAI\b|fantasy|fairy|superpower",
 "Coming of age": r"coming.of.age|teen|college|school|first love|underdog",
 "Family": r"family",
 "Docs & food": r"docu|food|true crime|competition",
}
TABLE = {
 "Co-op": r"co-op",
 "Campaign": r"campaign|legacy|story|RPG",
 "Strategy": r"euro|economic|worker placement|4X|strategy|civilization|engine|network|route-building|asymmetric|tactics|dice placement|heavy|programmed",
 "Cards": r"deck|trick|card|poker|climbing|drafting|set collection|skirmish cards",
 "Mystery": r"deduction|mystery|investigation|hidden movement|escape|exploration",
 "Conflict": r"\bwar\b|area (control|majority)|skirmish|combat|siege|boss-battler|horror|battler|tower defense",
 "Two-player": r"2-player|duel",
 "Social": r"party|social|negotiation|traitor|bluff|hidden.role|auction|word|push.your.luck",
 "Puzzle": r"abstract|puzzle|tile|roll.and.write|flip-and|solo|dexterity|classic",
}
RULES = {"switch": GAMES, "ios": GAMES, "other": GAMES, "movies": SCREEN, "tv": SCREEN, "board": TABLE, "bga": TABLE}
ADD = {  # genres the tag leaves out
 "Super Smash Bros. Ultimate": "Action", "Frosthaven": "Co-op", "Oathsworn: Into the Deepwood": "Co-op", "Gloomhaven: Jaws of the Lion": "Co-op",
 "Pandemic Legacy: Season 2": "Co-op", "The 7th Continent": "Co-op", "Imperial Struggle": "Strategy", "1960: The Making of the President": "Two-player",
 "Normal People": "Romance|Drama", "Baby Reindeer": "Drama|Thriller", "Adolescence": "Drama|Crime", "When They See Us": "Drama|Crime", "Dopesick": "Drama", "Say Nothing": "Drama|Crime",
 "Band of Brothers": "Drama", "Breathtaking": "Drama",
 "UFO 50": "Action|Puzzle", "Thumper": "Sports & music",
}
REGION = {
 "East Asia": "China|Taiwan|Japan|South Korea|China (Tibet)|China (SAR)", "Southeast Asia": "Vietnam|Malaysia|Indonesia|Thailand|Cambodia|Myanmar",
 "South Asia": "India|Pakistan|Nepal|Sri Lanka|Bangladesh", "Latin America": "Mexico|Brazil|Peru|Guatemala",
 "Mideast & Caucasus": "Iran|Turkey|Türkiye|Lebanon|Oman|Georgia|Armenia", "Africa": "Ethiopia|Kenya|Tanzania|Senegal|Ghana|South Africa|Algeria|Morocco|France (Indian Ocean)",
 "Central Asia": "Uzbekistan", "Europe": "Spain",
}
def of(lst, p):
    if lst == "travel": return [r for r, cs in REGION.items() if p["country"] in cs.split("|")]
    tag = " · ".join(s for s in p["tag"].split(" · ") if not re.match(r"also |BGA|Weight|no Switch", s))
    g = [k for k, rx in RULES[lst].items() if re.search(rx, tag, re.I if k != "Sci-fi" else 0)]
    return g + [x for x in ADD.get(p["t"], "").split("|") if x and x not in g]
def chips(lst, rows, least=3, most=9):
    n = {}
    for p in rows:
        for g in p["g"]: n[g] = n.get(g, 0) + 1
    return [g for g, c in sorted(n.items(), key=lambda x: -x[1]) if c >= least][:most]
