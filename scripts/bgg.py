# BoardGameGeek IDs and major honors, pulled from BGG on Dec 19, 2026.
# Format: (year, award, "W"=won / "N"=nominated / "R"=recommended list)
GG = "Golden Geek"
BGG = {
 "Sleeping Gods: Distant Skies": (358320, [(2023, GG+" Best Cooperative Game", "N")]),
 "Oathsworn: Into the Deepwood": (251661, [(2022, GG+" Best Cooperative Game", "N"), (2022, GG+" Best Thematic Game", "N")]),
 "Frosthaven": (295770, []),
 "Clank! Catacombs": (365717, [(2022, GG+" Medium Game of the Year", "N")]),
 "Earthborne Rangers": (342900, [(2023, GG+" Best Cooperative Game", "N"), (2023, GG+" Best Thematic Game", "N"), (2023, GG+" Best Solo Game", "N"), (2023, GG+" Most Innovative", "N"), (2023, GG+" Best Artwork & Presentation", "N")]),
 "Radlands": (329082, [(2021, GG+" Best 2-Player Game", "W"), (2021, GG+" Best Artwork & Presentation", "N")]),
 "Betrayal Legacy": (240196, [(2018, GG+" Best Thematic Game", "N")]),
 "So Clover!": (329839, [(2021, GG+" Best Party Game", "W"), (2022, "Spiel des Jahres", "R"), (2021, GG+" Best Cooperative Game", "N"), (2021, GG+" Light Game of the Year", "N")]),
 "Pandemic Legacy: Season 2": (221107, [(2018, "Spiel des Jahres Special Prize", "W"), (2017, GG+" Board Game of the Year", "N"), (2017, GG+" Best Cooperative Game", "N"), (2017, GG+" Best Thematic Game", "N"), (2017, GG+" Best Strategy Game", "N")]),
 "Wavelength": (262543, [(2019, GG+" Best Party Game", "W"), (2019, GG+" Most Innovative", "N")]),
 "SETI: Search for Extraterrestrial Intelligence": (418059, [(2024, GG+" Heavy Game of the Year", "W"), (2024, GG+" Best Thematic Game", "W"), (2025, "Deutscher Spiele Preis", "W"), (2024, GG+" Most Innovative", "N"), (2024, "Origins Award Best Heavy Strategy Game", "N")]),
 "Rebirth": (417197, [(2026, "Kennerspiel des Jahres", "W"), (2026, "As d'Or Game of the Year", "N"), (2024, GG+" Light Game of the Year", "N")]),
 "Imperial Struggle": (206480, [(2020, GG+" Best Wargame", "W"), (2020, "Charles S. Roberts Best Early Gunpowder Era Wargame", "W"), (2020, "Charles S. Roberts Wargame of the Year", "N"), (2020, GG+" Best 2-Player Game", "N")]),
 "The King's Dilemma": (245655, [(2020, "Kennerspiel des Jahres", "N"), (2021, "As d'Or Expert Game of the Year", "N"), (2019, GG+" Most Innovative", "N")]),
 "Hansa Teutonica": (43015, [(2010, GG+" Board Game of the Year", "W"), (2010, GG+" Best Strategy Game", "W"), (2010, "Spiel des Jahres", "R"), (2010, "International Gamers Award, Multiplayer", "N")]),
 "Mind MGMT": (284653, [(2021, GG+" Best Thematic Game", "N"), (2021, GG+" Medium Game of the Year", "N"), (2021, GG+" Most Innovative", "N")]),
 "Welcome to the Moon": (339789, []),
 "The Crew: Mission Deep Sea": (324856, [(2021, GG+" Best Cooperative Game", "W"), (2021, GG+" Medium Game of the Year", "W")]),
 "Tichu": (215, []),
 "Hegemony: Lead Your Class to Victory": (321608, [(2023, GG+" Heavy Game of the Year", "W"), (2023, GG+" Best Thematic Game", "W"), (2023, GG+" Most Innovative", "W")]),
 "Faraway": (385761, [(2024, "As d'Or Initiated Game of the Year", "W"), (2025, "Kennerspiel des Jahres", "N"), (2023, GG+" Light Game of the Year", "N"), (2023, GG+" Most Innovative", "N")]),
 "Just One": (254640, [(2019, "Spiel des Jahres", "W"), (2018, GG+" Best Party Game", "N"), (2018, GG+" Best Cooperative Game", "N")]),
 "Age of Innovation": (383179, [(2023, GG+" Heavy Game of the Year", "N")]),
 "Sherlock 13": (149869, []),
 "The Gang": (411567, [(2025, "Kennerspiel des Jahres", "R"), (2024, GG+" Best Cooperative Game", "N"), (2024, GG+" Best Party Game", "N"), (2024, GG+" Light Game of the Year", "N"), (2024, GG+" Most Innovative", "N")]),
 "Arboretum": (140934, [(2015, GG+" Best Card Game", "N"), (2015, GG+" Best Artwork & Presentation", "N")]),
}
YEAR_FIX = {"Welcome to the Moon": 2021, "Sherlock 13": 2013, "Sleeping Gods: Distant Skies": 2023}
import more_meta
BGG.update(more_meta.BGG)
import wide_meta
BGG.update({k: v for k, v in wide_meta.BGG.items() if k not in BGG})
