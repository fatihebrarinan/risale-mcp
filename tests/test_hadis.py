"""Hadis katmanı: eşleme, dayanak ve araçlar. Küçük derlem elle kurulur; ağa çıkılmaz."""

import json

import pytest

from risale_mcp import hadis
from risale_mcp.build_db import build
from risale_mcp.arabic_kinds import HADITH_BOOKS, _mukattaat
from risale_mcp.hadis import Corpus, Report, support
from risale_mcp.hadis_kunye import parse as parse_citation
from risale_mcp.library import Library, LibraryError
from risale_mcp.quran import skeleton


def report(id_, title, text, source="sanadset", grades=()):
    return Report(id_, title, "1", text, source, grades)


@pytest.fixture
def corpus():
    return Corpus([report("bukhari:1", "Sahîh-i Buhârî", "حدثنا مالك قال إنما الأعمال بالنيات وإنما لكل امرئ ما نوى", "hadith_api"),
                   report("sanadset:5", "مسند أحمد بن حنبل", "اطلبوا العلم ولو بالصين فإن طلب العلم فريضة"),
                   report("sanadset:9", "تذكرة الموضوعات للفتني", "إنما الأعمال بالنيات")])


def test_full_match_lists_every_report(corpus):
    assert corpus.match("إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى")[:2] == ("found", [0])
    assert corpus.match("إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ")[0] == "phrase_found"


def test_short_parts_are_not_searched(corpus):
    assert corpus.match("العلم") == ("short", [], 0)


def test_partial_needs_most_of_it_in_one_report(corpus):
    assert corpus.match("اطلبوا العلم ولو بالصين فإن طلب العلم فريضة على كل مسلم")[0] == "partly_found"
    assert corpus.match("قال رجل من اهل البادية كلاما طويلا لا يوجد في شيء")[0] == "none"


def test_a_match_must_keep_word_boundaries():
    corpus = Corpus([report("sanadset:1", "x", "انا معاشر الانبياء امرنا ان نكلم الناس على قدر عقولهم")])
    assert corpus.match("كلم الناس على قدر عقولهم")[0] == "partly_found"
    assert corpus.match("نكلم الناس على قدر عقولهم")[0] == "found"


def test_every_cut_of_an_elided_part_is_searched():
    corpus = Corpus([report("sanadset:1", "x", "اطلبوا العلم ولو بالصين ثم كلام اخر طويل فإن طلب العلم فريضة")])
    assert corpus.match("اطلبوا العلم ولو بالصين … فإن طلب العلم فريضة")[0] == "found"
    assert corpus.match("اطلبوا العلم ولو بالصين الخ")[0] == "phrase_found"     # dört kelime rivayeti ayırt etmez
    assert corpus.match("اطلبوا العلم ولو بالصين ثم الخ")[0] == "found"


def test_a_part_of_short_cuts_is_searched_whole():
    corpus = Corpus([report("sanadset:1", "x", "علم كثير ثم عمل قليل ثم صبر جميل")])
    assert corpus.match("علم كثير … عمل قليل")[0] == "none"
    assert corpus.match("علم كثير ثم عمل قليل")[0] != "short"


def test_locate_searches_only_the_cited_book():
    corpus = Corpus([Report("bukhari:1", "Sahîh-i Buhârî", "1", "قال المرء مع من احب", "hadith_api", (), 78),
                     Report("bukhari:2", "Sahîh-i Buhârî", "2", "قال كلام مع غيره", "hadith_api", (), 2),
                     Report("muslim:1", "Sahîh-i Müslim", "1", "المرء مع من احب", "hadith_api", (), 45)])
    cite = lambda raw: parse_citation(raw).citations
    level, found = corpus.locate("اَلْمَرْءُ مَعَ مَنْ اَحَبَّ", cite("Buhari, Edeb: 96"))
    assert level == "chapter" and found == [0]
    assert corpus.locate("اَلْمَرْءُ مَعَ مَنْ اَحَبَّ", cite("Buhari, Rikak: 1"))[0] == "book"
    assert corpus.locate("اَلْمَرْءُ مَعَ مَنْ اَحَبَّ", cite("Tirmizî, Zühd: 50")) == (None, [])
    assert corpus.locate("المرء مع", cite("Müsned, 1:2")) == (None, [])
    assert corpus.locate("رء مع من", cite("Buhari, Edeb: 96")) == (None, [])     # kelime sınırı


