"""S15.1: hadis çalışmasının dosyası: asıl kaynak hadis kitapları, Risale yalnız o hadisi anıyorsa, sayfanın eki."""

import asyncio

import pytest

from risale_mcp import hadis_dosyasi, kipler
from risale_mcp.profiles import GENEL, PROFILES

needs_dbs = pytest.mark.skipif(not (GENEL.db.exists() and PROFILES["hadis"].db.exists()),
                               reason="genel ya da hadis veritabanı yok")


def test_hadith_mode_opens_hadith_library_and_has_its_tool():
    kip = kipler.get("hadis")
    assert kip.libraries == ("hadis",) and kip.tools == ("hadith_file",) and kip.post == ("hadith_places",)
    assert "hadith_file" in kipler.LOCAL_TOOLS and not kip.risale_only and not kip.risale_scope
    assert "do not mention the Risale" in kip.instructions
    assert "hadis" in [k["id"] for k in kipler.public(general=True)]


def test_arabic_of():
    assert hadis_dosyasi.arabic_of("Ölmeden önce ölünüz") == ""
    assert hadis_dosyasi.arabic_of("Ölmeden önce ölünüz", "موتوا قبل ان تموتوا") == "موتوا قبل ان تموتوا"
    assert hadis_dosyasi.arabic_of("“موتوا قبل ان تموتوا” hadis mi?") == "موتوا قبل ان تموتوا"


def test_meaning_only_reports_do_not_bring_the_risale():
    reports = [{"id": "musned/1", "why": ["meaning 0.5"], "in_risale": [{"id": "sozler/1/c001", "cite_as": "x"}]},
               {"id": "bukhari/1", "why": ["words"], "in_risale": [{"id": "sozler/2/c001", "cite_as": "y"},
                                                                  {"id": "sozler-osmanlica/2/c001", "cite_as": "z"}]}]

    class NoLibrary:
        def find_hadith(self, *a, **k):
            raise AssertionError("Arapça yokken Risale'de aranmaz")
    out = hadis_dosyasi.risale_part(NoLibrary(), "", reports)
    assert [p["id"] for p in out["linked"]] == ["sozler/2/c001"]
    assert hadis_dosyasi.risale_part(NoLibrary(), "", reports[:1]) == {}


def test_places_only_in_the_ottoman_volumes_are_kept():
    """B16 Tur 17: rivayet ya da parça Risale'de yalnız Osmanlıca ciltteyse yerleri atılmaz (tekrarı olduğu Türkçe yer yok)."""
    reports = [{"id": "tirmidhi/2670", "why": ["words"], "in_risale": [{"id": "sozler-osmanlica/2/c001", "cite_as": "z"}]}]

    class Lib:
        def find_hadith(self, *a, **k):
            return {"parts": [{"hadith_support": "found", "cited_in": [],
                               "places": [{"id": "mektubat-osmanlica/019/c914", "ref": "r"}]}]}
    out = hadis_dosyasi.risale_part(Lib(), "الدال على الخير كفاعله", reports)
    assert [p["id"] for p in out["linked"]] == ["sozler-osmanlica/2/c001"]
    assert [p["id"] for p in out["quoted"][0]["places"]] == ["mektubat-osmanlica/019/c914"]


def test_k21_1_entry_books_keep_only_places_of_this_saying():
    """K21.1 (a): Keşf ve Feyz maddesine bağlı yer aranan sözü taşımıyorsa alınmaz; şerhte anılan (`mentioned`) hiç."""
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE paragraphs (id, text); CREATE TABLE arabic (paragraph_id, sentence_id, span_start,"
                       " span_end, hadith_key);")
    for sid, text in (("lemalar/26/c071", "حب الدنيا رأس كل خطيئة"), ("sozler/10/c040", "الدنيا مزرعة الآخرة")):
        conn.execute("INSERT INTO paragraphs VALUES (?, ?)", (sid + "/p", text))
        conn.execute("INSERT INTO arabic VALUES (?, ?, 0, ?, 'k')", (sid + "/p", sid, len(text)))

    class Lib:
        def __init__(self):
            self.conn = conn

        def find_hadith(self, *a, **k):
            return {"parts": []}
    reports = [{"id": "kesfulhafa/1320", "why": ["words"], "in_risale": [
        {"id": "lemalar/26/c071", "cite_as": "a"}, {"id": "sozler/10/c040", "cite_as": "b"}]},
        {"id": "feyz/1", "why": ["words"], "in_risale": [{"id": "sozler/10/c040", "cite_as": "b", "relation": "mentioned"}]}]
    out = hadis_dosyasi.risale_part(Lib(), "الدنيا مزرعة الآخرة", reports)
    assert [(p["id"], p["reports"]) for p in out["linked"]] == [("sozler/10/c040", ["kesfulhafa/1320"])]


def test_k21_1_reader_asking_about_the_risale_gets_a_search_note():
    """K21.1 (b): okuyucu Risale'yi sorduysa yer yokken yasak değil arama notu (hafif talimatta da)."""
    assert "about_risale" in kipler.LOCAL_TOOLS["hadith_file"]["input_schema"]["properties"]
    assert "about_risale" in kipler.get("hadis").instructions
    assert "search the saying's words" in hadis_dosyasi.NOTE_RISALE_ASKED


