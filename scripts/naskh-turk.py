"""Sitenin Noto Naskh'ında Türk hattının çeker esresi (B9, 2026-12-02; docs/b9-turk-hatti.md).

Risale metinleri (erisale, risaleoku) çeker esreyi U+06EA (ARABIC EMPTY CENTRE LOW STOP) ile yazar; kaynak siteler
kendi yazı tipleriyle dikey esre çizer, Noto Naskh ise Unicode'daki şeklini (harfin altında küçük halka). Metin
değiştirilmez (`text` asla değişmez): yazı tipinin cmap'inde U+06EA, çeker esrenin Unicode karşılığı U+0656'nın
(ARABIC SUBSCRIPT ALEF) glifine bağlanır. İki işaret de altta ve aynı birleşme sınıfında (220); konumlanma glife
bağlı olduğu için U+0656'nınkiyle aynı olur. Tanzil'in Medine metninde U+06EA tek yerde (11:41, imâle) geçer, orada da
dikey esre görünür (kabul edildi).

Dosyalar yerinde değişir, betik ikinci kez çalışınca bir şey yapmaz:

    uv run --no-project --with fonttools --with brotli python scripts/naskh-turk.py
"""
from __future__ import annotations

from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = [ROOT / "site" / "fonts" / "naskh.woff2",
         ROOT / "src" / "risale_mcp" / "sohbet_assets" / "naskh.woff2",
         ROOT / "scripts" / "oku-fonts" / "NotoNaskhArabic-Regular.ttf"]
REMAP = {0x06EA: 0x0656}        # çeker esre


def main() -> None:
    for path in FONTS:
        font = TTFont(path)
        changed = False
        for table in font["cmap"].tables:
            if not table.isUnicode():
                continue
            for src, dst in REMAP.items():
                if dst in table.cmap and table.cmap.get(src) != table.cmap[dst]:
                    table.cmap[src] = table.cmap[dst]
                    changed = True
        if changed:
            font.save(path)
        print(f"{path.relative_to(ROOT)}: {'değişti' if changed else 'zaten hazır'}")


if __name__ == "__main__":
    main()
