"""S13.11: aramanın az ve sıfır sonuçtaki ipuçları (genel veritabanıyla)."""

import pytest

from risale_mcp.profiles import GENEL

pytestmark = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")


@pytest.fixture(scope="module")
def library():
    from risale_mcp.library import Library
    return Library(GENEL.db, GENEL.vectors)


def test_few_hits_report_word_starts(library):
    # "tezekkür" yalnız tam kelime: 2; "tezekkürde" gibi ekli biçimlerle daha çok (model "iki yerde geçer" diyordu)
    result = library.search("tezekkür")
    assert result["total"] == 2
    assert result["word_starts"]["total"] > 2 and "*" in result["word_starts"]["note"]
    assert "word_starts" not in library.search("tefekkür")                  # çok sonuçta yok
    assert "word_starts" not in library.search("tezekkür*")                 # zaten kelime başı


def test_b16_work_filter_retries_word_starts_in_that_work(library):
    # B16 Tur 20 (HS101): "altı hastalık" başka eserde tam kelimeyle geçiyor; Hutbe-i Şâmiye'de "altı tane
    # hastalıktır". Karar bütün külliyatın sayısıyla verildiği için eserde kelime başı denenmiyordu (0, Arapça ipucu).
    result = library.search("altı hastalık", work="hutbe-i-samiye")
    assert result["total"] >= 1 and result.get("expanded") and "hint" not in result
    assert any(r["id"] == "hutbe-i-samiye/arabi-hutbe-i-samiye-eserinin-tercumesi/c014" for r in result["results"])
    assert "expanded" not in library.search("altı hastalık")                 # külliyatta tam kelimeyle var


def test_b16_compilation_search_reaches_its_mapped_text(library):
    # B16 Tur 21 (AM110): Asâ-yı Mûsâ'nın paragrafları çoğunlukla ana cilde eşli, cümleleri orada (Meyve Risalesi);
    # eser verilen arama yalnız mecmuanın kendi 50 cümlesine bakıyordu: "namaz*" 0 ve Arapça ipucu.
    result = library.search("namaz*", work="asa-yi-musa", limit=50)
    assert result["total"] >= 10 and "hint" not in result and result["by_work"] == {"asa-yi-musa": result["total"]}
    ids = [r["id"] for r in result["results"]]
    assert any(i.startswith("sualar/11/") for i in ids) and result["in_main_volumes"]
    assert not any(i.startswith("sozler/") for i in ids)                    # mecmuada olmayan yer gelmez
    plain = library.search("namaz*", work="sualar")
    assert "in_main_volumes" not in plain and all(r["id"].startswith("sualar/") for r in plain["results"])
    own = library.search("Asâ-yı Mûsâ", work="asa-yi-musa", limit=50)     # mecmuanın kendi metni de kalır
    assert own["total"] >= 1


def test_latin_arabic_gets_hint(library):
    result = library.search("lealleküm tetefekkerûn")
    assert result["total"] == 0 and "Arabic letters" in result["hint"]
    # B16 Tur 22 (DH115): türetilmiş Türkçe kelime ("mürtecilik") metinde yok, kökü var: ipucu kısa kökü söyler
    result = library.search("mürtecilik")
    assert result["total"] == 0 and "mürteci*" in result["hint"] and library.search("mürteci*")["total"] > 0
    assert "hint" not in library.search("لعلكم تتفكرون")


def test_b16_quoted_section_title_gets_title_hint(library):
    # B16 Tur 16 (MH81): '"İkinci Mektub" hediye' hiçbir cümlede yok, tırnaklı söz bir başlık; Arapça ipucu yanıltıyordu
    result = library.search('"İkinci Mektub" hediye')
    assert result["total"] == 0 and "section title" in result["hint"]
    assert {"id": "mektubat/2", "ref": "Mektubat › İkinci Mektûb"} in result["matching_sections"]
    assert "Arabic letters" in library.search('"lealleküm tetefekkerûn"')["hint"]   # başlık değilse eski ipucu
