"""Ortak tasarım sistemi (S28.3): palet kontrastı, üretilen dosyaların modülle eşliği, logo ve yazı tipi dosyaları."""
import pytest

from risale_mcp import tasarim

OUT = tasarim.OUT


@pytest.mark.parametrize("theme", sorted(tasarim.PALETTE))
def test_contrast(theme):
    pal = tasarim.PALETTE[theme]
    low = [(fg, bg, round(tasarim.contrast(pal[fg], pal[bg]), 2)) for fg, bg in tasarim.CONTRAST_PAIRS
           if tasarim.contrast(pal[fg], pal[bg]) < 4.5]
    assert not low


def test_themes_have_same_tokens():
    assert set(tasarim.PALETTE["acik"]) == set(tasarim.PALETTE["koyu"])


def test_generated_files_in_sync():
    """tasarim/ elle düzenlenmez: dosyalar modülün ürettiğiyle aynı olmalı (değişince: python -m risale_mcp.tasarim uret)."""
    assert (OUT / "ayinedar.css").read_text(encoding="utf-8") == tasarim.css()
    assert (OUT / "ornek.html").read_text(encoding="utf-8") == tasarim.sample_page()


def test_font_files_present():
    for fname, *_ in tasarim.FONTS:
        assert (OUT / "fonts" / fname).stat().st_size > 10_000, fname
        assert f'url("fonts/{fname}")' in tasarim.css()
    assert (OUT / "fonts" / "kuran.woff2").read_bytes() == tasarim.KURAN.read_bytes()
    for lic in ("fraunces", "literata", "inter", "scheherazadenew"):
        assert "SIL OPEN FONT LICENSE" in (OUT / "fonts" / f"OFL-{lic}.txt").read_text(encoding="utf-8").upper()


def test_logos_transparent():
    """Logo zemine bağlı değil: zemin renginde çizgi ya da maske yok, kapak yazıları evenodd delik."""
    names = {p.name for p in (OUT / "simge").glob("*.svg")} - set(tasarim.icons())   # zeminli simgeler ayrı denetlenir
    for kind in ("simge", "simge-16px", "yatay", "alt-alta"):
        for theme in ("acik", "koyu"):
            assert f"{kind}-{theme}.svg" in names
    for name in names:
        svg = (OUT / "simge" / name).read_text(encoding="utf-8")
        assert "BG" not in svg and "<mask" not in svg and "<text" not in svg and "<rect" not in svg, name
        if not name.startswith("simge-16px"):
            assert 'fill-rule="evenodd"' in svg, name


def test_icons_in_sync():
    """S28.5: sekme ve uygulama simgeleri simge dosyalarından üretilir (`tasarim simgeler`); sekme simgesi zeminsiz,
    temaya göre açık ya da koyu, öbürleri kum zeminli; çatı ve sohbet aynı sekme simgesini taşır."""
    icons = tasarim.icons()
    for name, text in icons.items():
        assert (OUT / "simge" / name).read_text(encoding="utf-8") == text, f"{name} eski: python -m risale_mcp.tasarim simgeler"
    assert "<rect" not in icons["sekme.svg"] and "prefers-color-scheme:dark" in icons["sekme.svg"]
    kum = tasarim.PALETTE["acik"]["soft"]
    assert all(f'fill="{kum}"' in t for n, t in icons.items() if n != "sekme.svg")
    root = OUT.parent
    for copy in ("site-ayinedar/icon.svg", "site-ayinedar/icon-kucuk.svg", "src/risale_mcp/sohbet_assets/icon-kucuk.svg"):
        assert (root / copy).read_text(encoding="utf-8") == icons["sekme.svg"], f"{copy} eski: scripts/ikon-ayinedar.sh"


def test_arabic_font_renamed_and_kasra_mapped():
    ttlib = pytest.importorskip("fontTools.ttLib")
    pytest.importorskip("brotli")
    for fname in ("ayinedar-arapca.woff2", "ayinedar-arapca-kalin.woff2"):
        font = ttlib.TTFont(OUT / "fonts" / fname)
        cmap = font.getBestCmap()
        assert cmap[0x06EA] == cmap[0x0656]
        for rec in font["name"].names:
            if rec.nameID in (1, 3, 4, 6, 16, 17):
                assert not any(r in rec.toUnicode() for r in tasarim.RESERVED), (fname, rec.nameID)


def test_site_copies_in_sync():
    """İki site /tasarim/'i, sohbet static/tasarim/'i kaynaktan alır (site-uret.py kopyalar): kopyalar kaynakla aynı
    (S28.4)."""
    root = OUT.parent
    sources = [p for p in OUT.rglob("*") if p.is_file() and p.name != "ornek.html"]
    for site in ("site", "site-ayinedar", "src/risale_mcp/sohbet_assets"):
        for src in sources:
            dst = root / site / "tasarim" / src.relative_to(OUT)
            assert dst.read_bytes() == src.read_bytes(), f"{dst} eski: python3 scripts/site-uret.py"
    assert '@import url("/tasarim/ayinedar.css' in (root / "site" / "style.css").read_text(encoding="utf-8")
