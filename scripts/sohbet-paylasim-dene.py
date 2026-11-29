"""S13.19.1: paylaşım bağlantısını başsız tarayıcıda dener (API çağrısı yok).

Yerel sunucu açık olmalı (`uv run --extra sohbet python -m risale_mcp.sohbet serve --dev`). Deneme hesabına
(`deneme@example.com`) saklanan iki turlu bir konuşma yazar, açar; ikinci cevabın "Paylaş"ıyla pencereyi açar,
"konuşmanın buraya kadarı" bağlantısını oluşturur, aynı bağlantının ikinci kez geldiğini, Ayarlar › Konuşmalar'daki
listeyi dener; bağlantıyı çerezsiz bir tarayıcıda (geniş ve telefon) açar: şerit, iki tur, soldaki panelin ve soru
kutusunun yokluğu, kaynağa dokununca metin, "Bildirin". Sonunda bağlantıyı kaldırır, sayfanın 404 verdiğini ve
konuşmayı siler. Ekran görüntüleri `data/interim/sohbet/paylasim/`:

    uv run --no-project --with playwright python scripts/sohbet-paylasim-dene.py [--url http://127.0.0.1:8010/sohbet/]
"""
import argparse
import asyncio
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "paylasim"
BROWSER = "/usr/bin/brave-browser"
EMAIL = "deneme@example.com"

SEED = f"""
import sys
from risale_mcp.sohbet import Conversations
from risale_mcp.sohbet_hesap import Store
store = Store()
if not store.exists({EMAIL!r}):
    code, _ = store.new_code({EMAIL!r}, 10); store.redeem({EMAIL!r}, code, "deneme-parolasi-uzun")
convs = Conversations(store)
if sys.argv[1:2] == ["sil"]:
    convs.delete({EMAIL!r}, sys.argv[2]); raise SystemExit
src = {{"n": 1, "id": "sozler/10/on-iki-hakikat/hakikat-09/c032", "source_name": "e-Risale",
        "cite_as": "Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat › “Teşkilce, sûretçe birbirinden…”"}}
one = {{"raw": "", "markdown": 'İlk cevap.\\n\\n> "Teşkilce, sûretçe birbirinden ayrı, hiç şaşırtmaz." [1]', "sources": [src]}}
two = {{"raw": "", "markdown": "İkinci cevap, aynı yere dayanır [1].", "sources": [src]}}
ident, _ = convs.add({EMAIL!r}, None, "Paylaşım denemesi: Dokuzuncu Hakikat", one)
convs.add({EMAIL!r}, ident, "Devamını anlatır mısın?", two)
print(ident)
"""


