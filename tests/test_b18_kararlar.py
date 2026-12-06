"""B18.3'ün kararları (2026-12-06): veri gerektirmeyen kurallar."""

from risale_mcp import search as fts
from risale_mcp.citations import CITE_NOTE
from risale_mcp.hadis_library import CAUTION, CITE_NOTE as HADIS_CITE_NOTE
from risale_mcp.library import PARALLEL_WORKS, _dhal_dal_keys, _same_as_source, cite, short_path
from risale_mcp.quran import skeleton


def test_long_middle_heading_is_shortened_in_citation():
    """K18.1: eserin adı ve en alttaki başlık tam, aradaki 12 kelimeden uzun başlık ilk 8 kelime ve "…"."""
    long = " ".join(f"k{i}" for i in range(20))
    ref = f"et-Tabakātü'l-Kübrâ › {long} › Kısa Başlık"
    assert short_path(ref) == "et-Tabakātü'l-Kübrâ › k0 k1 k2 k3 k4 k5 k6 k7… › Kısa Başlık"
    leaf = f"Emirdağ Lahikası › {long}"
    assert short_path(leaf) == leaf                                  # en alttaki başlık kısalmaz
    assert cite(ref, "İlk kelimeler").endswith("› Kısa Başlık › “İlk kelimeler”")
    twelve = " ".join(["k"] * 12)
    assert short_path(f"A › {twelve} › B") == f"A › {twelve} › B"


def test_spelling_variants_become_or_groups():
    """K13.1 ve K27.3: kelime öbür yazımıyla OR'lanır; tırnaklı ifade ve dışlanan kelime olduğu gibi kalır."""
    assert fts.to_fts("iktisat", variants={"iktisat": ["iktisad"]}) == '(("iktisat" OR "iktisad"))'
    assert fts.to_fts('"iktisat" -kalp', variants={"iktisat": ["iktisad"], "kalp": ["kalb"]}) == '(("iktisat")) NOT "kalp"'
    assert fts.to_fts("iktisat*", variants={"iktisat": ["iktisad"]}) == '(("iktisat"* OR "iktisad"*))'
    arabic = fts.to_fts("هاذم", variants={"هاذم": ["هادم"]})
    assert '"هاذم"' in arabic and '"هادم"' in arabic and '"والهادم"' in arabic
    assert fts.plain_words('iktisat "kalp" -harp OR NEAR(a b, 5) هاذم') == ["iktisat", "هاذم"]


def test_dhal_dal_keys_change_one_word_at_a_time():
    """K27.3: "هاذم اللذات"ın iskeletinde yalnız birinci kelime değişen biçim de denenir ("اللذات" bozulmadan)."""
    keys = _dhal_dal_keys("هاذم اللذات")
    assert skeleton("هادم") + skeleton("اللذات") in keys
    assert skeleton("هاذم") + skeleton("اللذات") not in keys        # asıl iskelet zaten aranmıştı
    assert _dhal_dal_keys("كتاب") == []


def test_meal_equal_to_source_is_not_a_translation():
    """K22.2: meal alanı künyeyle aynıysa (yazım farkıyla da) meal değildir."""
    assert _same_as_source("İmam-i Gazâli, İhyâu Ulûmi'd-Dîn, 3:75.", "İmam-ı Gazâlî, İhyâu Ulûmi'd-Dîn, 3:75.")
    assert not _same_as_source("Hikmet, mü'minin kaybolmuş malıdır.", "Tirmizî, İlim: 19.")
    assert not _same_as_source(None, "Tirmizî, İlim: 19.")


def test_parallel_works_are_symmetric():
    """K6.3: aslı Arapça eserle Türkçesi iki yönde de eşlenir."""
    assert PARALLEL_WORKS["isaratul-icaz-arabi"] == "isaratul-icaz"
    assert PARALLEL_WORKS["isaratul-icaz"] == "isaratul-icaz-arabi"
    assert len(PARALLEL_WORKS) == 8


def test_notes_name_their_owner_and_the_second_connector():
    """K7.1 ve K16.1."""
    assert CAUTION["kesfulhafa"].startswith("This library's note, not the book's")
    for note in (CITE_NOTE, HADIS_CITE_NOTE):
        assert "another connector's cite" in note and "first" in note
