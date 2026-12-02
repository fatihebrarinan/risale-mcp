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
