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
