"""S13.20: İngilizce kaynakçada eser ve bölüm adları (Risale: Şükran Vahide'nin tercümesi; klasik, tefsir, hadis:
yerleşik İngilizce yazım; sûre adları). Türkçe çıktı aynen kalır."""

import json
import sqlite3
from pathlib import Path

import pytest

from risale_mcp import cite_dili, ingilizce_adlar
from risale_mcp.catalog import WORKS
from risale_mcp.catalog.model import Collection
from risale_mcp.paths import DATA_DIR, DB_PATH
from risale_mcp.quran import SURA_NAMES, SURA_NAMES_EN, sura_ref

BOOKS = Path(ingilizce_adlar.__file__).parent / "books"


def test_ordinals_and_type_fit():
    assert ingilizce_adlar.ordinal(1) == "First"
    assert ingilizce_adlar.ordinal(33) == "Thirty-Third"
    assert ingilizce_adlar.ordinal(40) == "Fortieth"
    assert ingilizce_adlar.fits("Pencere", "window") == "window"
    assert ingilizce_adlar.fits("Hikmet", "instance of wisdom") == "instance of wisdom"
    assert ingilizce_adlar.fits("Mertebe", "matter") is None       # tür tutmazsa numara eşleşmez (Âyetü'l-Kübrâ)
    assert ingilizce_adlar.bare_ordinal("Dördüncüsü:") == 4
    assert ingilizce_adlar.bare_ordinal("Birinci Makam") is None


def test_every_other_work_and_hadith_book_has_an_english_name():
    names = json.loads((BOOKS / "eser_adlari_en.json").read_text(encoding="utf-8"))
    others = {w.slug for w in WORKS if w.collection in (Collection.TEFSIR, Collection.KLASIK)}
    assert others <= set(names["works"])
    hadis_db = DATA_DIR / "dist" / "hadis" / "hadis.db"
    if hadis_db.exists():
        books = {r[0] for r in sqlite3.connect(hadis_db).execute("SELECT key FROM lib_books")}
        assert books <= set(names["hadith_books"])


def test_section_names_only_for_known_nodes():
    data = json.loads((BOOKS / "ingilizce_adlar.json").read_text(encoding="utf-8"))
    assert data["sozler"]["sozler"] == "The Words"
    assert data["sozler"]["sozler/33/pencere-11"] == "Eleventh Window"
    assert data["sualar"]["sualar/7"] == "The Seventh Ray"
    assert "tarihce-i-hayat" not in ingilizce_adlar.BOOKS          # en_tarihce Vahide'nin kendi biyografisi
    assert all(isinstance(t, str) and t.strip() for titles in data.values() for t in titles.values())


def test_sura_names_and_lines():
    assert len(SURA_NAMES_EN) == len(SURA_NAMES) == 114
    assert sura_ref(2, 255) == "Bakara Sûresi, 2:255"
    assert sura_ref(2, 255, 257, "en") == "Sura al-Baqara, 2:255-257"
    assert cite_dili.embedded_line("Âyet: Ra'd Sûresi, 13:28", "en") == "Verse: Sura al-Ra'd, 13:28"
    assert cite_dili.embedded_line("Âyet: Ra'd Sûresi, 13:28", "tr") == "Âyet: Ra'd Sûresi, 13:28"
    assert (cite_dili.embedded_line("Âyet: Bakara Sûresi, 2:255; Âl-i İmrân Sûresi, 3:18 (iktibas)", "en")
            == "Verse: Sura al-Baqara, 2:255; Sura Al 'Imran, 3:18 (adapted)")


def test_names_only_in_english():
    assert cite_dili.section_name("sozler", "sozler", "tr") is None
    assert cite_dili.work_name("ihya", "en") == ("Ihya' 'Ulum al-Din", "al-Ghazali")
    assert cite_dili.work_name("ihya", "ar") is None
    assert cite_dili.localize_root("İhyâu Ulûmi'd-Dîn › كتاب العلم", "ihya", "en") == "Ihya' 'Ulum al-Din › كتاب العلم"
    assert (cite_dili.localize_root("es-Sîretü'n-Nebeviyye (İbn Hişâm) › تقديم", "ibn-hisam", "en")
            == "al-Sira al-Nabawiyya (Ibn Hisham) › تقديم")


@pytest.mark.skipif(not DB_PATH.exists(), reason="gerçek veritabanı yok")
def test_risale_citation_in_english():
    from risale_mcp.citations import CitationChecker
    from risale_mcp.library import Library
    checker = CitationChecker(Library(DB_PATH))
    ident = "sozler/33/pencere-11/c001"
    en = checker.sources([{"id": ident}], language="en")
    assert en["sources"][0]["cite_as"].startswith("The Words › The Thirty-Third Word › Eleventh Window › ")
    assert en["bibliography"].endswith(cite_dili.TITLES_CREDIT)
    assert "Sura al-Ra'd, 13:28" in en["bibliography"]
    tr = checker.sources([{"id": ident}])
    assert tr["sources"][0]["cite_as"].startswith("Sözler › Otuzüçüncü Söz › Onbirinci Pencere › ")
    assert cite_dili.TITLES_CREDIT not in tr["bibliography"] and "titles_credit" not in tr["sources"][0]
    assert checker.localize("Sözler › Otuzüçüncü Söz › Onbirinci Pencere › 2. cümle › Hâşiye",
                            "sozler/33/pencere-11", "en") == \
        "The Words › The Thirty-Third Word › Eleventh Window › 2. cümle › Hâşiye"


def test_report_heading_in_english():
    """S30.9: açılan rivayetin başlığı. Kaynaklar'daki İngilizce künyeyle aynı söz (`hadis_library._cite`)."""
    tr = "Sahîh-i Buhârî (Muhammed b. İsmâil el-Buhârî), no. 1400, 2/534"
    assert cite_dili.localize_report(tr, "bukhari/1400", "en").endswith("), no. 1400, 2/534")
    assert "Sahih al-Bukhari (" in cite_dili.localize_report(tr, "bukhari/1400", "en")
    assert cite_dili.localize_report(tr, "bukhari/1400", "tr") == tr
    tail = cite_dili.hadith_number("s00007", "tr") + cite_dili.hadith_page(12, "tr")
    english = cite_dili.hadith_number("s00007", "en") + cite_dili.hadith_page(12, "en")
    assert cite_dili.localize_report(f"eş-Şifâ (Kadı İyâz), {tail}", "sifa/s00007", "en").endswith("), " + english)
