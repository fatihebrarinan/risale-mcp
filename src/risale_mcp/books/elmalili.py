"""Elmalılı Hamdi Yazır'ın Hak Dîni Kur'ân Dili (E6, kullanıcının kararları 2026-11-22, 2026-12-01).

Kaynak (A yolu, `docs/izinler.md`): archive.org `ElmaliliKuranTefsiri`, sûre başına bir metin PDF'i ("Mürşit 3.2",
2015), sadeleştirilmemiş Latin harfli metin, Eser Neşriyat 1979 baskısının sayfaları ("sh:»5943"). Telif notu yok.

    uv run python -m risale_mcp.fetch elmalili          # data/raw/archive_org/elmalili/ (üst veri ve 114 PDF)
    uv run python -m risale_mcp.books.elmalili tablo    # çözme tablosu: books/elmalili_tablo.json (Kur'ân'dan öğrenilir)
    uv run python -m risale_mcp.build elmalili

**Arapça.** Baskının Arapçası eski bir yazı tipinin (Arapca3) kodlarıyla duruyor: harfler, konum biçimleri ve bazı
harekeler Latin-1 karakterleri. Kullanıcının kararı (2026-12-01): çözülemeyen Arapça metne tahminle yazılmaz,
"çözülemedi" diye işaretli kalır, Türkçe metin eksiksiz girer. Uygulama: kodların harf karşılığı Kur'ân'dan öğrenilir
(her sûrenin âyet bloğu numara işaretleriyle âyetlere bölünür, Tanzil'in metniyle hizalanır: `learn_table`); çözülmüş
harfler **metne yazılmaz** (ayrılmış âyetlerde harf hatası %5 civarı; Kur'ân'ı ve hadisi hatalı yazmak olmaz), yalnız
**yer tespiti** için kullanılır: Arapça parça Kur'ân'da tek ve güçlü bir eşleşme veriyorsa yerine adresi girer
("[Yûnus Sûresi, 10:2]"; âyetin metni `get_ayah`'tan gelir), vermiyorsa "[Arapça: çözülemedi]". İki harften kısa
parça (süs, işaret) atılır, sayılır.

**Eşit adaylar** (K29.1, B18.2). Şerhin andığı kısa söz sûrede birden çok âyette geçebilir. Seçim dardan genişe: önündeki
"34." numarası, şerhin işlediği âyet (metindeki son numara), aynı paragrafta çözülmüş adresler, birimin âyetleri
(yalnız birebir eşleşmede ve en az `UNIT_MIN` harfte). Bir kümede tek aday varsa o, birden çok varsa ya da hiçbirinde
yoksa adres verilmez (eskiden en büyük âyet numarası seçiliyordu ve çoğu yanlıştı). Önceki âyet bloğu bakılmaz
(örneklemde yarısında yanlış seçti). Kelime-i tevhid gibi kalıp söz yalnız âyet olarak geçtiği sûrede adreslenir
(`NOT_VERSE`).

**Yapı.** Her sûre bir düğüm; sûrenin başındaki metin (mekkî/medenî, âyet ve kelime sayısı, sebeb-i nüzûl, münasebet)
sûrenin kendi metni. Birim: baskının âyet grubu: numara işaretli Arapça âyet bloğu, "Meali Şerifi", Elmalılı'nın meali
ve şerhi, bir sonraki âyet bloğuna kadar. Birimin âyetleri bloğun numara işaretlerinden gelir (tahmin edilmez). Âyet
bloğu birimin başında `ayah` paragrafıdır (cümle sayılmaz), metni adresidir.

**Paragraf.** PDF'in satırları baskının satırlarıdır; paragrafın ilk satırı girintilidir (sayfanın sol kenarından en az
`INDENT` nokta içeride). Sayfa başlığı ("sh:»2662") basılı sayfadır (`printed`), "Sayfa»1" PDF'in sayaçıdır, atılır.
PDF bazı parçaları iki kez çizer (sahte kalınlık): aynı metin aynı yerde ikinci kez alınmaz.

**Farklı kodlu sûreler.** Ahkâf, Hâkka ve Fecr'de yazı tipinin kodları farklıdır: birim kurulmaz (sûrenin kendi
metni); bazı sûrelerde Türkçe harfler de kontrol karakteri olarak gelir, sûreye özgü tabloyla düzeltilir
(`_control_map`, `Report.fixed`). Tefsir sunucusunda eser verilmeden aranmaz (`catalog/tefsir.SEARCH_EXCLUDED`),
`find_ayah`'ta vefat sırasıyla sonda gelir.
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from risale_mcp.books.model import Book, Text, TextBuilder
from risale_mcp.paths import RAW_DIR
from risale_mcp.quran import SURA_NAMES, Quran, skeleton

RAW = RAW_DIR / "archive_org" / "elmalili"
TABLE_PATH = Path(__file__).with_name("elmalili_tablo.json")
INDENT = 2.5                       # paragrafın ilk satırı: sol kenardan en az bu kadar içeride
ARABIC_FONT = "Arapca"
PAGE_HEAD = re.compile(r"^\s*[Ss]h\s*:\s*»\s*(\d+)\s*")
PDF_PAGE = re.compile(r"^\s*Sayfa\s*»\s*\d+\s*$")
MEAL = re.compile(r"^\s*Meal[iî]\s*[ŞS]er[iî]f[iî]\s*$", re.I)
NUM = re.compile(r"([P-Y]{1,3})\}")
DIGITS = str.maketrans("PQRSTUVWXY", "0123456789")
UNREADABLE = "[Arapça: çözülemedi]"
MIN_LETTERS = 2                    # bundan kısa Arapça parça süs ya da işarettir
OWN_MIN, OWN_SCORE = 4, 0.80       # birimin kendi âyetlerinde: en az harf, benzerlik
ANY_MIN, ANY_SCORE = 8, 0.88       # bütün Kur'ân'da
SHORT_MIN, SHORT_SCORE = 6, 0.97   # bütün Kur'ân'da kısa alıntı: neredeyse birebir ve tek ("يا ايها المدثر")
HINT_SCORE = 0.6                   # önündeki âyet numarasıyla (şerhin "6. …" başlığı)
UNIT_MIN = 5                       # eşit adaylar arasında birimden seçim için en az harf (K29.1)
# Şerhin çoğu yerde âyet olarak değil kalıp söz olarak andığı söz -> âyet olarak geçtiği sûreler (K29.1). Kelime-i
# tevhid: baskının lâm-elifi elif diye çözülür ("االهااالله"), iskeleti beş harftir ve kelime sınırı olmadığı için
# başka âyetlerin içinde rastlantıyla geçer (bütün eserde 37 kez; İhlâs 112:1'e 6, Bakara 2:256'ya 3 kez gidiyordu).
NOT_VERSE = {skeleton("االهااالله"): {37, 47}}
SKIP_CODES = set("\xa0\x7f ")


def verse_number(code: str) -> int:
    return int(code[::-1].translate(DIGITS))


# ---------------------------------------------------------------- PDF'ten parçalar

@dataclass
class Tok:
    kind: str            # T (Türkçe), A (Arapça kod), PAGE (basılı sayfa)
    text: str
    newline: bool = False
    indent: bool = False


def _same(a, b) -> bool:
    return all(abs(a[i] - b[i]) < 2.5 for i in range(4))


def tokens(path: Path) -> list[Tok]:
    import fitz
    doc = fitz.open(path)
    out: list[Tok] = []
    for page in doc:
        lines = [l for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])]
        # sayfanın metin kenarı: Türkçe satırların en sık başladığı yer ("Sayfa»1" ve başlıklar kenarı kaydırmasın)
        starts = Counter(round(min(s["bbox"][0] for s in l["spans"])) for l in lines
                         if any(ARABIC_FONT not in s["font"] and s["text"].strip() for s in l["spans"]))
        left = starts.most_common(1)[0][0] if starts else 0
        seen = []
        for line in lines:
            x0 = min(s["bbox"][0] for s in line["spans"])
            parts: list[tuple[str, str]] = []           # satırın parçaları: Türkçe parçalar birleşir ("Meali ", "Ş", "erifi")
            for s in line["spans"]:
                t = s["text"]
                if t.strip() and any(t == u and _same(bb, s["bbox"]) for u, bb in seen):
                    continue
                seen.append((t, s["bbox"]))
                kind = "A" if ARABIC_FONT in s["font"] else "T"
                if parts and parts[-1][0] == kind == "T":
                    parts[-1] = ("T", parts[-1][1] + t)
                else:
                    parts.append((kind, t))
            first = True
            for kind, t in parts:
                if kind == "A":
                    out.append(Tok("A", t))
                    first = False
                    continue
                if first and (m := PAGE_HEAD.match(t)):
                    out.append(Tok("PAGE", m.group(1)))
                    t = t[m.end():]
                    if not t.strip():
                        first = False
                        continue
                if first and PDF_PAGE.match(t):
                    first = False
                    continue
                out.append(Tok("T", t, newline=first, indent=first and x0 >= left + INDENT))
                first = False
    return out


# ---------------------------------------------------------------- çözme tablosu

def load_table() -> dict:
    return json.loads(TABLE_PATH.read_text(encoding="utf-8"))


def decode(codes: str, table: dict) -> str:
    """Kodların harfleri (hareke ve boşluk yok): yalnız yer tespiti için."""
    letters, dia = table["harf"], set(table["hareke"])
    return "".join(letters.get(c, "") for c in codes if c not in dia and c not in SKIP_CODES)


def verse_blocks(stream: str) -> dict[int, str]:
    """Bir sûrenin âyet blokları: âyet numarası -> kodları (işaret âyetin başında çıkar: RTL satır dizilişi)."""
    marks = [(m.start(), m.end(), verse_number(m.group(1))) for m in NUM.finditer(stream)]
    out = {}
    for j, (s, e, n) in enumerate(marks):
        nxt = marks[j + 1][0] if j + 1 < len(marks) else len(stream)
        stop = stream.find("§", e, nxt)
        if j + 1 < len(marks) and marks[j + 1][2] != n + 1:
            continue
        out.setdefault(n, stream[e:stop if stop >= 0 else nxt])
    return out


def _arabic_stream(toks: list[Tok]) -> str:
    out = []
    for t in toks:
        if t.kind == "A":
            out.append(t.text)
        elif t.kind == "T" and t.text.strip():
            out.append("§")
    return re.sub("§+", "§", "".join(out))


_TANZIL_MARKS = re.compile("[ۖ-ۭـٰ]")
_NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def _letters(text: str) -> list[str]:
    return [c.translate(_NORM) for c in _TANZIL_MARKS.sub("", text) if c != " "]


def learn_table(quran: Quran, seed: dict[str, str]) -> dict:
    """Kur'ân'dan çözme tablosu: her sûrenin âyet bloğunun kodları Tanzil'in harekesiz metniyle düzeltme mesafesiyle
    hizalanır, eşleşen kod–harf çiftleri sayılır, tablo yenilenir (6 tur). Ayrılmış âyetlerde harf hatası raporlanır."""
    import random
    pairs = {}
    for n in range(1, 115):
        path = RAW / "pdf" / f"{n}.pdf"
        if not path.exists():
            continue
        blocks = verse_blocks(_arabic_stream(tokens(path)))
        for a, codes in blocks.items():
            if (n, a) in quran.ayahs:
                pairs[(n, a)] = ([c for c in codes if c not in SKIP_CODES and c != "§"],
                                 _letters(quran.ayahs[(n, a)]["text_clean"]))
    keys = sorted(pairs)
    random.Random(0).shuffle(keys)
    test = set(keys[:max(20, len(keys) // 10)])
    tab, dia = dict(seed), {"¤", "¢", "£"}

    def align(x, y):
        n, m = len(x), len(y)
        D = [[0.0] * (m + 1) for _ in range(n + 1)]
        B = [[""] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            D[i][0], B[i][0] = D[i - 1][0] + (0 if x[i - 1] in dia else 1), "d"
        for j in range(1, m + 1):
            D[0][j], B[0][j] = j, "i"
        for i in range(1, n + 1):
            xi = x[i - 1]
            dc = 0 if xi in dia else 1
            for j in range(1, m + 1):
                s = D[i - 1][j - 1] + (0 if tab.get(xi) == y[j - 1] else (0.8 if xi not in tab else 1.2))
                d, ins = D[i - 1][j] + dc, D[i][j - 1] + 1
                if s <= d and s <= ins:
                    D[i][j], B[i][j] = s, "s"
                elif d <= ins:
                    D[i][j], B[i][j] = d, "d"
                else:
                    D[i][j], B[i][j] = ins, "i"
        i, j, out = n, m, []
        while i or j:
            b = B[i][j]
            if b == "s":
                out.append((x[i - 1], y[j - 1]))
                i, j = i - 1, j - 1
            elif b == "d":
                out.append((x[i - 1], None))
                i -= 1
            else:
                j -= 1
        return out

    dropped: set = set()
    for it in range(8):
        if it == 3:                                    # kesilmiş ya da kaymış blok (Türkçe araya girmiş): atılır
            cur = {"harf": tab, "hareke": sorted(dia)}
            dropped = {k for k in keys if k not in test and
                       _lev(decode("".join(pairs[k][0]), cur), "".join(pairs[k][1])) > 0.35 * max(1, len(pairs[k][1]))}
        cnt: dict[str, Counter] = defaultdict(Counter)
        for k in keys:
            if k in test or k in dropped:
                continue
            x, y = pairs[k]
            if len(x) * len(y) > 40000:
                continue
            for c, l in align(x, y):
                cnt[c][l] += 1
        new = {c: ctr.most_common(1)[0][0] for c, ctr in cnt.items()
               if ctr.most_common(1)[0][0] is not None and ctr.most_common(1)[0][1] >= 2}
        dia = {c for c, ctr in cnt.items() if ctr[None] / sum(ctr.values()) > 0.7 and sum(ctr.values()) >= 5
               and c not in seed} | {"¤", "¢", "£"}
        tab = {**{c: l for c, l in seed.items() if c not in new}, **new}
    table = {"harf": tab, "hareke": sorted(dia)}
    err = tot = 0
    test = {k for k in test if _lev(decode("".join(pairs[k][0]), table), "".join(pairs[k][1]))
            <= 0.35 * max(1, len(pairs[k][1]))} if test else test      # ölçü de kesilmiş bloklar olmadan
    for k in test:
        x, y = pairs[k]
        d = decode("".join(x), table)
        err += _lev(d, "".join(y))
        tot += len(y)
    table["olcum"] = {"cift": len(pairs), "atilan": len(dropped), "ayrilmis": len(test),
                      "harf_hatasi": round(err / max(1, tot), 4)}
    return table


def _lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# Başlangıç: Model 1 ve elle bakılmış güvenilir ünsüzler (2026-12-01, `learn_table` yeniden öğrenir)
SEED = {"h": "د", "y": "ح", "z": "ح", "×": "ك", "Ø": "ك", "È": "ع", "Ç": "ع", "Ô": "ق", "Ó": "ق", "Õ": "ق", "c": "خ",
        "d": "خ", "õ": "ء", "x": "ص", "s": "ش", "t": "ش", "u": "ج", "v": "ج", "q": "ث", "Ï": "ف", "1": "ف", "l": "ر",
        "k": "ر", "p": "س", "á": "م", "ß": "م", "ã": "ن", "ä": "ن", "å": "ن", "æ": "ن", "ë": "و", "ì": "و", "é": "ه",
        "è": "ه", "ç": "ه", "2": "ب", "Ü": "ل", "Û": "ل", "a": "ا", "b": "ا", "ò": "ه", "î": "ي", "í": "ي", "m": "ت",
        "n": "ت", "g": "د"}


# ---------------------------------------------------------------- Kur'ân'da yer bulmak

class QuranFinder:
    """Çözülmüş harflerin (iskelet) Kur'ân'daki yeri: önce birimin kendi âyetlerinde, sonra bütün Kur'ân'da (3'lü
    harf dizisi dizini, en iyi adaylar yarı-global düzeltme mesafesiyle)."""

    def __init__(self, quran: Quran) -> None:
        self.quran = quran
        self.skel = {k: skeleton(v["text_clean"]) for k, v in quran.ayahs.items()}
        self.index: dict[str, set] = defaultdict(set)
        for k, s in self.skel.items():
            for i in range(len(s) - 2):
                self.index[s[i:i + 3]].add(k)

    @staticmethod
    def _semi(s: str, t: str) -> float:
        """s'nin t içindeki en iyi yerine benzerliği (1 - düzeltme / uzunluk)."""
        prev = [0] * (len(t) + 1)
        for i in range(1, len(s) + 1):
            cur = [i] + [0] * len(t)
            for j in range(1, len(t) + 1):
                cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (s[i - 1] != t[j - 1]))
            prev = cur
        return 1 - min(prev) / len(s)

    def _span(self, s: str, k: tuple[int, int]) -> tuple[float, tuple[int, int, int]]:
        """Adayın âyetinden başlayan 1–8 âyetlik pencerelerin en iyisi: (benzerlik, (sûre, ilk, son))."""
        best = (0.0, (k[0], k[1], k[1]))
        text = ""
        for n in range(8):
            key = (k[0], k[1] + n)
            if key not in self.skel:
                break
            text += self.skel[key]
            score = self._semi(s, text) - 0.01 * n          # eşit benzerlikte kısa pencere
            if score > best[0]:
                best = (score, (k[0], k[1], k[1] + n))
            if len(text) > 1.3 * len(s) + 20:
                break
        return best

    def find(self, letters: str, sura: int, hint: int | None = None,
             near: tuple[set, ...] = (), unit: set = frozenset()) -> tuple[int, int, int] | None:
        """(sûre, ilk âyet, son âyet) ya da None. `hint`: önündeki "6." numarası (birimin âyet başlığı). `near`:
        eşit puanlı adaylar arasında seçim için âyet kümeleri, dardan genişe (şerhin işlediği âyet, aynı paragrafta
        çözülmüş adresler); `unit`: birimin âyetleri (en geniş küme, yalnız birebir ve uzunca sözde)."""
        s = skeleton(letters)
        if hint and (sura, hint) in self.skel and len(s) >= 2:
            if self._semi(s, self.skel[(sura, hint)]) >= HINT_SCORE:
                return (sura, hint, hint)
        if len(s) < OWN_MIN or sura not in NOT_VERSE.get(s, (sura,)):
            return None
        grams = [s[i:i + 3] for i in range(len(s) - 2)] or [s]
        own = Counter(k for g in grams for k in self.index.get(g, ()) if k[0] == sura)
        keys = {k for k, _ in own.most_common(5)}
        scored = sorted((self._span(s, k) for k in keys), reverse=True)
        if scored and scored[0][0] >= OWN_SCORE:
            # K29.1 (B18.2): sûrede eşik geçildiyse yakın âyetler de puanlanır (yalnız en çok ortak üçlüsü olan beş
            # âyet bakılıyordu, birimdeki birebir âyet dışarıda kalabiliyordu: Yâsîn 36:36 "مما لا يعلمون"). Sûrede eşik
            # geçilmediyse eklenmez: bütün Kur'ân'daki birebir adresin yerine birimdeki yaklaşık eşleşme geçmesin.
            # Birim geniştir (40 âyete kadar) ve iskeletin kelime sınırı yoktur ("لا إله إلا الله" Bakara 2:256'nın
            # içinde de geçer): birim yalnız en az UNIT_MIN harflik sözde ve birebir eşleşmede kullanılır.
            wide = unit if len(s) >= UNIT_MIN else set()
            near_keys = {k for k in own if any(k[1] in v for v in near)}
            unit_keys = {k for k in own if k[1] in wide} - near_keys - keys
            if more := (near_keys | unit_keys) - keys:
                scored = sorted(scored + [self._span(s, k) for k in more], reverse=True)
            exact = scored[0][0] >= 1 - 1e-9
            tied = {x[1] for x in scored if scored[0][0] - x[0] < 1e-9}
            if len(tied) == 1:
                if (sura, scored[0][1][1]) in unit_keys and not exact:
                    return None                              # yalnız birimden gelen yaklaşık eşleşme
                return scored[0][1]
            # Aynı söz birden çok âyette (çoğu kısa kalıp söz). Dardan genişe: önündeki numara, şerhin işlediği âyet,
            # aynı paragrafta çözülmüş adresler, birimin âyetleri (birebirse); ilk kümede tek aday varsa o, birden çok
            # varsa ya da hiçbirinde yoksa adres verilmez (eskiden en büyük âyet numarası seçiliyordu). Önceki blok
            # bakılmaz: örneklemde yarısında yanlış âyeti seçti.
            for verses in ({hint} if hint else set(), *near, wide if exact else set()):
                inside = [t for t in tied if any(a in verses for a in range(t[1], t[2] + 1))]
                if len(inside) == 1:
                    return inside[0]
                if inside:
                    return None
            return None
        if len(s) < SHORT_MIN:
            return None
        hits = Counter(k for g in grams for k in self.index.get(g, ()))
        scored = sorted((self._span(s, k) for k, _ in hits.most_common(6)), reverse=True)
        if not scored:
            return None
        need = ANY_SCORE if len(s) >= ANY_MIN else SHORT_SCORE
        if scored[0][0] >= need and (len(scored) == 1 or scored[0][0] - scored[1][0] >= 0.05
                                     or scored[0][1][:2] == scored[1][1][:2]):
            return scored[0][1]
        return None


