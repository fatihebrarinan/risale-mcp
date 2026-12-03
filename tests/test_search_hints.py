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


def test_latin_arabic_gets_hint(library):
    result = library.search("lealleküm tetefekkerûn")
    assert result["total"] == 0 and "Arabic letters" in result["hint"]
    assert "hint" not in library.search("لعلكم تتفكرون")


def test_b16_quoted_section_title_gets_title_hint(library):
    # B16 Tur 16 (MH81): '"İkinci Mektub" hediye' hiçbir cümlede yok, tırnaklı söz bir başlık; Arapça ipucu yanıltıyordu
    result = library.search('"İkinci Mektub" hediye')
    assert result["total"] == 0 and "section title" in result["hint"]
    assert {"id": "mektubat/2", "ref": "Mektubat › İkinci Mektûb"} in result["matching_sections"]
    assert "Arabic letters" in library.search('"lealleküm tetefekkerûn"')["hint"]   # başlık değilse eski ipucu
