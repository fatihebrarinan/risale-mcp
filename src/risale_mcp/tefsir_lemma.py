"""Tefsirin lemma katmanı (A6.3, kullanıcının kararları 2026-12-01): bir âyet biriminin hangi parçalarının âyetin hangi
sözünü şerh ettiği.

Klasik tefsir âyeti söz söz şerh eder: müfessir âyetin bir sözünü anar (lemma), ardından onu açıklar; klasik atıf da
böyledir ("عند قوله تعالى …"). Kimlik bu katmana dayanmaz (kimlik yalnız kaynağın yapısından gelir): katman yöntemini
ve güvenini taşır, tespit iyileştikçe değişir, kimliklere dokunmaz. `build_db` tefsir eserlerinde her kurulumda
hesaplar (`tefsir_lemmas` tablosu); `get_lemma` aracı (iç araç, `server.INTERNAL_TOOLS`) buradan okur.

**Kelime adresi:** âyetin kelimeleri Tanzil'in harekesiz metninin (`text_clean`) boşluklarından, 1'den: 2:3'ün 1.
kelimesi "الذين". Adres `2:3:2-3` (2:3'ün 2.–3. kelimesi).

**Tespit:** birimin parçaları sırayla okunur; bir parça âyetin bir sözüyle açılıyorsa (iskelet eşleşmesi,
`quran.skeleton`; baştaki "قوله تعالى" gibi anma sözleri atlanır) o parça bir lemmanın başıdır, ardından gelen parçalar
bir sonraki lemmaya kadar onun şerhidir. Birimin ilk lemmasından önceki parçalar "âyetin geneli"dir (`genel`).
- **güven:** `yuksek` lemma baskının ayracında ("{…}"; Taberî, Ebüssuûd, Nesefî, Celâleyn, İbn Kesîr, ed-Dürr);
  `orta` en az iki kelime eşleşiyor; `dusuk` tek kelime (en az üç harfli iskelet, sık kelime değil).
- **sıra:** lemmalar âyetin içinde ileri gider; bir önceki lemmanın başından geriye düşen eşleşme lemma sayılmaz
  (müfessir sonra bir kelimeye geri dönerse o şerh önceki lemmanın içinde kalır).
- Rivayet tefsirlerinde (Taberî, ed-Dürr) şerh çoğu zaman lemma değil "القول في تأويل قوله تعالى" başlığı ve senetle
  açılır; birimin bütünü tek lemmaya düşebilir. Bu bir hata değil, eserin düzenidir.

    uv run python -m risale_mcp.tefsir_lemma olc [eser…]      # kapsam ve güven: data/interim/tefsir/lemma/olcum.md
    uv run python -m risale_mcp.tefsir_lemma orneklem         # okuma için örneklem (her eserden 10 lemma)
"""

from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

from risale_mcp.paths import ROOT
from risale_mcp.quran import Quran, skeleton

OUT = ROOT / "data" / "interim" / "tefsir" / "lemma"
HEAD_WORDS = 14                      # parçanın başından lemma için bakılan kelime
_MENTION = {skeleton(w) for w in ("قوله", "وقوله", "تعالى", "عز", "وجل", "جل", "سبحانه", "وعلا", "وقوله تعالى")}
# tek kelimelik lemma olamayacak sık kelimeler (iskelet)
_COMMON = {skeleton(w) for w in ("الله", "من", "في", "إن", "أن", "ما", "لا", "على", "إلى", "الذين", "هو", "هم", "كان",
                                 "قال", "قالوا", "ذلك", "هذا", "التي", "الذي", "لهم", "لكم", "ثم", "إذا", "لم", "عن",
                                 "به", "بما", "كل", "منهم", "إنا", "إنه", "قد", "بل", "أو", "يا", "أيها", "ربك", "ربهم")}
_NOTE_PART = re.compile(r"/[hs]\d+/")
_BRACE = re.compile(r"\{([^{}]{1,300})\}")


def verse_words(quran: Quran, sura: int, start: int, end: int) -> list[tuple[int, int, str, str]]:
    """Birimin âyetlerinin kelimeleri: (âyet, kelime no, kelime, iskelet)."""
    out = []
    for a in range(start, end + 1):
        ayah = quran.ayahs.get((sura, a))
        if not ayah:
            continue
        for i, w in enumerate(ayah["text_clean"].split(), 1):
            out.append((a, i, w, skeleton(w)))
    return out


_CITED = re.compile(r"\s*\[([^\]:]{2,25}):\s*(\d+)")      # ayraçtan sonra baskının künyesi: "[المائدة: 47]"
_SURA_BY_NAME: dict[str, int] = {}


def _cited_verse(after: str, quran: Quran) -> tuple[int, int] | None:
    """Ayraçtan hemen sonraki künyenin âyeti (Taberî, İbn Kesîr: "{…} [المائدة: 47]"), yoksa None."""
    m = _CITED.match(after)
    if not m:
        return None
    if not _SURA_BY_NAME:
        for s in quran.data["suras"]:
            _SURA_BY_NAME[skeleton(s["name_ar"])] = s["number"]
    n = _SURA_BY_NAME.get(skeleton(m.group(1)))
    return (n, int(m.group(2))) if n else None


