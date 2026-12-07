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
