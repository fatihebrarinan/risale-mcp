"""S34: modsuz sohbetin kapsam seçimini başsız tarayıcıda dener. Soru istekleri yakalanır: model çağrılmaz, ücretsizdir.

Yerel sunucu açık olmalı (`SOHBET_GENEL=1 … sohbet serve --dev`), deneme hesabı `deneme@example.com` yerelde kayıtlı.
Dener: mod düğmesi yok, kütüphane düğmesinin üç seçeneği (fare ve klavye), seçimin hatırlanması, isteğe giden kapsam,
örnek soru ve rastgele yer (S38), Ayarlar'da elle seçim, S34 öncesinin modlu konuşmasının açılması, telefon genişliği, İngilizce sayfa.
Ekran görüntüleri `data/interim/sohbet/kapsam/`.

    uv run --no-project --with playwright python scripts/sohbet-kapsam-dene.py [--url http://127.0.0.1:8010/sohbet/]
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/interim/sohbet/kapsam"
BROWSER = "/usr/bin/brave-browser"
SETUP = """
from risale_mcp.sohbet import Conversations
from risale_mcp.sohbet_hesap import Store
s = Store(); c = Conversations(s); e = "deneme@example.com"
done = {"raw": "", "markdown": "Eski modlu cevap.", "sources": [], "libraries": ["tefsir"], "mode": "ayet"}
ident, n = c.add(e, None, "Eski modlu soru", done)
s._run("UPDATE turns SET auto = 1 WHERE conversation = ?", (ident,))
print(s.open_session(e)); print(ident)
"""
CLEAN = "import sys; from risale_mcp.sohbet import Conversations; from risale_mcp.sohbet_hesap import Store; " \
        "Conversations(Store()).delete('deneme@example.com', sys.argv[1])"


def py(code: str, *args: str) -> str:
    return subprocess.run(["uv", "run", "python", "-c", code, *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


async def run(url: str) -> int:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    token, old = py(SETUP).split()
    bad, sent, errors = [], [], []

    def check(name: str, ok) -> None:
        print(("✓ " if ok else "✗ ") + name)
        if not ok:
            bad.append(name)

    async def answer(route):
        body = json.loads(route.request.post_data)
        sent.append(body)
        done = {"markdown": "Deneme cevabı.", "raw": "", "sources": [], "steps": [], "mode": body.get("mode"),
                "libraries": body.get("libraries"), "remaining": 9, "questions": 10}
        await route.fulfill(content_type="text/event-stream", body=f"event: done\ndata: {json.dumps(done)}\n\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=BROWSER)
        context = await browser.new_context(viewport={"width": 1280, "height": 860}, locale="tr-TR")
        await context.add_cookies([{"name": "sohbet_oturum", "value": token, "url": url}])
        page = await context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route("**/api/sor", answer)
        name = lambda: page.inner_text("#kutuphane-ad")      # noqa: E731

        async def ask(text: str) -> dict:
            await page.fill("#soru", text)
            await page.click("#gonder")
            await page.wait_for_selector(".tur .cevap p >> text=Deneme cevabı.")
            return sent[-1]
        try:
            await page.goto(url)
            await page.wait_for_selector("#baslat button")
            check("mod düğmesi yok", await page.locator("#kip-dugme, #kipler").count() == 0)
            check("varsayılan bütün kütüphaneler", await name() == "Bütün kütüphaneler")
            await page.click("#kapsam-dugme")
            check("üç seçenek", await page.locator("#kapsam-liste strong").all_inner_texts()
                  == ["Bütün kütüphaneler", "Yalnız Risale-i Nur", "Kendim seçeyim"])
            await page.screenshot(path=OUT / "1-menu.png")
            await page.keyboard.press("Escape")
            check("Escape kapatır", not await page.is_visible("#kapsam-liste"))
            body = await ask("Bakara 7'nin mukaddemesindeyim")
            check("serbest gider, bütün kütüphanelerle", body["mode"] == "serbest" and len(body["libraries"]) == 3
                  and "risale" not in body)
            check("cevabın başında mod notu, soruda etiket yok", await page.locator(".oto-not, .soru-etiket").count() == 0)

            await page.click("#yeni")
            await page.click("#kapsam-dugme")
            await page.keyboard.press("ArrowDown")
            await page.keyboard.press("Enter")
            check("klavyeyle Yalnız Risale-i Nur", await name() == "Yalnız Risale-i Nur")
            await page.reload()
            await page.wait_for_selector("#baslat button")
            check("yenilenince durur", await name() == "Yalnız Risale-i Nur")
            body = await ask("Sabır nedir?")
            check("istek yalnız Risale", body["mode"] == "risale" and body["libraries"] == [] and "risale_off" not in body)
            check("soruda kapsam etiketi", await page.inner_text(".soru-etiket") == "Yalnız Risale-i Nur")
            await page.screenshot(path=OUT / "2-risale.png")

            await page.click("#yeni")
            await page.click("#kapsam-dugme")
            await page.click("#kapsam-kendim")
            check("Kendim seçeyim Ayarlar'ı açar", await page.is_visible("#ayar-kutuphaneler"))
            await page.locator("#kutuphane-secimleri > .kutuphane-secim input").nth(1).click()      # Tefsir kapanır
            await page.screenshot(path=OUT / "3-ayarlar.png")
            await page.keyboard.press("Escape")
            check("elle seçim kısa adla", await name() == "Risale · Hadis · Klasik")
            body = await ask("Sabır")
            check("istek elle seçimle", body["mode"] == "serbest" and sorted(body["libraries"]) == ["hadis", "klasik"])
            await page.click("#yeni")
            await page.click("#kapsam-dugme")
            check("menüde Kendim seçili", await page.get_attribute("#kapsam-kendim", "aria-selected") == "true")
            await page.click("#kapsam-hepsi")
            check("bütün kütüphanelere dönülür", await name() == "Bütün kütüphaneler")

            # S38: iki düğme; yer gerçek uçtan gelir, soru yine yakalanır
            check("iki düğme", await page.locator("#baslat button").all_inner_texts() == ["Rastgele bir yer aç", "Örnek soru sor"])
            await page.screenshot(path=OUT / "5-yeni.png")
            books = "#bos .kt"
            before = await page.get_attribute(books, "d")
            await page.wait_for_timeout(1500)
            check("simge döner", await page.get_attribute(books, "d") != before)
            await page.click("#rastgele-yer")
            await page.wait_for_selector(".tur .cevap p >> text=Deneme cevabı.")
            body = sent[-1]
            check("yer hemen sorulur, kimliğiyle", body.get("place") and body["question"].endswith("\n\nBu yer ne anlatıyor?"))
            check("balon: metin, adres, soru", await page.evaluate("""[...document.querySelector('.yer-balon').children]
                  .map((x) => x.className.split(' ')[0]).filter((x) => x !== 'yer-ac').join()""") == "yer-metin,yer-adres,yer-soru")
            await page.screenshot(path=OUT / "6-yer.png")
            await page.click(".yer-adres")
            await page.wait_for_selector("#metin-akis p")
            check("adres metni panelde açar", await page.inner_text("#metin-akis") != "")
            await page.screenshot(path=OUT / "7-panel.png")
            await page.click(".baska-yer")
            await page.wait_for_selector(".tur:nth-child(2) .cevap p >> text=Deneme cevabı.")
            check("başka yer aynı konuşmada, düğme yalnız sonda", sent[-1]["place"] != body["place"]
                  and await page.locator(".baska-yer:visible").count() == 1)
            await page.click("#yeni")
            await page.click("#ornek-soru")
            await page.wait_for_selector(".tur .cevap p >> text=Deneme cevabı.")
            check("örnek soru hemen sorulur", sent[-1]["question"].endswith("?") and "place" not in sent[-1])
            await page.click("#yeni")

            await page.goto(f"{url}#k/{old}")
            await page.reload()
            await page.wait_for_selector(".tur .cevap p >> text=Eski modlu cevap.")
            check("eski modlu konuşma açılır, notu yok", await page.locator(".oto-not").count() == 0)

            await page.click("#yeni")
            await page.set_viewport_size({"width": 360, "height": 740})
            check("telefonda özet", (await page.inner_text("#secenek-ozet")).startswith("Bütün kütüphaneler · Özlü"))
            await page.click("#secenek-ac")
            await page.click("#kapsam-dugme")
            box = await page.locator("#kapsam-liste").bounding_box()
            check(f"telefonda menü ekranda ({box})", box["x"] >= 0 and box["x"] + box["width"] <= 360 and box["y"] >= 0)
            check("yatay taşma yok", await page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            await page.screenshot(path=OUT / "4-telefon.png")
            await page.keyboard.press("Escape")
            await page.reload()
            await page.wait_for_selector("#baslat button")
            await page.screenshot(path=OUT / "8-telefon-yeni.png")
            await page.click("#rastgele-yer")
            await page.wait_for_selector(".tur .cevap p >> text=Deneme cevabı.")
            check("telefonda balon taşmaz", await page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            await page.screenshot(path=OUT / "9-telefon-yer.png")

            await page.set_viewport_size({"width": 1280, "height": 860})
            await page.goto(url + "en/")
            await page.wait_for_selector("#kapsam-dugme")
            await page.click("#kapsam-dugme")
            check("İngilizce", await page.locator("#kapsam-liste strong").all_inner_texts()
                  == ["All libraries", "Risale-i Nur only", "Let me choose"])
            check(f"sayfa hatası yok {errors}", not errors)
        finally:
            py(CLEAN, old)
            await browser.close()
    print(f"{len(bad)} hata")
    return 1 if bad else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8010/sohbet/")
    raise SystemExit(asyncio.run(run(parser.parse_args().url)))
