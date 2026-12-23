"""S30.1: kayıtlı sohbet cevaplarının hepsini bloklara çevirir ve kaybı sayar (`risale_mcp.bloklar`).

    uv run python scripts/s30-blok-denetim.py [klasör]      # varsayılan data/interim

Bakılanlar: bloklarda bulunmayan kelime, kaynağa gitmeyen numara, blokta kalan işaret (`**`, `[[`, `:::`), tercümesi
alıntıya bağlanmamış etiketli satır. Hepsi sıfır olmalı, kalan satır satır yazılır.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from risale_mcp import bloklar
from risale_mcp.paths import INTERIM_DIR


def answers(root: Path):
    seen = set()

    def walk(o):
        if isinstance(o, dict):
            md = o.get("markdown")
            if isinstance(md, str) and isinstance(o.get("sources"), list) and md not in seen:
                seen.add(md)
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for path in sorted(root.rglob("*.json*")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if '"markdown"' not in text:
            continue
        try:
            yield from walk(json.loads(text))
        except ValueError:
            for line in text.splitlines():
                try:
                    yield from walk(json.loads(line))
                except ValueError:
                    pass


def every(items):
    for b in items:
        yield b
        yield from every(b.get("blocks", []))


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else INTERIM_DIR
    kinds, trouble, by, total = Counter(), [], Counter(), 0
    for a in answers(root):
        total += 1
        got = bloklar.convert(a["markdown"], a["sources"])
        name = (a.get("question") or a.get("q") or "")[:60]
        if gone := bloklar.lost(a["markdown"], got["blocks"]):
            trouble.append(("kayıp", name, dict(gone.most_common(6))))
        known = {s["n"] for s in got["sources"]}
        for b in every(got["blocks"]):
            kinds[b["type"]] += 1
            by[b.get("translation", {}).get("by")] += b["type"] == "quote"
            refs = [r["n"] for r in b.get("refs", [])] + [s["ref"] for s in b.get("spans", []) if "ref" in s]
            if set(refs) - known:
                trouble.append(("numara", name, refs))
            if b["type"] != "places" and (m := re.search(r"\*\*|\[\[|:::", b["text"])):
                trouble.append(("işaret", name, b["text"][max(0, m.start() - 30):m.end() + 30]))
            if b["type"] == "paragraph" and bloklar.AI_LINE.match(b["text"]):
                trouble.append(("tercüme", name, b["text"][:90]))
    print(f"{total} cevap", dict(kinds), "alıntının tercümesi", dict(by))
    print(Counter(t[0] for t in trouble))
    for t in trouble[:60]:
        print(*t, sep=" | ")
    return bool([t for t in trouble if t[0] in ("kayıp", "numara")])


if __name__ == "__main__":
    sys.exit(main())
