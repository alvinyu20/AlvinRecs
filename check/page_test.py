"""Tests the built index.html the way Alvin uses it, on a phone and a computer screen:  python3 check/page_test.py [--only "part of a test name"] [--shots FOLDER]
Every test passes or fails by itself. Needs playwright and a Chrome (pip install playwright; the cloud workspace has Chrome).
Outside sites are replaced by stand-ins, so it works offline. Look at the screenshots too when the design changed."""
import asyncio, io, json, os, re, shutil, sys, traceback, hashlib, colorsys, urllib.parse as U
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); URL = "file://" + ROOT + "/index.html"
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
TABS = ["travel", "switch", "ios", "other", "board", "bga", "movies", "tv"]; GROUP = dict(travel="travel", switch="games", ios="games", other="games", board="board", bga="board", movies="watch", tv="watch"); PHONE = dict(has_touch=True, is_mobile=True)
_c = {}
def picture(key, w, h):
    if key not in _c:
        hue = int(hashlib.md5(key.encode()).hexdigest(), 16) % 360 / 360; im = Image.new("RGB", (w, h), tuple(int(255 * x) for x in colorsys.hsv_to_rgb(hue, .5, .8)))
        ImageDraw.Draw(im).ellipse([w * .6, h * .15, w * .8, h * .15 + w * .2], fill=(255, 245, 220)); b = io.BytesIO(); im.save(b, "JPEG"); _c[key] = b.getvalue()
    return _c[key]
async def standins(pg, delay=0):
    async def h(r):
        u = r.request.url
        if u.startswith("file:"): return await r.continue_()
        ok = lambda body, kind="application/json": r.fulfill(content_type=kind, headers={"access-control-allow-origin": "*"}, body=body)
        if delay and ("fonts" not in u): await asyncio.sleep(delay / 1000)
        if "wikipedia.org/w/api" in u: return await ok(json.dumps({"query": {"pages": [{"title": t, "extract": "Summary.", "thumbnail": {"source": "https://upload.wikimedia.org/poster/" + U.quote(t) + ".jpg"}} for t in U.parse_qs(U.urlparse(u).query).get("titles", [""])[0].split("|")]}}))
        if "wikidata.org" in u: return await ok('{"entities":{}}')
        if "api.tvmaze" in u: i = re.search(r"shows/(\d+)", u)[1]; return await ok(json.dumps([{"type": k, "main": True, "resolutions": {"original": {"url": f"https://static.tvmaze.com/{k}/{i}.jpg"}}} for k in ("poster", "background")]))
        if "itunes" in u: return await ok(json.dumps({"results": [{"trackId": int(i), "artworkUrl512": f"https://is1.mzstatic.com/{i}.jpg", "screenshotUrls": []} for i in re.search(r"id=([\d,]+)", u)[1].split(",")]}))
        if r.request.resource_type == "image":
            w, hh = (250, 370) if re.search("/poster/|library_|portrait", u) else (512, 512) if "mzstatic" in u else (300, 320) if "previewthumb" in u else (800, 500)
            return await ok(picture(u, w, hh), "image/jpeg")
        await r.abort()
    await pg.route("**/*", h)

results = []
async def test(name, fn, b, phone=True, net=True, scheme="light", delay=0, size=None):
    if ONLY and ONLY not in name: return
    cx = await b.new_context(viewport=dict(zip(("width", "height"), size or ((390, 844) if phone else (1100, 800)))), color_scheme=scheme, **(PHONE if phone else {}))
    pg = await cx.new_page(); pg.set_default_timeout(8000); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    if net: await standins(pg, delay)
    else: await pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
    try: await fn(pg, cx); assert not errs, errs; ok = None
    except Exception as e: ok = f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else traceback.extract_tb(e.__traceback__)[-1].line}"
    results.append((name, ok)); print("ok    " if ok is None else "FAILED", name, "" if ok is None else "- " + ok, flush=True)
    if SHOTS: await pg.screenshot(path=f"{SHOTS}/{re.sub('[^a-z0-9]+', '-', name.lower())}.png")
    await cx.close()
async def go(pg, tab, wait=500): await pg.goto("about:blank"); await pg.goto(URL + "#" + tab); await pg.wait_for_timeout(wait)
isopen = lambda pg: pg.evaluate("document.querySelector('#dlg').open")
async def close(pg): await pg.click("[data-close]"); await pg.wait_for_timeout(350); assert not await isopen(pg), "popup didn't close"
count = lambda pg, s="#out .card": pg.locator(s).count()
async def pick_tab(pg, t): # the way he gets to a list: the big tab, then the switch inside it
    await pg.evaluate("([g,t])=>{document.querySelector(`#cats [data-t=${g}]`).click();const b=document.querySelector(`#sub [data-c=${t}]`);if(b&&b.getAttribute('aria-pressed')!=='true')b.click()}", [GROUP[t], t])
async def show_all(pg):
    while await count(pg, ".more20"): await pg.click(".more20"); await pg.wait_for_timeout(120)
    await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(350) # the filters are hidden at the bottom of a list, so go back up to them
async def finger(pg, cx, x0, y0, x1, y1):
    cdp = await cx.new_cdp_session(pg); ev = lambda t, p=None: cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if p is None else [dict(x=p[0], y=p[1])]}); await ev("touchStart", (x0, y0))
    for k in range(1, 11): await ev("touchMove", (x0 + (x1 - x0) * k / 10, y0 + (y1 - y0) * k / 10)); await pg.wait_for_timeout(16)
    await ev("touchEnd"); await pg.wait_for_timeout(350)

PHONE_NOW = lambda pg: pg.viewport_size["width"] < 640
async def all_tabs(pg, cx):
    for t in TABS:
        await go(pg, t, 700); shown, total, top, first, w = await pg.evaluate(f"[document.querySelectorAll('#out .card').length,DATA['{t}'].length,document.querySelector('.top .ct').textContent.trim(),DATA['{t}'][0].t,document.documentElement.scrollWidth-innerWidth]")
        assert shown == 20 and total >= 50, f"{t}: starts with {shown} of {total} cards"; assert top == first, f"{t}: top card is {top}, best pick is {first}"; assert w <= 0, f"{t}: page is {w}px too wide"
        assert await count(pg, ".top .pic.in") == 1, f"{t}: top card has no picture"
        assert await pg.evaluate("[...document.querySelectorAll('#cats button')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.t).join()") == GROUP[t], f"{t}: wrong tab is lit"
        small = await pg.evaluate("[...document.querySelectorAll('#cats button,#sub .seg button,#sub .r2 button')].filter(b=>{const r=b.getBoundingClientRect(),i=-parseFloat(getComputedStyle(b,'::after').top)||0;return r.height+2*i<43.5||r.width<34}).map(b=>b.textContent)"); assert not PHONE_NOW(pg) or not small, f"{t}: too small to tap: {small}"
        assert await pg.evaluate("[...document.querySelectorAll('#sub .seg button')].every(b=>b.innerText.trim())"), f"{t}: a switch has no words"
        bar = await pg.evaluate("(()=>{const r=document.querySelector('#cats').getBoundingClientRect();return [Math.round(innerHeight-r.bottom),Math.round(r.width-innerWidth)]})()"); assert not PHONE_NOW(pg) or bar == [0, 0], f"{t}: the tabs should fill the bottom edge {bar}"
        await show_all(pg); keys = await pg.evaluate("[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k)"); assert len(keys) == len(set(keys)) == total, f"{t}: {len(keys)} of {total} cards after Show all"
    await pg.evaluate("scrollTo(0,1e6)"); await pg.wait_for_timeout(300); assert not PHONE_NOW(pg) or await pg.evaluate("document.querySelector('.method').getBoundingClientRect().bottom<=document.querySelector('#cats').getBoundingClientRect().top"), "the bottom tabs cover the end of the page"
