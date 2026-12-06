"""B18.4 (Tur 3, C7): ciltlerin Fihrist cümleleri asıl bölümü gösterir (`index_of`); genel veritabanıyla."""

import pytest

from risale_mcp.profiles import GENEL

pytestmark = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")

LINE = "lemalar/fihrist/lema-17/nota-02/c001"        # AH19: eklenti bu özet satırını Nota'nın sözü diye alıntıladı


@pytest.fixture(scope="module")
def library():
    from risale_mcp.library import Library
    return Library(GENEL.db, GENEL.vectors)


@pytest.mark.parametrize("node, target", [
    ("lemalar/fihrist/lema-17/nota-02", "lemalar/17/nota-02"),                     # düz eşleme
    ("lemalar/fihrist/yirmidokuzuncu-lema-i-arabiye/bab-02/nokta-03", "lemalar/29/bab-02/nokta-03"),   # sıra sayısı
    ("mesnevi-i-nuriye/fihrist/1-lemalar", "mesnevi-i-nuriye/lemalar"),           # baştaki numara
    ("lemalar/fihrist/munacat/fikra-02", "lemalar/munacat/fikra-02"),              # adla
    ("sozler/fihrist/lemeat", "lemeat"),                                           # cildin sonundaki ayrı eser
    ("sozler/fihrist/anglikan-kilisesine-cevab", "lemeat/anglikan-kilisesine-cevab"),
    ("mektubat/fihrist/mektub-11/misal-01", "mektubat/11"),                        # bulunmazsa üst bölüm
])
def test_index_target(library, node, target):
    assert library._index_target(node) == target


def test_index_target_unknown_root_is_none(library):
    # benzer başlıklı başka mektuplar var, birebir karşılığı yok: tahmin edilmez
    assert library._index_target("mektubat/fihrist/medine-i-munevverede-bulunan-muhim-bir") is None
    assert library._index_of("lemalar/17/nota-02/c001") == {}


def test_tools_mark_index_lines(library):
    from risale_mcp.citations import CitationChecker
    target = {"id": "lemalar/17/nota-02", "ref": "Lem'alar › Onyedinci Lem'a › İkinci Nota"}
    hits = library.search("düstur tevâzu tekebbür")
    assert any(h.get("index_of") == target for h in hits["results"] if h["id"] == LINE) and "index_note" in hits
    passage = library.passage(LINE)
    assert passage["index_of"] == target and "Fihrist" in passage["note"]
    assert library.read_section("lemalar/fihrist/lema-17")["index_of"]["id"] == "lemalar/17"
    assert "index_note" in library.read_section("lemalar/fihrist")
    assert library.find_sentence("İkinci Nota: Bir düstur", "lemalar/fihrist")["matches"][0]["index_of"] == target
    source = CitationChecker(library).sources([{"id": LINE}])["sources"][0]
    assert source["status"] == "ok" and source["index_of"] == target           # atıf durmaz, not düşer
    assert "index_of" not in library.passage("lemalar/17/nota-02/c001")
