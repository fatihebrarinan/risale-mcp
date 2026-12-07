"""E7.5 (yalnız Türkçe aktarılan hadislerin model okuması) araçta; C6 dizgi şüphesi; E7.2 ölçü seti.

Okumalar yalnız yerel (`kisisel`) veritabanındadır: genel veritabanında tablo yoktur, `find_hadith` orada eskisi gibi
Türkçe sözü reddeder. Hadis sunucusu bu tabloyu hiç okumaz.
"""

import json
import os
import sqlite3
from pathlib import Path

import pytest

from risale_mcp.hadis_turkce_okuma import book_notes
from risale_mcp.paths import DB_PATH, PUBLIC_DB_PATH, ROOT, TURKCE_OKUMA_PATH

# Yerel veritabanı başka yerde kurulduysa (ortak `kisisel` henüz yenilenmediyse) onu göster.
LOCAL_DB = Path(os.environ.get("RISALE_TEST_KISISEL", DB_PATH))


def test_book_notes_are_the_books_own_words():
    mecma = ("عن أنس بن مالك قال: قال رسول الله - صلى الله عليه وسلم -: \" «عودوا المرضى ومروهم فليدعوا لكم فإن دعوة "
             "المريض مستجابة وذنبه مغفور» \". رواه الطبراني في الأوسط، وفيه عبد الرحمن بن قيس العمري وهو متروك الحديث.")
    assert book_notes(mecma) == ["… الطبراني في الأوسط، وفيه عبد الرحمن بن قيس العمري وهو متروك الحديث."]
    # Tirmizî'nin hükmü baskıda metnin içindedir; metindeki "صحيح" (sağlıklı) hüküm değildir.
    tirmidhi = "حدثنا قتيبة * قال رسول الله كذا قال أبو عيسى هذا حديث حسن صحيح"
    assert book_notes(tirmidhi, "قال رسول الله كذا قال أبو عيسى هذا حديث حسن صحيح") == ["قال أبو عيسى هذا حديث حسن صحيح"]
    abudawud = "حدثنا مسدد * كتب له كصالح ما كان يعمل وهو صحيح مقيم"
    assert book_notes(abudawud, "كتب له كصالح ما كان يعمل وهو صحيح مقيم") == []
    assert book_notes("رواه الحسن عن أبيه") == []          # "رواه" ve "الحسن" hüküm değildir


def test_human_readings_last_decision_wins(tmp_path):
    from risale_mcp.hadis_turkce_okuma import HUMAN_TASK, apply_human, human_readings
    karar = lambda yer, kimlik, secim, zaman, no=1, not_="": {   # noqa: E731
        "yer": yer, "okuyucu_no": no, "zaman": zaman, "veri": {"kimlik": kimlik, "secim": secim, "not": not_}}
    src = tmp_path / "masa.json"
    src.write_text(json.dumps({"okumalar": [
        {"id": "baska", "kararlar": [karar("s01", "x/c001", "degil", 1)]},
        {"id": HUMAN_TASK, "kararlar": [
            karar("s01", "x/c001", "kismen", 5), karar("s01", "x/c001", "ayni", 3),          # sonuncusu (zaman) geçerli
            karar("s02", "y/c002", "emin_degilim", 1, not_=" bakılacak "),
            karar("s03", "z/c003", "", 1)]}]}), encoding="utf-8")                          # seçimsiz: alınmaz
    readings = human_readings(src)
    assert readings == {"x/c001": [{"reader": 1, "verdict": "partly"}],
                        "y/c002": [{"reader": 1, "verdict": "unsure", "note": "bakılacak"}]}
    result = {"meta": {}, "found": [{"sentence": "x/c001"}, {"sentence": "w/c009", "human": [{"reader": 9}]}]}
    assert apply_human(result, readings) == 1
    assert result["found"][0]["human"] == [{"reader": 1, "verdict": "partly"}]
    assert "human" not in result["found"][1]                                           # eski kayıt temizlenir
    assert human_readings(tmp_path / "yok.json") == {}


