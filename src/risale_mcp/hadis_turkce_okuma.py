"""E7.5: yalnız Türkçe aktarılan hadislerin kör okuması (`PLANLAR.md` › E7.5; `docs/e7-on-calisma.md` › (c)).

    uv run python -m risale_mcp.hadis_turkce_okuma hazirla     # data/interim/hadis/turkce-okuma/{ciftler,anahtar}.json
    scripts/d1-arka.sh baslat e7-turkce uv run python -m risale_mcp.hadis_turkce_okuma oku   # iki okuyucu (model)
    uv run python -m risale_mcp.hadis_turkce_okuma sonuc       # sonuc.md, data/library/hadis/turkce-okuma.json
    uv run python -m risale_mcp.hadis_turkce_okuma okuyucu     # yalnız kullanıcının okumasını işler (masa-gorev.py al'dan sonra)

Aday listesi `data/interim/hadis/e7-turkce-adaylar.json`: Adım 4'ün Türkçe sözleri (`hadis_turkce.py`), her biri hadis
kütüphanesinin vektörlerinde en yakın üç rivayetle. Kullanıcının kararı (2026-12-02): en yakın rivayetin benzerliği
0,5'in üstündeki sözler (38) okunur; örneklemde hadis olmadığı görülen 4 cümle bu listede zaten yok (son süzgeçte düştü).

Okuyucu yalnız Türkçe sözü ve bir Arapça rivayeti görür: kitap, numara, benzerlik puanı ve Risale'deki yeri gizlidir
(`anahtar.json`). İki okuyucu iki farklı modeldir (Fable 5.2 ve Opus 5.5, önceki kör okumalardaki gibi), birbirini
görmez. Kontrol: bir sözün yanına başka bir sözün en yakın rivayeti konan çiftler araya karışır (`decoy`); okuyucu
bilmez, "aynı söz" deme eğilimini ölçer.

Kural (Adım 9'un, 2026-11-03 kararı): ikisi de aynı rivayete `same` ya da `part` derse söz o rivayette "okumayla
bulundu". Bu hüküm değildir; Türkçe söz müellifin aktarmasıdır, rivayetin lafzı değildir. Okumalar **yalnız yereldedir**
(hadisçi görmeden genel sunucuya çıkmaz): sonuç `data/library/hadis/turkce-okuma.json`, bulunan rivayetin künyeleriyle
(`kunye.json`; E7.2) ve rivayetin kaydıyla (kitap, numara, başkalarının katmanları, kitabın kendi hüküm ifadeleri:
`report_records`). Yalnız `kisisel` profilin veritabanına girer (`build_db`, tablo `hadith_turkish_readings`), Risale'nin
`find_hadith`'i Türkçe sözle çağrılınca "model okuması" damgasıyla verir (kullanıcının kararı, 2026-12-02); genel
veritabanında ve hadis sunucusunda yoktur.

Kullanıcının okuması (B19.6, 2026-12-07; kullanıcının kararı: "işlensin"): 17 söz lab'da yan yana okundu (`HUMAN_TASK`).
Karar söz başınadır (`human`: sabit okuyucu numarası; `same_saying`, `partly` = sayfada "hadisin bir kısmını ya da
farkla aktarıyor", modellerin `part`'ı değil, `not_a_match`, `unsure`; not). `sonuc` her seferinde yeniden işler,
`okuyucu` yalnız onu yapar. Okuyucu hadisçi değildir: kural değişmez, sonuç yine yalnız yereldedir; araç
`human_readings` diye verir.
"""

from __future__ import annotations

import importlib.util
import json
import os
import random
import re
import sqlite3
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

from risale_mcp.hadis_db import HADIS_DB
from risale_mcp.paths import INTERIM_DIR, KUNYE_PATH, ROOT, TURKCE_OKUMA_PATH

CANDIDATES = INTERIM_DIR / "hadis" / "e7-turkce-adaylar.json"
OUT = INTERIM_DIR / "hadis" / "turkce-okuma"
RESULT = TURKCE_OKUMA_PATH
MIN_SIM = 0.5
TOP = 3
DECOYS = 8
MAX_WORDS = 160          # rivayetin gösterilen kısmı (kelime)
READERS = {"A": "claude-fable-5-2", "B": "claude-opus-5-5"}
FOUND = ("same", "part")
# Kullanıcının okuması (lab › Okumalar › `e7-turkce-okuma`): `scripts/masa-gorev.py al` masadan çeker.
HUMAN_TASK = "e7-turkce-okuma"
HUMAN_SOURCE = ROOT / "data" / "d1" / "okumalar" / "masa.json"
HUMAN_VERDICTS = {"ayni": "same_saying", "kismen": "partly", "degil": "not_a_match", "emin_degilim": "unsure"}
TIMEOUT = 60 * 60

