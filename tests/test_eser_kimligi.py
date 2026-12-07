"""B16 Tur 28 (KC144): bilinmeyen eser kimliği hatası yakın kimliği ve küçük kütüphanede kimlikleri söyler."""
import pytest

from risale_mcp.library import Library, LibraryError
from risale_mcp.profiles import PROFILES

KLASIK = PROFILES["klasik"].db
GENEL = PROFILES["genel"].db


@pytest.mark.skipif(not KLASIK.exists(), reason="klasik veritabanı yok")
def test_unknown_work_lists_the_work_ids_in_a_small_library():
    lib = Library(KLASIK)
    with pytest.raises(LibraryError) as e:
        lib.search("الجماعة", work="kashshaf")
    msg = str(e.value)
    assert "No section with id 'kashshaf'" in msg and "kessaful-kina" in msg and "ibn-hisam" in msg
    with pytest.raises(LibraryError) as e:
        lib.search("الجماعة", work="kesaful-kina")
    assert "did you mean 'kessaful-kina'?" in str(e.value)


@pytest.mark.skipif(not GENEL.exists(), reason="genel veritabanı yok")
def test_unknown_work_in_the_risale_library_gives_the_close_id_not_the_whole_list():
    lib = Library(GENEL)
    with pytest.raises(LibraryError) as e:
        lib.search("haşir", work="sozlar")
    msg = str(e.value)
    assert "did you mean 'sozler'?" in msg and "use list_works for work ids" in msg and "mektubat," not in msg
    with pytest.raises(LibraryError) as e:
        lib.outline("sozler/999")
    assert "use get_outline to see section ids" in str(e.value)


@pytest.mark.skipif(not GENEL.exists(), reason="genel veritabanı yok")
def test_unknown_nested_section_names_the_nearest_section_and_its_subsections():
    """B20 Tur 1 (IJ05): Arapça İşârât'ın `…/2/mukaddime` bölümü Türkçede yok; hata en yakın bölümü ve alt
    bölümlerini söyler."""
    lib = Library(GENEL)
    with pytest.raises(LibraryError) as e:
        lib.read_section("isaratul-icaz/sure-i-bakara/2/mukaddime")
    msg = str(e.value)
    assert "nearest existing section is 'isaratul-icaz/sure-i-bakara/2'" in msg
    assert "isaratul-icaz/sure-i-bakara/2/misal-01" in msg and "use get_outline to see section ids" in msg


TEFSIR = PROFILES["tefsir"].db


@pytest.mark.skipif(not TEFSIR.exists(), reason="tefsir veritabanı yok")
def test_section_of_an_unknown_work_and_a_verse_inside_a_unit():
    """B20 Tur 2 (YS08): "zamahseri/36/82" yalnız "use get_outline" aldı; "kessaf/36/82" ilk 12 birimi "…" ile
    kesip 82'yi kapsayan `kessaf/36/77-83`'ü söylemedi. Model iki çağrı daha yaptı."""
    lib = Library(TEFSIR)
    with pytest.raises(LibraryError) as e:
        lib.read_section("zamahseri/36/82")
    assert "no work 'zamahseri'" in str(e.value) and "kessaf" in str(e.value)
    with pytest.raises(LibraryError) as e:
        lib.read_section("kessaf/36/82")
    assert "verse 82 is treated in the unit 'kessaf/36/77-83'" in str(e.value)
    with pytest.raises(LibraryError) as e:
        lib.read_section("kessaf/36/999")
    assert "nearest existing section is 'kessaf/36'" in str(e.value)


@pytest.mark.skipif(not KLASIK.exists(), reason="klasik veritabanı yok")
def test_work_of_another_library_is_named_not_a_lookalike():
    """B20 Tur 2 (MN06): klasikte `get_outline("talikat")` "did you mean 'tarifat'?" alıyordu; Ta'likat Risale
    kütüphanesinin eseri."""
    lib = Library(KLASIK)
    with pytest.raises(LibraryError) as e:
        lib.outline("talikat")
    msg = str(e.value)
    assert "'talikat' is a work of the Risale-i Nur Library" in msg and "tarifat" not in msg
