"""Kur'ân'ın Türk hattı: risaleoku'nun Kur'ân'ından (anahtar `kuran`) âyet başına metin.

Kullanıcının kararı (2026-11-21): masada ve okuma platformunda Kur'ân metni varsayılan olarak Türk hattıyla gösterilir,
Medine Mushafı hattı (Tanzil, `quran.json`) seçilebilir. İkisi aynı kıraattir (Hafs), yalnız imlâ ve işaret sistemi
farklıdır (vasıl elifi, okunmayan harf işareti, hemze, çeker esre, Secâvendî durakları). Asıl katman yine Tanzil'dir:
adres, eşleme ve araçlar ona dayanır; bu dosya yalnız görüntü içindir ve MCP araçlarına girmez.

Kaynak biçimi (`data/raw/risaleoku_app/kuran/text.txt.gz`): `#n` sayfa, `<114-Nâs>` sûre başı, `~…|@` satır;
sûrenin ilk satırı başlıktır (`~١١٤﴾ الناس`), Fâtiha dışında âyetten önce Besmele satırı gelir (âyet değildir, atılır).
Âyet `﴿n﴾` ile biter; sayfa sonu âyetin ortasına düşebilir (satırlar boşlukla birleşir). `ڛ ڝ ڞ ڟ` bu baskının cüz ve
hizb işaretleridir (kendi yazı tipinde), metne girmez. Sonda Hatim Duası vardır, alınmaz.

**İşaretlerin dönüşümü (B9, 2026-12-02; `docs/b9-turk-hatti.md`).** risaleoku'nun metni Diyanet'in "Shaikh Hamdullah
Mushaf" yazı tipinin kodlamasındadır: işaretler Unicode'un Medine işaretlerinin kod noktalarında ama o yazı tipinin
çizdiği anlamlarla (standart yazı tipinde çeker esre halka, ط küçük س görünür). `display` bunları Diyanet'in kendi
sitesinin (kuran.diyanet.gov.tr) kullandığı standart Unicode'a çevirir; karşılıklar orada beş sayfada okundu:
çeker esre U+06EA → U+0656, ط U+06DC → U+0615, ز U+06D8 → U+0617, ص U+06D6 → U+08D5, ق U+06D7 → U+08D7,
قف U+06E0 → U+08DE, م (lâzım) U+06E2 → U+06D8, rükû ع U+06DF → U+08D6, kasr (okunmayan harf) U+06EC → U+10EFE,
medd U+06EB → U+10EFF, nûn-u kutnî U+06E8 → U+08D9, sekte `۔` → U+10EFD (36:52'de elifin ardına), secde `ښ` → `۩`
(Diyanet satır içinde göstermez); âyet başındaki cüz numarası atılır. لا ج ve muânaka aynıdır. Yerler `ruku`, `juz`.
U+08D5… ve U+10EFD… Noto Naskh'ta yoktur: Kur'ân metni bunları çizen yazı tipiyle gösterilir.

Denetim: her âyetin harf iskeleti (`quran.skeleton`) Tanzil'inkiyle aynı olmalı. Türk hattının üç gerçek imlâ farkı
(21:88 نُنْجِى, 63:10 مِمَّا, 72:16 وَاَنْ لَوِ) iskelette de farklıdır; benzerlik %90'ı geçerse alınır, `rasm`'da listelenir.
Tutmayan âyet yazılmaz (`null`, görüntü Medine hattına düşer).

    uv run python -m risale_mcp.kuran_turk      # data/library/kuran/turk.json
"""
from __future__ import annotations

import difflib
import gzip
import json
import re

from . import paths
from .quran import skeleton

RAW = paths.DATA_DIR / "raw" / "risaleoku_app" / "kuran" / "text.txt.gz"
OUT = paths.DATA_DIR / "library" / "kuran" / "turk.json"
QURAN = paths.DATA_DIR / "library" / "kuran" / "quran.json"
MARKERS = str.maketrans("", "", "ڛڝڞڟ")
SURA = re.compile(r"^<(\d+)-")
TITLE = re.compile(r"^[٠-٩]+﴾")
END = re.compile(r"﴿([٠-٩]+)﴾")
BESMELE = "بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّح۪يمِ"
SOURCE = {"name": "risaleoku.com, Kur'an-ı Kerim (Türk hattı)", "url": "https://risaleoku.com",
          "note": "Görüntü içindir; adres ve eşleme Tanzil metnine (Medine Mushafı) dayanır."}


