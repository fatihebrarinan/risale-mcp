"""Hadis sunucusu (MVP M5): `hadis_db.py`'nin kurduğu veritabanı varsa gerçek veriyle; yoksa atlanır."""

import pytest

from risale_mcp.library import LibraryError
from risale_mcp.profiles import PROFILES


@pytest.fixture(scope="module")
def lib():
    from risale_mcp.hadis_library import HadisLibrary
    p = PROFILES["hadis"]
    if not p.db.exists():
        pytest.skip("hadis.db yok (uv run python -m risale_mcp.hadis_db)")
    return HadisLibrary(p.db, p.vectors)


def test_an_unknown_book_names_the_close_id(lib):
    """B16 Tur 25 (IM130): `book: "ibnmace"` sessizce 0 sonuç veriyordu."""
    assert lib.search_reports("ضلالة", book="ibnmajah")["total"]
    for call in (lambda: lib.search_reports("ضلالة", book="ibnmace"), lambda: lib.semantic("ümmet", book="ibnmace")):
        with pytest.raises(LibraryError, match="did you mean 'ibnmajah'.*bukhari"):
            call()


def test_the_unit_is_the_report_with_the_editions_number(lib):
    r = lib.report("musned/7422")
    assert r["number"] == 7422 and r["cite_as"].startswith("Müsned (Ahmed b. Hanbel), no. 7422")


def test_other_scholars_layers_are_kept_apart(lib):
    r = lib.report("mustedrek/51")
    assert r["layers"][0]["by"].startswith("Zehebî") and r["layers"][0]["text"] not in r["text"]


def test_books_without_numbers_use_the_librarys_sequence(lib):
    assert "sıra s00007 (baskıda numara yok)" in lib.cite_reports(["sifa/s00007"])["bibliography"]


def test_a_split_chapter_is_numbered_continuously(lib):
    found = lib.by_citation("Buharî, Ezân: 148")["citations"][0]
    assert found["found"] and all(r["id"].startswith("bukhari/") for r in found["reports"])


def test_english_references_reach_the_same_reports(lib):
    turkish = lib.by_citation("Buharî, Ezân: 148")["citations"][0]["reports"]
    for english in ("Bukhari, Adhan: 148", "Sahih al-Bukhari, Adhan 148"):
        assert lib.by_citation(english)["citations"][0]["reports"] == turkish
    assert lib.by_citation("Musnad 14870")["citations"][0]["reports"][0]["id"] == "musned/14870"
    unknown = lib.by_citation("Bukhari, Nonexistentchapter: 3")["citations"][0]
    assert not unknown["found"] and "not recognised" in unknown["note"]


def test_the_server_index_matches_the_full_books(lib, tmp_path, monkeypatch):
    """Sunucuda kitapların tam JSON'ları yok, ince dizin var (2026-11-22: dizin hiç gitmemişti, bâb künyeleri boştu)."""
    from risale_mcp import hadis_kutub as k
    from risale_mcp.hadis_library import _region
    full = k.Index(k.load_index_books())
    monkeypatch.setattr(k, "INDEX_PATH", k.write_index(tmp_path / "kutub-index.json.gz"))
    monkeypatch.setattr(k, "KUTUB_DIR", tmp_path / "yok")
    slim = k.Index(k.load_index_books())
    for book, section, number in (("bukhari", 10, "148"), ("muslim", 1, "20"), ("abudawud", 2, "30"), ("nasai", 7, "5")):
        assert [h["id"] for h in _region(slim, book, section, number)] == [h["id"] for h in _region(full, book, section, number)]


def test_kashf_al_khafa_carries_its_note(lib):
    hits = lib.search_reports('"ستفتح عليكم الشام"', book="kesfulhafa")["results"]
    assert hits and all("book_note" in h for h in hits)


def test_the_server_has_its_own_tools(lib):
    import asyncio

    from mcp import Client

    from risale_mcp.server import HADIS_INSTRUCTIONS, create_server
    server = create_server(lib, profile="hadis")

    async def names():
        async with Client(server) as client:
            return [t.name for t in (await client.list_tools()).tools]
    tools = asyncio.run(names())
    assert server.name == "hadis" and server.instructions == HADIS_INSTRUCTIONS
    assert {"get_hadith", "search_hadith", "find_by_citation", "cite", "get_ayah"} <= set(tools)
    assert "find_ayah" not in tools and "read_section" not in tools