def test_a_book_level_hit_is_not_stored():
    corpus = Corpus([Report("bukhari:1", "Sahîh-i Buhârî", "1", "قال المرء مع من احب", "hadith_api", (), 78)])
    parsed = {"Buhari, Rikak: 1": parse_citation("Buhari, Rikak: 1").citations, "Buhari, Edeb: 96": parse_citation("Buhari, Edeb: 96").citations}
    assert set(hadis._located(corpus, "المرء مع من احب", "short", parsed)) == {"Buhari, Edeb: 96"}


def test_a_chapter_hit_lists_only_chapter_reports():
    corpus = Corpus([Report("bukhari:1", "Sahîh-i Buhârî", "1", "المرء مع من احب", "hadith_api", (), 78),
                     Report("bukhari:2", "Sahîh-i Buhârî", "2", "المرء مع من احب", "hadith_api", (), 2)])
    assert corpus.locate("المرء مع من احب", parse_citation("Buhari, Edeb: 96").citations) == ("chapter", [0])


def test_cited_books_are_chosen_first():
    corpus = Corpus([report(f"sanadset:{i}", f"k{i}", "x") for i in range(9)] + [report("sanadset:9", "aranan", "x")])
    assert corpus.select(set(range(10)), {"aranan"})[0] == 9


def test_a_location_belongs_to_its_citation():
    entry = {"match": "phrase_found", "cited": True, "located": {"Buhari, Edeb: 96": {"level": "chapter"}}}
    assert support(entry, "kaynak", True, "Buhari, Edeb: 96") == "located_chapter"
    assert support(entry, "kaynak", True, "Müslim, Birr: 1") == "cited"


def test_selection_prefers_different_books():
    corpus = Corpus([report(f"sanadset:{i}", "a", "x") for i in range(9)] + [report("sanadset:9", "b", "x")])
    chosen = corpus.select(set(range(10)))
    assert len(chosen) == hadis.MAX_REPORTS and 9 in chosen


def test_books_of_forged_reports_come_last():
    assert hadis.rank(report("sanadset:1", "تذكرة الموضوعات للفتني", "x")) > hadis.rank(report("sanadset:2", "مسند أحمد بن حنبل", "x"))
    assert hadis.rank(report("muslim:1", "Sahîh-i Müslim", "x", "hadith_api")) < hadis.rank(report("sanadset:2", "مسند أحمد بن حنبل", "x"))


@pytest.mark.parametrize("entry, source, expected", [
    ({"match": "found", "cited": False}, "kaynak", "found"),
    ({"match": "partly_found", "cited": True}, "meal", "partly_found"),
    ({"match": "none", "cited": True}, "kaynak", "cited"),
    ({"match": "short", "cited": False}, "kaynak", "marked"),
    ({"match": "phrase_found", "cited": False}, "kaynak", "phrase_found"),
    ({"match": "phrase_found", "cited": True}, "kaynak", "cited"),
    ({"match": "none", "cited": False}, "baglam", "unsupported"),
    (None, "kaynak", None),
])
def test_support(entry, source, expected):
    assert support(entry, source) == expected


def test_a_short_part_takes_only_its_own_citation():
    entry = {"match": "phrase_found", "cited": True}
    assert support(entry, "kaynak", True) == "cited" and support(entry, "kaynak", False) == "phrase_found"


def test_classifier_rules():
    assert _mukattaat("كٓهٰیٰعٓصٓ حٰمٓ عٓسٓقٓ") and not _mukattaat("اِنَّمَا الْاَعْمَالُ بِالنِّيَّاتِ")
    assert not HADITH_BOOKS.search("el-Gazâlî, İhyâu Ulûmi'd-Dîn: 3:36")
    assert HADITH_BOOKS.search("Buharî, Rikak: 1")


