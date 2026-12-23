"""Kaynakça satırlarının okuyucunun dilindeki kalıp sözleri (K12.1, B18, kullanıcının kararı, 2026-12-06).

Okuyucu Türkçe yazmıyorsa "Kaynaklar" başlığı, tercüme damgası ve kaynakça satırlarının kalıp sözleri onun dilindedir:
aralık ("… ile başlayan 3 cümle"), yoldaki cümle ve parça numarası, "Hâşiye", "Şerh", âyet ve hadis alt satırlarının
öneki ve notları ("doğrulanmadı"), hadis kitabının numarasız ya da cildi bilinmeyen satırı, rivayet künyesi. Eser ve
bölüm adları, künyelerin kendisi (nâşirin "Buhârî, Ezân: 148"i) ve kaynak adları özel addır, değişmez.

S13.20 (kullanıcının kararı, 2026-12-13; yukarıdaki kararı İngilizce için değiştirir): İngilizce satırda eser ve bölüm
adları da İngilizcedir, ama ad uydurulmaz. Risale'nin bölümleri Şükran Vahide'nin yayımlanmış tercümesinden
(`books/ingilizce_adlar.json`, `ingilizce_adlar.py` üretir; mütercim ve yayınevi `TITLES_CREDIT` ile anılır), klasik
eserlerin, tefsirlerin ve hadis kitaplarının adı ve yazarı yerleşik İngilizce yazımıyla (`books/eser_adlari_en.json`,
elle); karşılığı olmayan ad (tercümesi olmayan eser, konu adlı başlık, klasik eserin Arapça bölüm başlığı) aslıyla
kalır. Arapça satır şimdilik adların aslını taşır.

Diller `tr`, `en`, `ar`; öbürleri `en`'e düşer, dil verilmezse `tr` (bugünkü çıktı bayt bayt aynı). Eklentide dili model
verir (`cite(language=…)`), sohbette sayfa cevabın dilinden (`sohbet.answer_language`)."""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path

LANGUAGES = ("tr", "en", "ar")
HEADINGS = {"tr": "Kaynaklar", "en": "Sources", "ar": "المصادر"}
TRANSLATION_LABELS = {"tr": "Yapay zekâ tercümesi", "en": "AI translation", "ar": "ترجمة بالذكاء الاصطناعي"}


def language(code: str | None) -> str:
    """Dil kodu: verilmezse tr, bilinmeyen dil en ("de", "fr-FR" -> en; "EN-us" -> en)."""
    if not code or not code.strip():
        return "tr"
    code = code.strip().lower().replace("_", "-").split("-")[0]
    return code if code in LANGUAGES else "en"


def heading(lang: str | None) -> str:
    return HEADINGS[language(lang)]


# ------------------------------------------------------------ eser ve bölüm adları (S13.20)

_NAMES_DIR = Path(__file__).parent / "books"
TITLES_CREDIT = "English section titles: Şükran Vahide's translation (Sözler Neşriyat)"


@functools.cache
def _names() -> tuple[dict, dict, dict]:
    sections_file = _NAMES_DIR / "ingilizce_adlar.json"
    sections = json.loads(sections_file.read_text(encoding="utf-8")) if sections_file.exists() else {}
    names = json.loads((_NAMES_DIR / "eser_adlari_en.json").read_text(encoding="utf-8"))
    return sections, names["works"], names["hadith_books"]


def section_name(work: str, node_id: str, lang: str) -> str | None:
    """Risale bölümünün yayımlanmış tercümedeki adı (eserin kökü dahil: "The Words"); yoksa None."""
    return _names()[0].get(work, {}).get(node_id) if lang == "en" else None


def work_name(work: str, lang: str) -> tuple[str, str] | None:
    """Klasik eserin ya da tefsirin İngilizce adı ve yazarı; yoksa None."""
    entry = _names()[1].get(work) if lang == "en" else None
    return (entry["title"], entry["author"]) if entry else None


def hadith_book(book: str, lang: str) -> tuple[str, str] | None:
    entry = _names()[2].get(book) if lang == "en" else None
    return (entry["title"], entry["author"]) if entry else None


def localize_root(ref: str, work: str, lang: str) -> str:
    """Başka kütüphanenin verdiği yolun (`get_outline`'ın `ref`'i) kökündeki eser adı okuyucunun dilinde."""
    if (name := work_name(work, lang)) is None:
        return ref
    head, sep, rest = ref.partition(" › ")
    title = name[0] + (f" ({name[1]})" if head.endswith(")") and "(" in head else "")
    return title + sep + rest