filopen = lambda pg: pg.evaluate("document.querySelector('#fil').open")
async def open_filter(pg): await pg.click("[data-fil]"); await pg.wait_for_timeout(350); assert await filopen(pg), "filter sheet didn't open"
async def close_filter(pg): await pg.click("#fl [data-close]"); await pg.wait_for_timeout(400); assert not await filopen(pg), "filter sheet didn't close"
async def filters(pg, cx):
    K = "[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k.split('|')[1]).sort()"
    async def expect(js, what): await show_all(pg); got, want = await pg.evaluate(K), await pg.evaluate(f"{js}.map(p=>p.t).sort()"); assert got == want and got, f"{what}: {len(got)} cards, {len(want)} expected"
    await go(pg, "movies"); await open_filter(pg); await pg.click('[data-f="g|Drama"]'); await pg.click('[data-f="g|Comedy"]'); n = int((await pg.inner_text(".ff .pri")).split()[-1]); await close_filter(pg)
    await expect("DATA.movies.filter(p=>p.g.includes('Drama')||p.g.includes('Comedy'))", "two genres"); assert n == await count(pg), "the button promised a different number"
    await open_filter(pg); await pg.click('[data-f="len|Under 1h40"]'); await pg.click('[data-f="y|2010s"]'); await pg.click('[data-f="min|7+"]'); await pg.click('[data-f="min|7.5+"]'); await close_filter(pg)
    await expect("DATA.movies.filter(p=>(p.g.includes('Drama')||p.g.includes('Comedy'))&&p.len<100&&p.y>=2010&&p.y<=2019&&p.pred>=7.5)", "genre, length, year and score together"); assert await count(pg, ".r2 [data-off]") == 6, "every choice, plus Clear, should show above the list"
    await pg.click('.r2 [data-off="g|Comedy"]'); await expect("DATA.movies.filter(p=>p.g.includes('Drama')&&p.len<100&&p.y>=2010&&p.y<=2019&&p.pred>=7.5)", "after taking Comedy off")
    await pg.click('.r2 [data-off="all"]'); await expect("DATA.movies", "after Clear"); await open_filter(pg); await pg.click('[data-f="g|Drama"]'); await close_filter(pg); await pick_tab(pg, "tv"); await expect("DATA.tv", "filters must not follow him to another list")
    await open_filter(pg); await pg.click('[data-f="sea|1 season"]'); await close_filter(pg); await expect("DATA.tv.filter(p=>/ 1 (season|series)/.test(p.tag))", "one season")
    await go(pg, "travel"); await open_filter(pg); await pg.click('[data-f="month|May"]'); await pg.click('[data-f="tier|S"]'); await pg.click('[data-f="tier|A"]'); await close_filter(pg); await show_all(pg)
    assert await count(pg) > 3 and await pg.evaluate("[...document.querySelectorAll('#out .card')].every(c=>'SA'.includes(DATA.travel.find(p=>'travel|'+p.t===c.dataset.k).tier))"); await pg.click('[data-w="1"]'); await pg.wait_for_timeout(400); assert await count(pg, ".pin") > 0 and await count(pg, ".r2 [data-off]") == 4, "the map should keep the filters"
async def filter_closing(pg, cx):
    await go(pg, "movies")
    await open_filter(pg); await pg.touchscreen.tap(195, 40); await pg.wait_for_timeout(400); assert not await filopen(pg), "tap above"
    await open_filter(pg); await pg.locator("#fil .x").tap(); await pg.wait_for_timeout(400); assert not await filopen(pg), "X"
    await open_filter(pg); await pg.go_back(); await pg.wait_for_timeout(400); assert not await filopen(pg), "back button"; assert await count(pg) == 20, "back left the page"
    await open_filter(pg); await finger(pg, cx, 195, 150, 195, 330); assert not await filopen(pg), "swipe down"
    await open_filter(pg); await finger(pg, cx, 195, 600, 195, 300); assert await filopen(pg) and await pg.evaluate("document.querySelector('#fl').scrollTop") > 50, "the sheet doesn't scroll"
async def search_all(pg, cx):
    R = "[...document.querySelectorAll('#out [data-k]')].map(c=>c.dataset.k)"
    async def look(q): await pg.fill("#q", q); await pg.wait_for_timeout(200); return await pg.evaluate(R)
    await go(pg, "travel")
    if PHONE_NOW(pg): await pg.click("#sBtn")
    assert "tv|Twin Peaks" in await look("twin peaks"), "a TV show can't be found from Travel"; assert "movies|Little Amélie or the Character of Rain" in await look("AMELIE"), "accents get in the way"
    miss = await pg.evaluate("""async()=>{const bad=[],q=document.querySelector('#q'),L=['travel','switch','ios','other','board','bga','movies','tv'];for(const c of L)for(const p of [DATA[c][0],DATA[c][60],DATA[c].at(-1)]){q.value=p.t;q.dispatchEvent(new Event('input'));if(![...document.querySelectorAll('#out .card')].some(e=>e.dataset.k===c+'|'+p.t))bad.push(c+'|'+p.t)}return bad}"""); assert not miss, f"search can't find {miss}"
    mine = await pg.evaluate("Object.keys(RATINGS.board)[0]"); await look(mine); assert mine in await pg.inner_text("#out"), "his own ratings aren't searched"; await look("zzzq"); assert await count(pg, ".empty") == 1
    await look("japan"); await pg.click("[data-all]"); await pg.wait_for_timeout(200); a = await pg.evaluate(R); await pg.click("#out [data-k] >> nth=0"); await pg.wait_for_timeout(500); assert await pg.evaluate(TITLE) == a[0].split("|")[1]; await close(pg); await pg.wait_for_timeout(300); assert await pg.evaluate(R) == a, "the results were gone after closing a pick"
    await pg.evaluate("document.querySelector('#q').blur()"); await pg.click('[data-t="watch"]'); await pg.wait_for_timeout(300); assert await pg.input_value("#q") == "" and await count(pg) == 20, "a tab should leave the search"
async def swept(pg, cx): # every game the Steam sweep scored can be found, even without a write-up (he couldn't find five of them on December 30, 2026)
    d = json.load(open(ROOT + "/data/swept.json", encoding="utf-8")); await go(pg, "travel")
    if PHONE_NOW(pg): await pg.click("#sBtn")
    miss = await pg.evaluate("""([j,r])=>{const bad=[],q=document.querySelector('#q'),look=t=>{q.value=t;q.dispatchEvent(new Event('input'))};
      for(const [k,t] of j){look(t);if(![...document.querySelectorAll('#out [data-k]')].some(e=>e.dataset.k===k))bad.push(t)}
      for(const t of r){look(t);if(![...document.querySelectorAll('#out [data-rough] span')].some(e=>e.textContent===t))bad.push(t)}return bad}""", [[[p["plat"] + "|" + p["t"], p["t"]] for p in d["judged"]], [p["t"] for p in d["rough"]]])
    assert not miss and len(d["judged"]) > 100, f"search can't find {len(miss)}: {miss[:8]}"
    p = next(p for p in d["judged"] if len(p["t"]) < 5 and p["plat"] == "switch"); await pg.fill("#q", p["t"]); await pg.wait_for_timeout(300); assert await pg.evaluate("document.querySelector('#out [data-k],#out .rcard').dataset.k") == "switch|" + p["t"], "the exact name should come first"
    await pg.click("#out [data-k] >> nth=0"); await pg.wait_for_timeout(500); x = await pg.inner_text("#md"); assert f"{p['pred']:.1f}" in x and "double-checked" in x and "undefined" not in x and "NaN" not in x and "Swap it out" not in await pg.evaluate("document.querySelector('#md').textContent"), x; await close(pg)
    p = next(p for p in d["judged"] if p.get("br") == 9); await pg.fill("#q", p["t"]); await pg.wait_for_timeout(300); await pg.click(f"""#out [data-k="{p['plat']}|{p['t']}"]"""); await pg.wait_for_timeout(500); assert "You gave the board game a 9" in await pg.inner_text("#md"), "his board game rating should show on its app"; await close(pg)
    p = d["rough"][0]; await pg.fill("#q", p["t"]); await pg.wait_for_timeout(300); await pg.click("#out [data-rough] >> nth=0"); await pg.wait_for_timeout(500); x = await pg.inner_text("#md"); assert "Rough score" in x and f"{p['pred']:.1f}" in x; await close(pg)
async def sorting(pg, cx):
    await go(pg, "movies"); n = await pg.evaluate("DATA.movies.length"); await open_filter(pg); await pg.click('[data-s="az"]'); await close_filter(pg); a = await pg.evaluate("[...document.querySelectorAll('#out .ct')].map(e=>e.textContent.trim())"); assert await count(pg, ".top") == 0 and len(a) == n and a[0] < a[-1]
    await pg.click('[data-off="sort"]'); await pg.wait_for_timeout(200); assert await count(pg, ".top") == 1
async def swipe_lists(pg, cx):
    H = "document.querySelector('#out .card').dataset.k.split('|')[0]"; seen = []; await go(pg, "travel")
    for _ in range(7): await finger(pg, cx, 330, 600, 120, 606); seen.append(await pg.evaluate(H))
    assert seen == TABS[1:], f"swiping left went {seen}"; await finger(pg, cx, 330, 600, 120, 606); assert await pg.evaluate(H) == "tv", "it should stop at the last list"
    await finger(pg, cx, 80, 600, 300, 604); assert await pg.evaluate(H) == "movies", "swiping right goes back"; await finger(pg, cx, 300, 600, 262, 602); await pg.wait_for_timeout(700); assert await pg.evaluate(H) == "movies" and not await isopen(pg), "a small sideways move must do nothing"
    await finger(pg, cx, 300, 700, 250, 300); assert await pg.evaluate(H) == "movies" and await pg.evaluate("scrollY") > 100, "scrolling must not change the list"; await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(400); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); await finger(pg, cx, 330, 600, 120, 606); assert await pg.evaluate("location.hash") == "#tv" and await count(pg, ".rcard") > 0, "his movie ratings should lead to his TV ratings"
    await go(pg, "travel"); await pg.click('[data-w="1"]'); await pg.wait_for_timeout(300); await finger(pg, cx, 300, 350, 100, 352); assert await count(pg, "#mapbox") == 1, "moving the map must not change the list"
