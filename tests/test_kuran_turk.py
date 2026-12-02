"""Türk hattının işaret dönüşümü (B9, docs/b9-turk-hatti.md): risaleoku'nun (Hamdullah) kodlamasından Diyanet'in
sitesinin standart Unicode'una. Beklenen kelimeler kuran.diyanet.gov.tr'de okunan biçimlerdir (ye harfi hariç: Diyanet
Farsça ی yazar, biz risaleoku'nun ي'sini koruruz)."""
import json
import shutil
import subprocess
from pathlib import Path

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


@pytest.mark.skipif(shutil.which("node") is None or not kuran_turk.RAW.exists(), reason="node ya da ham veri yok")
def test_js_matches_python(tmp_path):
    """Sohbet sayfası eski cevapların âyet bloklarını aynı çeviriyle düzeltir (`sohbet.js` › quranText); yeni metne
    dokunmaz."""
    js = (Path(kuran_turk.__file__).parent / "sohbet_assets" / "sohbet.js").read_text(encoding="utf-8")
    start, end = js.index("const HAMDULLAH = "), js.index("function inline(")
    raw = [a for ayahs in kuran_turk.parse().values() for a in ayahs]
    new = json.loads(kuran_turk.OUT.read_text(encoding="utf-8")) if kuran_turk.OUT.exists() else None
    fresh = [t for row in new["suras"].values() for t in row if t] if new else []
    (tmp_path / "in.json").write_text(json.dumps({"raw": raw, "fresh": fresh}, ensure_ascii=False), encoding="utf-8")
    script = js[start:end] + (
        "\nconst fs = require('fs'); const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
        "fs.writeFileSync(process.argv[3], JSON.stringify({raw: d.raw.map((t) => quranText(t)), risale: d.raw.map((t) => quranText(t, true)),\n"
        "  fresh: d.fresh.map((t) => quranText(t))}));\n")
    (tmp_path / "t.js").write_text(script, encoding="utf-8")
    subprocess.run(["node", str(tmp_path / "t.js"), str(tmp_path / "in.json"), str(tmp_path / "out.json")], check=True)
    out = json.loads((tmp_path / "out.json").read_text(encoding="utf-8"))
    expected = [kuran_turk.display(a)[0] for a in raw]
    only_zain = [i for i, a in enumerate(raw)            # belirsiz: yalnız ز taşıyan eski metin çevrilmez
                 if "\u06D8" in a and not any(c in a for c in "\u06EA\u06DC\u06D6\u06D7\u06E0\u06E2\u06DF\u06EC\u06EB\u06E8\u06D4\u069A")
                 and not kuran_turk.JUZ.match(a)]
    assert len(only_zain) < 50
    bad = [i for i, (a, b) in enumerate(zip(out["raw"], expected)) if a != b and i not in only_zain]
    assert not bad, f"{len(bad)} âyette fark, ilki: {raw[bad[0]]!r}"
    assert out["fresh"] == fresh
    bad = [i for i, (a, b) in enumerate(zip(out["risale"], expected)) if a != b]      # Risale: ز da çevrilir
    assert not bad, f"Risale kipinde {len(bad)} âyette fark"
