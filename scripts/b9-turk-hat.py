"""B9: risaleoku'nun Türk hattını (`turk.json`) Tanzil'in Medine metniyle (`quran.json`) karşılaştırır.

Diyanet'in metni toplu indirilmez (Başkanlığın reddi, 2026-11-12); karşılaştırma Tanzil'e karşıdır. Üç ölçü:
1. Karakter envanteri: yalnız Türk hattında geçen karakterler ve geçtikleri âyetler.
2. Durak işaretleri: aynı harf iskeleti konumunda Türk hattının ve Medine'nin işareti (çapraz tablo).
3. Harekeler: iskeletteki her harfin harekesi ve şeddesi iki metinde.

    uv run python scripts/b9-turk-hat.py     # data/interim/b9/karsilastirma.md

Rapor: docs/b9-turk-hatti.md.
"""
from __future__ import annotations

import collections
import json
import re
import sys
import unicodedata as ud
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from risale_mcp import paths  # noqa: E402
from risale_mcp.quran import skeleton  # noqa: E402

TURK = paths.DATA_DIR / "library" / "kuran" / "turk.json"
QURAN = paths.DATA_DIR / "library" / "kuran" / "quran.json"
OUT = paths.DATA_DIR / "interim" / "b9" / "karsilastirma.md"

TURK_MARKS = "ۖۗۘۙۚۛۜ۠ۢ۟۔"
MEDINE_MARKS = "ۖۗۘۙۚۛ"
VOWEL = {"َ": "a", "ً": "an", "ِ": "i", "ٍ": "in", "ُ": "u", "ٌ": "un",
         "۪": "i", "ٖ": "i", "۫": "u", "ٗ": "u", "ٰ": "a"}


def cp(text: str) -> str:
    return " ".join(f"U+{ord(c):04X}" for c in text) if text else "—"


def ayahs():
    turk = json.loads(TURK.read_text(encoding="utf-8"))["suras"]
    for sura in json.loads(QURAN.read_text(encoding="utf-8"))["suras"]:
        for a in sura["ayahs"]:
            yield f"{sura['number']}:{a['ayah']}", turk[str(sura["number"])][a["ayah"] - 1] or "", a["text"]


def marks(text: str, chars: str) -> tuple[dict[int, str], int]:
    out: dict[int, str] = {}
    n = 0
    for ch in text:
        if ch in chars:
            out[n] = out.get(n, "") + ch
        elif skeleton(ch):
            n += 1
    return out, n


def vowels(text: str) -> list[tuple[str, str]]:
    out, cur = [], None
    for ch in text:
        if skeleton(ch):
            if cur:
                out.append(cur)
            cur = [skeleton(ch), set()]
        elif ud.category(ch).startswith("L") or ch == " ":
            if cur:
                out.append(cur)
            cur = None
        elif cur is not None:
            if ch in VOWEL:
                cur[1].add(VOWEL[ch])
            elif ch == "ّ":
                cur[1].add("~")
    if cur:
        out.append(cur)
    return [(letter, "".join(sorted(v))) for letter, v in out]


def main() -> None:
    rows = list(ayahs())
    lines = ["# B9: Türk hattı (risaleoku) ile Medine metni (Tanzil)", ""]

    # 1. Karakter envanteri
    ct, cm = collections.Counter(), collections.Counter()
    for _, t, m in rows:
        ct.update(t)
        cm.update(m)
    lines += ["## 1. İşaret karakterleri", "", "| Kod | Unicode adı | Türk | Medine |", "|---|---|---:|---:|"]
    for c in sorted(set(ct) | set(cm)):
        if ud.category(c).startswith("L") and ct[c] > 2000 and cm[c] > 2000:
            continue
        if c == " ":
            continue
        lines.append(f"| U+{ord(c):04X} | {ud.name(c, '?')} | {ct[c]} | {cm[c]} |")
    odd = re.compile("[٠-٩ښ۔‌‪‬]")
    lines += ["", "Yalnız Türk hattında geçen ve gösterimi bozanlar (rakam, ښ, ۔, görünmez işaretler):", ""]
    for ref, t, _ in rows:
        found = odd.findall(t)
        if found:
            i = odd.search(t).start()
            lines.append(f"- {ref} {cp(''.join(sorted(set(found))))}: `…{t[max(0, i - 20):i + 12]}…`")

    # 2. Durak işaretleri
    table, examples = collections.Counter(), collections.defaultdict(list)
    for ref, t, m in rows:
        tm, tn = marks(t, TURK_MARKS)
        mm, _ = marks(m, MEDINE_MARKS)
        for p in set(tm) | set(mm):
            key = (tm.get(p, ""), mm.get(p, "") or ("âyet sonu" if p == tn else ""))
            table[key] += 1
            if len(examples[key]) < 3:
                examples[key].append(ref)
    lines += ["", "## 2. Durak işaretleri (aynı iskelet konumunda)", "",
              "| Türk | Medine | Sayı | Örnek |", "|---|---|---:|---|"]
    for (a, b), n in table.most_common():
        lines.append(f"| {cp(a)} | {b if b == 'âyet sonu' else cp(b)} | {n} | {', '.join(examples[(a, b)])} |")

    # 3. Harekeler
    diff, ex, total = collections.Counter(), collections.defaultdict(list), 0
    for ref, t, m in rows:
        a, b = vowels(t), vowels(m)
        if [x for x, _ in a] != [x for x, _ in b]:
            continue
        for (letter, va), (_, vb) in zip(a, b):
            total += 1
            if va != vb:
                diff[(va or "0", vb or "0")] += 1
                if len(ex[(va or "0", vb or "0")]) < 6:
                    ex[(va or "0", vb or "0")].append(f"{ref} {letter}")
    lines += ["", "## 3. Harekeler (iskeletteki harf başına; ~ şedde, 0 harekesiz)", "",
              f"{total} harf, {sum(diff.values())} fark.", "", "| Türk | Medine | Sayı | Örnek |", "|---|---|---:|---|"]
    for (a, b), n in diff.most_common():
        lines.append(f"| {a} | {b} | {n} | {'; '.join(ex[(a, b)])} |")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