# ---------------------------------------------------------------- yapı

@dataclass
class Report:
    suras: int = 0
    units: int = 0
    paragraphs: int = 0
    arabic: int = 0
    found_own: int = 0
    found_any: int = 0
    unreadable: int = 0
    ornaments: int = 0
    missing: list = field(default_factory=list)
    fixed: dict = field(default_factory=dict)          # sûre -> bozuk kodlu harflerin karşılığı


def _ref(sura: int, a: int, b: int | None = None) -> str:
    return f"{SURA_NAMES[sura - 1]} Sûresi, {sura}:{a}" + (f"-{b}" if b and b != a else "")


def parse_sura(sura: int, toks: list[Tok], quran: Quran, table: dict, finder: QuranFinder, report: Report) -> list:
    """Sûrenin öğeleri: ("para", text, page, indent) | ("block", [numaralar], page) | ("meal", page)."""
    items, buf, para, page = [], [], [], None
    after_arabic = False
    unit: set = set()                                   # birimin bloğunun âyetleri (K29.1)
    current: set = set()                                # şerhin işlediği âyet: metindeki son "34." (K29.1)

    def commented(text: str) -> None:
        # şerh âyete numarasıyla girer ("34. «…»"), paragrafın ortasında da; numara birimin âyetlerinden olmalı
        for m in re.finditer(r"(?:^|\s)(\d{1,3})\s*\.\s", text):
            if int(m.group(1)) in unit:
                current.clear()
                current.add(int(m.group(1)))

    def resolved(text: str) -> set:
        """Paragrafta bu sûreden yazılmış adreslerin âyetleri."""
        return {a for m in re.finditer(rf"Sûresi, {sura}:(\d+)(?:-(\d+))?\]", text)
                for a in range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)}

    def flush_arabic():
        if not buf:
            return
        codes = "".join(buf)
        buf.clear()
        nums = [verse_number(m.group(1)) for m in NUM.finditer(codes)]
        # âyet bloğu: numara işaretli ve (birden çok işaret ya da paragrafın başında); metnin içindeki alıntı değil
        if nums and len(decode(NUM.sub("", codes), table)) >= 6 and (len(nums) >= 2 or not para):
            flush_para()
            items.append(("block", sorted(set(nums)), page))
            unit.clear()
            unit.update(nums)
            current.clear()
            return
        letters = decode(codes, table)
        report.arabic += 1
        if len(letters) < MIN_LETTERS:
            report.ornaments += 1
            return
        prev = "".join(s for s, _ in para)
        m = re.search(r"(\d{1,3})\s*\.\s*$", prev)
        commented(prev)
        hit = finder.find(letters, sura, int(m.group(1)) if m else None, (set(current), resolved(prev)), unit)
        if hit:
            report.found_own += 1
            para.append((f"[{_ref(*hit)}]", False))
        else:
            report.unreadable += 1
            para.append((UNREADABLE, False))

    def flush_para():
        if para:
            items.append(("para", "".join(t for t, _ in para), page, para[0][1]))
            para.clear()

    for t in toks:
        if t.kind == "PAGE":
            page = int(t.text)
            continue
        if t.kind == "A":
            buf.append(t.text)
            after_arabic = True
            continue
        if not t.text.strip() and not buf:
            continue
        flush_arabic()
        if t.newline and MEAL.match(t.text):
            flush_para()
            items.append(("meal", page))
            continue
        prev_text = "".join(s for s, _ in para).rstrip()
        if (t.newline and t.indent and para and not after_arabic
                and prev_text.endswith((".", ":", "!", "?", "»", "\"", ")", "-", "…"))):
            flush_para()
        after_arabic = False
        sep = " " if t.newline and para and not para[-1][0].endswith(" ") else ""
        para.append((sep + t.text, t.newline and t.indent))
    flush_arabic()
    flush_para()
    return items


