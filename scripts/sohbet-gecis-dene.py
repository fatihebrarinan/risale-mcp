"""S40: cevap yazılırken başka konuşmaya geçiş ve dönüş; başsız tarayıcıda dener.

Sunucuyu kendisi açar: soru, iş (`Job`) ve saklanan konuşma gerçektir, yalnız modelin cevabı sahtedir (`slow`), hesap
veritabanı geçicidir. API çağrısı yapılmaz, `data/sohbet.db`'ye dokunulmaz:

    uv run --extra sohbet --with playwright python scripts/sohbet-gecis-dene.py

Hesaplı ve hesapsız okuyucu, geniş ekran ve telefon genişliği. Ekranlar `data/interim/sohbet/gecis/`.
"""
import asyncio
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "interim" / "sohbet" / "gecis"
BROWSER = "/usr/bin/brave-browser"
PORT = 8037
URL = f"http://127.0.0.1:{PORT}/sohbet/"
MAILS = ("genis@example.com", "telefon@example.com")     # hesap başına tek cevap: genişlikler ayrı hesapla, aynı anda
PARTS = 12


async def slow(history, question, tally=None, mode=None, libraries=(), *rest):
    """≈4 saniye süren sahte cevap; "hata" geçen soru hatayla biter."""
    yield "status", {"text": "Aranıyor", "step": True}
    text = ""
    for i in range(PARTS):
        await asyncio.sleep(.3)
        part = f"{question}: parça {i + 1}.\n\n"
        text += part
        yield "delta", {"text": part}
    if "hata" in question:
        yield "error", {"message": "Deneme hatası."}
        return
    yield "done", {"markdown": text, "raw": text, "sources": [], "mode": mode or "serbest", "libraries": list(libraries),
                   "problems": 0, "corrected": False, "checks": {"fixed": 0, "unverified": 0, "unmarked": 0, "paragraphs": PARTS},
                   "steps": ["Aranıyor"], "reads": [], "usage": {"cost": 0, "tools": 0, "rounds": 1}, "model": "deneme"}


async def named(question, answer, tally=None):
    """S41: modelin koyduğu ad; öbür sorularda gelmez, ad sorudan olur."""
    return "Modelin koyduğu ad" if question.startswith("Yedinci") else None


