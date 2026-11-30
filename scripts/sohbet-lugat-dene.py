"""S13.19.2: Kaynaklar panelinde lügatı başsız tarayıcıda dener (hesapsız okuyucu, örnek konuşma; API çağrısı yok).

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev --port 8011
    uv run --no-project --with playwright python scripts/sohbet-lugat-dene.py [--url http://127.0.0.1:8011/sohbet/]

Örnek konuşmada Risale metni olan ilk kaynağı açar, "Lügat: açık" çubuğunu denetler, cümlenin kelimelerine sırayla
dokunup ilk açılan kutuyu yazar, kapatıp anahtarı kapatır (kapalıyken kutu açılmamalı). Ekran `data/interim/sohbet/lugat/`.
"""
import argparse
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "lugat"
BROWSER = "/usr/bin/brave-browser"

WORDS = """() => {
  const out = [];
  for (const p of document.querySelectorAll('#metin-govde p.cumle:not([data-id])')) {
    const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const re = /[\\p{L}’']{5,}/gu; let m;
      while ((m = re.exec(n.data))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
        const b = r.getBoundingClientRect(); if (b.width) out.push([m[0], b.left + b.width / 2, b.top + b.height / 2]); } }
    if (out.length > 40) break;
  }
  return out;
}"""


async def tap_until_box(page) -> tuple[str, str] | None:
    for word, x, y in (await page.evaluate(WORDS))[:40]:
        await page.mouse.click(x, y)
        await page.wait_for_timeout(120)
        if await page.locator("#lugat").count():
            return word, (await page.locator("#lugat").inner_text())[:300]
    return None


async def run(url: str) -> None:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        page = await (await browser.new_context(viewport={"width": 1400, "height": 900})).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(url)
        await page.goto(url + "#ornek")
        await page.wait_for_selector(".cevap")
        await page.wait_for_timeout(800)
        refs = page.locator(".cevap .ref")
        for i in range(await refs.count()):
            await refs.nth(i).click()
            await page.wait_for_selector("#metin-govde p.cumle", timeout=30000)
            await page.wait_for_timeout(400)
            if await page.locator("#metin-govde .lugat-cubuk").count():
                break
        print("kaynak:", await page.locator("#metin-yol").inner_text())
        print("çubuk:", await page.locator("#metin-govde .lugat-cubuk").inner_text())
        hit = await tap_until_box(page)
        print("dokunulan:", hit[0] if hit else None)
        print("kutu:", hit[1].replace("\n", " | ") if hit else None)
        await page.screenshot(path=str(OUT / "1-kutu.png"))
        await page.locator("#lugat .lugat-kapat").click()
        await page.locator("#metin-govde .lugat-cubuk button").click()
        await page.wait_for_selector("#metin-govde .lugat-cubuk")
        await page.wait_for_timeout(500)
        print("kapatınca çubuk:", await page.locator("#metin-govde .lugat-cubuk").inner_text())
        print("kapalıyken kutu:", await tap_until_box(page))
        print("sayfa hataları:", errors or "yok")
        await browser.close()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://127.0.0.1:8011/sohbet/")
    asyncio.run(run(p.parse_args().url))


if __name__ == "__main__":
    main()
