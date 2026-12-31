"""scripts/site-uret.py: Markdown eklemeleri ve taslağın siteye çıkmaması (S9)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("site_uret", ROOT / "scripts" / "site-uret.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def test_table_box_and_arabic():
    out = S.markdown(":::kisa\nKısa **cevap**.\n:::\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n> قال الله تعالى\n\nMetin «لا يستحيي» burada.")
    assert '<div class="note box box-kisa">' in out and "<strong>Kısa cevap</strong>" in out
    assert "<th>A</th>" in out and "<td>2</td>" in out
    assert '<blockquote dir="rtl" lang="ar">' in out
    assert '<span lang="ar" dir="rtl">لا يستحيي</span>' in out


def test_heading_ids():
    assert S.markdown("## Neden \"tefsir\" denmiyor") == '<h2 id="neden-tefsir-denmiyor">Neden "tefsir" denmiyor</h2>'


def test_draft_meta(tmp_path):
    p = tmp_path / "2026-01-01-x.md"
    p.write_text("---\nbaslik: X\ntarih: 2026-01-01\nozet: Ö\ndurum: taslak\n---\n\nGövde.\n", encoding="utf-8")
    post = S.read_post(p, S.KINDS["calismalar"])
    assert post.draft and post.preview_path == "/onizleme/calismalar/2026-01-01-x.html"
    assert "noindex" in S.post_page(post, preview=True)
    assert "noindex" not in S.post_page(post)


def test_set_meta():
    text = "---\nbaslik: X\ntarih: 2026-01-01\ndurum: taslak\n---\n\nGövde.\n"
    new = S._set_meta(S._set_meta(text, "durum", "yayinda"), "tarih", "2026-02-02")
    assert "durum: yayinda" in new and "tarih: 2026-02-02" in new and new.endswith("Gövde.\n")


def test_connector_pages_canonical_on_connect():
    """S13.22: eklenti sayfaları iki alan adında aynı dosyalardır, kanonik adres `connect.ayinedar.org`."""
    pages = sorted((ROOT / "site").glob("*.html")) + sorted((ROOT / "site" / "en").glob("*.html"))
    assert pages
    for page in pages:
        text = page.read_text(encoding="utf-8")
        rel = "/" + page.relative_to(ROOT / "site").as_posix()
        rel = rel[: -len("index.html")] if rel.endswith("index.html") else rel
        assert text.count('rel="canonical"') == 1, page
        assert f'<link rel="canonical" href="https://connect.ayinedar.org{rel}">' in text, page
        assert f'<meta property="og:url" content="https://connect.ayinedar.org{rel}">' in text, page
    assert "https://risalemcp.com" not in (ROOT / "site" / "sitemap.xml").read_text(encoding="utf-8")
    assert "Sitemap: https://connect.ayinedar.org/sitemap.xml" in (ROOT / "site" / "robots.txt").read_text()


def test_canonical_skips_noindex(tmp_path):
    page = S.SITE / "x.html"
    text = '<meta name="robots" content="noindex">\n<meta name="description" content="d">\n<link rel="canonical" href="eski">'
    assert "canonical" not in S.canonical(text, page)
    assert '<link rel="canonical" href="https://connect.ayinedar.org/x.html">' in S.canonical('<meta name="description" content="d">', page)


def test_library_death_year_from_openiti_id():
    """S27: vefat yılı tahmin edilmez, OpenITI kimliğinin başındaki hicrî yıldan okunur; yoksa boş."""
    assert S._died("0275AH/data/0256Bukhari/0256Bukhari.Sahih/0256Bukhari.Sahih.JK000110-ara1") == 256
    assert S._died(None, "1162IbnMuammadAbuFidaCajluni/1162IbnMuammadAbuFidaCajluni.KashfKhafa/x") == 1162
    assert S._died('{"site": "archive_org"}') is None and S._died(None, None) is None
    out = S._table(["Eser", "Dil"], [["Sözler", "Türkçe"]])
    assert '<table class="kutuphane">' in out and "<td>Sözler</td><td>Türkçe</td>" in out


def test_frame_keeps_quote_footer(tmp_path, monkeypatch):
    # B22: alıntının kaynak satırı (`<blockquote>…<footer>`, d1-okur) sitenin alt bilgisi sanılmaz
    monkeypatch.setattr(S, "CATI", tmp_path)
    page = tmp_path / "x.html"
    page.write_text('<meta name="robots" content="noindex">\n<nav></nav>\n'
                    '<blockquote class="quote"><p>"Söz."</p><footer>Eser › Bölüm</footer></blockquote>\n'
                    '<footer></footer>\n', encoding="utf-8")
    assert S.frame(page)
    text = page.read_text(encoding="utf-8")
    assert "<footer>Eser › Bölüm</footer></blockquote>" in text
    assert text.count(S.FOOTER_CATI) == 1 and text.rstrip().endswith(S.FOOTER_CATI)
    assert "instagram.com/ayinedar.ai" in S.FOOTER_CATI and "instagram.com/ayinedar.ai" in S.FOOTER_CATI_EN


def test_arrange_skeleton_idempotent():
    # S28.7: üst bölüm <main>'in önünde, alt bilgi ardında, başlık sayfa başında, uzun sayfada yan sütun
    old = ('<body>\n<main>\n<nav><a href="/">x</a></nav>\n\n<h1>Başlık</h1>\n<p class="lead">Giriş.</p>\n\n'
           '<h2>Bir</h2>\n<p>a</p>\n<h2>İki</h2>\n<p>b</p>\n<h2>Üç</h2>\n<blockquote><footer>Kaynak</footer></blockquote>\n'
           '\n<footer>eski</footer>\n</main>\n</body>\n')
    once = S.arrange(old, S.nav_cati(), S.FOOTER_CATI, side="Bu sayfada")
    assert once.index("<!-- ust -->") < once.index("<main") < once.index("</main>") < once.index("<!-- alt -->")
    assert "eski" not in once and "<footer>Kaynak</footer>" in once
    assert '<main class="yanli">\n<header class="sayfa-bas">\n<h1>Başlık</h1>' in once
    assert '<li><a href="#iki">İki</a></li>' in once and '<h2 id="iki">İki</h2>' in once
    assert S.arrange(once, S.nav_cati(), S.FOOTER_CATI, side="Bu sayfada") == once
    short = S.arrange(old.replace("<h2>Üç</h2>\n", ""), S.nav_cati(), S.FOOTER_CATI, side="Bu sayfada")
    assert "<!-- yan -->" not in short and "<main>" in short


def test_connect_title_uses_site_name():
    """S28.8: connect.'in sayfa başlıklarında site adı "Âyinedâr · Eklentiler" (İngilizcede "Connectors")."""
    tr, en = S.SITE / "hadis.html", S.SITE / "en" / "hadith.html"
    assert S.connect_title("<title>Hadis · Risale-i Nur MCP</title>", tr) == "<title>Hadis · Âyinedâr · Eklentiler</title>"
    assert S.connect_title("<title>Risale-i Nur MCP</title>", en) == "<title>Âyinedâr · Connectors</title>"
    done = "<title>Hadis · Âyinedâr · Eklentiler</title>"
    assert S.connect_title(done, tr) == done


