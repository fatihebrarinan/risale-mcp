"""Âyinedâr'ın ortak tasarım sistemi (S28.3): renkler, yazı tipleri, logo dosyaları tek yerde.

Kararlar S28.2'de (`KAYIT.md` › S28.2): palet "Kum ve zeytin" (açık ve koyu), ad yazısı Fraunces, cevap metni
Literata, arayüz ve site Inter, Arapça Scheherazade New, Kur'ân bugünkü `kuran.woff2` (Scheherazade New,
değiştirilmeden). Bu modül tek kaynaktır; `tasarim/` klasörü buradan üretilir, elle düzenlenmez:

    uv run --with fonttools --with brotli python -m risale_mcp.tasarim indir   # kaynak yazı tipleri (bir kez)
    uv run --with fonttools --with brotli python -m risale_mcp.tasarim uret    # tasarim/ayinedar.css ve fonts/

- **Renkler** `PALETTE`'tedir; CSS değişkenleri `--ay-<ad>`. Metin ve bağlantı çiftleri en az 4,5:1 (`CONTRAST_PAIRS`,
  `tests/test_tasarim.py` denetler). Simgenin aynası paletten bağımsız gümüştür (`SILVER`).
- **Tema seçimi:** varsayılan sistemin tercihi (temaya göre görünen öğe: `.ay-acik`, `.ay-koyu`); `data-tema="acik|koyu"` (sohbet) ve `data-theme="light|dark"`
  (connect., okuma platformu) aynı işi görür, siteler S28.4'te tek adda birleşir.
- **Yazı tipleri** kaynaktan (google/fonts, sabit commit `FONTS_COMMIT`, sha256 denetimli) `data/raw/fonts/`'a
  indirilir, Türkçe Latin ya da Arapça harflere küçültülüp woff2 olarak `tasarim/fonts/`'a yazılır. Ad yazısı
  Fraunces'in seçilen ayarında sabit örnektir (opsz 9, wght 400): tarayıcı büyük boyda opsz'yi kendisi seçerdi.
- **Arapça:** Risale metinleri çeker esreyi U+06EA ile yazar (`scripts/naskh-turk.py`, B9); yazı tipinin cmap'inde
  U+06EA, U+0656'nın glifine bağlanır, metin değişmez. Scheherazade New'in lisansı "Scheherazade" ve "SIL" adlarını
  ayırır (OFL, Reserved Font Name): değiştirilen sürüm bu adları taşımaz, "Ayinedar Arapca" adıyla çıkar; telif ve
  lisans, marka, üretici ve tasarımcı satırları kalır. Kur'ân'ın yazı tipi değiştirilmediği için adı da değişmez.
- **Logo:** `tasarim/simge/` saydam zeminli SVG'ler (S28.2'nin çizimi, `data/interim/ayinedar-logo/saydam/`):
  kapak yazıları kitapların içinde gerçek deliktir (evenodd), ad Fraunces'ten çizgiye çevrilmiştir; yazı tipi
  gerekmez, her zeminde ve her SVG okuyucusunda aynı görünür.
- **Simgeler** (S28.5, kullanıcının kararları 2026-12-12): sekmede zeminsiz simge, tarayıcının temasına göre açık ya da
  koyu sürümüyle (`simge/sekme.svg`, 16 piksel çizimi); SVG simgeyi tanımayanlar (ICO) ve telefona eklenen uygulama
  (Apple, PWA) kum zeminli kare (`*-kum*.svg`, zemin `--ay-soft`). Bunları `icons()` simge dosyalarından üretir
  (`python -m risale_mcp.tasarim simgeler`); PNG ve ICO'yu `scripts/ikon-ayinedar.sh` çizer. Sosyal ağların profil
  resmi (S28.6) aynı kum zeminli kare, çizim daire kırpmasının içinde kalır (`packaging/sosyal/`).
- **Yeşil bant ve parıltı** (S28.7, kullanıcının seçtiği G taslağı, 2026-12-13): `--ay-band` (zemin; koyu temada koyu
  yeşil, açık temada açık yeşil), `--ay-band-glow` (bandın köşesindeki açık ton), `--ay-band-muted` (bantta ikincil
  metin); bantta metin `--ay-text`, vurgu `--ay-primary`. `--ay-glow` sayfa başının saydam yeşil parıltısıdır.
- **Telefon uygulaması** (S30.5): `uygulama` komutu renkleri `uygulama/src/tema.uretilen.ts`'ye, yazı tiplerini
  `uygulama/assets/fonts/`'a yazar. Android woff2 ve değişken ağırlık yüklemez: `fonts/`'takiler ttf'ye çevrilir, her
  ağırlık ayrı sabit dosyadır (`APP_FONTS`). Harfler ve düzeltmeler sitedekiyle aynıdır. iPhone yazı tipini dosyanın
  içindeki aile adıyla bulur (S31.2): ad dosya adından yazılır (`_app_names`), Android'de etkisi yok.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import io
import re
import sys
import urllib.request
from pathlib import Path

from risale_mcp.paths import DATA_DIR

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tasarim"
RAW = DATA_DIR / "raw" / "fonts"
KURAN = ROOT / "src" / "risale_mcp" / "sohbet_assets" / "kuran.woff2"

# --- renkler ------------------------------------------------------------------------------------------------------

PALETTE: dict[str, dict[str, str]] = {
    "acik": {
        "bg": "#f9f8f4",        # sayfa zemini (kum)
        "card": "#ffffff",      # kart, cevap
        "soft": "#f1efe8",      # panel, kod, ikincil zemin
        "line": "#e6e3da",      # çizgi, kenar
        "text": "#1d1d18",      # metin
        "muted": "#5f5e55",     # ikincil metin
        "primary": "#4b5a2a",   # ana renk (zeytin): simge, bağlantı, düğme
        "on-primary": "#f9f8f4",
        "mark": "#edf0e0",      # işaret ve seçili zemin
        "band": "#edf0e0", "band-glow": "#dfe6c4",   # yeşil bant (S28.7): koyu temada koyu yeşil, açıkta açık yeşil
        "band-muted": "#4d4f40",                     # bantta ikincil metin
        "glow": "#b8c58a4d",    # sayfa başının hafif yeşil parıltısı (saydam)
        "bad": "#a3271f", "bad-bg": "#fbe9e6",
        "warn": "#7a5400", "warn-bg": "#f8efd9",
    },
    "koyu": {
        "bg": "#141411",
        "card": "#1c1c18",
        "soft": "#23231e",
        "line": "#2f2f29",
        "text": "#eeeee8",
        "muted": "#a3a397",
        "primary": "#b8c58a",
        "on-primary": "#141411",
        "mark": "#2d3320",
        "band": "#1d2214", "band-glow": "#232a17",
        "band-muted": "#c3c5b4",
        "glow": "#b8c58a21",
        "bad": "#f08a80", "bad-bg": "#3a201c",
        "warn": "#e0b866", "warn-bg": "#352b18",
    },
}
SILVER = {"frame": "#7c8694", "glass_hi": "#f4f6f9", "glass_mid": "#c9d0d9", "glass_lo": "#9aa4b1", "glint": "#ffffff"}

# (ön plan, zemin): okunacak her çift en az 4,5:1
CONTRAST_PAIRS = [("text", "bg"), ("text", "card"), ("text", "soft"), ("text", "mark"),
                  ("muted", "bg"), ("muted", "card"), ("muted", "soft"),
                  ("primary", "bg"), ("primary", "card"), ("primary", "mark"), ("on-primary", "primary"),
                  ("text", "band"), ("band-muted", "band"), ("primary", "band"), ("text", "band-glow"),
                  ("band-muted", "band-glow"), ("primary", "band-glow"),
                  ("bad", "bg"), ("bad", "bad-bg"), ("warn", "bg"), ("warn", "warn-bg")]


def _lum(hex_: str) -> float:
    def ch(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# --- yazı tipleri -------------------------------------------------------------------------------------------------

FONTS_COMMIT = "97b86ff6f36da243cc5de16185f9e82eebec2970"     # google/fonts, 2026-12-11
SOURCES = {   # yerel yol: (depodaki yol, sha256)
    "fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf": "177ff6c0f14e5550a3c624247cd1189611d4eb65d000b14944c63d967958abbb",
    "fraunces/OFL.txt": "bdf4c22802eaf804f998195871c6b8938aac2ac14b2d78a8bd66a6f1eced833b",
    "literata/Literata[opsz,wght].ttf": "b41138c9373112f32abb589cc22e8674b06ed4048b0c513be922bdd26f274440",
    "literata/Literata-Italic[opsz,wght].ttf": "d483dfaeba9cbf4ce71d32a52ee65df82f7e35b15fff8d1011cdb242d1fcd465",
    "literata/OFL.txt": "8742963604cd89dc81437811a850018fc03b2bfad686d7422c8235967c87614e",
    "inter/Inter[opsz,wght].ttf": "29160a80ff49ddcab2c97711247e08b1fab27a484a329ce8b813d820dc559031",
    "inter/OFL.txt": "5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57",
    "scheherazadenew/ScheherazadeNew-Regular.ttf": "794bac8dc9e83d1d620bc471ea694f5f31d0965ce8006490a79dfc51a2d283b3",
    "scheherazadenew/ScheherazadeNew-Bold.ttf": "91363517a63dbc7448b5814226d33d845b26b32a461cd159ea0b3f23c7effd2d",
    "scheherazadenew/OFL.txt": "5b9fd21ce2377fc542debebd9edfe1c48f2d3525e78a2a8abdba4a0ec3280163",
}

LATIN = ("U+0000-00FF, U+0100-017F, U+0131, U+0152-0153, U+02BB-02BF, U+02C6, U+02DA, U+02DC, U+0300-036F, "
         "U+1E00-1EFF, U+2000-206F, U+20AC, U+2122, U+2190-2199, U+2212, U+2215, U+FEFF, U+FFFD")
ARABIC = "U+0600-06FF, U+0750-077F, U+0870-089F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF, U+200C-200F, U+25CC"
KURAN_RANGE = ARABIC + ", U+10EC0-10EFF"

# çıktı dosyası: (kaynak, sabitlenen eksenler, eksen aralıkları, harfler, CSS ailesi, ağırlık, eğik)
FONTS = [
    ("ayinedar-ad.woff2", "fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf",
     {"opsz": 9, "wght": 400, "SOFT": 0, "WONK": 0}, LATIN, "Ayinedar Ad", "400", "normal"),
    ("ayinedar-metin.woff2", "literata/Literata[opsz,wght].ttf",
     {"wght": (400, 700), "opsz": (12, 36)}, LATIN, "Ayinedar Metin", "400 700", "normal"),
    ("ayinedar-metin-italik.woff2", "literata/Literata-Italic[opsz,wght].ttf",
     {"wght": (400, 700), "opsz": (12, 36)}, LATIN, "Ayinedar Metin", "400 700", "italic"),
    ("ayinedar-arayuz.woff2", "inter/Inter[opsz,wght].ttf",
     {"wght": (400, 700)}, LATIN, "Ayinedar Arayuz", "400 700", "normal"),
    ("ayinedar-arapca.woff2", "scheherazadenew/ScheherazadeNew-Regular.ttf",
     {}, ARABIC, "Ayinedar Arapca", "400", "normal"),
    ("ayinedar-arapca-kalin.woff2", "scheherazadenew/ScheherazadeNew-Bold.ttf",
     {}, ARABIC, "Ayinedar Arapca", "700", "normal"),
]
CEKER_ESRE = {0x06EA: 0x0656}
RESERVED = ("Scheherazade", "SIL")

STACKS = {
    "ad": '"Ayinedar Ad", Georgia, serif',
    "metin": '"Ayinedar Metin", "Ayinedar Arapca", Georgia, "Iowan Old Style", serif',
    "arayuz": '"Ayinedar Arayuz", "Ayinedar Arapca", system-ui, -apple-system, "Segoe UI", sans-serif',
    "arapca": '"Ayinedar Arapca", "Noto Naskh Arabic", serif',
    "kuran": '"Ayinedar Kuran", "Ayinedar Arapca", serif',
}
SIZES = {   # rem; cevap metni ve arayüzün temel boyları, satır aralıkları
    "metin-boy": "1.0625rem", "metin-satir": "1.7",
    "arayuz-boy": "1rem", "arayuz-satir": "1.5",
    "arapca-boy": "1.3em", "arapca-satir": "1.9",
    "kose": "10px", "kose-kucuk": "6px",
}


# Temayı seçen öznitelikler: sitelerde data-theme, sohbette data-tema. Sohbetin ek temalarından sepya açık, zümrüt koyu
# zemine dayanır (logonun sürümü ve --ay-* değerleri ona göre; kendi renkleri sohbet.css'te).
LIGHT = ('[data-tema="acik"]', '[data-theme="light"]', '[data-tema="sepya"]')
DARK = ('[data-tema="koyu"]', '[data-theme="dark"]', '[data-tema="zumrut"]')


def css() -> str:
    """tasarim/ayinedar.css'in metni (saf işlev: test aynı metni üretip dosyayla karşılaştırır)."""
    out = ["/* Âyinedâr ortak tasarım değişkenleri. Üretildi: python -m risale_mcp.tasarim uret (elle düzenlenmez).",
           "   Yazı tipleri OFL 1.1: fonts/OFL-*.txt. Ayinedar Arapca, Scheherazade New'den (SIL) türetilmiştir. */", ""]
    for fname, _src, _ax, rng, fam, wght, style in FONTS:
        out.append(f'@font-face {{ font-family: "{fam}"; src: url("fonts/{fname}") format("woff2"); '
                   f"font-weight: {wght}; font-style: {style}; font-display: swap; unicode-range: {rng}; }}")
    out.append('@font-face { font-family: "Ayinedar Kuran"; src: url("fonts/kuran.woff2") format("woff2"); '
               f"font-weight: 400; font-display: swap; unicode-range: {KURAN_RANGE}; }}")
    # S28.8: Fraunces'in "j"si kuyruğu kıvrık çizilmiş, başlıkta kırık görünüyor (kullanıcı, 2026-12-13); yalnız "j" ve
    # "ĵ" Literata'dan gelir. Sonra tanımlanan yüz önce denenir, ağırlığı ana yüzle aynı olmalı (yoksa aile bölünür).
    out.append('@font-face { font-family: "Ayinedar Ad"; src: url("fonts/ayinedar-metin.woff2") format("woff2"); '
               "font-weight: 400; font-style: normal; font-display: swap; unicode-range: U+006A, U+0135; }")
    out.append("")

    def block(sel: str, theme: str, extra: str = "") -> list[str]:
        body = [f"  --ay-{k}: {v};" for k, v in PALETTE[theme].items()]
        body.append(f"  color-scheme: {'light' if theme == 'acik' else 'dark'};")
        return [f"{sel} {{", *([extra] if extra else []), *body, "}"]

    common = [f"  --ay-font-{k}: {v};" for k, v in STACKS.items()]
    common += [f"  --ay-{k}: {v};" for k, v in SIZES.items()]
    common += [f"  --ay-silver-{k.replace('_', '-')}: {v};" for k, v in SILVER.items()]
    out += [":root {", *common, "}"]
    light = ", ".join(f":root{a}" for a in LIGHT)
    dark = ", ".join(f":root{a}" for a in DARK)
    out += block(f":root, {light}", "acik")
    out += ["@media (prefers-color-scheme: dark) {"]
    out += ["  " + line for line in block(":root" + "".join(f":not({a})" for a in LIGHT), "koyu")]
    out += ["}"]
    out += block(dark, "koyu")
    # temaya göre görünen öğe (ör. logonun açık ve koyu sürümü): class="ay-acik" ya da "ay-koyu"
    out += ["", "/* Temaya göre görünen öğe: açık temada .ay-acik, koyu temada .ay-koyu. */",
            "@media not all and (prefers-color-scheme: dark) {",
            "  :root" + "".join(f":not({a})" for a in DARK) + " .ay-koyu { display: none !important; }", "}",
            "@media (prefers-color-scheme: dark) {",
            "  :root" + "".join(f":not({a})" for a in LIGHT) + " .ay-acik { display: none !important; }", "}",
            ", ".join(f":root{a} .ay-koyu" for a in LIGHT) + " { display: none !important; }",
            ", ".join(f":root{a} .ay-acik" for a in DARK) + " { display: none !important; }"]
    return "\n".join(out) + "\n"


