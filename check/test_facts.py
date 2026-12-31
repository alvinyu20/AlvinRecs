"""The fact checker has to catch the kinds of mistakes that really happened. Run by check/run.py."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from facts import check, same
D = datetime.date(2026, 12, 22)
game = lambda **k: {"games": {"X": {"checked": "2026-12-22", "wiki_years": [2020], **k}}, "tv": {}, "movies": {}, "board": {}}
show = lambda **k: {"games": {}, "movies": {}, "board": {}, "tv": {"X": {"year": 2020, "aired": 2, "status": "Ended", "checked": "2026-12-22", **k}}}
def kinds(lst, ev, tag="", y=2020, known={}): return {b[3] for b in check({lst: [{"t": "X", "tag": tag, "y": y}]}, ev, known, D)}
app = [[1, "X", 2020, ""]]; sw = [["X", "Nintendo Switch", 2020]]
T = [
 ("a clean Switch pick passes", kinds("switch", game(eshop=sw)), set()),
 ("on the iOS list, not in the App Store (Hexcells Infinite)", kinds("ios", game(wiki_platforms=["PC"])), {"platform"}),
 ("on the Other list, sold on iOS (The Roottrees Are Dead)", kinds("other", game(wiki_platforms=["PC", "iOS"], app=app)), {"platform"}),
 ("on the Other list, sold on Switch (Taiji)", kinds("other", game(eshop=sw)), {"platform"}),
 ("only announced for Switch, so still Other (StarVaders)", kinds("other", game(eshop=[["X", "Nintendo Switch", 2027]], wiki_platforms=["PC", "Switch"])), set()),
 ("out later this month", kinds("switch", game(eshop=[["X", "Nintendo Switch", 2026, "2026-12-30"]])), {"platform"}),
 ("not out on Switch yet", kinds("switch", game(eshop=[["X", "Nintendo Switch", 2027]])), {"platform"}),
 ("iPad only, tag doesn't say so", kinds("ios", game(app=[[1, "X", 2020, "", "iPad"]]), "iOS · puzzle"), {"ipad"}),
 ("on Switch and iOS, but only on one list (Brotato)", kinds("switch", game(eshop=sw, app=app)), {"both"}),
 ("on both lists", {b[3] for b in check({l: [{"t": "X", "tag": "", "y": 2020}] for l in ("switch", "ios")}, game(eshop=sw, app=app), {}, D)}, set()),
 ("the app is another game with the same name", kinds("switch", game(eshop=sw, app=app), known={"ios|X": {"both": "why"}}), set()),
 ("Steam page of another game (Grindstone)", kinds("ios", game(app=app, steam=[1, "Y", 2020])), {"steam"}),
 ("wrong year", kinds("switch", game(eshop=sw), y=2017), {"year"}),
 ("no lookup yet", kinds("switch", {"games": {}, "tv": {}, "movies": {}, "board": {}}), {"missing"}),
 ("season count out of date (Weak Hero)", kinds("tv", show(), "Korea · 1 season"), {"seasons"}),
 ("over the season limit", kinds("tv", show(aired=4), "HBO · 4 seasons"), {"limit"}),
 ("still running, checked long ago", kinds("tv", show(status="Running", checked="2026-05-01"), "HBO · 2 seasons"), {"stale"}),
 ("a confirmed exception is allowed", kinds("tv", show(), "Korea · 1 season", known={"tv|X": {"seasons": "why"}}), set()),
 ("board game expansion", {b[3] for b in check({"board": [{"t": "X", "y": 2020}]}, {"board": {"X": {"name": "X", "year": 2020, "expansion": True}}}, {}, D)}, {"expansion"}),
 ("a US city", {b[3] for b in check({"travel": [{"t": "Boise", "country": "USA"}]}, {}, {}, D)}, {"country"}),
] + [(f"{a} / {b}", same(a, b), w) for a, b, w in (("Hades", "Hades II", False), ("Hades", "Hades: Switch Edition", True), ("Slice & Dice", "SLICE", False), ("Returnal", "Returnal™", True), ("Slay the Spire 2", "Slay the Spire", False), ("Mina the Hollower", "Mina the Hollower - Nintendo Switch™ 2 Edition", True))]
bad = [(n, got, want) for n, got, want in T if got != want]
for b in bad: print("FAILED:", *b)
print(f"{len(T) - len(bad)} of {len(T)} fact checker tests passed"); sys.exit(bool(bad))