def localize_report(ref: str, ident: str, lang: str) -> str:
    """Rivayetin Türkçe künyesi ("Sahîh-i Buhârî (…), no. 1400, 2/534") okuyucunun dilinde (S30.9)."""
    book, _, sequence = ident.split("#", 1)[0].partition("/")
    name, start = hadith_book(book, lang), re.match(r"^.*?\), (?=no\. |sıra )", ref)
    if name is None or start is None:
        return ref
    tail = ref[start.end():].replace(hadith_number(sequence, "tr"), hadith_number(sequence, lang))
    if m := re.search(r", s\. (\S+) \(cilt bilinmiyor\)$", tail):
        tail = tail[:m.start()] + hadith_page(m[1], lang)
    return f"{name[0]} ({name[1]}), {tail}"


# ------------------------------------------------------------ aralık ve yol

_UNITS = {"cümle": {"en": ("sentence", "sentences"), "ar": ("الجملة", "جملتان", "جمل", "أولها", "أولاهما")},
          "parça": {"en": ("part", "parts"), "ar": ("الجزء", "جزءان", "أجزاء", "أولها", "أولهما")}}


def range_phrase(quoted: str, count: int, unit: str, lang: str) -> str:
    """`quoted` (yol › “ilk kelimeler”) ve ardışık N birim; Türkçede "… ile başlayan N cümle"."""
    if lang == "tr":
        return f"{quoted} ile başlayan {count} {unit}"
    path, sep, opening = quoted.rpartition(" › ")
    words = _UNITS.get(unit, _UNITS["cümle"])
    if lang == "ar":
        _, two, many, first, first_two = words["ar"]
        phrase = f"{two} {first_two} {opening}" if count == 2 else f"{count} {many} {first} {opening}"
    else:
        phrase = f"{count} {words['en'][1]} beginning {opening}"
    return f"{path}{sep}{phrase}" if sep else phrase


_SEGMENT_NUMBER = re.compile(r"^(\d+)\.(?:\s*[–-]\s*(\d+)\.)?\s+(cümle|parça)$")
_SEGMENT_NOTE = re.compile(r"^(Hâşiye|Şerh)(?:\s+(\d+))?$")
_NOTE_WORDS = {"Hâşiye": {"en": "Footnote", "ar": "حاشية"}, "Şerh": {"en": "Commentary", "ar": "شرح"}}


def path(ref: str, lang: str) -> str:
    """Yoldaki kalıp parçalar ("32. cümle", "4.–7. cümle", "Hâşiye 2", "Şerh") okuyucunun dilinde; başlıklar aynı."""
    if lang == "tr":
        return ref
    parts = ref.split(" › ")
    for i, part in enumerate(parts):
        if i and (m := _SEGMENT_NUMBER.match(part)):
            first, last, unit = m.groups()
            words = _UNITS[unit]
            if lang == "ar":
                parts[i] = f"{words['ar'][0]} {first}" + (f"–{last}" if last else "")
            else:
                parts[i] = (f"{words['en'][1]} {first}–{last}" if last else f"{words['en'][0]} {first}")
        elif i and (m := _SEGMENT_NOTE.match(part)):
            parts[i] = _NOTE_WORDS[m.group(1)][lang] + (f" {m.group(2)}" if m.group(2) else "")
    return " › ".join(parts)


# ------------------------------------------------------------ âyet ve hadis alt satırları

_LINE_PREFIX = {"Âyet: ": {"en": "Verse: ", "ar": "آية: "}, "Hadis: ": {"en": "Hadith: ", "ar": "حديث: "}}
_WHOLE_LINES = {
    "Hadis olarak sunulmuş (künye yok)": {"en": "Presented as a hadith (no reference given)",
                                          "ar": "قُدِّم على أنه حديث (بلا تخريج)"},
    "Hadis (kaynakta künye yok)": {"en": "Hadith (the source gives no reference)",
                                   "ar": "حديث (لم يذكر المصدر تخريجه)"},
}
_NOTES = {
    "lafız farkıyla bulundu": {"en": "found with different wording", "ar": "وُجد بلفظ مختلف"},
    "okumayla bulundu": {"en": "found by reading", "ar": "وُجد بالقراءة"},
    "doğrulanmadı": {"en": "not verified", "ar": "لم يُتحقق منه"},
    "iktibas": {"en": "adapted", "ar": "اقتباس"},
    "mânen": {"en": "in meaning", "ar": "بالمعنى"},
    "numara metinle tutmuyor": {"en": "the number does not match the text", "ar": "الرقم لا يطابق النص"},
    "komşu âyette": {"en": "in the adjacent verse", "ar": "في الآية المجاورة"},
}
_PARENS = re.compile(r"\(([^()]*)\)")
_SURA = re.compile(r"[^\W\d_][\w'’‑ -]*? Sûresi, (\d+):")