def test_nurpedia_keeps_only_lines_with_a_hadith_book(tmp_path):
    (tmp_path / "a.html").write_text('<div class="mw-parser-output"><p>لَا عَيْشَ اِلَّا عَيْشُ الْاٰخِرَةِ</p><p>Gerçek hayat. (Buharî, Rikak: 1)</p>'
                                     '<p>اِنَّ اللّٰهَ مَعَ الصَّابِر۪ينَ</p><p>Allah sabredenlerle. (Bakara Sûresi, 2:153)</p></div>', "utf-8")
    assert hadis.nurpedia_citations(tmp_path) == {skeleton("لَا عَيْشَ اِلَّا عَيْشُ الْاٰخِرَةِ"): {"Buharî, Rikak: 1"}}


@pytest.fixture(scope="module")
def library(tmp_path_factory):
    from conftest import ASA, SOZLER, _complete, mini_quran
    folder = tmp_path_factory.mktemp("hadis")
    books = tmp_path_factory.mktemp("books")
    hadith = "إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ"
    text = f"Şöyle buyurdu: {hadith} dedi."
    start = text.index(hadith)
    book = json.loads(json.dumps(SOZLER))
    book["paragraphs"].append({"id": "sozler/11/p009", "node_id": "sozler/11", "kind": "paragraph", "text": text,
                               "arabic": [{"start": start, "end": start + len(hadith), "kind": "hadis"}]})
    book["sentences"].append({"id": "sozler/11/c009", "node_id": "sozler/11", "paragraph_id": "sozler/11/p009", "n": 9})
    data = _complete(book, {"sozler/11/p009": [text]} | _sentences())
    (books / "sozler.json").write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    (books / "asa-yi-musa.json").write_text(json.dumps(_complete(ASA, _sentences()), ensure_ascii=False), "utf-8")
    key = skeleton(hadith)
    matches = folder / "matches.json"
    matches.write_text(json.dumps({"parts": {key: {"match": "found", "cited": False, "total": 3, "nurpedia": ["Buharî, Bed'ü'l-Vahy: 1"], "reports": ["abudawud:7", "bukhari:1", "sanadset:9"]}},
                                   "reports": {"abudawud:7": {"title": "Sünen-i Ebû Dâvûd", "number": "7", "text": "إنما", "source": "hadith_api", "grades": [["Al-Albani", "Sahih"]]},
                                               "bukhari:1": {"title": "Sahîh-i Buhârî", "number": "1", "text": "إنما", "source": "hadith_api", "grades": []},
                                               "sanadset:9": {"title": "تذكرة الموضوعات للفتني", "number": "3", "text": "إنما", "source": "sanadset", "grades": []},
                                               "sanadset:77": {"title": "unused", "number": "1", "text": "x", "source": "sanadset", "grades": []}}},
                                  ensure_ascii=False), "utf-8")
    out = folder / "test.db"
    quran = folder / "quran.json"
    quran.write_text(json.dumps(mini_quran(), ensure_ascii=False), "utf-8")
    # Gerçek akış: kur, bağları üret (`hadis.py` gibi), bağlarla yeniden kur. Gerçek `data/links`'e dokunulmaz.
    links = folder / "links"
    build(books, out, quran, hadis_path=matches, links_dir=links)
    from risale_mcp.links_hadis import export
    export(out, links / "hadis", matches, folder / "yok.json", folder / "yok.json")
    build(books, out, quran, hadis_path=matches, links_dir=links)
    lib = Library(out)
    yield lib
    lib.close()


def _sentences():
    from conftest import FIRST, HASR
    return {"sozler/10/p001": [FIRST, HASR], "sozler/10/p001/h1": ["Işık geldi."],
            "sozler/10/hakikat-01/p001": ["Kıyâmet ve mîzan günü gelecek."],
            "sozler/11/p001": ["قُلْ هُوَ اللّٰهُ اَحَدٌ"], "asa-yi-musa/haşir/p002": ["Bu mecmûa haşre dâirdir."]}


def test_find_hadith_gives_places_evidence_and_reports(library):
    part = library.find_hadith("انما الاعمال بالنيات")["parts"][0]
    assert part["hadith_support"] == "found" and part["reports_total"] == 3 and part["places"][0]["id"].startswith("sozler/11/")
    ids = {r["id"]: r for r in part["reports"]}
    assert "grades" not in ids["abudawud:7"]            # B15.5: yalnız Elbânî'nin derecesi vardı, alınmaz
    assert "grades" not in ids["bukhari:1"] and "no per-hadith grade" in ids["bukhari:1"]["collection_note"]
    assert "forged" in ids["sanadset:9"]["book_note"]


