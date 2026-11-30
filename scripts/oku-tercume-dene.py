"""S21.3: okuma platformunda müfessirlerin "Türkçesi"ni başsız tarayıcıda dener (yerel).

Önce bir birimin verisi (`uv run python scripts/oku-veri.py --birim 34`) ve yerel sohbet servisi gerekir:

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev --port 8011
    uv run --no-project --with playwright python scripts/oku-tercume-dene.py [--birim 34] [--sohbet http://127.0.0.1:8011/sohbet/]

Platformun statik dosyaları geçici bir sunucudan açılır; `/ben` taklit edilir, `/api/tercume` Caddy'nin yaptığı gibi
sohbet servisinin `okuma/api/tercume…` yollarına, yerel giriş veritabanındaki deneme hesabının oturumuyla geçirilir
(`deneme-tercume@example.com`, yalnız bu makinede). Ekran görüntüleri `data/interim/oku-tercume/`.
"""
import argparse
import asyncio
import functools
import http.server
import json
import subprocess
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "oku-tercume"
SITE = ROOT / "data" / "interim" / "oku"
BROWSER = "/usr/bin/brave-browser"
EMAIL = "deneme-tercume@example.com"

SESSION = """
import secrets
from risale_mcp.site_auth import Store
s = Store()
if not s.exists(EMAIL):
    s.add_user(EMAIL, secrets.token_urlsafe(16))
print(s.open_session(EMAIL))
"""


def serve() -> int:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd.server_address[1]


async def run(unit: str, sohbet: str) -> None:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    token = subprocess.run(["uv", "run", "python", "-c", f"EMAIL = {EMAIL!r}\n" + SESSION], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    port = serve()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        ctx = await browser.new_context(viewport={"width": 1300, "height": 900})
        await ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route("**/ben", lambda r: r.fulfill(json={"name": "Deneme", "scope": "oku", "welcomed": True,
                                                             "toured": True}))

        async def proxy(route):
            path = route.request.url.split("/api/", 1)[1]
            api = await ctx.request.post(sohbet + "okuma/api/" + path, data=route.request.post_data,
                                         headers={"Content-Type": "application/json",
                                                  "Cookie": f"taslak_oturum={token}"}, timeout=120000)
            await route.fulfill(status=api.status, body=await api.body(), content_type="application/json")
        await page.route("**/api/tercume", proxy)
        await page.route("**/api/tercume/hazir", proxy)
        await page.route("**/api/yer", lambda r: r.fulfill(json={}))
        await page.goto(f"http://127.0.0.1:{port}/index.html#/{unit}")
        await page.wait_for_selector("#main h1")
        summary = page.locator("#main details > summary", has_text="Müfessirler")
        await summary.click()
        unit_box = page.locator("#main details.tf").first
        await unit_box.locator("summary").click()
        await page.wait_for_selector("#main details.tf span.cm")
        button = unit_box.locator("button.trbtn")
        print("düğme:", await button.inner_text())
        await button.click()
        await page.wait_for_selector("#main .trx p.tr", timeout=90000)
        print("çevrilen cümle:", await unit_box.locator("span.cm[data-tr]").count(),
              "| ilk:", (await unit_box.locator(".trx p.tr").first.inner_text())[:160])
        print("düğme sonra:", await button.inner_text())
        await page.screenshot(path=str(OUT / "1-tercume.png"))
        await page.evaluate("""() => {
            const x = [...document.querySelectorAll('#main details.tf span.cm')].find(s => !s.dataset.tr);
            const r = document.createRange(); r.selectNodeContents(x);
            const s = getSelection(); s.removeAllRanges(); s.addRange(r);
            document.dispatchEvent(new Event('selectionchange'));
        }""")
        await page.wait_for_timeout(300)
        print("seçimle düğme:", await button.inner_text())
        await page.evaluate("""() => {
            const t = document.querySelector('#main .trx p.tr');
            const r = document.createRange(); r.selectNodeContents(t);
            const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        }""")
        await page.keyboard.press("Control+C")
        await page.wait_for_timeout(200)
        print("kopya damgalı:", "yapay zekâ tercümesidir" in await page.evaluate("navigator.clipboard.readText()"))
        # S21: sayfayı yeniden açınca birimdeki tercümeler önbellekten kendiliğinden gelir; gizlenince kalkar
        await page.reload()
        await page.wait_for_selector("#main h1")
        await page.locator("#main details > summary", has_text="Müfessirler").click()
        unit_box = page.locator("#main details.tf").first
        await unit_box.locator("summary").click()
        await page.wait_for_selector("#main details.tf .trx p.tr", timeout=20000)
        print("yeniden açınca tercüme:", await unit_box.locator(".trx p.tr").count(),
              "| düğme:", await unit_box.locator("button.trbtn").inner_text())
        await unit_box.locator("a.trhide").click()
        print("gizleyince:", await unit_box.locator(".trx").count(), "| düğme:", await unit_box.locator("button.trbtn").inner_text())
        print("sayfa hataları:", errors or "yok")
        await browser.close()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--birim", default="34")
    p.add_argument("--sohbet", default="http://127.0.0.1:8011/sohbet/")
    a = p.parse_args()
    asyncio.run(run(a.birim, a.sohbet))


if __name__ == "__main__":
    main()