async def tap_again(pg, cx):
    await go(pg, "switch"); await open_filter(pg); await pg.click('[data-f="y|2020–23"]'); await close_filter(pg); await pg.evaluate("scrollTo(0,1400)"); await pg.wait_for_timeout(300); await pg.click('[data-t="games"]'); await pg.wait_for_timeout(1200)
    assert await pg.evaluate("scrollY") < 150 and await count(pg, '[data-off="y|2020–23"]') == 1, "tapping the tab again should go to the top and keep his filters"
async def ratings(pg, cx):
    await go(pg, "board"); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); await pg.click("button.rcard >> nth=0"); await pg.wait_for_timeout(400); assert await count(pg, "#md .card") > 0, "no closest picks"
    await pg.click("#md .card >> nth=0"); await pg.wait_for_timeout(400); await pg.click(".back"); await pg.wait_for_timeout(250); assert await count(pg, "#md .card") > 0; await close(pg)
async def saved(pg, cx):
    await go(pg, "travel"); await pg.click("#out .card >> nth=1"); await pg.wait_for_timeout(300); await pg.click("#sv"); await close(pg); await pg.reload(); await pg.wait_for_timeout(300)
    await pg.click('[data-t="saved"]'); await pg.wait_for_timeout(300); assert await count(pg, ".svd .card") == 1, "saved pick lost after reload"
    await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('alvin-saved'));s.push({c:'tv',p:{...DATA.tv[0],t:'Gone Show'}},{c:'zzz',p:{}},null);localStorage.setItem('alvin-saved',JSON.stringify(s))}")
    await pg.reload(); await pg.wait_for_timeout(300); assert await count(pg, ".svd .card") == 2, "a saved pick that left its list must stay"
    await pg.evaluate("localStorage.setItem('alvin-saved','{bad')"); await pg.reload(); await pg.wait_for_timeout(300); assert await count(pg) > 0, "broken storage broke the page"
async def popup_closing(pg, cx):
    await go(pg, "board"); cdp = await cx.new_cdp_session(pg); await pg.evaluate("scrollTo(0,500)")
    async def show(): await pg.locator("#out .card >> nth=9").tap(); await pg.wait_for_timeout(400); assert await isopen(pg), "popup didn't open"
    async def swipe(y0, y1):
        ev = lambda t, y=None: cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if y is None else [{"x": 195, "y": y}]}); await ev("touchStart", y0)
        for k in range(1, 11): await ev("touchMove", y0 + (y1 - y0) * k / 10); await pg.wait_for_timeout(16)
        await ev("touchEnd"); await pg.wait_for_timeout(350)
    await show(); await pg.touchscreen.tap(195, 40); await pg.wait_for_timeout(300); assert not await isopen(pg), "tap above"
    await show(); await pg.locator("#dlg .x").tap(); await pg.wait_for_timeout(300); assert not await isopen(pg), "X"
    await show(); await pg.go_back(); await pg.wait_for_timeout(300); assert not await isopen(pg), "back button"
    await show(); await swipe(300, 470); assert not await isopen(pg), "swipe down"
    await show(); await swipe(300, 335); assert await isopen(pg), "a small drag must not close it"; await swipe(600, 300); assert await pg.evaluate("document.querySelector('#md').scrollTop") > 50, "popup doesn't scroll"
    await swipe(400, 520); assert await isopen(pg), "scrolling back up must not close it"
TITLE = "document.querySelector('#md h2').textContent.trim()"; KEYS = "[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k.split('|')[1])"
async def next_pick(pg, cx):
    await go(pg, "board", 700); order = await pg.evaluate(KEYS); await pg.locator("#out .card >> nth=3").tap(); await pg.wait_for_timeout(900); assert await pg.evaluate(TITLE) == order[3]
    await finger(pg, cx, 330, 700, 120, 705); assert await pg.evaluate(TITLE) == order[4], "swiping left must show the next pick"; await finger(pg, cx, 100, 700, 320, 705); assert await pg.evaluate(TITLE) == order[3], "swiping right must go back"
    await finger(pg, cx, 330, 700, 300, 700); assert await pg.evaluate(TITLE) == order[3], "a small sideways move must do nothing"; await pg.wait_for_timeout(700)
    await finger(pg, cx, 330, 200, 120, 205); assert await pg.evaluate(TITLE) == order[3] and await pg.evaluate("document.querySelector('.car').dataset.i") == "1", "swiping the photo must change the photo only"
    for _ in range(19): await pg.click('[data-go="1"]'); await pg.wait_for_timeout(25)
    end = await pg.evaluate(TITLE); assert end not in order, "it should go past the 20 that are showing"; await pg.go_back(); await pg.wait_for_timeout(700); assert not await isopen(pg), "one back press must close it"
    assert await pg.evaluate("t=>{const e=[...document.querySelectorAll('#out .card')].find(c=>c.dataset.k==='board|'+t),r=e&&e.getBoundingClientRect();return !!e&&r.top>40&&r.bottom<=innerHeight}", end), "the list should show the pick he ended on"
    await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(300); await pg.locator("#out .card >> nth=0").tap(); await pg.wait_for_timeout(900); assert await pg.is_disabled('[data-go="-1"]'); await finger(pg, cx, 100, 700, 330, 705); assert await pg.evaluate(TITLE) == order[0] and await isopen(pg); await close(pg)
async def arrow_keys(pg, cx):
    await go(pg, "tv", 700); order = await pg.evaluate(KEYS); await pg.click("#out .card >> nth=2"); await pg.wait_for_timeout(500); await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(300); assert await pg.evaluate(TITLE) == order[3], "right arrow"
    await pg.keyboard.press("ArrowLeft"); await pg.keyboard.press("ArrowLeft"); await pg.wait_for_timeout(300); assert await pg.evaluate(TITLE) == order[1], "left arrow"; await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400); assert not await isopen(pg)
async def filters_return(pg, cx):
    V = "(()=>{const b=document.querySelector('#sub'),r=b.getBoundingClientRect();return getComputedStyle(b).visibility==='visible'&&r.top>=-1&&r.top<20})()"; await go(pg, "switch"); assert await pg.evaluate("getComputedStyle(document.querySelector('#sub')).visibility") == "visible"
    await finger(pg, cx, 195, 700, 195, 200); await finger(pg, cx, 195, 700, 195, 200); await pg.wait_for_timeout(900); assert not await pg.evaluate(V), "filters should get out of the way going down"; assert await pg.evaluate("Math.round(innerHeight-document.querySelector('#cats').getBoundingClientRect().bottom)") == 0, "tabs must stay"
    await finger(pg, cx, 195, 300, 195, 420); await pg.wait_for_timeout(600); assert await pg.evaluate(V), "filters should come back going up"
    await open_filter(pg); await pg.locator("#fl [data-f] >> nth=1").tap(); await close_filter(pg); assert await pg.evaluate(V) and await pg.evaluate("(()=>{const a=document.querySelector('#sub').getBoundingClientRect(),c=document.querySelector('#out .card').getBoundingClientRect();return c.top>=a.bottom-1&&c.top<a.bottom+30})()"), "a new filter must start at its top pick, not hidden under the filters"
async def remembers(pg, cx):
    await go(pg, "tv"); await pick_tab(pg, "bga"); await pg.click('[data-t="watch"]'); await pg.wait_for_timeout(200); assert await pg.evaluate("location.hash") == "#tv", "Watch should reopen the list he used last"
    await pg.goto("about:blank"); await pg.goto(URL); await pg.wait_for_timeout(300); await pg.click('[data-t="board"]'); await pg.wait_for_timeout(200); assert await pg.evaluate("location.hash") == "#bga", "the last list was forgotten after closing the page"
async def photos(pg, cx):
    await go(pg, "travel", 700); await pg.click(".top"); await pg.wait_for_timeout(1000); V = "[...document.querySelectorAll('.car img')].map(i=>+getComputedStyle(i).opacity)"
    a = await pg.evaluate(V); assert len(a) > 1 and sorted(a) == [0] * (len(a) - 1) + [1], f"photos showing at once: {a}"; await pg.click(".next"); await pg.wait_for_timeout(600); b = await pg.evaluate(V); assert sum(b) == 1 and a != b
