"""S34: modsuz sohbette model beklenen toplama aracını çağırdı mı (`tests/golden/modsuz_sorular.json`).

    uv run python scripts/s34-arac.py <koşu> [<koşu> …] [--ayrinti]

Koşu `sohbet olc --set tests/golden/modsuz_sorular.json` klasörüdür. Beklenen araç çağrılmadıysa ne okunduğu basılır.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = json.loads((ROOT / "tests/golden/modsuz_sorular.json").read_text(encoding="utf-8"))["questions"]
GATHER = ("survey", "verse_file", "hadith_file")


def load(path: Path) -> tuple[list, dict]:
    calls, final = [], {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["type"] == "assistant":
            calls += [(b["name"], b["input"]) for b in row["message"]["content"] if b["type"] == "tool_use"]
        elif row["type"] == "result":
            final = row
    return calls, final


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--ayrinti", action="store_true")
    args = parser.parse_args()
    for run in args.runs:
        groups, cost, unverified, seconds, failed = {}, 0.0, 0, [], []
        print(f"\n== {run.name}")
        for q in QUESTIONS:
            if not (run / f"{q['id']}.jsonl").exists():
                continue
            calls, final = load(run / f"{q['id']}.jsonl")
            so = final.get("sohbet", {})
            cost += final.get("total_cost_usd", 0)
            seconds.append(final.get("duration_ms", 0) / 1000)
            unverified += so.get("problems") or 0
            if final.get("is_error"):
                failed.append(q["id"])
            used = [n for n, _ in calls if n in GATHER]
            g = groups.setdefault(q["category"], [0, 0, 0])
            g[0] += 1
            g[1] += q["tool"] in used if q["tool"] else not used
            g[2] += bool(used)
            if args.ayrinti and ((q["tool"] and q["tool"] not in used) or (not q["tool"] and used)):
                print(f"  {q['id']} beklenen {q['tool'] or '-'}, çağrılan {used or '-'}: {q['question'][:90]}")
                print("      " + " · ".join(f"{n}({str(next(iter(a.values()), ''))[:40]})" for n, a in calls))
        for name, (n, right, any_) in groups.items():
            print(f"  {name:8} {right}/{n} beklendiği gibi, {any_} soruda toplama aracı")
        seconds.sort()
        print(f"  {cost:.3f} $, ortanca {seconds[len(seconds) // 2]:.0f} sn, doğrulanamayan alıntı {unverified}, "
              f"cevapsız {failed or 'yok'}")


if __name__ == "__main__":
    main()