def py(code: str, *args: str) -> str:
    out = subprocess.run(["uv", "run", "python", "-c", code, *args], cwd=ROOT, capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(out.stderr)
    return out.stdout.strip()


def check(ok: bool, what: str, failures: list) -> None:
    print(("✓ " if ok else "✗ ") + what)
    if not ok:
        failures.append(what)


async def run(url: str) -> None:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    ident = py(SEED)
    token = py(f"from risale_mcp.sohbet_hesap import Store; print(Store().open_session({EMAIL!r}))")
    host = url.split("://", 1)[1].split("/", 1)[0].split(":")[0]
    failures: list[str] = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)
        ctx = await browser.new_context(viewport={"width": 1400, "height": 900})
        await ctx.add_cookies([{"name": "sohbet_oturum", "value": token, "domain": host, "path": "/"}])
        page = await ctx.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(f"{url}#k/{ident}")
        await page.wait_for_selector(".tur:nth-child(2) .paylas-dugme")
        check(await page.locator(".paylas-dugme").count() == 2, "her cevabın altında Paylaş", failures)
        await page.locator(".tur").nth(1).locator(".paylas-dugme").click()
        dlg = page.locator("#paylas")
        await dlg.wait_for(state="visible")
        check(await page.locator("#paylas-kapsam").is_visible(), "ikinci cevapta kapsam seçimi", failures)
        check(await page.locator('input[value="konusma"]').is_checked(), "varsayılan: konuşmanın buraya kadarı",
              failures)
        await page.screenshot(path=OUT / "1-pencere.png")
        await page.click("#paylas-olustur")
        await page.wait_for_selector("#paylas-sonuc:not([hidden])")
        link = await page.input_value("#paylas-adres")
        check("/p/" in link, f"bağlantı: {link}", failures)
        await page.screenshot(path=OUT / "2-baglanti.png")
        await page.click('input[value="cevap"]')
        check(await page.locator("#paylas-olustur").is_visible(), "kapsam değişince yeni bağlantı düğmesi", failures)
        await page.click('input[value="konusma"]')
        check(await page.input_value("#paylas-adres") == link, "aynı kapsamda aynı bağlantı", failures)
        await page.click("#paylas-kapat")
        await page.locator(".tur").first.locator(".paylas-dugme").click()
        check(not await page.locator("#paylas-kapsam").is_visible(), "ilk cevapta kapsam seçimi yok", failures)
        await page.click("#paylas-kapat")
        await page.click("#ayarlar-ac")
        await page.click("#sekme-konusmalar")
        await page.wait_for_selector("#paylasimlar a")
        check(await page.locator("#paylasimlar a").count() >= 1, "Ayarlar › Konuşmalar'da bağlantı listesi", failures)
        await page.screenshot(path=OUT / "3-ayarlar.png")
        await page.click("#ayarlar-kapat")
        # paylaşılan sayfa çerezsiz tarayıcıda
        path = link.split("/p/", 1)[1]
        shared_url = f"{url}p/{path}"
        for name, size in (("genis", {"width": 1400, "height": 900}), ("telefon", {"width": 390, "height": 844})):
            viewer = await browser.new_context(viewport=size)
            v = await viewer.new_page()
            v.on("pageerror", lambda e: errors.append(str(e)))
            response = await v.goto(shared_url)
            check(response.status == 200 and response.headers.get("x-robots-tag") == "noindex",
                  f"{name}: sayfa açık ve noindex", failures)
            await v.wait_for_selector(".tur")
            check(await v.locator(".tur").count() == 2, f"{name}: iki tur", failures)
            check(await v.locator("#paylasim-serit").is_visible(), f"{name}: paylaşılan konuşma şeridi", failures)
            check(not await v.locator("#sol").is_visible() and not await v.locator("#soru-formu").is_visible(),
                  f"{name}: sol panel ve soru kutusu yok", failures)
            check(await v.locator(".paylas-dugme, .geri").count() == 0, f"{name}: oy ve paylaş düğmesi yok", failures)
            await v.locator(".cevap .ref").first.click()
            await v.wait_for_selector("#metin-govde mark", timeout=10000)
            check("Teşkilce" in await v.inner_text("#metin-govde"), f"{name}: kaynağın metni çerezsiz açıldı",
                  failures)
            await v.screenshot(path=OUT / f"4-paylasilan-{name}.png", full_page=True)
            if name == "genis":
                await v.keyboard.press("Escape")
                await v.click("#paylasim-bildir")
                await v.wait_for_selector("#paylasim-bildir-durum:has-text('ulaştı')", timeout=10000)
                check("ulaştı" in await v.inner_text("#paylasim-bildir-durum"), "Bildirin", failures)
            await viewer.close()
        # kaldırma
        await page.locator(".tur").nth(1).locator(".paylas-dugme").click()
        if not await page.locator("#paylas-sonuc").is_visible():
            await page.click("#paylas-olustur")
            await page.wait_for_selector("#paylas-sonuc:not([hidden])")
        await page.click("#paylas-kaldir")
        await page.wait_for_selector("#paylas-durum:has-text('kaldırıldı')", timeout=10000)
        gone = await (await browser.new_context()).new_page()
        check((await gone.goto(shared_url)).status == 404, "kaldırılan bağlantı 404", failures)
        check(not errors, "sayfa hatası yok" + (f": {errors}" if errors else ""), failures)
        await browser.close()
    py(SEED, "sil", ident)
    print(f"\n{'hepsi geçti' if not failures else f'{len(failures)} denetim tutmadı'}; ekran görüntüleri {OUT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8010/sohbet/")
    asyncio.run(run(parser.parse_args().url))
