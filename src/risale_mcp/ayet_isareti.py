"""S16.4: sohbette âyetin işareti (kullanıcının kararları, 2026-11-29; `PLANLAR.md` › S16).

Model âyeti kendisi yazmaz, işaretini yazar: `[[kuran:8:2]]`, art arda âyetler `[[kuran:8:2-4]]` (en çok 8 âyet; uzun
aralık kesilir ve söylenir). Sunucu:

- işaret satırda tek başınaysa yerine âyetin Arapçasını (Türk hattı, risaleoku; görüntü içindir, adres ve meal
  Tanzil'e dayanır; dosya yoksa Medine hattı), kaynak numarasını ve Türkiye Diyanet Vakfı mealini koyar;
- cümlenin içindeyse yalnız kaynak numarası olur (âyete gönderme);
- Kaynaklar'a âyetin satırını ekler: "Kur'ân-ı Kerîm" başlığı altında "Enfâl Sûresi, 8:2", kaynak adıyla (Türk hattı
  risaleoku.com, meal Türkiye Diyanet Vakfı, Tanzil).

Böylece model Arapçayı kopyalamaz, meallerin adını karıştırmaz, kaynak gösterme şartı her cevapta yerine gelir. Meal
birkaç âyeti birlikte tercüme etmişse (`first_ayah`..`last_ayah`) bir kez ve aralığıyla gösterilir. Yalnız sohbetin:
MCP araçları ve talimatı değişmez.

S23.3, S23.4 (2026-12-11): âyet cevap bitmeden de görünür. Model işareti yazar yazmaz sunucu âyeti okur, geçici
numarasıyla `source` ve `verse` olaylarını gönderir (`sohbet.Chat._provisional`; dil o ana kadarki metinden). Sayfa
satırda tek başına duran işaretin yerine bloğu koyar, satır bitince. Kesin numara, Kaynaklar ve son biçim denetimden
sonra `done` ile gelir.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache

from risale_mcp import paths
from risale_mcp.dil import L

PREFIX = "kuran:"
IDENT = re.compile(r"^kuran:(\d{1,3}):(\d{1,3})(?:[-–](\d{1,3}))?$")
MAX_AYAHS = 8
TITLE = "Kur'ân-ı Kerîm"
TITLE_EN = "The Qur'an"          # S13.20: İngilizce sayfada
MEAL = "Türkiye Diyanet Vakfı meali"
MEAL_EN = "Türkiye Diyanet Vakfı translation (Turkish)"     # S13.20: panelde; sohbet.js `VAKIF_MEAL` ikisini tanır
TURK = paths.DATA_DIR / "library" / "kuran" / "turk.json"
SOURCE_TURK = "Türk hattı: risaleoku.com · meal: Türkiye Diyanet Vakfı (Tanzil)"
SOURCE_MEDINE = "Tanzil (Medine Mushafı) · meal: Türkiye Diyanet Vakfı"
SOURCE_TURK_EN = "Turkish script: risaleoku.com · translation: Türkiye Diyanet Vakfı (Tanzil)"
SOURCE_MEDINE_EN = "Tanzil (Medina Mushaf) · translation: Türkiye Diyanet Vakfı"
DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


@dataclass
class Verses:
    sura: int
    start: int
    end: int
    ref: str                                   # "Enfâl Sûresi, 8:2-4"
    ayahs: list[tuple[int, str]]               # (âyet, Arapça)
    meals: list[tuple[int, int, str]]          # (ilk, son, meal); birlikte tercüme edilenler bir kez
    source_name: str
    cut: int = 0                               # kesildiyse istenen son âyet
    problems: list[str] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"{PREFIX}{self.sura}:{self.start}" + (f"-{self.end}" if self.end != self.start else "")


def is_mark(ident: str) -> bool:
    return ident.startswith(PREFIX)


@lru_cache(maxsize=1)
def _turk() -> dict | None:
    try:
        return json.loads(TURK.read_text(encoding="utf-8"))["suras"]
    except (OSError, ValueError, KeyError):
        return None


def resolve(conn, ident: str) -> Verses | None:
    """İşaretin âyetleri; geçersiz sûre ya da âyette None."""
    m = IDENT.match(ident.strip())
    if not m:
        return None
    sura, start = int(m[1]), int(m[2])
    end = int(m[3]) if m[3] else start
    row = conn.execute("SELECT name, ayahs FROM quran_suras WHERE number = ?", (sura,)).fetchone()
    if row is None or not 1 <= start <= row[1] or end < start:
        return None
    end, cut = min(end, row[1]), 0
    if end - start + 1 > MAX_AYAHS:
        cut, end = end, start + MAX_AYAHS - 1
    from risale_mcp.quran import sura_ref
    turk = _turk()
    ayahs = []
    for n, text in conn.execute("SELECT ayah, text FROM quran_ayahs WHERE sura = ? AND ayah BETWEEN ? AND ? "
                                "ORDER BY ayah", (sura, start, end)):
        lines = (turk or {}).get(str(sura)) or []
        ayahs.append((n, lines[n - 1] if turk and n - 1 < len(lines) else text))
    meals, seen = [], set()
    for first, last, text in conn.execute(
            "SELECT t.first_ayah, t.last_ayah, t.text FROM quran_translations t JOIN quran_translators r "
            "ON r.id = t.translator WHERE t.sura = ? AND t.ayah BETWEEN ? AND ? ORDER BY r.ord, t.ayah",
            (sura, start, end)):
        if (first, last) not in seen:
            seen.add((first, last))
            meals.append((first, last, text))
    return Verses(sura, start, end, sura_ref(sura, start, end if end != start else None, L("tr", "en")), ayahs, meals,
                  L(SOURCE_TURK, SOURCE_TURK_EN) if turk else L(SOURCE_MEDINE, SOURCE_MEDINE_EN), cut)


def _span(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}-{last}"


CUT_NOTE = {"en": "The first {n} verses of the requested range {start}-{end} are shown.",
            "ar": "عُرضت أول {n} آية من المدى المطلوب {start}-{end}."}


def block(v: Verses, number: int | None, lang: str = "tr") -> str:
    """İşaretin yerine giren Markdown: Arapça alıntı bloğunda (sonunda kaynak numarası), altında meal. K29.2 (B18,
    kullanıcının kararı, 2026-12-06): meal yalnız okuyucunun dilinde varsa konur; bugün yalnız Türkçe (Vakıf), öbür
    dilde cevapta âyetin altında yalnız adresi durur (FE150: İngilizce cevapta Türkçe meal)."""
    arabic = " ".join(f"{text} ﴿{str(n).translate(DIGITS)}﴾" for n, text in v.ayahs)
    tag = "" if number is None else f" [{number}]"          # S23.3: akışta numara henüz yok
    if lang != "tr":
        cut = (f"\n\n_({CUT_NOTE.get(lang, CUT_NOTE['en']).format(start=v.start, end=v.cut, n=MAX_AYAHS)})_"
               if v.cut else "")
        return f"> {arabic}{tag}\n\n{v.ref}{cut}"
    if len(v.meals) == 1 and len(v.ayahs) == 1:
        # B16 Tur 22 (YS112): baştan sona tırnaklı meal (konuşma: "Ey Rabbim! … kat!") ikinci tırnak almaz (“"…"”)
        text = v.meals[0][2].strip()
        meal = text if len(text) > 1 and text[0] == text[-1] == '"' else f"“{text}”"
    else:
        meal = " ".join(f"({_span(first, last)}) {text}" for first, last, text in v.meals)
        meal = f"“{meal}”"
    shared = [f"{_span(a, b)}" for a, b, _ in v.meals if a != b]
    note = f" ({', '.join(shared)}. âyetler birlikte tercüme edilmiş.)" if shared else ""
    cut = (f"\n\n_(İstenen {v.start}-{v.cut} aralığının ilk {MAX_AYAHS} âyeti gösterildi.)_" if v.cut else "")
    return f"> {arabic}{tag}\n\n{v.ref} · {MEAL}: {meal}{note}{cut}"


def source(v: Verses, number: int) -> dict:
    return {"n": number, "id": v.id, "cite_as": v.ref, "library": "kuran", "library_title": L(TITLE, TITLE_EN),
            "source_name": v.source_name}


READ_AYAHS = 5            # S13.19.3: "devamını oku"nun bir basışta getirdiği en çok âyet
READ_WORDS = 80           # … ve kelime payı (uzun âyet tek başına gelir)


def read_on(conn, ident: str, direction: str) -> dict:
    """Panelde âyetlerin öncesi ya da devamı (kullanıcının kararı, 2026-12-02): `ident` panelde görünen ilk ya da son
    âyet (`kuran:2:257`); en çok 5 âyet, 80 kelimeyi aşmadan, en az bir âyet. Sûre sınırında akış sürer, yeni sûrenin
    adı `heading` ile gelir; Kur'ân'ın başında ve sonunda durur. Meal her âyetin altında etiketiyle."""
    m = IDENT.match(ident.strip())
    if not m or m[3] or direction not in ("after", "before"):
        raise LookupError(ident)
    sizes = dict(conn.execute("SELECT number, ayahs FROM quran_suras").fetchall())
    sura, n = int(m[1]), int(m[2])
    if sura not in sizes or not 1 <= n <= sizes[sura]:
        raise LookupError(ident)
    step = 1 if direction == "after" else -1

    def move(s, a, step=step):
        a += step
        if a > sizes[s]:
            s, a = s + 1, 1
        elif a < 1:
            s = s - 1
            a = sizes.get(s, 0)
        return (s, a) if s in sizes else None

    picked, words, at = [], 0, move(sura, n)
    while at and len(picked) < READ_AYAHS:
        v = resolve(conn, f"{PREFIX}{at[0]}:{at[1]}")
        w = len(v.ayahs[0][1].split())
        if picked and words + w > READ_WORDS:
            break
        picked.append(v)
        words += w
        at = move(*at)
    if direction == "before":
        picked.reverse()
    sentences, previous = [], sura if direction == "after" else None
    from risale_mcp.quran import sura_name
    for v in picked:
        record = _ayah_record(v)
        if previous is not None and v.sura != previous:
            record["heading"] = [sura_name(v.sura, L("tr", "en"))]
        previous = v.sura
        sentences.append(record)
    out = {"sentences": sentences, "more_before": False, "more_after": False}
    if picked:
        out["more_before"] = move(picked[0].sura, picked[0].start, -1) is not None
        out["more_after"] = move(picked[-1].sura, picked[-1].start, 1) is not None
        if direction == "before" and picked[-1].sura != sura:
            out["anchor_heading"] = [sura_name(sura, L("tr", "en"))]
    return out


def _ayah_record(v: Verses) -> dict:
    n, text = v.ayahs[0]
    meal = next((t for a, b, t in v.meals if a <= n <= b), None)
    return {"id": f"{PREFIX}{v.sura}:{n}", "text": f"{text} ﴿{str(n).translate(DIGITS)}﴾", "target": False,
            "refs": [{"line": f"{L(MEAL, MEAL_EN)}: {meal}"}] if meal else []}


def passage(conn, ident: str) -> dict:
    """Kaynaklar panelinde âyetin metni (`api/metin`): Arapça ve altında meal satırı."""
    v = resolve(conn, ident)
    if v is None:
        raise LookupError(ident)
    meal = {n: next((t for a, b, t in v.meals if a <= n <= b), None) for n, _ in v.ayahs}
    shown: set = set()
    sentences = []
    for n, text in v.ayahs:
        line = None
        if meal[n] and meal[n] not in shown:
            shown.add(meal[n])
            line = f"{L(MEAL, MEAL_EN)}: {meal[n]}"
        sentences.append({"id": f"{PREFIX}{v.sura}:{n}", "text": f"{text} ﴿{str(n).translate(DIGITS)}﴾",
                          "target": True, "refs": [{"line": line}] if line else []})
    sizes = dict(conn.execute("SELECT number, ayahs FROM quran_suras").fetchall())
    return {"section_ref": f"{L(TITLE, TITLE_EN)} › {v.ref}", "sentences": sentences,
            "more_before": v.start > 1 or v.sura > 1, "more_after": v.end < sizes[v.sura] or v.sura < 114}
