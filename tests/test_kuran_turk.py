"""Türk hattının işaret dönüşümü (B9, docs/b9-turk-hatti.md): risaleoku'nun (Hamdullah) kodlamasından Diyanet'in
sitesinin standart Unicode'una. Beklenen kelimeler kuran.diyanet.gov.tr'de okunan biçimlerdir (ye harfi hariç: Diyanet
Farsça ی yazar, biz risaleoku'nun ي'sini koruruz)."""
import json

import pytest

from risale_mcp import kuran_turk
from risale_mcp.quran import skeleton


def d(text: str) -> str:
    return kuran_turk.display(text)[0]


def test_as_on_diyanet_2_7():
    text, juz, ruku = kuran_turk.display("خَتَمَ اللّٰهُ عَلٰى قُلُوبِهِمْ وَعَلٰى سَمْعِهِمْۜ وَعَلٰٓى اَبْصَارِهِمْ غِشَاوَةٌۘ "
                                         "وَلَهُمْ عَذَابٌ عَظ۪يمٌ۟")
    assert text.split()[5] == "سَمْعِهِمْؕ"           # ط
    assert text.split()[8] == "غِشَاوَةٌؗ"            # ز
    assert text.split()[-1] == "عَظٖيمٌࣖ"        # çeker esre, rükû ع
    assert juz is None and ruku


def test_other_stops():
    assert d("بِالْهُدٰىۖ") == "بِالْهُدٰىࣕ"            # ص (2:16)
    assert d("الْكِتَابَۗ") == "الْكِتَابَࣗ"            # ق (2:101)
    assert d("خَلَاقٍ۠") == "خَلَاقٍࣞ"                  # قف (2:102)
    assert d("بِمُؤْمِن۪ينَۢ") == "بِمُؤْمِنٖينَۘ"   # م lâzım (2:8)
    assert d("الْعَالَم۪ينَۙ") == "الْعَالَمٖينَۙ"        # لا aynı


def test_kasr_medd_kutni():
    assert d("اُو۬لٰٓئِكَ") == "اُو\U00010EFEلٰٓئِكَ"          # 2:16
    assert d("مُسْتَهْزِؤُ۫نَ") == "مُسْتَهْزِؤُ\U00010EFFنَ"     # 2:14
    assert d("اُو۫تُوا") == "اُو\U00010EFFتُوا"               # 3:23
    assert d("يَوْمَئِذٍۨ") == "يَوْمَئِذٍࣙ"             # 7:8


def test_juz_secde_sekte():
    text, juz, _ = kuran_turk.display("٢ سَيَقُولُ")
    assert (text, juz) == ("سَيَقُولُ", 2)
    assert d("يَسْجُدُونَ ‪ښ‬") == "يَسْجُدُونَ ۩"
    assert d("عِوَجًا۔ۜ") == "عِوَجًا\U00010EFDؕ"        # 18:1
    assert d("مِنْ مَرْقَدِنَ۔اۢ هٰذَا") == "مِنْ مَرْقَدِنَا\U00010EFDۘ هٰذَا"


@pytest.mark.skipif(not kuran_turk.OUT.exists(), reason="turk.json yok")
def test_built_file():
    data = json.loads(kuran_turk.OUT.read_text(encoding="utf-8"))
    text = "".join(t for row in data["suras"].values() for t in row if t)
    for ch in "۪ۜ۬۫ښ۔۠ۢ۟ۖۗۨ‪‬" + "٠١٢٣٤٥٦٧٨٩":
        assert ch not in text, f"U+{ord(ch):04X} kaldı"
    assert text.count("\U00010EFD") == 4                  # Hafs'ın dört sektesi
    assert text.count("۩") == 14                     # secde âyetleri
    assert text.count("ࣖ") == len(data["ruku"]) == 445 and data["juz"]["2"] == "2:142"
    assert not data["unmatched"]
    assert skeleton(data["suras"]["36"][51]) == skeleton("قالوا يا ويلنا من بعثنا من مرقدنا هذا ما وعد الرحمن وصدق المرسلون")