# --- inceleme sayfası --------------------------------------------------------------------------------------------

# Örnek metinler veritabanından alındı (2026-12-12), değiştirilmeden: alıntı kuralı tasarım örneklerinde de geçerli.
SAMPLE = {
    "tr": ("sozler/1/c007", "Sen bir asker olduğun için, askerlik temsîlâtıyla, sekiz hikâyecikler ile birkaç hakikati "
           "nefsimle beraber dinle.", "Sözler › Birinci Söz › “Sen bir asker olduğun…” · Kaynak: e-Risale"),
    "ar": ("sozler/1/c004", "وَالصَّلٰوةُ وَالسَّلَامُ عَلٰى سَيِّدِنَا مُحَمَّدٍ وَعَلٰى اٰلِهِ وَصَحْبِهِ اَجْمَع۪ينَ"),
    "ar2": ("sozler/1/c002", "وَبِهِ نَسْتَع۪ينُ"),
    "ayet": ("Fâtiha Sûresi, 1:2", "اَلْحَمْدُ لِلّٰهِ رَبِّ الْعَالَمٖينَۙ",
             "Hamd (övme ve övülme), alemlerin Rabbi Allah'a mahsustur."),
}


def sample_page() -> str:
    """tasarim/ornek.html: değişkenler, yazı tipleri, logo ve temel parçalar gerçek tarayıcıda."""
    def swatch(theme: str) -> str:
        pal = PALETTE[theme]
        cells = "".join(
            f'<div class="sw"><span style="background:{v}"></span><b>--ay-{k}</b><code>{v}</code></div>'
            for k, v in pal.items())
        rows = "".join(f"<tr><td>{fg} / {bg}</td><td>{contrast(pal[fg], pal[bg]):.2f}</td></tr>"
                       for fg, bg in CONTRAST_PAIRS)
        name = "Açık" if theme == "acik" else "Koyu"
        return (f'<div class="tema-kart" style="background:{pal["bg"]};color:{pal["text"]};border-color:{pal["line"]}">'
                f'<h3>{name}</h3><div class="sws">{cells}</div>'
                f'<details><summary>Kontrast</summary><table>{rows}</table></details></div>')
    logos = "".join(
        f'<div class="zemin {z}"><img src="simge/{f}" alt="{a}" style="height:{h}px"></div>'
        for f, a, h, z in [
            ("yatay-acik.svg", "Yatay logo, açık", 64, "z-acik"), ("yatay-koyu.svg", "Yatay logo, koyu", 64, "z-koyu"),
            ("simge-acik.svg", "Simge, açık", 96, "z-dama"), ("simge-koyu.svg", "Simge, koyu", 96, "z-kirmizi"),
            ("alt-alta-acik.svg", "Alt alta, açık", 140, "z-acik"), ("alt-alta-koyu.svg", "Alt alta, koyu", 140, "z-koyu"),
            ("simge-16px-acik.svg", "16 piksel, açık", 16, "z-acik"), ("simge-16px-koyu.svg", "16 piksel, koyu", 16, "z-koyu")])
    tr_id, tr, tr_src = SAMPLE["tr"]
    ay_ref, ay, ay_meal = SAMPLE["ayet"]
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Âyinedâr tasarım sistemi</title>
<link rel="stylesheet" href="ayinedar.css">
<style>
body {{ margin: 0; background: var(--ay-bg); color: var(--ay-text); font-family: var(--ay-font-arayuz);
  font-size: var(--ay-arayuz-boy); line-height: var(--ay-arayuz-satir); }}
