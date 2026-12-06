"""B16: eski kimliğin notu kendi eşlemesinin tarihini ve sebebini söyler (A6 tefsir, B16 klasik)."""
import pytest

from risale_mcp.library import Library
from risale_mcp.profiles import PROFILES

DB = PROFILES["klasik"].db


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_klasik_old_id_note_is_b16():
    new, note = Library(DB).resolve_old("mecmaul-enhur/3/3/c007")
    assert new == "mecmaul-enhur/3/3/p007"
    assert "2026-12-02" in note and "page breaks" in note and "unpunctuated sentences were split" not in note


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_mid_thought_part_comes_with_the_part_before():
    """B16 (Y1): "في تفصيل لهم في ذلك …" önceki parçanın devamıdır; get_passage ikisini birlikte verir."""
    lib = Library(DB)
    r = lib.passage("bidayetul-muctehid/4/4/p032")
    assert [(s["id"].rsplit("/", 1)[1], s["target"]) for s in r["sentences"]] == [("p031", False), ("p032", True)]
    assert "middle of a thought" in r["note"]
    plain = lib.passage("bidayetul-muctehid/4/4/p030")            # "المسألة الثالثة …" ile başlıyor
    assert len(plain["sentences"]) == 1 and "note" not in plain


def test_mid_thought_pattern():
    from risale_mcp.library import MID_THOUGHT
    for text in ("في تفصيل لهم", "(أو بذله) أي", "إلا أن يذكر", "أي للغانمين", "لأن الحق له"):
        assert MID_THOUGHT.match(text), text
    for text in ("فيه نظر", "ثم قال", "{من ذا الذي}", "وقال مالك", "أيضا قال", "عليه السلام"):
        assert not MID_THOUGHT.match(text), text


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_same_source_twice_gets_one_number():
    """B16 Tur 2 (KL10): aynı yerden iki söz alıntılanınca Kaynaklar'da tek satır, iki alıntı aynı numara."""
    from risale_mcp.citations import CitationChecker
    lib = Library(DB)
    r = CitationChecker(lib).sources([{"id": "bidayetul-muctehid/4/4/p032"}, {"id": "bidayetul-muctehid/4/4/p033"},
                                      {"id": "bidayetul-muctehid/4/4/p032"}, {"id": "bidayetul-muctehid/4/4/p031"}], 3)
    assert [s["n"] for s in r["sources"]] == [3, 4, 3, 5] and r["sources"][2]["same_as"] == 3
    assert [line[:3] for line in r["bibliography"].split("\n")] == ["[3]", "[4]", "[5]"]


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_miftah_old_id_resolves_with_its_own_note():
    """B16 Tur 2 (B3): Miftâh'ın eski cümle kimliği parçaya çözülür, not kendi eşlemesini söyler."""
    r = Library(DB).passage("miftahul-ulum/92/c001")
    assert r["sentences"][0]["id"].startswith("miftahul-ulum/92/p0")
    assert "2026-12-02" in r["note"] and "joined across pages" in r["note"]