async def slow(pg, cx):
    await go(pg, "travel", 200); await pg.click("#out .card >> nth=2"); await pg.wait_for_timeout(450); H = "[document.querySelector('.car').offsetHeight,document.querySelector('.eatrow')?.offsetHeight]"; a = await pg.evaluate(H)
    assert await count(pg, "#md .sk") > 0, "no shimmer"; await pg.wait_for_timeout(3500); assert a == await pg.evaluate(H), "popup jumped when photos arrived"; assert await count(pg, "#md .sk") == 0, "shimmer never stopped"
async def offline(pg, cx):
    for t in ("tv", "switch", "travel"): await go(pg, t, 700); assert await count(pg) == 20; await pg.click("#out .card >> nth=0"); await pg.wait_for_timeout(400); assert await pg.locator("#md h2").inner_text(); await close(pg)
async def the_map(pg, cx):
    await go(pg, "travel"); await pg.click('[data-w="1"]'); await pg.wait_for_timeout(500)
    bad, n = await pg.evaluate("""async()=>{const bad=[],z=()=>document.querySelector('[data-z=all]'),w=ms=>new Promise(r=>setTimeout(r,ms));for(const p of DATA.travel){let ok=false;z().hidden||z().click();await w(330);for(let k=0;k<7;k++){const g=[...document.querySelectorAll('.pin')].find(g=>g.dataset.m.split(',').includes(String(p._rank)));if(!g)break;if(!g.classList.contains('cl')){ok=true;break}g.dispatchEvent(new MouseEvent('click',{bubbles:true}));await w(330)}if(!ok)bad.push(p.t)}return [bad,DATA.travel.length]}""")
    assert not bad, f"can't reach on the map: {bad}"
async def says_it_once(pg, cx): # what he had removed on December 24, 2026 stays gone, and nothing he needs went with it
    C = "[...document.querySelectorAll('#out .card .cm')].map(e=>e.innerText)"
    for t, w in (("switch", "Switch"), ("ios", "iOS"), ("bga", "BGA")):
        await go(pg, t); await show_all(pg); c = await pg.evaluate(C); assert not [x for x in c if w in re.split(r" · |\n", x)], f"{t}: cards repeat the tab"
        if t == "switch": assert any("Switch 2" in x for x in c), "Switch 2 should still show"
        assert await count(pg, "#out .skip") == 0; await pg.locator("#out .card >> nth=1").click(); await pg.wait_for_timeout(500); assert await count(pg, "#md .mtags .t") == 0 and w in await pg.inner_text("#md .msub"), "the popup should give the platform once"; await close(pg)
    await go(pg, "other"); assert await count(pg, "#out .skip li") == 3 and "formula" not in await pg.inner_text("#out .skip")
    await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await count(pg, ".rcard b") == 0 and await count(pg, ".tiles") == 0; n = await pg.evaluate("[Object.keys(RATINGS.games).length,document.querySelectorAll('#out .rcard').length,document.querySelector('.sum').innerText]"); assert n[0] == n[1] and n[2].startswith(f"{n[0]} rated"), n
    await pg.evaluate("document.querySelectorAll('.rs')[2].querySelectorAll('.rcard')[9].scrollIntoView({block:'center'})"); await pg.wait_for_timeout(400); y = await pg.evaluate("document.querySelectorAll('.gh')[2].getBoundingClientRect().top"); assert 0 <= y < 200, f"the score should stay in view, it's at {y}"
    if PHONE_NOW(pg): await pg.click("#sBtn")
    await pg.fill("#q", "hexcells"); await pg.wait_for_timeout(300); await pg.click("#out .card >> nth=0"); await pg.wait_for_timeout(400); assert await count(pg, "#md .mtags .t") == 1, "a pick opened from search should say its section"
    lost = await pg.evaluate("DATA.travel.filter(p=>{p._done=true;const f=(p.px||{}).f||[];return alsoEat(p)[0].length<p.eat.replace(/\\s+/g,' ').length-2&&!cache['food2:'+f.map(x=>x[1]).join('|')]}).map(p=>p.t)"); assert lost == [], f"dishes lost without a photo: {lost[:5]}"
    assert await pg.evaluate("document.querySelector('.method').textContent.split(/\\s+/).length") < 260 and "courtesy of IMDb" in await pg.evaluate("document.querySelector('.method').textContent")
async def travel_views(pg, cx): # the same two switches as the other tabs: List and Map on the left, Recs and Rated on the right, with Rated a page of its own
    P = "[...document.querySelectorAll('#sub .seg')].map(s=>[...s.querySelectorAll('button')].map(b=>[b.innerText.trim(),b.getAttribute('aria-pressed')==='true']))"; on = lambda v: [[t for t, x in g if x] for g in v]
    await go(pg, "travel"); v = await pg.evaluate(P); assert [t for t, _ in v[0]] == ["List", "Map"] and len(v) == 2 and on(v) == [["List"], ["Recs"]], v
    await pg.click('[data-w="1"]'); await pg.wait_for_timeout(300); assert on(await pg.evaluate(P)) == [["Map"], ["Recs"]] and await count(pg, "#mapbox") == 1
    assert await pg.evaluate("(()=>{const c=document.querySelector('#mapbox canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>0;return n/(d.length/4)})()") > .15, "the map has no land"
    await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); v = on(await pg.evaluate(P)); assert v[0] == [] and len(v[1]) == 1 and await count(pg, "#mapbox") == 0 and await count(pg, ".tier") == 6, "Rated should be his tier list, with six tiers"
    await pg.click('[data-v="0"]'); await pg.wait_for_timeout(300); assert await count(pg, "#mapbox") == 1, "Recs should go back to the map he came from"
    await pg.reload(); await pg.wait_for_timeout(500); await pg.click('[data-v="1"]'); await pg.click('[data-w="0"]'); await pg.wait_for_timeout(300); assert on(await pg.evaluate(P)) == [["List"], ["Recs"]] and await count(pg) > 5
    for old, sel in ((1, "#mapbox"), (2, ".tier")): # what his browser saved before this change
        await pg.evaluate(f"localStorage.setItem('alvin-recs2',JSON.stringify({{cat:'travel',view:{old},theme:'',last:{{}},hint:1}}))"); await pg.goto("about:blank"); await pg.goto(URL); await pg.wait_for_timeout(500); assert await count(pg, sel) > 0, f"old saved view {old}"
async def theme(pg, cx):
    T = lambda: pg.evaluate("document.documentElement.dataset.theme||'light'"); got = []
    async def step(f): await f; await pg.wait_for_timeout(250); got.append(await T())
    await step(go(pg, "switch")); await step(pg.emulate_media(color_scheme="light")); await step(pg.click("#theme")); await step(pg.reload()); await step(pg.click("#theme")); await step(pg.emulate_media(color_scheme="dark"))
    assert got == ["dark", "light", "dark", "dark", "light", "dark"], got
async def rapid(pg, cx):
    import random; random.seed(3); await go(pg, "switch", 200)
    for _ in range(40):
        await pick_tab(pg, random.choice(TABS)); await pg.wait_for_timeout(random.choice([0, 40, 120, 250])); await pg.evaluate("document.querySelectorAll('#out .card')[3].click()")
        await pg.wait_for_timeout(random.choice([0, 30, 150, 350])); await pg.evaluate("document.querySelector('#dlg').close()"); await pg.wait_for_timeout(random.choice([0, 60, 200, 400])); await pg.evaluate("scrollTo(0,0)")
        r = await pg.evaluate("(()=>{const o=document.querySelector('#out .card'),q=o.getBoundingClientRect(),h=document.elementFromPoint(q.x+40,q.y+60);return [getComputedStyle(document.documentElement).getPropertyValue('--c')===getComputedStyle(o).getPropertyValue('--c'),!!(h&&h.closest('#out,dialog'))]})()"); assert r == [True, True], f"stale colours or dead taps {r}"

async def do_next(pg, cx): # every pick has a main button that goes somewhere sensible, and nothing covers the buttons
    for t, want in dict(travel="google.com/maps", switch="nintendo.com", ios="apps.apple.com", other="store.", board="youtube.com", bga="boardgamearena.com", movies="justwatch.com", tv="justwatch.com").items():
        await go(pg, t, 400); await pg.locator("#out .card >> nth=3").click(); await pg.wait_for_timeout(500); n = await pg.evaluate(f"DATA['{t}'].length")
        for _ in range(4):
            u = await pg.evaluate("[...document.querySelectorAll('.goto a')].map(a=>a.href)"); assert u and want in u[0] and len(u) == 2 and "undefined" not in " ".join(u), f"{t}: {u}"; await pg.click('[data-go="1"]'); await pg.wait_for_timeout(40)
        assert await pg.inner_text(".pos") == f"8 of {n}"; await pg.click("#md .tell summary"); await pg.evaluate("document.querySelector('#md').scrollTop=1e5"); await pg.wait_for_timeout(300)
        over = await pg.evaluate("[...document.querySelectorAll('.goto a,.links a,.tell button')].filter(b=>b.getBoundingClientRect().bottom>document.querySelector('#pg').getBoundingClientRect().top).map(b=>b.textContent)"); assert not over, f"{t}: the bottom bar covers {over}"
        await pg.evaluate("document.querySelector('#dlg').close()"); await pg.wait_for_timeout(350)
    ids = await pg.evaluate("[DATA.ios.filter(p=>!p.app).map(p=>p.t),DATA.bga.filter(p=>!p.arena).map(p=>p.t),DATA.board.filter(p=>!p.bgg).map(p=>p.t)]"); assert ids == [[], [], []], f"no direct page: {ids}"
