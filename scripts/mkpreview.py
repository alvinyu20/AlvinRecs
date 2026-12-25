"""Draws the picture a texted link shows (preview.png, 1200x630) and the home-screen icon (icon-180.png).
Only needed again if the design changes: python3 mkpreview.py /path/to/nunito-latin-wght-normal.woff2  (npm: @fontsource-variable/nunito)
No numbers or titles in it, so it never goes out of date."""
import asyncio, base64, re, sys
from playwright.async_api import async_playwright
T = open("template.html", encoding="utf-8").read(); SPRITE = "".join(re.findall(r'<symbol id="i-(?:globe|pad|meeple|tv)".*?</symbol>', T, re.S))
FONT = base64.b64encode(open(sys.argv[1], "rb").read()).decode()
RING = '<svg viewBox="0 0 100 100"><g fill="none" stroke-width="11" stroke-linecap="round" transform="rotate(-90 50 50)">' + "".join(f'<circle cx="50" cy="50" r="38" stroke="{c}" pathLength="100" stroke-dasharray="15.5 84.5" stroke-dashoffset="{-25 * i - 4.7}"/>' for i, c in enumerate(("#17a2ae", "#1fb57a", "#f0a030", "#4f8bff"))) + '</g><text x="50" y="51" fill="#fff" font-family="Nunito" font-weight="900" font-size="42" text-anchor="middle" dominant-baseline="central">A</text></svg>'
CSS = f"@font-face{{font-family:Nunito;font-weight:200 1000;src:url(data:font/woff2;base64,{FONT})}}*{{box-sizing:border-box;margin:0}}body{{font-family:Nunito;background:#14181f;color:#fff}}"
CARDS = "".join(f'<div class="c" style="background:{c}"><svg><use href="#i-{i}"/></svg><b>{n}</b></div>' for n, i, c in (("Travel", "globe", "#0e7c86"), ("Games", "pad", "#14855a"), ("Board", "meeple", "#a0620f"), ("Watch", "tv", "#1f5fd6")))
PREVIEW = f"""<style>{CSS}body{{width:1200px;height:630px;display:grid;justify-items:center;align-content:center;gap:58px}}.t{{display:flex;align-items:center;gap:30px}}.t svg{{width:132px;height:132px}}h1{{font-size:84px;font-weight:900;letter-spacing:-.02em}}
.g{{display:flex;gap:26px}}.c{{width:232px;height:232px;border-radius:40px;display:grid;place-content:center;justify-items:center;gap:16px}}.c svg{{width:96px;height:96px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}.c b{{font-size:38px;font-weight:900}}</style>
<svg style="display:none">{SPRITE}</svg><div class="t">{RING}<h1>Claude Recs for Alvin</h1></div><div class="g">{CARDS}</div>"""
ICON = f"<style>{CSS}body{{width:180px;height:180px;display:grid;place-items:center}}svg{{width:152px;height:152px}}</style>{RING}"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        for html, w, h, f in ((PREVIEW, 1200, 630, "../preview.png"), (ICON, 180, 180, "../icon-180.png")):
            pg = await b.new_page(viewport=dict(width=w, height=h)); await pg.set_content(html); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(200); await pg.screenshot(path=f)
        await b.close()
if __name__ == "__main__": asyncio.run(main())
