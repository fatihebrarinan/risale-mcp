"""Veritabanı üzerindeki okuma işleri: MCP araçlarının asıl işi (Aşama 6).

`server.py` yalnızca bunları çağırır; burada MCP yoktur, böylece sorgular protokolden bağımsız
sınanır. Sonuçlar JSON'a çevrilebilir sözlüklerdir. Modelin okuyacağı hata iletileri İngilizcedir
(`LibraryError`); araç katmanı onları olduğu gibi modele iletir.

Okuma birimleri:
- Düğüm (`sozler/10`) başlık ağacının bir öğesidir; kendi metni ve alt bölümleri vardır.
- `read_section` bir düğümü alt bölümleriyle birlikte, kitap sırasıyla ve parça parça okur.
  Parçalar paragraf sınırında kesilir; `next_cursor` sonraki parçanın ilk paragrafıdır.
- Mecmuada ana cilde eşlenmiş paragrafın metni ana ciltteki cümlelerle gelir; atıf oraya yapılır.
- Cümle ve hâşiye kimlikleri eser verisindeki gibi kalıcıdır (`sozler/10/c032/h1/c002`).
"""

import difflib
import json
import random
import re
import sqlite3
import threading
from collections import defaultdict
from itertools import accumulate
from pathlib import Path

from risale_mcp import search as fts
from risale_mcp.catalog import Authority, Collection
from risale_mcp.catalog.model import AUTHOR
from risale_mcp.db import connect
from risale_mcp.hadis import ATTRIBUTION, CAUTION_BOOKS, SUPPORT_ORDER, TITLES
from risale_mcp.hadis_kitaplar import BY_ID, CITED_BOOK
from risale_mcp import lugat
from risale_mcp import osmanlica
from risale_mcp import pointers
from risale_mcp.quran import skeleton
from risale_mcp import cite_dili
from risale_mcp.embeddings import EmbeddingError
from risale_mcp.normalize import fold, parse_ordinal, search_words
from risale_mcp.paths import DB_PATH
from risale_mcp.semantic import SemanticIndex, SemanticUnavailable

MAX_RANGE = 100          # get_passage'ın bir seferde döndürdüğü en çok cümle
MAX_CITED = 8            # tek atıfla verilebilecek en çok ardışık cümle (aynı bölümde)
READ_BUDGET = {"tr": 300, "ar": 150}    # S13.19.3: "devamını oku"nun bir basışta getirdiği kelime (eserin dili)
PLACE_WORDS = (12, 60)                  # S38: rastgele yerin en az kelimesi; bu kadar olunca paragraf sonunda durur
PLACE_CHARS = 1200                      # ve en çok karakteri (cümle bölünmez)
PLACE_TRIES = 200
UNREAD_ARABIC = "[Arapça: çözülemedi]"   # Elmalılı'nın okunamayan Arapçası
READ_SCAN = 1000                        # bir basışta bakılan en çok cümle
MAX_RESULTS = 50
PLACES_CAP = 300                # A5.1: `count_places` listesinde en çok yer
CONCORDANCE = 20                # konkordansta bölüm başına en çok cümle
CONCORDANCE_SECTIONS = 13       # konkordansta en çok bölüm (tefsirde bir âyetin müfessirleri)
VERSE_SPAN = 5                  # bundan uzun âyet aralığı âyetlere açılmaz (bütün bir bölümü işleyen birim)
VERSE_UNIT = re.compile(r"^[a-z]+/(\d+)/(\d+)(?:-(\d+))?$")    # tefsir birimi: eser/sûre/âyet(-son)
MAX_SIGNATURES = 5     # S13.12: bölüm künyesinde en çok imza
FEW_HITS = 10          # S13.11: bundan az sonuçta kelime başı aramasının sayısı da verilir
PREVIEW_CHARS = 400      # arama sonucunda gösterilen en uzun cümle metni
ANNOTATED_ARABIC = ("ayet", "hadis")   # okurken meali ve kaynağı gösterilen Arapça türleri
# Eski adla anılan, metni başka yerde duran bölümler: bölüm kimliği -> {name, elsewhere, rule?, evidence}
OLD_NAMES = json.loads((Path(__file__).parent / "books" / "old_names.json").read_text(encoding="utf-8"))["sections"]
# S13.12: risalelerin metinde anıldıkları adlar ("İhlâs Risalesi" -> lemalar/20, lemalar/21), kanıtlarıyla
RISALE_NAMES = json.loads((Path(__file__).parent / "books" / "risale_adlari.json").read_text(encoding="utf-8"))["names"]
# S13.14: bölümlerin kendi metninden anlaşılmayan olguları (yazılmamış kısımlar); künyede verilir
SECTION_NOTES = json.loads((Path(__file__).parent / "books" / "bolum_notlari.json").read_text(encoding="utf-8"))["notes"]
POINTS_TO_NOTE = ("The text sends the reader to these places for its point (points_to, from the sentence that does, or "
                  "from a heading that calls its section a supplement (zeyl) to a place): read them before saying what "
                  "the text holds there or that it does not treat it.")
# B16 Tur 7: bir `read_section` sayfasının en çok karakteri (sıkıştırılmış JSON); Claude Code 54 bin karakteri
# reddetti (MCP sonucu ≈25 bin token sınırı)
PAGE_CHARS = 40_000
PARTIAL_PAGE_NOTE = ("This page is only part of the section: read on with next_cursor before saying what the whole section "
                     "says or does not say.")
PARTIAL_PASSAGE_NOTE = ("These are only some of the section's sentences: read the section before saying what it says as a "
                        "whole or what it does not say.")


HADITH_NOTE = ("hadith_support is evidence, not a verdict: found = the Arabic occurs word for word in a report and is long "
               "enough to identify it; partly_found = a report carries most of it (it may be abridged, altered or quoted by "
               "meaning); located_chapter = a short part that occurs in the cited chapter of the cited book at this place; "
               "read_chapter = two blind model readers found the same saying (often in other words or abridged) in the "
               "region of the cited book the citation points to (read_reports); "
               "cited = a hadith book is cited for it, its report was not identified from the text, any reports "
               "listed only share its words; phrase_found = the words occur in a report but are too short to identify it, "
               "and no book is cited: do not present that report as its source; marked = only the source marks it as a "
               "hadith; unsupported = nothing beyond the words around it. Not found never means it is not a hadith: the "
               "author often gives a hadith in his own words. reports is a selection, reports_total counts them. "
               "cited_in lists the printed references as they stand (qualifier: see, iktibas, by_meaning); they are the "
               "publishers', not the author's, and were not checked against the books. "
               "A report may come from a tafsir or history "
               "book, or from a book that lists forged reports (book_note): name the book. Give grades only as listed, with each scholar's name. "
               "hadith_library_id is the report's id in the Hadith Library (its get_hadith): the id here may use another "
               "numbering (bukhari:1 is not bukhari/1), never build one from it.")


MENTIONED_NOTE = ("mentioned_in_entries: the saying occurs word for word only inside the commentary of these entries "
                  "of Fayd al-Qadir or Kashf al-Khafa, next to a source reference (رواه، أخرجه …). The entry is "
                  "about another saying: it is not a report of this one and does not count as evidence for it. Say "
                  "that the book mentions it there, with the entry's id.")
# Model okuması ve rivayet denetimi (`hadis_okumalar.py`): yalnız yerel profilde dolu. Hüküm değildir.
READING_NOTE = ("model_readings and report_flags come from two model readers and rule-based checks, not from a hadith "
                "scholar: they are leads, never a verdict. A candidate the readers called the same saying (same: true) "
                "is a likely variant wording or the author's rendering by meaning (relation), not a verified source; "
                "say so and keep hadith_support as the evidence. verdicts are the book's own words after a report, "
                "one scholar's view: give them with the book's name.")
# E7.5: yalnız Türkçe aktarılan hadislerin model okuması (`hadis_turkce_okuma.py`); tablo yalnız yerel profilde.
TURKISH_READING_NOTE = (
    "MODEL READING, NOT A VERDICT: these sayings are given in the works only in Turkish, as the author's rendering; "
    "two model readers, each without seeing the other, read each against reports found by meaning and both called it "
    "the same saying or a part of the report. No hadith scholar has checked this. Say it is a model reading and that "
    "the Turkish is the author's rendering, not the report's wording; never call the saying sound or weak yourself. "
    "reader_notes are the readers' reasons (they often name a difference: give it). book_notes are the book's own "
    "words around a grading term (Haythami in Majma', Munawi in Fayd, al-Tirmidhi, al-Hakim): give them with the "
    "book's name; layers are other scholars' grades, with their names. hadith_library_id opens the report on the "
    "hadith server (get_hadith). human_readings, where present, are a project reader's judgement after reading the "
    "saying beside these reports (not a hadith scholar, not a verdict): same_saying, partly (the saying gives part of "
    "the report or differs from it), not_a_match or unsure, with the reader's note; give it as a reader's reading, "
    "never by name.")
FLAG_TEXT = {"denied": "a report is followed by words denying it is a hadith",
             "other_saying": "a report attributes it to someone else",
             "only_caution": "found only in books that collect weak or forged reports",
             "no_prophet": "no report attributes it to the Prophet",
             "no_chain": "no report carries a chain of narrators",
             "weakened": "a report is followed by words weakening it"}


def _report_summary(row) -> dict:
    """Derece yalnız âlimin adıyla; Buhârî ve Müslim'de hadis başına derece yoktur, uydurulmaz."""
    record = {"id": row["id"], "book": row["title"], "number": row["number"]}
    if row["grades"]:
        record["grades"] = [{"scholar": s, "grade": g} for s, g in json.loads(row["grades"])]
    elif row["id"].split(":")[0] in ("bukhari", "muslim"):
        record["collection_note"] = "In this Sahih; no per-hadith grade is held."
    if CAUTION_BOOKS.search(row["title"]):
        record["book_note"] = "This library's note, not the book's: this book collects weak or forged reports: a match here means the saying is discussed there, not that it is sound, and it may be listed as forged."
    return record


DHAL_DAL_MAX = 16                              # K27.3: denenecek en çok iskelet


def _dhal_dal_keys(text: str) -> list[str]:
    """K27.3: metnin harf iskeleti, kelimelerinde ذ ile د yer değiştirilerek (kelime kelime; asıl iskelet hariç)."""
    choices = []
    for word in text.split():
        sk = skeleton(word)
        if sk:
            choices.append(list(dict.fromkeys([sk, sk.replace("ذ", "د"), sk.replace("د", "ذ")])))
    keys = [""]
    for options in choices:
        keys = [k + o for k in keys for o in options][:DHAL_DAL_MAX * 3]
    original = "".join(c[0] for c in choices)
    return [k for k in dict.fromkeys(keys) if k != original][:DHAL_DAL_MAX]


SPELLING_FINAL = {"t": "d", "p": "b"}          # K13.1: bugünkü yazımın son harfi -> metnin yazımı
SPELLING_RATIO = 5
SPELLING_EXCLUDED = frozenset({"kurt"})        # kurt / Kürd: süzgeçten geçen iki ayrı kelime (B18 ölçümü)


def _same_as_source(meal: str | None, source: str | None) -> bool:
    """K22.2 (B18, 2026-12-06): kaynağın meal alanı künyesiyle aynıysa (aramanın yazımıyla; genelde 116 parça, çoğu
    Osmanlıca ciltlerde: "İmam-i Gazâli, İhyâu Ulûmi'd-Dîn, 3:75.") meal değildir: `publisher_translation`
    verilmez, künye `source`'ta kalır. Veri değişmez."""
    return bool(meal and source) and search_words(meal) == search_words(source)


def _arabic_record(row) -> dict:
    """Bağlamdan çıkarılan hadis adaydır, doğrulanmamıştır: model bunu bilmeli."""
    record = {k: row[k] for k in ("text", "kind", "publisher_translation", "source") if row[k]}
    if _same_as_source(record.get("publisher_translation"), record.get("source")):
        del record["publisher_translation"]
    if row["kind_source"] == "baglam":
        record["kind_unverified"] = True
    if row["hadith_support"]:
        record["hadith_support"] = row["hadith_support"]
    if "model_reading" in row.keys() and row["model_reading"]:
        record["model_reading"] = "find_hadith lists two model readers' leads for it (not a verdict)"
    return record
PARALLELS_NOTE = (
    "parallels: groups (kunye/N) of reports in the hadith books that share this report's wording, found mechanically "
    "by words, not a ruling that they are one hadith; the Hadith Library's get_parallels lists them (its id for this "
    "report: hadith_library_id). Never call them the same narration or rule on them.")
MAX_CITATIONS = 12       # find_hadith'in bir parça için döndürdüğü en çok künye
MAX_LINKS = 30           # find_ayah'ın bir âyet için döndürdüğü en çok ilişki
MAX_AYAHS = 30           # get_ayah'ın bir seferde döndürdüğü en çok âyet (bağlam hariç)
QURAN_ATTRIBUTION = ("Arabic text: Tanzil Project (tanzil.net), Medina Mushaf script. Translation: Türkiye Diyanet "
                     "Vakfı, via Tanzil (non-commercial use).")
# Kaynağın âyet numarası Kur'ân metniyle tutmuyorsa modele giden uyarı (build_db, `ayah_check`).
AYAH_CHECK_NOTES = {
    "near": "the quoted text is in a neighbouring verse, not exactly the one the source names",
    "dizgi_suphesi": "possible misprint: the text differs from the named verse and may be a printing error, not the "
                     "author's wording. Quote the work as it stands, say so, and take the verse's own text from get_ayah",
    "iktibas": "the quoted text does not match the named verse word for word: the author's adapted quotation or "
               "abridgement. Quote the work as it stands; take the verse's own text from get_ayah",
}


def old_names_note() -> str:
    """Sunucu talimatı için eski adlar listesi: "Otuz Birinci Mektub = lemalar (its Nth Lem'a is lemalar/N)"."""
    return "; ".join(f"{e['name']} = {', '.join(e['elsewhere'])}" + (f" ({e['rule']})" if "rule" in e else "")
                     for e in OLD_NAMES.values() if e.get("instructions", True))


def _elsewhere(node_id: str) -> dict:
    """Bölümün metni başka yerdeyse sonuca eklenecek alan; değilse boş."""
    entry = OLD_NAMES.get(node_id)
    if entry is None:
        return {}
    return {"text_elsewhere": {k: entry[k] for k in ("elsewhere", "rule", "evidence") if k in entry}}


# K6.3 (B18, 2026-12-06): aslı Arapça eserle Türkçesinin bölüm kimlikleri paraleldir (isaratul-icaz-arabi/… ↔
# isaratul-icaz/…); kural yalnız talimattaydı, eklenti Türkçesini Latin harfli aramalarla aradı (AR35, 7 boş çağrı).
# `read_section` ve `get_outline` öbür dildeki bölümün kimliğini verir, yalnız o kimlik varsa.
from risale_mcp.arabic_kinds import TURKISH_TWIN  # noqa: E402
PARALLEL_WORKS = TURKISH_TWIN | {tr: ar for ar, tr in TURKISH_TWIN.items()}


def _default_scope(work: str | None, group: str | None, include_related: bool) -> str | None:
    """Süzgeçsiz arama yalnız külliyata bakar: günümüz Türkçesiyle yazılmış ilgili kaynaklar asıl metnin önüne geçmesin."""
    return None if work or group or include_related else Collection.KULLIYAT


RISALE_REFS_NOTE = ("Places in the Risale-i Nur tied to this verse (kind: isaret, acilis, izah, dayanak, risale; strong "
                    "first), given by id and citation only: the text is on the Risale-i Nur server. Give them first. A "
                    "Risale passage is not called a tafsir of the verse: name the kind of tie.")

def _madhhab(slug: str) -> str | None:
    """Fıkıh eserinin mezhebi (`Work.madhhab`, E10; veritabanında değil, katalogda: şema değişmesin)."""
    from risale_mcp.catalog import _BY_SLUG
    work = _BY_SLUG.get(slug)
    return work.madhhab if work else None


def _inline_base(slug: str) -> dict:
    """B16 Tur 15: şerhin içinde ayraçla geçen asıl metin (`catalog.klasik.INLINE_BASE_TEXT`); okuma araçlarında."""
    from risale_mcp.catalog.klasik import INLINE_BASE_TEXT
    base = INLINE_BASE_TEXT.get(slug)
    return {"base_text": f"Words in parentheses ( … ) are {base}, the base text this book explains: not the "
                         "commentator's words."} if base else {}


class LibraryError(ValueError):
    """Modelin düzeltebileceği hata: bilinmeyen kimlik, geçersiz sorgu…"""


def _preview(text: str) -> str:
    return text if len(text) <= PREVIEW_CHARS else text[:PREVIEW_CHARS].rsplit(" ", 1)[0] + " …"


REF_SEP = " › "


# Shamela baskıları âyeti { } içine alır ("تعالى: {وإن…"); ChatGPT kaynakçayı tam bu işarette kesti (2026-11-09: yedi
# satırdan yalnız birinin yarısı yazıldı). Gösterilen ilk kelimelerde âyetin kendi işareti ﴿ ﴾ olur; metin değişmez,
# atıf denetimi ikisini de yok sayar.
_BRACES = str.maketrans({"{": "\uFD3F", "}": "\uFD3E"})


def opening(incipit: str, text: str) -> str:
    """Kullanıcıya gösterilen ilk kelimeler; cümle daha uzunsa "…" ile."""
    words = incipit if len(incipit) >= len(text.rstrip()) else incipit + "…"
    return words.translate(_BRACES)


_PART_ID = re.compile(r"/p\d{3,}$")


LEMMA_TEXT_WORDS = 250                  # get_lemma: lemma başına verilen en çok kelime (gerisi get_passage ile)
LEMMA_NOTE = ("A lemma is the words of the verse a commentator quotes before explaining them; the parts after it, up "
              "to the next lemma, are its explanation. Lemmas are detected mechanically (confidence: high = the "
              "edition marks the words with braces, medium = two or more words match, low = one word): a reading aid, "
              "not the commentator's own division, and not a link between works. A work in missing has no lemma for "
              "these words: read its unit with find_ayah and read_section. Quote and cite each work apart.")


def _wanted_words(word: str, words: list[str]) -> set[int]:
    """İstenen kelimeler: numara ("3"), aralık ("2-3") ya da Arapça söz (iskelet eşleşmesi; ardışık)."""
    w = word.strip()
    if re.fullmatch(r"\d+(?:\s*-\s*\d+)?", w):
        a, _, b = w.partition("-")
        lo, hi = int(a), int(b or a)
        return {i for i in range(lo, hi + 1) if 1 <= i <= len(words)}
    want = [skeleton(x) for x in w.split() if skeleton(x)]
    skel = [skeleton(x) for x in words]
    for s in range(len(skel)):
        if skel[s:s + len(want)] == want:
            return set(range(s + 1, s + len(want) + 1))
    if len(want) == 1:                          # tek kelime: önek ve ekleriyle ("الغيب" → "بالغيب")
        hits = {i + 1 for i, x in enumerate(skel) if want[0] and want[0] in x}
        return hits
    return set()


RENUMBERED_NOTE = ("The ids of this work were renumbered on {date} ({why}): {old} is now {new}. "
                   "Use the new id from here on.")
# Eşlemenin adı (`kimlik_esleme`, `sentence_aliases.note`) -> tarih ve sebep; bilinmeyen ad A6'nınkini alır
RENUMBERED = {"a6-20261201": ("2026-12-01", "its long unpunctuated sentences were split into parts"),
              "b16-20261202": ("2026-12-02", "the unit became the part: sentences cut at page breaks were joined, "
                                             "and in sparsely punctuated works the edition's paragraphs are kept"),
              "b16b-20261202": ("2026-12-02", "the unit became the part: the edition's sparse punctuation cannot show "
                                              "where a sentence ends, so its paragraphs are no longer joined across "
                                              "pages"),
              "b16c-20261202": ("2026-12-02", "the unit became the part: this edition has no punctuation, so its long "
                                              "stretches were split where an objection, a reply or a new speaker "
                                              "begins"),
              "b16d-20261202": ("2026-12-02", "its sections were rebuilt so that each opens at its own heading (many "
                                              "headings had been left inside the section before), and the work's "
                                              "sections took new ids (ihya/k29)"),
              # B20 (2026-12-07): B18.2'nin eşlemeleri de A6'nın sebebini söylüyordu
              "b18-2-tefsir": ("2026-12-06", "a part no longer ends inside brackets or quotation marks"),
              "b18-2-klasik": ("2026-12-06", "a part no longer ends inside brackets or quotation marks, and some "
                                             "sections were rebuilt at their own headings"),
              "b18-2-risale": ("2026-12-06", "some sections were rebuilt: a line that refers to another treatise no "
                                             "longer opens a section, and a heading was separated from its subtitle"),
              "b18-2-d": ("2026-12-07", "a short paragraph of a compilation that had been tied to an unrelated place "
                                        "in another volume now keeps its own text, so the sentence numbers after it "
                                        "moved"),
              "b20-k21": ("2026-12-07", "the line that opens a chapter's base text (matn), which the edition prints "
                                        "before the chapter's heading, moved into its own chapter")}


# B16 (Y1): klasik Arapçada baskının noktası cümleyi bölebilir; harf-i cerle, "أو", "إلا", "أي", "لأن" gibi bir
# sözle başlayan parça önceki parçanın devamıdır (Bidâye: "…إذا قارنته اللذة أو قصد اللذة." | "في تفصيل لهم في ذلك …
# فإنهم لم يشترطوا لذة … وهو مذهب مالك": özne öncekinde). `get_passage` böyle bir parçayı önceki parçayla verir.
# ثم, لكن, بل ile yeni cümle de başlar: sayılmaz. Lemma ("{…}") sayılmaz.
MID_THOUGHT = re.compile(r"[\s(«\"\[]*(?:في|من|على|عن|إلى|الى|حتى|أو|او|إلا|الا|أي|اي|بأن|لأن)(?=[\s)»\"\]،:]|$)")
# B16 Tur 3 (C4): seyrek noktalı eserde sayfa sınırında parçalar birleşmez (A6); sayfa sonunda noktasız biten parça
# sonraki sayfadaki parçayla sürer. Kural ve kimlikler değişmez, `get_passage` işaret koyar.
PART_END = tuple(".؟?!:»)\"”]…")
PAGE_CUT_NOTE = ("A part marked continues ends mid-sentence at the end of a printed page and goes on in the part it "
                 "names; continues_from marks a part whose sentence began in the part it names. Read them together.")
LEAD_IN_NOTE = ("{first} starts in the middle of a thought (its subject or verb is in the part before): {lead} is shown "
                "before it (target: false). Read them together before saying what the passage says.")