main {{ max-width: 1040px; margin: 0 auto; padding: 24px 24px 80px; }}
header {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 16px 0 24px;
  border-bottom: 1px solid var(--ay-line); }}
header img {{ height: 40px; display: block; }}
h1 {{ font-family: var(--ay-font-ad); font-weight: 400; font-size: 2.6rem; color: var(--ay-primary); margin: 32px 0 4px; }}
h2 {{ font-size: 1.4rem; font-weight: 650; margin: 48px 0 12px; }}
h3 {{ font-size: 1.05rem; font-weight: 600; margin: 0 0 12px; }}
p.not {{ color: var(--ay-muted); margin: 0 0 16px; max-width: 760px; }}
a {{ color: var(--ay-primary); text-underline-offset: 3px; }}
.secim {{ display: inline-flex; border: 1px solid var(--ay-line); border-radius: 999px; overflow: hidden; }}
.secim button {{ font: inherit; font-size: .9rem; border: 0; background: transparent; color: var(--ay-text);
  padding: 6px 14px; cursor: pointer; }}
.secim button[aria-pressed="true"] {{ background: var(--ay-primary); color: var(--ay-on-primary); }}
.temalar {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.tema-kart {{ border: 1px solid; border-radius: var(--ay-kose); padding: 16px; font-size: .85rem; }}
.sws {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 12px; }}
.sw {{ display: grid; grid-template-columns: 28px 1fr auto; align-items: center; gap: 8px; }}
.sw span {{ width: 28px; height: 28px; border-radius: 6px; border: 1px solid rgba(127,127,127,.35); }}
.sw b {{ font-weight: 500; }} .sw code {{ opacity: .75; }}
details {{ margin-top: 12px; }} table {{ border-collapse: collapse; margin-top: 6px; }}
td {{ padding: 2px 12px 2px 0; }}
.rol {{ border: 1px solid var(--ay-line); border-radius: var(--ay-kose); background: var(--ay-card); padding: 20px 24px;
  margin-bottom: 16px; }}
