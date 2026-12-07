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

İkinci yeniden numaralamada (`--zincir`; İhyâ, B16 Tur 3) önceki eşlemenin hedefleri de yok olur: önceki
eşlemelerdeki eski kimlikler bu eşlemeden geçirilip yeni klasöre de yazılır, zincir kurulmaz. Bölümlerin kimliği
de değiştiyse (`--dugum`) eski bölümler `<eser>.dugumler.json`'a takma ad olarak yazılır; `build` her eserde okur
(`node_aliases_for`, B18.2'den beri bütün eserler), `build_db` `node_aliases`'a yükler, araçlar eski bölümü yenisine
çözer. Akış: eski JSON'lar bir klasöre kopyalanır, eserler yeniden kurulur, `kur <ad> <eski> <eser…> --dugum
--zincir` (önceki eşlemeler varsa zincir şarttır), bölüm takma adı olan eserler bir kez daha kurulur,
`build_db --accept-id-changes`.

Kural (kullanıcının kararı, 2026-12-03): bir düzeltme kimliği kaydırırsa eski kimlik her zaman takma adla çözülür,
Risale'de de; kurulum `--accept-id-changes` ve eşleme ister (`manifest.py`). Araçlarda çözüm `library.resolve_old`
(`get_passage`, `cite`): sessizce çözer ve not düşer. OpenITI tefsirlerinde yeni biçim `p`'dir (parça, `razi/2/3/p012`):
eski `c` kimliğiyle çakışmaz (aynı `c` ile baştan numaralamak eski atıfları başka metne götürürdü); kimlik kalıpları
`[cp]` ve en az üç rakam (birimde 999'dan çok parça olabilir). Beyzâvî ve Elmalılı `c` kalır.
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


FAR = 2000        # karakter: bundan uzak eşleşme sonraki eski cümleyle (kısa da olsa) sınanır (`build_map`)
LOOKAHEAD = 300   # B20 K2.1: her boşlukta bu kadar sonraki eski cümleye bakılır (ileri taşınan, çok parçalı satır öbeği)…
LOOK_MIN = 20     # …ama yalnız bu kadar harften uzun olanlara: "اه." gibi kısa söz boşlukta rastlantıyla bulunur


def _squeeze(text: str) -> str:
    return "".join(text.split())


def _main_sentences(book: dict) -> list[dict]:
    return [s for s in book["sentences"]]


def _target(a: str, b: str) -> str:
    return a if a == b else f"{a}..{b.rsplit('/', 1)[1] if a.rsplit('/', 1)[0] == b.rsplit('/', 1)[0] else b}"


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
    olds = _main_sentences(old)
    squeezed = [_squeeze(s["text"]) for s in olds]
    for n, s in enumerate(olds):
        stat["eski"] += 1
        t = squeezed[n]
        i = stream_s.find(t, cursor) if t else -1
        if 0 <= i and i > cursor and n + 1 < len(olds):
            # Uzak eşleşme, sonraki eski cümlelerden biri daha yakında bulunuyorsa yanlıştır: kısa, sık geçen bir satır
            # (silinen kitap başlığı, besmele) ileride tekrar geçiyor, ya da cümle öbeğiyle ileri taşındı (B20 K2.1:
            # bâbın metni sonraki bölüme geçti); imleç oraya atlarsa aradaki her şey yaklaşık kalırdı.
            for k, nt in enumerate(squeezed[n + 1:n + 1 + LOOKAHEAD]):
                if len(nt) < LOOK_MIN and not (k == 0 and i - cursor > FAR):
                    continue
                ni = stream_s.find(nt, cursor, i)                   # yalnız aradaki dilim: ucuz
                if 0 <= ni < i:
                    i = -1
                    break
            if i < 0 and t and (g := stream_s.find(t)) >= 0 and stream_s.find(t, g + 1) < 0:
                # yerinden taşınmış, metinde tek geçen cümle: oraya eşlenir, imleç yerinde kalır
                first = bisect.bisect_right(starts, g) - 1
                last = bisect.bisect_right(starts, g + len(t) - 1) - 1
                target = _target(new_ids[first], new_ids[last])
                if target == s["id"] and new_sents[first]["text"] == s["text"]:
                    stat["ayni"] += 1
                    continue
                out[s["id"]] = target
                stat["tek" if first == last else "aralik"] += 1
                continue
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
        target = _target(a, b)
        if target == s["id"] and s["id"] in new_set and new_sents[first]["text"] == s["text"]:
            stat["ayni"] += 1
            continue
        out[s["id"]] = target
        stat["tek" if a == b else "aralik"] += 1
    return out, stat


def _ends(target: str) -> tuple[str, str]:
    """"a..p012" ya da "a..b" ya da "a" -> (ilk, son) tam kimlikler."""
    first, _, last = target.partition("..")
    if not last:
        return first, first
    return first, last if "/" in last else f"{first.rsplit('/', 1)[0]}/{last}"


def _join(a: str, b: str) -> str:
    if a == b:
        return a
    return f"{a}..{b.rsplit('/', 1)[1] if a.rsplit('/', 1)[0] == b.rsplit('/', 1)[0] else b}"


def chain(mapping: dict[str, str], work: str, name: str) -> int:
    """Eserin önceki eşlemelerindeki eski kimlikleri bu eşlemeden geçirir (`--zincir`): önceki eşlemenin hedefi bu
    kurulumda yoksa eski kimlik doğrudan yeni yere gider (`load_all` sonraki klasörün kaydını alır). Sayı döner."""
    n = 0
    for d in sorted(p for p in MAPS_DIR.iterdir() if p.is_dir() and p.name != name):
        f = d / f"{work}.json.gz"
        if not f.exists():
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            earlier = json.load(fh)["esleme"]
        for old, target in earlier.items():
            if old in mapping:
                continue
            a, b = _ends(target)
            na, nb = _ends(mapping.get(a, a))[0], _ends(mapping.get(b, b))[1]
            new = _join(na, nb)
            if new != target:
                mapping[old] = new
                n += 1
    return n


def build_node_aliases(old: dict, new: dict, mapping: dict[str, str]) -> list[dict]:
    """Yeni kurulumda olmayan eski bölüm -> yeni bölüm (`--dugum`): aynı en üst bölümde (eski `ihya/29`, yeni
    `ihya/k29`: ilk cümlesinin gittiği yerden) aynı başlığı taşıyan tek bölüm; yoksa ilk cümlesinin yeni bölümü."""
    new_ids = {o["id"] for o in new["outline"]}
    new_node = {s["id"]: s["node_id"] for s in new["sentences"]}
    first: dict[str, str] = {}
    for s in old["sentences"]:
        first.setdefault(s["node_id"], s["id"])
    old_nodes = old["outline"]
    by_top: dict[str, dict[str, list[str]]] = {}
    for o in new["outline"]:
        parts = o["id"].split("/")
        if len(parts) > 2:
            by_top.setdefault(parts[1], {}).setdefault(o["title"], []).append(o["id"])
    sub_first: dict[str, str] = {}                    # bölümün alt ağacındaki ilk cümle
    for o in old_nodes:
        for s in old["sentences"]:
            if s["node_id"] == o["id"] or s["node_id"].startswith(o["id"] + "/"):
                sub_first[o["id"]] = s["id"]
                break
    out = []
    for o in old_nodes:
        oid = o["id"]
        if oid in new_ids:
            continue
        sid = sub_first.get(oid)
        target_sent = _ends(mapping.get(sid, sid))[0] if sid else None
        target_node = new_node.get(target_sent) if target_sent else None
        top = target_node.split("/")[1] if target_node and target_node.count("/") >= 1 else None
        same = by_top.get(top, {}).get(o["title"], []) if top else []
        if len(oid.split("/")) == 2 and top:          # en üst bölüm: yenisi aynı numaranın önekli hâli
            dest = f"{oid.split('/')[0]}/{top}"
        elif len(same) == 1:
            dest = same[0]
        else:
            dest = target_node
        if dest and dest != oid:
            out.append({"old": oid, "new": dest, "title": o["title"]})
    # Cümlesi olmayan bölüm (mecmuada ana cilde eşlenmiş paragraflar; B18.2 Sirâcü'n-Nûr): takma adı olan üst
    # bölümün yeni yolu altında aynı yerel ad, yoksa o üst bölümün kendisi.
    moved = {a["old"]: a["new"] for a in out}
    for o in old_nodes:
        oid = o["id"]
        if oid in new_ids or oid in moved:
            continue
        up = oid.rpartition("/")[0]
        while up and up not in moved:
            up = up.rpartition("/")[0]
        if up:
            same = moved[up] + oid[len(up):]
            moved[oid] = same if same in new_ids else moved[up]
            out.append({"old": oid, "new": moved[oid], "title": o["title"]})
    return out


def node_aliases_for(work: str) -> list[dict]:
    """Eserin bütün eşleme klasörlerindeki bölüm takma adları (`<eser>.dugumler.json`); ayrıştırıcı okur."""
    out: list[dict] = []
    if MAPS_DIR.exists():
        for d in sorted(p for p in MAPS_DIR.iterdir() if p.is_dir()):
            f = d / f"{work}.dugumler.json"
            if f.exists():
                data = json.loads(f.read_text(encoding="utf-8"))
                out += [{"old": a["old"], "new": a["new"], "note": data["not"]} for a in data["takma"]]
    return out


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
    p.add_argument("--zincir", action="store_true", help="eserin önceki eşlemelerindeki eski kimlikleri de çöz")
    p.add_argument("--dugum", action="store_true", help="yeni kurulumda olmayan eski bölümlere takma ad "
                                                         "(<eser>.dugumler.json; ayrıştırıcı okur)")
    a = ap.parse_args()
    from risale_mcp.catalog import get_work
    lines = [f"# Kimlik eşlemesi: {a.ad}", "", a.note, "",
             "| Eser | Eski cümle | Aynı | Tek cümleye | Aralığa | Yaklaşık |", "|---|---:|---:|---:|---:|---:|"]
    for w in a.eser:
        old = json.loads((a.eski / f"{w}.json").read_text(encoding="utf-8"))
        new = json.loads(get_work(w).book_path.read_text(encoding="utf-8"))
        mapping, stat = build_map(old, new)
        if a.zincir:
            stat["zincir"] = chain(mapping, w, a.ad)
        path = write_map(a.ad, w, mapping, stat, a.note)
        if a.dugum:
            aliases = build_node_aliases(old, new, mapping)
            stat["bolum_takma"] = len(aliases)
            (path.parent / f"{w}.dugumler.json").write_text(json.dumps(
                {"sema": 1, "eser": w, "ad": a.ad, "not": a.note, "takma": aliases}, ensure_ascii=False, indent=1)
                + "\n", encoding="utf-8")
        lines.append(f"| {w} | {stat['eski']} | {stat['ayni']} | {stat['tek']} | {stat['aralik']} | {stat['yaklasik']} |")
        print(w, stat, path.relative_to(ROOT))
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / f"{a.ad}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORTS_DIR / f"{a.ad}.md")


if __name__ == "__main__":
    main()
