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
        small = await pg.evaluate("[...document.querySelectorAll('#cats button,#sub .seg button,#sub .chips button')].filter(b=>{const r=b.getBoundingClientRect(),i=-parseFloat(getComputedStyle(b,'::after').top)||0;return r.height+2*i<43.5||r.width<34}).map(b=>b.textContent)"); assert not PHONE_NOW(pg) or not small, f"{t}: too small to tap: {small}"
        assert await pg.evaluate("[...document.querySelectorAll('#sub .seg button')].every(b=>b.innerText.trim())"), f"{t}: a switch has no words"
        await show_all(pg); keys = await pg.evaluate("[...document.querySelectorAll('#out .card')].map(c=>c.dataset.k)"); assert len(keys) == len(set(keys)) == total, f"{t}: {len(keys)} of {total} cards after Show all"
async def genres(pg, cx):
    await go(pg, "board"); await show_all(pg); n = await count(pg); g = await pg.evaluate("[...document.querySelectorAll('.chips [data-g]')].map(e=>e.dataset.g).find(g=>g&&g!=='new')")
    await pg.click(f'[data-g="{g}"]'); assert await count(pg) <= 25; await show_all(pg); m = await count(pg); assert 0 < m < n and m == await pg.evaluate("g=>DATA.board.filter(p=>p.g.includes(g)).length", g)
    assert await pg.evaluate("g=>[...document.querySelectorAll('#out .card')].every(c=>DATA.board.find(p=>'board|'+p.t===c.dataset.k).g.includes(g))", g)
    await pg.click('.chips [data-g=""]'); await show_all(pg); assert await count(pg) == n, "All doesn't bring everything back"
    await pg.click(f'[data-g="{g}"]'); await pick_tab(pg, "switch"); await pg.wait_for_timeout(300); assert await pg.evaluate("document.querySelector('.chips [aria-pressed=true]').textContent==='All'"), "genre stayed on after changing tabs"
async def search_sort(pg, cx):
    await go(pg, "movies"); n = await pg.evaluate("DATA.movies.length"); await pg.click("#sBtn"); await pg.fill("#q", "korea"); await pg.wait_for_timeout(200); assert await count(pg) == await pg.evaluate("DATA.movies.filter(p=>[p.t,p.tag,p.why].join(' ').toLowerCase().includes('korea')).length") > 0
    last = await pg.evaluate("DATA.movies.at(-1).t"); await pg.fill("#q", last); await pg.wait_for_timeout(200); assert await count(pg) >= 1, "search misses the bottom of the list"
    await pg.click("#sBtn"); await pg.wait_for_timeout(200); assert await count(pg) == 20; await pg.select_option("#sort2", "az"); await pg.wait_for_timeout(150)
    a = await pg.evaluate("[...document.querySelectorAll('#out .ct')].map(e=>e.textContent.trim())"); assert await count(pg, ".top") == 0 and len(a) == n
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
    await show(); await pg.locator(".x").tap(); await pg.wait_for_timeout(300); assert not await isopen(pg), "X"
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
    V = "(()=>{const b=document.querySelector('#sub'),r=b.getBoundingClientRect();return getComputedStyle(b).visibility==='visible'&&r.top>=40&&r.top<60})()"; await go(pg, "switch"); assert await pg.evaluate("getComputedStyle(document.querySelector('#sub')).visibility") == "visible"
    await finger(pg, cx, 195, 700, 195, 200); await finger(pg, cx, 195, 700, 195, 200); await pg.wait_for_timeout(900); assert not await pg.evaluate(V), "filters should get out of the way going down"; assert await pg.evaluate("document.querySelector('#cats').getBoundingClientRect().top") == 0, "tabs must stay"
    await finger(pg, cx, 195, 300, 195, 420); await pg.wait_for_timeout(600); assert await pg.evaluate(V), "filters should come back going up"
    await pg.locator("#sub .chips button >> nth=2").tap(); await pg.wait_for_timeout(500); assert await pg.evaluate(V) and await pg.evaluate("(()=>{const a=document.querySelector('#sub').getBoundingClientRect(),c=document.querySelector('#out .card').getBoundingClientRect();return c.top>=a.bottom-1&&c.top<a.bottom+30})()"), "a new filter must start at its top pick, not hidden under the filters"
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
    await go(pg, "travel"); await pg.click('[data-v="1"]'); await pg.wait_for_timeout(500)
    bad, n = await pg.evaluate("""async()=>{const bad=[],z=()=>document.querySelector('[data-z=all]'),w=ms=>new Promise(r=>setTimeout(r,ms));for(const p of DATA.travel){let ok=false;z().hidden||z().click();await w(330);for(let k=0;k<7;k++){const g=[...document.querySelectorAll('.pin')].find(g=>g.dataset.m.split(',').includes(String(p._rank)));if(!g)break;if(!g.classList.contains('cl')){ok=true;break}g.dispatchEvent(new MouseEvent('click',{bubbles:true}));await w(330)}if(!ok)bad.push(p.t)}return [bad,DATA.travel.length]}""")
    assert not bad, f"can't reach on the map: {bad}"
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

async def main():
    async with async_playwright() as p:
        exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser"); b = await p.chromium.launch(**({"executable_path": exe} if exe else {}))
        await test("every tab, phone", all_tabs, b); await test("every tab, computer", all_tabs, b, phone=False); await test("every tab, small phone", all_tabs, b, size=(340, 640))
        await test("genres, phone", genres, b); await test("genres, computer", genres, b, phone=False); await test("search and sort", search_sort, b); await test("my ratings to picks", ratings, b)
        await test("saved picks", saved, b); await test("closing the popup", popup_closing, b); await test("one photo at a time", photos, b); await test("swiping to the next pick", next_pick, b); await test("arrow keys, computer", arrow_keys, b, phone=False); await test("filters come back on the way up", filters_return, b); await test("each tab reopens the last list", remembers, b); await test("slow pictures", slow, b, delay=700)
        await test("no internet", offline, b, net=False); await test("every place is reachable on the map", the_map, b, net=False); await test("dark mode follows the phone", theme, b, net=False, scheme="dark"); await test("fast tapping", rapid, b, net=False)
        await b.close()
    n = sum(r[1] is None for r in results); print(f"\n{n} of {len(results)} page tests passed"); sys.exit(n < len(results))
asyncio.run(main())
