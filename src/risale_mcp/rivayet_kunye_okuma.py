"""E7.2'nin eşiği: künye üyelerinin kör okuması (`PLANLAR.md` › E7; `rivayet_kunye.py`).

    uv run python -m risale_mcp.rivayet_kunye_okuma hazirla     # data/interim/hadis/kunye-okuma/{ciftler,anahtar}.json
    scripts/d1-arka.sh baslat e7-kunye uv run python -m risale_mcp.rivayet_kunye_okuma oku   # iki okuyucu (model)
    uv run python -m risale_mcp.rivayet_kunye_okuma sonuc       # sonuc.md: puan dilimine göre hata oranı
    … --tur 2 hazirla | oku | sonuc                              # 2. tur: data/interim/hadis/kunye-okuma-2/

Künyenin kesin eşiğini koymak için (kullanıcının ölçüsü: "hedef hatayı en aza çekmek"; Arapçayı ayırt etmeyi kullanıcı
okumaya bıraktı, 2026-12-02). Her çift bir künyenin çekirdeği (`a`) ile bir üyesidir (`b`); üyeler puan dilimlerinden
(`BANDS`) eşit sayıda, rastgele seçilir. Metinler künyenin gördüğü gibidir (`hadis_senet.split_unit`: ayrılabildiyse
yalnız metin). Okuyucu kitabı, numarayı, puanı ve künyeyi görmez. İki okuyucu iki modeldir (Fable 5.2, Opus 5.5),
birbirini görmez. Kontrol: çekirdeğin bâbından künyede olmayan bir rivayet (`decoy`): aynı konunun "aynı hadis" diye
okunma eğilimini ölçer.

Hata: iki okuyucu da `related` ya da `different` dediyse üye yanlış künyededir; ikisi ayrıştıysa elle okunur
(`sonuc.md`'de ayrı liste). Bu bir ölçümdür, hüküm değildir: sonuç künyeye yazılmaz, yalnız eşiği seçmeye yarar.
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime

from risale_mcp.hadis_turkce_okuma import _d1_prova, _extract
from risale_mcp.paths import INTERIM_DIR, KUNYE_PATH

# turlar: 1. tur bütün dilimler; 2. tur hatanın toplandığı görülen alt dilimler, daha büyük örneklemle
ROUNDS = {
    1: {"dir": "kunye-okuma", "bands": ((0.60, 0.65), (0.65, 0.70), (0.70, 0.75), (0.75, 0.80), (0.80, 0.90),
                                        (0.90, 1.01)), "per_band": 25, "decoys": 12, "seed": 11},
    2: {"dir": "kunye-okuma-2", "bands": ((0.60, 0.70), (0.70, 0.80)), "per_band": 100, "decoys": 8, "seed": 23},
}
OUT = INTERIM_DIR / "hadis" / ROUNDS[1]["dir"]
BANDS = ROUNDS[1]["bands"]
PER_BAND = ROUNDS[1]["per_band"]
DECOYS = ROUNDS[1]["decoys"]
SEED = ROUNDS[1]["seed"]
TUR = 1


def use_round(n: int) -> None:
    global OUT, BANDS, PER_BAND, DECOYS, SEED, TUR
    r = ROUNDS[n]
    OUT, BANDS, PER_BAND, DECOYS, SEED, TUR = (INTERIM_DIR / "hadis" / r["dir"], r["bands"], r["per_band"],
                                               r["decoys"], r["seed"], n)


def _read_before() -> set[str]:
    """Önceki turlarda okunan üyeler (yeni turda yeniden seçilmez)."""
    seen: set[str] = set()
    for n in range(1, TUR):
        path = INTERIM_DIR / "hadis" / ROUNDS[n]["dir"] / "anahtar.json"
        if path.exists():
            seen |= {v["report"] for v in json.loads(path.read_text(encoding="utf-8")).values()}
    return seen
MAX_WORDS = 180
READERS = {"A": "claude-fable-5-2", "B": "claude-opus-5-5"}
OK = ("same", "part")
TIMEOUT = 60 * 60

INSTRUCTIONS = """Her çiftte hadis kitaplarından iki Arapça rivayet metni var (`a`, `b`). Senet çoğu yerde atılmıştır,
bazen kalmıştır; senedi yok say, yalnız sözlere bak. Yalnız bu iki metne bakarak karar ver: hangi kitaptan
geldiklerini, numaralarını ya da başka bir bilgiyi bilmiyorsun, ezberinden yargılama. Bir çiftin cevabı öbürlerini
etkilemesin.

Soru: a ile b aynı hadisin rivayetleri mi? Aynı hadis: aynı söz ya da aynı olay, aynı söyleyen; lafız farkı,
kısaltma, takdim-tehir, fazladan bir cümle olabilir.

Her çift için şu alanlarla bir JSON nesnesi yaz:

