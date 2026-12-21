# Wikipedia titles for the wide-pool picks (checked against Wikipedia on Dec 21, 2026). Titles not listed use their own name.
import wide_games, wide_media
O = {"The Messenger": "The Messenger (2018 video game)", "Neva": "Neva (video game)", "Tetris Effect: Connected": "Tetris Effect", "BOXBOY! + BOXGIRL!": "BoxBoy! + BoxGirl!",
 "Thumper": "Thumper (video game)", "Dredge": "Dredge (video game)", "Mario Kart 8 Deluxe": "Mario Kart 8", "Severed": "Severed (video game)", "80 Days": "80 Days (2014 video game)",
 "XCOM 2 Collection": "XCOM 2", "Blackbox": "Blackbox (video game)", "Detention": "Detention (video game)", "Prune": "Prune (video game)", "Gunpoint": "Gunpoint (video game)",
 "Marvel's Spider-Man": "Marvel's Spider-Man (video game)", "Pyre": "Pyre (video game)", "Tearaway Unfolded": "Tearaway (video game)", "Gravity Rush Remastered": "Gravity Rush",
 "Mirror Game": "Aynabaji", "Forgotten": "Forgotten (2017 film)", "The Guilty": "The Guilty (2018 film)", "The Body": "The Body (2012 film)", "The Platform": "The Platform (film)",
 "Perfect Strangers": "Perfect Strangers (2016 film)", "Tangerines": "Tangerines (film)", "My Life as a Zucchini": "My Life as a Courgette", "Flow": "Flow (2024 film)",
 "Josee, the Tiger and the Fish": "Josee, the Tiger and the Fish (2020 film)", "A Man Called Ove": "A Man Called Ove (film)", "Silenced": "Silenced (2011 film)",
 "The Call": "The Call (2020 South Korean film)", "Klaus": "Klaus (film)", "WALL·E": "WALL-E", "Like Father, Like Son": "Like Father, Like Son (2013 film)",
 "Happy Together": "Happy Together (1997 film)", "The Way Way Back": "The Way, Way Back", "Bad Genius": "Bad Genius (2017 film)", "Palm Springs": "Palm Springs (2020 film)",
 "Flipped": "Flipped (2010 film)", "Once": "Once (film)", "Begin Again": "Begin Again (film)", "Primal Fear": "Primal Fear (film)", "Ex Machina": "Ex Machina (film)",
 "Captain Fantastic": "Captain Fantastic (film)", "The Salesman": "The Salesman (2016 film)", "Central Station": "Central Station (film)", "Hamnet": "Hamnet (film)",
 "Moon": "Moon (2009 film)", "Trainspotting": "Trainspotting (film)",
 "Mindhunter": "Mindhunter (TV series)", "Stranger": "Stranger (TV series)", "The World Between Us": "The World Between Us (Taiwanese TV series)", "Unbelievable": "Unbelievable (miniseries)",
 "The Haunting of Hill House": "The Haunting of Hill House (TV series)", "Big Little Lies": "Big Little Lies (TV series)", "After Life": "After Life (TV series)", "Big Boys": "Big Boys (TV series)",
 "Flower of Evil": "Flower of Evil (South Korean TV series)", "Mouse": "Mouse (TV series)", "Moving": "Moving (South Korean TV series)", "Mr. Sunshine": "Mr. Sunshine (South Korean TV series)",
 "Goblin": "Guardian: The Lonely and Great God", "Vincenzo": "Vincenzo (TV series)", "The Bad Kids": "The Bad Kids (TV series)", "Reset": "Reset (Chinese TV series)", "Unnatural": "Unnatural (TV series)",
 "Years and Years": "Years and Years (TV series)", "Sharp Objects": "Sharp Objects (miniseries)", "Black Bird": "Black Bird (miniseries)", "Life on Mars": "Life on Mars (British TV series)",
 "Utopia": "Utopia (British TV series)", "Extras": "Extras (TV series)", "Flight of the Conchords": "Flight of the Conchords (TV series)", "The Studio": "The Studio (TV series)",
 "Somebody Somewhere": "Somebody Somewhere (TV series)", "Lessons in Chemistry": "Lessons in Chemistry (miniseries)", "Watchmen": "Watchmen (TV series)", "Ripley": "Ripley (TV series)",
 "The Penguin": "The Penguin (TV series)", "Silo": "Silo (TV series)", "Dark Matter": "Dark Matter (2024 TV series)", "Station Eleven": "Station Eleven (miniseries)", "Poker Face": "Poker Face (TV series)",
 "Feel Good": "Feel Good (TV series)", "Crashing (UK)": "Crashing (British TV series)", "Overcompensating": "Overcompensating (TV series)", "Street Food: Latin America": "Street Food (TV series)",
 "Kingdom": "Kingdom (South Korean TV series)", "Monster (anime)": "Monster (manga)"}