INSTRUCTIONS = """Her çiftte iki metin var: `a` bir Türkçe kitapta hadis diye aktarılan bir söz (müellifin Türkçe
aktarması; Arapçası verilmemiş), `b` bir hadis kitabından Arapça bir rivayet (senedi ve bazen başka sözlerle).
Yalnız bu iki metne bakarak karar ver: hangi kitaptan geldiklerini, numarayı ya da başka bir bilgiyi bilmiyorsun,
ezberinden yargılama. Bir çiftin cevabı öbürlerini etkilemesin.

Her çift için şu alanlarla bir JSON nesnesi yaz:

- `id`: çiftin kimliği
- `relation`:
  - `same`: a, b'deki sözün Türkçeye aktarılmış hâli (mealen ya da kısaltarak olabilir; söz ve söyleyen aynı)
  - `part`: a, b'deki uzun rivayetin içindeki sözlerden birini aktarıyor
  - `related`: aynı konu, ama başka bir söz (a'nın söylediği b'de yok ya da sayısı, ayrıntısı farklı)
  - `different`: ilgisiz
- `speaker`: b'de bu sözü kim söylüyor: `prophet`, `other` (sahâbî, tâbiî ya da başkası), `unclear`
- `denied`: b'de bu sözün hadis olmadığını, uydurma ya da asılsız olduğunu söyleyen bir ifade var mı (true/false)
- `confidence`: `high`, `medium`, `low`
- `note`: kısa gerekçe (Türkçe, bir cümle); `same` ya da `part` dediysen b'nin hangi sözü olduğunu Arapçasıyla yaz

Sayı, isim ve ayrıntı farkına dikkat et: "iki yüz kat" ile "yetmiş kat" aynı söz değildir. Emin değilsen `related` de.

Cevabın yalnız şu biçimde bir JSON olsun, başka bir şey yazma:

{"answers": [{"id": "...", "relation": "...", "speaker": "...", "denied": false, "confidence": "...", "note": "..."}]}
"""


def _report_text(conn: sqlite3.Connection, uid: str) -> str | None:
    row = conn.execute("SELECT text, matn FROM lib_units WHERE id = ?", (uid,)).fetchone()
    if row is None:
        return None
    text = row[1] or row[0]
    words = text.split()
    return " ".join(words[:MAX_WORDS]) + (" …" if len(words) > MAX_WORDS else "")


def items() -> list[dict]:
    data = json.loads(CANDIDATES.read_text(encoding="utf-8"))
    return [x for x in data if x["top"] and x["top"][0]["sim"] > MIN_SIM]