async def messages(pg, cx):
    await go(pg, "movies"); await pg.click("#out .card >> nth=2"); await pg.wait_for_timeout(500); await pg.click("#sv"); await pg.wait_for_timeout(350); assert await pg.inner_text("#sv") == "Saved"
    r = await pg.evaluate("(()=>{const r=document.querySelector('#toast').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})()"); im = Image.open(io.BytesIO(await pg.screenshot(clip=r))).convert("RGB")
    px = im.getpixel((im.width // 2, 3)); assert max(px) < 60, f"the message is hidden behind the popup {px}" # look at the pixels: an open popup makes the browser ignore everything outside it in elementFromPoint
async def shortcuts(pg, cx):
    for t in TABS:
        await go(pg, t, 300); q = await pg.evaluate("[...document.querySelectorAll('[data-quick]')].map(b=>b.dataset.quick)"); assert len(q) == 3, f"{t}: {q}"
        await pg.click(f'[data-quick="{q[0]}"]'); await pg.wait_for_timeout(150); await pg.click(f'[data-quick="{q[1]}"]'); await pg.wait_for_timeout(150); n = await pg.evaluate("([t,g])=>DATA[t].filter(p=>p.g.includes(g)).length", [t, q[1]])
        assert await pg.inner_text('#sub .on small') == str(n) and await count(pg, "[data-off]") == 1, f"{t}: a second shortcut should replace the first"
        await show_all(pg); assert await count(pg) == n, f"{t}: {q[1]}"; await pg.click('[data-off]'); await pg.wait_for_timeout(150); assert await count(pg, "[data-quick]") == 3
async def link_preview(pg, cx): # what a texted link shows, and the home-screen icon
    await go(pg, "travel"); H = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('head meta[property],head meta[name]')].map(m=>[m.getAttribute('property')||m.name,m.content]))"); from PIL import Image
    assert H["og:title"] and 40 < len(H["og:description"]) < 120 and H["og:url"] == "https://alvinyu20.github.io/AlvinRecs/", H; f = H["og:image"]; assert f.startswith(H["og:url"])
    assert Image.open(os.path.join(ROOT, f.rsplit("/", 1)[1])).size == (1200, 630); i = await pg.get_attribute("link[rel=apple-touch-icon]", "href"); assert Image.open(os.path.join(ROOT, i)).size == (180, 180); assert await count(pg, "link[rel=icon]") == 1
async def guide(pg, cx):
    await go(pg, "movies"); assert await pg.is_visible(".guide"); assert [t.strip() for t in await pg.locator(".guide li").all_inner_texts()] == ["New", "Best bet"], "the guide explains only what he can see"; await pg.click("[data-got]"); assert await count(pg, ".guide") == 0
    await pick_tab(pg, "tv"); assert await count(pg, ".guide") == 0; await pg.reload(); await pg.wait_for_timeout(300); assert await count(pg, ".guide") == 0, "the guide came back"
async def lengths(pg, cx):
    await go(pg, "movies"); t = await pg.evaluate("(()=>{const p=DATA.movies[3];return [document.querySelectorAll('#out .card')[3].textContent,Math.floor(p.len/60)+'h '+p.len%60+'m']})()"); assert t[1].replace(" 0m", "") in t[0], t

async def accessible(pg, cx): # keyboard focus is never lost, popups take it, and screen readers get names, headings and news
    A = "(()=>{const e=document.activeElement;return e===document.body?'':e.id==='dlg'||e.id==='fil'?e.id:[...e.attributes].filter(a=>/^data-(c|v|w|b|quick|off|fil|new|k|m)$/.test(a.name)).map(a=>a.name).join()||e.tagName})()"; k = pg.keyboard
    async def press(sel, want, why): await pg.focus(sel); await k.press("Enter"); await pg.wait_for_timeout(350); a = await pg.evaluate(A); assert want in a and a, f"{why}: focus went to '{a or 'nothing'}'"
    async def said(where, want): await pg.wait_for_timeout(750); t = await pg.evaluate(f"document.querySelector('{where}').textContent"); assert want in t, f"announced '{t}', expected '{want}'"
    H = "[...document.querySelectorAll('%s :is(h1,h2,h3,h4)')].filter(e=>e.checkVisibility()).map(e=>+e.tagName[1])"
    async def order(root, first): h = await pg.evaluate(H % root); assert h and h[0] == first and all(b <= a + 1 for a, b in zip(h, h[1:])), f"heading order in {root}: {h}"
    await go(pg, "switch"); await press("[data-c=ios]", "data-c", "changing list"); await press('[data-v="1"]', "data-v", "changing view"); await order("body", 1); assert await count(pg, "#out h3") > 5, "ratings need a heading per score"
    await press('[data-b="9"]', "data-b", "filtering by score"); await press('[data-v="0"]', "data-v", "changing view back"); await press("[data-quick]", "data-off", "a genre shortcut"); await said("#say", "pick"); await press("[data-off]", "data-quick", "removing a filter")
    await pg.focus("[data-fil]"); await k.press("Enter"); await pg.wait_for_timeout(400); assert await pg.evaluate("document.querySelector('#fil').contains(document.activeElement)"), "the filter sheet didn't take the focus"; await order("#fil", 2); await k.press("Escape"); await pg.wait_for_timeout(500); assert "data-fil" in await pg.evaluate(A), "closing the filters lost the focus"
    await go(pg, "bga", 700); await pg.locator("#out .card >> nth=3").click(); await pg.wait_for_timeout(700); assert await pg.evaluate("document.querySelector('#dlg').contains(document.activeElement)"), "the popup didn't take the focus"
    await order("#dlg", 2); assert await pg.evaluate("document.getElementById(document.querySelector('#dlg').getAttribute('aria-labelledby')).textContent===document.querySelector('#md h2').textContent"), "the popup isn't named after its pick"
    assert not await pg.evaluate("[...document.querySelectorAll('.car img')].filter(i=>!i.alt.trim()).length"), "a popup photo has no description"; await pg.click('[data-go="1"]'); await said("#sayD", "5 of"); await close(pg)
    if PHONE_NOW(pg): await pg.click("#sBtn")
    await pg.fill("#q", "zzzq"); await said("#say", "Nothing matches"); await go(pg, "travel"); await press('[data-w="1"]', "data-w", "opening the map"); await press(".pin.cl", "data-m", "zooming the map")
    for _ in range(12): await k.press("Tab"); await pg.wait_for_timeout(40); assert await pg.evaluate("(()=>{const g=document.activeElement;if(!g.matches('.pin'))return true;const r=g.getBoundingClientRect(),b=document.querySelector('#mapbox').getBoundingClientRect();return r.right>b.left&&r.left<b.right&&r.bottom>b.top&&r.top<b.bottom&&r.top>=0&&r.bottom<=innerHeight})()"), "the focus is on a pin he can't see"