NONE = {"Astral Ascent", "Slice & Dice", "Dawncaster", "Meteorfall: Krumit's Tale", "Can of Wormholes", "The Looker"}
WIKI = {x["t"]: O.get(x["t"], x["t"]) for x in wide_games.GAMES + wide_media.MOVIES + wide_media.TV if x["t"] not in NONE}

# BoardGameGeek honors for the wide-pool board picks, read from BGG on Dec 21, 2026 (wins first, then the main nominations)
_G = "Golden Geek "; _S = "Spiel des Jahres"; _K = "Kennerspiel des Jahres"; _A = "As d'Or "; _O = "Origins Award "
def _h(s):
    out = []
    for x in filter(None, s.split(";")):
        y, r, a = x.split(" ", 2)
        for k, v in (("GG ", _G), ("KSDJ", _K), ("SDJ", _S), ("ASDOR ", _A), ("OR ", _O)):
            if a.startswith(k): a = v + a[len(k):]; break
        out.append((int(y), a, r))
    return out
HONORS = {i: _h(s) for i, s in {
 93: "1996 W SDJ;1996 W Deutscher Spiele Preis", 18602: "2006 W GG Board Game of the Year;2006 W Deutscher Spiele Preis;2006 W SDJ (Complex Game);2007 N ASDOR Game of the Year",
 31594: "2008 R SDJ;2008 N GG Best Gamer's Game", 37111: "2009 N GG Best Gamers' Game;2009 N GG Most Innovative", 46213: "2010 W GG Best Party Game", 84419: "2011 N GG Best Wargame",
 96848: "2012 W GG Best Thematic Game;2012 N GG Best Strategy Game;2012 N GG Most Innovative", 125153: "2015 N GG Board Game of the Year;2015 N GG Best Strategy Game",
 146886: "2014 N GG Best Strategy Game", 155426: "2014 N GG Board Game of the Year;2014 N GG Best Family Game", 172081: "2015 N GG Best Thematic Game;2015 N GG Best Family Game",
 184267: "2020 N GG Heavy Game of the Year;2020 N GG Best Thematic Game", 187645: "2016 W GG Best 2-Player Game;2016 N GG Board Game of the Year;2016 N GG Best Thematic Game",
 209010: "2016 W GG Best Cooperative Game;2016 N GG Board Game of the Year;2016 N GG Most Innovative", 219650: "2025 N GG Heavy Game of the Year;2025 N GG Best Cooperative Game;2025 N GG Best Thematic Game",
 227935: "2022 N GG Medium Game of the Year;2022 N GG Best Thematic Game", 229853: "2018 N GG Board Game of the Year;2018 N GG Best Strategy Game",
 240980: "2022 N GG Best Party Game;2022 N GG Most Innovative;2022 N GG Medium Game of the Year", 242705: "2022 N GG Heavy Game of the Year;2022 N GG Best Cooperative Game",
 244711: "2019 R KSDJ;2018 N GG Best Strategy Game", 247763: "2020 R KSDJ;2018 N GG Board Game of the Year", 253344: "2019 N GG Best Cooperative Game;2019 N GG Best Thematic Game",
 256680: "2022 W GG Best Cooperative Game;2022 N GG Best Thematic Game;2022 N GG Most Innovative", 264220: "2019 N GG Board Game of the Year;2021 N ASDOR Expert Game of the Year;2019 N GG Best Thematic Game",
 271055: "2020 N GG Best Thematic Game", 273814: "2023 N GG Best Cooperative Game;2023 N GG Best Thematic Game", 277659: "2021 W GG Best Solo Game;2021 N GG Best Thematic Game",
 281474: "2022 N GG Best Cooperative Game", 285774: "2019 N GG Board Game of the Year;2019 N GG Best Cooperative Game;2019 N GG Best Card Game", 286063: "2024 N GG Best Cooperative Game;2024 N GG Best Thematic Game",
 290484: "2021 N GG Best Cooperative Game", 291453: "2022 W OR Best Card Game;2022 N SDJ", 306735: "2020 W GG Best Solo Game;2021 W International Gamers Award, Solo",
 311988: "2022 N GG Best Cooperative Game;2022 N GG Best Thematic Game", 319910: "2022 N GG Best 2-Player Game", 325494: "2022 N GG Best Cooperative Game;2022 N GG Most Innovative",
 329845: "2021 N GG Best Party Game", 337627: "2023 N GG Heavy Game of the Year;2023 N GG Most Innovative", 338960: "2024 W GG Best Solo Game;2024 N GG Medium Game of the Year;2024 N GG Best Cooperative Game",
 350933: "2024 N KSDJ;2022 N GG Medium Game of the Year", 351913: "2022 N GG Heavy Game of the Year", 354570: "2022 W GG Best Wargame;2022 N GG Best 2-Player Game",
 356080: "2025 N GG Heavy Game of the Year;2025 N GG Best Cooperative Game", 358661: "2024 N GG Heavy Game of the Year;2024 N OR Best Heavy Strategy Game", 364655: "2023 N GG Best Cooperative Game",
 367041: "2023 N GG Heavy Game of the Year", 367150: "2024 N GG Best 2-Player Game;2024 N GG Best Wargame;2024 N OR Best Heavy Strategy Game", 371330: "2025 N GG Heavy Game of the Year",
 375459: "2025 N GG Heavy Game of the Year;2025 N GG Best Thematic Game", 379629: "2023 N GG Light Game of the Year", 381248: "2025 N GG Best Cooperative Game;2025 N GG Best Thematic Game",
 381249: "2023 N GG Light Game of the Year", 390092: "2024 N KSDJ;2023 N GG Medium Game of the Year;2023 N GG Most Innovative", 393325: "2024 N SDJ;2025 N ASDOR Game of the Year;2024 N GG Light Game of the Year",
 399941: "2024 N GG Medium Game of the Year", 400366: "2024 N OR Best Light Strategy Game", 400602: "2026 W ASDOR Expert Game of the Year;2024 N GG Heavy Game of the Year",
 402111: "2025 N ASDOR Initiated Game of the Year", 413246: "2025 W SDJ;2024 N GG Light Game of the Year;2024 N GG Most Innovative", 420087: "2024 W GG Best Party Game;2024 W OR Best Party Game;2025 N SDJ",
 421006: "2024 W GG Best 2-Player Game;2024 N GG Medium Game of the Year;2024 N GG Best Thematic Game", 424981: "2025 N GG Medium Game of the Year;2025 N GG Best Cooperative Game;2025 N GG Most Innovative",
 429293: "2024 W GG Best Cooperative Game;2024 N GG Medium Game of the Year", 436217: "2025 W GG Medium Game of the Year;2025 W GG Best Cooperative Game;2025 W GG Best Thematic Game",
 440540: "2026 R SDJ;2026 N ASDOR Initiated Game of the Year;2025 N GG Light Game of the Year"}.items()}
BGG = {t: (i, HONORS.get(i, [])) for t, i in {**wide_media.BGA_IDS, **wide_media.BOARD_IDS}.items()}
