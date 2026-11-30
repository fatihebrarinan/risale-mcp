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


def test_hadith_places_lists_only_what_was_not_read():
    page = {"reports": [{"id": "bukhari/1", "cite_as": "Buhârî, no. 1"}, {"id": "kesfulhafa/636", "cite_as": "Keşf 636"}],
            "risale": [{"id": "barla-lahikasi/kisim-02/53/c021", "ref": "Barla Lahikası › Elli Üç › “…”"},
                       {"id": "munazarat/x/c004", "ref": "Münazarat › X › “…”"}]}
    text = hadis_dosyasi.hadith_places(page, [{"id": "hadis:bukhari/1"}], {"munazarat/x/c004"})
    assert "Keşf 636" in text and "Buhârî" not in text
    assert "Barla Lahikası › Elli Üç" in text and "Münazarat" not in text
    assert hadis_dosyasi.hadith_places(None, [], set()) == ""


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
