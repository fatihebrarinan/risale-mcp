"""S13.19.3: Kaynaklar panelinde "devamını oku"yu başsız tarayıcıda dener (hesapsız okuyucu, genel sayfanın örnek
konuşması; API çağrısı yok).

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev --port 8011
    uv run --no-project --with playwright python scripts/sohbet-devam-dene.py [--url http://127.0.0.1:8011/sohbet/]

Örnek konuşmadaki her kaynağı açar (âyet, Risale, tefsir, klasik, hadis), ilk görünümün cümle ve paragraf sayısını,
vurgulu cümleyi ve düğmeleri yazar; "Devamı"na ve "Öncesi"ne iki kez basıp ne eklendiğini, ara başlıkları, okuyucunun
yerinin kaymadığını ("Öncesi"nde vurgulu cümlenin ekrandaki yeri) denetler. Ekranlar `data/interim/sohbet/devam/`.
"""
import argparse
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "devam"
BROWSER = "/usr/bin/brave-browser"

STATE = """() => {
  const flow = document.querySelector('#metin-akis');
  const vis = (id) => { const b = document.getElementById(id); return !!b && !b.hidden; };
  const words = flow ? flow.innerText.split(/\\s+/).filter(Boolean).length : 0;
  return {
    sentences: flow ? flow.querySelectorAll('p.cumle').length : 0,
    paragraphs: flow ? flow.querySelectorAll('.paragraf').length : 0,
    headings: flow ? [...flow.querySelectorAll('.ara-baslik')].map((h) => h.textContent) : [],
    marks: flow ? flow.querySelectorAll('mark').length : 0,
    before: vis('metin-once'), after: vis('metin-sonra'), words,
    errors: [...document.querySelectorAll('#metin-govde .hata')].map((e) => e.textContent),
    markTop: (() => { const m = document.querySelector('#metin-govde mark'); return m ? Math.round(m.getBoundingClientRect().top) : null; })(),
  };
}"""


async def press(page, which: str) -> dict | None:
    button = page.locator(f"#metin-{which}")
    if not await button.count() or not await button.is_visible():
        return None
    await button.evaluate("b => b.click()")
    await page.wait_for_function(f"() => !document.getElementById('metin-{which}').disabled", timeout=30000)
    await page.wait_for_timeout(300)
    return await page.evaluate(STATE)


async def run(url: str) -> int:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    problems = 0
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        page = await (await browser.new_context(viewport={"width": 1400, "height": 900})).new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(url)
        await page.goto(url + "#ornek")
        await page.wait_for_selector(".cevap")
        await page.wait_for_timeout(800)
        items = page.locator("#yan-liste .kaynak[data-g]")
        n = await items.count()
        if not n:
            print("Kaynaklar listesi boş")
            return 1
        for i in range(n):
            items = page.locator("#yan-liste .kaynak[data-g]")
            if await page.locator("#rehber-bildirim-sonra").is_visible():
                await page.locator("#rehber-bildirim-sonra").click()
            await page.evaluate("() => { const b = document.getElementById('yan-geri'); if (b && !b.hidden) b.click(); }")
            await items.nth(i).evaluate("b => b.click()")
            await page.wait_for_selector("#metin-govde p.cumle, #metin-govde .hata", timeout=30000)
            await page.wait_for_timeout(500)
            path = await page.locator("#metin-yol").inner_text()
            first = await page.evaluate(STATE)
            print(f"\n[{i + 1}] {path}\n  ilk: {first}")
            after = [await press(page, "sonra"), await press(page, "sonra")]
            for k, st in enumerate(after, 1):
                if st:
                    print(f"  devamı {k}: +{st['sentences'] - first['sentences']} cümle, {st['words']} kelime, "
                          f"başlıklar {st['headings']}, hatalar {st['errors']}")
                    first = st
            top = first["markTop"]
            before = [await press(page, "once"), await press(page, "once")]
            for k, st in enumerate(before, 1):
                if st:
                    moved = None if top is None or st["markTop"] is None else st["markTop"] - top
                    print(f"  öncesi {k}: {st['sentences']} cümle, başlıklar {st['headings']}, vurgunun kayması "
                          f"{moved}px, hatalar {st['errors']}")
                    if moved and abs(moved) > 4:
                        problems += 1
                    top = st["markTop"]
            st = await page.evaluate(STATE)
            problems += len(st["errors"])
            await page.screenshot(path=str(OUT / f"kaynak-{i + 1}.png"))
        if errors:
            print("\nsayfa hataları:", errors)
            problems += len(errors)
        await browser.close()
    print(f"\nsorun: {problems}; ekranlar {OUT}")
    return 1 if problems else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8011/sohbet/")
    raise SystemExit(asyncio.run(run(ap.parse_args().url)))