def prepare(seed: int = 7) -> Counter:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    chosen = items()
    conn = sqlite3.connect(HADIS_DB)
    pairs, key = [], {}

    def add(item: dict, uid: str, sim: float | None, kind: str) -> None:
        text = _report_text(conn, uid)
        if text is None:
            raise SystemExit(f"rivayet hadis veritabanında yok: {uid}")
        pairs.append({"a": item["quote"], "b": text})
        key[len(pairs) - 1] = {"sentence": item["id"], "form": item["form"], "report": uid, "sim": sim, "kind": kind}

    for item in chosen:
        for cand in item["top"][:TOP]:
            add(item, cand["id"], cand["sim"], "candidate")
    # kontrol: başka bir sözün en yakın rivayeti (bu sözün adaylarında olmayan)
    for item in rng.sample(chosen, DECOYS):
        own = {c["id"] for c in item["top"]}
        other = rng.choice([x for x in chosen if x is not item and x["top"][0]["id"] not in own])
        add(item, other["top"][0]["id"], None, "decoy")
    order = list(range(len(pairs)))
    rng.shuffle(order)
    out_pairs, out_key = [], {}
    for n, i in enumerate(order, 1):
        pid = f"t{n:03d}"
        out_pairs.append({"id": pid, **pairs[i]})
        out_key[pid] = key[i]
    (OUT / "ciftler.json").write_text(json.dumps({"pairs": out_pairs}, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "anahtar.json").write_text(json.dumps(out_key, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "yonerge.md").write_text(INSTRUCTIONS, encoding="utf-8")
    return Counter(v["kind"] for v in out_key.values()) + Counter(sozler=len(chosen))


# ------------------------------------------------------------------ okuma (model)

def _d1_prova():
    spec = importlib.util.spec_from_file_location("d1_prova", ROOT / "scripts" / "taslak" / "d1-prova.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _extract(answer: str) -> dict | None:
    m = re.search(r"```(?:json)?\s*\n(.*?)\n```", answer, flags=re.S)
    for candidate in ([m.group(1)] if m else []) + [answer[answer.find("{"):answer.rfind("}") + 1]]:
        try:
            return json.loads(candidate)
        except (json.JSONDecodeError, ValueError):
            continue
    return None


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
    done = P.claude_p(command, prompt, stem.with_suffix(".jsonl"), env, TIMEOUT, esik=0.85, prefix="e7-turkce-")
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


# ------------------------------------------------------------------ sonuç

def _answers(reader: str) -> dict[str, dict]:
    data = json.loads((OUT / f"{reader}.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in data["answers"]}


def _kunye_index() -> dict[str, list[dict]]:
    if not KUNYE_PATH.exists():
        return {}
    data = json.loads(KUNYE_PATH.read_text(encoding="utf-8"))
    out: dict[str, list[dict]] = {}
    for k in data["kunye"]:
        for m in k["members"]:
            out.setdefault(m["id"], []).append({"id": k["id"], "reports": len(k["members"])})
    return out


# Kitabın kendi sözündeki hüküm ifadeleri (Heysemî'nin "وفيه … وهو متروك"i, Münâvî'nin şerhi, Tirmizî'nin "حسن صحيح"i):
# okumanın yanında olduğu gibi gösterilir, hüküm değildir. Yalnız metnin (matn) dışında aranır: metindeki "صحيح"
# ("وهو مقيم صحيح") hüküm değildir. Tek başına "حسن" alınmaz (ad olabilir: الحسن).
_LETTER = "ء-ي"
# Harf-i tarif yalnız açık hükümlerde: "الصحيح" kitap adı ("رواه في الصحيح"), "الحسن" kişi adıdır.
_GRADE = re.compile(
    rf"(?<![{_LETTER}])[وفبل]?(?:ضعيف|ضعف|منكر|متروك|معلول|موضوع|مصنوع|مجهول|مدلس|منقطع|انقطاع|لا يحتج|لم يدرك|"
    rf"لم يسمع|واه|باطل|لا يصح|لا أصل|كذاب|وضاع|اختلط|لم أعرف|لا أعرف|فيه كلام|وثق|صحيح|(?:حديث|إسناده|اسناده|سنده|بسند) حسن|حسن لغيره|ثقات|موثقون|"
    rf"لا بأس به|ال(?:معلول|موضوع|منكر|متروك|ضعيف|باطل))(?:ا|ة|ه|ان)?(?![{_LETTER}])")
_OWN_MARKS = ("قال أبو عيسى", "هذا حديث")
NOTE_WINDOW = 10       # hüküm ifadesinin iki yanında gösterilen kelime
MAX_NOTES = 4
EXCERPT_WORDS = 60


def _outside_matn(text: str, matn: str | None) -> str:
    """Rivayetin metninden sonraki kısım: baskı ayırdıysa metnin ardı, değilse son «…» ya da "…" kapanışından sonrası;
    ikisi de yoksa bütün metin (Feyzü'l-Kadîr gibi şerhte metin parantez içindedir, şerh her yerdedir). Tirmizî'nin
    hükmü baskıda metnin içinde kalır ("قال أبو عيسى … هذا حديث حسن صحيح"): oradan sonrası da kitabın sözüdür."""
    if matn and (at := text.find(matn)) >= 0:
        own = next((matn[i:] for mark in _OWN_MARKS if (i := matn.find(mark)) >= 0), "")
        return own + " " + text[at + len(matn):]
    for mark in ("»", "”"):
        if (at := text.rfind(mark)) >= 0:
            return text[at + 1:]
    return text


def book_notes(text: str, matn: str | None = None) -> list[str]:
    """Kitabın kendi sözünden hüküm ifadesinin geçtiği yerler, kelime penceresiyle (en çok `MAX_NOTES`)."""
    region = _outside_matn(text, matn)
    words = region.split()
    starts, pos = [], 0
    for w in words:                                    # her kelimenin metindeki başlangıcı
        pos = region.index(w, pos)
        starts.append(pos)
        pos += len(w)
    spans: list[list[int]] = []
    for m in _GRADE.finditer(region):
        i = max(k for k, s in enumerate(starts) if s <= m.start()) if starts else 0
        lo, hi = max(0, i - NOTE_WINDOW), min(len(words), i + NOTE_WINDOW + 1)
        if spans and lo <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], hi)
        else:
            spans.append([lo, hi])
    out = []
    for lo, hi in spans[:MAX_NOTES]:
        out.append(("… " if lo else "") + " ".join(words[lo:hi]) + (" …" if hi < len(words) else ""))
    return out


def report_records(ids: set[str]) -> dict[str, dict]:
    """Bulunan rivayetlerin kaydı (hadis veritabanından): kitap, numara, metnin başı, başkalarının katmanları (adıyla)
    ve kitabın kendi hüküm ifadeleri. Okumalar yalnız yerelde kullanıldığı için hadis veritabanı yerelde vardır."""
    conn = sqlite3.connect(HADIS_DB)
    conn.row_factory = sqlite3.Row
    titles = {r["key"]: r["title"] for r in conn.execute("SELECT key, title FROM lib_books")}
    out = {}
    for uid in sorted(ids):
        row = conn.execute("SELECT * FROM lib_units WHERE id = ?", (uid,)).fetchone()
        if row is None:
            raise SystemExit(f"rivayet hadis veritabanında yok: {uid}")
        shown = (row["matn"] or row["text"]).split()
        out[uid] = {"book": titles[row["book"]],
                    "number": str(row["number"]) if row["number"] is not None else uid.split("/", 1)[1],
                    "excerpt": " ".join(shown[:EXCERPT_WORDS]) + (" …" if len(shown) > EXCERPT_WORDS else ""),
                    "layers": json.loads(row["layers"]) if row["layers"] else [],
                    "book_notes": book_notes(row["text"], row["matn"])}
    return out


def human_readings(source: Path = HUMAN_SOURCE) -> dict[str, list[dict]]:
    """Cümle → okuyucuların kararları (sabit numarayla, ad yok; her okuyucunun her yerde son kararı)."""
    if not source.exists():
        return {}
    task = next((t for t in json.loads(source.read_text(encoding="utf-8"))["okumalar"] if t["id"] == HUMAN_TASK), None)
    if task is None:
        return {}
    last: dict[tuple[int, str], dict] = {}
    for k in sorted(task["kararlar"], key=lambda k: k["zaman"]):
        last[(k["okuyucu_no"], k["yer"])] = k["veri"]
    out: dict[str, list[dict]] = {}
    for (no, _yer), v in sorted(last.items()):
        if v.get("secim") not in HUMAN_VERDICTS or not v.get("kimlik"):
            continue
        rec = {"reader": no, "verdict": HUMAN_VERDICTS[v["secim"]]}
        if (v.get("not") or "").strip():
            rec["note"] = v["not"].strip()
        out.setdefault(v["kimlik"], []).append(rec)
    return out


def apply_human(result: dict, readings: dict[str, list[dict]]) -> int:
    """Sonuca okuyucuların kararını işler (yeniden `sonuc` alınınca da korunur); işlenen söz sayısı."""
    n = 0
    for f in result["found"]:
        f.pop("human", None)
        if f["sentence"] in readings:
            f["human"] = readings[f["sentence"]]
            n += 1
    result["meta"]["human"] = {"task": HUMAN_TASK, "sozler": n,
                               "note": "Kullanıcının okuması (sabit okuyucu numarası); hadisçi değildir, hüküm değildir."}
    return n


def human() -> int:
    """`okuyucu` komutu: kayıtlı sonuca yalnız okuyucuların kararını işler (model okumasına dokunmaz)."""
    result = json.loads(RESULT.read_text(encoding="utf-8"))
    readings = human_readings()
    missing = set(readings) - {f["sentence"] for f in result["found"]}
    if missing:
        raise SystemExit(f"okumada olup sonuçta olmayan söz: {sorted(missing)}")
    n = apply_human(result, readings)
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return n


def score() -> dict:
    key = json.loads((OUT / "anahtar.json").read_text(encoding="utf-8"))
    pairs = {p["id"]: p for p in json.loads((OUT / "ciftler.json").read_text(encoding="utf-8"))["pairs"]}
    a, b = _answers("A"), _answers("B")
    kunye = _kunye_index()
    rows = []
    for pid, k in key.items():
        ra, rb = a.get(pid, {}), b.get(pid, {})
        both = ra.get("relation") in FOUND and rb.get("relation") in FOUND
        rows.append({"pair": pid, **k, "a": ra, "b": rb, "found": both,
                     "agree": ra.get("relation") == rb.get("relation"), "text": pairs[pid]})
    cand = [r for r in rows if r["kind"] == "candidate"]
    decoy = [r for r in rows if r["kind"] == "decoy"]
    found = [r for r in cand if r["found"] and not r["a"].get("denied") and not r["b"].get("denied")]
    by_sentence: dict[str, list[dict]] = {}
    for r in found:
        by_sentence.setdefault(r["sentence"], []).append(r)
    result = {
        "meta": {"built_at": datetime.now().isoformat(timespec="seconds"), "readers": READERS, "min_sim": MIN_SIM,
                 "note": "Model okuması, hüküm değil; yalnız yerelde (hadisçi görmeden genel sunucuya çıkmaz)."},
        "found": [{"sentence": s, "quote": rs[0]["text"]["a"],
                   "reports": [{"id": r["report"], "sim": r["sim"], "relation": sorted({r["a"]["relation"], r["b"]["relation"]}),
                                "speaker": r["a"].get("speaker") if r["a"].get("speaker") == r["b"].get("speaker") else "unclear",
                                "notes": [r["a"].get("note"), r["b"].get("note")],
                                "kunye": kunye.get(r["report"], [])} for r in rs]}
                  for s, rs in by_sentence.items()],
        "reports": report_records({r["report"] for r in found}),
        "stats": {"sozler": len({r["sentence"] for r in cand}), "ciftler": len(cand), "bulunan_soz": len(by_sentence),
                  "bulunan_cift": len(found), "uyusma": sum(r["agree"] for r in cand),
                  "kontrol": len(decoy), "kontrolde_ikisi_ayni": sum(r["found"] for r in decoy),
                  "kontrolde_biri_ayni": sum((r["a"].get("relation") in FOUND) != (r["b"].get("relation") in FOUND)
                                             for r in decoy),
                  "inkar": sum(bool(r["a"].get("denied") or r["b"].get("denied")) for r in cand if r["found"])},
    }
    apply_human(result, human_readings())
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "sonuc.md").write_text(render(result, rows), encoding="utf-8")
    return result["stats"]


def render(result: dict, rows: list[dict]) -> str:
    s = result["stats"]
    rel = lambda r: f"{r['a'].get('relation', '?')} / {r['b'].get('relation', '?')}"   # noqa: E731
    lines = ["# E7.5 Yalnız Türkçe aktarılan hadisler: kör okuma (model okuması, hüküm değil)", "",
             f"Üretildi: `uv run python -m risale_mcp.hadis_turkce_okuma sonuc` ({result['meta']['built_at']}). Okuyucular: "
             f"A {READERS['A']}, B {READERS['B']}, birbirini görmeden; yönerge `yonerge.md`. Sonuç yalnız yerelde "
             f"(`data/library/hadis/turkce-okuma.json`).", "",
             f"- **Söz:** {s['sozler']} (benzerlik > {MIN_SIM}), çift {s['ciftler']} (söz başına en yakın {TOP} rivayet).",
             f"- **Okumayla bulunan** (ikisi de same/part, inkâr yok): {s['bulunan_soz']} söz, {s['bulunan_cift']} çift.",
             f"- **İki okuyucunun aynı ilişkiyi dediği çift:** {s['uyusma']} / {s['ciftler']}.",
             f"- **Kontrol** (başka sözün rivayeti): {s['kontrol']} çift; ikisi de \"aynı\" dedi: {s['kontrolde_ikisi_ayni']}, "
             f"yalnız biri: {s['kontrolde_biri_ayni']}.",
             f"- **Bulunan ama okuyuculardan biri inkâr ifadesi gördü** (bulunana sayılmadı): {s['inkar']}.", "",
             "## Bulunanlar", ""]
    for f in result["found"]:
        lines.append(f"- `{f['sentence']}`: “{f['quote']}”")
        for h in f.get("human", []):
            lines.append(f"  - okuyucu {h['reader']}: **{h['verdict']}**" + (f" ({h['note']})" if h.get("note") else ""))
        for r in f["reports"]:
            k = ", ".join(f"{x['id']} ({x['reports']} rivayet)" for x in r["kunye"]) or "künyesi yok"
            lines.append(f"  - `{r['id']}` ({'/'.join(r['relation'])}, konuşan {r['speaker']}, benzerlik {r['sim']}); künye: {k}")
            for n in r["notes"]:
                if n:
                    lines.append(f"    - {n}")
    lines += ["", "## Bütün çiftler", "", "| Çift | Tür | Söz | Rivayet | A / B |", "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["sentence"], r["kind"], -(r["sim"] or 0))):
        mark = "✓" if r["found"] else ""
        lines.append(f"| {r['pair']} | {r['kind']} | `{r['sentence']}` | `{r['report']}` | {rel(r)} {mark} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "hazirla":
        print(dict(prepare()))
    elif cmd == "oku":
        for reader in (sys.argv[2:] or list(READERS)):
            read(reader)
    elif cmd == "sonuc":
        print(score())
    elif cmd == "okuyucu":
        print(f"{human()} söze okuyucunun kararı işlendi → {RESULT}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