def test_every_book_id_opens_its_outline(lib):
    for book in lib.books()["books"]:
        tree = lib.tree(book["id"], 1)
        assert tree["id"] == book["id"] and (tree.get("children") or tree.get("subsections") or tree["reports"])


def test_narrator_search_finds_the_report_in_its_chain(lib):
    # Nevvâs b. Sem'ân'ın Deccal hadisi: senet ayrı (Müslim) ve ayrı değil (Müsned) baskılarda (2026-11-09)
    ids = [r["id"] for r in lib.search_reports("الدجال", narrator="النواس بن سمعان", limit=20)["results"]]
    assert "muslim/2937" in ids and "musned/17629" in ids
    only = lib.search_reports(narrator="النواس بن سمعان", book="muslim")
    assert only["total"] and all(r["id"].startswith("muslim/") for r in only["results"])
    with pytest.raises(LibraryError):
        lib.search_reports("")


def test_ibn_and_bin_are_the_same_word(lib):
    # metin "المسيح بن مريم", sorgu "ابن مريم"
    assert "muslim/2937" in [r["id"] for r in lib.search_reports('"المسيح ابن مريم فينزل عند المنارة البيضاء"')["results"]]
    missed = lib.search_reports('"فبينما هو على ذلك إذ بعث الله المسيح ابن مريم"')
    assert missed["total"] == 0 and "narrator" in missed["note"]


def test_cite_checks_quotes_against_the_report(lib):
    # ChatGPT'nin 2026-11-07 cevabından: harekeli alıntı tutar, hafızadan lafız tutmaz ve asıl yeri gösterilir
    out = lib.cite_reports([
        {"id": "musned/17629", "quote": "فَبَيْنَا هُوَ عَلَى ذَلِكَ إِذْ بَعَثَ اللَّهُ الْمَسِيحَ ابْنَ مَرْيَمَ … فَيَقْتُلُهُ عِنْدَ بَابِ لُدٍّ الشَّرْقِيِّ"},
        {"id": "muslim/2937", "quote": "فبينا هو على ذلك إذ بعث الله المسيح ابن مريم"},
        {"id": "tirmidhi/2233"},
        {"id": "bukhari/99999999"}], first=3)
    status = {s["id"]: s["status"] for s in out["sources"]}
    assert status == {"musned/17629": "ok", "muslim/2937": "problem", "tirmidhi/2233": "ok", "bukhari/99999999": "problem"}
    assert "musned/17629" in out["sources"][1]["problem"]
    assert out["bibliography"].startswith("[3] Müsned") and "[5] Sünen-i Tirmizî" in out["bibliography"]


def test_cite_names_a_scholars_note(lib):
    row = lib.conn.execute("SELECT id, layers FROM lib_units WHERE book = 'mustedrek' AND layers IS NOT NULL LIMIT 1").fetchone()
    import json
    layer = json.loads(row["layers"])[0]
    words = " ".join(layer["text"].split()[:6])
    out = lib.cite_reports([{"id": row["id"], "quote": words}])
    if out["sources"][0]["status"] == "problem":           # söz rivayetin metninde de geçebilir
        assert "note on this report" in out["sources"][0]["problem"]


def test_the_older_ids_form_says_nothing_was_checked(lib):
    assert "no quotation was checked" in lib.cite_reports(["muslim/2937"], legacy=True)["note"]
    assert "no quotation was checked" not in lib.cite_reports([{"id": "muslim/2937", "quote": "ذات غداة"}])["note"]


def test_narrator_only_search_lists_the_six_books_first(lib):
    r = lib.search_reports(narrator="النواس بن سمعان", limit=20)
    ids = [x["id"] for x in r["results"]]
    assert "muslim/2937" in ids[:10] and not ids[0].startswith(("kenz/", "kesfulhafa/", "mecma/"))


def test_b16_unquoted_words_rank_reports_holding_them_together_first(lib):
    # B16 Tur 23 (DA117): Müstedrek'in "إن الدعاء هو العبادة" kaydı (Hâkim'in "صحيح الإسناد" dediği) 33. sıradaydı,
    # önünde kelimeleri dağınık geçen şerh kayıtları vardı.
    ids = [r["id"] for r in lib.search_reports("الدعاء هو العبادة", limit=20)["results"]]
    assert "mustedrek/1802" in ids and ids.index("mustedrek/1802") < ids.index("feyz/5616")
    # işleçli sorguda sıra eskisi gibi BM25
    assert lib.search_reports("الدعاء OR العبادة", limit=5)["total"] > 0


