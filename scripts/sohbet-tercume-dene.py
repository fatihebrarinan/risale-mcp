"""S21.2: Kaynaklar panelindeki "Türkçesi"ni başsız tarayıcıda dener (hesapsız okuyucu, örnek konuşma).

Yerel sunucu açık olmalı, genel sayfa ve öbür kütüphaneler süreç içinde (veritabanları bu makinede), `.env`'de
`OPENROUTER_API_KEY` (bir iki tercüme, ≈1–2 sent; önbellekteyse hiç):

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev --port 8011
    uv run --no-project --with playwright python scripts/sohbet-tercume-dene.py [--url http://127.0.0.1:8011/sohbet/]

Örnek konuşmayı açar, İhyâ kaynağını panelde açar, çubuğu ve düğmeyi denetler, işaretli cümleleri çevirir; sonra
bir cümleyi seçip düğmenin "Seçilen yerin Türkçesi (1 cümle)" olduğunu ve kopyalanan sözün damgasını denetler.
Ekran görüntüleri `data/interim/sohbet/tercume/`.
"""
import argparse
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "tercume"
BROWSER = "/usr/bin/brave-browser"


async def run(url: str) -> None:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        ctx = await browser.new_context(viewport={"width": 1400, "height": 900})
        await ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(url)
        await page.goto(url + "#ornek")
        await page.wait_for_selector(".cevap")
        await page.wait_for_timeout(800)
        if await page.locator("#rehber-bildirim-kapat").is_visible():   # ilk girişin rehber bildirimi tıklamayı örter
            await page.locator("#rehber-bildirim-kapat").click()
        found = False                     # Arapça cümlesi olan ilk kaynak (örnekte İhyâ, Râzî, Mecma')
        refs = page.locator(".cevap .ref")
        at = 0
        for i in range(await refs.count()):
            at = i
            await refs.nth(i).click()
            await page.wait_for_selector("#metin-govde p.cumle", timeout=30000)
            await page.wait_for_timeout(300)
            if await page.locator("#metin-govde p.cumle[data-id]").count():
                found = True
                print("kaynak:", await page.locator("#metin-yol").inner_text())
                break
        if not found:
            raise SystemExit("örnek konuşmada Arapça kaynak yok")
        button = page.locator("#tercume-dugme")
        print("düğme:", await button.inner_text())
        await page.screenshot(path=str(OUT / "1-panel.png"))
        await button.click()
        await page.wait_for_selector("#metin-govde .tercume", timeout=90000)
        n = await page.locator("#metin-govde .tercume").count()
        print("tercüme kutusu:", n, "| not:", await page.locator(".tercume-not").count())
        print("ilk:", (await page.locator("#metin-govde .tercume").first.inner_text())[:200])
        print("düğme sonra:", await button.inner_text(), "| görünür:", await button.is_visible())
        await page.screenshot(path=str(OUT / "2-tercume.png"))
        # bir cümle seç: düğme seçimi söylemeli
        await page.evaluate("""() => {
            const p = [...document.querySelectorAll('#metin-govde p.cumle[data-id]')].find(x => !x.dataset.tr);
            if (!p) return;
            const r = document.createRange(); r.selectNodeContents(p);
            const s = getSelection(); s.removeAllRanges(); s.addRange(r);
            document.dispatchEvent(new Event('selectionchange'));
        }""")
        await page.wait_for_timeout(300)
        print("seçimle düğme:", await button.inner_text())
        # tercümeden kopyalama damgası
        await page.evaluate("""() => {
            const t = document.querySelector('#metin-govde .tercume');
            const r = document.createRange(); r.selectNodeContents(t);
            const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        }""")
        await page.keyboard.press("Control+C")
        await page.wait_for_timeout(200)
        clip = await page.evaluate("navigator.clipboard.readText()")
        print("kopya damgalı:", "yapay zekâ tercümesidir" in clip)
        # S21: aynı kaynağa yeniden girince Türkçe kendiliğinden gelir (önbellekten, metinle); gizlenince kalkar
        await refs.nth(0 if at else 1).click()
        await page.wait_for_timeout(1500)
        await refs.nth(at).click()
        await page.wait_for_selector("#metin-govde p.cumle[data-id]")
        await page.wait_for_timeout(800)
        print("yeniden girince tercüme:", await page.locator("#metin-govde .tercume").count(),
              "| düğme:", await button.inner_text() if await button.is_visible() else "(gizli)")
        await page.locator("#tercume-gizle").click()
        print("gizleyince:", await page.locator("#metin-govde .tercume").count(),
              "| düğme:", await button.inner_text())
        await page.screenshot(path=str(OUT / "3-gizli.png"))
        print("sayfa hataları:", errors or "yok")
        await browser.close()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://127.0.0.1:8011/sohbet/")
    asyncio.run(run(p.parse_args().url))


if __name__ == "__main__":
    main()
