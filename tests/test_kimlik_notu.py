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
    r = lib.passage("bidayetul-muctehid/4/4/p033")
    assert [(s["id"].rsplit("/", 1)[1], s["target"]) for s in r["sentences"]] == [("p032", False), ("p033", True)]
    assert "middle of a thought" in r["note"]
    plain = lib.passage("bidayetul-muctehid/4/4/p031")            # "المسألة الثالثة …" ile başlıyor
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
