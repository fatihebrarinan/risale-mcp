#!/usr/bin/env python3
"""S30.7: Google Play'in görselleri (`packaging/play/`): öne çıkan görsel 1024×500, telefon ekranları 1080×1920, simge 512 (tam kare: köşeleri Google yuvarlar).

    uv run --no-project --with playwright python scripts/play-gorsel.py

Ham ekranlar `packaging/play/ham/` (öykünücüden, uygulamanın gerçek cevabı, değiştirilmez; yalnız telefonun üst şeridi
çerçevenin dışında kalır). Yazı tipi ve renkler `tasarim/`'dan.
"""
import asyncio
import base64
import shutil
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packaging/play"
SHOTS = [   # (ham, çıktı, başlık, İngilizcesi, koyu mu)
    ("2", "1-cevap", "Eserlerden alıntılarla cevap", "Answers that quote the sources", False),
    ("3", "2-kaynaklar", "Her alıntının yeri ve kaynağı", "The place and source of every quotation", False),
    ("4", "3-metin", "Dokunun, yerinde okuyun", "Tap to read and translate", False),
    ("1", "4-karsilama", "Bugünün diliyle sorun", "Ask in everyday words", False),
    ("5", "5-koyu", "Gece için koyu görünüm", "Dark mode for the night", True),
]
CSS = """<link rel="stylesheet" href="{root}/tasarim/ayinedar.css"><style>
* {{ margin: 0; box-sizing: border-box; }} body {{ overflow: hidden; }}
.ekran {{ width: 1080px; height: 1920px; background: {bg}; color: {fg}; display: flex; flex-direction: column; align-items: center; }}
.ekran h1 {{ font: 400 74px/1.14 var(--ay-font-ad); text-align: center; height: 330px; padding: 0 90px; display: flex; align-items: center; }}
.tel {{ width: 860px; flex: 1; overflow: hidden; border-radius: 56px 56px 0 0; border: 10px solid {frame}; border-bottom: 0;
  box-shadow: 0 30px 80px rgba(0, 0, 0, .28); }}
.tel img {{ width: 100%; display: block; margin-top: -104px; }}
.one {{ width: 1024px; height: 500px; background: #f1efe8; color: #1d1d18; display: flex; align-items: center; gap: 52px; padding: 0 84px; }}
.one img {{ width: 270px; }} .one h1 {{ font: 400 92px/1 var(--ay-font-ad); }}
.one p {{ font: 400 31px/1.4 var(--ay-font-arayuz); color: #5f5e55; margin-top: 20px; }}
</style>"""


TAGLINE = {"tr": "Kur'ân, hadis, tefsir ve Risale-i Nur'dan, yeri ve kaynağı gösterilen cevaplar",
           "en": "Answers from the Qur'an, hadith, tafsir and the Risale-i Nur, with their sources"}


def picture(folder: Path, name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((folder / f"ham/{name}.png").read_bytes()).decode()


async def main() -> None:
    page_file = OUT / "_sayfa.html"
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path="/usr/bin/brave-browser", headless=True)

        async def draw(body: str, name: str, size: tuple[int, int], dark: bool = False) -> None:
            colors = {"bg": "#4b5a2a", "fg": "#f9f8f4", "frame": "#1d1d18"} if not dark else {"bg": "#24241e", "fg": "#eeeee8", "frame": "#4a4a40"}
            page_file.write_text('<!doctype html><meta charset="utf-8">' + CSS.format(root=ROOT.as_uri(), **colors) + body, encoding="utf-8")
            page = await browser.new_page(viewport={"width": size[0], "height": size[1]})
            await page.goto(page_file.as_uri())
            await page.evaluate("document.fonts.ready")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{name}.png")           # saydam değil: Google alfa kanalı istemiyor
            await page.close()

        for lang, folder in (("tr", OUT), ("en", OUT / "en")):              # S30.9: İngilizce sayfanınkiler `en/`'de
            for raw, name, tr, en, dark in SHOTS:
                await draw(f'<div class="ekran"><h1>{tr if lang == "tr" else en}</h1><div class="tel"><img src="{picture(folder, raw)}"></div></div>',
                           str(folder / name), (1080, 1920), dark)
            await draw(f'<div class="one"><img src="{(ROOT / "tasarim/simge/simge-acik.svg").as_uri()}"><div><h1>Âyinedâr</h1>'
                       f"<p>{TAGLINE[lang]}</p></div></div>", str(folder / "one-cikan"), (1024, 500))
        await browser.close()
    page_file.unlink()
    shutil.copy(ROOT / "site-ayinedar/icon-maskable-512.png", OUT / "simge-512.png")


asyncio.run(main())
