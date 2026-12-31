#!/usr/bin/env python3
"""Sitelerin üretilen parçaları (PLANLAR.md S1, S2, S9, S13.15.6): Yenilikler, Çalışmalar, önizleme, Open Graph, menü
ve alt bilgi, sayılar, site haritaları.

İki site var (S13.15.6, 2026-11-27): **çatı** `ayinedar.org` (`site-ayinedar/`: ana sayfa, Yenilikler, Çalışmalar,
belgeler, gizlilik ve şartlar; `en/`) ve **eklentilerin tanıtımı** (`site/`). Eklentilerin sayfaları S13.22'den
(2026-11-29) beri iki alan adında aynı dosyalardır: `connect.ayinedar.org` kanoniktir (kanonik etiket, Open Graph, site
haritası), `risalemcp.com` dizin başvurularındaki adresler bozulmasın diye kalır (tam taşıma başvurular sonuçlanınca,
S14.1 K4). Yazılar yalnız çatıdadır; risalemcp.com'daki eski adresleri Caddy 308 ile çatıya
yönlendirir (`docs/Caddyfile`). Çatının `style.css`, `site.js` ve Naskh yazı tipi `site/`'tan kopyalanır (tek kaynak);
çatıya özgü görünüş `site-ayinedar/ayinedar.css`'tedir. Yazının içindeki, çatıda olmayan ama risalemcp.com'da olan
iç bağlantı (`/klasik.html`, `/claude.html`…) `connect.` tam adresine çevrilir (`cross_links`).

    python3 scripts/site-uret.py                    # hepsi (taslaklar yalnız önizlemeye)
    python3 scripts/site-uret.py onizle             # üretir ve yerelde açar: http://127.0.0.1:8090/onizleme/
    python3 scripts/site-uret.py yayinla <ad>       # taslağı yayımlar (durum, tarih, dosya adı; bağlantı denetimi)
    python3 scripts/site-uret.py yayinla <ad> --gonder   # … commit ve scripts/yayin.sh site (yalnız site)
    python3 scripts/site-uret.py zamanla <ad> 2026-11-24 # o gün kendiliğinden yayımlansın (`iptal` kaldırır)
    python3 scripts/site-uret.py cek                     # web düzenleyicideki düzeltmeleri depoya al (S11), commit
    python3 scripts/site-uret.py zamanli --gonder        # günü gelenleri yayımla, commit, yayin.sh site
                                                         # (günlük zamanlayıcı: docs/site-zamanli.timer)

Sonra: scripts/yayin.sh risale-kod --not "<iş>" (önizleme de onunla gider: lab.ayinedar.org/onizleme/, girişli, masa hesabı)

- İki tür yazı (`KINDS`): **Yenilikler** `docs/yenilikler/<tarih>-<ad>.md` (eklentide ne değişti; kısa) ve
  **Çalışmalar** `docs/calismalar/<tarih>-<ad>.md` (ne denendi, ne öğrenildi; uzun, kaynaklı; S9). Siteler olduğu gibi
  yayımlandığı için kaynak orada durmaz. Üst bilgi: `baslik`, `tarih` (YYYY-AA-GG), `ozet` (dizinde ve önizlemede),
  `whatsapp` (`|` ile çok satırlı; paylaşım kutusundaki metin, sonuna yazının adresi eklenir; Yeniliklerde zorunlu),
  `durum` (`taslak` | `yayinda`; yoksa `yayinda`), Çalışmalarda isteğe bağlı `gozden_gecirme` (son gözden geçirme
  tarihi) ve `adres` (yazı başka bir betiğin ürettiği sayfaysa, ör. `/isarat-usul/`: gövdesi yoktur, yalnız listede
  durur; yayımlanınca o sayfanın `noindex`i kalkar ve site haritasına girer, taslakken `noindex` kalır).
- Gövde sade Markdown: `##`, `###`, paragraf, `-` ve `1.` listeleri, `>` alıntı, `**kalın**`, `*eğik*`, `` `kod` ``,
  `[metin](adres)`, `---` çizgi, `|` tablo (ikinci satır `|---|`), kutu (`:::kisa` … `:::`: "Kısa cevap";
  `:::not Başlık` … `:::`). Arapça kendiliğinden işaretlenir: çoğu Arapça olan alıntı ve paragraf sağdan sola,
  metin içindeki Arapça `lang="ar"` (sitenin Naskh yazı tipi, `site/fonts/naskh.woff2`).
- **Taslak** yazı çatıya yazılmaz; listeye, RSS'e, site haritasına, ana sayfa şeridine girmez. Önizlemesi
  `data/interim/onizleme/<tür>/<ad>.html`'dedir (sitedeki görünüşüyle, başında önizleme şeridi, `noindex`); deploy onu
  girişli `lab.ayinedar.org/onizleme/`'ye gönderir. `yayinla`: önce önizlemedeki iç bağlantılar denetlenir (yoksa durur), sonra
  `durum: yayinda`, `tarih` bugün, dosya adı bugünün tarihiyle (adres yayından sonra değişmez); Çalışmalar yazısıysa
  Yeniliklere kısa duyuru **taslak** olarak yazılır (o da `yayinla` ile).
- Çıktı: `site-ayinedar/<tür>/<ad>.html`, `site-ayinedar/<tür>.html` (en yeni üstte), `site-ayinedar/<tür>.xml`
  (RSS 2.0; `guid` eski risalemcp.com adresidir, `OLD_BASE`: okuyucular taşınan yazıyı yeni sanmasın).
- Open Graph: iki sitenin kökündeki ve `en/` altındaki her sayfada `<!-- og -->` ile `<!-- /og -->` arası her seferinde
  yeniden yazılır (yoksa `</title>` satırından sonra eklenir); başlık `<title>`'dan, açıklama `description`'dan
  (çatının ana sayfasında kısa hâli: `SHARE_DESCRIPTION`).
  Kanonik adres (`<link rel="canonical">`, açıklamanın ardında) iki sitede de buradan yazılır (`canonical`).
  WhatsApp önizlemeyi adres başına önbelleğe alır: etiket değişince eski paylaşımlar bir süre eski görünür.
- Ana sayfalar (`site-ayinedar/index.html`, `site/index.html` tam adresle): `<!-- son-yenilik -->` arasında son yazıya şerit, `<!-- son-yenilikler -->` arasında
  son üç yazı.
- Menü ve alt bilgi: sayfaların `<nav>` ve `<footer>` blokları her seferinde buradan yazılır (`nav_html`, `FOOTER`;
  İngilizcede `nav_en`, `FOOTER_EN`). Öbür dile giden bağlantı sayfanın `hreflang` adresidir.
- Kütüphane sayfası (S27): `site-ayinedar/kutuphane.html` profillerin veritabanlarından ve katalogdan
  (`library_page`); sayı kartları onun bölümlerine bağlanır (`#risale`, `#tefsir`, `#hadis`, `#klasik`).
- Sayılar: sayfalardaki `<!-- sayi:ad -->…<!-- /sayi -->` arası yerel veritabanlarından (`data/dist/`) yazılır
  (`numbers`; İngilizce sayfalarda `ad_en`: "131,000"); veritabanı yoksa olduğu gibi kalır.
- `sitemap.xml` iki sitede: sayfalar; yazılar yalnız çatınınkinde. Alt klasördeki sayfalar (ör. `scripts/taslak/d1-okur.py`'nin
  ürettiği `site-ayinedar/isarat-usul/`) menü, alt bilgi ve Open Graph alır; haritaya yalnız bir Çalışmalar kaydı (`adres`)
  yayımlanmışsa girer.
- Dışarıya istek yok kuralı sürer: "WhatsApp'ta paylaş" yalnız tıklanınca açılan bir bağlantıdır.
"""

import functools
import hashlib
import html
import json
import os
import re
import math
import random
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"                       # eklentilerin tanıtımı: connect.ayinedar.org ve risalemcp.com
CATI = ROOT / "site-ayinedar"              # ayinedar.org: çatı (S13.15.6); yazılar burada
PREVIEW = ROOT / "data" / "interim" / "onizleme"     # deploy: /var/www/ozel/taslak/onizleme/ (lab.ayinedar.org, girişli)
PREVIEW_URL = "/onizleme"                 # lab.ayinedar.org; sitenin dosyalarını Caddy orada da verir
BASE = "https://connect.ayinedar.org"     # S13.22: eklenti sayfalarının kanonik adresi
OLD_BASE = "https://risalemcp.com"        # aynı dosyalar burada da; RSS guid'leri bu adresle kalır
CATI_BASE = "https://ayinedar.org"
CHAT = "https://chat.ayinedar.org/"
CHAT_EN = CHAT + "en/"          # S13.20: sohbetin İngilizce sayfası
CONNECT_NAME = {"tr": "Âyinedâr · Eklentiler", "en": "Âyinedâr · Connectors"}   # connect.'in adı (S28.8, kullanıcı)
IMAGE = "/img/paylasim.png"                # iki sitede de aynı yolda, ayrı resim: scripts/paylasim-ayinedar.py
SHARED = ("style.css", "site.js", "fonts/naskh.woff2")   # site/'tan çatıya kopyalanır
TASARIM = ROOT / "tasarim"                # S28.4: ortak tasarım (risale_mcp.tasarim üretir); iki sitenin /tasarim/'ine
SOHBET_ASSETS = ROOT / "src" / "risale_mcp" / "sohbet_assets"   # sohbet de aynı kopyayı sunar (static/tasarim/)
ASSET_VERSION = 24                      # style.css ve site.js sürümü (sayfalardaki ?v=N ile aynı tutulur)
MONTHS = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
STATUSES = ("taslak", "yayinda")


@dataclass(frozen=True)
class Kind:
    key: str            # klasör ve adres adı
    title: str
    lead: str
    description: str
    required: frozenset

    @property
    def src(self) -> Path:
        return ROOT / "docs" / self.key

    @property
    def out(self) -> Path:
        return CATI / self.key

    @property
    def index(self) -> str:
        return f"/{self.key}.html"


KINDS = {
    "yenilikler": Kind("yenilikler", "Yenilikler",
                       "Sohbette ve eklentilerde yeni olanlar, iyileştirmeler ve duyurular. Her yazının sonunda "
                       "paylaşmak için kısa bir metin var.",
                       "Âyinedâr'da yeni olanlar: sohbet, Risale-i Nur, Hadis, Tefsir ve Klasik Eserler eklentileri, "
                       "iyileştirmeler ve duyurular.",
                       frozenset({"baslik", "tarih", "ozet", "whatsapp"})),
    "calismalar": Kind("calismalar", "Çalışmalar",
                       "Projenin ne denediği ve ne öğrendiği: usul, ölçüler, sonuçlar ve sınırlar. Uzun ve kaynaklı "
                       "yazılar, hiçbiri tefsir değildir.",
                       "Âyinedâr'ın çalışmaları: İşârâtü'l-İ'câz'ın usulü, yapay zekâ taslakları, ölçüler, sonuçlar "
                       "ve sınırlar.",
                       frozenset({"baslik", "tarih", "ozet"})),
}


@dataclass
class Post:
    kind: Kind
    slug: str
    title: str
    day: date
    summary: str
    share: str
    body: str
    status: str = "yayinda"
    review: date | None = None
    address: str | None = None
    source: Path | None = None
    scheduled: date | None = None       # `yayin_tarihi`: o gün (ya da makine açılınca) kendiliğinden yayımlanır

    @property
    def path(self) -> str:
        return self.address or f"/{self.kind.key}/{self.slug}.html"

    @property
    def preview_path(self) -> str:
        return self.address or f"{PREVIEW_URL}/{self.kind.key}/{self.slug}.html"

    @property
    def draft(self) -> bool:
        return self.status == "taslak"

    @property
    def date_tr(self) -> str:
        return date_tr(self.day)

    @property
    def minutes(self) -> int:
        return max(1, round(len(re.findall(r"\w+", self.body)) / 200))


