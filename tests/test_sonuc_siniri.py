"""B16 Tur 26: araç sonuçlarının boy sınırı (`PAGE_CHARS`), genel veritabanıyla. read_section ve get_outline'ınki
test_server.py'de, hadis sunucusununki test_hadis_server.py'de."""

import json

import pytest

from risale_mcp.profiles import GENEL

pytestmark = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")


@pytest.fixture(scope="module")
def genel():
    from risale_mcp.library import Library
    return Library(GENEL.db, GENEL.vectors)


def size(payload) -> int:
    return len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))


def test_passage_stays_under_char_budget(genel):
    """B16 Tur 26: get_passage'ın aralığı 100 cümleye, bağlamı 50'ye kadar çıkar; uzun parçalı eserde sonuç 170 bin
    karakteri buluyordu. Bütçeyi aşan sonuçta önce bağlam azalır, sonra aralık sığan son cümlede biter ve not devamını
    söyler. Sığan sonuç olduğu gibi gelir; panel (`max_chars=None`) kesilmez."""
    node = genel.conn.execute("SELECT node_id FROM sentences WHERE work = 'sozler' AND hasiye = 0 GROUP BY node_id"
                              " ORDER BY count(*) DESC LIMIT 1").fetchone()[0]
    ids = [r[0] for r in genel.conn.execute(
        "SELECT id FROM sentences WHERE node_id = ? AND hasiye = 0 ORDER BY seq LIMIT 40", (node,))]
    assert len(ids) == 40
    whole_id = f"{ids[0]}..{ids[-1].rsplit('/', 1)[1]}"
    whole = genel.passage(whole_id, max_chars=None)
    assert genel.passage(whole_id, max_chars=size(whole)) == whole
    budget = size(whole) // 2
    cut = genel.passage(whole_id, max_chars=budget)
    shown = [s["id"] for s in cut["sentences"]]
    assert size(cut) <= budget and shown == ids[:len(shown)] and 1 < len(shown) < len(ids)
    assert f"shown up to {shown[-1]}" in cut["note"] and f"get_passage from {ids[len(shown)]}" in cut["note"]
    # bağlam: önce o azalır, hedef cümle kalır
    one = genel.passage(ids[20], max_chars=None)
    wide = genel.passage(ids[20], 15, max_chars=None)
    narrow = genel.passage(ids[20], 15, max_chars=size(one) + (size(wide) - size(one)) // 3 + 400)
    assert ids[20] in [s["id"] for s in narrow["sentences"] if s.get("target")]
    assert len(one["sentences"]) < len(narrow["sentences"]) < len(wide["sentences"])
    assert "Context reduced to" in narrow["note"]