def test_find_hadith_lists_the_citations(library):
    cited = library.find_hadith("انما الاعمال بالنيات")["parts"][0]["cited_in"]
    assert cited == [{"book": "Sahîh-i Buhârî", "kind": "hadis", "citation": "Buharî, Bed'ü'l-Vahy: 1", "from": "nurpedia"}]
    row = library.conn.execute("SELECT section, number FROM hadith_locators").fetchone()
    assert (row["section"], row["number"]) == (1, "1")


def test_only_used_reports_enter_and_attribution_is_given(library):
    assert library.conn.execute("SELECT count(*) FROM hadith_reports").fetchone()[0] == 3
    assert "CC BY 4.0" in library.hadith("sanadset:9")["source"]
    with pytest.raises(LibraryError):
        library.hadith("yok:1")


def test_reading_shows_the_support(library):
    items = library.read_section("sozler/11")["items"]
    parts = [a for i in items for a in i.get("arabic", [])]
    assert any(a.get("hadith_support") == "found" for a in parts)


def test_find_hadith_needs_arabic(library):
    with pytest.raises(LibraryError):
        library.find_hadith("haşir")
    assert library.find_hadith("لا يوجد هذا الكلام ابدا في شيء")["parts"] == []


def test_get_hadith_lists_where_the_works_quote_it(library):
    """Ters yön (HA1, B5): rivayetten Risale'deki cümleye, bağ tablosundan."""
    places = library.hadith("bukhari:1")["linked_in_works"]
    assert places[0]["id"] == "sozler/11/c009" and places[0]["method"] == "corpus" and places[0]["relation"] == "verbatim"


def test_excluded_graders_not_served(library):
    """B15.5 (kullanıcının kararı, 2026-12-02): Elbânî ve Zübeyr Ali Zâî'nin dereceleri hiçbir rivayette yok; öbürleri
    kalır."""
    from risale_mcp.hadis import EXCLUDED_GRADERS, kept_grades
    names = set()
    for (grades,) in library.conn.execute("SELECT grades FROM hadith_reports WHERE grades IS NOT NULL"):
        names |= {g[0] for g in json.loads(grades)}
    assert not names & EXCLUDED_GRADERS
    assert kept_grades([{"name": "Al-Albani", "grade": "Sahih"}, ["Zubair Ali Zai", "Hasan"],
                        ["Ahmad Muhammad Shakir", "Sahih"]]) == (("Ahmad Muhammad Shakir", "Sahih"),)


# ------------------------------------------------------------ B16 Tur 5 (HD05): rivayetin kütüphanedeki kimliği

def test_b16_library_id_comes_from_the_books_api_field_not_the_number(monkeypatch, tmp_path):
    """`bukhari:1` Hadith API numarasıdır; kütüphanenin kimliği baskının numarasıdır (`muslim:4927` -> `muslim/1907`).
    Model kimliği kendisi kurunca başka hadisi açıyordu. Aynı API numarası iki hadise verilmişse metin seçer."""
    import sqlite3
    from risale_mcp import build_db, hadis_db, hadis_kutub
    books = {"bukhari": {"hadiths": [
                 {"id": "bukhari/1", "api": 1, "text": "إنما الأعمال بالنيات وإنما لكل امرئ ما نوى"},
                 {"id": "bukhari/4442", "api": 4719, "text": "من قال حين يسمع النداء اللهم رب هذه الدعوة التامة"},
                 {"id": "bukhari/6035", "api": 4719, "text": "رب اغفر لي خطيئتي وجهلي وإسرافي في أمري"}]},
             "muslim": {"hadiths": [{"id": "muslim/1907", "api": 4927, "text": "إنما الأعمال بالنية"}]}}
    monkeypatch.setattr(hadis_kutub, "load_index_books", lambda: books)
    monkeypatch.setattr(hadis_db, "KUTUB_DIR", tmp_path)
    (tmp_path / "feyz.json").write_text("{}", "utf-8")
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE hadith_reports (id TEXT, text TEXT)")
    conn.executemany("INSERT INTO hadith_reports VALUES (?, ?)", [
        ("bukhari:1", "إنما الأعمال بالنيات"), ("muslim:4927", "إنما الأعمال بالنية"),
        ("bukhari:4719", "عن جابر أن رسول الله قال من قال حين يسمع النداء اللهم رب هذه الدعوة"),
        ("bukhari:99", "لا"), ("feyz:1", "إنما"), ("jk:bukhari/6138", "لا")])
    assert build_db._library_ids(conn) == {"bukhari:1": "bukhari/1", "muslim:4927": "muslim/1907",
                                           "bukhari:4719": "bukhari/4442", "feyz:1": "feyz/1"}
    monkeypatch.setattr(hadis_kutub, "load_index_books", lambda: {})
    assert build_db._library_ids(conn) == {}            # kitaplar yoksa (sunucu) tablo kurulmaz