def date_tr(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


# ---- yazılar --------------------------------------------------------------------------------------------------

def front_matter(text: str, name: str) -> tuple[dict, int]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        sys.exit(f"{name}: üst bilgi yok (--- … ---)")
    meta, key = {}, None
    for line in m.group(1).split("\n"):
        if key and (line.startswith("  ") or not line.strip()):
            meta[key] += line[2:] + "\n"
        elif (kv := re.match(r"(\w+):\s*(.*)$", line)):
            k, v = kv.groups()
            key = k if v == "|" else None
            meta[k] = "" if v == "|" else v
        else:
            sys.exit(f"{name}: anlaşılmayan üst bilgi satırı: {line!r}")
    return meta, m.end()


def read_post(path: Path, kind: Kind) -> Post:
    return parse_post(path.read_text(encoding="utf-8"), kind, path.stem, path)


def parse_post(text: str, kind: Kind, slug: str, path: Path | None = None) -> Post:
    """Yazının metninden (üst bilgi ve gövde). Hata `sys.exit` ile (S11: web düzenleyici onu yakalar)."""
    name = path.name if path else f"{slug}.md"
    meta, end = front_matter(text, name)
    missing = kind.required - set(meta)
    if missing:
        sys.exit(f"{name}: eksik üst bilgi: {', '.join(sorted(missing))}")
    status = meta.get("durum", "yayinda").strip()
    if status not in STATUSES:
        sys.exit(f"{name}: durum {status!r} (taslak ya da yayinda olmalı)")
    try:
        day = date.fromisoformat(meta["tarih"].strip())
        review = date.fromisoformat(meta["gozden_gecirme"].strip()) if meta.get("gozden_gecirme") else None
        scheduled = date.fromisoformat(meta["yayin_tarihi"].strip()) if meta.get("yayin_tarihi") else None
    except ValueError as e:
        sys.exit(f"{name}: tarih YYYY-AA-GG biçiminde olmalı ({e})")
    return Post(kind, slug, meta["baslik"], day, meta["ozet"],
                meta.get("whatsapp", "").strip(), text[end:], status, review, meta.get("adres") or None, path,
                scheduled)


def preview_html(kind_key: str, slug: str, text: str) -> str:
    """S11: web düzenleyicinin görünüşü: yazı metninden önizleme sayfası (sitedeki gibi)."""
    return post_page(parse_post(text, KINDS[kind_key], slug), preview=True)


def read_posts(kind: Kind) -> list[Post]:
    kind.src.mkdir(parents=True, exist_ok=True)
    return sorted((read_post(p, kind) for p in kind.src.glob("*.md")), key=lambda p: (p.day, p.slug), reverse=True)


ARABIC = "؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿"
ARABIC_RUN = re.compile(rf"[{ARABIC}](?:[{ARABIC}\s‌‍…«»()﴾﴿،؛:.!]*[{ARABIC}])?")


def mostly_arabic(text: str) -> bool:
    ar = len(re.findall(rf"[{ARABIC}]", text))
    return ar > 0 and ar >= 2 * len(re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]", text))


def inline(text: str, arabic: bool = True) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', out)
    if arabic:
        out = ARABIC_RUN.sub(lambda m: f'<span lang="ar" dir="rtl">{m.group(0)}</span>', out)
    return out


def slugify(text: str) -> str:
    table = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).translate(table).lower()).strip("-")


BOX_TITLES = {"kisa": "Kısa cevap"}


def markdown(text: str) -> str:
    """Yazıların kullandığı kadar Markdown: başlık, paragraf, liste, alıntı, tablo, çizgi, kutu."""
    boxes: list[str] = []

    def box(m: re.Match) -> str:
        name, title, inner = m.group(1), (m.group(2) or "").strip(), m.group(3)
        title = title or BOX_TITLES.get(name, "")
        head = f"<p class=\"box-title\"><strong>{inline(title)}</strong></p>\n" if title else ""
        boxes.append(f'<div class="note box box-{name}">\n{head}{markdown(inner)}\n</div>')
        return f"\n\n\x00{len(boxes) - 1}\x00\n\n"

    text = re.sub(r"^:::(\w+)(?: (.*))?\n(.*?)\n:::\s*$", box, text.strip(), flags=re.S | re.M)
    blocks, out = re.split(r"\n\s*\n", text.strip()), []
    for block in blocks:
        lines = block.strip("\n").split("\n")
        if (b := re.fullmatch(r"\x00(\d+)\x00", block.strip())):
            out.append(boxes[int(b.group(1))])
        elif (h := re.match(r"(#{2,3}) (.+)$", lines[0])) and len(lines) == 1:
            level = len(h.group(1))
            out.append(f'<h{level} id="{slugify(h.group(2))}">{inline(h.group(2))}</h{level}>')
        elif len(lines) == 1 and re.fullmatch(r"-{3,}", lines[0].strip()):
            out.append("<hr>")
        elif len(lines) >= 2 and all(l.startswith("|") for l in lines) and re.fullmatch(r"[|\s:-]+", lines[1]):
            def cells(row: str) -> list[str]:
                return [c.strip() for c in row.strip().strip("|").split("|")]
            head = "".join(f"<th>{inline(c)}</th>" for c in cells(lines[0]))
            rows = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(r)) + "</tr>" for r in lines[2:])
            out.append(f'<div class="table-wrap"><table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n'
                       f"</table></div>")
        elif all(re.match(r"[-*] ", l) or l.startswith("  ") for l in lines):
            out.append("<ul>\n" + "\n".join(f"  <li>{inline(i)}</li>" for i in _items(lines, r"[-*] ")) + "\n</ul>")
        elif all(re.match(r"\d+\. ", l) or l.startswith("   ") for l in lines):
            out.append("<ol>\n" + "\n".join(f"  <li>{inline(i)}</li>" for i in _items(lines, r"\d+\. ")) + "\n</ol>")
        elif all(l.startswith(">") for l in lines):
            inner = " ".join(l[1:].strip() for l in lines)
            if mostly_arabic(inner):
                out.append(f'<blockquote dir="rtl" lang="ar"><p>{inline(inner, arabic=False)}</p></blockquote>')
            else:
                out.append(f"<blockquote><p>{inline(inner)}</p></blockquote>")
        else:
            para = " ".join(l.strip() for l in lines)
            out.append(f'<p dir="rtl" lang="ar">{inline(para, arabic=False)}</p>' if mostly_arabic(para)
                       else f"<p>{inline(para)}</p>")
    return "\n".join(out)


def _items(lines: list[str], marker: str) -> list[str]:
    items: list[str] = []
    for line in lines:
        if re.match(marker, line):
            items.append(re.sub(marker, "", line, count=1))
        else:
            items[-1] += " " + line.strip()
    return items

# ---- sayfa iskeleti -------------------------------------------------------------------------------------------

@functools.cache
def image_version(cati: bool) -> str:
    """Paylaşım resminin sürümü (içeriğinin özeti): resim değişince sosyal ağlar eskisini önbellekten vermesin."""
    return "?v=" + hashlib.sha256(((CATI if cati else SITE) / IMAGE.lstrip("/")).read_bytes()).hexdigest()[:10]


def og_block(title: str, description: str, path: str, lang: str = "tr", kind: str = "website",
             cati: bool = False) -> str:
    base = CATI_BASE if cati else BASE
    if cati:
        alt = ("Âyinedâr: Kur'ân, hadis, tefsir, Risale-i Nur ve klasik eserlerden kaynağıyla cevaplayan yapay zekâ"
               if lang == "tr" else "Âyinedâr: an AI that answers from the Qur'an, hadith, tafsir, the Risale-i Nur "
               "and classical works, with sources")
    else:
        alt = ("Âyinedâr · Eklentiler: Risale-i Nur, Hadis, Tefsir ve Klasik Eserler eklentileri" if lang == "tr"
               else "Âyinedâr · Connectors: the Risale-i Nur, Hadith, Tafsir and Classical Works connectors")
    site_name = "Âyinedâr" if cati else CONNECT_NAME[lang]
    tags = [("og:type", kind), ("og:site_name", site_name), ("og:title", title),
            ("og:description", description), ("og:url", base + path), ("og:image", base + IMAGE + image_version(cati)),
            ("og:image:width", "1200"), ("og:image:height", "630"), ("og:image:alt", alt),
            ("og:locale", "tr_TR" if lang == "tr" else "en_US")]
    lines = [f'<meta property="{k}" content="{html.escape(v)}">' for k, v in tags]
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    return "<!-- og -->\n" + "\n".join(lines) + "\n<!-- /og -->"


# ---- çerçeve (S28.7, kullanıcının seçtiği G taslağı, 2026-12-13) ---------------------------------------------------
# Sayfanın iskeleti: <!-- ust --> üst bölüm (logo, menü, dil, tema, telefonda menü düğmesi) <!-- /ust -->, <main> içinde
# sayfa başı bandı (<header class="sayfa-bas">: künye satırı, başlık, giriş), isteğe bağlı yan sütun (<!-- yan -->
# "Bu sayfada"), içerik (<div class="govde">), <main>'den sonra <!-- alt --> sütunlu alt bilgi <!-- /alt -->. Üst bölüm,
# yan sütun ve alt bilgi her üretimde yeniden yazılır (`arrange`); eski biçimli sayfa (`<nav>…</nav>`, satır başında
# `<footer>…</footer>`, d1-okur'un çıktısı da) ilk geçişte bu iskelete çevrilir. Görünüş site/style.css'in sonunda.
LOGO_IMG = ('<img class="ay-acik" src="/tasarim/simge/simge-acik.svg" alt="" width="30" height="30">'
            '<img class="ay-koyu" src="/tasarim/simge/simge-koyu.svg" alt="" width="30" height="30">')
SVG_AY = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>')
SVG_MENU = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>')
CONNECT = "https://connect.ayinedar.org"
READ = "https://read.ayinedar.org/"
LABELS = {"tr": ("Ana menü", "Menü", "Açık ve koyu görünüm arasında geç", "Bu sayfada"),
          "en": ("Main menu", "Menu", "Switch between light and dark mode", "On this page")}


def header(home: str, items: list[tuple[str, str]], current: str, other: str, lang: str, tag: str = "") -> str:
    """Üst bölüm. `lang` sayfanın dili; dil düğmesi öbür dile gider."""
    nav_label, menu_label, toggle, _ = LABELS[lang]
    links = "\n".join(f'    <a href="{href}"' + (' aria-current="page"' if href == current else "") + f">{name}</a>"
                      for href, name in items if href not in NAV_HIDDEN)
    to = "en" if lang == "tr" else "tr"
    tag_html = f'<em class="etiket">{tag}</em>' if tag else ""
    return f"""<!-- ust -->
<header class="ust" id="ust"><div class="ic">
  <a class="marka" href="{home}">{LOGO_IMG}<span class="ad">Âyinedâr</span>{tag_html}</a>
  <nav class="menu" id="menu" aria-label="{nav_label}">
{links}
  </nav>
  <div class="arac"><a class="dil" href="{other}" lang="{to}" hreflang="{to}">{to.upper()}</a><button class="tema" type="button" data-theme-toggle aria-label="{toggle}" title="{toggle}">{SVG_AY}</button><button class="ac" type="button" data-menu aria-controls="menu" aria-expanded="false" aria-label="{menu_label}">{SVG_MENU}</button></div>
</div></header>
<!-- /ust -->"""


def footer(home: str, about: str, columns: list[tuple[str, list[tuple[str, str]]]], tag: str = "") -> str:
    """Sütunlu alt bilgi: solda logo ve bağımsızlık cümlesi, yanında bağlantı sütunları."""
    cols = "\n".join(f'  <div><p class="ab-bas">{title}</p>'
                     + "".join(f'<a href="{href}"' + (' rel="noopener"' if href.startswith("https://www.instagram") else "")
                               + (' lang="tr"' if name.endswith("(Turkish)") else "") + f">{name}</a>" for href, name in links)
                     + "</div>" for title, links in columns)
    tag_html = f'<em class="etiket">{tag}</em>' if tag else ""
    return f"""<!-- alt -->
<footer class="alt-bilgi"><div class="ic">
  <div class="ab-m"><a class="marka" href="{home}">{LOGO_IMG}<span class="ad">Âyinedâr</span>{tag_html}</a>
  <p>{about}</p></div>
{cols}
</div></footer>
<!-- /alt -->"""


# S28.9: menünün başı çatıya döner (kullanıcının isteği)
NAV = [(CATI_BASE + "/", "Âyinedâr"), ("/#eklentiler", "Eklentiler"), ("/#ekle", "Kurulum"), (CATI_BASE + "/yenilikler.html", "Yenilikler"),
       (CATI_BASE + "/calismalar.html", "Çalışmalar"), ("/belgeler.html", "Belgeler")]
# Sayfa -> menüde işaretli olan (sayfa adı; yazılar "yenilikler")
CURRENT = {"risale.html": "/#eklentiler", "hadis.html": "/#eklentiler", "tefsir.html": "/#eklentiler",
           "klasik.html": "/#eklentiler",
           "claude.html": "/#ekle", "chatgpt.html": "/#ekle", "belgeler.html": "/belgeler.html"}
FOOTER = footer("/", "Âyinedâr'ın eklentileri: gönüllü ve bağımsız bir projedir, herhangi bir yayınevi ya da cemaatin "
                "resmî hizmeti değildir. Ücretsizdir, üyelik gerekmez.", [
    ("Eklentiler", [("/risale.html", "Risale-i Nur"), ("/hadis.html", "Hadis"), ("/tefsir.html", "Tefsir"),
                    ("/klasik.html", "Klasik Eserler")]),
    ("Kurulum", [("/claude.html", "Claude"), ("/chatgpt.html", "ChatGPT"), ("/belgeler.html", "Belgeler"),
                 ("/katki.html", "Hata bildirin")]),
    ("Âyinedâr", [(CATI_BASE + "/", "ayinedar.org"), (CHAT, "Sohbet"), (CATI_BASE + "/yenilikler.html", "Yenilikler"),
                  (CATI_BASE + "/calismalar.html", "Çalışmalar")]),
    ("İletişim", [("mailto:destek@ayinedar.org", "destek@ayinedar.org"), ("/gizlilik.html", "Gizlilik"),
                  ("/kullanim-sartlari.html", "Kullanım şartları")]),
], tag="Eklentiler")