def test_starts_rule_splits_long_unpunctuated_text_only_at_free_starts():
    """B16 Tur 2 (B3.2): uzun noktasız metin söz başlarından bölünür; "كما قال", "قوله وأما" bölünmez."""
    from risale_mcp.books.klasik_serh import PART_RULES
    from risale_mcp.sentences import StartsRule, split
    filler = " ".join(["كلام"] * 60)
    text = f"{filler} كما قلنا {filler} قوله وأما {filler} فإن قيل {filler} قلنا لا نسلم {filler}"
    parts = [text[s:e].split()[:2] for s, e in split(text, rule=StartsRule(PART_RULES["telvih"]))]
    assert parts == [["كلام", "كلام"], ["فإن", "قيل"], ["قلنا", "لا"]]
    short = f"{' '.join(['كلام'] * 30)} فإن قيل {' '.join(['كلام'] * 30)}"
    assert len(split(short, rule=StartsRule(PART_RULES["telvih"]))) == 1          # 120 kelimeden kısa: bölünmez


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_unpunctuated_work_old_id_resolves_to_parts():
    r = Library(DB).passage("serhul-makasid/5/6/c001")
    assert all(s["id"].startswith("serhul-makasid/5/6/p0") for s in r["sentences"])
    assert "no punctuation" in r["note"]


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_ihya_sections_open_at_their_heading_and_old_ids_follow_the_text():
    """B16 Tur 3 (C1): kibir kitabında ilmî tedavi kendi başlığının altında; eski cümle ve bölüm kimlikleri (b16c'nin
    parçaları da, c kimlikleri de) metnin yeni yerine gider."""
    lib = Library(DB)
    r = lib.read_section("ihya/29/2", max_words=60)                      # eski bölüm kimliği: takma ad
    assert r["section"] == "ihya/k29/8"
    first = next(s for it in r["items"] for s in it.get("sentences", []))
    assert first["text"].startswith("اعلم أن الكبر من المهلكات")
    for old, new in (("ihya/29/1/p276", "ihya/k29/8/p001"), ("ihya/29/2/c002", "ihya/k29/8/p019")):
        p = lib.passage(old)
        assert p["sentences"][0]["id"] == new and "2026-12-02" in p["note"] and "heading" in p["note"]


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_part_works_hide_paragraph_ids():
    """B16 Tur 3 (C2): parça birimli eserde paragraf kimliği gösterilmez (parça kimliğiyle aynı biçim)."""
    r = Library(DB).read_section("serhul-makasid/5/5", max_words=200)
    texts = [it for it in r["items"] if "sentences" in it]
    assert texts and all("id" not in it for it in texts) and r["next_cursor"]


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_part_works_cursor_is_first_part():
    """B16 Tur 14 (BS74): parça birimli eserde `next_cursor` sonraki sayfanın ilk parçasıdır; model parça
    numarasından kurduğu imleci verince de okuma sürer (önceden paragraf imleciydi, `…/p034` hata veriyordu)."""
    lib, section = Library(DB), "serhul-makasid/5/5"
    parts, cursor, pages = [], None, 0
    while True:
        r = lib.read_section(section, cursor=cursor, max_words=200)
        ids = [s["id"] for it in r["items"] for s in it.get("sentences", [])]
        if cursor is not None:
            assert ids[0] == cursor
        parts += ids
        pages += 1
        if not (cursor := r["next_cursor"]):
            break
    assert pages > 1 and len(parts) == len(set(parts))
    mid = parts[len(parts) // 2]
    r = lib.read_section(section, cursor=mid, max_words=200)
    assert mid in [s["id"] for it in r["items"] for s in it.get("sentences", [])]


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_part_works_old_paragraph_cursor_never_skips_text():
    """B16 Tur 15: Tur 14'ten önce verilmiş paragraf imleci (`…/p006` paragrafı) parça kimliğiyle aynı yazılır ve
    artık parça diye okunur. Bir paragrafta en az bir parça olduğu için N. parça N. paragraftan önce ya da onunla
    başlar: eski imleç hata vermez, metin atlamaz, en çok birkaç parçayı yeniden verir."""
    lib, section = Library(DB), "serhul-makasid/5/5"
    rows = lib.conn.execute(
        "SELECT s.id, s.paragraph_id FROM sentences s JOIN nodes n ON n.id = s.node_id"
        " WHERE n.work = 'serhul-makasid' AND n.id = ? AND s.hasiye = 0 ORDER BY s.seq", (section,)).fetchall()
    order = [r["id"] for r in rows]
    paragraphs = list(dict.fromkeys(r["paragraph_id"] for r in rows))
    for old in paragraphs[1:]:
        first_of_old = next(r["id"] for r in rows if r["paragraph_id"] == old)
        r = lib.read_section(section, cursor=old, max_words=200)
        start = next(s["id"] for it in r["items"] for s in it.get("sentences", []))
        assert order.index(start) <= order.index(first_of_old)


@pytest.mark.skipif(not DB.exists(), reason="klasik veritabanı yok")
def test_part_cut_at_page_end_is_marked():
    """B16 Tur 3 (C4): Merâkı'da p004 sayfanın sonunda cümle ortasında biter ve p003'ün sözünü sürdürür."""
    lib = Library(DB)
    r = lib.passage("merakil-felah/3/11/serh/p004")
    s = r["sentences"][-1]
    assert s["continues"] == "merakil-felah/3/11/serh/p005" and s["continues_from"] == "merakil-felah/3/11/serh/p003"
    assert "printed page" in r["note"]
    whole = lib.passage("merakil-felah/3/11/serh/p002")                 # nokta ile biter
    assert not any("continues" in x or "continues_from" in x for x in whole["sentences"])
