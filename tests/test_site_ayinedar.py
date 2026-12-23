"""Çatı sitesinin (ayinedar.org) kullanıcının kararıyla kilitlenen yerleri."""

from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site-ayinedar"


def test_no_ayah_count_on_home():
    """S16.1 (kullanıcının kararı, 2026-11-29): ana sayfanın sayılarında âyet sayısı yok. S13.23.2'de çıkmıştı, S14.5'te
    çatı yeniden yazılırken geri girdi."""
    for page in ("index.html", "en/index.html"):
        text = (SITE / page).read_text(encoding="utf-8")
        assert "sayi:ayet" not in text, page


def test_home_links_back_from_chat_read_lab():
    """S16.1: sohbet, okuma platformu ve ar-ge masası ana sayfaya döner."""
    root = Path(__file__).resolve().parents[1]
    assert 'class="marka" href="{{HOME}}/"' in (root / "src/risale_mcp/sohbet_assets/sohbet.html").read_text(encoding="utf-8")
    for f in ("scripts/oku-app.html", "scripts/masa-giris.py",
              "scripts/taslak/d1-masa-sablon.html", "src/risale_mcp/site_auth.py"):
        assert "ayinedar.org" in (root / f).read_text(encoding="utf-8"), f