NAV_EN = [(CATI_BASE + "/en/", "Âyinedâr"), ("/en/#connectors", "Connectors"), ("/en/#add", "Setup"), ("/en/docs.html", "Documentation")]
CURRENT_EN = {"risale.html": "/en/#connectors", "hadith.html": "/en/#connectors", "tafsir.html": "/en/#connectors",
              "classical.html": "/en/#connectors",
              "claude.html": "/en/#add", "chatgpt.html": "/en/#add", "docs.html": "/en/docs.html"}
FOOTER_EN = footer("/en/", "The connectors of Âyinedâr: a volunteer, independent project, not an official service of "
                   "any publisher or community. Free of charge, no account needed.", [
    ("Connectors", [("/en/risale.html", "Risale-i Nur"), ("/en/hadith.html", "Hadith"), ("/en/tafsir.html", "Tafsir"),
                    ("/en/classical.html", "Classical Works")]),
    ("Setup", [("/en/claude.html", "Claude"), ("/en/chatgpt.html", "ChatGPT"), ("/en/docs.html", "Documentation"),
               ("/en/contribute.html", "Report a mistake")]),
    ("Âyinedâr", [(CATI_BASE + "/en/", "ayinedar.org"), (CHAT_EN, "Chat"),
                  (CATI_BASE + "/yenilikler.html", "News (Turkish)")]),
    ("Contact", [("mailto:destek@ayinedar.org", "destek@ayinedar.org"), ("/en/privacy.html", "Privacy"),
                 ("/en/terms.html", "Terms of use")]),
], tag="Connectors")


def nav_en(current: str = "", tr: str = "/") -> str:
    return header("/en/", NAV_EN, current, tr, "en", tag="Connectors")


# Çatı (ayinedar.org, S13.15.6): menünün başı sohbet; "Projeler" ana sayfadaki kartlar
NAV_CATI = [(CHAT, "Sohbet"), (CONNECT + "/", "Eklentiler"), ("/#projeler", "Projeler"), ("/kutuphane.html", "Kütüphane"),
            ("/yenilikler.html", "Yenilikler"), ("/calismalar.html", "Çalışmalar"), ("/belgeler.html", "Belgeler")]
CURRENT_CATI = {"yenilikler.html": "/yenilikler.html", "calismalar.html": "/calismalar.html",
                "belgeler.html": "/belgeler.html", "kutuphane.html": "/kutuphane.html"}
INSTAGRAM = "https://www.instagram.com/ayinedar.ai/"  # B22 (3): Âyinedâr'ın Instagram hesabı (kullanıcı, 2026-12-11)
INDEPENDENT = "gönüllü ve bağımsız bir hizmettir, herhangi bir yayınevi ya da cemaatin resmî hizmeti değildir"
FOOTER_CATI = footer("/", f"Âyinedâr: {INDEPENDENT}. Ücretsizdir, reklam yoktur, ziyaretçiler tek tek izlenmez. "
                     "Cevaplar yapay zekânındır, tefsir ve fetva değildir.", [
    ("Projeler", [(CHAT, "Sohbet"), (CONNECT + "/", "Eklentiler"), (READ, "Okuma platformu")]),
    ("Site", [("/yenilikler.html", "Yenilikler"), ("/calismalar.html", "Çalışmalar"), ("/kutuphane.html", "Kütüphane"),
              ("/belgeler.html", "Belgeler")]),
    ("İletişim", [(INSTAGRAM, "Instagram"), ("mailto:destek@ayinedar.org", "destek@ayinedar.org"),
                  ("/gizlilik.html", "Gizlilik"), ("/kullanim-sartlari.html", "Kullanım şartları")]),
])
NAV_CATI_EN = [(CHAT_EN, "Chat"), (CONNECT + "/en/", "Connectors"), ("/en/#projects", "Projects"),
               ("/en/library.html", "Library"), ("/en/privacy.html", "Privacy")]
CURRENT_CATI_EN = {"privacy.html": "/en/privacy.html", "library.html": "/en/library.html"}
FOOTER_CATI_EN = footer("/en/", "Âyinedâr: a volunteer, independent service, not an official service of any publisher "
                        "or community. Free of charge, with no ads and no tracking of individual visitors. "
                        "The answers are written by AI. They are not a tafsir or a fatwa.", [
    ("Projects", [(CHAT_EN, "Chat"), (CONNECT + "/en/", "Connectors")]),
    ("Site", [("/yenilikler.html", "News (Turkish)"), ("/en/library.html", "Library"), ("/en/privacy.html", "Privacy"),
              ("/en/terms.html", "Terms of use")]),
    ("Contact", [(INSTAGRAM, "Instagram"), ("mailto:destek@ayinedar.org", "destek@ayinedar.org")]),
])


def nav_cati(current: str = "", other: str = "/en/", en: bool = False) -> str:
    return header("/en/" if en else "/", NAV_CATI_EN if en else NAV_CATI, current, other, "en" if en else "tr")


NAV_HIDDEN: set[str] = set()           # yazısı henüz yayımlanmamış türün menü bağlantısı (build doldurur)


def nav_html(current: str = "", en: str = "/en/") -> str:
    return header("/", NAV, current, en, "tr", tag="Eklentiler")


# "Bu sayfada" yan sütunu olan elle yazılmış sayfalar; geniş içerikli sayfalar (tablolar)
SIDE_PAGES = {"belgeler.html", "gizlilik.html", "kullanim-sartlari.html", "kutuphane.html", "library.html", "docs.html",
              "privacy.html", "terms.html"}
WIDE_PAGES = {"kutuphane.html", "library.html"}
PLUGIN_PAGES = {"risale.html", "hadis.html", "tefsir.html", "klasik.html", "hadith.html", "tafsir.html",
                "classical.html"}


def _side(items: list[tuple[str, str]], label: str) -> str:
    links = "\n".join(f'  <li><a href="#{i}">{re.sub(r"<[^>]+>", "", t)}</a></li>' for i, t in items)
    return (f'<!-- yan -->\n<aside class="yan" aria-label="{label}"><p class="yan-bas">{label}</p>\n<ol>\n{links}\n'
            f"</ol></aside>\n<!-- /yan -->\n")


def arrange(text: str, nav: str, foot: str, side: str | None = None, wide: bool = False, add_ids: bool = True,
            min_side: int = 3, extra: tuple[str, ...] = ()) -> str:
    """Sayfayı çerçevenin iskeletine getirir (yukarıdaki açıklama); iki kez uygulanınca değişmez.
    `side`: yan sütunun başlığı (None: yan sütun yok); `add_ids`: kimliği olmayan h2'lere kimlik verilir."""
    # üst bölüm: <main>'in önünde
    if "<!-- ust -->" in text:
        text = re.sub(r"<!-- ust -->.*?<!-- /ust -->", lambda _: nav, text, count=1, flags=re.S)
    else:
        old = re.search(r"<nav>.*?</nav>\n*", text, re.S)
        if old:
            text = text[:old.start()] + text[old.end():]
        main = re.search(r"^<main\b", text, re.M)
        at = main.start() if main else (old.start() if old else None)
        if at is not None:
            text = text[:at] + nav + "\n" + text[at:]
    # alt bilgi: </main>'in ardında (alıntının içindeki <footer> satır başında değildir)
    if "<!-- alt -->" in text:
        text = re.sub(r"<!-- alt -->.*?<!-- /alt -->", lambda _: foot, text, count=1, flags=re.S)
    else:
        old = re.search(r"^<footer>.*?</footer>\n*", text, re.S | re.M)
        if old:
            text = text[:old.start()] + text[old.end():]
        end = re.search(r"^</main>\n", text, re.M)
        at = end.end() if end else (old.start() if old else None)
        if at is not None:
            text = text[:at] + foot + "\n" + text[at:]
    main = re.search(r"^<main([^>]*)>\n", text, re.M)
    close = re.search(r"^</main>", text, re.M)
    if not main or not close or 'class="ana"' in main.group(1):    # ana sayfa kendi bölümlerini taşır
        return text
    inner = re.sub(r"<!-- yan -->.*?<!-- /yan -->\n?", "", text[main.end():close.start()], flags=re.S)
    head = ""
    m = re.match(r'\s*(<header class="sayfa-bas">.*?</header>)\n*', inner, re.S)
    if m:
        head, inner = m.group(1), inner[m.end():]
    else:
        m = re.match(r'\s*((?:<p class="muted small">(?:(?!</p>).)*</p>\s*)?<h1>.*?</h1>(?:\s*<p class="lead">.*?</p>)?)\n*',
                     inner, re.S)
        if m:
            head, inner = f'<header class="sayfa-bas">\n{m.group(1)}\n</header>', inner[m.end():]
    m = re.match(r'\s*<div class="govde">\n(.*)\n</div>\s*$', inner, re.S)
    body = m.group(1) if m else inner.strip("\n")
    classes = [c for c in re.findall(r'class="([^"]*)"', main.group(1))[:1] for c in c.split()
               if c not in {"yanli", "genis"}] + list(extra)
    aside = ""
    if side is not None:
        if add_ids:
            body = re.sub(r"<h2>(.*?)</h2>", lambda h: f'<h2 id="{slugify(re.sub(r"<[^>]+>", "", h.group(1)))}">{h.group(1)}</h2>',
                          body)
        items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
        if len(items) >= min_side:
            aside, classes = _side(items, side), classes + ["yanli"]
    if wide:
        classes.append("genis")
    attrs = re.sub(r'\s*class="[^"]*"', "", main.group(1)) + (f' class="{" ".join(dict.fromkeys(classes))}"' if classes else "")
    inner = (head + "\n" if head else "") + aside + f'<div class="govde">\n{body}\n</div>\n'
    return text[:main.start()] + f"<main{attrs}>\n" + inner + text[close.start():]


HEAD_CATI = """<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f9f8f4"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="#141411">
<link rel="stylesheet" href="/style.css?v={v}">
<link rel="stylesheet" href="/ayinedar.css?v={v}">"""


def page(title: str, description: str, path: str, body: str, kind: str = "website", current: str = "",
         extra_head: str = "", robots: str = "", feed: Kind | None = None, side: str | None = None,
         wide: bool = False, extra: tuple[str, ...] = (), en: bool = False, other: str | None = None) -> str:
    """Çatının sayfası (yazılar, dizinler, önizleme). Önizlemede kanonik adres yok. `en`: İngilizce sayfa (S13.20),
    `other`: öbür dildeki karşılığı (dil düğmesi ve hreflang)."""
    feed = feed or KINDS["yenilikler"]
    robots_tag = f'\n<meta name="robots" content="{robots}">' if robots else ""
    canonical = "" if robots else f'\n<link rel="canonical" href="{CATI_BASE}{path}">'
    if other and not robots:
        tr_path, en_path = (other, path) if en else (path, other)
        canonical += (f'\n<link rel="alternate" hreflang="tr" href="{CATI_BASE}{tr_path}">'
                      f'\n<link rel="alternate" hreflang="en" href="{CATI_BASE}{en_path}">')
    return arrange(f"""<!doctype html>
<html lang="{'en' if en else 'tr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{og_block(title, description, path, lang="en" if en else "tr", kind=kind, cati=True)}
<meta name="description" content="{html.escape(description)}">{robots_tag}{canonical}
{HEAD_CATI.format(v=ASSET_VERSION)}
{extra_head}
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script src="/site.js?v={ASSET_VERSION}" defer></script>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
""", nav_cati(current, CATI_BASE + other if other else ("/" if en else "/en/"), en=en), FOOTER_CATI_EN if en else FOOTER_CATI, side=side,
                   wide=wide, add_ids=False, min_side=4, extra=extra)


def _share_card(post: Post) -> str:
    if not post.share:
        return ""
    share = f"{post.share}\n{CATI_BASE}{post.path}"
    return f"""
<section class="card share">
  <h2>Paylaşın</h2>
  <pre>{html.escape(share)}</pre>
  <div class="actions">
    <button class="button" type="button" data-copy="{html.escape(share)}" data-done="Kopyalandı ✓">Metni kopyala</button>
    <a class="button primary" href="https://wa.me/?text={quote(share)}" rel="noopener">WhatsApp'ta paylaş</a>
  </div>
</section>"""


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name


def _preview_banner(post: Post) -> str:
    rel = _rel(post.source) if post.source else post.slug
    when = (f" <strong>{date_tr(post.scheduled)} günü kendiliğinden yayımlanacak.</strong>" if post.scheduled else "")
    return (f'<p class="note preview-banner"><strong>Önizleme: yayımlanmadı.</strong>{when} Bu sayfayı yalnız girişli '
            f"hesaplar görür. Kaynak <code>{rel}</code>; hemen yayımlamak için "
            f"<code>python3 scripts/site-uret.py yayinla {post.kind.key}/{post.slug}</code>.</p>\n")