_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f]")
_WORD = re.compile(r"[^\W\d_]+|[\x00-\x08\x0b-\x1f]")
_TR_LETTERS = "ışğiİŞĞçöüÇÖÜâîû"
_TR_LOWER = str.maketrans({"İ": "i", "I": "ı"})


def _tr_lower(s: str) -> str:
    """Türkçe küçük harf (Python'un `lower()`'ı İ ve I'yı yanlış çevirir)."""
    return s.translate(_TR_LOWER).lower()


def _control_map(toks: list[Tok], vocab: Counter) -> dict[str, str]:
    """Bazı sûrelerde Türkçe harfler kontrol karakteri olarak gelir ve kodu sûreden sûreye değişir ("Meali \x02erifi"):
    her karakter için harf, temiz sûrelerin kelime dağarcığında en çok bilinen kelime üreteniyle seçilir."""
    words = [w for t in toks if t.kind == "T" for w in re.findall(r"[^\s\d.,;:!?«»()\"'-]+", t.text) if _CONTROL.search(w)]
    chars = Counter(c for w in words for c in w if _CONTROL.match(c))
    out = {}
    for ch, _ in chars.most_common():
        best, score = None, 0
        for cand in _TR_LETTERS:
            s = sum(1 for w in words if ch in w and vocab.get(_tr_lower(w.replace(ch, cand)), 0) > 0)
            if s > score:
                best, score = cand, s
        if best and score >= 3:
            # büyük harf mi: kelime başında ve ardı küçük harfle ("\x02erifi" -> Şerifi)
            starts = [w for w in words if w.startswith(ch) and len(w) > 2 and w[1].islower()]
            inside = [w for w in words if ch in w[1:]]
            upper = {"ı": "I", "i": "İ", "ş": "Ş", "ğ": "Ğ", "ç": "Ç", "ö": "Ö", "ü": "Ü"}
            if best in upper and len(starts) > 4 * len(inside):
                best = upper[best]
            out[ch] = best
    return out


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def build(work) -> tuple[Book, Report]:
    quran = Quran.load()
    table = load_table()
    finder = QuranFinder(quran)
    report = Report()
    book = Book(work.slug, work.title, {"group": str(work.group), "language": work.language,
                                        "source": {"site": str(work.source.site), "book": work.source.book}})
    book.notes.append({"node_id": book.root.id, "after": None, "text": NOTE})
    all_toks = {s: tokens(RAW / "pdf" / f"{s}.pdf") for s in range(1, 115) if (RAW / "pdf" / f"{s}.pdf").exists()}
    vocab = Counter(w for toks in all_toks.values() for t in toks if t.kind == "T" and not _CONTROL.search(t.text)
                    for w in _WORD.findall(_tr_lower(t.text)))
    for sura in range(1, 115):
        if sura not in all_toks:
            report.missing.append(sura)
            continue
        toks = all_toks[sura]
        if fix := _control_map(toks, vocab):         # bozuk kodlu Türkçe harfler (sûreye özgü)
            report.fixed[sura] = fix
            for t in toks:
                if t.kind == "T":
                    t.text = t.text.translate(str.maketrans(fix))
        items = parse_sura(sura, toks, quran, table, finder, report)
        report.suras += 1
        sura_node = book.add_node(book.root, str(sura), f"{SURA_NAMES[sura - 1]} Sûresi", number=sura)
        # birimler: "Meali Şerifi"den hemen önceki âyet blokları
        starts = []
        for i, it in enumerate(items):
            if it[0] == "meal":
                j = i - 1
                nums = []
                while j >= 0 and items[j][0] == "block":
                    nums = items[j][1] + nums
                    j -= 1
                if nums:
                    starts.append((j + 1, min(nums), max(nums)))
        node, last_end = sura_node, 0
        bounds = {s: (a, b) for s, a, b in starts}
        for i, it in enumerate(items):
            if i in bounds:
                a, b = bounds[i]
                if a <= last_end:                      # baskının aynı âyeti yeniden basması: önceki birimde kalır
                    a = last_end + 1
                if a > b:
                    a = b
                last_end = max(last_end, b)
                local = f"{a}" if a == b else f"{a}-{b}"
                node = book.add_node(sura_node, local, f"آية {a}" if a == b else f"الآيات {a} الى {b}")
                node.extra["verses"] = {"sura": sura, "start": a, "end": b}
                report.units += 1
            kind = it[0]
            if kind == "block":
                nums, page = it[1], it[2]
                rec = book.add_paragraph(node, "ayah", Text(f"[{_ref(sura, nums[0], nums[-1])}]"),
                                         verses=f"quran:{sura}:{nums[0]}" + (f"-{nums[-1]}" if nums[-1] != nums[0] else ""))
                if page:
                    rec["printed"] = {"page": page}
            elif kind == "meal":
                rec = book.add_paragraph(node, "paragraph", Text("Meâl-i Şerîf"), center=True)
            else:
                text = _clean(it[1])
                if not text:
                    continue
                rec = book.add_paragraph(node, "paragraph", Text(text))
                if it[2]:
                    rec["printed"] = {"page": it[2]}
                report.paragraphs += 1
    return book, report


NOTE = ("Kaynak: archive.org `ElmaliliKuranTefsiri` (Mürşit 3.2 metni; Eser Neşriyat 1979 baskısının sayfaları). "
        "Baskının Arapçası eski bir yazı tipinin kodlarıyla duruyor: metne çözülerek yazılmadı. Kur'ân'da yeri "
        "bulunan Arapça parçanın yerinde âyetin adresi durur (metni get_ayah'tan), bulunamayanın yerinde "
        "\"[Arapça: çözülemedi]\". Âyet blokları birimin başında adresleriyle (`ayah`).")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tablo")
    a = ap.parse_args()
    if a.cmd == "tablo":
        table = learn_table(Quran.load(), SEED)
        TABLE_PATH.write_text(json.dumps(table, ensure_ascii=False, indent=0), encoding="utf-8")
        print(TABLE_PATH, table["olcum"])


if __name__ == "__main__":
    main()
