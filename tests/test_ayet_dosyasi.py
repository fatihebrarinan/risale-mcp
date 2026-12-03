"""S13.17 (3): âyet çalışmasının dosyası: Risale önce, tefsirler kelimeyle ölçülen paylarına göre, sayfanın eki."""

import asyncio

import pytest

from risale_mcp import ayet_dosyasi, kipler
from risale_mcp.profiles import GENEL, PROFILES

needs_dbs = pytest.mark.skipif(not (GENEL.db.exists() and PROFILES["tefsir"].db.exists()),
                               reason="genel ya da tefsir veritabanı yok")


def test_verse_count():
    assert ayet_dosyasi._verse_count("Bakara Sûresi, 2:255") == 1
    assert ayet_dosyasi._verse_count("Bakara Sûresi, 2:252-257") == 6
    assert ayet_dosyasi._verse_count("") == 1


def test_verse_mode_opens_tafsir_and_has_its_tool():
    kip = kipler.get("ayet")
    assert kip.libraries == ("tefsir",) and kip.tools == ("verse_file",) and kip.post == ("verse_places",)
    assert "verse_file" in kipler.LOCAL_TOOLS and "read_first" in kip.instructions
    assert "Hadis" not in kip.libraries


def test_risale_part_leaves_out_ottoman_volumes():
    """B16 Tur 6 (AR35): Bakara 2:3'ün yerlerinin üçü Osmanlıca ciltlerdi (Türkçenin tekrarı); hadis dosyası gibi atılır."""
    class Lib:
        def find_ayah(self, sura, ayah, limit=50, offset=0):
            ids = ["isaratul-icaz/sure-i-bakara/3/iman-i-bilgayb/c001", "isaratul-icaz-osmanlica/003/c187",
                   "isaratul-icaz-osmanlica/003/c188", "sozler/2/c002"]
            return {"total": 4, "links": [], "results": [{"id": i, "ref": i.replace("/", " › ") + " › 1. cümle"}
                                                         for i in ids]}
    part = ayet_dosyasi.risale_part(Lib(), "2", 3)
    assert [p["section"] for p in part["_all_places"]] == ["isaratul-icaz/sure-i-bakara/3/iman-i-bilgayb", "sozler/2"]
    assert part["quoted_places"] == 2


def test_risale_part_keeps_a_verse_quoted_only_in_the_ottoman_volumes():
    """B16 Tur 17: 13 âyet Risale'de yalnız Osmanlıca ciltte bulunuyor (ör. Nûh 71:25); atılırsa âyet geçmiyor görünür."""
    class Lib:
        def find_ayah(self, sura, ayah, limit=50, offset=0):
            ids = ["sualar-osmanlica/004/c120", "sualar-osmanlica/004/c121"]
            return {"total": 2, "links": [], "results": [{"id": i, "ref": i.replace("/", " › ") + " › 1. cümle"}
                                                         for i in ids]}
    part = ayet_dosyasi.risale_part(Lib(), "71", 25)
    assert [p["section"] for p in part["_all_places"]] == ["sualar-osmanlica/004"]
    assert part["quoted_places"] == 1


def test_verse_places_is_a_clickable_list_with_read_marks():
    import json
    page = {"tefsir": [{"work": "razi", "unit": "razi/2/255", "author": "Râzî", "title": "Mefâtîh", "words": 4920},
                       {"work": "taberi", "unit": "taberi/2/255", "author": "Taberî", "title": "Câmi'", "words": 3175}],
            "risale": [{"section": "lemalar/30/nukte-05", "ref": "Lem'alar › Otuzuncu Lem'a", "sentences": 3,
                        "first": "lemalar/30/nukte-05/c002"},
                       {"section": "sozler/25", "ref": "Sözler › Yirmibeşinci Söz", "sentences": 2}]}
    text = ayet_dosyasi.verse_places(page, [{"id": "tefsir:razi/2/255/c003"}], {"sozler/25/sule-01"})
    data = json.loads(text.split("\n")[1])
    assert data["title"] == "Âyetin geçtiği yerler: Tefsirlerde 2 birim · Risale-i Nur'da 2 yer"
    tefsir, risale = data["lists"]
    assert [(r["id"], r["ref"], r["why"], r["read"]) for r in tefsir["rows"]] == [
        ("tefsir:razi/2/255", "Râzî, Mefâtîh", ["4.920 kelime"], True),
        ("tefsir:taberi/2/255", "Taberî, Câmi'", ["3.175 kelime"], False)]
    assert [(r["id"], r["read"]) for r in risale["rows"]] == [("lemalar/30/nukte-05/c002", False), ("sozler/25", True)]
    assert {tefsir["kind"], risale["kind"]} == {"passage"}
    assert ayet_dosyasi.verse_places(None, [], set()) == ""


@needs_dbs
def test_verse_file_ranks_by_words_per_verse():
    from risale_mcp.kutuphaneler import KUTUPHANELER, InProcess, Kutuphaneler
    from risale_mcp.library import Library
    library = Library(GENEL.db, GENEL.vectors)
    libs = Kutuphaneler({"tefsir": InProcess(KUTUPHANELER["tefsir"])})
    out = asyncio.run(ayet_dosyasi.verse_file(library, libs, "Bakara", 255, hadis_open=False))
    page = out.pop("_page")
    assert out["verse"]["ref"] == "Bakara Sûresi, 2:255" and "Diyanet Vakfı" in out["verse"]["translation_by"]
    assert out["risale"]["ties"][0]["strength"] == "strong"
    works = out["tefsir"]["works"]
    assert [w["work"] for w in works][:2] == ["taberi", "maturidi"]              # vefat sırasıyla
    shares = {w["unit"]: w["share"] for w in works if w.get("unit")}
    assert out["tefsir"]["read_first"] == sorted(shares, key=lambda u: -shares[u])[:4]
    nesefi = next(w for w in works if w["work"] == "nesefi")                     # 2:252-257: altı âyete bölünür
    assert nesefi["share"] == round(nesefi["words"] / 6)
    assert "closed" in out["hadis"] and page["tefsir"] and page["risale"]


@needs_dbs
def test_vakif_translation_with_its_attribution_is_not_flagged():
    """Tur 8: model meali künyesiyle bloğa koydu; künye sözden sayılınca "⚠" alıyordu."""
    from risale_mcp import sohbet
    from risale_mcp.citations import CitationChecker
    from risale_mcp.library import Library
    checker = CitationChecker(Library(GENEL.db, GENEL.vectors))
    text = '> "Biz onu (Kur\'an\'ı) Kadir gecesinde indirdik." (Türkiye Diyanet Vakfı meali, Kadr Sûresi, 97:1)'
    assert "⚠" not in sohbet.check(checker, text).markdown
