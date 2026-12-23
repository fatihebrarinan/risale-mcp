"""A7: beklenen yerler cevaba ulaşmış mı, ulaşmadıysa nerede kalmış. Yalnız okur, model çağırmaz.

Genel soru setinin (`tests/golden/genel_sorular.json`) kayıtlı dökümlerinden (`data/interim/golden/<koşu>/`) her beklenen
yer (`core`, âyetler hariç) için: cevapta (kaynakçada), okundu ama kullanılmadı, sonuçta çıktı ama okunmadı, hiç gelmedi.
Karşılaştırma bölüm düzeyindedir (eski `c` kimlikleri takma adla parçaya çözülür), hadiste aynı künyenin başka rivayeti de
kabul edilir. Hatayla biten cevap sayılmaz.

Sayı "cevap kötü" demek değildir: cevap setin saymadığı başka sağlam bir yere dayanmış olabilir
(`docs/a7-asamalar.md`).

    uv run python scripts/a7-kayip.py <koşu klasörü>… [--yerler]
"""

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "tests" / "golden" / "genel_sorular.json"
STAGES = ("cevapta", "okundu, kullanılmadı", "çıktı, okunmadı", "hiç gelmedi")
READ = re.compile(r"read_section|get_passage|get_hadith|read_chapter|_file$")
IDS = re.compile(r'"(?:id|section|first|last)":\s*"([^"]+)"')
PART = re.compile(r"/[cp]\d+(?:/[hs]\d+)?(?:/c\d+)?$")


def _open(name: str) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{(ROOT / 'data/dist' / name).resolve()}?mode=ro", uri=True)


class Places:
    def __init__(self) -> None:
        self.db, self.hadis, self.cache = _open("kisisel/risale.db"), _open("hadis/hadis.db"), {}

    def key(self, ident: str, library: str) -> str:
        """Yerin bölümü (hadiste rivayetin kendisi)."""
        if (ident, library) not in self.cache:
            head, _, rest = ident.partition(":")
            i = (rest if head in ("tefsir", "hadis", "klasik", "risale") and rest else ident).split("..")[0]
            if library != "hadis":
                for table, column in (("sentence_aliases", "new_first"), ("node_aliases", "new_id")):
                    row = self.db.execute(f"SELECT {column} FROM {table} WHERE old_id = ?", (i,)).fetchone()
                    i = row[0] if row else i
                i = PART.sub("", i)
            self.cache[ident, library] = i
        return self.cache[ident, library]

    def same_reports(self, ident: str) -> set[str]:
        rows = self.hadis.execute("SELECT b.unit_id FROM lib_kunye_members a JOIN lib_kunye_members b"
                                  " ON a.kunye_id = b.kunye_id WHERE a.unit_id = ?", (ident,))
        return {ident} | {r[0] for r in rows}


def load(path: Path) -> tuple[list[dict], dict]:
    calls, results, final = [], {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        x = json.loads(line)
        if x["type"] == "result":
            final = x
            continue
        for c in x["message"]["content"]:
            if c.get("type") == "tool_use":
                calls.append(c)
            elif c.get("type") == "tool_result":
                results[c["tool_use_id"]] = str(c.get("content", ""))
    for c in calls:
        c["result"] = results.get(c["id"], "")
    return calls, final


def stage(place: dict, calls: list[dict], sources: list[dict], places: Places) -> int:
    library = place["library"]
    want = places.key(place["id"], library)
    accepted = places.same_reports(want) if library == "hadis" else {want}

    def inside(ident: str) -> bool:
        k = places.key(ident, library)
        return k in accepted or (library != "hadis" and k.startswith(want + "/"))

    def around(ident: str) -> bool:
        return inside(ident) or (library != "hadis" and want.startswith(places.key(ident, library) + "/"))

    if any((s.get("library") or "risale") == library and around(s["id"]) for s in sources):
        return 0
    best = 3
    for c in calls:
        given = any(around(v) for v in c["input"].values() if isinstance(v, str) and "/" in v)
        shown = any(inside(v) for v in IDS.findall(c["result"]))
        if READ.search(c["name"]) and (given or shown):
            best = min(best, 1)
        elif shown:
            best = min(best, 2)
    return best


def main() -> None:
    runs = [Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    if not runs:
        sys.exit(__doc__)
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    places, seen = Places(), {}
    for run in runs:
        total, failed, empty = Counter(), [], []
        for q in questions:
            path = run / f"{q['id']}.jsonl"
            if not path.exists():
                continue
            calls, final = load(path)
            if final.get("is_error"):
                failed.append(q["id"])
                continue
            sources = (final.get("sohbet") or {}).get("sources") or []
            core = [p for p in q["places"]["core"] if p["library"] != "kuran"]
            found = [stage(p, calls, sources, places) for p in core]
            total.update(found)
            if core and 0 not in found:
                empty.append(q["id"])
            for p, s in zip(core, found):
                seen.setdefault((q["id"], p["library"], p["id"]), []).append(s)
        n = sum(total.values())
        print(f"\n{run.name}\n  {n} beklenen yer")
        for i, name in enumerate(STAGES):
            print(f"  {name:22} {total[i]:4}  %{100 * total[i] / max(n, 1):.0f}")
        print(f"  beklenen yerlerin hiçbiri cevapta olmayan sorular: {', '.join(empty) or 'yok'}")
        print(f"  hatayla biten (sayılmadı): {', '.join(failed) or 'yok'}")
    if len(runs) > 1:
        print(f"\n{len(runs)} koşu birlikte, {len(seen)} yer")
        print("  en az bir koşuda cevapta:", sum(0 in v for v in seen.values()))
        print("  her koşuda cevapta:", sum(set(v) == {0} for v in seen.values()))
        print("  hiçbir koşuda görünmedi:", sum(set(v) == {3} for v in seen.values()))
    if "--yerler" in sys.argv:
        for (q, library, ident), v in seen.items():
            print(q, library, ident, " ".join(str(s) for s in v))


if __name__ == "__main__":
    main()
