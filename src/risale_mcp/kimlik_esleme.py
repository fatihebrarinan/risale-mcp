"""Cümle kimliklerinin yeniden verilmesi ve eski kimliklerin kalıcı eşlemesi (A6, kullanıcının kararı 2026-12-01).

Tefsir eserlerinin cümleleri A6'da baştan numaralandı (yazıcı baskının paragrafını korur, lemma ve söz başları yeni
cümle açar). Eski kimlikler D5 yayın dosyalarında, sohbet geçmişinde, paylaşımlarda ve dışarıdaki sohbetlerde
yaşıyor: hiçbiri kırılmasın diye her eski kimlik, metnin aynı yerini kaplayan yeni cümleye ya da aralığa eşlenir.
Eşleme silinmez, depoda durur (`books/kimlik_eslemesi/<ad>/<eser>.json.gz`), `build_db` `sentence_aliases`
tablosuna yükler, araçlar eski kimliği sessizce çözer (`library.Library._sentence`, `passage`).

Yöntem (mekanik, metin değişmediği için): eski ve yeni cümleler kitap sırasıyla, boşlukları atılmış tek bir karakter
dizisine dizilir; eski her cümlenin metni yeni dizide bir önceki eşleşmenin ardından aranır, kapladığı aralık yeni
cümlelerden hangilerine düşüyorsa o aralığa eşlenir. Bulunamayan eski cümle (çoğu artık cümle sayılmayan âyet satırı:
A6.2'de birimine dönen "(57)" satırı) kendinden sonraki ilk yeni cümleye eşlenir ve `yaklasik` sayılır.

    uv run python -m risale_mcp.kimlik_esleme kur <ad> <eski klasör> <eser…>   # eşleme dosyaları ve rapor
"""

from __future__ import annotations

import argparse
import bisect
import gzip
import json
from pathlib import Path

from risale_mcp.paths import ROOT

MAPS_DIR = Path(__file__).parent / "books" / "kimlik_eslemesi"
REPORTS_DIR = ROOT / "data" / "manifest" / "kimlik-eslemesi"


def _squeeze(text: str) -> str:
    return "".join(text.split())


def _main_sentences(book: dict) -> list[dict]:
    return [s for s in book["sentences"]]


def build_map(old: dict, new: dict) -> tuple[dict[str, str], dict]:
    """Eski kimlik -> yeni kimlik ya da "ilk..son" (yalnız değişenler) ve sayım."""
    new_sents = _main_sentences(new)
    starts, stream = [], []
    pos = 0
    for s in new_sents:
        t = _squeeze(s["text"])
        starts.append(pos)
        stream.append(t)
        pos += len(t)
    stream_s = "".join(stream)
    new_ids = [s["id"] for s in new_sents]
    new_set = set(new_ids)
    out, stat = {}, {"eski": 0, "ayni": 0, "tek": 0, "aralik": 0, "yaklasik": 0}
    cursor = 0
    for s in _main_sentences(old):
        stat["eski"] += 1
        t = _squeeze(s["text"])
        i = stream_s.find(t, cursor) if t else -1
        if i < 0 or i - cursor > 200000:         # çok uzaktaki eşleşme yanlış olur: yaklaşık
            k = min(bisect.bisect_left(starts, cursor), len(new_ids) - 1)
            out[s["id"]] = new_ids[k]
            stat["yaklasik"] += 1
            continue
        j = i + len(t)
        first = bisect.bisect_right(starts, i) - 1
        last = bisect.bisect_right(starts, j - 1) - 1
        cursor = j
        a, b = new_ids[first], new_ids[last]
        target = a if a == b else f"{a}..{b.rsplit('/', 1)[1] if a.rsplit('/', 1)[0] == b.rsplit('/', 1)[0] else b}"
        if target == s["id"] and s["id"] in new_set and new_sents[first]["text"] == s["text"]:
            stat["ayni"] += 1
            continue
        out[s["id"]] = target
        stat["tek" if a == b else "aralik"] += 1
    return out, stat


def map_path(name: str, work: str) -> Path:
    return MAPS_DIR / name / f"{work}.json.gz"


def write_map(name: str, work: str, mapping: dict[str, str], stat: dict, note: str) -> Path:
    path = map_path(name, work)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"sema": 1, "eser": work, "ad": name, "not": note, "sayim": stat, "esleme": mapping}
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    return path


def load_all(works: set[str] | None = None) -> list[tuple[str, str, str, str]]:
    """Bütün eşlemeler (eski, yeni, eser, eşlemenin adı); aynı eski kimlik sonraki eşlemede yeniden eşlenmişse
    sonraki geçerlidir."""
    if not MAPS_DIR.exists():
        return []
    rows: dict[str, tuple[str, str, str]] = {}
    for d in sorted(p for p in MAPS_DIR.iterdir() if p.is_dir()):
        for f in sorted(d.glob("*.json.gz")):
            with gzip.open(f, "rt", encoding="utf-8") as fh:
                data = json.load(fh)
            if works is not None and data["eser"] not in works:
                continue
            for old, new in data["esleme"].items():
                rows[old] = (new, data["eser"], d.name)
    return [(old, new, work, name) for old, (new, work, name) in rows.items()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("kur")
    p.add_argument("ad")
    p.add_argument("eski", type=Path)
    p.add_argument("eser", nargs="+")
    p.add_argument("--not", dest="note", default="")
    a = ap.parse_args()
    from risale_mcp.catalog import get_work
    lines = [f"# Kimlik eşlemesi: {a.ad}", "", a.note, "",
             "| Eser | Eski cümle | Aynı | Tek cümleye | Aralığa | Yaklaşık |", "|---|---:|---:|---:|---:|---:|"]
    for w in a.eser:
        old = json.loads((a.eski / f"{w}.json").read_text(encoding="utf-8"))
        new = json.loads(get_work(w).book_path.read_text(encoding="utf-8"))
        mapping, stat = build_map(old, new)
        path = write_map(a.ad, w, mapping, stat, a.note)
        lines.append(f"| {w} | {stat['eski']} | {stat['ayni']} | {stat['tek']} | {stat['aralik']} | {stat['yaklasik']} |")
        print(w, stat, path.relative_to(ROOT))
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / f"{a.ad}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORTS_DIR / f"{a.ad}.md")


if __name__ == "__main__":
    main()
