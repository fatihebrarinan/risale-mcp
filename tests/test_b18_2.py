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
    assert [c["id"] for c in five["also_treated"]] == ["razi/1/7/p2103..p2171", "razi/1/7/p2172..p2189"]
    assert "also_treated_note" in five
    assert [c["id"] for c in razi(6)["also_treated"]] == ["razi/1/7/p2190..p2219"]
    assert "also_treated" not in razi(7)                    # 1:7'nin fasılları kendi biriminde
    assert not any("also_treated" in e for e in lib.find_ayah("20", 25)["classical_works"])


# ---------------------------------------------------------------- B18.2 (A): parça bölücüsü


def _parts(text, parts=True):
    from risale_mcp.sentences import split
    return [text[s:e] for s, e in split(text, parts=parts)]


def test_parca_ayrac_icinde_bitmez():
    """K15.1: Mâtürîdî âyeti ayraçla alıntılar; eşli ayracın içindeki nokta parçayı bölmez."""
    text = "ثم في ظاهر قوله: (والعصر. إن الإنسان لفي خسر. إلا الذين آمنوا. . .) الآية ما يوجب كذا. ثم قال كذا."
    assert len(_parts(text)) == 2
    assert len(_parts(text, parts=False)) > 2                 # Risale'nin cümle kuralı değişmedi


def test_parca_ayet_numarasi_ve_esi_olmayan_ayrac():
    """Âyet numarası "(42)" çift sayılmaz; eşi olmayan açılış (alıntı numarayla biter) bölmeyi durdurmaz."""
    text = "قوله: (إن عبادي ليس لك عليهم سلطان (42) يحتمل قوله كذا. ثم قال كذا."
    assert len(_parts(text)) == 2


def test_parca_tirnak_ve_kayip_isaret():
    """K24.1: «…» içindeki rivayet bölünmez. K23.1: Celâleyn'in kayıp işareti " ? " parça bitirmez."""
    assert len(_parts("«كان يقرأ ببسم الله الرحمن الرحيم. الحمد لله رب العالمين» فاختلاف هذه الآثار كذا.")) == 1
    assert len(_parts("فشكوا في أن محمدا ? قاله من عند نفسه.")) == 1
    assert len(_parts("فشكوا في أن محمدا ? قاله من عند نفسه.", parts=False)) == 2


def test_parca_uzun_ayrac_sayilmaz():
    """Kurtubî'nin ters ayracı: 500 karakterden uzun çift bölmeyi durdurmaz."""
    text = "قال: (من وعده الله ثوابا (. " + "والعرب تذم بالمخالفة. " * 30 + "فله أجران) وذكر الحديث."
    assert len(_parts(text)) > 20


# ---------------------------------------------------------------- B18.2 (B): başlık ağacı


def test_fihrist_satiri_baslik_ve_alt_baslik():
    """K23.2: Sirâcü'n-Nûr'un fihristinde bitişik yazılmış başlık ile alt başlık ayrılır."""
    from risale_mcp.books.risaleoku_app import read_toc
    entries = read_toc("Siracü'n-Nur|1\n\tOn İkinci ŞuâDenizli müdafaanamesi|162\n\tBeşinci Şuâ|170\n")
    assert (entries[0].title, entries[0].subtitle, entries[0].page) == ("On İkinci Şuâ", "Denizli müdafaanamesi", 162)
    assert (entries[1].title, entries[1].subtitle) == ("Beşinci Şuâ", "")


def _stored(path):
    import json
    from risale_mcp.paths import ROOT
    f = ROOT / "data" / "library" / path
    if not f.exists():
        pytest.skip(f"{path} yok")
    return json.loads(f.read_text(encoding="utf-8"))


def test_gonderme_dugum_acmaz():
    """K25.2: "Yirmisekizinci Söz’ün …", "“Onbirinci Söz”de …", "Beşinci Şuâ, – …" düğüm değil; eski kimlik takma ad."""
    sozler, kastamonu = _stored("risale/kulliyat/sozler.json"), _stored("risale/kulliyat/kastamonu-lahikasi.json")
    ids = {n["id"] for n in sozler["outline"]} | {n["id"] for n in kastamonu["outline"]}
    gone = ["sozler/30/maksad-02/nokta-03/soz-28", "sozler/33/pencere-31/soz-11",
            "kastamonu-lahikasi/1-105-mektuplar/85/sua-05"]
    assert not ids & set(gone)
    aliases = {a["old"]: a["new"] for a in sozler.get("aliases", []) + kastamonu.get("aliases", [])}
    assert aliases.get(gone[0]) == "sozler/30/maksad-02/nokta-03"
    assert aliases.get(gone[2]) == "kastamonu-lahikasi/1-105-mektuplar/85"
    assert "sozler/fihrist/soz-24/dal-03" in ids                  # "Üçüncü Dal, …" etikettir


