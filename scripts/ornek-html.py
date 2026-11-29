"""S16: çatının ana sayfasındaki örnek cevaplar, sohbetin örnek dosyalarından (`sohbet ornek --cikti …`).

    uv run python scripts/ornek-html.py <birinci.json> <ikinci.json>

Cevaplar kısaltılmaz ve düzeltilmez (kullanıcının ilkesi): betik yalnız Markdown'u sayfanın HTML'ine çevirir ve
`site-ayinedar/index.html`'deki iki `<article class="example">`'ın sorusunu ve cevabını değiştirir. Sonra
`python3 scripts/site-uret.py` ve `scripts/deploy.sh --site`.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "site-ayinedar" / "index.html"
ARABIC = re.compile(r"[؀-ۿ]")
ARTICLE = re.compile(r'(<div class="msg user">)(.*?)(</div>\s*<div class="answer">\n)(.*?)(\n      </div>\n    </div>\n  </article>)',
                     re.S)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", text)


def blocks(markdown: str) -> list[str]:
    out = []
    for block in re.split(r"\n\s*\n", markdown.strip()):
        lines = block.split("\n")
        if lines[0].startswith(">"):
            body = " ".join(re.sub(r"^>\s?", "", line) for line in lines).strip()
            rtl = ' dir="rtl" lang="ar"' if ARABIC.search(body) and not re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]{3}", body) else ""
            out.append(f"<blockquote{rtl}><p>{inline(body)}</p></blockquote>")
        elif re.match(r"#{1,6} ", lines[0]) and len(lines) == 1:
            out.append(f"<p><strong>{inline(re.sub(r'^#+ ', '', lines[0]))}</strong></p>")
        elif all(re.match(r"[-*] ", line) for line in lines):
            items = "\n".join(f"  <li>{inline(line[2:])}</li>" for line in lines)
            out.append(f"<ul>\n{items}\n</ul>")
        else:
            out.append(f"<p>{'<br>'.join(inline(line) for line in lines)}</p>")
    return out


def answer_html(turn: dict) -> str:
    body, _, extra = turn["markdown"].partition("\n\n:::ek ")
    parts = blocks(body)
    if extra:
        title, *rest = extra.rstrip().removesuffix(":::").rstrip().split("\n")
        items = "\n".join(f"  <li>{inline(line[2:])}</li>" for line in rest if line.startswith("- "))
        parts.append(f'<details class="ek"><summary>{esc(title)}</summary>\n<ul>\n{items}\n</ul>\n</details>')
    if turn.get("sources"):
        lines = []
        for s in turn["sources"]:
            cite = s.get("cite_as") or s["id"]
            if s.get("library") == "kuran":
                cite = f"{s.get('library_title', 'Kur’ân-ı Kerîm')} › {cite}"
            name = f" · Kaynak: {s['source_name']}" if s.get("source_name") else ""
            lines.append(f"<li>{esc(cite + name)}</li>")
        parts.append("<h3>Kaynaklar</h3>\n<ol class=\"sources\">\n" + "\n".join(lines) + "\n</ol>")
    return "\n".join(parts)


def main() -> None:
    files = [Path(a) for a in sys.argv[1:]]
    if len(files) != 2:
        raise SystemExit(__doc__)
    turns = [json.loads(f.read_text(encoding="utf-8"))["turns"][0] for f in files]
    page = PAGE.read_text(encoding="utf-8")
    found = list(ARTICLE.finditer(page))
    if len(found) != 2:
        raise SystemExit(f"ana sayfada iki örnek bekleniyordu, {len(found)} bulundu")
    for m, turn in reversed(list(zip(found, turns))):
        new = m.group(1) + esc(turn["q"]) + m.group(3) + answer_html(turn) + m.group(5)
        page = page[:m.start()] + new + page[m.end():]
    PAGE.write_text(page, encoding="utf-8")
    print(f"{PAGE.relative_to(ROOT)}: iki örnek değişti")


if __name__ == "__main__":
    main()