def test_notes_remind_the_label_the_chain_and_unquoted_sources(lib):
    assert "Yapay zekâ tercümesi" in lib.report("muslim/2937")["note"]
    note = lib.cite_reports([{"id": "muslim/2937"}, {"id": "tirmidhi/2244", "quote": "بباب لد"}])["note"]
    assert "Sent without a quotation: muslim/2937." in note


def test_cite_names_the_source(lib):
    # B11: hadis kitapları OpenITI'den (CC BY-NC-SA 4.0: kaynak gösterilir)
    out = lib.cite_reports([{"id": "musned/14870"}, {"id": "bukhari/1"}])
    assert all(line.endswith(" (OpenITI)") for line in out["bibliography"].splitlines())


# ------------------------------------------------------------------ E7: künyeler ve panelin devamı

def _needs_kunye(lib):
    if not lib._has_kunye():
        pytest.skip("hadis.db künyesiz (önce rivayet_kunye build, sonra hadis_db)")


def test_a_report_lists_the_groups_sharing_its_wording(lib):
    _needs_kunye(lib)
    r = lib.report("muslim/1907")
    assert r["parallels"] and all(g["id"].startswith("kunye/") for g in r["parallels"])
    assert "not a ruling" in r["parallels_note"]
    group = lib.parallels(r["parallels"][0]["id"])["groups"][0]
    assert "muslim/1907" in [m["id"] for m in group["members"]] and sum("core" in m for m in group["members"]) == 1


def test_cite_takes_a_group_id(lib):
    _needs_kunye(lib)
    kid = lib.report("muslim/1907")["parallels"][0]["id"]
    out = lib.cite_reports([{"id": kid}, {"id": "kunye/99999999"}])
    assert out["sources"][0]["status"] == "ok" and out["sources"][0]["cite_as"].startswith(f"Rivayet künyesi {kid}")
    assert out["sources"][1]["status"] == "problem"


def test_a_group_cited_twice_keeps_its_first_number(lib):
    # B16 Tur 2'nin kuralı künyede de: satır bir kez, ikinci alıntı ilk numarayı alır
    _needs_kunye(lib)
    kid = lib.report("muslim/1907")["parallels"][0]["id"]
    out = lib.cite_reports([{"id": kid}, {"id": "muslim/1907"}, {"id": kid}], first=2)
    assert [s["n"] for s in out["sources"]] == [2, 3, 2] and out["sources"][2]["same_as"] == 2
    assert out["bibliography"].count(f"Rivayet künyesi {kid}") == 1


def test_unknown_group_and_report_are_errors(lib):
    _needs_kunye(lib)
    with pytest.raises(LibraryError):
        lib.parallels("kunye/99999999")
    with pytest.raises(LibraryError):
        lib.parallels("bukhari/99999999")


def test_panel_reads_on_within_the_chapter(lib):
    first = lib.read_on("bukhari/2")
    assert first["more_before"] and first["more_after"] and first["sentences"][-1]["target"]
    after = lib.read_on("bukhari/2", "after")
    assert after["sentences"][-1]["id"] == "bukhari/3" and after["sentences"][0]["heading"]
    assert not lib.read_on("bukhari/1")["more_before"]
    with pytest.raises(LibraryError):
        lib.read_on("bukhari/1", "before")


def test_b16_ottoman_volumes_are_not_places_in_the_risale(lib):
    """B16 Tur 16 (K15.4, DR79): Osmanlıca cilt Türkçenin tekrarıdır; get_hadith yer saymaz, kaç tekrar olduğunu söyler."""
    report = lib.report("darimi/21")
    ids = [p["id"] for p in report["in_risale"]]
    assert ids and not any("-osmanlica/" in i for i in ids)
    assert report["ottoman_repeats"] == 1 and "Ottoman-script" in report["in_risale_note"]
    # Yalnız Osmanlıca cümleden bağlı rivayet: yerler kalır, "tekrar" denmez.
    only = lib.report("tirmidhi/2670")
    assert only["in_risale"] and "ottoman_repeats" not in only
    assert "only in the Ottoman-script volumes" in only["in_risale_note"]