def test_b16_link_target_in_the_librarys_own_id_is_resolved(monkeypatch, tmp_path):
    """B16 Tur 27 (NS140): kütüphanenin kendi kimliğiyle okunan bağ `hadis:nasai/1824` diye yazılır; hadis sunucusu
    yalnız `hadis-derlem:` biçimini çözüyordu, nasai/1824'ün in_risale'si boştu (altı bağ)."""
    from risale_mcp import hadis_db
    monkeypatch.setattr(hadis_db, "KUTUB_DIR", tmp_path)
    (tmp_path / "nasai.json").write_text("{}", "utf-8")
    (tmp_path / "ibnmajah.json").write_text("{}", "utf-8")
    api = {("ibnmajah", 4258): "ibnmajah/4258"}
    assert hadis_db.resolve_target("hadis:nasai/1824", api) == "nasai/1824"
    assert hadis_db.resolve_target("hadis-derlem:ibnmajah:4258", api) == "ibnmajah/4258"
    assert hadis_db.resolve_target("hadis:yok/1", api) is None          # kitabı olmayan kimlik bağlanmaz
    assert hadis_db.resolve_target("hadis:nasai", api) is None


def test_b16_kunye_of_a_report_is_its_own_hadiths_not_the_same_numbers(tmp_path):
    """`muslim:196` (API) "الدين النصيحة"dır, `muslim/196` başka hadis: künyesi `muslim/55`'inki olmalı."""
    import sqlite3
    from risale_mcp import build_db
    kunye = {"kunye": [
        {"id": "kunye/1", "core": "muslim/196", "members": [{"id": "muslim/196", "api": 483, "excerpt": "أنا أول الناس يشفع"},
                                                             {"id": "nasai/9", "excerpt": "أنا أول"}]},
        {"id": "kunye/2", "core": "muslim/55", "members": [{"id": "muslim/55", "excerpt": "الدين النصيحة"},
                                                            {"id": "abudawud/4944", "excerpt": "الدين النصيحة"}]}]}
    path = tmp_path / "kunye.json"
    path.write_text(json.dumps(kunye, ensure_ascii=False), "utf-8")
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE hadith_reports (id TEXT, text TEXT)")
    conn.execute("INSERT INTO hadith_reports VALUES ('muslim:196', 'الدين النصيحة')")
    report = build_db.BuildReport()
    build_db._insert_kunye(conn, path, report, {"muslim:196": "muslim/55"})
    assert conn.execute("SELECT kunye_id, library_id FROM hadith_kunye").fetchall() == [("kunye/2", "muslim/55")]
    conn.execute("DROP TABLE hadith_kunye")
    build_db._insert_kunye(conn, path, report, {})      # kimliği bilinmeyen Kütüb-i Sitte rivayeti künyesiz kalır
    assert conn.execute("SELECT COUNT(*) FROM hadith_kunye").fetchone()[0] == 0


def test_b16_find_hadith_gives_every_report_its_hadith_library_id():
    from risale_mcp.profiles import GENEL
    if not GENEL.db.exists():
        pytest.skip("genel veritabanı yok")
    lib = Library(GENEL.db)
    if not lib.conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'hadith_library_ids'").fetchone():
        pytest.skip("veritabanı bu kurulumdan önce")
    found = lib.find_hadith("إنما الأعمال بالنيات")
    reports = {r["id"]: r for p in found["parts"] for r in p["reports"]}
    assert reports["bukhari:1"]["hadith_library_id"] == "bukhari/1"
    assert reports["muslim:4927"]["hadith_library_id"] == "muslim/1907"
    assert lib.hadith("muslim:4927")["hadith_library_id"] == "muslim/1907"
    assert "never build one" in found["note"]