def post_page(post: Post, preview: bool = False) -> str:
    kind, banner = post.kind, _preview_banner(post) if preview else ""
    path = post.preview_path if preview else post.path
    if kind.key == "calismalar":
        content = cross_links(markdown(post.body))
        meta = f'<time datetime="{post.day.isoformat()}">{post.date_tr}</time>'
        if post.review and post.review != post.day:
            meta += f' · son gözden geçirme <time datetime="{post.review.isoformat()}">{date_tr(post.review)}</time>'
        meta += f" · ≈{post.minutes} dk okuma"
        last = post.review or post.day
        cite = (f"Âyinedâr, «{post.title}», {post.date_tr}"
                + (f" (son gözden geçirme {date_tr(last)})" if last != post.day else "") + f". {CATI_BASE}{post.path}")
        body = f"""<header class="sayfa-bas">
<p class="muted small"><a href="{kind.index}">{kind.title}</a> · {meta}</p>
<h1>{inline(post.title)}</h1>
<p class="lead">{inline(post.summary)}</p>
</header>
{banner}<article class="post study">
{content}
</article>

<section class="card">
  <h2>Bu yazıya atıf</h2>
  <pre>{html.escape(cite)}</pre>
  <div class="actions"><button class="button" type="button" data-copy="{html.escape(cite)}" data-done="Kopyalandı ✓">Atfı kopyala</button></div>
  <p class="small muted">Yanlış ya da eksik gördüğünüz bir yer için: <a href="mailto:destek@ayinedar.org">destek@ayinedar.org</a>.</p>
</section>{_share_card(post)}"""
    else:
        body = f"""<header class="sayfa-bas">
<p class="muted small"><a href="{kind.index}">{kind.title}</a> · <time datetime="{post.day.isoformat()}">{post.date_tr}</time></p>
<h1>{inline(post.title)}</h1>
</header>
{banner}<article class="post">
{cross_links(markdown(post.body))}
</article>
{_share_card(post)}"""
    return page(f"{post.title} · Âyinedâr", post.summary, path, body, kind="article",
                current=kind.index, robots="noindex" if preview else "", feed=kind,
                side="İçindekiler" if kind.key == "calismalar" else None, extra=("yazi",))


def index_page(kind: Kind, posts: list[Post]) -> str:
    items = "\n".join(f"""<article class="post-item">
  <p class="muted small"><time datetime="{p.day.isoformat()}">{p.date_tr}</time>{f" · ≈{p.minutes} dk okuma" if kind.key == "calismalar" and not p.address else ""}</p>
  <h2><a href="{p.path}">{inline(p.title)}</a></h2>
  <p>{inline(p.summary)}</p>
</article>""" for p in posts) or '<p class="muted">Henüz yazı yok.</p>'
    body = f"""<h1>{kind.title}</h1>
<p class="lead">{kind.lead}</p>

{items}"""
    return page(f"{kind.title} · Âyinedâr", kind.description, kind.index, body, current=kind.index, feed=kind,
                extra=("liste",))


def preview_index(drafts: list[Post]) -> str:
    items = "\n".join(f"""<article class="post-item">
  <p class="muted small">{p.kind.title} · taslak{f" · <strong>{date_tr(p.scheduled)} günü yayımlanacak</strong>" if p.scheduled else ""} · <code>{_rel(p.source) if p.source else p.slug}</code></p>
  <h2><a href="{p.preview_path}">{inline(p.title)}</a></h2>
  <p>{inline(p.summary)}</p>
  <p class="small muted">{"" if p.address else f'<a href="{PREVIEW_URL}/duzenle.html#{p.kind.key}/{p.slug}">Düzenle</a> · '}Hemen yayımlamak için: <code>python3 scripts/site-uret.py yayinla {p.kind.key}/{p.slug}</code></p>
</article>""" for p in drafts) or '<p class="muted">Bekleyen taslak yok.</p>'
    body = f"""<h1>Önizleme</h1>
<p class="lead">Yayımlanmamış Yenilikler ve Çalışmalar yazıları, sitedeki görünüşleriyle. Bu sayfayı yalnız girişli hesaplar görür.</p>

{items}"""
    return page("Önizleme · Âyinedâr", "Yayımlanmamış yazılar.", f"{PREVIEW_URL}/", body, robots="noindex")


def rss(kind: Kind, posts: list[Post]) -> str:
    def stamp(d: date) -> str:
        return format_datetime(datetime(d.year, d.month, d.day, 12, tzinfo=timezone.utc))
    items = "\n".join(f"""  <item>
    <title>{html.escape(p.title)}</title>
    <link>{CATI_BASE}{p.path}</link>
    <guid isPermaLink="false">{OLD_BASE}{p.path}</guid>
    <pubDate>{stamp(p.day)}</pubDate>
    <description>{html.escape(p.summary)}</description>
  </item>""" for p in posts)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
<channel>
  <title>Âyinedâr: {kind.title}</title>
  <link>{CATI_BASE}{kind.index}</link>
  <description>{html.escape(kind.description)}</description>
  <language>tr</language>
{items}
</channel>
</rss>
"""


# ---- elle yazılmış sayfalar: Open Graph ve şerit --------------------------------------------------------------

def _between(text: str, start: str, end: str, new: str, anchor: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pattern.search(text):
        return pattern.sub(lambda _: new, text, count=1)
    if anchor not in text:
        raise SystemExit(f"çapa yok: {anchor!r}")
    return text.replace(anchor, anchor + "\n" + new, 1)


# S37 (kullanıcının kararı, 2026-12-31): çatının ana sayfası paylaşılınca kısa açıklama görünür, arama motoru sayfanın
# `description`'ını (kütüphanelerin adlarıyla uzun hâli) okumaya devam eder.
SHARE_DESCRIPTION = {
    "/": "Ücretsiz yapay zekâ sohbeti ve eklentileri. Her alıntı, eserdeki yeri ve kaynağıyla gösterilir.",
    "/en/": "A free AI chat and connectors. Every quotation is shown with its place in the work and its source.",
}


def add_og(path: Path) -> bool:
    original = path.read_text(encoding="utf-8")
    text = original if path.is_relative_to(CATI) else connect_title(original, path)
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    desc = re.search(r'<meta name="description" content="(.*?)">', text, re.S)
    if not title or not desc:
        print(f"atlandı (başlık ya da açıklama yok): {path.relative_to(ROOT)}")
        return False
    lang = re.search(r'<html lang="(\w+)"', text).group(1)
    cati = path.is_relative_to(CATI)
    rel = "/" + path.relative_to(CATI if cati else SITE).as_posix()
    rel = rel[: -len("index.html")] if rel.endswith("index.html") else rel
    shared = (SHARE_DESCRIPTION.get(rel) if cati else None) or html.unescape(desc.group(1))
    block = og_block(html.unescape(title.group(1)), shared, rel, lang, cati=cati)
    new = _between(text, "<!-- og -->", "<!-- /og -->", block, title.group(0))
    if new != original:
        path.write_text(new, encoding="utf-8")
    return new != original


OLD_ICONS = ('<link rel="icon" type="image/png" sizes="256x256" href="/icon.png">\n'
             '<link rel="apple-touch-icon" href="/icon.png">')


def connect_title(text: str, path: Path) -> str:
    """connect.'in sayfa başlığında site adı (S28.8): "Hadis · Âyinedâr · Eklentiler", ana sayfada yalnız ad."""
    name = CONNECT_NAME["en" if path.parent.name == "en" else "tr"]
    text = re.sub(r"<title>Risale-i Nur MCP</title>", f"<title>{name}</title>", text, count=1)
    return re.sub(r"(<title>.*?) · Risale-i Nur MCP</title>", lambda m: f"{m.group(1)} · {name}</title>", text, count=1)


def canonical(text: str, path: Path) -> str:
    """Sayfanın kanonik adresi açıklamanın ardına yazılır (noindex ve 404 sayfasında yazılmaz, eskisi silinir)."""
    cati = path.is_relative_to(CATI)
    rel = "/" + path.relative_to(CATI if cati else SITE).as_posix()
    rel = rel[: -len("index.html")] if rel.endswith("index.html") else rel
    tag = f'<link rel="canonical" href="{CATI_BASE if cati else BASE}{rel}">'
    text = re.sub(r'\n<link rel="canonical" href="[^"]*">', "", text)
    if not re.search(r'<meta name="robots" content="[^"]*noindex', text) and path.name != "404.html":
        text = re.sub(r'(<meta name="description" content="[^"]*">)', lambda m: m.group(1) + "\n" + tag, text,
                      count=1)
    return text


# S28.9: connect.'in sekme simgesi de saydam olsun. favicon.ico ve icon.png dosyaları değişmez (eski yeşil simge:
# Claude özel eklentinin simgesini Google s2'den risalemcp.com'un simgesiyle alır), yalnız bağlantılar: ICO 32x32
# olunca tarayıcı saydam SVG'yi seçer, 256 piksellik PNG bağlantısı kalkar (ekran simgesi icon.png'de kalır).
CONNECT_ICONS = ('<link rel="icon" href="/favicon.ico" sizes="32x32">\n'
                 '<link rel="icon" href="/tasarim/simge/sekme.svg" type="image/svg+xml">\n'
                 '<link rel="apple-touch-icon" href="/icon.png">')


# S13.20 (kullanıcının isteği, 2026-12-14: "dili tarayıcıdan alma işini bütün sayfaların yapmasını istiyorum"): sohbet
# gibi. Türkçe sayfanın öbür dildeki karşılığı (`hreflang="en"`) varsa başında küçük bir satır: okuyucu dil seçmediyse
# ve tarayıcının ilk dili Türkçe değilse İngilizce karşılığa gider. Seçim sohbetle ortak `dil` çerezindedir
# (kullanıcının kararı, 2026-12-14; `ayinedar.org` altında alan adının tamamında; TR/EN düğmesi `site.js`'te yazar,
# sohbetin Ayarlar › Dil'i de; ayrıntı `src/risale_mcp/dil.py` başında). İngilizce sayfalar yönlendirmez (`/en/` adresi her zaman İngilizce, sohbetteki gibi). Botlar yönlendirilmez
# (`dil.BOT` ile aynı). Karşılığı olmayan sayfa (Yenilikler, Çalışmalar) Türkçe kalır.
LANG_BOT = "bot|crawl|spider|slurp|facebookexternalhit|embedly|preview|lighthouse"
LANG_SCRIPT = re.compile(r'<script data-dil>.*?</script>\n?', re.S)
THEME_SCRIPT = re.compile(r'<script>try\{var t=localStorage\.getItem\("theme"\).*?</script>\n?', re.S)


def lang_redirect(text: str, en_href: str | None) -> str:
    """Türkçe sayfanın başındaki dil satırı (temanın satırının ardında); karşılığı yoksa satır kalkar."""
    text = LANG_SCRIPT.sub("", text)
    if not en_href:
        return text
    line = ('<script data-dil>try{var d=(document.cookie.match(/(?:^|;\\s*)dil=(tr|en)(?:;|$)/)||[])[1],'
            'l=(navigator.languages&&navigator.languages[0])'
            '||navigator.language||"";if(d!=="tr"&&(d==="en"||l&&!/^tr\\b/i.test(l))&&!/' + LANG_BOT
            + '/i.test(navigator.userAgent))location.replace(' + json.dumps(en_href)
            + '+location.search+location.hash)}catch(e){}</script>\n')
    m = THEME_SCRIPT.search(text)
    if m:
        return text[:m.end()] + ("" if m.group().endswith("\n") else "\n") + line + text[m.end():]
    return text.replace("</head>", line + "</head>", 1)


def connect_head(text: str) -> str:
    return text.replace('<link rel="icon" href="/favicon.ico" sizes="any">\n' + OLD_ICONS, CONNECT_ICONS)


def cati_head(text: str, path: Path) -> str:
    """Çatının sayfasının başı: Âyinedâr simgeleri, `ayinedar.css`, başlığın soneki, kanonik adres (noindex değilse).
    Başka betiğin ürettiği sayfa da (isarat-usul) böyle düzelir."""
    # S28.8: ICO `sizes="any"` olunca Chromium tabanlı tarayıcılar (Brave) saydam SVG yerine kum zeminli ICO'yu seçiyor
    text = text.replace('<link rel="icon" href="/favicon.ico" sizes="any">', '<link rel="icon" href="/favicon.ico" sizes="32x32">')
    text = text.replace(OLD_ICONS, '<link rel="icon" href="/icon.svg" type="image/svg+xml">\n'
                                   '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
                                   '<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f9f8f4"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="#141411">')
    text = re.sub(r"(<title>.*?) · Risale-i Nur MCP</title>", r"\1 · Âyinedâr</title>", text, count=1)
    if "/ayinedar.css" not in text:
        text = re.sub(r'(<link rel="stylesheet" href="/style.css\?v=\d+">)',
                      lambda m: m.group(1) + f'\n<link rel="stylesheet" href="/ayinedar.css?v={ASSET_VERSION}">', text,
                      count=1)
    return canonical(text, path)