.rol .etiket {{ font-size: .8rem; color: var(--ay-muted); margin-bottom: 8px; }}
.ad {{ font-family: var(--ay-font-ad); font-size: 3.4rem; color: var(--ay-primary); line-height: 1.1; }}
.cevap {{ font-family: var(--ay-font-metin); font-size: var(--ay-metin-boy); line-height: var(--ay-metin-satir); }}
.cevap blockquote {{ margin: 16px 0; padding: 4px 0 4px 18px; border-left: 3px solid var(--ay-primary); }}
.cevap sup {{ font-family: var(--ay-font-arayuz); color: var(--ay-primary); font-size: .7em; font-weight: 600; }}
.cevap .kaynaklar {{ font-family: var(--ay-font-arayuz); font-size: .85rem; color: var(--ay-muted);
  border-top: 1px solid var(--ay-line); padding-top: 10px; margin-top: 16px; }}
.ar {{ font-family: var(--ay-font-arapca); font-size: var(--ay-arapca-boy); line-height: var(--ay-arapca-satir);
  direction: rtl; text-align: right; }}
.kuran {{ font-family: var(--ay-font-kuran); font-size: 1.6rem; line-height: 2; direction: rtl; text-align: right; }}
.meal {{ font-size: .85rem; color: var(--ay-muted); }}
.dugmeler {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
.btn {{ font: inherit; font-weight: 600; border-radius: var(--ay-kose); padding: 10px 18px; cursor: pointer;
  border: 1px solid transparent; }}
.btn.ana {{ background: var(--ay-primary); color: var(--ay-on-primary); }}
.btn.ikinci {{ background: transparent; color: var(--ay-text); border-color: var(--ay-line); }}
input {{ font: inherit; padding: 10px 14px; border-radius: var(--ay-kose); border: 1px solid var(--ay-line);
  background: var(--ay-card); color: var(--ay-text); min-width: 260px; }}
.hap {{ font-size: .8rem; padding: 3px 10px; border-radius: 999px; background: var(--ay-mark); color: var(--ay-text); }}
.uyari {{ border-radius: var(--ay-kose-kucuk); padding: 10px 14px; margin-top: 12px; }}
.uyari.kotu {{ background: var(--ay-bad-bg); color: var(--ay-bad); }}
.uyari.dikkat {{ background: var(--ay-warn-bg); color: var(--ay-warn); }}
.isaret {{ background: var(--ay-mark); padding: 0 3px; border-radius: 3px; }}
.panel {{ background: var(--ay-soft); border-radius: var(--ay-kose-kucuk); padding: 12px 14px; margin-top: 12px; }}
.logolar {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
.zemin {{ border-radius: var(--ay-kose); padding: 20px; display: flex; align-items: center; justify-content: center;
  min-height: 90px; }}
.z-acik {{ background: #f9f8f4; }} .z-koyu {{ background: #141411; }} .z-kirmizi {{ background: #b03a2e; }}
.z-dama {{ background: repeating-conic-gradient(#cfcfcf 0 25%, #ffffff 0 50%) 0 0 / 16px 16px; }}
@media (max-width: 720px) {{ .temalar, .logolar, .sws {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<main>
<header>
  <img class="ay-acik" src="simge/yatay-acik.svg" alt="Âyinedâr">
  <img class="ay-koyu" src="simge/yatay-koyu.svg" alt="Âyinedâr">
  <div class="secim" role="group" aria-label="Tema">
    <button data-t="" aria-pressed="true">Sistem</button><button data-t="acik">Açık</button><button data-t="koyu">Koyu</button>
  </div>
</header>
<h1>Tasarım sistemi</h1>
<p class="not">Bütün sitelerin ortak renkleri, yazı tipleri ve logo dosyaları. Bu sayfa doğrudan
<code>tasarim/ayinedar.css</code>'i ve küçültülmüş yazı tiplerini kullanır. Yukarıdan tema değiştirilebilir.</p>

<h2>Renkler</h2>
<p class="not">Kum ve zeytin. Okunan her renk çifti en az 4,5:1 kontrastta. Simgenin aynası paletten bağımsız gümüş.</p>
<div class="temalar">{swatch("acik")}{swatch("koyu")}</div>

<h2>Yazı tipleri</h2>
<div class="rol"><div class="etiket">Ad · Fraunces (küçük metin boyu çizimi, normal kalınlık) · --ay-font-ad</div>
  <div class="ad">Âyinedâr</div></div>
<div class="rol cevap"><div class="etiket" style="font-family:var(--ay-font-arayuz)">Cevap metni · Literata · --ay-font-metin</div>
  <p>Bu paragraf cevap metninin yazı tipini gösterir. Yapay zekânın açıklaması bu harflerle yazılır, eserlerden yapılan
  alıntı ise altında ayrı bir blokta durur. <em>Eğik</em> ve <strong>kalın</strong> harfler de bu ailedendir.</p>
  <blockquote><div class="ar">{SAMPLE["ar2"][1]}</div>“{tr}” <sup>[1]</sup></blockquote>
  <div class="kaynaklar">Kaynaklar<br>[1] {tr_src}</div></div>
<div class="rol"><div class="etiket">Arapça · Scheherazade New'den türetilen "Ayinedar Arapca" (çeker esre düzeltmesiyle) · --ay-font-arapca</div>
  <div class="ar">{SAMPLE["ar"][1]}</div>
  <div class="ar" style="font-weight:700">{SAMPLE["ar2"][1]}</div>
  <div class="meal">Sözler › Birinci Söz, 4. ve 2. cümleler. İkinci satır kalın.</div></div>
<div class="rol"><div class="etiket">Kur'ân · Türk hattı, Scheherazade New (değiştirilmeden) · --ay-font-kuran</div>
  <div class="kuran">{ay}</div>
  <div class="meal">{ay_ref} · Türkiye Diyanet Vakfı meali: “{ay_meal}”</div></div>
<div class="rol"><div class="etiket">Arayüz ve site · Inter · --ay-font-arayuz</div>
  <div class="dugmeler"><button class="btn ana">Sohbete başlayın</button><button class="btn ikinci">Nasıl çalışır?</button>
  <input placeholder="Bir soru yazın…" aria-label="Örnek giriş"><span class="hap">Özlü · Ayrıntılı</span></div>
  <p>Metindeki <span class="isaret">işaretli söz</span> ve <a href="#">bir bağlantı</a>.</p>
  <div class="panel">İkincil zemin (--ay-soft): panel, kod, yan bilgi.</div>
  <div class="uyari kotu">Bir hata iletisi (--ay-bad).</div>
  <div class="uyari dikkat">Bir uyarı (--ay-warn).</div></div>

<h2>Logo</h2>
<p class="not">Saydam zeminli SVG'ler (<code>tasarim/simge/</code>). Kapak yazıları kitapların içinde gerçek delik:
damalı ve kırmızı zeminde yazılardan zemin görünür. Ad yazısı çizgiye çevrildi, yazı tipi gerektirmez.</p>
<div class="logolar">{logos}</div>
</main>
<script>
const root = document.documentElement;
document.querySelectorAll(".secim button").forEach(b => b.addEventListener("click", () => {{
  if (b.dataset.t) root.dataset.tema = b.dataset.t; else delete root.dataset.tema;
  document.querySelectorAll(".secim button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
}}));
</script>
</body>
</html>
"""


# --- üretim -------------------------------------------------------------------------------------------------------

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download() -> None:
    base = RAW / FONTS_COMMIT
    for rel, sha in SOURCES.items():
        dst = base / rel
        if dst.exists() and _sha(dst) == sha:
            continue
        url = (f"https://raw.githubusercontent.com/google/fonts/{FONTS_COMMIT}/ofl/"
               + rel.replace("[", "%5B").replace("]", "%5D"))
        dst.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as r:
            dst.write_bytes(r.read())
        if _sha(dst) != sha:
            dst.unlink()
            sys.exit(f"sha256 tutmadı: {rel}")
        print("indirildi", rel)


def _rename(font, family: str) -> None:
    """Değiştirilmiş sürümden ayrılmış adları çıkarır (OFL madde 3)."""
    style = font["name"].getDebugName(2) or "Regular"
    names = {1: family, 2: style, 3: f"{family.replace(' ', '')}-{style};{FONTS_COMMIT[:7]}",
             4: f"{family} {style}", 6: f"{family.replace(' ', '')}-{style}", 16: family, 17: style}
    table = font["name"]
    for rec in list(table.names):
        if rec.nameID in names or rec.nameID in (18, 21, 22, 25):
            table.removeNames(nameID=rec.nameID)
    for nid, val in names.items():
        table.setName(val, nid, 3, 1, 0x409)
        table.setName(val, nid, 1, 0, 0)
    # ayrılmış ad yazı tipinin adı olarak geçmez; telif, marka, üretici, tasarımcı ve lisans satırları atıftır, kalır
    name_ids = {1, 2, 3, 4, 6, 16, 17, 18, 21, 22, 25}
    for rec in table.names:
        if rec.nameID in name_ids and any(r in rec.toUnicode() for r in RESERVED):
            raise SystemExit(f"ayrılmış ad kaldı: name {rec.nameID} {rec.toUnicode()!r}")


# --- simgeler (S28.5) ---------------------------------------------------------------------------------------------

def _inner(name: str, suffix: str = "") -> str:
    """Simge dosyasının içi (dış <svg> olmadan); aynı belgeye iki sürüm girerse kimlikler `suffix` ile ayrılır."""
    text = (OUT / "simge" / f"{name}.svg").read_text(encoding="utf-8").strip()
    text = re.sub(r"^<svg[^>]*>|</svg>$", "", text)
    if suffix:
        text = re.sub(r'(id="|url\(#)(\w+)', lambda m: m.group(1) + m.group(2) + suffix, text)
    return text


def _svg(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">{body}</svg>\n'


def _place(inner: str, scale: float) -> str:
    off = 50 - 50 * scale
    return f'<g transform="translate({off:.2f} {off:.2f}) scale({scale})">{inner}</g>'


def icons() -> dict[str, str]:
    """`tasarim/simge/` altına yazılan simgeler (ad → SVG metni; saf işlev, test dosyalarla karşılaştırır)."""
    kum = PALETTE["acik"]["soft"]

    def tile(src: str, scale: float, rx: int) -> str:
        return _svg(f'<rect width="100" height="100" rx="{rx}" fill="{kum}"/>' + _place(_inner(src), scale))
    tema = ("<style>.k{display:none}@media (prefers-color-scheme:dark){.a{display:none}.k{display:inline}}</style>"
            f'<g class="a">{_place(_inner("simge-16px-acik"), .96)}</g>'
            f'<g class="k">{_place(_inner("simge-16px-koyu", "k"), .96)}</g>')
    return {"sekme.svg": _svg(tema),                                        # sekme: zeminsiz, temaya göre
            "sekme-kum.svg": tile("simge-acik", .86, 18),                   # ICO 32–256 piksel
            "sekme-kum-16px.svg": tile("simge-16px-acik", .90, 18),         # ICO 16 piksel
            "uygulama-kum.svg": tile("simge-acik", .74, 0),                 # Apple (köşeleri kendisi yuvarlar)
            "uygulama-kum-yuvarlak.svg": tile("simge-acik", .74, 22),       # PWA "any", icon.png
            "uygulama-kum-maskable.svg": tile("simge-acik", .62, 0),        # PWA "maskable": güvenli alan
            "profil-kum.svg": tile("simge-acik", .74, 0)}                   # sosyal ağ profili (S28.6): daireye kırpılır


def write_icons() -> None:
    for name, text in icons().items():
        (OUT / "simge" / name).write_text(text, encoding="utf-8")
    print(f"{len(icons())} simge yazıldı: tasarim/simge/")


def build() -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    base = RAW / FONTS_COMMIT
    for rel, sha in SOURCES.items():
        if not (base / rel).exists() or _sha(base / rel) != sha:
            sys.exit(f"kaynak yok ya da değişmiş: {rel} (önce: indir)")
    fonts = OUT / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    for fname, src, axes, rng, family, _w, _s in FONTS:
        font = TTFont(base / src, recalcTimestamp=False)   # aynı girdi aynı dosyayı verir
        if "fvar" in font:
            font = instancer.instantiateVariableFont(font, axes)
            buf = io.BytesIO()                            # kısılmış gvar'ı yeniden okut (fontTools tembel yükleme)
            font.save(buf)
            buf.seek(0)
            font = TTFont(buf, recalcTimestamp=False)
        if src.startswith("scheherazadenew/"):
            for t in font["cmap"].tables:
                if t.isUnicode():
                    for a, b in CEKER_ESRE.items():
                        if b in t.cmap:
                            t.cmap[a] = t.cmap[b]
            _rename(font, family)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]
        opts.name_IDs = ["*"]
        opts.name_languages = ["*"]
        opts.notdef_outline = True
        opts.unicodes = subset.parse_unicodes(rng.replace("U+", "").replace(" ", ""))
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=opts.unicodes)
        sub.subset(font)
        font.flavor = "woff2"
        font.save(fonts / fname)
        print(f"{fname}: {(fonts / fname).stat().st_size // 1024} KB")
    (fonts / "kuran.woff2").write_bytes(KURAN.read_bytes())
    for lic in ("fraunces", "literata", "inter", "scheherazadenew"):
        (fonts / f"OFL-{lic}.txt").write_bytes((base / lic / "OFL.txt").read_bytes())
    (OUT / "ayinedar.css").write_text(css(), encoding="utf-8")
    (OUT / "ornek.html").write_text(sample_page(), encoding="utf-8")
    print("ayinedar.css ve ornek.html yazıldı")
    write_icons()


# telefon uygulamasının dosyası: (fonts/ altındaki kaynak, sabitlenen eksenler)
APP_FONTS = {
    "AyinedarMetin-Regular.ttf": ("ayinedar-metin.woff2", {"wght": 400, "opsz": 14}),
    "AyinedarMetin-Bold.ttf": ("ayinedar-metin.woff2", {"wght": 700, "opsz": 14}),
    "AyinedarMetin-Italic.ttf": ("ayinedar-metin-italik.woff2", {"wght": 400, "opsz": 14}),
    "AyinedarMetin-BoldItalic.ttf": ("ayinedar-metin-italik.woff2", {"wght": 700, "opsz": 14}),
    "AyinedarArayuz-Regular.ttf": ("ayinedar-arayuz.woff2", {"wght": 400, "opsz": 14}),
    "AyinedarArayuz-SemiBold.ttf": ("ayinedar-arayuz.woff2", {"wght": 600, "opsz": 14}),
    "AyinedarAd-Regular.ttf": ("ayinedar-ad.woff2", {}),
    "AyinedarArapca-Regular.ttf": ("ayinedar-arapca.woff2", {}),
    "AyinedarArapca-Bold.ttf": ("ayinedar-arapca-kalin.woff2", {}),
    "AyinedarKuran-Regular.ttf": ("kuran.woff2", {}),
}


def app_theme() -> str:
    """Uygulamanın renkleri; CSS'teki adlar deve yazımıyla (`on-primary` → `onPrimary`)."""
    def camel(name: str) -> str:
        return re.sub(r"-(\w)", lambda m: m[1].upper(), name)
    out = ["// `python -m risale_mcp.tasarim uygulama` üretir, elle düzenlenmez.", ""]
    for theme, pal in PALETTE.items():
        out.append(f"export const {theme} = {json.dumps({camel(k): v for k, v in pal.items()}, indent=2)};\n")
    return "\n".join(out)


def _app_names(font, file: str) -> None:
    """`AyinedarMetin-BoldItalic.ttf`: aile `AyinedarMetin`, yüz `Bold Italic`. İki dosya aynı adı taşırsa iPhone birini
    atar. Tasarım eksenlerinin tablosu (STAT) sabit dosyada anlamsızdır, atılır."""
    family, style = file.removesuffix(".ttf").split("-")
    names, face = font["name"], re.sub(r"(?<=[a-z])(?=Italic)", " ", style)
    for record in list(names.names):
        if record.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
            names.removeNames(nameID=record.nameID)
    for i, value in {1: family, 2: face, 3: f"{family}-{style}", 4: f"{family} {face}", 6: f"{family}-{style}"}.items():
        names.setName(value, i, 3, 1, 0x409)
    bold, italic = style.startswith("Bold"), style.endswith("Italic")
    keep = font["OS/2"].fsSelection & ~0b1100001                       # italik, kalın, düz
    font["OS/2"].fsSelection = keep | italic | bold << 5 | (not (bold or italic)) << 6
    font["head"].macStyle = bold | italic << 1
    if "STAT" in font:
        del font["STAT"]


def app() -> None:
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    dst = ROOT / "uygulama" / "assets" / "fonts"
    dst.mkdir(parents=True, exist_ok=True)
    for name, (src, axes) in APP_FONTS.items():
        font = TTFont(OUT / "fonts" / src, recalcTimestamp=False)
        if axes:
            font = instancer.instantiateVariableFont(font, axes)
        _app_names(font, name)
        font.flavor = None
        font.save(dst / name)
        print(f"{name}: {(dst / name).stat().st_size // 1024} KB")
    for lic in (OUT / "fonts").glob("OFL-*.txt"):
        (dst / lic.name).write_bytes(lic.read_bytes())
    (ROOT / "uygulama" / "src").mkdir(exist_ok=True)
    (ROOT / "uygulama" / "src" / "tema.uretilen.ts").write_text(app_theme(), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("komut", choices=["indir", "uret", "simgeler", "uygulama", "kontrast"])
    a = ap.parse_args(argv)
    if a.komut == "indir":
        download()
    elif a.komut == "uret":
        build()
    elif a.komut == "uygulama":
        app()
    elif a.komut == "simgeler":
        write_icons()
    else:
        for theme, pal in PALETTE.items():
            for fg, bg in CONTRAST_PAIRS:
                print(f"{theme:5} {fg:>10} / {bg:<8} {contrast(pal[fg], pal[bg]):5.2f}")


if __name__ == "__main__":
    main()