def _head(text: str, quran: Quran | None = None) -> tuple[list[str], bool, tuple[int, int] | None]:
    """Parçanın başındaki kelimeler (iskelet, anma sözleri atlanmış), lemmanın ayraçta olup olmadığı ve ayraçtan sonra
    künye varsa onun âyeti."""
    stripped = text.lstrip(" \t(«\"'*-")
    braced, cited = False, None
    m = _BRACE.match(stripped) or (_BRACE.search(stripped[:60]) if stripped[:60].count("{") else None)
    if m and len(stripped[:m.start()].split()) <= 3:
        words = [skeleton(w) for w in m.group(1).split()]
        braced = True
        cited = _cited_verse(stripped[m.end():m.end() + 40], quran) if quran is not None else None
    else:
        words = [skeleton(w) for w in stripped.split()[:HEAD_WORDS]]
    words = [w for w in words if w]
    while words and words[0] in _MENTION:
        words.pop(0)
    return words, braced, cited


def _match(head: list[str], verse: list[tuple[int, int, str, str]], floor: int) -> tuple[int, int] | None:
    """Başın âyette eşleştiği en uzun ardışık dizi: (ilk kelimenin âyetteki sırası, uzunluk); `floor`dan geride değil."""
    best = None
    skel = [v[3] for v in verse]
    for s in range(max(0, floor), len(skel)):
        k = 0
        while k < len(head) and s + k < len(skel) and skel[s + k] and head[k] == skel[s + k]:
            k += 1
        if k and (best is None or k > best[1]):
            best = (s, k)
    return best


def unit_lemmas(sura: int, start: int, end: int, parts: list[dict], quran: Quran) -> list[dict]:
    """Bir birimin lemma grupları: [{first, last, genel | (vs, ve, words, text, guven, yontem)}]."""
    verse = verse_words(quran, sura, start, end)
    if not verse or not parts:
        return []
    groups: list[dict] = []
    floor = 0
    for p in parts:
        head, braced, cited = _head(p["text"], quran)
        hit = _match(head, verse, floor) if head else None
        if cited and not (cited[0] == sura and start <= cited[1] <= end):
            hit = None                               # başka âyetin alıntısı (künyesi var): lemma değil
        ok = False
        if hit:
            s, k = hit
            single = verse[s][3]
            if braced:
                ok, conf = True, "yuksek"
            elif k >= 2:
                ok, conf = True, "orta"
            elif len(single) >= 3 and single not in _COMMON and head and head[0] == single:
                ok, conf = True, "dusuk"
        if ok:
            s, k = hit
            a1, w1 = verse[s][0], verse[s][1]
            a2, w2 = verse[s + k - 1][0], verse[s + k - 1][1]
            groups.append({"first": p["id"], "last": p["id"], "ayah_start": a1, "word_start": w1, "ayah_end": a2,
                           "word_end": w2, "text": " ".join(v[2] for v in verse[s:s + k]), "guven": conf,
                           "yontem": "ayrac" if braced else "alinti"})
            floor = s
        elif groups:
            groups[-1]["last"] = p["id"]
        else:
            groups.append({"first": p["id"], "last": p["id"], "genel": True})
    return groups


def book_lemmas(book: dict, quran: Quran) -> list[dict]:
    """Eserin bütün lemma grupları; her kayıt `node_id`, `sura` taşır."""
    by_node: dict[str, list[dict]] = {}
    for s in book["sentences"]:
        if not _NOTE_PART.search(s["id"]):         # hâşiye ve şerh cümleleri lemma değildir
            by_node.setdefault(s["node_id"], []).append(s)
    out = []
    for node in book["outline"]:
        v = node.get("verses")
        if not v:
            continue
        for g in unit_lemmas(v["sura"], v["start"], v["end"], by_node.get(node["id"], []), quran):
            out.append({"node_id": node["id"], "sura": v["sura"], **g})
    return out


def measure(works: list[str]) -> str:
    from risale_mcp.catalog import get_work
    quran = Quran.load()
    lines = ["# Tefsirin lemma katmanı: ölçüm (A6.3)", "",
             "Parça payı: lemmaya bağlı parçaların (lemma başı ve şerhi) birimdeki bütün parçalara oranı. Güven: lemma "
             "başlarının dağılımı (`yuksek` ayraçta, `orta` en az iki kelime, `dusuk` tek kelime).", "",
             "| Eser | Birim | Lemmalı birim | Lemma | Parça payı | yüksek | orta | düşük |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for w in works:
        book = json.loads(get_work(w).book_path.read_text(encoding="utf-8"))
        groups = book_lemmas(book, quran)
        order = {s["id"]: i for i, s in enumerate(book["sentences"])}
        units = {n["id"] for n in book["outline"] if n.get("verses")}
        with_lemma = {g["node_id"] for g in groups if not g.get("genel")}
        covered = total = 0
        for g in groups:
            n = order[g["last"]] - order[g["first"]] + 1
            total += n
            covered += 0 if g.get("genel") else n
        conf = Counter(g["guven"] for g in groups if not g.get("genel"))
        lemmas = sum(conf.values())
        lines.append(f"| {w} | {len(units)} | {len(with_lemma)} (%{100 * len(with_lemma) / max(1, len(units)):.0f}) | "
                     f"{lemmas} | %{100 * covered / max(1, total):.0f} | {conf['yuksek']} | {conf['orta']} | "
                     f"{conf['dusuk']} |")
        print(lines[-1], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "olcum.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("olc")
    p.add_argument("eser", nargs="*")
    a = ap.parse_args()
    if a.cmd == "olc":
        from risale_mcp.catalog.tefsir import TEFSIR_WORKS
        measure(a.eser or [w.slug for w in TEFSIR_WORKS])


if __name__ == "__main__":
    main()