# Logonun kalemi (S28.2, data/interim/ayinedar-logo/s28-16px/tur10/ortak.py `rays(7, 19, 38, 48, 11.5, 8, 1.6)`):
# yedi kitap aynanın çevresinde, her biri sabit açılı kamış kalemin darbesi gibi; kalınlık kitabın yönüne göre değişir.
LOGO_PEN = {"r0": 19, "nib_w": 11.5, "hair": 1.6, "nib_deg": -38}


def logo_books() -> list[tuple[float, float]]:
    """Kitapların açısı (derece) ve dış yarıçapı, logonun çizildiği formülle (tohum 8, sapma ±0,09 radyan)."""
    rnd = random.Random(8)
    out = []
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.09, 0.09) + math.radians(-90)
        out.append((math.degrees(a), rnd.uniform(38, 48)))
    return out


def book_path(deg: float, r1: float, text_fade: bool = False) -> str:
    """Bir kitabın yolu: kalemin dörtgeni ve kapak yazıları (evenodd delik). site.js'teki `drawBook` bunun aynısıdır.
    `text_fade`: dönerken yazı eşikte birden belirmesin, eğiklik 0,58–0,645 arasında büyüsün (eşiğin altında kalır,
    duran logo değişmez)."""
    pen = LOGO_PEN
    a = math.radians(deg)
    nib = math.radians(pen["nib_deg"])
    nx, ny = pen["nib_w"] / 2 * math.cos(nib), pen["nib_w"] / 2 * math.sin(nib)
    p0 = (50 + pen["r0"] * math.cos(a), 50 + pen["r0"] * math.sin(a))
    p1 = (50 + r1 * math.cos(a), 50 + r1 * math.sin(a))
    ex, ey = nx + pen["hair"] / 2 * -math.sin(a), ny + pen["hair"] / 2 * math.cos(a)
    pts = [(p0[0] - ex, p0[1] - ey), (p1[0] - ex, p1[1] - ey), (p1[0] + ex, p1[1] + ey), (p0[0] + ex, p0[1] + ey)]
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
    perp = abs(ex * -math.sin(a) + ey * math.cos(a)) * 2
    skew = perp / (2 * math.hypot(ex, ey))
    if text_fade:
        k = min(1, max(0, (perp - 3.8) / 0.4)) * min(1, max(0, (skew - 0.58) / 0.065))
    else:
        k = 1.0 if perp > 4.2 and skew > 0.62 else 0.0
    if k <= 0:
        return d

    def at(s_: float, t: float) -> tuple[float, float]:
        return p0[0] + (p1[0] - p0[0]) * s_ + ex * t, p0[1] + (p1[1] - p0[1]) * s_ + ey * t

    for s_, t, w in ((0.76, 0.42, 0.75), (0.68, 0.26, 0.6)):
        (x1, y1), (x2, y2), w = (round(v, 2) for v in at(s_, -t * k)), (round(v, 2) for v in at(s_, t * k)), w * k
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1e-9
        hx, hy, r = -dy / n * w / 2, dx / n * w / 2, w / 2
        d += (f" M{x1 + hx:.2f},{y1 + hy:.2f} L{x2 + hx:.2f},{y2 + hy:.2f} A{r:.3f},{r:.3f} 0 0 0 {x2 - hx:.2f},{y2 - hy:.2f} "
              f"L{x1 - hx:.2f},{y1 - hy:.2f} A{r:.3f},{r:.3f} 0 0 0 {x1 + hx:.2f},{y1 + hy:.2f} Z")
    return d


def live_logo(glint: bool = True) -> str:
    """Ana sayfanın "Nasıl çalışır" bandındaki canlanan logo (S28.7, G; S28.8): tasarim/simge/simge-acik.svg'nin satır
    içi hâli. Kitaplar sırayla açılır (`.kt`, sırası --i), aynanın içinde parıltı gezer, sonra kitaplar aynanın
    çevresinde döner: ayna durur, her kitap bulunduğu açıda aynı kalemle yeniden çizilir (site.js; açı ve boy
    `data-a`, `data-r`, kalem `data-kalem`). Ekrana girene kadar bekler (site.js `basla`). Renkleri CSS verir.
    `glint=False`: sohbetin yeni konuşmasındaki, parıltısız ve çok daha yavaş dönen (S38, sohbet.js `orbit`)."""
    svg = (ROOT / "tasarim" / "simge" / "simge-acik.svg").read_text(encoding="utf-8").strip()
    books = iter(enumerate(logo_books(), 1))

    def mark(m: re.Match) -> str:
        i, (deg, r1) = next(books)
        if book_path(deg, r1) != m.group(1):    # logo dosyası formülden ayrıldıysa dönen kitaplar ondan farklı olurdu
            raise SystemExit(f"canlı logo: {i}. kitap simge-acik.svg'deki çizimle tutmuyor")
        return f'<path class="kt" style="--i:{i}" data-a="{deg:.4f}" data-r="{r1:.4f}" fill-rule="evenodd" d="{m.group(1)}"'

    svg = re.sub(r'<path fill="#4b5a2a" fill-rule="evenodd" d="([^"]+)"', mark, svg)
    mirror = re.search(r'<polygon points="([^"]+)"', svg).group(1)
    shine = "</svg>" if not glint else (f'<clipPath id="aynakes"><polygon points="{mirror}"/></clipPath><g clip-path="url(#aynakes)">'
             '<rect class="parilti" x="20" y="20" width="10" height="60" fill="#fff" opacity=".75"/></g></svg>')
    pen = " ".join(str(LOGO_PEN[k]) for k in ("r0", "nib_w", "hair", "nib_deg"))
    svg = re.sub(r'\s*width="100" height="100"', f' class="canli" data-kalem="{pen}" aria-hidden="true"', svg, count=1)
    return svg.replace("</svg>", shine)


def fill_live_logo(path: Path, glint: bool = True) -> bool:
    text = path.read_text(encoding="utf-8")
    new = re.sub(r"<!-- simge-canli -->.*?<!-- /simge-canli -->",
                 lambda _: f"<!-- simge-canli -->{live_logo(glint)}<!-- /simge-canli -->", text, flags=re.S)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def frame(path: Path, current: str | None = None) -> bool:
    """Türkçe elle yazılmış sayfanın menüsünü ve alt bilgisini ortak biçimle yeniden yazar."""
    text = path.read_text(encoding="utf-8")
    if path.is_relative_to(CATI):
        en = path.parent.name == "en"
        alt = re.search(rf'<link rel="alternate" hreflang="{"tr" if en else "en"}" href="([^"]+)">', text)
        cur = CURRENT_CATI_EN if en else CURRENT_CATI
        here = current if current is not None else cur.get(path.name, "")
        nav = nav_cati(here, alt.group(1) if alt else ("/" if en else "/en/"), en=en)
        footer = FOOTER_CATI_EN if en else FOOTER_CATI
    elif path.parent.name == "en":
        tr = re.search(r'<link rel="alternate" hreflang="tr" href="([^"]+)">', text)
        nav, footer = nav_en(CURRENT_EN.get(path.name, ""), tr.group(1) if tr else "/"), FOOTER_EN
    else:
        en = re.search(r'<link rel="alternate" hreflang="en" href="([^"]+)">', text)
        here = current if current is not None else CURRENT.get(path.name, "")
        nav, footer = nav_html(here, en.group(1) if en else "/en/"), FOOTER
    lang = "en" if path.parent.name == "en" else "tr"
    # sayfanın alt bilgisi satır başındadır; alıntının içindeki kaynak satırı (`<blockquote>…<footer>`, d1-okur) değil
    new = arrange(text, nav, footer, side=LABELS[lang][3] if path.name in SIDE_PAGES else None,
                  wide=path.name in WIDE_PAGES,
                  extra=("plugin-page",) if path.name in PLUGIN_PAGES and not path.is_relative_to(CATI) else ())
    new = re.sub(r"(/(?:style|ayinedar)\.css|/site\.js)\?v=\d+", lambda m: f"{m.group(1)}?v={ASSET_VERSION}", new)
    new = cati_head(new, path) if path.is_relative_to(CATI) else canonical(connect_head(new), path)
    en_alt = re.search(r'<link rel="alternate" hreflang="en" href="([^"]+)">', new) if lang == "tr" else None
    # karşılığı olmayan sayfanın (çatının belgeleri, 404) `hreflang`'ı İngilizce ana sayfadır: oraya yönlendirilmez
    if en_alt and path.name != "index.html" and re.fullmatch(r"(?:https://ayinedar\.org)?/en/", en_alt.group(1)):
        en_alt = None
    new = lang_redirect(new, en_alt.group(1) if en_alt else None)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


ROBOTS = '<meta name="robots" content="noindex">'


def set_noindex(path: Path, on: bool) -> bool:
    """`adres`li Çalışmalar kaydının sayfası: taslakken `noindex`, yayımlanınca değil."""
    text = path.read_text(encoding="utf-8")
    if on and ROBOTS not in text:
        new = text.replace('<meta name="description"', ROBOTS + '\n<meta name="description"', 1)
    elif not on:
        new = text.replace(ROBOTS + "\n", "").replace(ROBOTS, "")
    else:
        new = text
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def address_file(address: str) -> Path:
    rel = address.lstrip("/")
    return CATI / (rel + "index.html" if rel.endswith("/") or not rel else rel)


def _about(n: int) -> str:
    """Yuvarlak sayı: 131.224 -> "131 bin", 6.236 -> "6.236"."""
    return f"{round(n / 1000)} bin" if n >= 20000 else f"{n:,}".replace(",", ".")


def numbers() -> dict[str, str]:
    import sqlite3
    out: dict[str, str] = {}
    dist = ROOT / "data" / "dist"
    if (db := dist / "genel" / "risale.db").exists():
        c = sqlite3.connect(db)
        rows = dict(((o, (w, s)) for o, w, s in c.execute(
            "select w.group_name = 'osmanlica', count(distinct w.slug), count(s.id) from works w "
            "left join sentences s on s.work = w.slug where w.built = 1 group by 1")))
        out |= {"risale_eser": str(rows[0][0]), "risale_cumle": _about(rows[0][1]),
                "osmanlica_cilt": str(rows[1][0]),
                "ayet": _about(c.execute("select count(*) from quran_ayahs").fetchone()[0])}
    if (db := dist / "tefsir" / "risale.db").exists():
        c = sqlite3.connect(db)
        out |= {"tefsir_eser": str(c.execute("select count(*) from works where built = 1").fetchone()[0]),
                "tefsir_cumle": _about(c.execute("select count(*) from sentences").fetchone()[0])}
    if (db := dist / "klasik" / "risale.db").exists():
        c = sqlite3.connect(db)
        out |= {"klasik_eser": str(c.execute("select count(*) from works where built = 1").fetchone()[0])}
    if (db := dist / "hadis" / "hadis.db").exists():
        c = sqlite3.connect(db)
        out |= {"hadis_kitap": str(c.execute("select count(*) from lib_books").fetchone()[0]),
                "hadis_sayi": _about(c.execute("select count(*) from lib_units").fetchone()[0])}
    for key, value in list(out.items()):         # İngilizce: "131 bin" -> "131,000", "6.236" -> "6,236"
        out[key + "_en"] = value.replace(" bin", ",000").replace(".", ",")
    return out


# ---------------------------------------------------------------- S27: kütüphane sayfası

# Kullanıcının kararı (2026-12-11): ayinedar.org'da katalogdan üretilen tek sayfa: her kütüphane, her eser, müellifi,
# vefatı, dili ve kaynağı; çatının ve connect.'in sayı kartları ilgili bölüme bağlanır. Liste sunucularda gerçekten
# olandır: profillerin kurulmuş veritabanları (`data/dist/`; `works.built`, hadiste `lib_books`), eksik bilgi
# katalogdan (mezhep, izin etiketi). Vefat yılı tahmin edilmez: OpenITI kimliğinin başındaki hicrî yıldan (kaynağın
# verisi, `0256Bukhari.Sahih`), Elmalılı'nınki `catalog.tefsir.DIED`'dan; bulunamazsa boş. Veritabanlarından biri yoksa
# sayfa olduğu gibi kalır.
LIBRARY_PAGE = CATI / "kutuphane.html"
LANGS = {"tr": "Türkçe", "ar": "Arapça", "os": "Osmanlıca"}
RISALE_GROUPS = [("ana-cilt", "Ana ciltler"), ("mecmua", "Mecmualar"), ("eski-said", "Eski Said dönemi eserleri"),
                 ("hizb", "Hizbler ve dualar"), ("osmanlica", "Osmanlıca ciltler (Envar baskısı)")]