- `id`: çiftin kimliği
- `relation`:
  - `same`: aynı hadis (lafız farkıyla, kısaltılmış ya da biraz farklı ifadeyle)
  - `part`: biri öbürünün içinde: uzun rivayet kısa olanın sözünü bütünüyle taşıyor (başka sözlerle birlikte)
  - `related`: ortak sözleri var ama başka hadis: başka olay, başka soru, başka hüküm ya da sayı, ortak olan yalnız
    bir kalıp, bir dua, bir âyet ya da sonu (ör. "غفر له ما تقدم من ذنبه" ile biten iki farklı amel)
  - `different`: ilgisiz
- `speaker`: sözü söyleyen ikisinde aynı mı: `same`, `differs` (ör. birinde Peygamber, öbüründe bir sahâbî),
  `unclear`
- `confidence`: `high`, `medium`, `low`
- `note`: kısa gerekçe (Türkçe, bir cümle); `related` dediysen farkı Arapçasıyla yaz

Emin değilsen `related` de.

Cevabın yalnız şu biçimde bir JSON olsun, başka bir şey yazma:

{"answers": [{"id": "...", "relation": "...", "speaker": "...", "confidence": "...", "note": "..."}]}
"""


def _band(score: float) -> int | None:
    for i, (lo, hi) in enumerate(BANDS):
        if lo <= score < hi:
            return i
    return None


def _shown(segments: list[str]) -> str:
    words = " … ".join(s.strip() for s in segments if s.strip()).split()
    return " ".join(words[:MAX_WORDS]) + (" …" if len(words) > MAX_WORDS else "")


def prepare() -> Counter:
    from risale_mcp.rivayet_kunye import load_units
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    seen = _read_before()
    data = json.loads(KUNYE_PATH.read_text(encoding="utf-8"))
    by_band: dict[int, list[tuple[dict, dict]]] = defaultdict(list)
    in_some: dict[str, set[str]] = defaultdict(set)
    for k in data["kunye"]:
        for m in k["members"]:
            in_some[m["id"]].add(k["id"])
            if m.get("core") or m.get("method") != "lafiz" or m["id"] in seen:
                continue
            b = _band(m["score"])
            if b is not None:
                by_band[b].append((k, m))
    picks = []
    for b in range(len(BANDS)):
        for k, m in rng.sample(by_band[b], PER_BAND):
            picks.append((k, m["id"], b, "member", m["score"]))
    print("rivayetler yükleniyor…", flush=True)
    units = {u.id: u for u in load_units()}
    by_node: dict[str, list[str]] = defaultdict(list)
    for u in units.values():
        by_node[u.node].append(u.id)
    # kontrol: çekirdeğin bâbından, bu künyede olmayan ve çekirdekle hiçbir künyeyi paylaşmayan bir rivayet
    cores = [k for k in data["kunye"] if len(by_node[units[k["core"]].node]) > 3]
    for k in rng.sample(cores, DECOYS * 3):
        if sum(p[3] == "decoy" for p in picks) == DECOYS:
            break
        own = in_some[k["core"]]
        pool = [x for x in by_node[units[k["core"]].node] if x != k["core"] and not (in_some[x] & own)
                and len(units[x].words) >= 8]
        if pool:
            picks.append((k, rng.choice(pool), None, "decoy", None))
    rng.shuffle(picks)
    pairs, key = [], {}
    for n, (k, uid, b, kind, score) in enumerate(picks, 1):
        pid = f"k{n:03d}"
        pairs.append({"id": pid, "a": _shown(units[k["core"]].segments), "b": _shown(units[uid].segments)})
        key[pid] = {"kunye": k["id"], "core": k["core"], "report": uid, "kind": kind, "score": score,
                    "band": b, "how": units[uid].how, "size": len(k["members"])}
    (OUT / "ciftler.json").write_text(json.dumps({"pairs": pairs}, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "anahtar.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "yonerge.md").write_text(INSTRUCTIONS, encoding="utf-8")
    return Counter(v["kind"] for v in key.values())


def read(reader: str) -> None:
    """Bir okuyucu: bütün çiftler tek çağrıda; cevap `<okuyucu>.json`, döküm `<okuyucu>.jsonl`. Varsa atlanır."""
    stem = OUT / reader
    if stem.with_suffix(".json").exists():
        print(f"{reader}: okunmuş, atlandı", flush=True)
        return
    P = _d1_prova()
    pairs = json.loads((OUT / "ciftler.json").read_text(encoding="utf-8"))
    prompt = INSTRUCTIONS + "\n\nÇiftler:\n\n" + json.dumps(pairs, ensure_ascii=False, indent=1)
    env = {k: v for k, v in os.environ.items() if k not in P.PARENT_ENV}
    command = ["claude", "-p", "--model", READERS[reader], "--effort", "high", "--output-format", "stream-json",
               "--verbose", "--strict-mcp-config", "--tools", "", "--no-session-persistence"]
    started = time.monotonic()
    print(f"{reader}: {READERS[reader]} ({datetime.now():%H:%M})", flush=True)
    done = P.claude_p(command, prompt, stem.with_suffix(".jsonl"), env, TIMEOUT, esik=0.85, prefix=f"e7-kunye{TUR}-")
    answer, _, cost = P.transcript(stem.with_suffix(".jsonl"))
    data = _extract(answer)
    meta = {"model": READERS[reader], "seconds": round(time.monotonic() - started), "returncode": done.returncode,
            "cost_usd": cost, "at": datetime.now().isoformat(), "parsed": data is not None}
    stem.with_suffix(".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if data is None or len(data.get("answers", [])) < len(pairs["pairs"]):
        stem.with_suffix(".cevap.txt").write_text(answer, encoding="utf-8")
        raise SystemExit(f"{reader}: cevap eksik ya da ayrıştırılamadı ({meta['seconds']} sn)")
    stem.with_suffix(".json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{reader}: {meta['seconds']} sn" + (f", ≈{cost:.2f} $" if cost else ""), flush=True)


def _answers(reader: str) -> dict[str, dict]:
    data = json.loads((OUT / f"{reader}.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in data["answers"]}


def rows() -> list[dict]:
    key = json.loads((OUT / "anahtar.json").read_text(encoding="utf-8"))
    pairs = {p["id"]: p for p in json.loads((OUT / "ciftler.json").read_text(encoding="utf-8"))["pairs"]}
    a, b = _answers("A"), _answers("B")
    out = []
    for pid, k in key.items():
        ra, rb = a.get(pid, {}), b.get(pid, {})
        oka, okb = ra.get("relation") in OK, rb.get("relation") in OK
        verdict = "dogru" if oka and okb else "yanlis" if not oka and not okb else "ayrisik"
        out.append({"pair": pid, **k, "a": ra, "b": rb, "verdict": verdict, "text": pairs[pid]})
    return out


def score() -> dict:
    rs = rows()
    stats: dict = {"bands": [], "decoy": Counter(r["verdict"] for r in rs if r["kind"] == "decoy")}
    for i, (lo, hi) in enumerate(BANDS):
        c = Counter(r["verdict"] for r in rs if r["band"] == i)
        stats["bands"].append({"band": f"{lo:.2f}–{min(hi, 1.0):.2f}", **c})
    (OUT / "sonuc.md").write_text(render(rs, stats), encoding="utf-8")
    return stats


def render(rs: list[dict], stats: dict) -> str:
    lines = ["# E7 künye üyelerinin kör okuması (model okuması, hüküm değil)", "",
             f"Üretildi: `uv run python -m risale_mcp.rivayet_kunye_okuma sonuc` ({datetime.now():%Y-%m-%d %H:%M}). "
             f"Okuyucular: A {READERS['A']}, B {READERS['B']}, birbirini görmeden; yönerge `yonerge.md`.", "",
             "| Puan dilimi | İkisi de aynı hadis | İkisi de başka hadis | Ayrıştılar |", "|---|---|---|---|"]
    for b in stats["bands"]:
        lines.append(f"| {b['band']} | {b.get('dogru', 0)} | {b.get('yanlis', 0)} | {b.get('ayrisik', 0)} |")
    d = stats["decoy"]
    lines += ["", f"Kontrol (çekirdeğin bâbından künye dışı rivayet, {sum(d.values())} çift): ikisi de aynı hadis "
              f"{d.get('dogru', 0)}, ikisi de başka {d.get('yanlis', 0)}, ayrıştılar {d.get('ayrisik', 0)}.", ""]
    for title, want in (("Başka hadis denenler", "yanlis"), ("Ayrışanlar", "ayrisik")):
        lines += [f"## {title}", ""]
        for r in sorted((r for r in rs if r["verdict"] == want), key=lambda r: (r["kind"], r["score"] or 0)):
            lines += [f"### {r['pair']} · {r['kind']} · puan {r['score']} · `{r['kunye']}` ({r['size']} rivayet) · "
                      f"`{r['core']}` ↔ `{r['report']}` ({r['how']})", "",
                      f"- a: {r['text']['a']}", f"- b: {r['text']['b']}",
                      f"- A: {r['a'].get('relation')} / {r['a'].get('speaker')} / {r['a'].get('confidence')}: "
                      f"{r['a'].get('note')}",
                      f"- B: {r['b'].get('relation')} / {r['b'].get('speaker')} / {r['b'].get('confidence')}: "
                      f"{r['b'].get('note')}", ""]
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    if "--tur" in args:
        i = args.index("--tur")
        use_round(int(args[i + 1]))
        del args[i:i + 2]
    cmd = args[0] if args else ""
    if cmd == "hazirla":
        print(dict(prepare()))
    elif cmd == "oku":
        for reader in (args[1:] or list(READERS)):
            read(reader)
    elif cmd == "sonuc":
        print(json.dumps(score(), ensure_ascii=False, default=dict))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
