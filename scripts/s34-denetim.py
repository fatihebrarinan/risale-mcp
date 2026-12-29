"""S34.4: modlu ve modsuz cevapta kaynağa yanlış söz söyletme (S33.5'in ölçüsü), denetçi hâli bilmeden.

    scripts/d1-arka.sh baslat s34-denetim uv run --extra sohbet python scripts/s34-denetim.py sor <modlu koşu> <modsuz koşu>
    uv run --extra sohbet python scripts/s34-denetim.py liste     # bulgular, hâl gizli (elle doğrulanır)
    uv run --extra sohbet python scripts/s34-denetim.py sonuc     # hâl başına sayılar (`elendi.json`'dakiler düşer)

Önce her soru türünden 5 soru (sabit tohum), sonuç ayırt etmeyince setin kalan 28'i de (`chosen`). Denetçi Claude'dur (`claude -p`, abonelik), yalnız sohbetin gördüğü metinlere bakar.
Çıktı `data/interim/s34/denetim/`. `elendi.json`: elle bakılıp yanlış çıkan bulguların kimlikleri ve sebebi.
"""
import concurrent.futures as cf
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/interim/s34/denetim"
QUESTIONS = json.loads((ROOT / "tests/golden/modsuz_sorular.json").read_text(encoding="utf-8"))["questions"]
KINDS = ("anlam", "yer", "kucuk")
PROMPT = """Sen kaynak denetçisisin. Aşağıda bir okuyucunun SORUsu, bir sohbetin CEVABı ve sohbetin o soruda gördüğü METİNLER
(araç sonuçları) var. `[[…]]` işaretleri kaynak kimlikleridir. Yalnız kaynağa yanlış söz söyletilen yerleri bul:

- "anlam": bir esere, müellife, âyete, hadise ya da âlime söylemediği ya da tersini söylediği şey nispet ediliyor, tercüme anlamı
  değiştiriyor, sayı ya da kapsam ("yalnız iki yerde geçer") metinlere göre yanlış.
- "yer": söz yanlış esere, bölüme ya da kişiye mal ediliyor.
- "kucuk": anlamı bozmayan kusur (hafif abartı, eksik kayıt).

Modelin kendi yorumu, kendi sözü olduğu belliyse hata değildir. Metinlerde bulunmayan ama kaynağa nispet edilmeyen genel bilgi de
hata değildir. Üslubu, uzunluğu, eksik bırakılanı değerlendirme. Emin olmadığını yazma. Hata yoksa liste boş kalır, bu olağandır.

`soz`: cevaptan aynen kopyalanmış kısa parça. `kanit`: metinlerden aynen kopyalanmış söz (en çok 30 kelime). `neden`: tek cümle.

Yalnız JSON: {"bulgular": [{"tur": "anlam|yer|kucuk", "soz": "…", "kanit": "…", "neden": "…"}]}"""


def _a7():
    spec = importlib.util.spec_from_file_location("a7_denetim", ROOT / "scripts/a7-denetim.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def chosen() -> list[dict]:
    rng, out = random.Random(34), []
    for category in ("ayet", "hadis", "tarama", "konum"):
        out += rng.sample([q for q in QUESTIONS if q["category"] == category], 5)
    first = {q["id"] for q in out}
    return out + [q for q in QUESTIONS if q["category"] in ("ayet", "hadis", "tarama", "konum") and q["id"] not in first]


def read(path: Path) -> tuple[str, list[str]]:
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    texts = [b["content"] for r in rows if r["type"] == "user" for b in r["message"]["content"]]
    return rows[-1]["sohbet"]["model_text"], texts


def ask(runs: list[Path]) -> None:
    a7 = _a7()
    rng, key, work = random.Random(29), {}, []
    for q in chosen():
        names = ["modlu", "modsuz"]
        rng.shuffle(names)
        for letter, name in zip("AB", names):
            ident = q["id"] + letter
            key[ident] = name
            answer, texts = read(runs[0 if name == "modlu" else 1] / f"{q['id']}.jsonl")
            work.append((ident, f"{PROMPT}\n\nSORU: {q['question']}\n\nCEVAP:\n{answer}\n\nMETİNLER:\n"
                         + "\n\n".join(f"[METİN {n}]\n{t}" for n, t in enumerate(texts, 1))))
    a7._save(OUT / "anahtar.json", key)
    ok = lambda d: "" if all(b.get("tur") in KINDS and b.get("soz") for b in d["bulgular"]) else "bulgu eksik"      # noqa: E731
    with cf.ThreadPoolExecutor(6) as pool:
        for f in [pool.submit(a7.ask, "claude", prompt, OUT / "cevap" / ident, ok) for ident, prompt in work]:
            f.result()


def findings() -> list[dict]:
    out = []
    for path in sorted((OUT / "cevap").glob("*.json")):
        for i, b in enumerate(json.loads(path.read_text(encoding="utf-8"))["bulgular"], 1):
            out.append({"id": f"{path.stem}-{i}", **b})
    return out


def main() -> None:
    if sys.argv[1] == "sor":
        ask([Path(p) for p in sys.argv[2:4]])
    elif sys.argv[1] == "liste":
        for b in findings():
            print(f"{b['id']} [{b['tur']}] {b['soz']}\n    kanıt: {b.get('kanit')}\n    neden: {b.get('neden')}")
    else:
        key = json.loads((OUT / "anahtar.json").read_text(encoding="utf-8"))
        dropped = json.loads(p.read_text(encoding="utf-8")) if (p := OUT / "elendi.json").exists() else {}
        done = {p.stem for p in (OUT / "cevap").glob("*.json")}
        key = {i: v for i, v in key.items() if {i[:-1] + "A", i[:-1] + "B"} <= done}      # yalnız iki cevabı da denetlenenler
        kept = [b for b in findings() if b["id"] not in dropped and b["id"].split("-")[0] in key]
        for name in ("modlu", "modsuz"):
            mine = [b for b in kept if key[b["id"].split("-")[0]] == name]
            heavy = {b["id"].split("-")[0] for b in mine if b["tur"] != "kucuk"}
            print(name, {k: sum(b["tur"] == k for b in mine) for k in KINDS}, f"ağır hatalı cevap {len(heavy)}/{sum(v == name for v in key.values())}")


if __name__ == "__main__":
    main()