KLASIK_GROUPS = [("belagat", "Belâgat, dil ve terim"), ("kelam", "Kelâm ve akâid"), ("tasavvuf", "Tasavvuf ve ahlâk"),
                 ("siyer", "Siyer"), ("fikih", "Fıkıh ve usûl")]
LIBRARY_PAGE_EN = CATI / "en" / "library.html"
LANGS_EN = {"tr": "Turkish", "ar": "Arabic", "os": "Ottoman Turkish"}
RISALE_GROUPS_EN = [("ana-cilt", "Main volumes"), ("mecmua", "Compilations (mecmua)"),
                    ("eski-said", "Works of the Old Said period"), ("hizb", "Hizbs and prayers"),
                    ("osmanlica", "Volumes in Ottoman script (Envar edition)")]
KLASIK_GROUPS_EN = [("belagat", "Rhetoric, language and terms"), ("kelam", "Theology and creed"),
                    ("tasavvuf", "Sufism and ethics"), ("siyer", "The Prophet's life (siyar)"),
                    ("fikih", "Law and its principles")]
MADHHAB_EN = {"Hanefî": "Hanafi", "Şâfiî": "Shafi'i", "Mâlikî": "Maliki", "Hanbelî": "Hanbali"}
OPENITI_DIED = re.compile(r"(\d{4})[A-Za-z]+\.[A-Za-z]")


def _died(*texts: str | None) -> int | None:
    for text in texts:
        if text and (m := OPENITI_DIED.search(text)):
            return int(m.group(1))
    return None


def _table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<div class="table-wrap"><table class="kutuphane">\n<thead><tr>{th}</tr></thead>\n<tbody>\n{body}\n'
            "</tbody></table></div>")


def library_page(en: bool = False) -> str | None:
    """Kütüphane sayfası; `en` (S13.20): aynı tablolar İngilizce başlıklarla (`en/library.html`). Eser ve kişi adları
    kütüphanedeki gibi kalır."""
    import sqlite3
    dist = ROOT / "data" / "dist"
    dbs = {k: dist / k / ("hadis.db" if k == "hadis" else "risale.db") for k in ("genel", "tefsir", "klasik", "hadis")}
    if not all(db.exists() for db in dbs.values()):
        return None
    sys.path.insert(0, str(ROOT / "src"))
    from risale_mcp.catalog import WORKS
    from risale_mcp.catalog.permissions import SOURCE_LABELS
    from risale_mcp.catalog.tefsir import DIED
    madhhab = {w.slug: w.madhhab for w in WORKS}
    esc = html.escape

    def T(tr: str, english: str) -> str:
        return english if en else tr

    def count(n: int) -> str:
        return (f"{n:,}" if n < 20000 else f"{round(n / 1000) * 1000:,}") if en else _about(n)

    def number(n: int) -> str:
        return f"{n:,}" if en else f"{n:,}".replace(",", ".")

    langs = LANGS_EN if en else LANGS

    def source(permission: str | None) -> str:
        return esc(SOURCE_LABELS.get(permission or "", permission or ""))

    def works(profile: str) -> list[sqlite3.Row]:
        c = sqlite3.connect(dbs[profile])
        c.row_factory = sqlite3.Row
        return c.execute("SELECT w.*, (SELECT COUNT(*) FROM sentences s WHERE s.work = w.slug) AS n FROM works w "
                         "WHERE w.built = 1 ORDER BY w.ord").fetchall()

    def died(row: sqlite3.Row) -> str:            # tefsirde katalog önce: sıra ondan (Celâleyn: Mahallî 864)
        year = DIED.get(row["slug"]) or _died(row["edition"])
        return str(year) if year else ""

    # Risale-i Nur
    risale = works("genel")
    main = [r for r in risale if r["group_name"] != "osmanlica"]
    parts = []
    for key, title in (RISALE_GROUPS_EN if en else RISALE_GROUPS):
        rows = []
        for r in (r for r in risale if r["group_name"] == key):
            note = []
            if r["authority"] == "baskasi":
                note.append(T("Müellifin değildir", "Not the author's"))
            if r["translation"]:
                note.append(f"{T('Tercüme', 'Translation')}: {esc(r['translator'])}" if r["translator"]
                            else T("Tercümedir", "A translation"))
            elif r["language"] == "ar" and r["authority"] == "muellif" and key == "eski-said":   # Türkçesi de var
                note.append(T("Aslı Arapça", "Written in Arabic"))
            if r["compiler"]:
                note.append(f"{T('Derleyen', 'Compiled by')}: {esc(r['compiler'])}")
            rows.append([esc(r["title"]), langs.get(r["language"], r["language"]), ", ".join(note),
                         source(r["permission"])])
        if rows:
            parts.append(f"<h3>{title}</h3>\n" + _table([T("Eser", "Work"), T("Dil", "Language"), T("Not", "Note"),
                                                          T("Kaynak", "Source")], rows))
    n_main, n_os, n_sent = len(main), len(risale) - len(main), count(sum(r["n"] for r in main))
    risale_html = (T(f"<p>Bediüzzaman Said Nursî'nin eserleri: {n_main} eser, yaklaşık {n_sent} cümle, ayrıca {n_os} "
                     "Osmanlıca cilt. Sohbette ve Risale-i Nur eklentisinde. Her cümlenin kalıcı bir adresi vardır, "
                     "cevaplar alıntıyı bu adresle gösterir. Osmanlıca ciltler Türkçe metnin Envar baskısıdır, aramada "
                     "ayrıca bakılır.</p>",
                     f"<p>The works of Bediüzzaman Said Nursî: {n_main} works, about {n_sent} sentences, and {n_os} "
                     "volumes in Ottoman script. In the chat and in the Risale-i Nur connector. Every sentence has a "
                     "permanent address, and answers show each quotation with it. The Ottoman volumes are the Envar "
                     "edition of the Turkish text and are searched separately. The texts are in their original "
                     "Turkish (and Arabic): answers quote them as they are and explain them in English.</p>")
                   + "\n" + "\n".join(parts))

    # Tefsir
    tefsir = works("tefsir")
    rows = [[esc(r["title"]), esc(r["author"] or ""), died(r), langs.get(r["language"], r["language"]),
             source(r["permission"])] for r in sorted(tefsir, key=lambda r: DIED.get(r["slug"], 9999))]
    n, sent = len(tefsir), count(sum(r["n"] for r in tefsir))
    tefsir_html = (T(f"<p>{n} tefsir, müelliflerinin vefat sırasıyla, yaklaşık {sent} cümle ve parça. Tefsir "
                     "eklentisinde ve sohbette. Bir âyette tefsirlerin ilgili yeri bu sırayla gelir.</p>",
                     f"<p>{n} works of tafsir, in the order of their authors' death, about {sent} sentences and "
                     "parts. In the Tafsir connector and in the chat. For a verse, the tafsirs' places come in this "
                     "order.</p>")
                   + "\n" + _table([T("Eser", "Work"), T("Müellif", "Author"), T("Vefat (hicrî)", "Died (AH)"),
                                     T("Dil", "Language"), T("Kaynak", "Source")], rows))

    # Hadis
    c = sqlite3.connect(dbs["hadis"])
    books = c.execute("SELECT key, title, author, source, units FROM lib_books ORDER BY ord").fetchall()
    rows = []
    for key, title, author, src, units in books:
        info = json.loads(src or "{}")
        year = _died(info.get("file"), info.get("path"))
        label = "OpenITI" if info.get("site") == "openiti" or str(info.get("name", "")).startswith("OpenITI") else ""
        shown = str(year or "") + (T(" (tertip edenin)", " (the arranger's)") if year and "tertip" in (author or "")
                                   else "")
        rows.append([esc(title), esc(author or info.get("author") or ""), shown, number(units), label])
    n, reports = len(books), count(sum(b[4] for b in books))
    hadis_html = (T(f"<p>{n} kitap, yaklaşık {reports} rivayet. Hadis eklentisinde ve sohbette. Rivayetlerin dereceleri "
                    "yalnız kaynağın verdiği, âlimin adıyla gösterilir, yapay zekâ hüküm vermez.</p>",
                    f"<p>{n} books, about {reports} reports. In the Hadith connector and in the chat. Grades are shown "
                    "only as the source gives them, with the scholar's name. The AI does not rule on a report.</p>")
                  + "\n" + _table([T("Kitap", "Book"), T("Müellif", "Author"), T("Vefat (hicrî)", "Died (AH)"),
                                    T("Rivayet", "Reports"), T("Kaynak", "Source")], rows))

    # Klasik eserler
    klasik = works("klasik")
    parts = []
    for key, title in (KLASIK_GROUPS_EN if en else KLASIK_GROUPS):
        group = [r for r in klasik if r["group_name"] == key]
        if not group:
            continue
        fikih = key == "fikih"
        head = ([T("Eser", "Work"), T("Müellif", "Author"), T("Vefat (hicrî)", "Died (AH)")]
                + ([T("Mezhep", "School")] if fikih else []) + [T("Kaynak", "Source")])
        rows = [[esc(r["title"]), esc(r["author"] or ""), died(r)]
                + ([esc(MADHHAB_EN.get(m, m) if en and (m := madhhab.get(r["slug"]) or "") else
                        madhhab.get(r["slug"]) or "")] if fikih else [])
                + [source(r["permission"])] for r in group]
        parts.append(f"<h3>{title}</h3>\n" + _table(head, rows))
    klasik_html = (T(f"<p>{len(klasik)} eser, ilimlerine göre. Klasik eserler eklentisinde ve sohbette. Fıkıh "
                     "kitaplarının cevabı kitabın mezhebiyle verilir, hüküm ya da tercih yapılmaz.</p>",
                     f"<p>{len(klasik)} works, by field. In the Classical Works connector and in the chat. An answer "
                     "from a law book is given with the book's school, without a ruling or a preference.</p>")
                   + "\n" + "\n".join(parts))

    c = sqlite3.connect(dbs["genel"])
    ayat = number(c.execute("SELECT COUNT(*) FROM quran_ayahs").fetchone()[0])
    kuran_html = T(f"<p>{ayat} âyet, bütün eklentilerin ve sohbetin ortak adresi. Arapça metin ve Türkiye Diyanet Vakfı "
                   "meali tanzil.net'ten. Sohbette varsayılan görüntü Türk hattıdır (risaleoku.com'un Kur'ân'ı, "
                   "Tanzil'le denetlenmiş).</p>",
                   f"<p>{ayat} verses, the common address of all the connectors and the chat. The Arabic text and the "
                   "Türkiye Diyanet Vakfı translation (Turkish) are from tanzil.net. The chat shows the Turkish script "
                   "by default (risaleoku.com's Qur'an, checked against Tanzil). There is no English translation of the "
                   "Qur'an in the library yet.</p>")

    if en:
        body = f"""<h1>Library</h1>
<p class="lead">All the works the chat and the connectors read. The list is generated from the library's catalogue
and updates itself when a work is added.</p>
<p class="small">Sections: <a href="#risale">Risale-i Nur</a> · <a href="#kuran">The Qur'an</a> ·
<a href="#tefsir">Tafsir</a> · <a href="#hadis">Hadith</a> · <a href="#klasik">Classical works</a>. The permissions
and licences of the sources are on the <a href="/belgeler.html#kaynaklar" lang="tr">Belgeler</a> page (in Turkish).
OpenITI's texts are licensed CC BY-NC-SA 4.0.</p>

<h2 id="risale">The Risale-i Nur Collection</h2>
{risale_html}

<h2 id="kuran">The Qur'an</h2>
{kuran_html}

<h2 id="tefsir">Tafsir</h2>
{tefsir_html}

<h2 id="hadis">Hadith</h2>
{hadis_html}

<h2 id="klasik">Classical works</h2>
{klasik_html}"""
        return page("Library · Âyinedâr", "All the works Âyinedâr's chat and connectors read: the Risale-i Nur, the "
                    "Qur'an, tafsir, hadith and classical works, with their authors, dates, languages and sources.",
                    "/en/library.html", body, current="/en/library.html", side="On this page", wide=True, en=True,
                    other="/kutuphane.html")

    body = f"""<h1>Kütüphane</h1>
<p class="lead">Sohbetin ve eklentilerin okuduğu eserlerin tamamı. Liste kütüphanenin kataloğundan üretilir, eser
eklenince kendiliğinden güncellenir.</p>
<p class="small">Bölümler: <a href="#risale">Risale-i Nur</a> · <a href="#kuran">Kur'ân-ı Kerîm</a> ·
<a href="#tefsir">Tefsir</a> · <a href="#hadis">Hadis</a> · <a href="#klasik">Klasik eserler</a>. Kaynakların
izinleri ve lisansları <a href="/belgeler.html#kaynaklar">Belgeler</a> sayfasındadır. OpenITI'nin metinleri
CC BY-NC-SA 4.0 lisanslıdır.</p>

<h2 id="risale">Risale-i Nur Külliyatı</h2>
{risale_html}

<h2 id="kuran">Kur'ân-ı Kerîm</h2>
{kuran_html}

<h2 id="tefsir">Tefsir</h2>
{tefsir_html}

<h2 id="hadis">Hadis</h2>
{hadis_html}

<h2 id="klasik">Klasik eserler</h2>
{klasik_html}"""
    return page("Kütüphane · Âyinedâr", "Âyinedâr'ın sohbetinin ve eklentilerinin okuduğu bütün eserler: Risale-i Nur, "
                "Kur'ân, tefsir, hadis ve klasik eserler, müellifleri, vefatları, dilleri ve kaynaklarıyla.",
                "/kutuphane.html", body, current="/kutuphane.html", side="Bu sayfada", wide=True,
                other="/en/library.html")


