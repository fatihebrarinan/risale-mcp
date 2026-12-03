"""Osmanlıca ciltlerin yer listelerindeki ortak süzgeci (B16 Tur 19; Tur 10, 16, 17, 18'in kuralı)."""
from risale_mcp import osmanlica


def test_turkish_places_drop_ottoman_repeats():
    ids = ["sozler/24/c001", "sozler-osmanlica/024/c003", "mektubat/19/c010"]
    assert osmanlica.split(ids) == (["sozler/24/c001", "mektubat/19/c010"], 1, False)


def test_only_ottoman_places_stay():
    rows = [{"id": "mektubat-osmanlica/019/c914"}, {"id": "sozler-osmanlica/024/c003"}]
    places, repeats, only = osmanlica.split(rows, key=lambda r: r["id"])
    assert places == rows and repeats == 0 and only


def test_empty():
    assert osmanlica.split([]) == ([], 0, False)