DISPLAY = str.maketrans({
    "\u06EA": "\u0656",   # çeker esre
    "\u06DC": "\u0615",   # ط (vakf-ı mutlak)
    "\u06D8": "\u0617",   # ز (mücevvez)
    "\u06D6": "\u08D5",   # ص (murahhas)
    "\u06D7": "\u08D7",   # ق (kîle)
    "\u06E0": "\u08DE",   # قف
    "\u06E2": "\u06D8",   # م (lâzım)
    "\u06DF": "\u08D6",   # ع (rükû)
    "\u06EC": "\U00010EFE",   # kasr: okunmayan harf (اُو۬لٰٓئِكَ)
    "\u06EB": "\U00010EFF",   # medd (مُسْتَهْزِؤُ۫نَ, اُو۫تُوا)
    "\u06E8": "\u08D9",   # nûn-u kutnî
    "\u06D4": "\U00010EFD",   # sekte
    "\u069A": "\u06E9",   # secde
    "\u202A": None, "\u202C": None,
})
JUZ = re.compile(r"^([٠-٩]+)\s+")
SEKTE_IN_WORD = re.compile("\u06D4([\u0621-\u064A])")


def display(text: str) -> tuple[str, int | None, bool]:
    """risaleoku'nun (Hamdullah) kodlamasından Diyanet'in standart Unicode'una: metin, âyetin başındaki cüz numarası,
    rükû işareti var mı."""
    juz = None
    if m := JUZ.match(text):
        juz = int(m.group(1).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
        text = text[m.end():]
    ruku = "\u06DF" in text
    text = SEKTE_IN_WORD.sub("\\1\u06D4", text)            # 36:52 مَرْقَدِنَ۔اۢ: sekte elifin ardına
    return text.translate(DISPLAY), juz, ruku


def parse() -> dict[int, list[str]]:
    suras: dict[int, list[str]] = {}
    cur, buf = None, []

    def close():
        if cur is None:
            return
        text = " ".join(buf).translate(MARKERS)
        text = re.sub(r"\s+", " ", text).strip()
        words = text.split(" ")
        if cur != 1 and skeleton(" ".join(words[:4])) == skeleton(BESMELE):
            text = " ".join(words[4:])
        ayahs, pos = [], 0
        for m in END.finditer(text):
            n = int(m.group(1).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
            if n != len(ayahs) + 1:
                raise ValueError(f"{cur}: beklenen {len(ayahs) + 1}, gelen {n}")
            ayahs.append(text[pos:m.start()].strip())
            pos = m.end()
        suras[cur] = ayahs

    for line in gzip.open(RAW, "rt", encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("<"):
            close()
            m = SURA.match(line)
            cur, buf = (int(m.group(1)) if m else None), []
            continue
        if cur is None or not line.startswith("~"):
            continue
        body = line[1:].replace("|@", " ").strip()
        if not buf and TITLE.match(body):
            continue
        buf.append(body)
    close()
    return suras


def build() -> dict:
    suras = parse()
    quran = json.loads(QURAN.read_text(encoding="utf-8"))
    out, bad, rasm, ruku, juz = {}, [], [], [], {}
    for s in quran["suras"]:
        turk = suras.get(s["number"], [])
        if len(turk) != len(s["ayahs"]):
            bad.append(f"{s['number']}: âyet sayısı {len(turk)} / {len(s['ayahs'])}")
        row = []
        for a in s["ayahs"]:
            t = turk[a["ayah"] - 1] if a["ayah"] <= len(turk) else ""
            ref = f"{s['number']}:{a['ayah']}"
            if t:
                t, j, r = display(t)
                if j:
                    juz[str(j)] = ref
                if r:
                    ruku.append(ref)
            k1, k2 = skeleton(t), skeleton(a["text"])
            if t and k1 == k2:
                row.append(t)
            elif t and difflib.SequenceMatcher(None, k1, k2).ratio() >= 0.9:   # Türk hattının imlâ farkı (مِمَّا / مِن مَّا)
                row.append(t)
                rasm.append(ref)
            else:
                row.append(None)
                bad.append(ref)
        out[str(s["number"])] = row
    return {"source": SOURCE, "suras": out, "unmatched": bad, "rasm": rasm, "ruku": ruku, "juz": juz}


def main() -> None:
    data = build()
    OUT.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    n = sum(1 for r in data["suras"].values() for t in r if t)
    print(f"{OUT}: {n} âyet; imlâ farkıyla {len(data['rasm'])} ({', '.join(data['rasm'])}); "
          f"iskeleti tutmayan {len(data['unmatched'])}: {', '.join(data['unmatched'][:40])}")


if __name__ == "__main__":
    main()