def _dbs():
    if not (PUBLIC_DB_PATH.exists() and LOCAL_DB.exists() and TURKCE_OKUMA_PATH.exists()):
        pytest.skip("veritabanı ya da okuma dosyası yok")
    return sqlite3.connect(PUBLIC_DB_PATH), sqlite3.connect(LOCAL_DB)


def test_turkish_readings_only_in_the_local_database():
    public, local = _dbs()
    table = "SELECT count(*) FROM sqlite_master WHERE name = 'hadith_turkish_readings'"
    assert public.execute(table).fetchone()[0] == 0
    assert local.execute(table).fetchone()[0] == 1
    assert local.execute("SELECT count(*) FROM hadith_turkish_readings").fetchone()[0] > 0


def test_find_hadith_gives_turkish_readings_stamped_as_model_reading():
    from risale_mcp.library import Library, LibraryError
    _dbs()
    local = Library(LOCAL_DB)
    out = local.find_hadith("hastaların duası makbul")
    place = next(p for p in out["turkish_readings"] if p["id"] == "lemalar/25/deva-17/c007")
    assert "MODEL READING, NOT A VERDICT" in out["note"]
    mecma = next(r for r in place["model_readings"] if r["hadith_library_id"] == "mecma/3759")
    assert any("متروك" in n for n in mecma["book_notes"]) and mecma["reader_notes"]
    # B19.6: kullanıcının okuması söz başına, okuyucu numarasıyla (ad yok)
    assert place["human_readings"] == [{"reader": 1, "verdict": "same_saying"}]
    assert "human_readings" in out["note"]
    feyz = local.find_hadith("Âdem’den kıyâmete kadar ömr-ü beşer yedi bin senedir")["turkish_readings"][0]
    assert any("معلول" in n for r in feyz["model_readings"] for n in r.get("book_notes", []))
    with pytest.raises(LibraryError):                  # bulunmayan Türkçe söz: eski hata
        local.find_hadith("bu söz hiçbir okumada yok")
    with pytest.raises(LibraryError, match="Give the Arabic words"):
        Library(PUBLIC_DB_PATH).find_hadith("hastaların duası makbul")
    # B16 Tur 29 (DK146): kısa Arapça söz Türkçe sanılmaz
    with pytest.raises(LibraryError, match="Too few Arabic letters"):
        Library(PUBLIC_DB_PATH).find_hadith("كردي")


def test_hadis_server_has_no_turkish_readings():
    from risale_mcp.hadis_db import HADIS_DB
    if not HADIS_DB.exists():
        pytest.skip("hadis veritabanı yok")
    conn = sqlite3.connect(HADIS_DB)
    assert conn.execute("SELECT count(*) FROM sqlite_master WHERE name = 'hadith_turkish_readings'").fetchone()[0] == 0


def test_typo_suspect_words_are_in_the_text():
    """C6: dizgi şüphesi metne dokunmaz; şüpheli sözler rivayette olduğu gibi durur, araç uyarır."""
    from risale_mcp.hadis_db import HADIS_DB
    from risale_mcp.hadis_library import TEXT_SUSPECTS, HadisLibrary
    if not HADIS_DB.exists():
        pytest.skip("hadis veritabanı yok")
    lib = HadisLibrary(HADIS_DB)
    for uid, suspect in TEXT_SUSPECTS.items():
        report = lib.report(uid)
        assert suspect["words"] in report["text"] and suspect["likely"] not in report["text"]
        assert report["typo_suspect"] == suspect


def test_kunye_reading_gold_set():
    """E7.2'nin ölçü seti: iki kör okuma turu, 350 üye ve 20 kontrol; gerçek hatalar 5."""
    pairs = json.loads((ROOT / "tests" / "golden" / "kunye_okuma.json").read_text("utf-8"))["pairs"]
    members = [p for p in pairs if p["kind"] == "member"]
    controls = [p for p in pairs if p["kind"] == "decoy"]
    assert len(members) == 350 and len(controls) == 20
    assert {(p["round"], p["pair"]) for p in members if p["label"] == "different"} == {
        (1, "k092"), (1, "k056"), (1, "k113"), (1, "k119"), (2, "k203")}
    assert sum(p["label"] == "same" for p in controls) == 2