def test_hadith_places_is_a_clickable_list_with_read_marks():
    import json
    page = {"reports": [{"id": "bukhari/1", "cite_as": "Buhârî, no. 1", "why": ["words"]},
                        {"id": "kesfulhafa/636", "cite_as": "Keşf 636", "why": ["meaning 0.61"], "book_note": True}],
            "risale": [{"id": "barla-lahikasi/kisim-02/53/c021", "ref": "Barla Lahikası › Elli Üç › “…”", "why": "linked"},
                       {"id": "barla-lahikasi/kisim-02/53/c030", "ref": "Barla Lahikası › Elli Üç › “…”", "why": "quoted"},
                       {"id": "munazarat/x/c004", "ref": "Münazarat › X › “…”", "why": "quoted"}]}
    text = hadis_dosyasi.hadith_places(page, [{"id": "hadis:bukhari/1"}], {"munazarat/x/c004"})
    assert text.startswith(":::yerler\n") and text.endswith("\n:::")
    data = json.loads(text.split("\n")[1])
    assert data["title"] == "Sözün geçtiği yerler: Hadis kitaplarında 2 rivayet · Risale-i Nur'da 2 yer"
    hadis, risale = data["lists"]
    assert (hadis["lib"], hadis["kind"], risale["kind"]) == ("hadis", "report", "passage")
    assert [(r["id"], r["read"]) for r in hadis["rows"]] == [("hadis:bukhari/1", True), ("hadis:kesfulhafa/636", False)]
    assert hadis["rows"][0]["why"] == ["sözün kelimeleriyle"]
    assert hadis["rows"][1]["why"] == ["anlamca yakın", hadis_dosyasi.BOOK_NOTE]
    assert [(r["ref"], r["read"], r["why"]) for r in risale["rows"]] == [
        ("Barla Lahikası › Elli Üç", False, ["rivayete bağlı"]), ("Münazarat › X", True, ["hadis olarak alıntılanıyor"])]
    assert hadis_dosyasi.hadith_places(None, [], set()) == ""
    assert hadis_dosyasi.hadith_places({"reports": [], "risale": []}, [], set()) == ""


@needs_dbs
def test_hadith_file_words_first_and_risale_only_when_tied():
    from risale_mcp.kutuphaneler import KUTUPHANELER, InProcess, Kutuphaneler
    from risale_mcp.library import Library
    library = Library(GENEL.db, GENEL.vectors)
    libs = Kutuphaneler({"hadis": InProcess(KUTUPHANELER["hadis"])})

    async def both():
        return (await hadis_dosyasi.hadith_file(library, libs, "Ameller niyetlere göredir", "إنما الأعمال بالنيات"),
                await hadis_dosyasi.hadith_file(library, libs, "x", "", "Buharî, Ezân: 148"))
    tied, cited = asyncio.run(both())
    reports = tied["hadith"]["reports"]
    assert "bukhari/1" in [r["id"] for r in reports] and reports[0]["why"] == ["words"]
    assert any("barla-lahikasi" in p["id"] for p in tied["risale"]["linked"])
    assert tied["_page"]["reports"] and tied["_page"]["risale"]
    assert cited["hadith"]["citations"][0]["found"]
    assert any("citation" in r["why"] for r in cited["hadith"]["reports"])
    # D17.2: Risale'de yer yokken bugünkü dosya bunu söyler, hafif talimatın dosyası Risale'yi hiç anmaz
    assert cited.get("risale") == hadis_dosyasi.NOTE_RISALE_NONE or isinstance(cited.get("risale"), dict)

    async def silent():
        return await hadis_dosyasi.hadith_file(library, libs, "Sabır acıdır, meyvesi tatlıdır", "",
                                               silent_none=True)
    quiet = asyncio.run(silent())
    assert "risale" not in quiet


def test_s15_2_other_library_lines():
    from risale_mcp import tarama_kutuphaneler as tk
    assert tk._verses("7", "28-30") == ["7:28", "7:29", "7:30"] and tk._verses("98", "1-8") == ["98:1"]
    assert tk._sura_name("40:14") == "Mü'min 40:14"
    assert tk._short_ref("İhyâ › كتاب › الباب › فضيلة الإخلاص") == "İhyâ › فضيلة الإخلاص"
    page = {"tefsir": {"rows": [{"units": ["tefsir:razi/40/14", "tefsir:taberi/40/10-14"], "ref": "Mü'min 40:14",
                                 "works": 2},
                                {"units": ["tefsir:razi/7/29-30"], "ref": "A'râf 7:29", "works": 1}]},
            "hadis": {"rows": [{"id": "hadis:tirmidhi/869", "ref": "Tirmizî 869"}]}}
    seen = {"tefsir:razi/7/29-30/c009"}
    lines = tk.other_library_lines(page, lambda u: any(c == u or c.startswith(u + "/") for c in seen))
    assert lines[0] == "- **Tefsirlerde:** Mü'min 40:14 (2 tefsir)" and "Tirmizî 869" in lines[1]