# B16 Tur 26: get_passage'ın aralığı 100 cümleye, bağlamı iki yana 50'ye kadar çıkar; uzun parçalı eserlerde sonuç
# 170 bin karaktere ulaşıyordu (Desûkî). PAGE_CHARS'ı aşarsa önce bağlam, sonra aralığın sonu kısalır.
NOTE_MARGIN = 400            # kesilen sonuca eklenecek not için pay, karakter
PASSAGE_CONTEXT_CUT_NOTE = "Context reduced to {n} sentences on each side to keep the result within its size limit."
PASSAGE_RANGE_CUT_NOTE = ("The range is too long for one result: shown up to {last}. Read on with get_passage from {next} "
                          "before saying what the whole range says.")


def unit_word(sentence_id: str) -> str:
    """Atıf biriminin adı: A6'dan sonraki tefsirlerde "parça" (`…/p012`), öbürlerinde "cümle"."""
    return "parça" if _PART_ID.search(sentence_id) else "cümle"


# K18.1 (B18, 2026-12-06): baskının uzun ara başlıkları kaynakça satırını okunmaz yapıyordu (Tabakât'ta satır ≈570
# harf, aynı zincir beş yedi kez; UM95). Atıfın gösteriminde eserin adı ve en alttaki başlık arasındaki 12 kelimeden
# uzun başlık ilk 8 kelimesi ve "…" ile kısalır; kimlik, veri ve `ref` değişmez. Bütün sunucular (Risale'de 34 ara başlık).
LONG_HEADING_WORDS = 12
SHORT_HEADING_WORDS = 8


def short_path(section_ref: str) -> str:
    parts = section_ref.split(REF_SEP)
    for i in range(1, len(parts) - 1):
        words = parts[i].split()
        if len(words) > LONG_HEADING_WORDS:
            parts[i] = " ".join(words[:SHORT_HEADING_WORDS]) + "…"
    return REF_SEP.join(parts)


def cite(section_ref: str, opening_words: str, count: int = 1, unit: str = "cümle", lang: str = "tr") -> str:
    """Kullanıcıya gösterilen atıf: yol › “ilk kelimeler…”; ardışık cümlelerde “…” ile başlayan N cümle. K12.1:
    `lang` okuyucunun dili, kalıp sözler onda (`cite_dili`)."""
    quoted = f"{cite_dili.path(short_path(section_ref), lang)} › “{opening_words}”"
    return quoted if count == 1 else cite_dili.range_phrase(quoted, count, unit, lang)


# Arama sonuçlarına eklenen hatırlatma: claude.ai gibi genel istemcilerde model aramadan doğrudan cevaba geçiyordu
# (2026-10-28, kullanım kaydı: iki arama, hiç okuma ve denetim yok).
# Tercüme eserin müellifin o dilde yazdığı bölümünde (`Work.original_sections`) `translation` yerine gider.
ORIGINAL_TEXT = "The author wrote this section in this language himself: it is the original, not a translation."
SEARCH_NOTE = ("These are candidates, not evidence. Before relying on one, read it in context with get_passage(id, "
               "context=2) or read_section. Quote the text itself in a > block and get the answer's Kaynaklar list "
               "from cite; never give sentence numbers.")

# B18.4 (Tur 3, C7): ciltlerin Fihrist'i her bölümü bir iki cümleyle özetler (genelde ≈2.000 cümle); arama asıl
# metinle yan yana getiriyor, model özet satırını müellifin o bölümdeki sözü diye alıntıladı (AH19). Fihristelerin
# yazarı belirsiz olduğu için `authority` verilmez (kullanıcının kararı, 2026-12-06): yalnız asıl bölüm gösterilir.
INDEX_NOTE = ("index_of: this sentence is a line of the volume's index (Fihrist), a summary of the section it names, "
              "not that section's own text. Read and quote the section itself (index_of) for what the text says.")
_INDEX_ID = re.compile(r"^([^/]+)/fihrist/(.+)$")
_INDEX_ROOT = re.compile(r"^(?:lema|soz|mektub|sua)-0*(\d+)$")


def hit_cite(sentence_ref: str, incipit: str, text: str) -> str:
    """Arama sonucundaki cümlenin kullanıcıya gösterilecek atfı (yol › “ilk kelimeler”)."""
    return cite(sentence_ref.rsplit(REF_SEP, 1)[0], opening(incipit, text))


QUOTATIONS_CUT_NOTE = ("Too many quotations to list them all: each work shows only its first {n} (strong first) of "
                       "quotations_total. Read each work's unit (units) for its treatment of the verse; to find more "
                       "places that quote it, search the work (work) for the verse's words.")


