"""A5.3–A5.4: "Konunun geçtiği yerler" listesini başsız tarayıcıda dener (API çağrısı yok).

Yerel sunucu açık olmalı, genel sayfa ve öbür kütüphaneler süreç içinde (veritabanları bu makinede):

    SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet serve --dev
    uv run --no-project --with playwright python scripts/sohbet-yerler-dene.py <blok.md> [--url http://127.0.0.1:8010/sohbet/]

`<blok.md>`: bir taramanın cevabı (`:::yerler` bloğuyla; `yerler.block`). Deneme hesabına (`deneme@example.com`) bu
cevapla bir konuşma kurar, açar ve dener: ekin başlığı, ilk 10 satır, "10 yer daha göster", tefsir satırında âyet,
işaretli kelimeler ve "Bu âyeti incele" (soru kutusu ve mod), Risale satırında konkordans, hadis satırında rivayet.
Ekran görüntüleri `data/interim/sohbet/yerler/`.
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "yerler"
BROWSER = "/usr/bin/brave-browser"
EMAIL = "deneme@example.com"

SEED = """
import json, sys
from risale_mcp.sohbet import Conversations
from risale_mcp.sohbet_hesap import Store
store = Store()
if not store.exists(EMAIL):
    raise SystemExit("deneme hesabı yok: önce scripts/sohbet-arayuz-dene.py'nin açtığı hesap gerekir")
convs = Conversations(store)
ident, _ = convs.add(EMAIL, None, "Sabır taraması (deneme)", {"raw": "", "markdown": open(sys.argv[1]).read(), "sources": []})
print(ident, store.open_session(EMAIL))
"""


async def run(url: str, block: Path) -> None:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    out = subprocess.run(["uv", "run", "python", "-c", f"EMAIL = {EMAIL!r}\n" + SEED, str(block)], cwd=ROOT,
                         capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(out.stderr)
    ident, token = out.stdout.split()
    origin = url.split("/sohbet")[0]
    checks: list[tuple[str, bool]] = []
    check = lambda name, ok: checks.append((name, bool(ok)))
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=BROWSER, headless=True)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900})
        await ctx.add_cookies([{"name": "sohbet_oturum", "value": token, "url": origin}])
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(f"{url}#k/{ident}")
        ek = page.locator("details.yerler")
        await ek.wait_for(timeout=15000)
        title = await ek.locator("summary").inner_text()
        check("başlık sayıları söyler", title.startswith("Konunun geçtiği yerler:") and "Risale-i Nur'da" in title)
        await ek.locator("summary").click()
        first = ek.locator("section.yer-liste").first
        visible = await first.locator("li:visible").count()
        check("ilk 10 satır görünür", visible == 10)
        more = first.locator(".yer-daha")
        label = await more.inner_text()
        await more.click()
        check(f"daha göster ({label})", await first.locator("li:visible").count() == 20)
        await page.screenshot(path=str(OUT / "liste.png"), full_page=False)

        # tefsir: âyet, işaretli kelimeler, Bu âyeti incele
        await first.locator(".yer").first.click()
        body = page.locator("#metin-govde")
        await body.locator("h5").first.wait_for(timeout=20000)
        check("tefsir: âyet ve meal", await body.locator(".cumle.ayet").count() >= 1 and await body.locator(".meal").count() >= 1)
        check("tefsir: işaretli kelimeler", await body.locator("mark").count() >= 1)
        await page.screenshot(path=str(OUT / "tefsir-panel.png"))
        incele = body.locator(".yer-incele")
        check("Bu âyeti incele görünür", await incele.count() == 1)
        await incele.click()
        value = await page.locator("#soru").input_value() if await page.locator("#soru").count() else \
            await page.locator("textarea").first.input_value()
        check(f"soru kutusu dolar ({value})", value.endswith("âyetini incele"))
        mode = await page.locator("#kip-dugme, .kip-dugme").first.inner_text() if \
            await page.locator("#kip-dugme, .kip-dugme").count() else ""
        check(f"mod Âyet çalışması ({mode.strip()})", "Âyet" in mode)

        # Risale: konkordans
        sections = ek.locator("section.yer-liste")
        risale = sections.last
        await risale.locator(".yer").first.click()
        await page.locator("#metin-govde .cumle mark").first.wait_for(timeout=20000)
        check("Risale: kelimeler işaretli", await body.locator("mark").count() >= 1)
        await page.screenshot(path=str(OUT / "risale-panel.png"))

        # hadis: rivayetin metni
        for k in range(await sections.count()):
            if "Hadis" in await sections.nth(k).locator("h5").inner_text():
                await sections.nth(k).locator(".yer").first.click()
                await page.locator("#metin-govde .cumle").first.wait_for(timeout=20000)
                check("hadis: rivayetin metni", await body.locator(".cumle").count() >= 1)
                break
        # telefon genişliği
        phone = await browser.new_context(viewport={"width": 390, "height": 800})
        await phone.add_cookies([{"name": "sohbet_oturum", "value": token, "url": origin}])
        ph = await phone.new_page()
        await ph.goto(f"{url}#k/{ident}")
        await ph.locator("details.yerler summary").click()
        await ph.locator("details.yerler .yer").first.click()
        await ph.locator("#metin-govde h5").first.wait_for(timeout=20000)
        await ph.screenshot(path=str(OUT / "telefon.png"))
        check("telefonda panel açılır", await ph.locator("#metin-govde").is_visible())
        check("sayfa hatası yok", not errors)
        await browser.close()
    subprocess.run(["uv", "run", "python", "-c", "from risale_mcp.sohbet import Conversations; from risale_mcp.sohbet_hesap "
                    f"import Store; Conversations(Store()).delete({EMAIL!r}, {ident!r})"], cwd=ROOT)
    for name, ok in checks:
        print(("✓ " if ok else "✗ ") + name)
    if errors:
        print("\n".join(errors))
    print(f"ekran görüntüleri: {OUT}")
    raise SystemExit(0 if all(ok for _, ok in checks) else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("block", type=Path)
    ap.add_argument("--url", default="http://127.0.0.1:8010/sohbet/")
    args = ap.parse_args()
    asyncio.run(run(args.url, args.block))
