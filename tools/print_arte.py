import asyncio,sys
from playwright.async_api import async_playwright
F="/tmp/fonts/node_modules/@fontsource"
CSS="".join(f"@font-face{{font-family:'Big Shoulders Display';font-weight:{w};src:url(file://{F}/big-shoulders-display/files/big-shoulders-display-latin-{w}-normal.woff2)}}" for w in (600,800,900))
CSS+="".join(f"@font-face{{font-family:'Figtree';font-weight:{w};src:url(file://{F}/figtree/files/figtree-latin-{w}-normal.woff2)}}" for w in (400,500,600,700))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"])
        pg=await b.new_page(viewport={"width":1120,"height":1400},device_scale_factor=1)
        await pg.route("https://fonts.googleapis.com/**",lambda r:r.abort()); await pg.route("https://fonts.gstatic.com/**",lambda r:r.abort())
        await pg.goto("file://"+sys.argv[1]); await pg.add_style_tag(content=CSS); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(400)
        await pg.locator("#arte").screenshot(path=sys.argv[2]); await b.close()
asyncio.run(main())