def _fit_quotations(result: dict) -> None:
    """B16 Tur 12: çok alıntılanan âyette (Mâide 5:6) `find_ayah` 15 eserin 30'ar alıntısıyla 55 bin karakter
    tutuyordu, Claude Code reddetti. Sonuç `PAGE_CHARS`'ı aşarsa eser başına alıntılar azaltılır (güçlüler önce
    kalır, `quotations_total` değişmez, birimler (`units`) hep kalır) ve not düşülür."""
    def size() -> int:
        return len(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    if size() <= PAGE_CHARS:
        return
    works = result["classical_works"]
    for n in (10, 5, 3, 1, 0):
        for w in works:
            del w["quotations"][n:]
        result["classical_note"] = QUOTATIONS_CUT_NOTE.format(n=n)
        if size() <= PAGE_CHARS:
            return


AYAH_LINE_NOTE = ("The edition's printed verse at the head of the unit: Qur'an text, not the author's sentence; "
                  "cite the verse with get_ayah.")


def _verse_target(target: str | None) -> tuple[int, int, int] | None:
    """"quran:2:6" ya da "quran:1:3-4" -> (sûre, ilk, son)."""
    if not target or not target.startswith("quran:"):
        return None
    sura, _, ayahs = target.removeprefix("quran:").partition(":")
    start, _, end = ayahs.partition("-")
    return int(sura), int(start), int(end or start)


def _ayah_span(start: int, end: int) -> str:
    return f"{start}" if start == end else f"{start}-{end}"


def _words(text: str) -> int:
    return len(text.split())


MATN_NOTE = ("This is the base text (matn) by {by} that the commentary explains, not the commentator's words "
             "(the edition's label المتن opens its paragraph).")
PARAGRAPH_LAYER_NOTE = ("A paragraph with layer has its own layer, whatever its section's: authority metin is the base "
                        "text (matn) by its author (by), not the commentator's words; authority serh is the commentary, "
                        "the work's author's words, though it stands in the base-text section.")
SHARH_NOTE = ("This paragraph is the commentary, the work's author's words, though it stands in the base-text section "
              "(the edition's label الشرح ends the line before it).")


def _paragraph_layer(raw: str | None) -> dict | None:
    """Paragrafın kendi katmanı (K6.1): `{authority: metin, by}` Îcî'nin metni, `{authority: serh}` metin bölümündeki
    şerh."""
    if not raw:
        return None
    layer = json.loads(raw)
    if layer.get("authority") == "metin":
        return {"authority": "metin", "by": layer.get("by"), "note": MATN_NOTE.format(by=layer.get("by"))}
    return {"authority": layer.get("authority", "serh"), "note": SHARH_NOTE}


ALSO_TREATED_NOTE = ("also_treated: a chapter (fasl) of this work on this verse that the edition places inside another "
                     "verse's unit; its heading names the verse. Read it (get_passage with its id, a range) before "
                     "relying on it; cite its own parts.")
_HEADING_PHRASE = re.compile(r"(?:(?:تفسير\s+)?قوله(?:\s+تعالى)?|تفسير)\s*:?\s*[«(\"]?([^،,:؛.«»()\"]+)")


def _verse_of_heading(text: str, verses: list[tuple[int, list[str]]]) -> int | None:
    """Fasıl başlığının andığı âyet (K10.2): "قوله"/"تفسير"den sonraki söz bir âyetin başıysa o, değilse sûrede yalnız
    bir âyette geçiyorsa o; yoksa None."""
    if not (m := _HEADING_PHRASE.search(text[:160])):
        return None
    words = search_words(m[1])
    for size in range(min(4, len(words)), 1, -1):
        phrase = words[:size]
        starts = [n for n, v in verses if v[:size] == phrase]
        if len(starts) == 1:
            return starts[0]
        inside = [n for n, v in verses if any(v[i:i + size] == phrase for i in range(len(v) - size + 1))]
        if len(inside) == 1:
            return inside[0]
    return None


def _placeholders(items) -> str:
    return ",".join("?" * len(items))


# Kaynakçanın alt satırları (`docs/kaynakca-plani.md`): alıntılanan cümledeki âyetin ve hadisin adresi. Meal girmez.
# Âyet: Kur'ân metniyle tutan numara notsuz; numarası olmayan âyet satıra girmez (adres uydurulmaz).
AYAH_LINE_NOTES = {"iktibas": "iktibas", "dizgi_suphesi": "numara metinle tutmuyor", "near": "komşu âyette"}
# Hadis: gösterilen künye nâşirindir. Derlemde künyedeki kitapta bulunmadıkça "doğrulanmadı" der.
HADITH_PARTLY = "lafız farkıyla bulundu"
HADITH_READ = "okumayla bulundu"          # künyenin bölgesinde iki kör okuyucu aynı söz dedi (kullanıcının kararı)
HADITH_UNVERIFIED = "doğrulanmadı"
_QUALIFIER_SUFFIX = {"iktibas": "iktibas", "by_meaning": "mânen"}


def _citation_text(raw: str, qualifier: str | None) -> str:
    """Künye kaynaktaki gibi (`hadis_kunye` artığını atmıştır); "bk." de kaynağındır, kalır."""
    return ("bk. " if qualifier == "see" else "") + raw


UNCREDITED = {"feyz", "kesfulhafa"}


def _in_books(report_ids: list[tuple[str, str]], books: set[str]) -> bool:
    """Bulunan rivayetlerden biri künyedeki kitaplardan birinde mi (Hadith API derlemi ya da Sanadset adı; HA2'den beri
    rivayetler hadis kütüphanesinden gelir: kimliğin öneki kütüphanedeki kitaptır, `mustedrek:4637`).
    B16 Tur 9 (ZH48): kütüphane rivayetinin başlığı Sanadset adıyla tutmadığı için künyedeki kitapta bulunan hadis
    (Müstedrek 4637, "أنا مدينة العلم") kaynakçada "doğrulanmadı" diye çıkıyordu. Şerh kitapları (`UNCREDITED`) sayılmaz:
    eşleşme çoğu yerde başka bir hadisin şerhinde geçen sözdür (Feyz 2 "آتي باب الجنة"nın şerhi; kararı bekliyor)."""
    titles = set()
    for b in filter(None, (BY_ID.get(book) for book in books)):
        titles |= {TITLES[b.api]} if b.api else set(b.sanadset)
    library = {CITED_BOOK[book] for book in books if book in CITED_BOOK} - UNCREDITED
    return any(title in titles or rid.split(":", 1)[0] in library for rid, title in report_ids)


class _Rows(list):
    """Kilit içinde okunmuş sorgu sonucu: imleç gibi kullanılır (`fetchone`, `fetchall`, döngü)."""

    def fetchone(self):
        return self[0] if self else None

    def fetchall(self) -> list:
        return list(self)


class LockedConnection:
    """Paylaşılan bağlantı (2026-12-02): MCP SDK eşzamanlı araç çağrılarını ayrı iş parçacıklarında çalıştırır, hepsi
    aynı `sqlite3.Connection`'ı kullanır (`check_same_thread=False`); aynı anda iki sorgu Python'un sqlite3 modülünde
    "SystemError: … returned NULL without setting an exception" veriyordu (sohbetin paralel ölçümünde, klasik veritabanı
    büyüyünce). Her sorgu kilit içinde çalışır ve sonucu tamamen okunur; bağlantı yalnız okumadır."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn, self._lock = conn, threading.Lock()

    def execute(self, *args) -> _Rows:
        with self._lock:
            return _Rows(self._conn.execute(*args).fetchall())

    def __getattr__(self, name):
        return getattr(self._conn, name)


class Library:
    def __init__(self, path: Path = DB_PATH, vectors_dir: Path | None = None) -> None:
        self.path = path
        self.vectors_dir = vectors_dir
        self._conn: sqlite3.Connection | None = None
        self._version: int | None = None
        self._semantic: tuple[sqlite3.Connection, SemanticIndex] | None = None
        self._lexicon: tuple[sqlite3.Connection, lugat.Lexicon] | None = None
        # S14.8: eser ve grup verilmemiş aramada (search, semantic_search) ve find_ayah'ın yerlerinde gizli eserler;
        # MCP sunucusunda boş, sohbet kendi kopyasında doldurur (Hizbü'l-Kur'ân: âyet Kur'ân'dan alınır). Eser ya da
        # grup verilirse aranır, kimlikle okunur.
        self.search_excluded: frozenset[str] = frozenset()

    @property
    def conn(self) -> sqlite3.Connection:
        """Veritabanı yeniden kurulunca (`build_db` dosyayı değiştirir) bağlantı yenilenir."""
        version = self.path.stat().st_mtime_ns if self.path.exists() else None
        if self._conn is None or version != self._version:
            self.close()
            self._conn, self._version = LockedConnection(connect(self.path)), version
        return self._conn

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    # ------------------------------------------------------------ eserler ve başlık ağacı

    def corpus_version(self) -> str | None:
        """Metnin sürümü (`manifest.py`): yayın etiketi, yayınlanmamışsa "unreleased:<özet>"; eski veritabanında yok."""
        meta = dict(self.conn.execute("SELECT key, value FROM meta WHERE key IN ('corpus_version', 'corpus_hash')").fetchall())
        if "corpus_version" in meta:
            return meta["corpus_version"]
        return f"unreleased:{meta['corpus_hash']}" if "corpus_hash" in meta else None

    def works(self, group: str | None = None) -> list[dict]:
        sentences = dict(self.conn.execute("SELECT work, count(*) FROM sentences GROUP BY work").fetchall())
        sections = dict(self.conn.execute("SELECT work, count(*) FROM nodes GROUP BY work").fetchall())
        written = dict(self.conn.execute("SELECT id, written FROM nodes WHERE parent_id IS NULL AND written IS NOT NULL"))
        rows = self.conn.execute(
            "SELECT slug, title, group_name, collection, authority, translation, author, language, status, note, built FROM works"
            + (" WHERE group_name = ?" if group else "") + " ORDER BY ord", [group] if group else []).fetchall()
        if group and not rows:
            groups = [r[0] for r in self.conn.execute("SELECT DISTINCT group_name FROM works ORDER BY ord")]
            raise LibraryError(f"Unknown group {group!r}; groups are: {', '.join(groups)}.")
        out = []
        for w in rows:
            record = {"id": w["slug"], "title": w["title"], "group": w["group_name"], "language": w["language"]}
            if w["collection"] != Collection.KULLIYAT:
                record["collection"] = w["collection"]
            if w["authority"] != Authority.MUELLIF:
                record["authority"] = w["authority"]
            if w["author"] and w["author"] != AUTHOR:
                record["author"] = w["author"]
            if w["translation"]:
                record["translation"] = True
            if w["built"]:
                record |= {"sections": sections[w["slug"]], "sentences": sentences.get(w["slug"], 0)}
            else:
                record |= {"available": False, "status": w["status"]}
            if w["note"]:
                record["note"] = w["note"]
            if w["slug"] in written:
                record["written"] = json.loads(written[w["slug"]])
            if refs := self._work_refs().get(w["slug"]):
                record["risale_refs"] = refs
            if madhhab := _madhhab(w["slug"]):                   # E10: fıkıh eserinin mezhebi (katalogdan)
                record["madhhab"] = madhhab
            out.append(record)
        return out

    def _risale_quotes(self, ids: list[str]) -> dict[str, list[dict]]:
        """Klasik profil (E5.4): İhyâ'nın bu cümlesinde lafzı geçen, künyesi İhyâ'yı gösteren Risale hadisleri (kimlik
        ve atıf; metin Risale sunucusunda). Tablo öbür profillerde yoktur."""
        if not ids or not self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'risale_quotes'").fetchone():
            return {}
        out: dict[str, list[dict]] = {}
        for r in self.conn.execute(f"SELECT sentence_id, risale_id, cite_as FROM risale_quotes WHERE sentence_id IN "
                                   f"({_placeholders(ids)}) ORDER BY rowid", ids):
            out.setdefault(r[0], []).append({"id": r[1], "cite_as": r[2], "link": "hadith wording, mechanical"})
        return out

    def _work_refs(self) -> dict[str, list[dict]]:
        """Klasik profil (E5): Risale'nin eseri andığı yerler, kimlik ve atıfla (metin Risale sunucusunda); eser
        Risale'de adıyla anılmıyorsa bunu söyleyen tek kayıt (`kind: unnamed`). Tablo öbür profillerde yoktur."""
        if not self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'work_refs'").fetchone():
            return {}
        out: dict[str, list[dict]] = {}
        for r in self.conn.execute("SELECT work, id, kind, target, note, cite_as FROM work_refs ORDER BY work, ord"):
            item = {"kind": r["kind"], "note": r["note"]} if r["kind"] == "unnamed" else \
                {"id": r["id"], "kind": r["kind"], "cite_as": r["cite_as"], "note": r["note"],
                 **({"section_here": r["target"]} if r["target"] else {})}
            out.setdefault(r["work"], []).append(item)
        return out

    def _node(self, node_id: str) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM nodes WHERE id = ?", (node_id,)).fetchone()
        if row is None:                          # yeni kaynakta yeri değişen eski bölüm (node_aliases)
            row = self.conn.execute("SELECT n.* FROM node_aliases a JOIN nodes n ON n.id = a.new_id "
                                    "WHERE a.old_id = ?", (node_id,)).fetchone()
        if row is None:
            hint = self._section_hint(node_id) if "/" in node_id else self._work_hint(node_id)
            raise LibraryError(f"No section with id {node_id!r}; {hint}.")
        return row

    SECTION_HINT_MAX = 12

    def _section_hint(self, node_id: str) -> str:
        """B20 Tur 1 (IJ05): bilinmeyen alt bölümde en yakın var olan üst bölüm ve onun alt bölümleri (Arapça
        İşârât'ın `…/2/mukaddime` bölümü Türkçesinde yok; model eşini tahmin etmişti)."""
        parent = node_id.rstrip("/")
        while "/" in parent:
            asked, parent = parent.rsplit("/", 1)[1], parent.rsplit("/", 1)[0]
            if self.conn.execute("SELECT 1 FROM nodes WHERE id = ?", (parent,)).fetchone():
                if covering := self._covering_unit(parent, asked):
                    return f"verse {asked} is treated in the unit {covering!r}: read that section"
                kids = [r[0] for r in self.conn.execute("SELECT id FROM nodes WHERE parent_id = ? ORDER BY seq LIMIT ?",
                                                         (parent, self.SECTION_HINT_MAX + 1))]
                more = ", …" if len(kids) > self.SECTION_HINT_MAX else ""
                listed = f" (its subsections: {', '.join(kids[:self.SECTION_HINT_MAX])}{more})" if kids else ""
                return f"the nearest existing section is {parent!r}{listed}; use get_outline to see section ids"
        # B20 Tur 2 (YS08): eser kimliği yanlışsa ("zamahseri/36/82") yalnız "use get_outline" diyordu
        return f"no work {node_id.split('/')[0]!r}: {self._work_hint(node_id.split('/')[0])}"

    def _covering_unit(self, parent: str, asked: str) -> str | None:
        """B20 Tur 2 (YS08): tefsirde âyet birimleri aralıklıdır (`kessaf/36/77-83`); "kessaf/36/82" istenince ilk 12
        alt bölüm "…" ile kesiliyor, 82'yi kapsayan birim söylenmiyordu. Sorulan numara (ya da aralığın başı) bir
        kardeş birimin aralığındaysa o birim."""
        if not (m := re.fullmatch(r"(\d+)(?:-\d+)?", asked)):
            return None
        n = int(m[1])
        for (kid,) in self.conn.execute("SELECT id FROM nodes WHERE parent_id = ? ORDER BY seq", (parent,)):
            if (r := re.fullmatch(r"(\d+)(?:-(\d+))?", kid.rsplit("/", 1)[1])) and int(r[1]) <= n <= int(r[2] or r[1]):
                return kid
        return None

    WORK_LIST_MAX = 40              # bundan az eserli kütüphanede bilinmeyen eser kimliği hatası listeyi verir

    def _work_hint(self, work: str) -> str:
        """Bilinmeyen eser kimliğinin ipucu. B16 Tur 28 (KC144 sohbet): "kashshaf" yalnız "use list_works" aldı, model
        listeyi ayrıca çağırdı; hadis kütüphanesinin `_book`'u (Tur 25) gibi yakın kimliği ve küçük kütüphanede
        kimlikleri söyler. B20 Tur 2 (MN06): başka kütüphanenin eseriyse o söylenir (klasikte "talikat" "did you mean
        'tarifat'?" alıyordu, Ta'likat Risale kütüphanesinin eseri)."""
        if other := self._other_library(work):
            return other.strip().rstrip(".")
        keys = [r[0] for r in self.conn.execute("SELECT slug FROM works WHERE built = 1 ORDER BY ord")]
        close = difflib.get_close_matches(work, keys, n=1, cutoff=0.6)
        hint = f"did you mean {close[0]!r}? " if close else ""
        if len(keys) <= self.WORK_LIST_MAX:
            return f"{hint}the work ids are: {', '.join(keys)}"
        return f"{hint}use list_works for work ids"

    def _work(self, work: str) -> sqlite3.Row:
        """`work` süzgecinin eseri. B16 Tur 25 (ZR127): bölüm kimliği ("sozler/22") de `_node`'dan geçiyor, süzgeç
        eser sütununa baktığı için sonuç sessizce boş dönüyordu (anlamsal aramada hiç, kelime aramasında Arapça
        okunuş ipucuyla); model "bulunamadı" diye sürdü. Bölüm verilirse eseri söylenir."""
        row = self._node(work)
        if row["id"] != row["work"]:
            raise LibraryError(f"{work!r} is a section of the work {row['work']!r}, not a work: give work="
                               f"{row['work']!r}, or read the section itself with read_section.")
        return row

    def _written(self, node: sqlite3.Row) -> dict | None:
        """Bölümün ya da içinde bulunduğu en yakın üst bölümün telif bilgisi; üst bölümdense `section` onu gösterir."""
        own = node["id"]
        while node["written"] is None and node["parent_id"]:
            # S13.11: aslı Türkçe bölüm (Mesnevî-i Nuriye › Mukaddime) tercümenin kaydını miras almaz ("Arapça …
            # Metnimiz tercümedir" diyordu, model `original_text` ile çelişkiye düşüp doğru sözünü geri aldı)
            if node["extra"] and json.loads(node["extra"]).get("original"):
                return None
            node = self._node(node["parent_id"])
        if node["written"] is None:
            return None
        return json.loads(node["written"]) | ({"section": node["id"]} if node["id"] != own else {})

    def _subtree(self, node: sqlite3.Row, max_depth: int | None = None) -> list[sqlite3.Row]:
        sql = "SELECT * FROM nodes WHERE work = ? AND ord BETWEEN ? AND ?"
        params: list = [node["work"], node["ord"], node["last_ord"]]
        if max_depth is not None:
            sql += " AND depth <= ?"
            params.append(max_depth)
        return self.conn.execute(sql + " ORDER BY ord", params).fetchall()

    def profile(self, root: sqlite3.Row) -> dict:
        """S13.12, bölüm künyesi: alt ağaçtaki hâşiye ve âyet sayısı, imzalar (mektubun kimin olduğu: imza
        paragrafının sözleri, kitap sırasıyla, en çok `MAX_SIGNATURES`). Model "tek hâşiye" diyordu (15 vardı);
        Lâhikalarda talebe mektubunu müellifinki sanıyordu."""
        span = (root["work"], root["ord"], root["last_ord"])
        inside = "JOIN nodes n ON n.id = p.node_id WHERE n.work = ? AND n.ord BETWEEN ? AND ?"
        hasiye = self.conn.execute(f"SELECT count(*) FROM paragraphs p {inside} AND p.kind = 'hasiye'", span).fetchone()[0]
        verses = self.conn.execute(
            "SELECT count(*) FROM arabic a JOIN paragraphs p ON p.id = a.paragraph_id "
            f"{inside} AND a.kind = 'ayet'", span).fetchone()[0]
        signatures = []
        for row in self.conn.execute(
                f"SELECT p.id, p.node_id, p.text FROM paragraphs p {inside} AND p.kind = 'signature' ORDER BY p.ord",
                span):
            text = row["text"] or " ".join(r[0] for r in self.conn.execute(
                "SELECT text FROM sentences WHERE paragraph_id = ? ORDER BY seq", (row["id"],)))
            text = " ".join(text.split())
            if text and len(signatures) < MAX_SIGNATURES:
                signatures.append({"signed": text, "section": row["node_id"]})
        out = {"hasiye": hasiye, "verses_quoted": verses}
        if signatures:
            out["signatures"] = signatures
        here = root["id"]
        if notes := [{"section": n["id"], "kind": n["kind"], "note": n["note"], "evidence": n["evidence"]}
                     for n in SECTION_NOTES
                     if n["id"] == here or here.startswith(n["id"] + "/") or n["id"].startswith(here + "/")]:
            out["notes"] = notes              # S13.14: bildirilen ama yazılmamış kısımlar gibi
        return out

    def _signed(self, node: sqlite3.Row) -> list[dict]:
        """B16 Tur 13: cümlenin içinde durduğu mektubun imzası: bölümün kendi imza paragrafları, yoksa üst
        bölümlerinkiler (eserin kökü hariç), en çok `MAX_SIGNATURES`. `profile` yalnız `read_section`'ın ilk
        sayfasında ve `get_outline`'da geliyordu; sohbet talebelerin mektubunu `get_passage`'la okuyup müellife
        verdi (LS70: `emirdag-lahikasi/emirdag-lahikasi-2/251`, "Kardeşleriniz Sâdık, İbrahim, Zübeyr")."""
        while node is not None and node["parent_id"]:
            signed = []
            for row in self.conn.execute("SELECT id, text FROM paragraphs WHERE node_id = ? AND kind = 'signature' "
                                         "ORDER BY ord", (node["id"],)).fetchall():
                text = row["text"] or " ".join(r[0] for r in self.conn.execute(
                    "SELECT text FROM sentences WHERE paragraph_id = ? ORDER BY seq", (row["id"],)))
                if text := " ".join(text.split()):
                    signed.append({"signed": text, "section": node["id"]})
            if signed:
                return signed[:MAX_SIGNATURES]
            node = self._node(node["parent_id"])
        return []

    def named(self, query: str) -> list[dict]:
        """S13.12: sorguda adıyla anılan risaleler ve metinlerinin yeri (`books/risale_adlari.json`). K13.1: kelime
        sonundaki d/b ile t/p bir sayılır ("İktisat Risalesi" -> "İktisad Risalesi")."""
        fold = lambda ws: [w[:-1] + {"d": "t", "b": "p"}[w[-1]] if len(w) >= 4 and w[-1] in "db" and w.isascii()
                           else w for w in ws]
        words = fold(search_words(query))
        out = []
        for entry in RISALE_NAMES:
            for alias in (entry["name"], *entry.get("aliases", ())):
                key = fold(search_words(alias))
                if key and any(words[i:i + len(key)] == key for i in range(len(words) - len(key) + 1)):
                    places = []
                    for ident in entry["ids"]:
                        try:
                            places.append({"id": ident, "ref": self._node(ident)["ref"]})
                        except LibraryError:
                            continue
                    if places:
                        out.append({"name": entry["name"], "sections": places,
                                    **({"note": entry["note"]} if entry.get("note") else {})})
                    break
        return out

    def outline(self, node_id: str, depth: int = 2) -> dict:
        """Düğüm ve `depth` kat alt bölümü; her düğümde alt ağacının ana metin cümle sayısı.
        Derinlik sınırında gizlenen alt bölümlerin sayısı `subsections`'dadır."""
        root = self._node(node_id)
        subtree = self._subtree(root)
        own = dict(self.conn.execute(
            "SELECT node_id, count(*) FROM sentences WHERE work = ? AND hasiye = 0 GROUP BY node_id",
            (root["work"],)).fetchall())
        # Alt ağaç kitap sırasında ord..last_ord aralığıdır; sayımlar önek toplamlarından bulunur.
        prefix = [0, *accumulate(own.get(n["id"], 0) for n in subtree)]
        first = root["ord"]
        child_count = defaultdict(int)
        for n in subtree:
            child_count[n["parent_id"]] += 1

        records: dict[str, dict] = {}
        for n in subtree:
            if n["depth"] > root["depth"] + max(depth, 0):
                continue
            record = {"id": n["id"], "title": n["title"]}
            if n["subtitle"]:
                record["subtitle"] = n["subtitle"]
            if n["written"]:
                record["written"] = json.loads(n["written"])
            record["sentences"] = prefix[n["last_ord"] - first + 1] - prefix[n["ord"] - first]
            if n["id"] != root["id"]:
                records[n["parent_id"]].setdefault("children", []).append(record)
            records[n["id"]] = record
        for node_id_, record in records.items():
            if "children" not in record and child_count[node_id_]:
                record["subsections"] = child_count[node_id_]
        # S13.17: bölümün (alt ağacıyla) ana metninin kelime sayısı, yalnız kökte: cümle sayısı noktalaması seyrek
        # baskılarda (Râzî) kapsamı göstermiyordu; âyet çalışması tefsir birimlerini bununla sıralar
        records[root["id"]]["words"] = self.conn.execute(
            "SELECT sum(length(trim(s.text)) - length(replace(trim(s.text), ' ', '')) + 1) FROM sentences s"
            " JOIN nodes n ON n.id = s.node_id WHERE n.work = ? AND n.ord BETWEEN ? AND ? AND s.hasiye = 0",
            (root["work"], root["ord"], root["last_ord"])).fetchone()[0] or 0
        out = {"work": root["work"], "ref": root["ref"], **records[root["id"]], "profile": self.profile(root),
               **_elsewhere(root["id"]), **self._parallel(root)}
        # K22.3 (B18, 2026-12-06): eserin kökünde eserin notu (aslı, tercümesi, baskısı); yalnız `list_works`'teydi,
        # sohbet onu çağırmadan Ta'likat'ın neyin şerhi olduğunu "belirtilmiyor" dedi (MT114)
        if not root["parent_id"] and (note := self.conn.execute(
                "SELECT note FROM works WHERE slug = ?", (root["work"],)).fetchone()) and note[0]:
            out["work_note"] = note[0]
        return out

    # ------------------------------------------------------------ okuma

    def read_section(self, node_id: str, cursor: str | None = None, max_words: int = 1500,
                     max_chars: int | None = PAGE_CHARS) -> dict:
        """Bölümü alt bölümleriyle birlikte kitap sırasıyla okur: başlıklar, paragraflar (cümleleriyle),
        hâşiyeler ve kaynaktaki eksikler. `max_words`'ü aşmadan paragraf sınırında keser.

        B16 Tur 7 (MN38): sayfa kelimeyle ölçülüyordu, ama cümle kimlikleri, mealler ve âyet kaynakları sonucu
        kelime başına 10–20 karaktere çıkarıyor (Münâcât 5.023 kelime: 54 bin karakter; Onuncu Söz 8.000 kelime: 107
        bin). Claude Code böyle sonucu hiç vermiyor ("exceeds maximum allowed tokens"), model bölümü okuyamadı. Sayfa
        `max_chars`'ı aşarsa daha az kelimeyle yeniden kesilir (paragraf sınırında, `next_cursor` ile sürer);
        `max_chars=None` (sohbete eklenen kaynak metni, Markdown) kesmez."""
        result = self._read_section(node_id, cursor, max_words)
        for _ in range(4 if max_chars else 0):
            size = len(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
            paragraphs = [i for i in result["items"] if "sentences" in i]
            words = sum(len((s.get("text") or "").split()) for i in paragraphs for s in i["sentences"])
            if size <= max_chars or len(paragraphs) <= 1:          # tek paragraf yine verilir
                break
            max_words = max(1, min(max_words, words) * max_chars * 9 // (size * 10))
            result = self._read_section(node_id, cursor, max_words)
        return result

    def _read_section(self, node_id: str, cursor: str | None, max_words: int) -> dict:
        root = self._node(node_id)
        nodes = self._subtree(root)
        node_ord = {n["id"]: n["ord"] for n in nodes}
        paragraphs = self.conn.execute(
            "SELECT p.* FROM paragraphs p JOIN nodes n ON n.id = p.node_id"
            " WHERE n.work = ? AND n.ord BETWEEN ? AND ? ORDER BY p.ord",
            (root["work"], root["ord"], root["last_ord"])).fetchall()

        # B16 Tur 14 (BS74): parça birimli eserde paragraf kimliği gösterilmez (C2), ama `next_cursor` paragraftı:
        # `…/p014` imleci "34.–43. parça" sayfasını açıyordu, model "sonraki sayfa 34. parçadan" diye `…/p034`
        # verdi ve hata aldı (aynı biçimde iki ayrı numaralama). Bu eserlerde imleç sayfanın ilk parçasıdır;
        # parça kimliği de, eski paragraf imleci de kabul edilir (parça önce: gösterilen numaralama odur).
        first_part = {}
        one = self.conn.execute("SELECT id FROM sentences WHERE work = ? LIMIT 1", (root["work"],)).fetchone()
        if paragraphs and one and _PART_ID.search(one["id"]):
            for row in self.conn.execute(
                    "SELECT s.id, s.paragraph_id FROM sentences s JOIN nodes n ON n.id = s.node_id"
                    " WHERE n.work = ? AND n.ord BETWEEN ? AND ? AND s.hasiye = 0 ORDER BY s.seq",
                    (root["work"], root["ord"], root["last_ord"])):
                if _PART_ID.search(row["id"]):
                    first_part.setdefault(row["paragraph_id"], row["id"])
        start = 0
        if cursor is not None:
            index = {p["id"]: i for i, p in enumerate(paragraphs)}
            start = None
            if first_part:
                para = self.conn.execute("SELECT paragraph_id FROM sentences WHERE id = ?", (cursor,)).fetchone()
                if para and para["paragraph_id"] in index and _PART_ID.search(cursor):
                    start = index[para["paragraph_id"]]
            if start is None:
                start = index.get(cursor)
            if start is None:
                raise LibraryError(f"Cursor {cursor!r} is not in section {node_id!r}; pass the next_cursor value as is.")
        # Önce sayfanın paragraflarını seç; cümleleri yalnızca onlar için oku.
        page, words = [], 0
        for p in paragraphs[start:]:
            cost = len((p["text"] or "").split()) or 50      # eşlenmiş paragrafın metni ana ciltte
            if page and words + cost > max_words:
                break
            page.append(p)
            words += cost
        next_cursor = paragraphs[start + len(page)]["id"] if start + len(page) < len(paragraphs) else None
        if next_cursor is not None and first_part:
            next_cursor = first_part.get(next_cursor, next_cursor)

        texts = self._paragraph_texts(page)
        gaps = defaultdict(list)
        for g in self.conn.execute("SELECT node_id, after, missing_blocks, note FROM gaps WHERE work = ?",
                                   (root["work"],)):
            gaps[g["after"] or g["node_id"]].append(
                {"gap": g["note"] or f"{g['missing_blocks']} block(s) missing at the source; text not invented."})

        verses = defaultdict(list)
        for v in self.conn.execute(
                "SELECT l.node_id, l.kind, l.sura, l.ayah_start, l.ayah_end, l.evidence_id FROM ayah_links l"
                " JOIN nodes n ON n.id = l.node_id WHERE l.scope = 'section' AND n.work = ? AND n.ord BETWEEN ? AND ?"
                " ORDER BY l.rowid", (root["work"], root["ord"], root["last_ord"])):
            verses[v["node_id"]].append({"verse": self._verse_ref(v["sura"], v["ayah_start"], v["ayah_end"]),
                                         "kind": v["kind"], "evidence": v["evidence_id"]})
        items: list[dict] = []
        heading_at = 0
        first_ord = node_ord[page[0]["node_id"]] if page else root["ord"]
        while heading_at < len(nodes) and nodes[heading_at]["ord"] < first_ord:
            heading_at += 1                  # devam eden okumada önceki başlıklar zaten verildi

        def headings_until(ord_: int, continued: bool = False) -> None:
            nonlocal heading_at
            while heading_at < len(nodes) and nodes[heading_at]["ord"] <= ord_:
                n = nodes[heading_at]
                item = {"section": n["id"], "title": n["title"], "ref": n["ref"]}
                if n["subtitle"]:
                    item["subtitle"] = n["subtitle"]
                if n["written"] and n["id"] != root["id"]:
                    item["written"] = json.loads(n["written"])
                if n["id"] in verses:
                    item["linked_verses"] = verses[n["id"]]
                if n["extra"]:                       # müfessirin birimi: âyetleri, basılı sayfası, katmanı (T6)
                    extra = json.loads(n["extra"])
                    if v := extra.get("verses"):
                        item["verses"] = self._verse_ref(v["sura"], v["start"], v["end"])
                    if extra.get("printed"):
                        item["printed"] = extra["printed"]
                    if extra.get("authority"):
                        item["layer"] = {k: extra[k] for k in ("authority", "by") if extra.get(k)}
                if continued and n["ord"] == ord_:
                    item["continued"] = True
                items.append(item)
                items.extend(gaps.get(n["id"], []))
                heading_at += 1

        # B16 Tur 3 (C2): parça birimli eserde paragraf kimliği (`…/p002`) parça kimliğiyle aynı biçimdedir ve başka
        # metni gösterir: gösterilmez (kimlikler değişmez; `next_cursor` Tur 14'ten beri sayfanın ilk parçasıdır).
        parts = any(_PART_ID.search(s["id"]) for t in texts.values() for s in t.get("sentences", []))
        for i, p in enumerate(page):
            headings_until(node_ord[p["node_id"]], continued=cursor is not None and i == 0)
            items.append({k: v for k, v in texts[p["id"]].items() if k != "id"} if parts else texts[p["id"]])
            items.extend(gaps.get(p["id"], []))
        if next_cursor is None:
            headings_until(root["last_ord"])           # metinsiz son alt bölümler
        result = {"section": root["id"], "ref": root["ref"], "items": items, "next_cursor": next_cursor}
        if any(item.get("layer") and "kind" in item for item in items):          # K6.1: paragrafın kendi katmanı
            result["paragraph_layer_note"] = PARAGRAPH_LAYER_NOTE
        if root["id"].endswith("/fihrist") or "/fihrist/" in root["id"]:        # B18.4: cildin fihristi
            if target := self._index_target(root["id"]):
                result["index_of"] = {"id": target, "ref": self._node(target)["ref"]}
            result["index_note"] = INDEX_NOTE
        if written := self._written(root):
            result["written"] = written
        if cursor is None:
            result["profile"] = self.profile(root)
        if (cursor is not None or next_cursor is not None) and (coverage := self._coverage(root, page)):
            result["coverage"] = coverage
        read = [s for p in page for s in texts[p["id"]].get("sentences", [])]
        headings = [i for i in items if "title" in i and "section" in i]          # K20.1: zeyl başlıkları
        if cursor is None and not any(h["section"] == root["id"] for h in headings):
            # okunan bölümün kendi başlığı ("Otuzikinci Söz: … Sekizinci Lem'ası'nı izâh eden bir zeyildir"); kendi
            # metni yoksa sayfada başlık olarak görünmez
            headings.insert(0, {"section": root["id"], "title": root["title"], "subtitle": root["subtitle"]})
        if points := self._points_to(root, read, headings):
            result["points_to"] = points
            result["points_to_note"] = POINTS_TO_NOTE
        return (result | _elsewhere(root["id"]) | self._parallel(root) | self._work_status(root["work"], root["id"])
                | _inline_base(root["work"]))

    def _parallel(self, root: sqlite3.Row) -> dict:
        """K6.3: aslı Arapça eserin bölümünün Türkçesi (ya da tersi), kimliği varsa."""
        other = PARALLEL_WORKS.get(root["work"])
        if not other:
            return {}
        ident = other + root["id"][len(root["work"]):]
        row = self.conn.execute("SELECT id, ref FROM nodes WHERE id = ?", (ident,)).fetchone()
        return {"parallel": {"id": row["id"], "ref": row["ref"]}} if row else {}

    def _coverage(self, root: sqlite3.Row, page: list[sqlite3.Row]) -> dict | None:
        """S13.14: sayfanın bölümün hangi cümleleri olduğu ("41–120 / 412"). Model uzun bölümün ilk sayfasından
        bütün bölüm hakkında hüküm veriyordu (Dokuzuncu Şuâ'nın İkinci Noktası, 100 cümlenin 26'sı)."""
        span = (root["work"], root["ord"], root["last_ord"])
        total = self.conn.execute("SELECT count(*) FROM sentences s JOIN nodes n ON n.id = s.node_id"
                                  " WHERE n.work = ? AND n.ord BETWEEN ? AND ?", span).fetchone()[0]
        ids = [p["id"] for p in page]
        if not total or not ids:
            return None
        first, count = self.conn.execute(f"SELECT min(seq), count(*) FROM sentences WHERE paragraph_id IN "
                                         f"({_placeholders(ids)})", ids).fetchone()
        if not count:
            return None
        before = self.conn.execute("SELECT count(*) FROM sentences s JOIN nodes n ON n.id = s.node_id"
                                   " WHERE n.work = ? AND n.ord BETWEEN ? AND ? AND s.seq < ?", (*span, first)).fetchone()[0]
        out = {"sentences": f"{before + 1}–{before + count}", "of": total}
        if before + count < total:
            out["note"] = PARTIAL_PAGE_NOTE
        return out

    def _points_to(self, root: sqlite3.Row, sentences: list[dict], headings: list[dict] = ()) -> list[dict]:
        """S13.14: okunan cümlelerdeki göndermeler (`pointers.py`); yalnız Türkçe külliyat ve ilgili eserlerde. K20.1:
        sayfanın zeyl başlıkları da (mecmuada değil: mecmuanın bölümü ana cildin metnidir)."""
        if not (sentences or headings) or not self._pointer_work(root["work"]):
            return []
        if headings and self.conn.execute("SELECT group_name FROM works WHERE slug = ?",
                                          (root["work"],)).fetchone()[0] == "mecmua":
            headings = ()
        exists = lambda ident: self.conn.execute("SELECT 1 FROM nodes WHERE id = ?", (ident,)).fetchone() is not None
        ref = lambda ident: self._node(ident)["ref"]

        def child(owner: str, slug: str) -> str | None:
            """Sahibin alt ağacında `slug` ile biten ilk düğüm (K20.1 b)."""
            row = self.conn.execute("SELECT id FROM nodes WHERE id > ? AND id < ? AND (id = ? OR id LIKE ?) "
                                    "ORDER BY seq LIMIT 1",
                                    (f"{owner}/", f"{owner}0", f"{owner}/{slug}", f"%/{slug}")).fetchone()
            return row["id"] if row else None
        return pointers.find(sentences, root["id"], exists, ref, headings, child)

    def _pointer_work(self, work: str) -> bool:
        row = self.conn.execute("SELECT collection, language FROM works WHERE slug = ?", (work,)).fetchone()
        return bool(row) and row["language"] == "tr" and row["collection"] in (Collection.KULLIYAT, Collection.ILGILI)

    def _paragraph_texts(self, paragraphs: list[sqlite3.Row]) -> dict[str, dict]:
        """Paragraf -> {id, kind, sentences, arabic?, hasiye_of?, canonical?}."""
        if not paragraphs:
            return {}
        ids = [p["id"] for p in paragraphs]
        canonical = defaultdict(list)
        for row in self.conn.execute(
                f"SELECT paragraph_id, source_paragraph_id FROM paragraph_sources WHERE paragraph_id IN ({_placeholders(ids)})"
                " ORDER BY paragraph_id, ord", ids):
            canonical[row[0]].append(row[1])
        sources = [s for group in canonical.values() for s in group]
        wanted = ids + sources
        sentences = defaultdict(list)
        for s in self.conn.execute(
                f"SELECT id, paragraph_id, text, printed FROM sentences WHERE paragraph_id IN ({_placeholders(wanted)}) ORDER BY seq",
                wanted):
            sentences[s["paragraph_id"]].append({"id": s["id"], "text": s["text"],
                                                 **({"printed": json.loads(s["printed"])} if s["printed"] else {})})
        if quotes := self._risale_quotes([x["id"] for group in sentences.values() for x in group]):
            for group in sentences.values():
                for x in group:
                    if x["id"] in quotes:
                        x["in_risale"] = quotes[x["id"]]
        arabic = defaultdict(list)
        for a in self.conn.execute(
                "SELECT a.paragraph_id, substr(p.text, a.span_start + 1, a.span_end - a.span_start) AS text,"
                " a.kind, a.kind_source, a.hadith_support, a.meal AS publisher_translation, a.source,"
                " EXISTS (SELECT 1 FROM hadith_readings h WHERE h.hadith_key = a.hadith_key AND h.same = 1) AS model_reading"
                " FROM arabic a JOIN paragraphs p ON p.id = a.paragraph_id"
                f" WHERE a.paragraph_id IN ({_placeholders(wanted)}) AND a.kind IN ({_placeholders(ANNOTATED_ARABIC)})"
                " ORDER BY a.paragraph_id, a.ord", [*wanted, *ANNOTATED_ARABIC]):
            arabic[a["paragraph_id"]].append(_arabic_record(a))
        source_refs = {}
        if sources:
            source_refs = dict(self.conn.execute(
                f"SELECT p.id, n.ref FROM paragraphs p JOIN nodes n ON n.id = p.node_id WHERE p.id IN ({_placeholders(sources)})",
                sources).fetchall())

        out = {}
        for p in paragraphs:
            record = {"id": p["id"], "kind": p["kind"]}
            if p["kind"] == "ayah":                  # müfessirin baskısındaki âyet satırı: cümle değil (T6)
                record |= {"text": p["text"], "note": AYAH_LINE_NOTE}
                if verse := _verse_target(p["verses"]):
                    record["verses"] = self._verse_ref(*verse)
            if p["kind"] == "hasiye":
                record["hasiye_of"] = p["anchor"] or p["parent_id"]
                if p["commentator"]:
                    record["commentary_by"] = p["commentator"]
            if "layer" in p.keys() and (layer := _paragraph_layer(p["layer"])):   # K6.1: etiketi yapışık katman
                record["layer"] = {k: v for k, v in layer.items() if k != "note"}   # not sayfada bir kez
            if p["id"] in canonical:
                # Mecmuada eşlenmiş paragraf: metin ve atıf ana cilttedir.
                group = canonical[p["id"]]
                record["canonical"] = {"paragraphs": group, "ref": source_refs.get(group[0])}
                record["sentences"] = [s for pid in group for s in sentences[pid]]
                record_arabic = [a for pid in group for a in arabic[pid]]
            else:
                record["sentences"] = sentences[p["id"]]
                record_arabic = arabic[p["id"]]
            if record_arabic:
                record["arabic"] = record_arabic
            out[p["id"]] = record
        return out

    # ------------------------------------------------------------ cümleler

    def _alias(self, sentence_id: str) -> tuple[str, str] | None:
        """Yeniden numaralanmış eski kimliğin yeni karşılığı (ilk, son); tablo yoksa ya da kimlik eski değilse None (A6)."""
        try:
            row = self.conn.execute("SELECT new_first, new_last, note FROM sentence_aliases WHERE old_id = ?",
                                    (sentence_id,)).fetchone()
        except sqlite3.OperationalError:            # A6'dan önce kurulmuş veritabanı
            return None
        return (row[0], row[1], row[2]) if row else None

    def resolve_old(self, passage_id: str) -> tuple[str, str | None]:
        """Eski kimlik ya da aralık yenisine çevrilir; değişmediyse aynısı ve None. Not modele gider."""
        first_id, _, last_id = passage_id.strip().partition("..")
        first_id, last_id = first_id.strip(), last_id.strip()
        full_last = (last_id if "/" in last_id else f"{first_id.rsplit('/', 1)[0]}/{last_id}") if last_id else ""
        a = self._alias(first_id) if first_id else None
        b = self._alias(full_last) if full_last else None
        if not a and not b:
            return passage_id, None
        nf = a[0] if a else first_id
        nl = (b[1] if b else full_last) if last_id else (a[1] if a else nf)
        if nl == nf:
            new = nf
        elif nl.rsplit("/", 1)[0] == nf.rsplit("/", 1)[0]:
            new = f"{nf}..{nl.rsplit('/', 1)[1]}"
        else:
            new = f"{nf}..{nl}"
        date, why = RENUMBERED.get((a or b)[2], RENUMBERED["a6-20261201"])
        return new, RENUMBERED_NOTE.format(date=date, why=why, old=passage_id.strip(), new=new)

    def _sentence(self, sentence_id: str) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM sentences WHERE id = ?", (sentence_id,)).fetchone()
        if row is None and (alias := self._alias(sentence_id)):      # A6: yeniden numaralanmış eski kimlik
            row = self.conn.execute("SELECT * FROM sentences WHERE id = ?", (alias[0],)).fetchone()
        if row is None:
            # B16 Tur 8: model bölüm kimliğini get_passage'a veriyordu (SN45: sozler/24/dal-05/meyve-03); ileti yolu söyler
            if self.conn.execute("SELECT 1 FROM nodes WHERE id = ?", (sentence_id,)).fetchone():
                raise LibraryError(f"{sentence_id!r} is a section id, not a sentence id: read it with "
                                   f"read_section({sentence_id!r}), or give get_passage a sentence id from it.")
            # B16 Tur 30: read_section'ın paragraf kimliği (KL153: cite'a "…/mektuplar/9/p001"); ileti "bölümü oku"
            # diyordu, paragrafın cümlelerini söyler
            if para := [r[0] for r in self.conn.execute(
                    "SELECT id FROM sentences WHERE paragraph_id = ? AND hasiye = 0 ORDER BY seq", (sentence_id,))]:
                span = para[0] if len(para) == 1 else f"{para[0]}..{para[-1].rsplit('/', 1)[1]}"
                raise LibraryError(f"{sentence_id!r} is a paragraph id, not a sentence id: its sentences are {span}. "
                                   f"Give a sentence id or a range first..last (at most 8 sentences).")
            # B16 Tur 9: bölümün kendi metni bitince numara alt bölümlerde baştan başlar (AB46: ayet-01/c009 yok,
            # metin cumle-05/c001'de); model numarayı sürdürüp hata alıyordu, ileti nerede sürdüğünü söyler
            node_id, _, tail = sentence_id.rpartition("/")
            if re.fullmatch(r"[cp]\d{3,}", tail) and self.conn.execute(
                    "SELECT 1 FROM nodes WHERE id = ?", (node_id,)).fetchone():
                own_ids = [r[0] for r in self.conn.execute(
                    "SELECT id FROM sentences WHERE node_id = ? AND hasiye = 0 ORDER BY n", (node_id,))]
                own = len(own_ids)
                subs = [r[0] for r in self.conn.execute(
                    "SELECT id FROM nodes WHERE parent_id = ? ORDER BY ord LIMIT 6", (node_id,))]
                if own or subs:
                    # B16 Tur 27: harf ve birim bölümün kendi kimliklerinden (parça birimli tefsirde p001..p062;
                    # istenen "c9999"dan alınınca "c001..c062" diyordu, c kimliği eski numarayla başka parçaya gider)
                    first, last = (own_ids[0].rsplit("/", 1)[1], own_ids[-1].rsplit("/", 1)[1]) if own else ("", "")
                    unit = "part" if first.startswith("p") else "sentence"
                    have = (f"its own text has {own} {unit}{'s' if own != 1 else ''} ({first}..{last})"
                            if own else "it has no text of its own")
                    more = (f"; the text after it is in its subsections, each numbered from 1: {', '.join(subs)}"
                            if subs else "")
                    raise LibraryError(f"No sentence {tail!r} in section {node_id!r}: {have}{more}. "
                                       f"Read the whole section with read_section({node_id!r}).")
            raise LibraryError(f"No sentence with id {sentence_id!r}; ids come from search, read_section or "
                               f"find_sentence.{self._other_library(sentence_id)}")
        return row

    def _other_library(self, an_id: str) -> str:
        """B16 Tur 24 (KR123): kimliğin eseri bu veritabanında yoksa ve başka bir kütüphanenin eseriyse onu söyleyen ek
        (eklenti Kurtubî'nin kimliklerini klasik sunucusunun cite'ına verip iki kez yalnız "No sentence" almıştı)."""
        slug = an_id.split("/", 1)[0]
        if self.conn.execute("SELECT 1 FROM works WHERE slug = ?", (slug,)).fetchone():
            return ""
        from risale_mcp.catalog import WORKS
        from risale_mcp.hadis_db import ORDER as HADITH_BOOKS
        names = {Collection.KULLIYAT: "Risale-i Nur Library", Collection.ILGILI: "Risale-i Nur Library",
                 Collection.TEFSIR: "Tafsir Library", Collection.KLASIK: "Classical Islamic Library"}
        work = next((w for w in WORKS if w.slug == slug), None)
        name = names.get(work.collection) if work else ("Hadith Library" if slug in HADITH_BOOKS else None)
        return (f" {slug!r} is a work of the {name}, not of this one: read and cite it with that connector's tools."
                if name else "")

    def passage(self, passage_id: str, context: int = 0, max_chars: int | None = PAGE_CHARS) -> dict:
        """Bir cümle ya da aralık ("…/c010..c015" veya iki tam kimlik), istenirse komşu cümlelerle.
        Ana metin cümlelerine bağlı hâşiyeler cümlenin altında gelir. Sonuç `max_chars`'ı aşarsa (B16 Tur 26) önce
        bağlam yarıya iner, yetmezse aralığın sonu sığan son cümleye çekilir ve devamı not edilir; `max_chars=None`
        (sohbetin Kaynaklar paneli) kesmez."""
        def size(result: dict) -> int:
            return len(json.dumps(result, ensure_ascii=False, separators=(",", ":")))

        result = self._passage(passage_id, context)
        if max_chars is None or size(result) <= max_chars:
            return result
        while context > 0:
            context //= 2
            result = self._passage(passage_id, context)
            if size(result) <= max_chars - NOTE_MARGIN:
                return self._add_note(result, PASSAGE_CONTEXT_CUT_NOTE.format(n=context))
        rows = [s["id"] for s in result["sentences"] if s.get("target", True)]
        if len(rows) < 2:
            return result
        lo, hi = 1, len(rows) - 1                          # sığan en uzun baş: rows[:k]
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if size(self._passage(f"{rows[0]}..{rows[mid - 1]}")) <= max_chars - NOTE_MARGIN:
                lo = mid
            else:
                hi = mid - 1
        last = rows[lo - 1]
        result = self._passage(f"{rows[0]}..{last}" if lo > 1 else rows[0])
        return self._add_note(result, PASSAGE_RANGE_CUT_NOTE.format(last=last, next=rows[lo]))

    @staticmethod
    def _add_note(result: dict, note: str) -> dict:
        result["note"] = f"{result['note']} {note}" if result.get("note") else note
        return result

    def _passage(self, passage_id: str, context: int = 0) -> dict:
        passage_id, renumbered = self.resolve_old(passage_id)
        first_id, _, last_id = passage_id.partition("..")
        first = self._sentence(first_id.strip())
        notes: list[str] = [renumbered] if renumbered else []
        if last_id:
            last_id = last_id.strip()
            if "/" not in last_id:                     # kısa biçim: aynı düğümde "c015"
                last_id = f"{first['id'].rsplit('/', 1)[0]}/{last_id}"
            last, note = self._range_end(last_id)
            notes += [note] if note else []
            if last["work"] != first["work"] or last["seq"] < first["seq"]:
                raise LibraryError("A range must run forward inside one work: first..last.")
            if last["seq"] - first["seq"] >= MAX_RANGE:
                if not renumbered:
                    raise LibraryError(f"Ranges are limited to {MAX_RANGE} sentences; use read_section for longer text.")
                last = self.conn.execute("SELECT * FROM sentences WHERE work = ? AND seq = ?",
                                         (first["work"], first["seq"] + MAX_RANGE - 1)).fetchone()
                notes.append(f"The old id covers more than {MAX_RANGE} parts; shown up to {last['id']}.")
        else:
            last = first

        hasiye_only = first["hasiye"] and last["hasiye"]
        main_filter = "" if hasiye_only else " AND hasiye = 0"
        rows = self.conn.execute(f"SELECT * FROM sentences WHERE work = ? AND seq BETWEEN ? AND ?{main_filter}"
                                 " ORDER BY seq", (first["work"], first["seq"], last["seq"])).fetchall()
        before = after = []
        if context > 0:
            context = min(context, MAX_RANGE // 2)
            before = self.conn.execute(
                f"SELECT * FROM sentences WHERE node_id = ? AND seq < ?{main_filter} ORDER BY seq DESC LIMIT ?",
                (first["node_id"], first["seq"], context)).fetchall()[::-1]
            after = self.conn.execute(
                f"SELECT * FROM sentences WHERE node_id = ? AND seq > ?{main_filter} ORDER BY seq LIMIT ?",
                (last["node_id"], last["seq"], context)).fetchall()

        if not before and not hasiye_only and (lead := self._lead_in(first)):      # B16 (Y1)
            before = [lead]
            notes.append(LEAD_IN_NOTE.format(first=first["id"], lead=lead["id"]))
        shown = [*before, *rows, *after]
        targets = {r["id"] for r in rows}
        hasiye = self._hasiye_of([r["id"] for r in shown]) if not hasiye_only else {}
        arabic = self._arabic_of([r["id"] for r in shown])
        quotes = self._risale_quotes([r["id"] for r in shown])
        out, cut = [], False
        for i, r in enumerate(shown):
            record = {"id": r["id"], "ref": r["ref"], "incipit": r["incipit"], "text": r["text"]}
            if r["printed"]:
                record["printed"] = json.loads(r["printed"])
            if not hasiye_only and (nxt := self._page_cut(r)):                         # B16 Tur 3 (C4)
                record["continues"], cut = nxt["id"], True
            if i == 0 and not hasiye_only and _PART_ID.search(r["id"]) and (prev := self.conn.execute(
                    "SELECT * FROM sentences WHERE node_id = ? AND seq < ? AND hasiye = 0 ORDER BY seq DESC LIMIT 1",
                    (r["node_id"], r["seq"])).fetchone()) and self._page_cut(prev):
                record["continues_from"], cut = prev["id"], True
            if before or after:
                record["target"] = r["id"] in targets
            if arabic.get(r["id"]):
                record["arabic"] = arabic[r["id"]]
            if hasiye.get(r["id"]):
                record["hasiye"] = hasiye[r["id"]]
            if quotes.get(r["id"]):
                record["in_risale"] = quotes[r["id"]]
            out.append(record)
        node = self._node(first["node_id"])
        result = ({"section": node["id"], "section_ref": node["ref"], "sentences": out}
                  | self._work_status(node["work"], node["id"]) | _inline_base(node["work"]))
        if node["work"] in self._layered_works():                       # muhakkikin girişi (T6), şerhin metni
            result |= self._passage_layer(node["work"], rows, out)
        if len(rows) > 1 and not hasiye_only:
            if len({r["node_id"] for r in rows}) > 1:
                notes.append("The range spans several sections; cite each section's sentences separately.")
            elif len(rows) > MAX_CITED:
                notes.append(f"Cite at most {MAX_CITED} consecutive sentences at once; quote the key part.")
            else:
                result["cite_as"] = cite(node["ref"], opening(rows[0]["incipit"], rows[0]["text"]), len(rows),
                                         unit_word(rows[0]["id"]))
        if not hasiye_only:
            total = self.conn.execute("SELECT count(*) FROM sentences WHERE node_id = ? AND hasiye = 0",
                                      (node["id"],)).fetchone()[0]
            # B16 Tur 27 (NS140): bağlam cümleleri de okunmuştur; yalnız istenenler sayılınca sohbetin eki
            # c008'i bağlam 3 ile okuyan cevaba "1/13 cümle" diyordu (yedi cümle gösterilmiş, üçü alıntılanmıştı)
            seen = len({r["id"] for r in shown if r["node_id"] == node["id"] and not r["hasiye"]})
            if seen < total:                         # S13.14: bölümün ne kadarı okundu
                result["of_section"] = {"sentences": seen, "of": total, "note": PARTIAL_PASSAGE_NOTE}
        if signed := self._signed(node):          # B16 Tur 13: talebe mektubu get_passage'la okununca da belli olsun
            result["signatures"] = signed
        if "/fihrist/" in node["id"] and (target := self._index_target(node["id"])):     # B18.4
            result["index_of"] = {"id": target, "ref": self._node(target)["ref"]}
            notes.append(INDEX_NOTE)
        if points := self._points_to(node, [{"id": r["id"], "text": r["text"]} for r in shown]):
            result["points_to"] = points
            result["points_to_note"] = POINTS_TO_NOTE
        if cut:
            notes.append(PAGE_CUT_NOTE)
        if notes:
            result["note"] = " ".join(notes)
        return result

    def _page_cut(self, row: sqlite3.Row) -> sqlite3.Row | None:
        """B16 Tur 3 (C4): parça sayfanın sonunda noktasız bitiyor ve aynı bölümün sonraki parçası yeni sayfada
        başlıyorsa o parça, değilse None."""
        if not _PART_ID.search(row["id"]) or row["hasiye"] or not row["printed"] or row["text"].rstrip().endswith(PART_END):
            return None
        nxt = self.conn.execute("SELECT * FROM sentences WHERE node_id = ? AND seq > ? AND hasiye = 0 ORDER BY seq "
                                "LIMIT 1", (row["node_id"], row["seq"])).fetchone()
        if nxt is None or not nxt["printed"]:
            return None
        here, there = json.loads(row["printed"]), json.loads(nxt["printed"])
        return nxt if (there.get("volume"), there.get("page")) != (here.get("volume"), here.get("page")) else None

    def _lead_in(self, first: sqlite3.Row) -> sqlite3.Row | None:
        """B16 (Y1): ortadan başlayan parçanın (`MID_THOUGHT`) aynı bölümdeki önceki parçası, yoksa None."""
        if not _PART_ID.search(first["id"]) or not MID_THOUGHT.match(first["text"]):
            return None
        return self.conn.execute("SELECT * FROM sentences WHERE node_id = ? AND seq < ? AND hasiye = 0 "
                                 "ORDER BY seq DESC LIMIT 1", (first["node_id"], first["seq"])).fetchone()

    def _range_end(self, sentence_id: str) -> tuple[sqlite3.Row, str | None]:
        """Aralığın son cümlesi. Bölümün son cümlesini aşan numara ("c029", bölümde 24 cümle varken)
        bölümün sonuna çekilir; model aralığın ucunu çoğu zaman tahmin eder."""
        try:
            return self._sentence(sentence_id), None
        except LibraryError:
            node_id, _, local = sentence_id.rpartition("/")
            number = re.fullmatch(r"[cp](\d+)", local)
            last = self.conn.execute("SELECT * FROM sentences WHERE node_id = ? AND hasiye = 0 ORDER BY n DESC LIMIT 1",
                                     (node_id,)).fetchone()
            if number is None or last is None or int(number[1]) <= last["n"]:
                raise
        return last, f"Section {node_id!r} has {last['n']} sentences; the range ends at {last['id']}."

    # ------------------------------------------------------------ okuma (S13.19.3)

    def read_on(self, ident: str, direction: str = "") -> dict:
        """Sohbetin Kaynaklar paneli: kaynağın metni ve "devamını oku" (kullanıcının kararları, 2026-12-02).

        `direction` boşsa ilk görünüm: cümle ya da aralıkta işaretli cümleler (`target`) ve Türkçe eserde içinde
        durdukları paragrafın tamamı, Arapça eserde önünden ve ardından birer cümle (parça); bölüm atfında bölümün
        başından bir okuma payı. `after` ya da `before`de `ident` panelde görünen son ya da ilk cümledir, ondan sonraki
        ya da önceki pay gelir. Pay (`READ_BUDGET`, kelime) dolunca paragraf sonunda durulur, paragraf çok uzunsa
        (payın iki katı) cümle sonunda; cümle hiç bölünmez. Yalnız ana metin, hâşiyeler cümlelerinin altında. Bölüm
        sınırında akış sürer, yeni bölümün başlığı `heading` ile gelir; eserin başında ve sonunda durur."""
        if direction not in ("", "after", "before"):
            raise LibraryError("direction is after or before.")
        if direction:
            anchor = self._sentence(ident)
            if anchor["hasiye"]:
                raise LibraryError("Reading on starts from a sentence of the main text.")
            budget = self._budget(anchor["work"])
            rows = self._read_from(anchor, direction, budget)
            if direction == "after":
                return self._reading(rows, set(), anchor["node_id"], anchor)
            out = self._reading(rows, set(), None, None)
            if rows and rows[-1]["node_id"] != anchor["node_id"]:    # öncesi başka bölümdeyse çapanın başlığı
                out["anchor_heading"] = self._heading(rows[-1]["node_id"], anchor["node_id"])
            return out
        node = self.conn.execute("SELECT id FROM nodes WHERE id = ?", (ident,)).fetchone()
        if node is None and "/" in ident and not re.search(r"/[cp]\d{3,}(\.\.|$)", ident):
            node = self.conn.execute("SELECT new_id FROM node_aliases WHERE old_id = ?", (ident,)).fetchone()
        if node is not None:                                       # bölüm atfı: bölümün başı
            first = self.conn.execute("SELECT * FROM sentences WHERE (node_id = ? OR node_id LIKE ?) AND hasiye = 0 "
                                      "ORDER BY seq LIMIT 1", (node[0], node[0] + "/%")).fetchone()
            if first is None:
                raise LibraryError(f"Section {ident!r} has no text.")
            rows = [first] + self._read_from(first, "after", self._budget(first["work"]), _words(first["text"]))
            out = self._reading(rows, set(), node[0], None)
            out["section_ref"] = self._node(node[0])["ref"]
            return out
        passage = self.passage(ident, max_chars=None)
        ids = [s["id"] for s in passage["sentences"]]
        rows = self.conn.execute(f"SELECT * FROM sentences WHERE id IN ({_placeholders(ids)}) ORDER BY seq",
                                 ids).fetchall()
        if rows and rows[0]["hasiye"]:     # hâşiyedeki atıf: bağlı olduğu ana metin cümlesinin görünümü, hâşiye koyu
            if (main := self._hasiye_anchor(rows[0])) is not None:
                out = self._first_view([main], {r["id"] for r in rows})
                out["section_ref"] = passage["section_ref"]
                return out
        if not rows or rows[0]["hasiye"]:                          # çapası bulunamayan hâşiye: devamsız
            passage = self.passage(ident, 3, max_chars=None)
            return {"section_ref": passage["section_ref"], "sentences": passage["sentences"],
                    "more_before": False, "more_after": False}
        out = self._first_view(rows, {r["id"] for r in rows})
        out["section_ref"] = passage["section_ref"]      # modelin İngilizce notları okuyucuya gitmez
        return out

    def random_place(self, skip=(), rng=random) -> dict:
        """S38 (`rastgele.py`): rastgele bir yer: {id, section, ref, author?, source_name, text}. Önce eser, sonra bölüm
        çekilir; kısa bölüm başından, uzun bölüm içindeki rastgele bir paragraftan başlar. Metin bölümün dışına taşmaz,
        cümle bölünmez. `skip`: girmeyecek eserler. Osmanlıca ciltler, muhakkikin yazdıkları, tablo ve imzayla başlayan
        ve birkaç kelimelik yerler girmez."""
        from risale_mcp.catalog.permissions import source_label
        works = [w for w in self.conn.execute("SELECT slug, author, permission FROM works WHERE built = 1 AND "
                                              "language != 'os'") if w["slug"] not in set(skip)]
        sections: dict[str, list[str]] = {}
        for _ in range(PLACE_TRIES if works else 0):
            work = rng.choice(works)
            slug = work["slug"]
            if slug not in sections:
                sections[slug] = [r[0] for r in self.conn.execute("SELECT id FROM nodes WHERE work = ? ORDER BY ord", (slug,))]
            section = rng.choice(sections[slug])
            if (rows := self._place_rows(section, rng)) is None:
                continue
            if (layer := self._layer(section)) and layer["authority"] == "muhakkik":
                continue
            text = self._running_text(rows)
            if UNREAD_ARABIC in text:
                continue
            first, last = rows[0]["id"], rows[-1]["id"]
            author = work["author"]
            return {"id": first if first == last else f"{first}..{last.rsplit('/', 1)[1]}", "section": section,
                    "ref": self._node(section)["ref"], **({"author": author} if author and author != AUTHOR else {}),
                    "source_name": source_label(work["permission"]), "text": text}
        raise LibraryError("No place was found.")

    def _place_rows(self, section: str, rng) -> list[sqlite3.Row] | None:
        """Bölümün rastgele bir yerinin ana metin cümleleri; uygun yer yoksa None. Mecmuada paragrafları ana cilde
        eşlenmiş bölüm girmez: kendi cümleleri bütün metnin arasından kalan parçalardır, metnin tamamı ana ciltte."""
        if self.conn.execute("SELECT 1 FROM paragraphs WHERE node_id = ? AND text IS NULL LIMIT 1", (section,)).fetchone():
            return None
        rows = self.conn.execute("SELECT s.*, p.kind AS p_kind FROM sentences s JOIN paragraphs p ON p.id = s.paragraph_id"
                                 " WHERE s.node_id = ? AND s.hasiye = 0 ORDER BY s.seq", (section,)).fetchall()
        starts = [i for i, r in enumerate(rows) if (i == 0 or r["paragraph_id"] != rows[i - 1]["paragraph_id"])
                  and r["p_kind"] not in ("table", "signature")]
        if not starts:
            return None
        start = rng.choice(starts)
        least, enough = PLACE_WORDS
        if sum(_words(r["text"]) for r in rows[:start]) <= enough:      # bölümün başına yakın: başından
            start = starts[0]
        while start and (self._lead_in(rows[start]) is not None or self._page_cut(rows[start - 1])):
            start -= 1                                                   # sözün ortasından başlayan parça öncekiyle gelir
        out, words, size = [], 0, 0
        for r in rows[start:]:
            if out and (size + len(r["text"]) > PLACE_CHARS
                        or (words >= enough and r["paragraph_id"] != out[-1]["paragraph_id"] and not self._page_cut(out[-1]))):
                break
            out.append(r)
            words, size = words + _words(r["text"]), size + len(r["text"]) + 1
        return out if words >= least else None

    def _running_text(self, rows: list[sqlite3.Row]) -> str:
        """Ardışık cümlelerin metni, paragraflarındaki hâliyle (araları değişmez), paragraflar satır başıyla."""
        parts: dict[str, list[sqlite3.Row]] = {}
        for r in rows:
            parts.setdefault(r["paragraph_id"], []).append(r)
        texts = {pid: self.conn.execute("SELECT text FROM paragraphs WHERE id = ?", (pid,)).fetchone()[0] for pid in parts}
        return "\n".join(texts[pid][rs[0]["span_start"]:rs[-1]["span_end"]].strip() for pid, rs in parts.items())

    def _hasiye_anchor(self, row: sqlite3.Row) -> sqlite3.Row | None:
        """Hâşiye cümlesinin bağlı olduğu ana metin cümlesi; yoksa ya da hâşiyenin hâşiyesiyse None (panel hâşiyeleri
        yalnız ana metin cümlesinin altında yazar)."""
        anchor = self.conn.execute("SELECT anchor FROM paragraphs WHERE id = ?", (row["paragraph_id"],)).fetchone()
        if anchor is None or not anchor[0]:
            return None
        main = self.conn.execute("SELECT * FROM sentences WHERE id = ?", (anchor[0],)).fetchone()
        return main if main is not None and not main["hasiye"] else None

    def _first_view(self, rows: list[sqlite3.Row], targets: set[str]) -> dict:
        """İlk görünüm: Türkçede `rows`un paragrafı bütün (çok uzunsa önünden ve ardından üçer cümle), Arapçada
        önünden ve ardından birer parça. `targets` koyu gösterilecek cümleler (hâşiye cümleleri de olabilir)."""
        first, last = rows[0], rows[-1]
        budget = self._budget(first["work"])
        if budget == READ_BUDGET["tr"]:                            # Türkçe: paragrafın tamamı
            before = self.conn.execute("SELECT * FROM sentences WHERE paragraph_id = ? AND seq < ? AND hasiye = 0 "
                                       "ORDER BY seq", (first["paragraph_id"], first["seq"])).fetchall()
            after = self.conn.execute("SELECT * FROM sentences WHERE paragraph_id = ? AND seq > ? AND hasiye = 0 "
                                      "ORDER BY seq", (last["paragraph_id"], last["seq"])).fetchall()
            if sum(_words(r["text"]) for r in [*before, *after]) > 2 * budget:    # çok uzun paragraf
                before, after = before[-3:], after[:3]
        else:                     # Arapça: önünden ve ardından bir parça; payı aşan komşu "Öncesi"/"Devamı" ile gelir
            before = [r for r in self._neighbors(first, "before", 1) if _words(r["text"]) <= budget]
            after = [r for r in self._neighbors(last, "after", 1) if _words(r["text"]) <= budget]
        return self._reading([*before, *rows, *after], targets, None, None)

    def _budget(self, work: str) -> int:
        row = self.conn.execute("SELECT language FROM works WHERE slug = ?", (work,)).fetchone()
        return READ_BUDGET["tr"] if row and row[0] == "tr" else READ_BUDGET["ar"]

    def _neighbors(self, row: sqlite3.Row, direction: str, n: int) -> list[sqlite3.Row]:
        op, order = (">", "") if direction == "after" else ("<", " DESC")
        found = self.conn.execute(f"SELECT * FROM sentences WHERE work = ? AND seq {op} ? AND hasiye = 0 "
                                  f"ORDER BY seq{order} LIMIT ?", (row["work"], row["seq"], n)).fetchall()
        return found if direction == "after" else found[::-1]

    def _read_from(self, anchor: sqlite3.Row, direction: str, budget: int, words: int = 0) -> list[sqlite3.Row]:
        """Çapadan sonraki ya da önceki ana metin cümleleri, okuma sırasıyla: pay dolunca paragraf sınırında durur,
        paragraf payın iki katını aşarsa cümle sınırında. En az bir cümle (varsa). `words`: payın kullanılmışı."""
        out: list[sqlite3.Row] = []
        start = words
        found = self._neighbors(anchor, direction, READ_SCAN)
        for r in (found if direction == "after" else found[::-1]):       # çapadan uzaklaşarak
            if (out or start) and words >= budget and (
                    r["paragraph_id"] != (out[-1] if out else anchor)["paragraph_id"] or words >= 2 * budget):
                break
            out.append(r)
            words += _words(r["text"])
        return out if direction == "after" else out[::-1]

    def _heading(self, previous: str | None, node_id: str) -> list[str]:
        """Okuma `previous` bölümden `node_id`'ye geçerken görünen başlıklar: yeni bölümün, ortak üst bölümün
        altındaki başlıkları (eserin kendisi girmez)."""
        def chain(nid):
            out = []
            while nid:
                row = self.conn.execute("SELECT id, parent_id, title FROM nodes WHERE id = ?", (nid,)).fetchone()
                if row is None:
                    break
                out.append((row["id"], row["title"]))
                nid = row["parent_id"]
            return out[::-1]
        new = chain(node_id)
        old = {nid for nid, _ in chain(previous)} if previous else {new[0][0]} if new else set()
        return [title for nid, title in new[1:] if nid not in old and title]

    def _reading(self, rows: list[sqlite3.Row], targets: set[str], previous: str | None,
                 anchor: sqlite3.Row | None) -> dict:
        """Panelin cümleleri: kimlik, metin, işaret, paragraf ve bölüm; bölüm değişince başlık; âyet ve hadis
        parçaları (`arabic`, sohbet kaynakçanın satırına çevirir) ve hâşiyeler."""
        ids = [r["id"] for r in rows]
        hasiye = self._hasiye_of(ids)
        arabic = self._arabic_of(ids)
        out = []
        for r in rows:
            record = {"id": r["id"], "text": r["text"], "target": r["id"] in targets, "p": r["paragraph_id"],
                      "node": r["node_id"]}
            if previous is not None and r["node_id"] != previous and (heading := self._heading(previous, r["node_id"])):
                record["heading"] = heading
            previous = r["node_id"]
            if arabic.get(r["id"]):
                record["arabic"] = arabic[r["id"]]
            if hasiye.get(r["id"]):        # her hâşiye cümlesi işaretiyle: panel hâşiyeleri ayrı ayrı, atfı koyu yazar
                record["hasiye"] = [{**h, "target": h["id"] in targets} for h in hasiye[r["id"]]]
            out.append(record)
        result = {"sentences": out}
        if rows:
            first, last = rows[0], rows[-1]
            result["more_before"] = bool(self._neighbors(first, "before", 1))
            result["more_after"] = bool(self._neighbors(last, "after", 1))
            result["section_ref"] = self._node(first["node_id"])["ref"]
        else:
            result["more_before"] = result["more_after"] = False
        return result

    def _hasiye_of(self, sentence_ids: list[str]) -> dict[str, list[dict]]:
        """Cümle -> ona bağlı hâşiyelerin cümleleri."""
        out = defaultdict(list)
        for s in self.conn.execute(
                "SELECT p.anchor, p.commentator, s.id, s.ref, s.text FROM paragraphs p JOIN sentences s ON s.paragraph_id = p.id"
                f" WHERE p.kind = 'hasiye' AND p.anchor IN ({_placeholders(sentence_ids)}) ORDER BY s.seq", sentence_ids):
            out[s["anchor"]].append({"id": s["id"], "ref": s["ref"], "text": s["text"],
                                     **({"commentary_by": s["commentator"]} if s["commentator"] else {})})
        return out

    def _arabic_of(self, sentence_ids: list[str]) -> dict[str, list[dict]]:
        out = defaultdict(list)
        for a in self.conn.execute(
                "SELECT a.sentence_id, substr(p.text, a.span_start + 1, a.span_end - a.span_start) AS text,"
                " a.kind, a.kind_source, a.hadith_support, a.meal AS publisher_translation, a.source,"
                " EXISTS (SELECT 1 FROM hadith_readings h WHERE h.hadith_key = a.hadith_key AND h.same = 1) AS model_reading"
                " FROM arabic a JOIN paragraphs p ON p.id = a.paragraph_id"
                f" WHERE a.sentence_id IN ({_placeholders(sentence_ids)}) ORDER BY a.paragraph_id, a.ord", sentence_ids):
            if a["publisher_translation"] or a["source"]:
                out[a["sentence_id"]].append(_arabic_record(a))
        return out

    def embedded(self, sentence_ids: list[str]) -> list[dict]:
        """Cümlelerdeki âyet ve hadis parçaları, metindeki sırayla: kaynakçanın alt satırları (`line`) ve dayanağı.
        Adresi olmayan âyet girmez; künyesi olmayan hadis "künye yok" der. Meal girmez."""
        if not sentence_ids:
            return []
        rows = self.conn.execute(
            "SELECT a.paragraph_id, a.ord, a.sentence_id, substr(p.text, a.span_start + 1, a.span_end - a.span_start) AS text,"
            " a.kind, a.kind_source, a.sura, a.ayah_start, a.ayah_end, a.ayah_check, a.hadith_key, a.hadith_support"
            " FROM arabic a JOIN paragraphs p ON p.id = a.paragraph_id JOIN sentences s ON s.id = a.sentence_id"
            f" WHERE a.sentence_id IN ({_placeholders(sentence_ids)}) AND (a.kind IN ('ayet', 'hadis') OR a.sura IS NOT NULL)"
            " ORDER BY s.seq, a.span_start", sentence_ids).fetchall()
        quotes = self.conn.execute(
            "SELECT q.sentence_id, substr(p.text, q.span_start + 1, q.span_end - q.span_start) AS text, q.sura,"
            " q.ayah_start, q.ayah_end, q.span_start FROM ayah_quotes q JOIN paragraphs p ON p.id = q.paragraph_id"
            f" WHERE q.sentence_id IN ({_placeholders(sentence_ids)})", sentence_ids).fetchall()
        out = []
        for r in rows:
            if r["sura"] is not None:
                note = AYAH_LINE_NOTES.get(r["ayah_check"])
                ref = self._verse_ref(r["sura"], r["ayah_start"], r["ayah_end"])
                out.append({"kind": "ayet", "sentence_id": r["sentence_id"], "text": r["text"], "ref": ref,
                            "line": f"Âyet: {ref}" + (f" ({note})" if note else "")})
            elif r["kind"] == "hadis":
                out.append({"sentence_id": r["sentence_id"], "text": r["text"], **self._hadith_line(r)})
        for q in quotes:      # bir duanın içinde geçen âyet: parça `arabi`, âyet ayrıca bulunmuş
            ref = self._verse_ref(q["sura"], q["ayah_start"], q["ayah_end"])
            out.append({"kind": "ayet", "sentence_id": q["sentence_id"], "text": q["text"], "ref": ref, "line": f"Âyet: {ref}"})
        order = {sid: i for i, sid in enumerate(sentence_ids)}
        return sorted(out, key=lambda e: order.get(e["sentence_id"], 0))

    def _hadith_line(self, r: sqlite3.Row) -> dict:
        """Geçişin kendi künyesi, yoksa nurpedia'nınki (parçaya bağlı); notu derlemdeki kanıttan."""
        citations = self.conn.execute(
            "SELECT raw, qualifier, book FROM hadith_citations WHERE paragraph_id = ? AND ord = ? ORDER BY id",
            (r["paragraph_id"], r["ord"])).fetchall() or self.conn.execute(
            "SELECT raw, qualifier, book FROM hadith_citations WHERE hadith_key = ? AND origin = 'nurpedia' ORDER BY id",
            (r["hadith_key"],)).fetchall()
        support = r["hadith_support"]
        record = {"kind": "hadis", "hadith_support": support}
        if not citations:
            label = "Hadis olarak sunulmuş (künye yok)" if r["kind_source"] == "baglam" else "Hadis (kaynakta künye yok)"
            return {**record, "citations": [], "line": label}
        # "iktibas", "mânen" künyenin değil sözündür: bütün künyelerde aynıysa bir kez, değilse künyenin yanında.
        marks = {_QUALIFIER_SUFFIX.get(c["qualifier"]) for c in citations}
        shared = marks.pop() if len(marks) == 1 else None
        texts = list(dict.fromkeys(
            _citation_text(c["raw"], c["qualifier"]) + ("" if shared or c["qualifier"] not in _QUALIFIER_SUFFIX
                                                         else f" ({_QUALIFIER_SUFFIX[c['qualifier']]})")
            for c in citations))
        texts = [t for t in texts if t and t != "bk."]
        books = {c["book"] for c in citations if c["book"]}
        reports = self.conn.execute("SELECT r.id, r.title FROM hadith_matches m JOIN hadith_reports r ON r.id = m.report_id"
                                    " WHERE m.hadith_key = ?", (r["hadith_key"],)).fetchall()
        read = self.conn.execute("SELECT 1 FROM hadith_region WHERE paragraph_id = ? AND ord = ?",
                                 (r["paragraph_id"], r["ord"])).fetchone()
        if support == "located_chapter" or (support == "found" and _in_books(reports, books)):
            note = None
        elif support == "partly_found" and _in_books(reports, books):
            note = HADITH_PARTLY
        elif read:
            note = HADITH_READ
        else:
            note = HADITH_UNVERIFIED
        notes = ", ".join(filter(None, (shared, note)))
        return {**record, "citations": texts, "verified": note != HADITH_UNVERIFIED,
                "line": "Hadis: " + "; ".join(texts) + (f" ({notes})" if notes else "")}

    def find_sentence(self, incipit: str, scope: str | None = None, limit: int = 10) -> dict:
        """İlk kelimelerinden cümleyi bulur (işaretsiz; son kelime eksik yazılabilir)."""
        words = search_words(incipit)
        if not words:
            raise LibraryError("Give the first words of the sentence.")
        params: list = [f'"{" ".join(words)}"*']
        where = ""
        if scope:
            node = self._node(scope)
            where = " AND s.work = ? AND s.node_id IN (SELECT id FROM nodes WHERE work = ? AND ord BETWEEN ? AND ?)"
            params += [node["work"], node["work"], node["ord"], node["last_ord"]]
        rows = self.conn.execute(
            "SELECT s.id, s.ref, s.incipit, s.text FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
            f" WHERE sentences_fts MATCH ?{where} ORDER BY s.seq", params)
        matches = []
        for r in rows:
            head = search_words(r["text"])[:len(words)]
            if head[:-1] == words[:-1] and head and head[-1].startswith(words[-1]):
                matches.append({"id": r["id"], "ref": r["ref"], "incipit": r["incipit"], "text": _preview(r["text"]),
                                **self._index_of(r["id"])})
                if len(matches) >= limit:
                    break
        return {"matches": matches} | ({"index_note": INDEX_NOTE} if any("index_of" in m for m in matches) else {})

    # ------------------------------------------------------------ arama ve âyetler

    def _status(self) -> dict[str, dict]:
        """Sonuçlarda söylenecek eser statüsü: eser -> {authority?, translation?}; müellifin kendi metninde boş."""
        rows = self.conn.execute("SELECT slug, authority, translation, author FROM works"
                                 " WHERE authority != ? OR translation = 1 OR author != ?", (Authority.MUELLIF, AUTHOR))
        # Yazar varsayılandan (Bediüzzaman) farklıysa söylenir: müfessirin eseri kendi yazarınındır (T6).
        return {r["slug"]: ({"authority": r["authority"]} if r["authority"] != Authority.MUELLIF else {})
                | ({"author": r["author"]} if r["author"] and r["author"] != AUTHOR else {})
                | ({"translation": True} if r["translation"] else {}) for r in rows}

    def has_classical(self) -> bool:
        """Veritabanında müfessir eseri var mı (yerel profil): talimat, araç ve alanlar yalnız o zaman görünür (T6)."""
        return self.conn.execute("SELECT 1 FROM works WHERE collection = ? AND built = 1 LIMIT 1",
                                 (Collection.TEFSIR,)).fetchone() is not None

    def _layer(self, node_id: str) -> dict | None:
        """Bölümün eser içi katmanı (muhakkikin girişi): kendisinde ya da üst bölümlerinde `authority`."""
        node = node_id
        while node:
            row = self.conn.execute("SELECT extra FROM nodes WHERE id = ?", (node,)).fetchone()
            if row and row[0] and "authority" in (extra := json.loads(row[0])):
                by = extra.get("by")
                note = (f"This section is the base text (matn) by {by} that the commentary explains, not the "
                        "commentator's words." if extra["authority"] == "metin"
                        else f"This section is {by or 'the editor'}'s text, not the work's author's.")
                return {"authority": extra["authority"], **({"by": by} if by else {}), "note": note}
            node = node.rpartition("/")[0]
        return None

    def _work_status(self, work: str, node_id: str | None = None, status: dict | None = None) -> dict:
        """Eserin statüsü; tercüme eserde müellifin o dilde kendisinin yazdığı bölümde (`original`, kendisinde ya da
        üst bölümünde; Mesnevî-i Nuriye'nin Nokta'sı) `translation` yerine `original_text`."""
        record = (self._status() if status is None else status).get(work, {})
        if node_id and record.get("translation") and self._original(node_id):
            record = {k: v for k, v in record.items() if k != "translation"} | {"original_text": ORIGINAL_TEXT}
        return record

    def _original(self, node_id: str) -> bool:
        node = node_id
        while node:
            row = self.conn.execute("SELECT extra FROM nodes WHERE id = ?", (node,)).fetchone()
            if row and row[0] and json.loads(row[0]).get("original"):
                return True
            node = node.rpartition("/")[0]
        return False

    def _scope(self, work: str | None, group: str | None, include_related: bool) -> str | None:
        """Varsayılan süzgeç yalnız külliyatı olan veritabanında: tefsir sunucusunda külliyat yoktur, süzgeç bütün
        sonuçları siliyordu (2026-11-07, H0 kaydında görüldü)."""
        if not hasattr(self, "_has_kulliyat"):
            self._has_kulliyat = self.conn.execute(
                "SELECT 1 FROM works WHERE collection = ? AND built = 1 LIMIT 1", (Collection.KULLIYAT,)).fetchone() is not None
        return _default_scope(work, group, include_related) if self._has_kulliyat else None

    def _doc_count(self, word: str) -> int:
        """Kelimenin (dizin biçimi) geçtiği cümle sayısı, FTS5'in sözlüğünden (geçici tablo; veritabanı değişmez)."""
        conn = self.conn
        if getattr(self, "_vocab_conn", None) is not conn:
            conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS temp.sentences_vocab USING fts5vocab(main, 'sentences_fts', 'row')")
            self._vocab_conn = conn
        row = conn.execute("SELECT doc FROM temp.sentences_vocab WHERE term = ?", (word,)).fetchone()
        return row[0] if row else 0

    def spelling_variants(self, query: str) -> dict[str, list[str]]:
        """K13.1 (B18, 2026-12-06): okuyucu bugünkü yazımla arar ("iktisat", "kalp"), metin sonu d, b yazar
        ("iktisad" 101 cümle, "iktisat" 1). Tırnaksız, Latin harfli, en az 4 harfli, t ya da p ile biten kelime
        karşılığıyla da aranır, yalnız metnin yazımı yazılan yazımdan en az `SPELLING_RATIO` kat sıksa (veriden):
        ayrı kelime olan çiftler kendiliğinden düşer (yahut 221 / Yahud 7, edip 2199 / edib 15, adet / aded, ifrat,
        sert, kalıp); süzgeçten geçen ayrı kelime `SPELLING_EXCLUDED`'tadır (kurt / Kürd). Dizin değişmez."""
        out = {}
        for word in fts.plain_words(query):
            if len(word) < 4 or word[-1] not in SPELLING_FINAL or word in SPELLING_EXCLUDED or not word.isascii():
                continue
            other = word[:-1] + SPELLING_FINAL[word[-1]]
            if (text := self._doc_count(other)) and text >= SPELLING_RATIO * self._doc_count(word):
                out[word] = [other]
        return out

    @staticmethod
    def arabic_variants(query: str) -> dict[str, list[str]]:
        """K27.3 (B18, 2026-12-06): hadis kitapları "هاذم اللذات" yazar, Risale "هَادِمِ" (ذ / د); kelime öbür harfle
        de aranır. Yalnız sonuçsuz aramada denenir, kelime kelime ("اللذات" bozulmasın diye hepsi birden değil);
        normalleştirme değişmez (ذكر / دكر birleşmesin)."""
        out = {}
        for word in fts.plain_words(query):
            if not fts.has_arabic(word):
                continue
            others = [word.replace(a, b) for a, b in (("ذ", "د"), ("د", "ذ")) if a in word]
            if others:
                out[word] = others
        return out

    def search(self, query: str, work: str | None = None, group: str | None = None,
               limit: int = 20, offset: int = 0, include_related: bool = False) -> dict:
        if work:
            self._work(work)
        collection = self._scope(work, group, include_related)
        limit = min(max(limit, 1), MAX_RESULTS)
        hidden = () if work or group else tuple(sorted(self.search_excluded))
        try:
            expanded = False
            spelling = self.spelling_variants(query)
            variants = spelling
            # B16 Tur 20 (HS101): eser verilince karar o eserin sayısıyla verilir; "altı hastalık" başka eserde geçtiği
            # için Hutbe-i Şâmiye'de kelime başı denenmiyor ("altı tane hastalıktır" bulunmuyordu), Arapça ipucu çıkıyordu.
            by_work = fts.count_by_work(self.conn, query, group=group, collection=collection, exclude=hidden, work=work,
                                        variants=variants)
            if not by_work and (arabic := self.arabic_variants(query)):         # K27.3: ذ / د
                retry = fts.count_by_work(self.conn, query, group=group, collection=collection, exclude=hidden,
                                          work=work, variants=spelling | arabic)
                if retry:
                    by_work, variants = retry, spelling | arabic
            if not by_work:            # Türkçe ek: "Beyzavi" dizinde "beyzavinin"; sonuçsuzsa kelime başı olarak bir kez daha
                retry = fts.count_by_work(self.conn, query, group=group, collection=collection, prefix_all=True,
                                          exclude=hidden, work=work, variants=variants)
                if retry:
                    by_work, expanded = retry, True
            hits = fts.search(self.conn, query, work=work, group=group, limit=limit, offset=max(offset, 0),
                              collection=collection, prefix_all=expanded, exclude=hidden, variants=variants)
            sections = fts.search_nodes(self.conn, query, work=work, limit=5, collection=collection, prefix_all=expanded,
                                        exclude=hidden, variants=variants)
        except fts.QueryError as error:
            raise LibraryError(str(error)) from None
        if work:
            by_work = {work: by_work.get(work, 0)}
        status = self._status()
        result = {
            "total": sum(by_work.values()),
            "by_work": by_work,
            "results": [{"id": h.sentence_id, "cite_as": hit_cite(h.ref, h.incipit, h.text), "text": _preview(h.text),
                         **self._work_status(h.work, h.sentence_id.rsplit("/", 1)[0], status),
                         **self._sentence_layer(h.work, h.sentence_id), **self._index_of(h.sentence_id)} for h in hits],
            "note": SEARCH_NOTE,
        }
        if any("index_of" in r for r in result["results"]):
            result["index_note"] = INDEX_NOTE
        if sections:
            result["matching_sections"] = [{"id": s.node_id, "ref": s.ref} for s in sections]
        if work and any(h.work != work for h in hits):
            result["in_main_volumes"] = (f"Most of {work}'s text stands in the main volumes, where it is searched: hits "
                                         "from other works are passages of this compilation, cited where the text stands.")
        if named := self.named(query):
            result["named_sections"] = named
        if variants and result["total"]:
            arabic_used = any(fts.has_arabic(w) for w in variants)
            result["spelling_variant"] = {
                "searched_also": variants,
                "note": ("No exact match: the books spell some Arabic words with ذ or د differently (هاذم / هادم), so "
                         "each word was also searched with the other letter. Check that the hits are the words meant."
                         if arabic_used else
                         "The works spell these words with a final d or b (iktisad, kalb): each was also searched in "
                         "the works' spelling.")}
        if expanded:
            result["expanded"] = ("No exact word matched, so each unquoted word was searched as a word start "
                                  "(Turkish suffixes: Beyzavi -> Beyzâvî'nin). Check that the hits are the word meant.")
        elif 0 < result["total"] < FEW_HITS:
            # S13.11: "tezekkür" 2 cümle, "tezekkür*" 4 ("tezekkürde"); model ekli biçimleri aramadan "iki yerde geçer"
            # diyordu. Az sonuçta kelime başı aramasının sayısı verilir.
            try:
                wider = sum(fts.count_by_work(self.conn, query, group=group, collection=collection,
                                              prefix_all=True, exclude=hidden, work=work, variants=variants).values())
            except fts.QueryError:
                wider = 0
            if wider > result["total"]:
                result["word_starts"] = {
                    "total": wider,
                    "note": f"Only exact words were matched. Searched as word starts (word*), {wider} sentences "
                            "match, including suffixed forms (tezekkür* finds tezekkürde). Search again with * before "
                            "saying how often a word occurs."}
        if not result["total"] and not sections and (titled := self._titled_phrases(query, work, collection, hidden)):
            # B16 Tur 16 (MH81): '"İkinci Mektub" hediye' hiçbir cümlede yok (başlık cümle değildir); araç Arapça
            # okunuş ipucu veriyordu, iki yol da başlığı başka yoldan buldu. Tırnaklı söz bir başlıksa o söylenir.
            result["matching_sections"] = titled
            result["hint"] = ("No sentence has all these words, but the quoted words are a section title (titles are "
                              "not sentences): open the section with read_section, or search its own words.")
        elif not result["total"] and (alone := self._words_alone(query, work, group, collection, hidden)):
            # B16 Tur 25 (ZR127): "zerrelerin hareketi" 0 çıkıyordu (iki kelime de geçiyor, aynı cümlede değil);
            # Arapça okunuş ipucu yanlış yöne çekiyordu.
            result["hint"] = ("No sentence has all these words, though each occurs ("
                              + ", ".join(f"{w}: {n}" for w, n in alone.items())
                              + "). The text often words it otherwise: search fewer words, a word start with *, "
                                "NEAR(a b, 10), or use semantic_search.")
        elif not result["total"] and not fts.has_arabic(query):
            result["hint"] = ("No sentence matched. The works write Arabic (Qur'an, hadith, Arabic phrases) in Arabic "
                              "letters: a phrase written in Latin letters (lealleküm tetefekkerûn) matches nothing. "
                              "Search its Arabic words (لعلكم تتفكرون), or use semantic_search. A Turkish word may "
                              "occur only in another form: search a shorter stem with * (mürtecilik -> mürteci*).")
        return result

    def _words_alone(self, query: str, work, group, collection, hidden) -> dict[str, int]:
        """Düz kelimelerden oluşan sorguda (tırnak, işleç yok, en az iki kelime) her kelime tek başına geçiyorsa
        kelime başına cümle sayısı; değilse boş."""
        words = query.split()
        if len(words) < 2 or re.search(r'["*()]|^-|\s-|\b(?:OR|NOT|NEAR)\b', query):
            return {}
        counts = {}
        for word in words:
            try:
                counts[word] = sum(fts.count_by_work(self.conn, word, group=group, collection=collection,
                                                     exclude=hidden, work=work).values())
            except fts.QueryError:
                return {}
            if not counts[word]:
                return {}
        return counts

    def _titled_phrases(self, query: str, work, collection, hidden) -> list[dict]:
        """Sorgudaki tırnaklı sözlerden bir bölüm başlığına uyanların bölümleri (en çok 5)."""
        found: dict[str, dict] = {}
        for phrase in re.findall(r'"([^"]+)"', query):
            try:
                nodes = fts.search_nodes(self.conn, f'"{phrase}"', work=work, limit=5, collection=collection,
                                         exclude=hidden)
            except fts.QueryError:
                continue
            for s in nodes:
                found.setdefault(s.node_id, {"id": s.node_id, "ref": s.ref})
        return list(found.values())[:5]

    def count_places(self, query: str, by: str = "section", limit: int = PLACES_CAP,
                     within: list[str] | None = None, word_starts: bool = False) -> dict:
        """A5.1: kelime sorgusunun geçtiği yerler, tek sorguda birim birim (sohbetin konu taraması; yalnız iç
        erişim, `server.INTERNAL_TOOLS`). Arama `search`'ünkiyle aynıdır (kapsam, gizli eserler, sonuçsuzsa kelime
        başı), toplamları da aynı çıkar.
        - `by="section"`: cümlenin bölümü, cümle sayısıyla (çok olan önce);
        - `by="verse"` (tefsir): âyet birimleri âyetlere açılır (`VERSE_SPAN`'den uzun aralık yalnız başıyla), âyet
          onu işleyen müfessir sayısıyla (çok olan önce), sonra cümle sayısıyla; sûrenin giriş bölümü âyet değildir.
        Liste `limit`'le kesilir (yaygın kelimede on binlerce birim olur), `places_total` kesilmeden önceki sayıdır.
        `within` verilirse sayım yerine o bölümlerde (alt bölümleriyle) eşleşen cümleler, bölüm başına en çok
        `CONCORDANCE` (konkordans: okuyucu listedeki bir yere dokununca). `word_starts`: her kelime kelime başı olarak
        (Risale'nin konu taraması öyle sayar; yalnız sohbetin süreç içi çağrısı)."""
        collection = self._scope(None, None, False)
        hidden = tuple(sorted(self.search_excluded))
        where, params = fts._filters(None, None, collection, hidden)
        limit = min(max(int(limit), 1), PLACES_CAP)
        try:
            variants = self.spelling_variants(query)            # K13.1: search ile aynı sayım
            exact = fts.to_fts(query, variants=variants)
            wide = fts.to_fts(query, True, variants=variants)
        except fts.QueryError as error:
            raise LibraryError(str(error)) from None
        if within:
            out = []
            for ident in within[:CONCORDANCE_SECTIONS]:
                node = self._node(ident)
                found = []
                for expr in ((wide,) if word_starts else (exact, wide)):
                    found = self.conn.execute(
                        "SELECT s.id, s.text FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
                        " JOIN nodes n ON n.id = s.node_id WHERE sentences_fts MATCH ? AND n.work = ?"
                        " AND n.ord BETWEEN ? AND ? ORDER BY s.seq LIMIT ?",
                        (expr, node["work"], node["ord"], node["last_ord"], CONCORDANCE + 1)).fetchall()
                    if found:
                        break
                out.append({"id": ident, "ref": node["ref"], "more": len(found) > CONCORDANCE,
                            "sentences": [{"id": i, "text": t} for i, t in found[:CONCORDANCE]]})
            return {"sections": out}
        sql = ("SELECT s.work, s.node_id, count(*) FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
               f" WHERE sentences_fts MATCH ?{where} GROUP BY s.node_id")
        expanded = False
        rows = self.conn.execute(sql, [exact, *params]).fetchall()
        if not rows:
            rows = self.conn.execute(sql, [wide, *params]).fetchall()
            expanded = bool(rows)
        by_work: dict[str, int] = defaultdict(int)
        for work, _, n in rows:
            by_work[work] += n
        out = {"total": sum(by_work.values()), "by_work": dict(sorted(by_work.items(), key=lambda kv: -kv[1]))}
        if by == "verse":
            verses: dict[tuple[int, int], dict] = {}
            for work, node, n in rows:
                m = VERSE_UNIT.match(node)
                if not m:
                    continue
                sura, first, last = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
                for ayah in (range(first, last + 1) if last - first + 1 <= VERSE_SPAN else (first,)):
                    v = verses.setdefault((sura, ayah), {"works": set(), "sentences": 0, "units": []})
                    v["works"].add(work)
                    v["sentences"] += n
                    if node not in v["units"]:
                        v["units"].append(node)
            ranked = sorted(verses.items(), key=lambda kv: (-len(kv[1]["works"]), -kv[1]["sentences"], kv[0]))
            out["places_total"] = len(ranked)
            out["places"] = [{"verse": f"{s}:{a}", "works": len(v["works"]), "sentences": v["sentences"],
                              "units": v["units"]} for (s, a), v in ranked[:limit]]
        else:
            ranked = sorted(rows, key=lambda r: -r[2])
            out["places_total"] = len(ranked)
            refs = dict(self.conn.execute(
                "SELECT id, ref FROM nodes WHERE id IN (%s)" % ",".join("?" * len(ranked[:limit])),
                [r[1] for r in ranked[:limit]]).fetchall()) if ranked else {}
            out["places"] = [{"id": node, "ref": refs.get(node, node), "work": work, "sentences": n}
                             for work, node, n in ranked[:limit]]
        if expanded:
            out["expanded"] = True
        return out

    def semantic_search(self, query: str, work: str | None = None, group: str | None = None,
                        limit: int = 10, offset: int = 0, include_related: bool = False) -> dict:
        """Anlamca en yakın cümleler ve konunun yoğunlaştığı bölümler (`semantic.py`)."""
        if not query.strip():
            raise LibraryError("Give a question or a concept to search for.")
        works, extra = None, None
        if work:
            self._work(work)
            works = {work}
            # B16 Tur 21 (AM110): mecmuanın ana cilde eşlenmiş paragraflarının cümleleri ana ciltte (`search` gibi)
            extra = {r[0] for r in self.conn.execute(
                "SELECT s.id FROM paragraph_sources ps JOIN sentences s ON s.paragraph_id = ps.source_paragraph_id"
                " WHERE ps.paragraph_id > ? AND ps.paragraph_id < ?", (work + "/", work + "0"))} or None
        elif group:
            works = {r[0] for r in self.conn.execute("SELECT slug FROM works WHERE group_name = ?", (group,))}
            if not works:
                raise LibraryError(f"Unknown group {group!r}; groups are: eski-said, ana-cilt, mecmua, hizb, osmanlica.")
        elif collection := self._scope(work, group, include_related):
            works = {r[0] for r in self.conn.execute("SELECT slug FROM works WHERE collection = ?", (collection,))}
        if self.search_excluded and not work and not group:
            if works is None:
                works = {r[0] for r in self.conn.execute("SELECT slug FROM works")}
            works = works - self.search_excluded
        try:
            hits, sections = self._semantic_index().search(query, works, min(max(limit, 1), MAX_RESULTS), max(offset, 0),
                                                           **({"extra": extra} if extra else {}))
        except SemanticUnavailable:
            raise LibraryError("Semantic search is not available on this server (no sentence vectors); "
                               "use search with the text's own words.") from None
        except EmbeddingError as error:
            raise LibraryError(f"Semantic search failed ({error}); use search with the text's own words.") from None
        ids = [h.sentence_id for h in hits]
        rows = {r["id"]: r for r in self.conn.execute(
            f"SELECT id, ref, incipit, text FROM sentences WHERE id IN ({_placeholders(ids)})", ids)}
        refs = {}
        if sections and offset == 0:
            ids_ = [s.node_id for s in sections]
            refs = dict(self.conn.execute(f"SELECT id, ref FROM nodes WHERE id IN ({_placeholders(ids_)})", ids_).fetchall())
        status = self._status()
        result = {
            "results": [{"id": h.sentence_id,
                         "cite_as": hit_cite(rows[h.sentence_id]["ref"], rows[h.sentence_id]["incipit"],
                                             rows[h.sentence_id]["text"]),
                         "text": _preview(rows[h.sentence_id]["text"]), "similarity": round(h.score, 3),
                         **self._work_status(h.work, h.sentence_id.rsplit("/", 1)[0], status),
                         **self._sentence_layer(h.work, h.sentence_id), **self._index_of(h.sentence_id)} for h in hits],
            "note": SEARCH_NOTE,
        }
        if any("index_of" in r for r in result["results"]):
            result["index_note"] = INDEX_NOTE
        if refs:
            result["sections"] = [{"id": s.node_id, "ref": refs[s.node_id], "matches": s.matches} for s in sections]
        if work and any(h.work != work for h in hits):
            result["in_main_volumes"] = (f"Most of {work}'s text stands in the main volumes, where it is searched: hits "
                                         "from other works are passages of this compilation, cited where the text stands.")
        if named := self.named(query):
            result["named_sections"] = named
        if unindexed := self._semantic_index().unindexed:
            result["unindexed_sentences"] = unindexed
        return result

    def _semantic_index(self) -> SemanticIndex:
        """Veritabanı yeniden kurulunca (yeni bağlantı) eşleme de yenilenir."""
        conn = self.conn
        if self._semantic is None or self._semantic[0] is not conn:
            self._semantic = (conn, SemanticIndex(conn, directory=self.vectors_dir))
        return self._semantic[1]

    def find_ayah(self, sura: str, ayah: int | None = None, limit: int = 30, offset: int = 0) -> dict:
        """Bir sûrenin (ya da âyetin) eserlerde geçtiği yerler. `sura` numara ya da ad ("Bakara").

        İki kaynaktan: kaynağın âyet diye işaretlediği Arapça (`via: source`, numarası kaynağın) ve kaynağın
        işaretlemediği, Kur'ân metninde bulunan alıntılar (`via: text`; Hizbler, el-Mesnevî el-Arabî).
        Kaynağın numarası Kur'ân metniyle tutmuyorsa `check` uyarır (iktibas, kısaltma ya da yanlış numara).
        """
        number = self._sura_number(sura)
        where, params = "q.sura = ?", [number]
        if ayah is not None:
            where += " AND ? BETWEEN q.ayah_start AND q.ayah_end"
            params.append(ayah)
        for hidden in sorted(self.search_excluded):     # S14.8: sohbette Hizbü'l-Kur'ân âyetin yeri olarak da gelmez
            where += " AND q.sentence_id NOT LIKE ?"
            params.append(hidden + "/%")
        quotes = (
            "SELECT CASE a.kind_source WHEN 'kaynak' THEN 'source' ELSE 'text' END AS via, a.sentence_id, a.paragraph_id, a.span_start, a.span_end, a.meal, a.source,"
            " a.ayah_check, a.sura, a.ayah_start, a.ayah_end FROM arabic a WHERE a.sura IS NOT NULL"
            " UNION ALL SELECT 'text', q.sentence_id, q.paragraph_id, q.span_start, q.span_end, NULL, NULL, NULL,"
            " q.sura, q.ayah_start, q.ayah_end FROM ayah_quotes q")
        total = self.conn.execute(f"SELECT count(*) FROM ({quotes}) q WHERE {where} AND q.sentence_id IS NOT NULL",
                                  params).fetchone()[0]
        # B16 Tur 18 (TZ93): Osmanlıca ciltler Türkçe metnin tekrarıdır (find_hadith, Tur 10 gibi); yer sayılmaz,
        # yalnız kaç kez tekrarlandığı söylenir (eklenti "67 yerde" diyordu, 50 sonucun 8'i tekrardı). Âyet yalnız
        # Osmanlıca ciltte bulunduysa yerler onlardır (Tur 17).
        ottoman = 0
        if total and (os_where := self._ottoman_filter()):
            turkish = self.conn.execute(f"SELECT count(*) FROM ({quotes}) q WHERE {where} AND q.sentence_id IS NOT"
                                        f" NULL AND {os_where[0]}", [*params, *os_where[1]]).fetchone()[0]
            if turkish and turkish < total:
                ottoman, total = total - turkish, turkish
                where += " AND " + os_where[0]
                params += os_where[1]
        rows = self.conn.execute(
            "SELECT s.id, s.ref, s.incipit, substr(p.text, q.span_start + 1, q.span_end - q.span_start) AS arabic,"
            " q.meal AS publisher_translation, q.source, q.via, q.ayah_check, q.ayah_start, q.ayah_end"
            f" FROM ({quotes}) q JOIN sentences s ON s.id = q.sentence_id JOIN paragraphs p ON p.id = q.paragraph_id"
            f" WHERE {where} ORDER BY s.seq LIMIT ? OFFSET ?",
            [*params, min(max(limit, 1), MAX_RESULTS), max(offset, 0)])
        results = []
        for r in rows:
            item = {k: r[k] for k in ("id", "ref", "incipit", "arabic", "publisher_translation", "source") if r[k]}
            if _same_as_source(item.get("publisher_translation"), item.get("source")):
                del item["publisher_translation"]
            item["ayahs"] = _ayah_span(r["ayah_start"], r["ayah_end"])
            item["via"] = r["via"]
            if r["ayah_check"] in AYAH_CHECK_NOTES:
                item["check"] = AYAH_CHECK_NOTES[r["ayah_check"]]
            results.append(item)
        result = {"sura": number, "name": self._sura_name(number), "ayah": ayah, "total": total, "results": results}
        if ottoman:
            result["ottoman_repeats"] = ottoman
            result["ottoman_note"] = ("ottoman_repeats: the same sentences again in the Ottoman-script volumes; they "
                                      "are not further places in the works and are not counted in total.")
        if ayah is not None and self._has_quran():
            result["quran"] = self.ayahs(number, ayah)["ayahs"][0]
            result["links"] = self._links(number, ayah)
            if refs := self._risale_refs(number, ayah):            # tefsir sunucusu: Risale önce, metni olmadan
                result["risale"] = refs
                result["risale_note"] = RISALE_REFS_NOTE
            if self.has_classical() and (classical := self._classical(number, ayah)):
                result["classical_works"] = classical          # Risale'nin yerlerinden sonra (eksen görünümde, T6)
                _fit_quotations(result)
        return result

    def _ottoman_filter(self, column: str = "q.sentence_id") -> tuple[str, list[str]] | None:
        """Osmanlıca ciltlerin cümlelerini dışarıda bırakan koşul (`column` cümle kimliği); profilde yoksa None."""
        slugs = [r[0] for r in self.conn.execute("SELECT slug FROM works WHERE language = 'os'")]
        if not slugs:
            return None
        return " AND ".join(f"{column} NOT LIKE ?" for _ in slugs), [s + "/%" for s in slugs]

    def _risale_refs(self, sura: int, ayah: int) -> list[dict]:
        """Risale'nin bu âyetle kurduğu ilişkiler, kimlik ve atıfla (metin yok): yalnız tefsir profilinde
        (`build_db._risale_refs` genel profilden kurar; tablo öbür profillerde yoktur)."""
        if not hasattr(self, "_has_refs") or self._has_refs[0] is not self.conn:
            self._has_refs = (self.conn, bool(self.conn.execute(
                "SELECT 1 FROM sqlite_master WHERE name = 'risale_refs'").fetchone()))
        if not self._has_refs[1]:
            return []
        rows = self.conn.execute("SELECT id, cite_as, kind, strength, scope FROM risale_refs WHERE sura = ? AND"
                                 " ? BETWEEN ayah_start AND ayah_end ORDER BY strength = 'weak', rowid", (sura, ayah))
        rows, _, _ = osmanlica.split(rows, key=lambda r: r["id"])    # B16 Tur 20: Osmanlıca bağ Türkçenin tekrarı
        return [{"id": r["id"], "cite_as": r["cite_as"], "kind": r["kind"], "strength": r["strength"], "scope": r["scope"]}
                for r in rows]

    def _index_target(self, node_id: str) -> str | None:
        """B18.4: fihrist düğümünün özetlediği asıl bölüm (`lemalar/fihrist/lema-17/nota-02` -> `lemalar/17/nota-02`).
        Kök: kimliğin kendisi (`munacat`), `lema-17`, baştaki numara (Mesnevî: `1-lemalar`) ya da sıra sayısı
        (`yirmidokuzuncu-lema-i-arabiye` -> 29). Alt yol düğüm düğüm: yoksa asıl bölümün altında aynı adla biten tek
        düğüm, o da yoksa en yakın üst bölüm. Kök bulunmazsa None."""
        cache = self.__dict__.setdefault("_index_cache", {})
        if node_id in cache:
            return cache[node_id]
        target = None
        if m := _INDEX_ID.match(node_id):
            volume, (root, *rest) = m.group(1), m.group(2).split("/")
            exists = lambda ident: self.conn.execute("SELECT 1 FROM nodes WHERE id = ?", (ident,)).fetchone()
            candidates = [root]
            if n := _INDEX_ROOT.match(root):
                candidates.append(n.group(1))
            if n := re.match(r"^\d+-(.+)$", root):
                candidates.append(n.group(1))
            if (number := parse_ordinal(fold(root.split("-")[0]))) is not None:
                candidates.append(str(number))
            target = next((f"{volume}/{c}" for c in candidates if exists(f"{volume}/{c}")), None)
            if target is None and exists(root):               # cildin sonundaki ayrı eser (Lemeât, Hakikat Çekirdekleri)
                target = root
            if target is None:                                # başka eserde aynı adlı tek bölüm (Anglikan → Lemeât)
                rows = self.conn.execute("SELECT id FROM nodes WHERE id LIKE ? AND id NOT LIKE '%/fihrist/%' LIMIT 2",
                                         (f"%/{root}",)).fetchall()
                target = rows[0][0] if len(rows) == 1 else None
            for part in rest if target else ():
                if exists(f"{target}/{part}"):
                    target = f"{target}/{part}"
                    continue
                rows = self.conn.execute("SELECT id FROM nodes WHERE id > ? AND id < ? AND id LIKE ? LIMIT 2",
                                         (f"{target}/", f"{target}0", f"%/{part}")).fetchall()
                if len(rows) != 1:
                    break
                target = rows[0][0]
        cache[node_id] = target
        return target

    def _index_of(self, sentence_id: str) -> dict:
        """Fihrist cümlesinde `index_of` (asıl bölüm); öbür cümlelerde boş."""
        if "/fihrist/" not in sentence_id:
            return {}
        node = self.conn.execute("SELECT node_id FROM sentences WHERE id = ?", (sentence_id,)).fetchone()
        target = self._index_target(node[0] if node else sentence_id.rsplit("/", 1)[0])
        return {"index_of": {"id": target, "ref": self._node(target)["ref"]}} if target else {}

    def _sentence_layer(self, work: str, sentence_id: str) -> dict:
        """Arama sonucunda: cümle eser içi bir katmandaysa (muhakkikin girişi) onu söyler; yalnız müfessirin ve klasik
        eserde."""
        if work not in self._layered_works():
            return {}
        if self._has_paragraph_layer() and (row := self.conn.execute(
                "SELECT p.layer FROM sentences s JOIN paragraphs p ON p.id = s.paragraph_id WHERE s.id = ?",
                (sentence_id,)).fetchone()) and (own := _paragraph_layer(row[0])):
            return self._layer_fields(work, own) if own["authority"] == "metin" else {}
        layer = self._layer(sentence_id.rsplit("/", 1)[0])
        return self._layer_fields(work, layer) if layer else {}

    def _has_paragraph_layer(self) -> bool:
        """`paragraphs.layer` sütunu (K6.1) bu veritabanında var mı? Şema sürümü artırılmadı: sütunsuz eski
        veritabanları da çalışır."""
        return any(r[1] == "layer" for r in self.conn.execute("PRAGMA table_info(paragraphs)"))

    def _passage_layer(self, work: str, rows: list[sqlite3.Row], out: list[dict]) -> dict:
        """get_passage: istenen cümlelerin katmanı. Paragrafın kendi katmanı (K6.1: Mevâkıf'ta etiketi paragrafa
        yapışık metin ya da şerh) bölümünkinin önündedir. Hepsi aynıysa sonuçta tek `layer`, karışıksa metin
        cümlelerinde `layer` ve bir not."""
        own = {}
        if self._has_paragraph_layer():
            ids = list({r["paragraph_id"] for r in rows})
            own = {r[0]: layer for r in self.conn.execute(
                f"SELECT id, layer FROM paragraphs WHERE id IN ({_placeholders(ids)}) AND layer IS NOT NULL", ids)
                if (layer := _paragraph_layer(r[1]))}
        nodes = {}

        def effective(r: sqlite3.Row) -> dict | None:
            if layer := own.get(r["paragraph_id"]):
                return layer if layer["authority"] == "metin" else None
            if r["node_id"] not in nodes:
                nodes[r["node_id"]] = self._layer(r["node_id"])
            return nodes[r["node_id"]]

        layers = {r["id"]: effective(r) for r in rows}
        kinds = {(x or {}).get("authority") for x in layers.values()}
        if len(kinds) == 1:
            first = next(iter(layers.values()))
            return self._layer_fields(work, first) if first else {}
        by = next((x["by"] for x in layers.values() if x and x.get("by")), None) or "another author"
        for record in out:
            if layers.get(record["id"]):
                record["layer"] = {k: v for k, v in layers[record["id"]].items() if k != "note"}
        return {"layer_note": f"The range mixes the base text (matn) and the commentary: only the sentences marked "
                              f"layer are {by}'s; the others are the commentator's."}

    def _layer_fields(self, work: str, layer: dict) -> dict:
        """Katmanın alanları. Şerh edilen metin katmanında (`metin`) `author` sözün sahibidir, eserin yazarı `work_author`
        (2026-12-02: E10'un ölçüsünde model, katmanı söyleyen alanın yanındaki eser yazarını alıp Haskefî'nin metnini
        İbn Âbidîn'e, Derdîr'inkini Desûkî'ye mal ediyordu)."""
        if not layer.get("by") or layer["authority"] != "metin":       # muhakkikin girişinde `author` eserin yazarı (T6)
            return {"layer": layer}
        row = self.conn.execute("SELECT author FROM works WHERE slug = ?", (work,)).fetchone()
        return {"layer": layer, "author": layer["by"], **({"work_author": row[0]} if row and row[0] else {})}

    def _layered_works(self) -> frozenset[str]:
        """Eser içi katmanı (muhakkikin girişi) olabilen eserler: müfessirlerin ve klasik eserler (E2.4). Her çağrıda
        sorulur: veritabanı yenilenince sunucu yeni dosyayı açar."""
        return frozenset(r[0] for r in self.conn.execute(
            "SELECT slug FROM works WHERE collection IN (?, ?) AND built = 1", (Collection.TEFSIR, Collection.KLASIK)))

    def _classical_works(self) -> dict[str, sqlite3.Row]:
        return {r["slug"]: r for r in self.conn.execute(
            "SELECT slug, title, author FROM works WHERE collection = ? AND built = 1 ORDER BY ord", (Collection.TEFSIR,))}

    def lemma(self, sura: str, ayah: int, word: str | None = None, max_words: int = LEMMA_TEXT_WORDS) -> dict:
        """A6.4: âyetin sözlerini müfessirlerin nasıl şerh ettiği (lemma katmanı, `tefsir_lemma.py`). `word` verilmezse
        âyetin bütün lemmaları eser eser; verilirse yalnız o sözü kapsayanlar: kelime numarası ("3"), aralık ("2-3")
        ya da Arapça söz ("بالغيب"). Her lemmanın parça aralığı, atfı ve metni (uzunsa kesilir, `get_passage` ile
        sürer)."""
        number = self._sura_number(sura)
        row = self.conn.execute("SELECT text_simple FROM quran_ayahs WHERE sura = ? AND ayah = ?",
                                (number, ayah)).fetchone()
        if row is None:
            raise LibraryError(f"No verse {number}:{ayah}.")
        words = row[0].split()
        try:
            rows = self.conn.execute(
                "SELECT * FROM tefsir_lemmas WHERE sura = ? AND genel = 0 AND ayah_start <= ? AND ayah_end >= ?",
                (number, ayah, ayah)).fetchall()
        except sqlite3.OperationalError:
            raise LibraryError("This library has no lemma layer.") from None
        wanted = _wanted_words(word, words) if word else None
        if word and not wanted:
            raise LibraryError(f"{word!r} is not a word of {number}:{ayah}; the verse's words are numbered in "
                               "verse.words.")
        works = self._classical_works()
        out: dict[str, dict] = {}
        for r in rows:
            lo = r["word_start"] if r["ayah_start"] == ayah else 1
            hi = r["word_end"] if r["ayah_end"] == ayah else len(words)
            if wanted and not (wanted & set(range(lo, hi + 1))):
                continue
            if r["work"] not in works:
                continue
            first, last = self._sentence(r["first_id"]), self._sentence(r["last_id"])
            parts = self.conn.execute("SELECT id, text, incipit FROM sentences WHERE node_id = ? AND seq BETWEEN ? AND ?"
                                      " ORDER BY seq", (first["node_id"], first["seq"], last["seq"])).fetchall()
            text, count = [], 0
            for p in parts:
                if count >= max_words:
                    break
                text.append(p["text"])
                count += len(p["text"].split())
            span = r["first_id"] if r["first_id"] == r["last_id"] else f"{r['first_id']}..{r['last_id'].rsplit('/', 1)[1]}"
            item = {"words": f"{number}:{r['ayah_start']}:{r['word_start']}"
                             + (f"-{r['word_end']}" if (r["ayah_end"], r["word_end"]) != (r["ayah_start"], r["word_start"])
                                and r["ayah_end"] == r["ayah_start"] else
                                f"-{r['ayah_end']}:{r['word_end']}" if r["ayah_end"] != r["ayah_start"] else ""),
                    "lemma": r["text"], "confidence": r["confidence"], "id": span, "parts": len(parts),
                    "cite_as": cite(self._node(first["node_id"])["ref"], opening(parts[0]["incipit"], parts[0]["text"]),
                                    len(parts), unit_word(parts[0]["id"])) if len(parts) <= MAX_CITED
                    else hit_cite(first["ref"], parts[0]["incipit"], parts[0]["text"]),
                    "text": " ".join(text)}
            if len(text) < len(parts) or count > max_words:
                item["truncated"] = True
            entry = out.setdefault(r["work"], {"work": r["work"], "title": works[r["work"]]["title"],
                                               "author": works[r["work"]]["author"], "lemmas": []})
            entry["lemmas"].append(item)
        order = {slug: n for n, slug in enumerate(works)}
        result = {"verse": {"ref": self._verse_ref(number, ayah, ayah),
                            "words": [{"n": i, "word": w} for i, w in enumerate(words, 1)]},
                  "commentaries": sorted(out.values(), key=lambda e: order[e["work"]]),
                  "missing": [works[w]["title"] for w in works if w not in out],
                  "note": LEMMA_NOTE}
        if word:
            result["asked"] = {"word": word, "numbers": sorted(wanted)}
        return result

    def _classical(self, sura: int, ayah: int, limit: int = MAX_LINKS) -> list[dict]:
        """Âyetin müfessirlerin eserlerindeki yerleri (T6): âyeti işleyen birim (yapı bağı) ve şerhteki alıntıları
        (lemma adayı ve öbürleri, güçlüler önce). Bağın türü ve yöntemiyle; hüküm değil."""
        works = self._classical_works()
        out: dict[str, dict] = {}
        rows = self.conn.execute(
            "SELECT l.source, l.type, l.relation, l.strength, l.scope, l.method, l.target, l.part FROM links l"
            " WHERE l.file LIKE 'tefsir/%' AND l.target LIKE ? ORDER BY l.strength = 'weak', l.rowid",
            (f"quran:{sura}:%",)).fetchall()
        for r in rows:
            verse = _verse_target(r["target"])
            if not verse or not verse[1] <= ayah <= verse[2]:
                continue
            work = r["source"].split("/", 1)[0]
            if work not in works:
                continue
            entry = out.setdefault(work, {"work": work, "title": works[work]["title"], "author": works[work]["author"],
                                          "units": [], "quotations": [], "quotations_total": 0})
            if r["scope"] == "section":
                node = self._node(r["source"])
                unit = {"section": node["id"], "ref": node["ref"], "verses": self._verse_ref(*verse),
                        "relation": r["relation"], "method": r["method"]}
                if node["extra"] and (printed := json.loads(node["extra"]).get("printed")):
                    unit["printed"] = printed
                entry["units"].append(unit)
                continue
            known = next((q for q in entry["quotations"] if q["id"] == r["source"]), None)
            if known:                                   # cümlede birden çok alıntı: tek kayıt, ilişkiler birlikte
                if r["relation"] not in known["relation"].split(", "):
                    known["relation"] += ", " + r["relation"]
                continue
            entry["quotations_total"] += 1
            if len(entry["quotations"]) < limit:
                s = self._sentence(r["source"])
                quote = {"id": s["id"], "cite_as": hit_cite(s["ref"], s["incipit"], s["text"]),
                         "relation": r["relation"], "strength": r["strength"], "method": r["method"]}
                if reviews := self._reviews(r["source"], r["target"], r["type"], r["part"] or ""):
                    quote.update(reviews)
                entry["quotations"].append(quote)
        for work, chapters in self._chapters_on(sura, ayah, works).items():   # K10.2: başka birimdeki fasıl
            entry = out.setdefault(work, {"work": work, "title": works[work]["title"], "author": works[work]["author"],
                                          "units": [], "quotations": [], "quotations_total": 0})
            entry["also_treated"] = chapters
            entry["also_treated_note"] = ALSO_TREATED_NOTE
        order = {slug: n for n, slug in enumerate(works)}            # katalog sırası: müellifin vefatına göre
        return sorted(out.values(), key=lambda e: order[e["work"]])

    def _chapters_on(self, sura: int, ayah: int, works: dict) -> dict[str, list[dict]]:
        """K10.2 (B18.2, kullanıcının kararı 2026-12-06, b): müfessirin bir âyete ayırdığı fasıl başka âyetin biriminde
        durabilir (Râzî'nin Fâtiha'sı konu konu yazılmış: "الفصل الخامس في تفسير قوله إياك نعبد وإياك نستعين" altafsir
        sınırıyla 1:7'nin biriminde). Fasıl başlığı ("الفصل …" / "الباب …") parçanın başıdır; başlıktaki "قوله" ya da
        "تفسير"den sonraki söz (en çok 4 kelime, ilk virgüle kadar) bir âyetin başıysa o âyet, değilse sûrede yalnız bir
        âyette geçiyorsa o âyettir. Fasıl bir sonraki başlığa ya da birimin sonuna kadar sürer. Yalnız birimi o âyeti
        kapsamayan fasıl gösterilir; kimlik değişmez."""
        verses = [(n, search_words(t)) for n, t in self.conn.execute(
            "SELECT ayah, text_simple FROM quran_ayahs WHERE sura = ? ORDER BY ayah", (sura,))]
        out: dict[str, list[dict]] = {}
        for work in works:
            rows = self.conn.execute(
                "SELECT id, node_id, seq, text FROM sentences WHERE node_id >= ? AND node_id < ? AND hasiye = 0"
                " AND (text LIKE 'الفصل%' OR text LIKE 'الباب%') ORDER BY seq",
                (f"{work}/{sura}/", f"{work}/{sura}0")).fetchall()
            for i, r in enumerate(rows):
                if _verse_of_heading(r["text"], verses) != ayah:
                    continue
                node = self._node(r["node_id"])
                covered = json.loads(node["extra"]).get("verses") if node["extra"] else None
                if covered and covered["start"] <= ayah <= covered["end"]:
                    continue                                   # fasıl âyetin kendi biriminde
                nxt = rows[i + 1] if i + 1 < len(rows) and rows[i + 1]["node_id"] == r["node_id"] else None
                last = self.conn.execute(
                    "SELECT id FROM sentences WHERE node_id = ? AND hasiye = 0 AND seq >= ?" + (" AND seq < ?" if nxt else "")
                    + " ORDER BY seq DESC LIMIT 1", (r["node_id"], r["seq"], *([nxt["seq"]] if nxt else []))).fetchone()[0]
                first = self._sentence(r["id"])
                count = self.conn.execute("SELECT COUNT(*) FROM sentences WHERE node_id = ? AND hasiye = 0 AND seq"
                                          " BETWEEN ? AND ?", (r["node_id"], r["seq"],
                                                               self._sentence(last)["seq"])).fetchone()[0]
                out.setdefault(work, []).append({
                    "id": r["id"] if last == r["id"] else f"{r['id']}..{last.rsplit('/', 1)[1]}", "parts": count,
                    "heading": r["text"][:120], "cite_as": hit_cite(first["ref"], first["incipit"], first["text"])})
        return out

    def _links(self, sura: int, ayah: int) -> list[dict]:
        """Âyetle bağ kuran yerler (güçlüler önce, kitap sırasıyla), kanıt cümleleriyle."""
        rows = self.conn.execute(
            "SELECT l.kind, l.strength, l.scope, l.ayah_start, l.ayah_end, n.id AS node_id, n.ref AS node_ref,"
            " s.id AS sid, s.ref AS sref, s.incipit, s.text FROM ayah_links l JOIN nodes n ON n.id = l.node_id"
            " JOIN sentences s ON s.id = l.evidence_id WHERE l.sura = ? AND ? BETWEEN l.ayah_start AND l.ayah_end"
            " ORDER BY l.strength = 'weak', s.seq LIMIT ?", (sura, ayah, MAX_LINKS)).fetchall()
        # B16 Tur 20 (GB103): Osmanlıca cildin bağı Türkçe bölümün bağının tekrarıdır (49:12'de Barla Lâhikası'nın
        # Osmanlıcası ayrı güçlü bağ görünüyordu); yalnız Osmanlıcada bağ varsa kalır (`osmanlica.split`)
        rows, _, _ = osmanlica.split(rows, key=lambda r: r["node_id"])
        out = []
        for r in rows:
            item = {"kind": r["kind"], "strength": r["strength"], "scope": r["scope"], "section": r["node_id"],
                    "ref": r["node_ref"], "evidence": {"id": r["sid"], "ref": r["sref"],
                                                       "opening": opening(r["incipit"], r["text"])}}
            verse = f"quran:{sura}:{r['ayah_start']}" + (f"-{r['ayah_end']}" if r["ayah_end"] != r["ayah_start"] else "")
            source = r["node_id"] if r["scope"] == "section" else r["sid"]
            if reviews := self._reviews(source, verse, "relation"):
                item.update(reviews)
            out.append(item)
        return out

    def _reviews(self, source: str, target: str, type_: str, part: str = "") -> dict:
        """Bağ üzerine denetçilerin geçerli kararları (`link_reviews.py`), denetçinin sabit numarasıyla (ad
        yayımlanmaz) ve karşıladığı alanlarla (alanı tutmayan karar `competent: false`); yoksa boş: bağı kural kurdu,
        kimse bakmadı. `review_fields`: bağın gerektirdiği alanlar ve ehil denetçilerin kabulüyle karşılananlar
        (hepsi karşılanmadıkça bağ "denetlendi" sayılmaz; itiraz kararlarda görünür)."""
        rows = self.conn.execute(
            "SELECT status, strength, reviewer, needs, fields, date, reason FROM link_reviews WHERE source = ?"
            " AND target = ? AND type = ? AND part = ? ORDER BY date, reviewer", (source, target, type_, part)).fetchall()
        if not rows:
            return {}
        reviews, covered = [], set()
        for r in rows:
            fields = [f for f in r["fields"].split(",") if f]
            item = {"status": r["status"], **({"strength": r["strength"]} if r["strength"] else {}),
                    "reviewer": r["reviewer"], **({"fields": fields} if fields else {"competent": False}),
                    "date": r["date"], **({"reason": r["reason"]} if r["reason"] else {})}
            reviews.append(item)
            if r["status"] == "reviewed":
                covered.update(fields)
        needs = [f for f in rows[0]["needs"].split(",") if f]
        return {"reviews": reviews, "review_fields": {"needs": needs, "covered": sorted(covered & set(needs))}}

    def ayahs(self, sura: str | int, ayah: int, end: int | None = None, context: int = 0) -> dict:
        """Kur'ân'dan âyet ya da âyet aralığı: harekeli metin (Medine Mushafı hattı) ve Vakıf meali."""
        if not self._has_quran():
            raise LibraryError("The Qur'an layer is not installed in this database.")
        number = self._sura_number(str(sura))
        count = self.conn.execute("SELECT ayahs FROM quran_suras WHERE number = ?", (number,)).fetchone()[0]
        end = ayah if end is None else end
        if not 1 <= ayah <= end <= count:
            raise LibraryError(f"{self._sura_name(number)} has verses 1–{count}; got {ayah}–{end}.")
        if end - ayah + 1 > MAX_AYAHS:
            raise LibraryError(f"At most {MAX_AYAHS} verses at a time.")
        first, last = max(1, ayah - context), min(count, end + context)
        translators = dict(self.conn.execute("SELECT id, name FROM quran_translators ORDER BY ord").fetchall())
        meals = defaultdict(list)
        for r in self.conn.execute(
                "SELECT t.ayah, t.translator, t.text, t.first_ayah, t.last_ayah FROM quran_translations t"
                " JOIN quran_translators q ON q.id = t.translator WHERE t.sura = ? AND t.ayah BETWEEN ? AND ?"
                " ORDER BY q.ord", (number, first, last)):
            meal = {"translator": translators[r["translator"]], "text": r["text"]}
            if r["first_ayah"] != r["last_ayah"]:
                meal["covers_verses"] = f"{number}:{r['first_ayah']}-{r['last_ayah']}"
            meals[r["ayah"]].append(meal)
        # B16 Tur 18: Osmanlıca ciltteki tekrarlar sayılmaz (find_ayah gibi); âyet yalnız orada geçiyorsa onlar sayılır
        os_where = self._ottoman_filter("q.sentence_id")
        turkish_case = f"CASE WHEN q.sentence_id IS NULL OR ({os_where[0]}) THEN 1 ELSE 0 END" if os_where else "1"
        quoted = {}
        for r in self.conn.execute(
                f"SELECT a.ayah, count(*) AS n, sum({turkish_case}) AS tr FROM quran_ayahs a JOIN (SELECT sura,"
                " ayah_start, ayah_end, sentence_id FROM arabic WHERE sura = ? UNION ALL SELECT sura, ayah_start,"
                " ayah_end, sentence_id FROM ayah_quotes WHERE sura = ?) q ON a.ayah BETWEEN q.ayah_start AND"
                " q.ayah_end WHERE a.sura = ? AND a.ayah BETWEEN ? AND ? GROUP BY a.ayah",
                [*(os_where[1] if os_where else []), number, number, number, first, last]):
            quoted[r["ayah"]] = r["tr"] or r["n"]
        by_ayah = defaultdict(list)
        for r in self.conn.execute(
                "SELECT a.ayah, l.strength, l.node_id FROM quran_ayahs a JOIN ayah_links l ON l.sura = a.sura"
                " AND a.ayah BETWEEN l.ayah_start AND l.ayah_end WHERE a.sura = ? AND a.ayah BETWEEN ? AND ?",
                (number, first, last)):
            by_ayah[r["ayah"]].append(r)
        links = defaultdict(lambda: {"strong": 0, "weak": 0})
        for verse, rows in by_ayah.items():        # B16 Tur 20: Osmanlıca bağlar sayılmaz (`_links` gibi)
            for r in osmanlica.split(rows, key=lambda r: r["node_id"])[0]:
                links[verse][r["strength"]] += 1
        out = []
        for r in self.conn.execute("SELECT ayah, text FROM quran_ayahs WHERE sura = ? AND ayah BETWEEN ? AND ?"
                                   " ORDER BY ayah", (number, first, last)):
            item = {"ayah": r["ayah"], "ref": f"{self._sura_name(number)} Sûresi, {number}:{r['ayah']}",
                    "text": r["text"], "translations": meals[r["ayah"]],
                    "quoted_in_works": quoted.get(r["ayah"], 0)}
            if r["ayah"] in links:
                item["linked_in_works"] = links[r["ayah"]]
            if not ayah <= r["ayah"] <= end:
                item["context"] = True
            out.append(item)
        return {"sura": number, "name": self._sura_name(number), "ayahs": out, "attribution": QURAN_ATTRIBUTION}

    def _verse_ref(self, sura: int, start: int, end: int) -> str:
        return f"{self._sura_name(sura)} Sûresi, {sura}:{_ayah_span(start, end)}"

    # ------------------------------------------------------------ lügat (A4)

    def has_lugat(self) -> bool:
        try:
            return self.conn.execute("SELECT EXISTS (SELECT 1 FROM lugat)").fetchone()[0] == 1
        except sqlite3.OperationalError:          # lügatsız (eski ya da tefsir) veritabanı
            return False

    def lexicon(self) -> lugat.Lexicon:
        """Lügatın eşleme dizini; veritabanı yenilenince yeniden kurulur."""
        conn = self.conn
        if self._lexicon is None or self._lexicon[0] is not conn:
            if not self.has_lugat():
                raise LibraryError("The dictionary is not installed in this database.")
            entries = [{"id": r["id"], "word": r["word"], "meaning": r["meaning"],
                        "variants": json.loads(r["variants"]) if r["variants"] else [], "exact": bool(r["exact"])}
                       for r in conn.execute("SELECT * FROM lugat ORDER BY id")]
            row = conn.execute("SELECT value FROM meta WHERE key = 'lugat_source'").fetchone()
            self._lexicon = (conn, lugat.Lexicon(entries, json.loads(row[0]) if row else None))
        return self._lexicon[1]

    def lookup_words(self, words: list[str]) -> dict:
        """Kelime ya da tamlamaların lügattaki maddeleri; tamlama bulunmazsa kelimeleri tek tek."""
        lex = self.lexicon()
        results = []
        for text in words:
            found = lex.lookup(text)
            item: dict = {"query": text, "entries": [lugat.record(m) for m in found]}
            if not found:
                parts = search_words(text)
                if len(parts) > 1:
                    spans = lex.spans(text)
                    covered = [(i, n, f) for i, n, f in spans if not any(j <= i and i + n <= j + m and (j, m) != (i, n)
                                                                          for j, m, _ in spans)]
                    item["parts"] = [{"words": lugat.surface(text, i, n), "entries": [lugat.record(m) for m in f]}
                                     for i, n, f in covered]
                if not item.get("parts"):
                    item["note"] = "Not in the dictionary."
            results.append(item)
        src = lex.source
        return {"dictionary": f"{src.get('name', lugat.SOURCE_NAME)} ({src.get('url', lugat.SOURCE_URL)}, "
                              f"version {src.get('version', '?')})",
                "note": lugat.NOTE, "results": results}

    def _has_quran(self) -> bool:
        return self.conn.execute("SELECT EXISTS (SELECT 1 FROM quran_ayahs)").fetchone()[0] == 1

    def _sura_name(self, number: int) -> str | None:
        row = self.conn.execute("SELECT name FROM quran_suras WHERE number = ?", (number,)).fetchone()
        row = row or self.conn.execute("SELECT name FROM sura_names WHERE number = ? LIMIT 1", (number,)).fetchone()
        return row[0] if row else None

    def find_hadith(self, text: str, limit: int = 20) -> dict:
        """Arapça metinden Risale'deki hadis parçaları, dayanakları ve eşleşen rivayetler (`hadis.py`)."""
        key = skeleton(text)
        if len(key) < 4:
            if (turkish := self._turkish_readings(text, limit)) is not None:
                return turkish
            # B16 Tur 29 (DK146): Arapça ama kısa söz ("كردي": iskeleti üç harf) Türkçe sanılıyordu
            if re.search(r"[؀-ۿ]", text):
                raise LibraryError("Too few Arabic letters to match a hadith: give more of its words (two or three "
                                   "at least); for a single word use search.")
            raise LibraryError("Give the Arabic words of the hadith; use search for Turkish words.")
        lookup = lambda k: [r[0] for r in self.conn.execute(
            "SELECT hadith_key FROM arabic WHERE hadith_key = ? OR hadith_key LIKE ? OR (length(hadith_key) >= 8 AND ? LIKE '%' || hadith_key || '%')"
            " GROUP BY hadith_key ORDER BY hadith_key != ?, count(*) DESC LIMIT 5", (k, f"%{k}%", k, k))]
        keys = lookup(key)
        spelled = None
        if not keys:
            # K27.3 (B18, 2026-12-06): kitaplar "هاذم اللذات", Risale "هَادِمِ" (ذ / د); kelime kelime öbür harfle denenir
            for other in _dhal_dal_keys(text):
                if keys := lookup(other):
                    spelled = other
                    break
        if not keys:
            return {"parts": [], "note": "No part marked as a hadith in the works has these words. Try search."}
        parts = []
        for k in keys:
            found = {r[0] for r in self.conn.execute("SELECT DISTINCT hadith_support FROM arabic WHERE hadith_key = ?", (k,))}
            support = next((s for s in SUPPORT_ORDER if s in found), None)     # kısa ifadede geçişler ayrılabilir
            part = self.conn.execute("SELECT total FROM hadith_parts WHERE hadith_key = ?", (k,)).fetchone()
            # B16 Tur 10 (PR52): Osmanlıca ciltler Türkçe metnin tekrarıdır (hadis ve âyet dosyası gibi); yer
            # sayılmaz, yalnız kaç kez tekrarlandığı söylenir (eklenti "dört yerde" diyordu, iki yerdi)
            rows = self.conn.execute(
                "SELECT s.id, s.ref, w.language = 'os' AS ottoman FROM arabic a JOIN sentences s ON s.id = a.sentence_id"
                " JOIN works w ON w.slug = s.work WHERE a.hadith_key = ? ORDER BY s.seq", (k,)).fetchall()
            # B16 Tur 17: yalnız Osmanlıca ciltte işaretli parçada (genelde 11) yerler kalır: tekrarı olduğu Türkçe
            # yer yoktur (Tur 16'nın get_hadith düzeltmesi gibi)
            places, ottoman, only_ottoman = osmanlica.split(rows, key=lambda r: r["id"])
            parts.append({
                "hadith_support": support, "occurrences": len(places),
                **({"ottoman_repeats": ottoman} if ottoman else {}),
                **({"places_note": "These places are only in the Ottoman-script volumes: the same passage in the "
                                   "Turkish volumes is not marked as this hadith."} if only_ottoman else {}),
                "reports_total": part[0] if part else 0,
                "cited_in": self._hadith_citations(k),
                "read_reports": [self._with_library_id({**_report_summary(r), "relation": r["relation"]}) for r in self.conn.execute(
                    "SELECT DISTINCT r.*, g.relation FROM arabic a JOIN hadith_region g ON g.paragraph_id = a.paragraph_id"
                    " AND g.ord = a.ord JOIN hadith_reports r ON r.id = g.report_id WHERE a.hadith_key = ? LIMIT ?", (k, MAX_CITATIONS))],
                "located_reports": [self._with_library_id(_report_summary(r)) for r in self.conn.execute(
                    "SELECT DISTINCT r.* FROM arabic a JOIN hadith_located l ON l.paragraph_id = a.paragraph_id AND l.ord = a.ord"
                    " JOIN hadith_reports r ON r.id = l.report_id WHERE a.hadith_key = ? LIMIT ?", (k, MAX_CITATIONS))],
                **self._mentioned(k),
                **self._readings(k),
                "places": [{"id": p["id"], "ref": p["ref"]} for p in places[:limit]],
                "reports": [self._with_parallels(_report_summary(r)) for r in self.conn.execute(
                    "SELECT r.* FROM hadith_matches m JOIN hadith_reports r ON r.id = m.report_id"
                    " WHERE m.hadith_key = ? ORDER BY m.rank", (k,))]})
        note = HADITH_NOTE + (" " + READING_NOTE if any("model_readings" in p or "report_flags" in p for p in parts) else "")
        if any("parallels" in r for p in parts for r in p["reports"]):
            note += " " + PARALLELS_NOTE
        if any("ottoman_repeats" in p for p in parts):
            note += (" ottoman_repeats: the same sentences again in the Ottoman-script volumes; they are not further "
                     "places in the works and are not counted in occurrences.")
        out = {"parts": parts, "note": note}
        if spelled:
            out["spelling_variant"] = ("No part has these words as written: found with ذ and د exchanged in a word "
                                       "(هاذم / هادم), as the books and the works spell them differently. Check that "
                                       "the part is the saying meant.")
        return out

    def _mentioned(self, key: str) -> dict:
        """K9.1 C (B19): söz Feyzü'l-Kadîr ya da Keşfü'l-Hafâ maddesinin şerhinde aynen geçiyor, yanında tahric
        sözü var. Maddenin rivayeti değildir, dayanağa sayılmaz."""
        rows = self.conn.execute(
            "SELECT DISTINCT r.* FROM links l JOIN hadith_reports r ON r.id = substr(l.target, 14)"
            " WHERE l.part = ? AND l.method = 'corpus' AND l.relation = 'mentioned'"
            " AND l.target LIKE 'hadis-derlem:%' LIMIT ?", (key, MAX_CITATIONS)).fetchall()
        if not rows:
            return {}
        return {"mentioned_in_entries": [self._with_library_id(_report_summary(r)) for r in rows],
                "mentioned_note": MENTIONED_NOTE}

    def _turkish_readings(self, text: str, limit: int) -> dict | None:
        """Türkçe sözden E7.5'in okumaları (yalnız yerel profil; tablo yoksa None: araç eskisi gibi hata verir).
        Sorgunun kelimeleri (en az iki) sözün kelimelerinin başında geçmeli (ekler serbest); cümle kimliği de olur."""
        if not self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'hadith_turkish_readings'").fetchone():
            return None
        words = search_words(text)
        rows = self.conn.execute(
            "SELECT t.*, s.ref, s.incipit, s.text AS sentence_text FROM hadith_turkish_readings t"
            " JOIN sentences s ON s.id = t.sentence_id ORDER BY s.seq, t.similarity DESC").fetchall()
        wanted = text.strip()
        found: dict[str, dict] = {}
        for r in rows:
            have = r["words"].split()
            matched = len(words) >= 2 and all(any(h.startswith(w) for h in have) for w in words)
            if r["sentence_id"] != wanted and not matched:
                continue
            place = found.setdefault(r["sentence_id"], {
                "id": r["sentence_id"], "cite_as": hit_cite(r["ref"], r["incipit"], r["sentence_text"]),
                "quote": r["quote"], "model_readings": []})
            if "human" in r.keys() and r["human"] and "human_readings" not in place:
                place["human_readings"] = json.loads(r["human"])
            place["model_readings"].append({k: v for k, v in {
                "hadith_library_id": r["report_id"], "book": r["book"], "number": r["number"],
                "excerpt": r["excerpt"], "relation": json.loads(r["relation"]), "speaker": r["speaker"],
                "reader_notes": json.loads(r["notes"]),
                "book_notes": json.loads(r["book_notes"]) if r["book_notes"] else None,
                "layers": json.loads(r["layers"]) if r["layers"] else None,
                "parallels": json.loads(r["kunye"]) if r["kunye"] else None}.items() if v})
        if not found:
            return None
        return {"turkish_readings": list(found.values())[:limit], "note": TURKISH_READING_NOTE}

    def _with_library_id(self, record: dict) -> dict:
        """B16 Tur 5: rivayetin hadis kütüphanesindeki kimliği (`bukhari:1` -> `bukhari/1` değildir); tablo yoksa yok."""
        if self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'hadith_library_ids'").fetchone() and (
                row := self.conn.execute("SELECT library_id FROM hadith_library_ids WHERE report_id = ?",
                                         (record["id"],)).fetchone()):
            record["hadith_library_id"] = row[0]
        return record

    def _with_parallels(self, record: dict) -> dict:
        """Rivayetin hadis kütüphanesindeki künyeleri (E7); tablo yoksa kayıt değişmez."""
        self._with_library_id(record)
        if not self.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'hadith_kunye'").fetchone():
            return record
        rows = self.conn.execute("SELECT * FROM hadith_kunye WHERE report_id = ? ORDER BY size DESC", (record["id"],)).fetchall()
        if rows:
            record["parallels"] = [{"id": r["kunye_id"], "reports": r["size"], "books": r["books"],
                                    "wording": r["wording"], "hadith_library_id": r["library_id"]} for r in rows]
        return record

    def _readings(self, key: str) -> dict:
        """Model okuması, rivayet denetiminin uyarıları ve kitapların ifadeleri; yoksa boş (genel profil)."""
        out: dict = {}
        readings = self.conn.execute(
            "SELECT h.*, r.title, r.number, r.text, r.grades, r.id FROM hadith_readings h JOIN hadith_reports r ON r.id = h.report_id"
            " WHERE h.hadith_key = ? ORDER BY h.kind = 'match', h.same DESC, h.in_cited_chapter IS NOT 1, h.report_id", (key,)).fetchall()
        if readings:
            out["model_readings"] = [{
                **_report_summary(r), "text": r["text"],
                "kind": "candidate (its words do not match; read by two models)" if r["kind"] == "candidate" else "matched report",
                "same": bool(r["same"]), "relation": sorted({r["relation_a"], r["relation_b"]}),
                **({"speaker": r["speaker_a"]} if r["speaker_a"] == r["speaker_b"] and r["speaker_a"] else {}),
                **({"in_cited_chapter": True} if r["in_cited_chapter"] else {})} for r in readings]
        if flags := [FLAG_TEXT[f[0]] for f in self.conn.execute("SELECT flag FROM hadith_flags WHERE hadith_key = ?", (key,))
                     if f[0] in FLAG_TEXT]:
            out["report_flags"] = flags
        if verdicts := self.conn.execute(
                "SELECT v.verdict, v.text, r.title FROM hadith_verdicts v JOIN hadith_reports r ON r.id = v.report_id"
                " WHERE v.hadith_key = ?", (key,)).fetchall():
            out["verdicts"] = [{"book": v["title"], "kind": v["verdict"], "words": v["text"]} for v in verdicts]
        return out

    def _hadith_citations(self, key: str) -> list[dict]:
        """Künyeler: kaynağın ve nurpedia'nın, kitap başına bir kez; `number` bâb ya da baskı numarası olabilir."""
        seen, out = set(), []
        for row in self.conn.execute(
                "SELECT c.raw, c.qualifier, c.origin, b.title, b.kind FROM hadith_citations c LEFT JOIN hadith_books b ON b.id = c.book"
                " WHERE c.hadith_key = ? ORDER BY c.origin = 'nurpedia', c.id", (key,)):
            if (mark := (row["title"] or row["raw"], row["raw"])) in seen or len(out) >= MAX_CITATIONS:
                continue
            seen.add(mark)
            out.append({k: v for k, v in {"book": row["title"], "kind": row["kind"], "citation": row["raw"],
                                          "qualifier": row["qualifier"], "from": row["origin"]}.items() if v})
        return out

    def hadith(self, report_id: str) -> dict:
        """Bir rivayetin metni, kitabı, âlimlerin dereceleri ve kaynağı."""
        row = self.conn.execute("SELECT * FROM hadith_reports WHERE id = ?", (report_id,)).fetchone()
        if row is None:
            if report_id.startswith("sanadset:"):
                raise LibraryError(f"No report with id {report_id!r}: reports now come only from the books of the "
                                   "library (with their editions), Sanadset ids are no longer used. Call find_hadith "
                                   "again with the Arabic words and use the ids it returns.")
            raise LibraryError(f"No report with id {report_id!r}; use the ids find_hadith returns.")
        record = self._with_parallels(_report_summary(row))
        places, ottoman = self._report_places(report_id)
        only_ottoman = bool(places) and all(osmanlica.is_ottoman(p["id"]) for p in places)
        from risale_mcp.hadis_library import collector          # B19.2: kitap sahibinin sözü ayrı
        text, note = collector(report_id.split(":", 1)[0], row["text"])
        return record | {"text": text, **({"collector_note": note} if note else {}), "source": ATTRIBUTION[row["source"]],
                         **({"linked_in_works": places} if places else {}),
                         **({"ottoman_repeats": ottoman} if ottoman else {}),
                         "note": HADITH_NOTE + (" " + PARALLELS_NOTE if "parallels" in record else "")
                         + (" ottoman_repeats: the same sentences again in the Ottoman-script volumes; they are not "
                            "further places in the works." if ottoman else "")
                         + (" linked_in_works are only in the Ottoman-script volumes: the same passage in the Turkish "
                            "volumes is not linked to this report." if only_ottoman else "")}

    def _report_places(self, report_id: str, limit: int = MAX_CITATIONS) -> tuple[list[dict], int]:
        """Ters yön: rivayete bağlı Risale cümleleri, bağ tablosundan (`links`). Model okumalarının adayları
        (yerel `reading_lead`) girmez, onlar `find_hadith`'in `model_readings`'indedir. Osmanlıca ciltler yer
        sayılmaz, kaç tekrar olduğu ikinci değerdir (B16 Tur 16, K15.4)."""
        from risale_mcp.links_hadis import target
        rows = self.conn.execute(
            "SELECT l.source, l.method, l.relation, s.ref, s.incipit, s.text FROM links l JOIN sentences s ON s.id = l.source"
            " WHERE l.target = ? AND l.file != 'hadis/reading_lead.jsonl' ORDER BY l.strength = 'weak', s.seq",
            (target(report_id),)).fetchall()
        out: dict[str, dict] = {}
        # B16 Tur 16 (K15.4): Osmanlıca cilt Türkçenin tekrarı, yer değil; yalnız Osmanlıca cümleden bağlıysa yerin kendisi
        kept, ottoman, _ = osmanlica.split(dict.fromkeys(r["source"] for r in rows))
        kept = set(kept)
        for r in rows:
            if r["source"] not in kept:
                continue
            out.setdefault(r["source"], {"id": r["source"], "cite_as": hit_cite(r["ref"], r["incipit"], r["text"]),
                                         "method": r["method"], "relation": r["relation"]})
        return list(out.values())[:limit], ottoman

    def text_links(self, text_id: str, limit: int = 100) -> dict:
        """Metinden metne bağlar, iki yönde (T4; araca T6'da bağlanır): verilen cümleye, aralığa ya da bölüme (alt
        bölümleriyle) dokunan bağlar. Her bağda öbür uç: kimliği, atfı (bu veritabanındaysa veriden, değilse bağın
        kayıtlı atfından), bu sunucuda olup olmadığı; tür, ilişki, yöntem, güç, kanıt ve denetim kararları."""
        from risale_mcp.links import TEXT_NAMESPACES, cite_as, local_id, resolve, text_endpoint
        here = resolve(self.conn, text_id)
        if here is None:
            raise LibraryError(f"No sentence, range or section {text_id!r}.")
        node, ns = here["node"], here["namespace"]

        def seqs(end: dict) -> tuple[int, int] | None:
            """Ucun cümle sırası aralığı; bölüm ucu için None."""
            if end["kind"] == "section":
                return None
            first, _, last = end["id"].partition("..")
            a = self.conn.execute("SELECT seq FROM sentences WHERE id = ?", (first,)).fetchone()[0]
            if last:
                last = last if "/" in last else f"{first.rsplit('/', 1)[0]}/{last}"
                return a, self.conn.execute("SELECT seq FROM sentences WHERE id = ?", (last,)).fetchone()[0]
            return a, a

        span = seqs(here)

        def touches(value: str, scope: str | None) -> bool:
            end = resolve(self.conn, value, scope)
            if end is None:
                return False
            if span is None:                                   # bölüm: kendisi ve altındaki her şey
                return end["id"] == text_id or end["id"].startswith(text_id + "/")
            other = seqs(end)
            return other is not None and other[0] <= span[1] and span[0] <= other[1]

        text_targets = " OR ".join("target LIKE ?" for _ in TEXT_NAMESPACES)     # ad alanları koleksiyonlardan (H4)
        rows = self.conn.execute(
            f"SELECT * FROM links WHERE ({text_targets}) AND (source = ? OR source LIKE ? OR target = ? OR target LIKE ?)",
            (*(f"{n}:%" for n in TEXT_NAMESPACES), node, node + "/%", f"{ns}:{node}", f"{ns}:{node}/%")).fetchall()
        out = []
        for r in rows:
            if not text_endpoint(r["target"]):
                continue
            outgoing = touches(r["source"], r["scope"])
            incoming = touches(r["target"], None)
            if not (outgoing or incoming):
                continue
            other, other_scope, stored = ((r["target"], None, r["target_display"]) if outgoing
                                          else (r["source"], r["scope"], r["display"]))
            shown = cite_as(self.conn, other, other_scope)
            item = {"direction": "out" if outgoing else "in", "other": local_id(other),
                    "cite_as": shown or stored, "available": shown is not None,
                    "type": r["type"], "relation": r["relation"], "method": r["method"], "strength": r["strength"]}
            if r["evidence"]:
                item["evidence"] = json.loads(r["evidence"])
            if reviews := self._reviews(r["source"], r["target"], r["type"], r["part"] or ""):
                item.update(reviews)
            out.append(item)
        out.sort(key=lambda x: (x["strength"] == "weak", x["direction"], x["other"]))
        return {"text": text_id, "total": len(out), "links": out[:limit]}

    def _sura_number(self, sura: str) -> int:
        sura = str(sura).strip()
        if sura.isdigit():
            number = int(sura)
            if not 1 <= number <= 114:
                raise LibraryError("Sura numbers run from 1 to 114.")
            return number
        row = self.conn.execute("SELECT number FROM sura_names WHERE key = ?", ("".join(search_words(sura)),)).fetchone()
        if row is None:
            raise LibraryError(f"Unknown sura name {sura!r}; give its number (e.g. 2 for Bakara).")
        return row[0]