def test_siracun_nur_on_ikinci_sua():
    """K23.2: başlık "On İkinci Şuâ", alt başlık ayrı; eski bölümlerin hepsi (cümlesi olmayanlar da) takma ad."""
    book = _stored("risale/kulliyat/siracun-nur.json")
    node = next(n for n in book["outline"] if n["id"] == "siracun-nur/sua-12")
    assert (node["title"], node["subtitle"]) == ("On İkinci Şuâ", "Denizli müdafaanamesi")
    aliases = {a["old"]: a["new"] for a in book.get("aliases", [])}
    old = "siracun-nur/on-ikinci-suadenizli-mudafaanamesi"
    assert aliases[old] == "siracun-nur/sua-12"
    assert aliases[f"{old}/sual-02"] == "siracun-nur/sua-12/sual-02"        # yalnız ana cilde eşlenmiş paragraflar


def test_mevahib_kisimlari_kardes():
    """K14.3: Mevâhib'in üç "kısmı" kardeş; eski kimlikler takma ad."""
    book = _stored("klasik/mevahib.json")
    parent = {n["id"]: n.get("parent_id") for n in book["outline"]}
    assert parent["mevahib/5/1/11"] == parent["mevahib/5/1/12"] == "mevahib/5/1"
    assert {a["old"]: a["new"] for a in book.get("aliases", [])}.get("mevahib/5/1/10/2") == "mevahib/5/1/12"


def test_mecmua_kopuk_kisa_paragraf():
    """K27.1 (B18.2, D): bölümü bir ana cilde giden mecmuada tek başına başka esere düşen kısa paragraf: ana ciltte
    komşuların yanında varsa oraya taşınır, kalıp sözse (birden çok yerde) çözülür, tek yerdeyse bağı kalır; ana
    ciltte bölüm başlığı olan söz bağlanmaz."""
    from risale_mcp.books.mecmua import CanonicalIndex, _odd_short

    long = [f"uzun paragraf {n} bir iki üç dört beş altı yedi sekiz dokuz on onbir oniki" for n in range(1, 6)]
    para = lambda pid, text: {"id": pid, "node_id": pid.rpartition("/")[0], "text": text}   # noqa: E731
    index = CanonicalIndex()
    index.add("a", {"paragraphs": [para("a/1/p001", long[0]), para("a/1/p002", "Bismillahirrahmanirrahim ve bihi"),
                                   para("a/1/p003", long[1]), para("a/1/p004", long[2]),
                                   para("a/1/gayr-i-muslimlerle-nasil-musavi-olacagiz/p001", long[3]),
                                   para("a/1/p005", long[4])]})
    index.add("b", {"paragraphs": [para("b/1/p001", "Bismillahirrahmanirrahim ve bihi"),
                                   para("b/1/p002", "Yalnız burada geçen kısa söz")]})
    index.add("c", {"paragraphs": [para("c/1/p001", "Ortak kalıp söz burada")]})
    index.add("d", {"paragraphs": [para("d/1/p001", "Ortak kalıp söz burada"),
                                   para("d/1/p002", "S- Gayr-ı müslimlerle nasıl müsâvî olacağız?")]})
    at = {pid: i for i, (_, pid, _) in enumerate(index.paragraphs)}
    rows = [("m/1", long[0], "a/1/p001"), ("m/1", "Bismillahirrahmanirrahim ve bihi", "b/1/p001"),
            ("m/1", long[1], "a/1/p003"), ("m/1", long[2], "a/1/p004"),
            ("m/2", long[1], "a/1/p003"), ("m/2", long[2], "a/1/p004"),
            ("m/2", "Yalnız burada geçen kısa söz", "b/1/p002"), ("m/2", long[4], "a/1/p005"),
            ("m/3", long[1], "a/1/p003"), ("m/3", "Ortak kalıp söz burada", "c/1/p001"),
            ("m/3", long[2], "a/1/p004"), ("m/3", long[4], "a/1/p005"),
            ("m/4", long[2], "a/1/p004"), ("m/4", "S- Gayr-ı müslimlerle nasıl müsâvî olacağız?", "d/1/p002"),
            ("m/4", long[3], "a/1/gayr-i-muslimlerle-nasil-musavi-olacagiz/p001"), ("m/4", long[4], "a/1/p005")]
    mains = [{"id": f"{node}/p{k:03d}", "node_id": node, "text": text} for k, (node, text, _) in enumerate(rows)]
    found = [[at[src]] for *_, src in rows]
    moved, dropped = _odd_short(mains, found, index)
    assert moved == ["m/1/p001"] and found[1] == [at["a/1/p002"]]
    assert found[6] == [at["b/1/p002"]]                                  # tek yerde geçiyor: bağı kalır
    assert dropped == ["m/3/p009", "m/4/p013"] and found[9] == found[13] == []