def test_live_logo_books_match_logo_file():
    """S28.8: dönen kitaplar logonun formülüyle çizilir; θ=0'da (ve yazının yumuşak geçişiyle) dosyadaki çizimin aynısı."""
    import re
    paths = re.findall(r'<path fill="#4b5a2a" fill-rule="evenodd" d="([^"]+)"',
                       (ROOT / "tasarim" / "simge" / "simge-acik.svg").read_text(encoding="utf-8"))
    books = S.logo_books()
    assert len(paths) == len(books) == 7
    for (deg, r1), d in zip(books, paths):
        assert S.book_path(deg, r1) == d
        assert S.book_path(deg, r1, text_fade=True) == d
    assert S.live_logo().count('data-a="') == 7


def test_chat_logo_turns_like_the_home_page():
    """S38: sohbetin yavaş dönen simgesi ana sayfadakiyle aynı çizimdir (üretilen SVG ve `draw` kodu)."""
    import re
    assets = ROOT / "src" / "risale_mcp" / "sohbet_assets"
    logo = re.search(r"<!-- simge-canli -->(.*?)<!-- /simge-canli -->", (assets / "sohbet.html").read_text(encoding="utf-8"), re.S)
    assert logo.group(1) == S.live_logo(glint=False) and "parilti" not in logo.group(1)
    draw = [re.search(r"const draw = \(b, turn\) => \{.*?setAttribute\(\"d\", d\);", p.read_text(encoding="utf-8"), re.S).group(0)
            for p in (assets / "sohbet.js", ROOT / "site-ayinedar" / "site.js")]
    assert re.sub(r"\s+", " ", draw[0]) == re.sub(r"\s+", " ", draw[1])


def test_lang_redirect_on_turkish_pages_with_counterpart():
    """S13.20: Türkçe sayfa İngilizce karşılığına tarayıcının diliyle gider (seçim yoksa); İngilizce sayfa, karşılığı
    olmayan sayfa (çatının belgeleri, 404) ve yazılar yönlendirmez; üretim iki kez çalışınca satır çoğalmaz."""
    theme = '<script>try{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}catch(e){}</script>\n'
    head = "<html><head>\n" + theme + "</head></html>"
    once = S.lang_redirect(head, "/en/hadith.html")
    assert once.count("<script data-dil>") == 1 and once.index(theme) < once.index("data-dil")
    assert 'location.replace("/en/hadith.html"' in once and "/^tr\\b/i" in once and "bot|crawl" in once
    line = once[once.index("<script data-dil>"):]
    assert "document.cookie" in line and "localStorage" not in line.split("</script>")[0]   # seçim sohbetle ortak çerezde
    assert S.lang_redirect(once, "/en/hadith.html") == once
    assert "data-dil" not in S.lang_redirect(once, None)
    pages = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
             for root in ("site", "site-ayinedar") for p in (ROOT / root).rglob("*.html")}
    with_line = {name for name, text in pages.items() if "<script data-dil>" in text}
    assert {"site/index.html", "site/hadis.html", "site-ayinedar/index.html", "site-ayinedar/kutuphane.html"} <= with_line
    assert not any("/en/" in name for name in with_line)
    assert not {"site-ayinedar/belgeler.html", "site-ayinedar/404.html", "site-ayinedar/yenilikler.html"} & with_line
    assert all(text.count("<script data-dil>") == 1 for name, text in pages.items() if name in with_line)