def fill_numbers(path: Path, values: dict[str, str]) -> bool:
    text = path.read_text(encoding="utf-8")
    def put(m: re.Match) -> str:
        return f"<!-- sayi:{m.group(1)} -->{values.get(m.group(1), m.group(2))}<!-- /sayi -->"
    new = re.sub(r"<!-- sayi:(\w+) -->(.*?)<!-- /sayi -->", put, text)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def latest_list(posts: list[Post], base: str = "", cards: bool = False) -> str:
    if cards:   # ana sayfalar (S28.7): üç kart
        items = "\n".join(f'  <a class="haber" href="{base}{p.path}"><time datetime="{p.day.isoformat()}">{p.date_tr}</time>'
                          f"<h3>{inline(p.title)}</h3><p>{inline(p.summary)}</p></a>" for p in posts[:3])
        return f'<!-- son-yenilikler -->\n<div class="haberler">\n{items}\n</div>\n<!-- /son-yenilikler -->'
    items = "\n".join(f'  <li><a href="{base}{p.path}">{inline(p.title)}</a> <span class="muted small">· {p.date_tr}</span>'
                      f"<br><span class=\"small\">{inline(p.summary)}</span></li>" for p in posts[:3])
    return f'<!-- son-yenilikler -->\n<ul class="news">\n{items}\n</ul>\n<!-- /son-yenilikler -->'


def sitemap(pages: list[Path], posts: list[Post], cati: bool) -> str:
    root, base, urls = (CATI, CATI_BASE, []) if cati else (SITE, BASE, [])
    for page_path in pages:
        rel = "/" + page_path.relative_to(root).as_posix()
        urls.append(rel[: -len("index.html")] if rel.endswith("index.html") else rel)
    if cati:
        urls += [k.index for k in KINDS.values() if k.index not in NAV_HIDDEN] + [p.path for p in posts]
    body = "\n".join(f"  <url><loc>{base}{u}</loc></url>" for u in dict.fromkeys(urls))
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{body}\n</urlset>\n")


def latest_strip(post: Post, base: str = "", chip: bool = False) -> str:
    if chip:    # ana sayfalar (S28.7): başlığın üstünde çip
        return (f'<!-- son-yenilik -->\n<a class="yeni" href="{base}{post.path}"><b>Yeni</b> {inline(post.title)}</a>\n'
                "<!-- /son-yenilik -->")
    return (f'<!-- son-yenilik -->\n<p class="note small"><strong>Yeni:</strong> <a href="{base}{post.path}">'
            f"{inline(post.title)}</a> · {post.date_tr}</p>\n<!-- /son-yenilik -->")


def _target(root: Path, href: str) -> Path:
    target = root / href.lstrip("/")
    return target / "index.html" if href.endswith("/") else target


def cross_links(body: str) -> str:
    """Yazının çatıda olmayan ama eklentilerin sitesinde olan iç bağlantısı (eklenti sayfaları, kurulum) tam adres
    (`connect.`) olur."""
    def fix(m: re.Match) -> str:
        href = m.group(1)
        path = href.split("#", 1)[0].split("?", 1)[0]
        owned = path.startswith(tuple(f"/{k}" for k in KINDS)) or path.startswith("/isarat-usul") or path == "/"
        if not owned and path and _target(SITE, path).exists() and not _target(CATI, path).exists():
            return f'href="{BASE}{href}"'
        return m.group(0)
    return re.sub(r'href="(/[^"]*)"', fix, body)


def broken_links(text: str, root: Path = CATI) -> list[str]:
    """Sayfadaki iç bağlantılardan sitesinde karşılığı olmayanlar (önizleme ve girişli bölüm sayılmaz)."""
    bad = []
    for href in re.findall(r'href="(/[^"#?]*)', text):
        if href.startswith((PREVIEW_URL + "/", "/taslak/", "/oku/")) or href in ("/",):
            continue
        target = root / href.lstrip("/")
        if href.endswith("/"):
            target = target / "index.html"
        if not target.exists():
            bad.append(href)
    return sorted(set(bad))




# ---- ana akış -------------------------------------------------------------------------------------------------

def _old_posts(say) -> None:
    """S13.15.6: yazılar çatıya taşındı; site/'taki eski kopyaları silinir (adresleri Caddy 308 ile çatıya gönderir)."""
    for key in KINDS:
        for old in [SITE / f"{key}.html", SITE / f"{key}.xml", *sorted((SITE / key).glob("*.html"))]:
            if old.exists():
                old.unlink()
                say(f"silindi (çatıya taşındı): {old.relative_to(ROOT)}")
        if (SITE / key).is_dir() and not any((SITE / key).iterdir()):
            (SITE / key).rmdir()


def handmade_pages(root: Path) -> list[Path]:
    """Elle yazılmış sayfalar (yazıların dizinleri hariç), kök ve en/."""
    return [p for p in sorted(root.glob("*.html")) + sorted((root / "en").glob("*.html"))
            if p.name not in {f"{k}.html" for k in KINDS}]


def build(quiet: bool = False) -> dict[str, list[Post]]:
    say = (lambda *_: None) if quiet else print
    everything = {key: read_posts(kind) for key, kind in KINDS.items()}
    published = {key: [p for p in posts if not p.draft] for key, posts in everything.items()}
    drafts = [p for posts in everything.values() for p in posts if p.draft]
    NAV_HIDDEN.clear()
    NAV_HIDDEN.update(k.index for key, k in KINDS.items() if not published[key])
    _old_posts(say)
    for src in sorted(TASARIM.rglob("*")):               # ortak tasarım: renkler, yazı tipleri, logo (S28.4)
        if src.is_dir() or src.name == "ornek.html":
            continue
        for site in (SITE, CATI, SOHBET_ASSETS):
            dst = site / "tasarim" / src.relative_to(TASARIM)
            if not dst.exists() or dst.read_bytes() != src.read_bytes():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
                say(f"kopyalandı: tasarim/{src.relative_to(TASARIM)} → {site.relative_to(ROOT)}/")
    style = SITE / "style.css"                            # ortak tasarımın @import'u da aynı sürümle (S28.8)
    css_text = style.read_text(encoding="utf-8")
    new_css = re.sub(r'(@import url\("/tasarim/ayinedar\.css)\?v=\d+', rf"\g<1>?v={ASSET_VERSION}", css_text, count=1)
    if new_css != css_text:
        style.write_text(new_css, encoding="utf-8")
        say(f"style.css: tasarim/ayinedar.css sürümü {ASSET_VERSION}")
    for rel in SHARED:                                    # çatının ortak stil, betik ve yazı tipi: site/'tan
        (CATI / rel).parent.mkdir(parents=True, exist_ok=True)
        if not (CATI / rel).exists() or (CATI / rel).read_bytes() != (SITE / rel).read_bytes():
            shutil.copyfile(SITE / rel, CATI / rel)
            say(f"kopyalandı: {rel} → {CATI.relative_to(ROOT)}/")

    written: list[Path] = []
    for key, kind in KINDS.items():
        posts = published[key]
        kind.out.mkdir(exist_ok=True)
        keep = {f"{p.slug}.html" for p in posts if not p.address}
        for old in kind.out.glob("*.html"):
            if old.name not in keep:
                old.unlink()
                say(f"silindi: {old.relative_to(ROOT)}")
        for post in posts:
            if not post.address:
                target = kind.out / f"{post.slug}.html"
                target.write_text(post_page(post), encoding="utf-8")
                written.append(target)
        (CATI / f"{key}.html").write_text(index_page(kind, posts), encoding="utf-8")
        (CATI / f"{key}.xml").write_text(rss(kind, posts), encoding="utf-8")
        written.append(CATI / f"{key}.html")
        say(f"{kind.title}: {len(posts)} yazı yayında, {sum(p.draft for p in everything[key])} taslak")

    # önizleme: yalnız taslaklar (her seferinde baştan)
    if PREVIEW.exists():
        shutil.rmtree(PREVIEW)
    for post in drafts:
        if post.address:
            continue
        target = PREVIEW / post.kind.key / f"{post.slug}.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(post_page(post, preview=True), encoding="utf-8")
    PREVIEW.mkdir(parents=True, exist_ok=True)
    (PREVIEW / "index.html").write_text(preview_index(drafts), encoding="utf-8")
    # S11: web düzenleyici (girişli; veri masa servisinden, src/risale_mcp/yazilar.py)
    shutil.copyfile(ROOT / "scripts" / "yazi-duzenle.html", PREVIEW / "duzenle.html")
    # ar-ge masasının giriş sayfası (Okumalar sekmesi) okunacak yazı taslaklarını buradan listeler
    (PREVIEW / "liste.json").write_text(json.dumps([
        {"tur": p.kind.title, "baslik": p.title, "ozet": p.summary, "sayfa": p.preview_path,
         "duzenle": None if p.address else f"{PREVIEW_URL}/duzenle.html#{p.kind.key}/{p.slug}",
         "kaynak": _rel(p.source) if p.source else p.slug, "ad": f"{p.kind.key}/{p.slug}",
         "yayin_tarihi": p.scheduled.isoformat() if p.scheduled else None} for p in drafts],
        ensure_ascii=False, indent=1), encoding="utf-8")
    say(f"önizleme: {len(drafts)} taslak, {PREVIEW.relative_to(ROOT)}/ → lab.ayinedar.org{PREVIEW_URL}/")

    # `adres`li Çalışmalar kayıtları (başka betiğin sayfası, çatıda): yayımlanmışsa dizine açık, taslaksa noindex
    addressed = {address_file(p.address): p for posts in everything.values() for p in posts if p.address}
    for path, post in addressed.items():
        if not path.exists():
            sys.exit(f"{post.slug}: adres {post.address} için sayfa yok ({path.relative_to(ROOT)})")
        if set_noindex(path, post.draft):
            say(f"{'noindex kondu' if post.draft else 'noindex kalktı'}: {path.relative_to(ROOT)}")

    for path, en in ((LIBRARY_PAGE, False), (LIBRARY_PAGE_EN, True)):          # S27, S13.20
        if (library := library_page(en)) is not None:
            if not path.exists() or path.read_text(encoding="utf-8") != library:
                path.write_text(library, encoding="utf-8")
                say(f"{path.relative_to(ROOT)}: kütüphane sayfası yazıldı")
    values = numbers()
    currents = {path: post.kind.index for path, post in addressed.items()}
    for root, cati in ((SITE, False), (CATI, True)):
        handmade = handmade_pages(root)
        subpages = sorted(p for p in root.glob("*/*.html") if p.parent.name not in {"en", *KINDS})
        changed = sum(add_og(p) for p in handmade + subpages)
        name = root.relative_to(ROOT)
        say(f"{name}: Open Graph {len(handmade + subpages)} sayfa, {changed} değişti; menü ve alt bilgi "
            f"{sum(frame(p, currents.get(p)) for p in handmade + subpages)} değişti; sayılar "
            f"{sum(fill_numbers(p, values) for p in handmade)} değişti")
        listed = [p for p in subpages if p in addressed and not addressed[p].draft]
        pages = [p for p in handmade + listed if p.name != "404.html"]
        posts = [p for ps in published.values() for p in ps if not p.address] if cati else []
        (root / "sitemap.xml").write_text(sitemap(pages, posts, cati), encoding="utf-8")
        written += [] if cati else handmade

    news = published["yenilikler"]
    for index, base in ((SITE / "index.html", CATI_BASE), (CATI / "index.html", "")):
        if not news or not index.exists():
            continue
        text = index.read_text(encoding="utf-8")
        new = text
        if "<!-- son-yenilik -->" in new or '<section class="hero">' in new:
            new = _between(new, "<!-- son-yenilik -->", "<!-- /son-yenilik -->", latest_strip(news[0], base, chip=True),
                           '<section class="hero">')
        if "<!-- son-yenilikler -->" in new:
            new = _between(new, "<!-- son-yenilikler -->", "<!-- /son-yenilikler -->",
                           latest_list(news, base, cards=True), "")
        if new != text:
            index.write_text(new, encoding="utf-8")
            say(f"{index.relative_to(ROOT)}: yenilikler güncellendi")
    for index in (CATI / "index.html", CATI / "en" / "index.html", SITE / "index.html", SITE / "en" / "index.html"):
        if index.exists() and fill_live_logo(index):
            say(f"{index.relative_to(ROOT)}: canlanan logo yazıldı")
    if fill_live_logo(ROOT / "src" / "risale_mcp" / "sohbet_assets" / "sohbet.html", glint=False):        # S38
        say("sohbet.html: dönen logo yazıldı")

    for path in written + handmade_pages(CATI):
        root = CATI if path.is_relative_to(CATI) else SITE
        if bad := broken_links(path.read_text(encoding="utf-8"), root):
            print(f"uyarı: {path.relative_to(ROOT)}: kırık iç bağlantı: {', '.join(bad)}")
    return everything