def test_b16_a_match_past_the_preview_is_shown(lib):
    # B16 Tur 24 (MA122): Muvatta'nın Tebük rivayetinde "يوشك يا معاذ" 300 harflik önizlemenin dışındaydı; model
    # sonucun başında yalnız namazların cem'ini gördü, "Muvatta'da bu olayı bulamadım" dedi.
    found = {r["id"]: r for r in lib.search_reports("يوشك يا معاذ", limit=20)["results"]}
    malik = found["malik/328"]
    assert "يوشك" not in malik["text"] and "يوشك يا معاذ" in malik["match"]
    # önizlemede görünen eşleşme ayrıca verilmez
    assert "match" not in found["kenz/31814"]
    # râvi araması metinde eşleşme aramaz
    assert all("match" not in r for r in lib.search_reports(narrator="معاذ بن جبل", limit=5)["results"])


def test_a_chapter_page_stays_under_the_result_limit(lib):
    """B16 Tur 26: Feyzü'l-Kadîr'in uzun rivayetli bâbında 20 rivayetlik sayfa 90 bin karakteri buluyordu; sayfa
    `PAGE_CHARS`'ta daha az rivayetle biter, `next_cursor` kalan rivayetten sürer, hiçbiri atlanmaz."""
    import json
    from risale_mcp.library import PAGE_CHARS
    seen, cursor = [], 0
    for _ in range(3):
        page = lib.chapter("feyz/n002", cursor)
        assert len(json.dumps(page, ensure_ascii=False, separators=(",", ":"))) <= PAGE_CHARS
        seen += [r["id"] for r in page["reports"]]
        cursor = page["next_cursor"]
    assert len(seen) < 60 and cursor == len(seen)
    ids = [r[0] for r in lib.conn.execute("SELECT id FROM lib_units WHERE node_id = 'feyz/n002' ORDER BY seq LIMIT ?",
                                          (len(seen),))]
    assert seen == ids
    # kısa rivayetli bâb eskisi gibi 20'şer
    assert len(lib.chapter("bukhari/k01/b001")["reports"]) <= 20


def test_all_groups_of_a_report_fit_in_one_result(lib, monkeypatch):
    """B16 Tur 26: bir rivayetin bütün künyeleri üyeleriyle 40 bini aşıyordu (ibnmajah/1892); sığmayan künyeler
    üyesiz (kimlik, lafız, sayı) gelir, not get_parallels(kunye/N)'ye gönderir. B19.1'in kalıp kuralından sonra
    hiçbir rivayetin künyeleri sınırı aşmıyor: sınır o rivayetin tam sonucunun yarısına indirilerek sınanır."""
    import json
    from risale_mcp import hadis_library
    if not lib._has_kunye():
        pytest.skip("künye tabloları yok")
    size = len(json.dumps(lib.parallels("ibnmajah/1892"), ensure_ascii=False, separators=(",", ":")))
    monkeypatch.setattr(hadis_library, "PAGE_CHARS", size // 2)
    out = lib.parallels("ibnmajah/1892")
    assert len(json.dumps(out, ensure_ascii=False, separators=(",", ":"))) <= size // 2
    brief = [g for g in out["groups"] if "members" not in g]
    assert brief and all(g["id"].startswith("kunye/") and g["reports"] for g in brief)
    assert "kunye/N" in out["groups_note"]
    monkeypatch.undo()
    full = lib.parallels(brief[0]["id"])["groups"][0]
    assert full["members"] and "groups_note" not in lib.parallels(brief[0]["id"])


def test_a_report_names_its_book_and_chapter(lib):
    """B16 Tur 26 (RH132): get_hadith rivayetin bâbını vermiyordu; model bâbı bulmak için beş çağrı yaptı."""
    assert lib.report("abudawud/4941")["chapter"] == [{"id": "abudawud/k32", "title": "كتاب الأدب"},
                                                      {"id": "abudawud/k32/b066", "title": "باب في الرحمة"}]
    assert lib.report("feyz/1")["chapter"][-1]["id"].startswith("feyz/")
    # kitabın kökündeki rivayet (bâbsız kitap) bâb almaz
    assert "chapter" not in lib.report("kesfulhafa/314")
