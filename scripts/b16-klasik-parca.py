"""B16 Tur 1 › A6 denemesi: klasik eserleri tefsir gibi (A6) bölmek ne değiştirir?

Üç yol, aynı ham veriden, veritabanına ve kimliklere dokunmadan:
  bugun   bugünkü ayrıştırma (yalnız sayfa işareti taşıyan satır düşüyor: sayfa sınırında paragraf bölünüyor)
  birlesik sayfa işareti korunur: sayfa sınırında bitmemiş paragraf sonrakiyle birleşir (her eserde)
  tefsir  tefsirin A6 kuralı: noktalaması seyrek eserde (100 kelimede 2,5'ten az . ؟ !) kaynağın paragrafı korunur,
          sayfa sınırında da; öbürlerinde sayfa sınırında birleşir

Ölçüler: noktalama yoğunluğu, birim sayısı, uzunluk (ortanca, %95, en uzun), 100 kelimeyi aşan birimler,
paragraf sonunda noktasız biten birimler (sayfa sınırında yarıda kalanlar bunların içinde). Örnek yerler ayrıca yazılır.

    uv run python scripts/b16-klasik-parca.py [eser…]     # rapor: data/interim/b16/tur-01/a6-deneme.md
"""
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from risale_mcp import sentences  # noqa: E402
from risale_mcp.books import klasik_fikih as F  # noqa: E402
from risale_mcp.books import klasik_openiti as K  # noqa: E402
from risale_mcp.catalog import get_work  # noqa: E402

OUT = ROOT / "data" / "interim" / "b16" / "tur-01" / "a6-deneme.md"
SPARSE_BELOW = 2.5
ORIG_PIECES = F._pieces
ORIG_ADD = K.Assembler.add
# Örnekler: Bidâye'de Mâlikî görüşü (FK10), Mecmau'l-Enhur'un teyemmüm şartları (FK03)
SAMPLES = {"bidayetul-muctehid": ("bidayetul-muctehid/4/4", "إذا قارنته اللذة"),
           "mecmaul-enhur": ("mecmaul-enhur/3/3", "ولو وجد المريض من يوضئه"),
           "risale-kayrevani": (None, None)}


def pieces_kept(p, in_matn):
    out, after = ORIG_PIECES(p, in_matn)
    if not out and not p.text and p.breaks:          # yalnız sayfa işareti: sayfa olayı olarak kalsın
        out = [(in_matn, p)]
    return out, after


def add_keep_source(self, line, sep=None, new=False):
    """Tefsirin seyrek kuralı: sayfa sınırında da birleştirme yok (başlığın metne geri katılması sürer)."""
    self.page_gap = False
    return ORIG_ADD(self, line, sep, new)


def parse(work, mode: str, sparse: bool):
    F._pieces = ORIG_PIECES if mode == "bugun" else pieces_kept
    K.Assembler.add = add_keep_source if (mode == "tefsir" and sparse) else ORIG_ADD
    try:
        book, _ = F.parse(work)
    finally:
        F._pieces, K.Assembler.add = ORIG_PIECES, ORIG_ADD
    data = book.to_json()
    data["sentences"] = sentences.segment(data)
    return data


def density(data) -> float:
    words = marks = 0
    for p in data["paragraphs"]:
        t = p.get("text") or ""
        words += len(t.split())
        marks += sum(t.count(c) for c in ".؟!")
    return 100 * marks / max(words, 1)


def stats(data) -> dict:
    paras = {p["id"]: p for p in data["paragraphs"]}
    lens = [len(s["text"].split()) for s in data["sentences"]]
    lens.sort()
    cut = 0                                          # paragraf sınırında noktasız biten birim (aynı bölümde)
    ss = data["sentences"]
    for a, b in zip(ss, ss[1:]):
        if a["node_id"] == b["node_id"] and a["paragraph_id"] != b["paragraph_id"] \
                and a["text"].rstrip(K.CLOSERS)[-1:] not in K.BOUNDARY:
            cut += 1
    return {"birim": len(lens), "paragraf": len(paras), "ortanca": statistics.median(lens) if lens else 0,
            "p95": lens[int(len(lens) * .95)] if lens else 0, "en_uzun": lens[-1] if lens else 0,
            "100+": sum(n > 100 for n in lens), "yarim": cut}


def sample(data, node: str, needle: str, before: int = 1, after: int = 2) -> list[str]:
    ss = data["sentences"]
    for i, s in enumerate(ss):
        if s["node_id"] == node and needle in s["text"]:
            out = []
            for t in ss[max(0, i - before):i + after + 1]:
                if t["node_id"] != node:
                    continue
                words = t["text"].split()
                text = " ".join(words[:60]) + (" …" if len(words) > 60 else "")
                out.append(f"- `{t['id'].rsplit('/', 1)[1]}` ({len(words)} kelime): {text}")
            return out
    return [f"- ({needle!r} bulunamadı)"]


def main() -> None:
    works = sys.argv[1:] or list(F.PLANS)
    rows, samples = [], []
    for wid in works:
        work = get_work(wid)
        base = parse(work, "bugun", False)
        d = density(base)
        sparse = d < SPARSE_BELOW
        joined = parse(work, "birlesik", sparse)
        tef = joined if not sparse else parse(work, "tefsir", sparse)
        for name, data in (("bugün", base), ("birleşik", joined), ("tefsir kuralı", tef)):
            s = stats(data)
            rows.append(f"| {wid} | {d:.1f}{' (seyrek)' if sparse else ''} | {name} | {s['birim']:,} | {s['ortanca']:.0f} "
                        f"| {s['p95']} | {s['en_uzun']:,} | {s['100+']:,} | {s['yarim']:,} |")
        print(rows[-3], rows[-2], rows[-1], sep="\n", flush=True)
        node, needle = SAMPLES.get(wid, (None, None))
        if node:
            samples.append(f"### {wid}: bugün\n")
            samples += sample(base, node, needle) + [""]
            samples.append(f"### {wid}: tefsir kuralı\n")
            samples += sample(tef, node, needle) + [""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join([
        "# A6 denemesi: klasik eserleri tefsir gibi bölmek", "",
        "`scripts/b16-klasik-parca.py`. Birim: bugünkü cümle bölücünün çıkardığı birim (tefsirde \"parça\"); kimlikler "
        "ve veritabanı değişmedi.", "",
        "| Eser | . ؟ ! / 100 kelime | Yol | Birim | Ortanca kelime | %95 | En uzun | 100+ kelime | Paragraf sonunda noktasız |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|", *rows, "", "## Örnek yerler", "", *samples]), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