async def prices(pg, cx): # US prices on the iOS list, with a filter for sales
    await go(pg, "ios", 900); sale = await pg.evaluate("DATA.ios.filter(p=>p.pr&&p.pr.u).map(p=>p.t).sort()"); K = "[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k.split('|')[1]).sort()"
    if sale:
        await pg.click("[data-deal]"); await pg.wait_for_timeout(200); await show_all(pg); assert await pg.evaluate(K) == sale and await count(pg, "#out .pr.sale s") == len(sale), "On sale shows the wrong games"
        await pg.click("#out .card >> nth=0"); await pg.wait_for_timeout(500); t = await pg.inner_text(".goto .pri"); u = await pg.inner_text("#md .deal"); assert re.match(r"App Store · \$\d+\.\d\d", t) and "Usually $" in u, (t, u); await close(pg)
        await pg.click('[data-off="deal|On sale"]'); await pg.wait_for_timeout(200)
    await open_filter(pg); await pg.click('[data-f="cost|Under $3"]'); await close_filter(pg); await show_all(pg); assert await pg.evaluate(K) == await pg.evaluate("DATA.ios.filter(p=>p.pr&&(p.pr.f||p.pr.n)>0&&(p.pr.f||p.pr.n)<3).map(p=>p.t).sort()"), "price filter"
    await go(pg, "ios", 900); un = await pg.evaluate("DATA.ios.filter(p=>p.pr&&p.pr.f).map(p=>[p.t,p.pr.f])"); assert not await pg.evaluate("DATA.ios.filter(p=>p.pr&&p.pr.q).map(p=>p.t)"), "free to download, but the full game's price is missing: data/ios_unlocks.json"
    if un: # free to download, paid to play on: never just "Free"
        await show_all(pg); t, f = un[0]; card = await pg.evaluate("t=>[...document.querySelectorAll('#out .card')].find(e=>e.dataset.k==='ios|'+t).innerText", t); assert f"Free to try · ${f:.2f}" in card, card
        await pg.evaluate("t=>[...document.querySelectorAll('#out .card')].find(e=>e.dataset.k==='ios|'+t).click()", t); await pg.wait_for_timeout(500); assert (await pg.inner_text(".goto .pri")).split("↗")[0].strip() == "App Store · Free to try" and f"The full game is ${f:.2f}." in await pg.inner_text("#md"); await close(pg)
        await open_filter(pg); await pg.click('[data-f="cost|Free"]'); await close_filter(pg); await show_all(pg); got = await pg.evaluate(K); assert got == await pg.evaluate("DATA.ios.filter(p=>p.pr&&p.pr.n===0&&!p.pr.f).map(p=>p.t).sort()") and t not in got, got
    assert await pg.evaluate("DATA.ios.every(p=>p.pr||/Netflix/.test(p.tag))"), "an iOS pick has no price: run scripts/prices.py"
    r = await pg.evaluate("[DATA.ios.find(p=>p.pr&&p.pr.n>3&&!p.pr.u)].map(p=>[p.t,p.app,p.pr.n])[0]"); await go(pg, "travel"); await pg.evaluate("localStorage.clear()")
    await pg.route("**/itunes.apple.com/**", lambda q: q.fulfill(content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps({"results": [{"trackId": r[1], "currency": "USD", "price": .99, "artworkUrl512": ""}]})))
    await go(pg, "ios", 900); assert await pg.evaluate("t=>JSON.stringify(DATA.ios.find(p=>p.t===t).pr)", r[0]) == json.dumps({"n": .99, "u": r[2]}, separators=(",", ":")), "a price that dropped since the last update should show as a sale"
    await go(pg, "switch", 700); assert await pg.evaluate("DATA.switch.filter(p=>p.pr).length/DATA.switch.filter(p=>!p.nso).length") > .9, "too few Switch prices: run scripts/prices.py"
    d = await pg.evaluate("(()=>{const p=DATA.switch.find(p=>p.pr&&p.pr.e&&p.pr.l);return p&&[p.t,p.pr.n,p.pr.u,p.nin]})()")
    if d:
        await pg.click("[data-deal]"); await pg.wait_for_timeout(200); await show_all(pg); await pg.evaluate("t=>[...document.querySelectorAll('#out .card')].find(e=>e.dataset.k==='switch|'+t).click()", d[0]); await pg.wait_for_timeout(500); u = await pg.inner_text("#md .deal"); assert f"Usually ${d[2]:.2f}. Lowest price ever. Ends " in u, u
        assert f"eShop · ${d[1]:.2f}" in await pg.inner_text(".goto .pri") and await pg.get_attribute(".goto .pri", "href") == d[3]; assert await pg.evaluate("[...document.querySelectorAll('.goto .btn')].every(b=>b.scrollWidth<=b.clientWidth)"), "a button's words don't fit"; await close(pg)
        await pg.click('[data-off="deal|On sale"]'); await open_filter(pg); await pg.click('[data-f="cost|Under $10"]'); await close_filter(pg); await show_all(pg); assert await pg.evaluate(K) == await pg.evaluate("DATA.switch.filter(p=>p.pr&&p.pr.n<10).map(p=>p.t).sort()")
        await pg.add_init_script("{const D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super('2030-01-01T12:00:00')}static now(){return +new D('2030-01-01T12:00:00')}}}"); await go(pg, "switch", 700); assert await pg.evaluate("DATA.switch.every(p=>!p.pr||!p.pr.e)") and await pg.evaluate("t=>DATA.switch.find(p=>p.t===t).pr.n", d[0]) == d[2], "a sale that has ended must not show"
    await go(pg, "movies"); assert await count(pg, "[data-deal]") == 0 and await count(pg, ".pr") == 0
async def streams(pg, cx): # where it streams: a filter for movies and TV, and a line in the popup. It never changes the order
    K = "[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k.split('|')[1])"
    for t in ("movies", "tv"):
        await go(pg, t, 600); assert await pg.evaluate(f"DATA.{t}.filter(p=>p.on||p.rent).length/DATA.{t}.length") > .85, f"{t}: streaming is missing, run scripts/streaming.py"
        await open_filter(pg); await pg.click('[data-f="on|Netflix"]'); await pg.click('[data-f="on|Hulu"]'); await close_filter(pg); await show_all(pg); got = await pg.evaluate(K); assert got and sorted(got) == await pg.evaluate(f"DATA.{t}.filter(p=>p.on&&(p.on.includes('Netflix')||p.on.includes('Hulu'))).map(p=>p.t).sort()"), f"{t}: Netflix or Hulu"
        r = await pg.evaluate(f"DATA.{t}.map(p=>p.t)"); grp = await pg.evaluate(f"DATA.{t}.filter(p=>p.group!=='Wildcard'&&p.group!=='Below top 50').map(p=>p.t)"); top = [x for x in got if x in grp]; assert top == [x for x in r if x in top], f"{t}: the order changed"
        await pg.click("#out .card >> nth=0"); await pg.wait_for_timeout(500); x = await pg.inner_text("#md .goto + p"); assert x.startswith("On ") and ("Netflix" in x or "Hulu" in x), x; await close(pg)
    await go(pg, "tv", 500)
    for on, want in ((["A"], "On A."), (["A", "B"], "On A and B."), (["A", "B", "C", "D"], "On A, B, C and D."), (["A", "B", "C", "D", "E"], "On A, B, C and 2 more.")):
        await pg.evaluate("on=>{DATA.tv[1].on=on}", on); await pg.click("#out .card >> nth=1"); await pg.wait_for_timeout(400); x = await pg.inner_text("#md .goto + p"); assert x == want, x; await close(pg)
    await go(pg, "switch"); await open_filter(pg); assert await count(pg, '[data-f^="on|"]') == 0
async def server(pg, have=(), pin="secret1"): # stands in for rate-server, which has its own test
    D = {(r["rk"], r["t"]): r for r in have}; n = {"wrong": 0, "down": False, "sent": []}
    async def h(q):
        out = lambda d, s=200: q.fulfill(status=s, content_type="application/json", headers={"access-control-allow-origin": "*", "access-control-allow-headers": "content-type"}, body=json.dumps(d)); L = lambda: list(reversed(D.values()))
        if q.request.method == "OPTIONS": return await out({})
        if q.request.url.endswith("/ratings"): return await out({"ratings": L()})
        if "/tmdb/" in q.request.url: return await out({"error": "no tmdb token set"}, 503)
        x = q.request.post_data_json; n["sent"].append(x)
        if n["down"]: return await q.abort()
        if x.get("pass") != "PASS":
            if "pin" not in x: return await out({"error": "pin"}, 401)
            if x["pin"] != pin: n["wrong"] += 1; return await out({"error": "wrong", "left": 5 - n["wrong"]}, 401)
        k = (x["rk"], x["t"])
        if q.request.url.endswith("/sent"):
            if k in D: D[k].pop("sent", None); D[k].update({"sent": x["v"]} if x["v"] is not None else {})
            return await out({"ok": True, "ratings": L(), "pass": "PASS"})
        was = D.pop(k, {})
        if x["v"] is not None: D[k] = {**{a: was[a] for a in ("y", "id", "sent") if a in was}, **{a: x[a] for a in ("y", "id") if x.get(a)}, **dict(rk=x["rk"], t=x["t"], v=x["v"], at="2030-01-05")}
        await out({"ok": True, "ratings": L(), "pass": "PASS"})
    await pg.route("**/alvinrecs-rate.*/**", h); return D, n
