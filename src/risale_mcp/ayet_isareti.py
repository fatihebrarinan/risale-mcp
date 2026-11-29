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
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache

from risale_mcp import paths

PREFIX = "kuran:"
IDENT = re.compile(r"^kuran:(\d{1,3}):(\d{1,3})(?:[-–](\d{1,3}))?$")
MAX_AYAHS = 8
TITLE = "Kur'ân-ı Kerîm"
MEAL = "Türkiye Diyanet Vakfı meali"
TURK = paths.DATA_DIR / "library" / "kuran" / "turk.json"
SOURCE_TURK = "Türk hattı: risaleoku.com · meal: Türkiye Diyanet Vakfı (Tanzil)"
SOURCE_MEDINE = "Tanzil (Medine Mushafı) · meal: Türkiye Diyanet Vakfı"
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
    return Verses(sura, start, end, sura_ref(sura, start, end if end != start else None), ayahs, meals,
                  SOURCE_TURK if turk else SOURCE_MEDINE, cut)


def _span(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}-{last}"


def block(v: Verses, number: int) -> str:
    """İşaretin yerine giren Markdown: Arapça alıntı bloğunda (sonunda kaynak numarası), altında meal."""
    arabic = " ".join(f"{text} ﴿{str(n).translate(DIGITS)}﴾" for n, text in v.ayahs)
    if len(v.meals) == 1 and len(v.ayahs) == 1:
        meal = f"“{v.meals[0][2]}”"
    else:
        meal = " ".join(f"({_span(first, last)}) {text}" for first, last, text in v.meals)
        meal = f"“{meal}”"
    shared = [f"{_span(a, b)}" for a, b, _ in v.meals if a != b]
    note = f" ({', '.join(shared)}. âyetler birlikte tercüme edilmiş.)" if shared else ""
    cut = (f"\n\n_(İstenen {v.start}-{v.cut} aralığının ilk {MAX_AYAHS} âyeti gösterildi.)_" if v.cut else "")
    return f"> {arabic} [{number}]\n\n{v.ref} · {MEAL}: {meal}{note}{cut}"


def source(v: Verses, number: int) -> dict:
    return {"n": number, "id": v.id, "cite_as": v.ref, "library": "kuran", "library_title": TITLE,
            "source_name": v.source_name}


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
            line = f"{MEAL}: {meal[n]}"
        sentences.append({"id": f"{PREFIX}{v.sura}:{n}", "text": f"{text} ﴿{str(n).translate(DIGITS)}﴾",
                          "target": True, "refs": [{"line": line}] if line else []})
    return {"section_ref": f"{TITLE} › {v.ref}", "sentences": sentences}
