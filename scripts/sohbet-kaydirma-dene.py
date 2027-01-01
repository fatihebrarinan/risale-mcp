"""S39: yeni sorulan soru ekranın en üstüne gelir mi, cevap bitince orada kalır mı; başsız tarayıcıda dener.

Cevaplar sahtedir (sayfadaki `fetch` değiştirilir), API çağrısı yapılmaz, hesap gerekmez:

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev --port 8031
    uv run --no-project --with playwright python scripts/sohbet-kaydirma-dene.py [--url http://127.0.0.1:8031/sohbet/]

Geniş ekranda ve telefon genişliğinde dört soru sorar (kısa ve uzun cevap), sorunun akışın üst kenarına uzaklığını
akış sürerken ve bitince ölçer; cevap gelirken yukarı kaydıran okuyucunun yerinin değişmediğini ve pencere boyu
değişince (telefonda klavye kapanınca) sorunun yerinde kaldığını denetler. Ekranlar `data/interim/sohbet/kaydirma/`.
"""
import argparse
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "kaydirma"
BROWSER = "/usr/bin/brave-browser"
GAP = 16                                  # `.tur` scroll-margin-top

FAKE = """() => {
  const real = window.fetch.bind(window);
  const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
  window.fetch = (url, opt) => {
    if (!/api\\/sor$/.test(String(url))) return real(url, opt);
    const q = JSON.parse(opt.body).question, long = /uzun/.test(q), size = long ? 30 : 2;
    const parts = Array.from({ length: size }, (_, i) => `Paragraf ${i + 1}: ` + 'cevabın sözleri burada akar. '.repeat(long ? 8 : 2) + '\\n\\n');
    const enc = new TextEncoder();
    const body = new ReadableStream({ async start(c) {
      const send = (event, data) => c.enqueue(enc.encode(`event: ${event}\\ndata: ${JSON.stringify(data)}\\n\\n`));
      for (let i = 1; i <= 6; i++) { send('status', { text: `Aranıyor: ${i}`, step: true }); await wait(60); }
      for (const text of parts) { send('delta', { text }); await wait(50); }
      await wait(1500);
      send('done', { markdown: parts.join(''), sources: [], steps: ['Aranıyor: 1', 'Aranıyor: 2'], raw: parts.join(''), reads: [] });
      c.close();
    } });
    return Promise.resolve(new Response(body, { status: 200, headers: { 'Content-Type': 'text/event-stream' } }));
  };
}"""
# son sorunun ve akışın yeri: `top` akışın üst kenarından uzaklık
STATE = """() => { const m = document.getElementById('akis'), t = document.querySelectorAll('#konusma .tur'), last = t[t.length - 1];
  return { top: Math.round(last.getBoundingClientRect().top - m.getBoundingClientRect().top), scroll: Math.round(m.scrollTop),
           max: m.scrollHeight - m.clientHeight, turns: t.length }; }"""


SETTLED = """() => { const m = document.getElementById('akis'), w = window;
  if (w._top !== m.scrollTop) { w._top = m.scrollTop; w._since = performance.now(); }
  return document.querySelector('#gonder').disabled && performance.now() - w._since > 300; }"""


async def run(url: str) -> int:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0

    def check(name: str, ok: bool, state: dict) -> None:
        nonlocal bad
        bad += not ok
        print("ok  " if ok else "HATA", name, state)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        async def one_size(name: str, width: int, height: int) -> None:
            page = await (await browser.new_context(viewport={"width": width, "height": height})).new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            await page.goto(url)
            await page.evaluate(FAKE)

            async def ask(q: str) -> None:
                await page.evaluate("() => { window._top = null; }")
                await page.locator("#soru").fill(q)
                await page.locator("#soru").press("Enter")

            async def done() -> None:
                await page.wait_for_function("() => !document.getElementById('gonder').disabled", timeout=20000)
                await page.wait_for_timeout(300)

            for i, q in enumerate(("İlk soru, kısa", "İkinci soru, kısa", "Üçüncü soru, uzun", "Dördüncü soru, kısa"), 1):
                await ask(q)
                # yumuşak kaydırma bitene kadar (yeri 300 ms değişmeyince), cevap hâlâ gelirken
                await page.wait_for_function(SETTLED, polling=100, timeout=10000)
                check(f"{name} {i}. ölçü cevap bitmeden", await page.locator("#gonder").is_disabled(), {})
                s = await page.evaluate(STATE)
                check(f"{name} {i}. soru akarken üstte", abs(s["top"] - GAP) <= 1, s)
                await page.screenshot(path=str(OUT / f"{name}-{i}-akarken.png"))
                await done()
                s = await page.evaluate(STATE)
                check(f"{name} {i}. soru bitince üstte", abs(s["top"] - GAP) <= 1, s)
                if i == 1:
                    check(f"{name} ilk kısa cevapta boş kaydırma yok", s["max"] <= 1, s)
                await page.screenshot(path=str(OUT / f"{name}-{i}-bitince.png"))

            # klavye açılıp kapanır gibi: akışın boyu küçülür, büyür
            await page.set_viewport_size({"width": width, "height": height - 300})
            await page.wait_for_timeout(200)
            await page.set_viewport_size({"width": width, "height": height})
            await page.wait_for_timeout(200)
            s = await page.evaluate(STATE)
            check(f"{name} pencere boyu değişince soru yerinde", abs(s["top"] - GAP) <= 1, s)

            # cevap gelirken önceki cevaba dönen okuyucu orada kalır
            await ask("Beşinci soru, uzun")
            await page.wait_for_timeout(900)
            await page.evaluate("() => { document.getElementById('akis').scrollTop -= 400; }")
            before = await page.evaluate(STATE)
            await done()
            after = await page.evaluate(STATE)
            check(f"{name} yukarı kaydıran yerinde kalır", abs(before["scroll"] - after["scroll"]) <= 1, {"önce": before, "sonra": after})
            # cevabın içinde ilerleyen okuyucunun baktığı satır kaymaz
            await ask("Altıncı soru, uzun")
            await page.wait_for_timeout(2200)
            await page.evaluate("() => { document.getElementById('akis').scrollTop += 500; }")
            line = """() => { const top = document.getElementById('akis').getBoundingClientRect().top;
              const p = [...document.querySelectorAll('#konusma .tur:last-child .cevap > *')].find((n) => n.getBoundingClientRect().top >= top);
              return [p.textContent.slice(0, 12), p.getBoundingClientRect().top]; }"""
            one = await page.evaluate(line)
            await done()
            two = await page.evaluate(line)
            check(f"{name} okunan satır yerinde", one[0] == two[0] and abs(one[1] - two[1]) <= 1, {"önce": one, "sonra": two})
            check(f"{name} sayfa hatası yok", not errors, {"hatalar": errors})
        await asyncio.gather(one_size("genis", 1440, 880), one_size("telefon", 390, 780))
        await browser.close()
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8031/sohbet/")
    raise SystemExit(1 if asyncio.run(run(ap.parse_args().url)) else 0)