async def rating(pg, cx): # rating on the site: needs the PIN once per device
    await go(pg, "switch"); await pg.click("#out .card >> nth=2"); await pg.wait_for_timeout(400); assert not await pg.is_visible("#rb"), "without the server there must be no Rate button"; assert await count(pg, ".tell button") == 3; await close(pg)
    D, n = await server(pg); await go(pg, "switch", 700); t = (await pg.evaluate("document.querySelectorAll('#out .card')[2].dataset.k")).split("|")[1]; await pg.click("#out .card >> nth=2"); await pg.wait_for_timeout(400); assert await pg.inner_text("#rb") == "Rate"; await pg.click("#rb")
    b = await pg.evaluate("[...document.querySelectorAll('#rt button')].map(b=>{const r=b.getBoundingClientRect();return [b.textContent,r.width>=44&&r.height>=44&&r.right<=innerWidth&&r.bottom<=innerHeight]})"); assert b == [[str(i), True] for i in range(1, 11)], b
    await pg.click('[data-rate="8"]'); await pg.wait_for_timeout(200); assert not n["sent"] and await pg.is_visible("#pin"), "it should ask for the PIN first"; await pg.fill("#pin", "guess"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300); assert "4 tries left" in await pg.inner_text("#rt label") and not D, "a wrong PIN"
    await pg.fill("#pin", "secret1"); await pg.click("#rt form button"); await pg.wait_for_timeout(300); assert D[("games", t)]["v"] == 8 and await pg.inner_text("#rb") == "You: 8" and not await pg.is_visible("#rt"); assert "secret1" not in await pg.evaluate("JSON.stringify(localStorage)"), "the PIN itself must not be kept"
    assert await count(pg, ".tell button") == 2; await close(pg); assert await pg.inner_text("#out .card >> nth=2 >> .my") == "8", "his rating should show on the card"
    await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert t in await pg.inner_text("#out"), "it should be on Rated at once"; await pg.click("[data-rec]"); await pg.wait_for_timeout(200); assert (await pg.inner_text("#out .rcard >> nth=0")).split("\n") == ["8", t, "Jan 5, 2030"] and await count(pg, "#out .rcard") == 1 + await pg.evaluate("Object.keys(DATES).filter(k=>k.startsWith('games|')).length"), "recent first"
    await pg.click("#out .rcard >> nth=0"); await pg.wait_for_timeout(400); assert "Rated Jan 5, 2030" in await pg.inner_text("#md"); await pg.click("#rb"); await pg.click('[data-rate="6"]'); await pg.wait_for_timeout(300); assert D[("games", t)]["v"] == 6 and (await pg.inner_text("#md h2")).startswith("6"), "changing it, without the PIN this time"
    n["down"] = True; await pg.click("#rb"); await pg.click('[data-rate="3"]'); await pg.wait_for_timeout(200); assert "Couldn't save" in await pg.inner_text("#toast") and D[("games", t)]["v"] == 6, "a failed save must say so"; n["down"] = False
    await pg.wait_for_timeout(200); assert await pg.is_visible(".rt .un"); await pg.click(".rt .un"); await pg.wait_for_timeout(400); assert not D and not await isopen(pg), "taking it back"
async def dates(pg, cx): # the header says when the page was built, and Rated knows when he rated things
    import datetime, zoneinfo; d = datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles")); ok = {f"{x:%b} {x.day}, {x.year}" for x in (d, d - datetime.timedelta(days=1))}
    await go(pg, "tv", 700); assert await pg.evaluate("document.querySelector('header .date').textContent") in ok, "the date in the header is old: run assemble.py"
    assert await pg.evaluate("Object.keys(DATES).every(k=>{const [c,...t]=k.split('|');return c==='travel'||t.join('|') in RATINGS[c]})"), "a date for a title that isn't on Rated"
    assert await pg.evaluate("['movies','tv','games'].every(c=>Object.keys(RATINGS[c]).every(t=>DATES[c+'|'+t]))"), "a movie, show or game without a date"
    await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); await pg.click("[data-rec]"); await pg.wait_for_timeout(300)
    last = await pg.evaluate("Object.keys(DATES).filter(k=>k.startsWith('tv|')).map(k=>DATES[k]).sort().pop()"); top = (await pg.inner_text("#out .rcard >> nth=0")).split("\n"); t = datetime.date.fromisoformat(last); assert top[2] == f"{t:%b} {t.day}, {t.year}", top
    t, v = await pg.evaluate("Object.entries(RATINGS.tv).find(([t,v])=>v>3)")     # rated both on the site and on IMDb: the later rating wins
    for at, want in (("2001-01-01", str(v)), ("2099-01-01", "1")):
        await server(pg, [dict(rk="tv", t=t, v=1, at=at)]); await go(pg, "tv", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); await pg.click("[data-rec]"); await pg.wait_for_timeout(300)
        got = await pg.evaluate("t=>[...document.querySelectorAll('#out .rcard')].map(e=>e.innerText.split('\\n')).find(x=>x[1]===t)", t); assert got and got[0] == want, (at, got)
async def outside(pg): # stand-ins for TMDB, Wikidata and the board game list
    J = lambda q, d: q.fulfill(content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(d))
    async def tm(q):
        u = q.request.url
        if "/search/movie" in u: return await J(q, {"results": [{"id": 1, "title": "Zorptown", "release_date": "2021-05-01", "vote_count": 50}, {"id": 2, "title": "The Prestige", "release_date": "2006-10-19", "vote_count": 9}, {"id": 3, "title": "Zorp <b>", "vote_count": 1}]})
        if "/search/tv" in u: return await J(q, {"results": [{"id": 7, "name": "Zorp Nights", "first_air_date": "2024-01-01", "vote_count": 5}, {"id": 8, "name": "Zorp Severed", "first_air_date": "2022-01-01", "vote_count": 5}]})
        await J(q, {"imdb_id": {"1": "tt7777777", "7": "", "8": "tt11280740"}.get(re.search(r"/(?:movie|tv)/(\d+)", u)[1])})
    async def wd(q):
        u = q.request.url
        if "list=search" in u: assert "haswbstatement" in u; return await J(q, {"query": {"search": [{"title": "Q1"}, {"title": "Q2"}]}})
        val = lambda v: [{"mainsnak": {"datavalue": {"value": v}}}]
        if "sitelinks" in u: return await J(q, {"entities": {"Q1": {"labels": {"en": {"value": "Zorp Quest"}}, "claims": {"P577": val({"time": "+2019-01-01T00:00:00Z"}), "P345": val("tt8888888")}, "sitelinks": {}}, "Q2": {"labels": {"en": {"value": "Celeste"}}, "claims": {"P577": val({"time": "+2018-01-25T00:00:00Z"})}, "sitelinks": {}}}})
        await J(q, {"entities": {}})
    await pg.route("**/tmdb/**", tm); await pg.route("**/www.wikidata.org/**", wd)
    await pg.route("**/bgg.tsv", lambda q: q.fulfill(content_type="text/plain", headers={"access-control-allow-origin": "*"}, body="13\tCatan\t1995\n555\tZorp: The Board Game\t2020\n"))
