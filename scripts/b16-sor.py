"""B16 okuma turları: bir turun sorularını eklenti yolundan sorar ve iki yolun dökümünü okunur hâle getirir.

    uv run python scripts/b16-sor.py <tur>          # eklenti yolu: claude -p, Haiku, dört bağdaştırıcı (abonelik)
    uv run python scripts/b16-sor.py <tur> --dok [--sohbet <golden klasörü>]
                                                    # data/interim/b16/tur-NN/{eklenti,sohbet}/<soru>.md
    uv run python scripts/b16-sor.py <tur> --etiket sonra [--dok …]
                                                    # düzeltmeden sonra yeniden: tur-NN/{eklenti,sohbet}-sonra/

Sohbet yolu ayrı komutla sorulur (`sohbet olc … --set tests/golden/b16_turlar.json`, bkz. setin `about`'u); `--dok`
onun golden klasörünü verilince ya da `tur-NN/sohbet-kaynak` adında bir işaret dosyası varsa onu da okunur yapar.
Soru seti `tests/golden/b16_turlar.json`. Biten soru yeniden sorulmaz.
"""
import argparse
import concurrent.futures as cf
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
spec = importlib.util.spec_from_file_location("d1_prova", ROOT / "scripts" / "taslak" / "d1-prova.py")
P = importlib.util.module_from_spec(spec)
sys.modules["d1_prova"] = P
spec.loader.exec_module(P)
from risale_mcp import golden  # noqa: E402

SET = ROOT / "tests" / "golden" / "b16_turlar.json"
OUT = ROOT / "data" / "interim" / "b16"
MODEL = "claude-haiku-5-5"
SERVERS = ["risale", "hadis", "tefsir", "klasik"]
RESULT_CHARS = 2500          # dökümde araç sonucunun gösterilen kısmı


ONLY: set[str] = set()      # --soru: yalnız bu sorular (düzeltmeden sonra yeniden sorma)


def questions(tur: int) -> list[dict]:
    return [q for q in json.loads(SET.read_text(encoding="utf-8"))["questions"]
            if q["tur"] == tur and (not ONLY or q["id"] in ONLY)]


def ask(tur: int, parallel: int, label: str = "") -> None:
    out = OUT / f"tur-{tur:02d}" / ("eklenti" + label)
    out.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in golden.PARENT_ENV + golden.SUBSCRIPTION_ONLY}
    config = Path(tempfile.mkdtemp(prefix="b16-mcp-")) / "mcp.json"
    config.write_text(json.dumps(golden.servers_config(SERVERS, golden.MULTI_RISALE_PROFILE)), encoding="utf-8")

    def one(q: dict) -> None:
        log = out / f"{q['id']}.jsonl"
        if log.exists() and '"type":"result"' in log.read_text(encoding="utf-8").replace(" ", ""):
            return
        command = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--mcp-config", str(config),
                   "--strict-mcp-config", "--tools", "", "--allowedTools", ",".join(f"mcp__{n}" for n in SERVERS),
                   "--no-session-persistence", "--model", MODEL]
        # claude_p geçici, boş bir klasörde çalıştırır (projenin CLAUDE.md'si okunmaz)
        done = P.claude_p(command, q["question"], log, env, timeout=golden.TIMEOUT, esik=0.85, prefix="b16-")
        print(f"{q['id']} çıkış {done.returncode}", flush=True)

    with cf.ThreadPoolExecutor(parallel) as pool:
        list(pool.map(one, questions(tur)))


def to_markdown(q: dict, path: Path) -> str:
    t = golden.read_transcript(path)
    lines = [f"# {q['id']}: {q['question']}", "", f"Beklenen davranış: {q.get('behaviour', '')}", "",
             f"Süre {t.seconds or 0:.0f} sn, {len(t.calls)} araç çağrısı, maliyet {t.cost_usd or 0:.3f} $"
             + (f", **hata: {t.failure}**" if t.failure else ""), "", "## Cevap", "", t.answer or "(cevap yok)", "",
             "## Araç çağrıları", ""]
    for i, c in enumerate(t.calls, 1):
        name = f"{c.server}.{c.name}" if c.server else c.name
        lines += [f"### {i}. `{name}` {json.dumps(c.arguments, ensure_ascii=False)}" + (" — HATA" if c.error else ""),
                  "", "```", c.result[:RESULT_CHARS] + (" …[kesildi]" if len(c.result) > RESULT_CHARS else ""),
                  "```", ""]
    extra = None
    for line in path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line) if line.strip() else {}
        if event.get("type") == "result" and event.get("sohbet"):
            extra = event["sohbet"]
    if extra:
        lines += ["## Sohbetin düzeltmeleri", "", f"corrected: {extra.get('corrected')}", "",
                  "```json", json.dumps({k: extra.get(k) for k in ("problems", "checks")}, ensure_ascii=False,
                                        indent=1)[:6000], "```", "", "### Modelin düzeltilmeden önceki cevabı", "",
                  extra.get("model_text") or ""]
    return "\n".join(lines)


def dump(tur: int, sohbet: Path | None, label: str = "") -> None:
    base = OUT / f"tur-{tur:02d}"
    marker = base / ("sohbet-kaynak" + label)
    if sohbet:
        base.mkdir(parents=True, exist_ok=True)
        marker.write_text(str(sohbet.resolve()), encoding="utf-8")
    elif marker.exists():
        sohbet = Path(marker.read_text(encoding="utf-8").strip())
    sources = {"eklenti" + label: base / ("eklenti" + label), "sohbet" + label: sohbet}
    for kind, src in sources.items():
        if not src or not src.exists():
            continue
        target = base / kind
        target.mkdir(parents=True, exist_ok=True)
        for q in questions(tur):
            log = src / f"{q['id']}.jsonl"
            if log.exists():
                (target / f"{q['id']}.md").write_text(to_markdown(q, log), encoding="utf-8")
                print(target / f"{q['id']}.md")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tur", type=int)
    p.add_argument("--dok", action="store_true", help="dökümleri Markdown'a çevir")
    p.add_argument("--sohbet", type=Path, help="sohbet ölçümünün golden klasörü")
    p.add_argument("--paralel", type=int, default=5)
    p.add_argument("--etiket", default="", help="yeniden sorma: klasör eki (sonra -> eklenti-sonra)")
    p.add_argument("--soru", nargs="+", default=[], help="yalnız bu sorular (MH81 …)")
    args = p.parse_args()
    ONLY.update(args.soru)
    label = f"-{args.etiket}" if args.etiket else ""
    if args.dok:
        dump(args.tur, args.sohbet, label)
    else:
        ask(args.tur, args.paralel, label)


if __name__ == "__main__":
    main()