def test_b16_find_hadith_does_not_count_the_ottoman_volumes_as_places():
    """B16 Tur 10 (PR52): Osmanlıca ciltler Türkçe metnin tekrarıdır; eklenti "dört yerde" diyordu, iki yerdi."""
    from risale_mcp.profiles import GENEL
    if not GENEL.db.exists():
        pytest.skip("genel veritabanı yok")
    lib = Library(GENEL.db)
    found = lib.find_hadith("المرء مع من أحب")
    part = found["parts"][0]
    assert part["occurrences"] == len(part["places"]) == 2
    assert not any("-osmanlica/" in p["id"] for p in part["places"])
    assert part["ottoman_repeats"] == 2 and "Ottoman-script" in found["note"]


def test_b16_find_hadith_keeps_places_only_in_the_ottoman_volumes():
    """B16 Tur 17: yalnız Osmanlıca ciltte işaretli parçada yerler silinmez (Tur 16'nın get_hadith gerilemesi gibi)."""
    from risale_mcp.profiles import GENEL
    if not GENEL.db.exists():
        pytest.skip("genel veritabanı yok")
    lib = Library(GENEL.db)
    row = lib.conn.execute(
        "SELECT a.hadith_key FROM arabic a JOIN sentences s ON s.id = a.sentence_id JOIN works w ON w.slug = s.work"
        " WHERE a.hadith_key != '' GROUP BY a.hadith_key HAVING sum(w.language = 'os') = count(*)"
        " ORDER BY length(a.hadith_key) DESC LIMIT 1").fetchone()
    if row is None:
        pytest.skip("yalnız Osmanlıcada işaretli hadis yok")
    key = row[0]
    part = next(p for p in lib.find_hadith(key)["parts"] if p["places"])
    assert part["places"] and all("-osmanlica/" in p["id"] for p in part["places"])
    assert part["occurrences"] == len(part["places"]) and "ottoman_repeats" not in part
    assert "only in the Ottoman-script volumes" in part["places_note"]


def test_b16_get_hadith_does_not_count_the_ottoman_volumes_as_places():
    """B16 Tur 16 (K15.4): Risale sunucusunun get_hadith'i de (linked_in_works) find_hadith gibi Osmanlıcayı ayırır."""
    from risale_mcp.profiles import GENEL
    if not GENEL.db.exists():
        pytest.skip("genel veritabanı yok")
    lib = Library(GENEL.db)
    mixed = lib.conn.execute(
        "SELECT target FROM links WHERE file LIKE 'hadis/%' AND file != 'hadis/reading_lead.jsonl'"
        " AND target LIKE 'hadis-derlem:%' GROUP BY target HAVING sum(source LIKE '%-osmanlica/%') > 0"
        " AND sum(source NOT LIKE '%-osmanlica/%') > 0 LIMIT 1").fetchone()
    if mixed is None:
        pytest.skip("Osmanlıca bağ yok")
    out = lib.hadith(mixed[0].removeprefix("hadis-derlem:"))
    assert out["linked_in_works"] and not any("-osmanlica/" in p["id"] for p in out["linked_in_works"])
    assert out["ottoman_repeats"] >= 1 and "Ottoman-script" in out["note"]
    # Yalnız Osmanlıca cümleden bağlı rivayette yerler kalır: tekrar ettiği Türkçe bağ yok (Tur 16, tirmidhi/2670).
    only = lib.conn.execute(
        "SELECT target FROM links WHERE file LIKE 'hadis/%' AND file != 'hadis/reading_lead.jsonl'"
        " AND target LIKE 'hadis-derlem:%' GROUP BY target HAVING sum(source NOT LIKE '%-osmanlica/%') = 0"
        " LIMIT 1").fetchone()
    if only is not None:
        out = lib.hadith(only[0].removeprefix("hadis-derlem:"))
        assert out["linked_in_works"] and "ottoman_repeats" not in out
        assert "only in the Ottoman-script volumes" in out["note"]