def embedded_line(line: str, lang: str) -> str:
    """Alt satırın öneki ve ayraç içindeki notları; künyenin kendisi değişmez (yalnız bilinen notlar çevrilir)."""
    if lang == "tr":
        return line
    if line in _WHOLE_LINES:
        return _WHOLE_LINES[line][lang]
    if lang == "en":                                     # S13.20: "Ra'd Sûresi, 13:28" -> "Sura al-Ra'd, 13:28"
        from risale_mcp.quran import sura_name
        line = _SURA.sub(lambda m: sura_name(int(m.group(1)), lang) + ", " + m.group(1) + ":", line)
    for prefix, other in _LINE_PREFIX.items():
        if line.startswith(prefix):
            line = other[lang] + line[len(prefix):]
            break

    def notes(m: re.Match) -> str:
        items = m.group(1).split(", ")
        if not all(item in _NOTES for item in items):
            return m.group(0)
        return "(" + ("، " if lang == "ar" else ", ").join(_NOTES[item][lang] for item in items) + ")"
    return _PARENS.sub(notes, line)


# ------------------------------------------------------------ hadis kitaplarının satırları

def hadith_number(sequence: str, lang: str) -> str:
    return {"tr": f"sıra {sequence} (baskıda numara yok)", "en": f"sequence {sequence} (the edition has no number)",
            "ar": f"التسلسل {sequence} (لا رقم في الطبعة)"}[lang]


def hadith_page(page, lang: str) -> str:
    return {"tr": f", s. {page} (cilt bilinmiyor)", "en": f", p. {page} (volume unknown)",
            "ar": f"، ص {page} (المجلد غير معروف)"}[lang]


def kunye(kid: str, title: str, size: int, books: int, lang: str) -> str:
    return {"tr": f"Rivayet künyesi {kid}: «{title}…» ({size} rivayet, {books} kitap; lafız ortaklığıyla mekanik olarak bulundu)",
            "en": f"Report group {kid}: «{title}…» ({size} reports, {books} books; found mechanically by shared wording)",
            "ar": f"مجموعة روايات {kid}: «{title}…» ({size} روايات، {books} كتب؛ وُجدت آليًا باشتراك اللفظ)"}[lang]


# ------------------------------------------------------------ sohbette cevabın dili

_QUOTE_LINE = re.compile(r"^[ \t]*>.*$", re.M)
_QUOTED = re.compile(r"[“\"«][^”\"»\n]*[”\"»]")
_MARK = re.compile(r"\[\[[^\]\n]*\]\]")
_ARABIC = re.compile(r"[؀-ۿ]")
_LATIN = re.compile(r"[A-Za-zÀ-ɏ]")
_TURKISH_LETTERS = re.compile(r"[ğşıİĞŞ]")
_WORD = re.compile(r"[^\W\d_]+")
_TR_WORDS = frozenset("ve bir bu ile için olan gibi daha çok olarak göre değil şu her diye ama veya kadar sonra önce "
                      "yani eserlerde metinde burada".split())
_EN_WORDS = frozenset("the and of to is in that it for as with this are be not which by on was from his their".split())


def detect(text: str) -> str:
    """Cevabın dili (sohbet; talimat cevabı okuyucunun dilinde yazdırır): alıntı blokları, tırnaklı sözler ve işaretler
    sayılmaz (Arapça alıntılı Türkçe cevap Türkçedir). Arapça harf Latin harften çoksa `ar`; Türkçeye özgü harf ve sık
    kelime İngilizcenin sık kelimelerinden çoksa ya da metin belirsizse `tr`; öbür Latin harfli metin `en` (öbür diller
    en'e düşer)."""
    body = _MARK.sub(" ", _QUOTED.sub(" ", _QUOTE_LINE.sub(" ", text or "")))
    arabic, latin = len(_ARABIC.findall(body)), len(_LATIN.findall(body))
    if arabic > latin:
        return "ar"
    if not latin:
        return "tr"
    words = [w.lower() for w in _WORD.findall(body)]
    turkish = 2 * len(_TURKISH_LETTERS.findall(body)) + sum(w in _TR_WORDS for w in words)
    english = sum(w in _EN_WORDS for w in words)
    return "tr" if turkish >= english and (turkish or len(words) < 8) else "en"