def test_elmalili_esit_adaylar():
    """K29.1 (B18.2, D): aynı söz birden çok âyette geçince birimden ve şerhin işlediği âyetten seçilir, seçilemezse
    adres verilmez; kelime-i tevhid ancak âyet olarak geçtiği sûrede adreslenir."""
    from risale_mcp.books.elmalili import QuranFinder
    from risale_mcp.quran import Quran

    try:
        finder = QuranFinder(Quran.load())
    except FileNotFoundError:
        pytest.skip("Kur'ân verisi yok")
    assert finder.find("االهااالله", 2, None, ({255}, set()), set(range(253, 257))) is None
    assert finder.find("االهااالله", 47, None, ({19}, set()), {19}) == (47, 19, 19)
    assert finder.find("مما لا يعلمون", 36, None, (set(), set()), set(range(33, 51))) == (36, 36, 36)
    assert finder.find("اياهتدعون", 6, None, ({41}, {40, 41}), set(range(40, 46))) == (6, 41, 41)
    assert finder.find("اياهتدعون", 6, None, (set(), set()), set()) is None


def test_klasik_fikih_bab_metni_basliktan_once():
    """B20 K2.1: bâbın sayfa üstündeki metni Şâmile'nin başlığından önce gelir; önceki bölümün metninin sonundaki
    "فصل …" satırı ve ardındakiler yeni bölüme geçer. Başlığın kelimelerini taşımayan satır kalır."""
    from types import SimpleNamespace as NS

    from risale_mcp.books import klasik_fikih as F

    b = F._Book.__new__(F._Book)
    b.plan, b.report = NS(layer=True), F.Report()
    line = lambda t: ("line", NS(text=t))   # noqa: E731
    b.section = F._Section(node=None, matn=[line("وكذا لو استخلفه"), line("فصل في أحكام صلاة السفر (سن) سنة مؤكدة"),
                                             line("(لمسافر) رجل أو امرأة")])
    moved = b._carry("فصل في أحكام صلاة السفر")
    assert [p.text for _, p in moved] == ["فصل في أحكام صلاة السفر (سن) سنة مؤكدة", "(لمسافر) رجل أو امرأة"]
    assert [p.text for _, p in b.section.matn] == ["وكذا لو استخلفه"] and b.report.carried == 1
    b.section = F._Section(node=None, matn=[line("فصل في البئر (إذا وقعت نجاسة)")])
    assert b._carry("باب التيمم") == [] and len(b.section.matn) == 1


def test_desuki_yolcu_namazi_kendi_babinda():
    """K2.1 gerçek veride: Desûkî'de yolcu namazının metni kendi bölümünde başlar."""
    book = _stored("klasik/hasiyetud-desuki.json")
    first = next(p for p in book["paragraphs"] if p["node_id"] == "hasiyetud-desuki/4/14/metin")
    assert first["text"].startswith("فصل في أحكام صلاة السفر")
    last = [p for p in book["paragraphs"] if p["node_id"] == "hasiyetud-desuki/4/13/1/metin"][-1]
    assert "صلاة السفر" not in last["text"]


def test_kimlik_esleme_yer_degistiren_metin_satiri():
    """B20 K2.1: bâbın metni sonraki bölüme geçince eski bölümün kısa şerhi onun önüne düşer; eşleme şerhi
    yaklaşık bırakmaz, taşınan satırı yeni yerine bağlar."""
    from risale_mcp import kimlik_esleme

    book = lambda pairs: {"sentences": [{"id": i, "text": t} for i, t in pairs]}   # noqa: E731
    old = book([("w/4/metin/p001", "فصل في البئر إذا وقعت نجاسة"), ("w/4/serh/p001", "مطلب في التداوي بالمحرم"),
                ("w/4/serh/p002", "وفي الخانية في معنى قوله"), ("w/5/metin/p001", "وينزح كل مائها")])
    new = book([("w/4/p001", "مطلب في التداوي بالمحرم"), ("w/4/p002", "وفي الخانية في معنى قوله"),
                ("w/5/metin/p001", "فصل في البئر إذا وقعت نجاسة"), ("w/5/metin/p002", "وينزح كل مائها")])
    mapping, stat = kimlik_esleme.build_map(old, new)
    assert mapping == {"w/4/metin/p001": "w/5/metin/p001", "w/4/serh/p001": "w/4/p001",
                       "w/4/serh/p002": "w/4/p002", "w/5/metin/p001": "w/5/metin/p002"}
    assert stat["yaklasik"] == 0