def find_post(name: str) -> Post:
    """Yayımlanacak taslak: `ad`, `tarih-ad` ya da türüyle `calismalar/ad` (aynı ad iki türde olabilir)."""
    kind_key, _, name = name.rpartition("/")
    kinds = [KINDS[kind_key]] if kind_key in KINDS else list(KINDS.values())
    found = [p for kind in kinds for p in read_posts(kind) if p.draft
             and (p.slug == name or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.slug) == name)]
    if len(found) != 1:
        sys.exit(f"{name}: {'taslak bulunamadı' if not found else 'birden çok taslak (türüyle yazın, ör. calismalar/ad): ' + ', '.join(f'{p.kind.key}/{p.slug}' for p in found)}")
    return found[0]


def _set_meta(text: str, key: str, value: str | None) -> str:
    """Üst bilgide bir alanı yazar; `value` None ise siler."""
    head, sep, rest = text.partition("\n---\n")
    if value is None:
        head = re.sub(rf"\n{key}:.*$", "", head, count=1, flags=re.M)
    elif re.search(rf"^{key}:.*$", head, re.M):
        head = re.sub(rf"^{key}:.*$", f"{key}: {value}", head, count=1, flags=re.M)
    else:
        head += f"\n{key}: {value}"
    return head + sep + rest


def _move(src: Path, dst: Path) -> None:
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(src)], cwd=ROOT,
                             capture_output=True).returncode == 0
    if tracked:
        subprocess.run(["git", "mv", str(src), str(dst)], cwd=ROOT, check=True)
    else:
        src.rename(dst)


def publish_post(post: Post) -> list[Path]:
    """Taslağı yayına alır (dosya düzeyinde; siteyi kurmaz): durum, tarih bugün, dosya adı bugünün tarihiyle.
    Değişen ya da yazılan dosyaları döndürür."""
    if not post.address:                                  # önce önizlemedeki bağlantılar
        build(quiet=True)
        preview = PREVIEW / post.kind.key / f"{post.slug}.html"
        if bad := broken_links(preview.read_text(encoding="utf-8")):
            sys.exit(f"{post.slug}: kırık iç bağlantı, yayımlanmadı: {', '.join(bad)}")
    today = date.today().isoformat()
    rest = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", post.slug)
    text = post.source.read_text(encoding="utf-8")
    text = _set_meta(_set_meta(_set_meta(text, "durum", "yayinda"), "tarih", today), "yayin_tarihi", None)
    target = post.source.with_name(f"{today}-{rest}.md")
    changed = [post.source, target]
    if target != post.source:
        if target.exists():
            sys.exit(f"{target.relative_to(ROOT)} zaten var")
        _move(post.source, target)
    target.write_text(text, encoding="utf-8")
    print(f"yayında: {target.relative_to(ROOT)}")
    if post.kind.key == "calismalar":                     # Yeniliklere kısa duyuru, taslak olarak
        note = KINDS["yenilikler"].src / f"{today}-{rest}.md"
        if not note.exists():
            url = post.address or f"/calismalar/{today}-{rest}.html"
            summary = post.summary.replace("\n", " ")
            note.write_text(f"""---
baslik: Yeni çalışma: {post.title}
tarih: {today}
ozet: {summary}
durum: taslak
whatsapp: |
  Âyinedâr'da yeni bir çalışma: «{post.title}».
  {summary}
---

Çalışmalar kısmına yeni bir yazı eklendi: **{post.title}**.

{summary}

[Yazının tamamı]({url})
""", encoding="utf-8")
            changed.append(note)
            print(f"Yeniliklere duyuru taslağı: {note.relative_to(ROOT)} (bakıp `yayinla yenilikler/{rest}` ile yayımlayın)")
    return changed


# ---- S11: web'de düzeltilen taslaklar (src/risale_mcp/yazilar.py) ------------------------------------------------

WEB_HOST = os.environ.get("RISALE_HOST", "root@100.108.174.19")
WEB_KEY = os.environ.get("RISALE_KEY", str(Path.home() / ".ssh" / "risale_hetzner"))


def _sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def pull_web(only: set[str] | None = None, commit: bool = False) -> list[Path]:
    """Web düzenleyicideki son sürümleri depodaki dosyalara yazar (sunucudan SSH ile `yazilar disa`). Yerel dosya web
    sürümlerinin başladığı metin ya da onlardan biriyse ileri sarılır; değilse (iki yerde de değişmiş) durur, web
    sürümü `<ad>.web.md` olarak yanına yazılır. Değişen dosyaları döndürür."""
    cmd = ["ssh", "-i", WEB_KEY, "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", WEB_HOST,
           "cd /home/risale/risale-mcp && sudo -u risale .venv/bin/python -m risale_mcp.yazilar disa"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"web düzeltmeleri alınamadı (sunucuya bağlanılamadı ya da hata): {r.stderr.strip()[-300:]}")
    data = json.loads(r.stdout or "{}")
    changed, conflicts = [], []
    for ad, v in data.items():
        if only is not None and ad not in only:
            continue
        kind, _, slug = ad.partition("/")
        path = ROOT / "docs" / kind / f"{slug}.md"
        if kind not in KINDS or not path.exists():          # yayımlanıp adı değişmiş ya da silinmiş
            continue
        local = path.read_text(encoding="utf-8")
        if _sha(local) == v["sha"]:
            continue
        if re.search(r"^durum:\s*yayinda\s*$", local.split("\n---\n", 1)[0], re.M):
            continue                    # yayımlandı: düzenleyici taslak içindir, sonraki düzeltme depodadır (aynı gün
                                        # yayımlanan yazının adı değişmez; eski web sürümü onu ezmesin)
        if _sha(local) not in v["bilinen"]:
            path.with_suffix(".web.md").write_text(v["metin"], encoding="utf-8")
            conflicts.append(ad)
            continue
        import difflib
        diff = list(difflib.unified_diff(local.splitlines(), v["metin"].splitlines(), "depo", f"web sürüm {v['surum']}",
                                         lineterm="", n=0))
        path.write_text(v["metin"], encoding="utf-8")
        changed.append(path)
        print(f"{ad}: web sürümü {v['surum']} alındı ({sum(1 for x in diff if x[:1] in '+-') - 2} satır farkı)")
    if conflicts:
        sys.exit("hem depoda hem web'de değişmiş (web sürümü yanına .web.md olarak yazıldı, birleştirip yeniden "
                 "deneyin): " + ", ".join(conflicts))
    if commit and changed:
        rel = [str(p.relative_to(ROOT)) for p in changed]
        subprocess.run(["git", "add", "--", *rel], cwd=ROOT, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "site: web düzeltmeleri alındı (" + ", ".join(p.stem for p in changed) + ")",
                        "--", *rel], cwd=ROOT, check=False)
    if not changed:
        print("web'de alınacak düzeltme yok")
    return changed


def _commit_site(changed: list[Path], message: str) -> None:
    """Yayımlanan yazıyı ve üretilen siteleri commit eder: yayına yalnız master'ın commit'i gider (B17,
    `scripts/yayin.sh`); commit edilmeyen yazı gönderilmez, sonraki kod gönderimi de onu geri alırdı."""
    def git_ok(*args: str) -> bool:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode == 0
    # `git add` yalnız diskte ya da dizinde olan yolu alır; `git mv` ile taşınan eski dosya ikisinde de yoktur ama
    # HEAD'dedir: silinişi commit'e o yolla girer (önceden dışarıda kalıyordu, 2026-11-24)
    rel = {str(p.relative_to(ROOT)) for p in changed}
    add = sorted({r for r in rel if (ROOT / r).exists() or git_ok("ls-files", "--error-unmatch", r)}
                 | {"site", "site-ayinedar"})
    paths = sorted(set(add) | {r for r in rel if git_ok("cat-file", "-e", f"HEAD:{r}")})
    subprocess.run(["git", "add", "-A", "--", *add], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message, "--", *paths], cwd=ROOT, check=False)


def _send_site(note: str) -> bool:
    """Siteyi ortak yayın akışıyla gönderir (kilit doluysa sırasını bekler)."""
    return subprocess.run([str(ROOT / "scripts" / "yayin.sh"), "site", "--bekle", "--not", note],
                          cwd=ROOT).returncode == 0


def publish(name: str, send: bool) -> None:
    post = find_post(name)
    pulled = pull_web({f"{post.kind.key}/{post.slug}"})
    if pulled:
        post = find_post(name)
    changed = list(pulled) + publish_post(post)
    build()
    _commit_site(changed, f"site: publish {post.slug}")
    if send:
        if not _send_site(f"site-uret yayinla {post.slug}"):
            sys.exit("gönderilemedi: scripts/yayin.sh site --not \"…\"")
    else:
        print('göndermek için: scripts/yayin.sh site --not "<iş>"')


def schedule(name: str, day: str) -> None:
    """Taslağa yayın günü koyar (`yayin_tarihi`); `iptal` kaldırır. Önce web düzeltmeleri alınır (S11)."""
    post = find_post(name)
    if pull_web({f"{post.kind.key}/{post.slug}"}, commit=True):
        post = find_post(name)
    value = None if day == "iptal" else date.fromisoformat(day).isoformat()
    post.source.write_text(_set_meta(post.source.read_text(encoding="utf-8"), "yayin_tarihi", value), encoding="utf-8")
    print(f"{post.kind.key}/{post.slug}: " + (f"{value} günü yayımlanacak" if value else "yayın günü kaldırıldı"))
    build(quiet=True)


def _notify(text: str) -> None:
    print(text)
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "Risale MCP sitesi", text], check=False)


def publish_due(send: bool) -> None:
    """Yayın günü gelmiş taslakları yayımlar; değişenleri commit eder, `--gonder` ile siteyi gönderir
    (`scripts/yayin.sh site`: yalnız site ve önizleme; kod gitmez). Günlük zamanlayıcı çağırır
    (`docs/site-zamanli.timer`, `systemd --user`; makine kapalıysa açılınca)."""
    today = date.today()
    due = [p for kind in KINDS.values() for p in read_posts(kind) if p.draft and p.scheduled and p.scheduled <= today]
    if not due:
        print(f"{today}: yayın günü gelmiş taslak yok")
        return
    try:                                                  # S11: web'de yapılan son düzeltmeler önce
        pulled = pull_web({f"{p.kind.key}/{p.slug}" for p in due})
    except SystemExit as e:
        _notify(f"Zamanlı yayın durdu: {e}")
        raise
    if pulled:
        due = [p for kind in KINDS.values() for p in read_posts(kind) if p.draft and p.scheduled and p.scheduled <= today]
    changed: list[Path] = list(pulled)
    for post in due:
        changed += publish_post(post)
    build()
    titles = ", ".join(f"«{p.title}»" for p in due)
    _commit_site(changed, f"site: scheduled publish of {', '.join(p.slug for p in due)}")
    if send:
        done = _send_site("site-uret zamanli")
        _notify(f"Yayımlandı: {titles}" if done else f"Yayımlandı ama gönderilemedi: {titles} (scripts/yayin.sh site)")
    else:
        _notify(f"Yayımlandı (gönderilmedi): {titles}")


def serve(port: int = 8090) -> None:
    """Yerel önizleme: çatı (site-ayinedar/) ve önizleme klasörü tek kökte (bağlantılar sitedeki gibi çalışır)."""
    import functools
    import http.server
    build()
    root = Path(tempfile.mkdtemp(prefix="site-onizle-"))
    for item in CATI.iterdir():
        (root / item.name).symlink_to(item)
    (root / "onizleme").symlink_to(PREVIEW)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    print(f"önizleme: http://127.0.0.1:{port}{PREVIEW_URL}/ (durdurmak için Ctrl+C)")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["yayinla"]:
        if len(args) < 2:
            sys.exit("kullanım: site-uret.py yayinla <ad> [--gonder]")
        publish(args[1], "--gonder" in args)
    elif args[:1] == ["zamanla"]:
        if len(args) != 3:
            sys.exit("kullanım: site-uret.py zamanla <ad> <YYYY-AA-GG | iptal>")
        schedule(args[1], args[2])
    elif args[:1] == ["zamanli"]:
        publish_due("--gonder" in args)
    elif args[:1] == ["cek"]:
        pull_web(commit=True)
    elif args[:1] == ["onizle"]:
        serve()
    elif not args:
        build()
    else:
        sys.exit(f"bilinmeyen: {' '.join(args)}")


if __name__ == "__main__":
    main()
