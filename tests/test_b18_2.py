"""K6.1 (B18.2): Şerhu'l-Mevâkıf'ta baskının etiketi paragrafa yapışıksa ("المتن …", "… الشرح") katman paragraftadır;
kimlik ve metin değişmez."""
import pytest

from risale_mcp.books import klasik_serh
from risale_mcp.books.model import Book
from risale_mcp.library import Library
from risale_mcp.profiles import PROFILES

KLASIK = PROFILES["klasik"].db


def _book() -> Book:
    book = Book("x", "X", {})
    plain = book.add_node(book.root, "1", "المقصد الأول")
    m1 = book.add_node(book.root, "2", "المقصد الثاني")
    matn = book.add_node(m1, "m1", "المتن")
    texts = {plain.id: ["المتن في الرؤية", "والكلام في الصحة", "وفي الوقوع الشرح", "المقصد الأول في الرؤية"],
             matn.id: ["العلم الواحد", "والخارجي مما يناقش فيه الشرح", "المقصد الثاني العلم الواحد"]}
    for node_id, lines in texts.items():
        for i, text in enumerate(lines, 1):
            book.paragraphs.append({"id": f"{node_id}/p{i:03d}", "node_id": node_id, "kind": "paragraph", "text": text})
    return book


def test_yapisik_etiket_katmani():
    book, report = _book(), klasik_serh.Report()
    klasik_serh._glued_layers(book, report)
    layers = {p["id"]: p.get("layer") for p in book.paragraphs}
    matn = {"authority": "metin", "by": "Adudüddîn el-Îcî"}
    assert [layers[f"x/1/p00{i}"] for i in range(1, 5)] == [matn, matn, matn, None]   # "… الشرح" metnin son satırı
    assert [layers[f"x/2/m1/p00{i}"] for i in range(1, 4)] == [None, None, {"authority": "serh"}]
    assert (report.glued_matn, report.glued_serh) == (3, 1)


@pytest.mark.skipif(not KLASIK.exists(), reason="klasik veritabanı yok")
def test_araclar_paragraf_katmani():
    lib = Library(KLASIK)
    r = lib.passage("serhul-mevakif/5/5/1/p001")                     # "المتن في الرؤية" (KM44)
    assert r["author"] == "Adudüddîn el-Îcî" and r["layer"]["authority"] == "metin"
    assert r["work_author"] == "Seyyid Şerîf el-Cürcânî"
    assert "layer" not in lib.passage("serhul-mevakif/5/5/1/s1/p001")
    # metin bölümünde yapışık "الشرح"den sonrası şerhtir
    serh = lib.conn.execute("SELECT id FROM sentences WHERE paragraph_id = ? LIMIT 1",
                            ("serhul-mevakif/3/4/3/2/2/m1/p012",)).fetchone()[0]
    r = lib.passage(serh)
    assert "layer" not in r and r["author"] == "Seyyid Şerîf el-Cürcânî"
    r = lib.passage("serhul-mevakif/3/4/3/2/2/m1/p011..p012")
    assert "layer_note" in r and [s.get("layer", {}).get("authority") for s in r["sentences"]] == ["metin", None]
    hit = lib.search("المتن في الرؤية", work="serhul-mevakif", limit=1)["results"][0]
    assert hit["id"] == "serhul-mevakif/5/5/1/p001" and hit["author"] == "Adudüddîn el-Îcî"
    page = lib.read_section("serhul-mevakif/5/5/1", max_words=60)
    assert "paragraph_layer_note" in page
    assert next(i for i in page["items"] if "kind" in i)["layer"] == {"authority": "metin", "by": "Adudüddîn el-Îcî"}


@pytest.mark.skipif(not KLASIK.exists(), reason="klasik veritabanı yok")
def test_ayni_adli_eserler_kaynakcada_yazariyla():
    """K9.3 (a): İbn Hişâm'ın ve İbn Kesîr'in "es-Sîretü'n-Nebeviyye"si kaynakçada yazarıyla; denetim iki biçimi tanır."""
    from risale_mcp.citations import CitationChecker
    lib = Library(KLASIK)
    checker = CitationChecker(lib)
    hisam = lib.conn.execute("SELECT id FROM sentences WHERE work = 'ibn-hisam' LIMIT 1 OFFSET 500").fetchone()[0]
    lines = checker.sources([{"id": "sire-ibn-kesir/49/p633"}, {"id": hisam}])["bibliography"].splitlines()
    assert lines[0].startswith("[1] es-Sîretü'n-Nebeviyye (İbn Kesîr) › ")
    assert lines[1].startswith("[2] es-Sîretü'n-Nebeviyye (İbn Hişâm) › ")
    path = "ذكر فرح النجاشي بوقعة بدر رضي الله عنه › “قال: نعم.”"
    written, bare = checker.check(f"es-Sîretü'n-Nebeviyye (İbn Kesîr) › {path}\n\nes-Sîretü'n-Nebeviyye › {path}")
    assert written.status == "ok" and written.problem() is None
    assert bare.sentence == written.sentence and "(İbn Kesîr)" in bare.problem()
    assert "Şerhu'l-Mevâkıf › " in checker.sources([{"id": "serhul-mevakif/5/5/1/p001"}])["bibliography"]


TEFSIR = PROFILES["tefsir"].db


@pytest.mark.skipif(not TEFSIR.exists(), reason="tefsir veritabanı yok")
def test_razi_fatiha_fasillari():
    """K10.2 (b): Râzî'nin Fâtiha fasılları 1:7'nin biriminde; find_ayah âyetten fasla gösterir (kimlik değişmez)."""
    lib = Library(TEFSIR)

    def razi(ayah):
        return next(e for e in lib.find_ayah("1", ayah)["classical_works"] if e["work"] == "razi")

    five = razi(5)
    assert [u["section"] for u in five["units"]] == ["razi/1/5"]
    assert [c["id"] for c in five["also_treated"]] == ["razi/1/7/p2111..p2179", "razi/1/7/p2180..p2197"]
    assert "also_treated_note" in five
    assert [c["id"] for c in razi(6)["also_treated"]] == ["razi/1/7/p2198..p2227"]
    assert "also_treated" not in razi(7)                    # 1:7'nin fasılları kendi biriminde
    assert not any("also_treated" in e for e in lib.find_ayah("20", 25)["classical_works"])