async def anything(pg, cx): # rating what isn't on the site, then copying it to IMDb and BoardGameGeek
    D, n = await server(pg); await outside(pg); await pg.add_init_script("if(location.protocol==='file:')localStorage.setItem('alvin-rate','PASS')")
    async def look(t):
        if not await pg.is_visible("#q"): await pg.click("#sBtn")
        await pg.fill("#q", t); await pg.wait_for_timeout(1000)
    row = lambda t: f'#out [data-fresh]:has-text("{t}")'
    await go(pg, "movies", 700); assert await count(pg, "[data-catch]") == 0; await look("zorp"); got = await pg.evaluate("[...document.querySelectorAll('#out [data-fresh]')].map(e=>e.innerText.replace('\\n',' | '))")
    assert sorted(got) == sorted(["Zorptown | Movie · 2021", "Zorp <b> | Movie", "Zorp Nights | Show · 2024", "Zorp Severed | Show · 2022", "Zorp Quest | Video game · 2019", "Zorp: The Board Game | Board game · 2020"]), got
    assert await pg.evaluate("[...document.querySelectorAll('#out [data-fresh],#out [data-as]')].every(b=>b.getBoundingClientRect().height>=44&&b.getBoundingClientRect().right<=innerWidth)"), "easy to tap"
    for t, rk, v, y, i in (("Zorptown", "movies", 9, 2021, "tt7777777"), ("Zorp Quest", "games", 8, 2019, "tt8888888"), ("Zorp: The Board Game", "board", 7, 2020, "555"), ("Zorp Nights", "tv", 6, 2024, None)):
        await look("zorp"); await pg.click(row(t)); await pg.wait_for_timeout(300); assert await pg.is_visible("#rt") and await pg.inner_text("#rb") == "Rate"; await pg.click(f'[data-rate="{v}"]'); await pg.wait_for_timeout(400)
        assert {k: D[(rk, t)].get(k) for k in ("v", "y", "id")} == dict(v=v, y=y, id=i), D; assert (await pg.inner_text("#md h2")).startswith(str(v)); await close(pg); assert await count(pg, row(t)) == 0, "once rated, it's one of his ratings"
    await look("zorp sev"); await pg.click(row("Zorp Severed")); await pg.wait_for_timeout(500); assert "Severance" in await pg.inner_text("#md h2"), "the same show under another name should open the one he rated"; await close(pg)
    await look("My Odd Thing"); await pg.click('[data-as="games"]'); await pg.wait_for_timeout(200); await pg.click('[data-rate="5"]'); await pg.wait_for_timeout(300); assert D[("games", "My Odd Thing")]["v"] == 5; await close(pg)
    await look("prestige"); assert await count(pg, row("The Prestige")) == 0, "already rated"
    await go(pg, "movies", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await pg.inner_text("[data-catch]") == "Catch up · 5"; await pg.click("[data-catch]"); await pg.wait_for_timeout(300)
    L = await pg.evaluate("[...document.querySelectorAll('.cu')].map(e=>[e.querySelector('b').textContent,e.querySelector('a').childNodes[0].textContent,e.querySelector('a').href])"); L = {t: (v, u) for v, t, u in L}
    assert L["Zorptown"] == ("9", "https://www.imdb.com/title/tt7777777/") and L["Zorp: The Board Game"] == ("7", "https://boardgamegeek.com/boardgame/555") and L["My Odd Thing"][1].startswith("https://www.imdb.com/find/") and len(L) == 5, L
    assert await pg.locator(".cs").all_inner_texts() == ["IMDb", "BoardGameGeek"] and not await pg.is_visible("#pg")
    tick = '[data-sent="movies|Zorptown"]'; await pg.click(tick); await pg.click('[data-sent="board|Zorp: The Board Game"]'); await pg.wait_for_timeout(500); assert D[("movies", "Zorptown")]["sent"] == 9 and D[("board", "Zorp: The Board Game")]["sent"] == 7 and await pg.get_attribute(tick, "aria-pressed") == "true"
    await pg.click(tick); await pg.wait_for_timeout(300); assert "sent" not in D[("movies", "Zorptown")], "untick"; await pg.click(tick); await pg.wait_for_timeout(300); await close(pg); assert await pg.inner_text("[data-catch]") == "Catch up · 3"
    await pg.evaluate("[...document.querySelectorAll('#out .rcard')].find(e=>e.innerText.includes('Zorptown')).click()"); await pg.wait_for_timeout(300); await pg.click("#rb"); await pg.click('[data-rate="4"]'); await pg.wait_for_timeout(300); await close(pg); assert await pg.inner_text("[data-catch]") == "Catch up · 4", "a changed score has to be copied again"
    t, v = await pg.evaluate("Object.entries(IDS).filter(([k])=>k.startsWith('movies|')).map(([k,x])=>[k.slice(7),x[2]])[0]"); D[("movies", t)] = dict(rk="movies", t=t, v=v, at="2030-01-05"); await go(pg, "movies", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await pg.inner_text("[data-catch]") == "Catch up · 4", "IMDb already has this score"
async def catch_pin(pg, cx): # ticking on a new device asks for the PIN first, and a source that's down doesn't break search
    D, n = await server(pg, [dict(rk="games", t="Device 6", v=5, at="2030-01-01")]); await go(pg, "ios", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); await pg.click("[data-catch]"); await pg.wait_for_timeout(300); await pg.click("[data-sent]"); await pg.wait_for_timeout(300); assert await pg.is_visible("#pin") and "sent" not in D[("games", "Device 6")]
    await pg.fill("#pin", "secret1"); await pg.click("#rt form button"); await pg.wait_for_timeout(400); assert D[("games", "Device 6")]["sent"] == 5 and not await pg.is_visible("#rt") and await pg.get_attribute("[data-sent]", "aria-pressed") == "true"; await close(pg); assert await count(pg, "[data-catch]") == 0
    if await pg.evaluate("innerWidth<=640"): await pg.click("#sBtn")
    await pg.fill("#q", "zzqq"); await pg.wait_for_timeout(1200); assert await count(pg, "[data-as]") == 4 and await count(pg, "[data-fresh]") == 0
async def rating_more(pg, cx): # things he rated before, travel tiers, and ratings that make no sense
    D, n = await server(pg, [dict(rk="games", t="<img src=x onerror=alert(1)>", v=9, at="2026-12-27"), dict(rk="games", t="Bad", v="<b>", at="x"), dict(rk="zzz", t="Bad", v=1, at="")]); await pg.add_init_script("if(location.protocol==='file:')localStorage.setItem('alvin-rate','PASS')")
    await go(pg, "switch", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await count(pg, "#out .rcard img") == 0 and "<img src=x" in await pg.inner_text("#out") and "Bad" not in await pg.evaluate("[...document.querySelectorAll('#out .rcard span')].map(e=>e.textContent)")
    t = await pg.evaluate("Object.keys(RATINGS.board)[0]"); await go(pg, "board", 700); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await count(pg, "[data-rec]") == await pg.evaluate("+Object.keys(DATES).some(k=>k.startsWith('board|'))"), "the button belongs only where a date is known"; await pg.evaluate("t=>[...document.querySelectorAll('#out .rcard')].find(e=>e.textContent===t).click()", t); await pg.wait_for_timeout(400)
    assert await pg.inner_text("#rb") == "Change my rating"; await pg.click("#rb"); await pg.click('[data-rate="7"]'); await pg.wait_for_timeout(300); assert D[("board", t)]["v"] == 7; await close(pg)
    await go(pg, "travel", 700); c = await pg.evaluate("DATA.travel[1].t"); await pg.click("#out .card >> nth=1"); await pg.wait_for_timeout(400); assert await pg.inner_text("#rb") == "I went"; await pg.click("#rb"); await pg.click('[data-rate="A"]'); await pg.wait_for_timeout(300); assert D[("travel", c)]["v"] == "A" and await pg.inner_text("#rb") == "Your tier: A"; await close(pg)
    await pg.click('[data-v="1"]'); await pg.wait_for_timeout(300); assert await count(pg, ".tier") == 6 and c in await pg.inner_text(".tier >> nth=1"); await pg.click("[data-rec]"); await pg.wait_for_timeout(200); assert c in await pg.inner_text("#out .rcard >> nth=0")

async def main():
    async with async_playwright() as p:
        exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser"); b = await p.chromium.launch(**({"executable_path": exe} if exe else {}))
        await test("every tab, phone", all_tabs, b); await test("every tab, computer", all_tabs, b, phone=False); await test("every tab, small phone", all_tabs, b, size=(340, 640))
        await test("filters, phone", filters, b); await test("filters, computer", filters, b, phone=False); await test("closing the filters", filter_closing, b); await test("search everything, phone", search_all, b); await test("search everything, computer", search_all, b, phone=False); await test("games without a write-up, phone", swept, b); await test("games without a write-up, computer", swept, b, phone=False); await test("sorting", sorting, b)
        await test("swiping between lists", swipe_lists, b); await test("tapping a tab again", tap_again, b); await test("tapping a tab again, computer", tap_again, b, phone=False); await test("my ratings to picks", ratings, b)
        await test("saved picks", saved, b); await test("closing the popup", popup_closing, b); await test("one photo at a time", photos, b); await test("swiping to the next pick", next_pick, b); await test("arrow keys, computer", arrow_keys, b, phone=False); await test("filters come back on the way up", filters_return, b); await test("each tab reopens the last list", remembers, b); await test("slow pictures", slow, b, delay=700)
        await test("main buttons, phone", do_next, b); await test("main buttons, computer", do_next, b, phone=False); await test("messages show over the popup", messages, b); await test("genre shortcuts", shortcuts, b); await test("link preview and icon", link_preview, b, net=False); await test("one-time guide, phone", guide, b); await test("one-time guide, computer", guide, b, phone=False); await test("movie lengths", lengths, b); await test("keyboard and screen readers, phone", accessible, b); await test("keyboard and screen readers, computer", accessible, b, phone=False)
        await test("prices and sales, phone", prices, b); await test("prices and sales, computer", prices, b, phone=False); await test("streaming, phone", streams, b); await test("streaming, computer", streams, b, phone=False); await test("rating, phone", rating, b); await test("rating, computer", rating, b, phone=False); await test("rating again, phone", rating_more, b); await test("rating again, computer", rating_more, b, phone=False)
        await test("dates, phone", dates, b); await test("dates, computer", dates, b, phone=False); await test("rating anything, phone", anything, b); await test("rating anything, computer", anything, b, phone=False); await test("copying needs the PIN, phone", catch_pin, b); await test("copying needs the PIN, computer", catch_pin, b, phone=False); await test("no internet", offline, b, net=False); await test("every place is reachable on the map", the_map, b, net=False); await test("nothing said twice, phone", says_it_once, b); await test("nothing said twice, computer", says_it_once, b, phone=False); await test("travel switches, phone", travel_views, b, net=False); await test("travel switches, computer", travel_views, b, phone=False, net=False); await test("dark mode follows the phone", theme, b, net=False, scheme="dark"); await test("fast tapping", rapid, b, net=False)
        await b.close()
    n = sum(r[1] is None for r in results); print(f"\n{n} of {len(results)} page tests passed"); sys.exit(n < len(results))
asyncio.run(main())