def serve(folder: Path):
    import uvicorn
    from risale_mcp import sohbet
    from risale_mcp.library import Library
    from risale_mcp.profiles import PROFILES
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store, config = Store(folder / "s.db"), Config()
    for mail in MAILS:
        code, _ = store.new_code(mail, 10)
        store.redeem(mail, code, "uzun-bir-parola")
    chat = sohbet.Chat(Library(PROFILES["genel"].db, PROFILES["genel"].vectors), None, config)
    chat.ask, chat.name = slow, named
    convs = sohbet.Conversations(store)
    done = {"raw": "", "markdown": "Eski cevap.", "sources": [], "libraries": [], "mode": "serbest"}
    for mail in MAILS:
        for q in ("Eski soru A", "Eski soru B"):
            convs.add(mail, None, q, done)
    server = uvicorn.Server(uvicorn.Config(sohbet.build(chat, store, LogMailer(folder / "e.log"), config),
                                           host="127.0.0.1", port=PORT, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(.1)
    return server, store


async def run() -> int:
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    folder = tempfile.TemporaryDirectory()
    server, store = serve(Path(folder.name))
    bad: list[str] = []

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=BROWSER, headless=True)

        async def one(name: str, size: tuple[int, int], account: str | None) -> None:
            context = await browser.new_context(viewport={"width": size[0], "height": size[1]}, locale="tr-TR")
            if account:
                await context.add_cookies([{"name": "sohbet_oturum", "value": store.open_session(account), "url": URL}])
            page = await context.new_page()
            page.set_default_timeout(12000)
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            def check(what: str, ok) -> None:
                print("ok  " if ok else "HATA", name, what, flush=True)
                if not ok:
                    bad.append(f"{name} {what}")

            async def press(selector: str) -> None:          # telefonda sol panel kapalıdır: düğmeye doğrudan basılır
                await page.locator(selector).first.evaluate("b => b.click()")

            async def ask(q: str) -> None:
                await page.fill("#soru", q)
                await page.press("#soru", "Enter")
                await page.wait_for_function("(q) => document.querySelector('.tur:last-child .cevap')?.textContent.includes(q + ': parça 2.')", arg=q)

            async def idle() -> None:
                await page.wait_for_function("() => !document.getElementById('gonder').disabled", timeout=20000)

            turns = lambda: page.locator("#konusma .tur").count()              # noqa: E731
            text = lambda: page.inner_text("#konusma")                         # noqa: E731
            note = lambda: page.is_visible("#suren")                           # noqa: E731
            item = lambda ident: f'.gecmis .ac[title="{ident}"]'               # noqa: E731
            shot = lambda n: page.screenshot(path=str(OUT / f"{name}-{n}.png"))  # noqa: E731

            await page.goto(URL)
            await page.wait_for_selector("#baslat button")
            if account:
                # 1. yeni konuşmada soru, sürerken eski konuşma, geri dönüş, cevap orada biter
                await ask("Birinci soru")
                check("sorarken not yok", not await note())
                await press(item("Eski soru A"))
                await page.wait_for_function("() => document.querySelector('#konusma').innerText.includes('Eski cevap.')")
                check("eski konuşma açılır", await turns() == 1 and "Birinci soru" not in await text())
                check("süren cevap söylenir", await note() and "yazılıyor" in await page.inner_text("#suren-yazi"))
                check("yeni soru bekler", await page.is_disabled("#gonder"))
                await shot("1-baska-konusma")
                await page.wait_for_timeout(900)
                check("süren cevap öbür konuşmaya karışmaz", "parça" not in await text())
                await press("#suren-don")
                check("dönünce cevap yerinde", "parça 4." in await text() and not await note())
                await shot("2-donus")
                await idle()
                await page.wait_for_timeout(300)
                check("cevap bitti, bir kez", await turns() == 1 and (await text()).count("parça 12.") == 1)
                check("adres konuşmanın", "#k/" in page.url)
                # 2. saklanan konuşmada ikinci soru, "Yeni konuşma"ya geçiş, cevap uzaktayken biter
                await ask("İkinci soru")
                await press("#yeni")
                check("yeni konuşma açılır", await turns() == 0 and await note() and await page.is_disabled("#ornek-soru"))
                await shot("3-yeni-konusma")
                await idle()
                check("cevap hazır denir", "hazır" in await page.inner_text("#suren-yazi") and await turns() == 0)
                check("örnek soru düğmesi açılır", not await page.is_disabled("#ornek-soru"))
                await shot("4-hazir")
                await press("#suren-don")
                body = await text()
                check("dönünce iki tur", await turns() == 2 and body.count("parça 12.") == 2 and not await note())
                # 3. uzaktayken biten cevaptan sonra başka konuşmada soru sorulur
                await ask("Üçüncü soru")
                await press(item("Eski soru B"))
                await page.wait_for_function("() => document.querySelector('#konusma').innerText.includes('Eski cevap.')")
                await idle()
                await ask("Dördüncü soru")
                check("yeni soru öbür konuşmaya gider", not await note() and await turns() == 2)
                await idle()
                # 4. tarayıcının geri düğmesi sürerken de çalışır
                await ask("Beşinci soru")
                before = page.url
                await page.go_back()
                await page.wait_for_function("() => !document.querySelector('#konusma').innerText.includes('Beşinci')")
                check("geri düğmesi", page.url != before and await note())
                await page.go_forward()
                await page.wait_for_function("() => document.querySelector('#konusma').innerText.includes('Beşinci soru: parça')")
                check("ileri düğmesi süren cevaba", not await note())
                await idle()
                # 5. hata uzaktayken: dönünce iletisi görünür
                await press("#yeni")
                await ask("Bu hata versin")
                await press(item("Eski soru A"))
                await idle()
                check("alınamadı denir", "alınamadı" in await page.inner_text("#suren-yazi"))
                await press("#suren-don")
                check("hata iletisi durur", "Deneme hatası." in await text())
                # 6. sunucudaki kayıt: her tur kendi konuşmasında
                await page.reload()
                await press(item("Birinci soru"))
                await page.wait_for_function("() => document.querySelectorAll('#konusma .tur').length === 3")
                body = await text()
                check("kayıt doğru", all(f"{q} soru: parça 12." in body for q in ("Birinci", "İkinci", "Üçüncü")))
                # 7. cevap yazılırken bütün konuşmalar silinir: cevap durur, sonradan yazılmaz
                await press("#yeni")
                await ask("Altıncı soru")
                await press("#ayarlar-ac")
                await press("#hepsini-sil")
                await press("#hepsini-sil-evet")
                await page.wait_for_function("() => !document.querySelectorAll('#konusma .tur').length")
                await page.wait_for_function("() => !document.getElementById('gonder').disabled", timeout=2000)
                check("hepsi silinince cevap durur", not await note() and await page.locator(".gecmis [title*='soru']").count() == 0)
                await page.wait_for_timeout(4000)
                check("sonradan yazılmaz", not store._run("SELECT 1 FROM conversations WHERE email = ?", (account,)))
                await ask("Yedinci soru")
                await idle()
                check("sonra yeni soru sorulur", "Yedinci soru: parça 12." in await text())
                await page.wait_for_selector(item("Modelin koyduğu ad"), state="attached")
                check("adı model koyar", await page.inner_text("#baslik") == "Modelin koyduğu ad")
            else:
                await ask("Misafir sorusu")
                check("geçici konuşmada Yeni kapalı", await page.is_disabled("#yeni"))
                await press(".ornek-liste .ac")
                await page.wait_for_function("() => location.hash === '#ornek'")
                check("örnek konuşma açılır", "Misafir sorusu" not in await text() and await note())
                await idle()
                check("cevap hazır denir", "hazır" in await page.inner_text("#suren-yazi"))
                await press("#suren-don")
                check("cevap durur", "parça 12." in await text() and await turns() == 1)
                await page.reload()
                await page.wait_for_selector("#konusma .tur")
                check("yenilenince durur", "parça 12." in await text())
            check("sayfa hatası yok", not errors)
            if errors:
                print(errors)
            await context.close()

        wide, phone = (1440, 880), (390, 780)
        await asyncio.gather(one("genis", wide, MAILS[0]), one("telefon", phone, MAILS[1]),
                             one("genis-hesapsiz", wide, None), one("telefon-hesapsiz", phone, None))
        await browser.close()
    server.should_exit = True
    print("HATA:" if bad else "hepsi geçti", *bad)
    return len(bad)


if __name__ == "__main__":
    raise SystemExit(1 if asyncio.run(run()) else 0)
