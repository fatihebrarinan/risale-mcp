"""S13.20: sohbetin İngilizce arayüzü: dilin seçimi (adres, çerez, başlık) ve İngilizce sayfada Türkçe kalmaması."""

import re

import pytest
from starlette.testclient import TestClient

from risale_mcp import dil
from risale_mcp.sohbet_hesap import Config, LogMailer, Store, build_app

ASSETS = dil.__file__.rsplit("/", 1)[0] + "/sohbet_assets/"
# İngilizce sayfada kalabilecek Türkçe kelimeler: dil seçimindeki "Türkçe" ve özel adlar
ALLOWED = {"Türkçe", "Bediüzzaman", "Nursî", "Âyinedâr"}
TURKISH = re.compile(r"\w*[çğışöüÇĞİŞÖÜ]\w*")


def turkish_words(text: str) -> set[str]:
    """Okuyucunun gördüğü Türkçe kelimeler: yorumlar, stil, betik, alıntının kendisi (eserin metni Türkçe kalır) ve
    künye satırı (eser ve bölüm adları) sayılmaz."""
    for pattern in (r"<!--.*?-->", r"/\*.*?\*/", r"<style>.*?</style>", r"<script[^>]*>.*?</script>",
                    r"<blockquote.*?</blockquote>", r'<p class="kaynak">.*?</p>'):
        text = re.sub(pattern, "", text, flags=re.S)
    return set(TURKISH.findall(text)) - ALLOWED


@pytest.fixture
def client(tmp_path):
    app = build_app(Store(tmp_path / "s.db"), LogMailer(tmp_path / "e.log"), Config(prefix="/"))
    return TestClient(app, base_url="https://chat.example.org", follow_redirects=False)


def test_resolve():
    assert dil.resolve("a ⟦Merhaba|Hello⟧ b ⟦x|⟧", "tr") == "a Merhaba b x"
    assert dil.resolve("a ⟦Merhaba|Hello⟧ b ⟦x|⟧", "en") == "a Hello b "
    assert dil.resolve("{{ if (a || b) }}", "en") == "{{ if (a || b) }}"       # süslü parantez ve | dokunulmaz


def test_detect_order():
    def scope(path="/", cookie=None, header=None, query="", accept=None, agent=None):
        headers = [(b"cookie", f"dil={cookie}".encode())] if cookie else []
        if header:
            headers.append((b"x-dil", header.encode()))
        if accept:
            headers.append((b"accept-language", accept.encode()))
        if agent:
            headers.append((b"user-agent", agent.encode()))
        return {"type": "http", "path": path, "headers": headers, "query_string": query.encode()}
    # (dil, çereze yazılacak, Ayarlar'da seçili görünen; None: tarayıcıya göre)
    assert dil.detect(scope()) == ("tr", None, None)
    assert dil.detect(scope("/en/")) == ("en", "en", "en")
    assert dil.detect(scope("/en/", cookie="en")) == ("en", None, "en")
    assert dil.detect(scope("/giris", cookie="en")) == ("en", None, "en")
    assert dil.detect(scope("/", cookie="en", query="dil=tr")) == ("tr", "tr", "tr")
    assert dil.detect(scope("/api/sor", cookie="tr", header="en")) == ("en", None, "tr")
    assert dil.detect(scope("/en/privacy")) == ("tr", None, None)           # İngilizce belge seçimi değiştirmez
    assert dil.detect(scope("/sohbet/en/", cookie="tr"), "/sohbet/") == ("en", "en", "en")
    # tarayıcının dili (temadaki "Sistem" gibi): Türkçe tarayıcıya Türkçe, başka her dile İngilizce; çerez önce gelir
    assert dil.detect(scope(accept="tr-TR,tr;q=0.9,en;q=0.8")) == ("tr", None, None)
    assert dil.detect(scope(accept="de-DE,de;q=0.9")) == ("en", None, None)
    assert dil.detect(scope(accept="en;q=0.5,tr;q=0.9")) == ("tr", None, None)       # ağırlık sırası
    assert dil.detect(scope(accept="en-US,tr;q=0.9")) == ("en", None, None)          # ağırlıksız dil 1 sayılır
    assert dil.detect(scope(accept="ar", cookie="tr")) == ("tr", None, "tr")
    assert dil.detect(scope(accept="en-GB", agent="Mozilla/5.0 (compatible; bingbot/2.0)")) == ("tr", None, None)
    # tarayıcısı İngilizce olan /en/'de otomatikte kalır, Türkçe çerezi de silinir
    assert dil.detect(scope("/en/", accept="en-US")) == ("en", None, None)
    assert dil.detect(scope("/en/", accept="en-US", cookie="tr")) == ("en", dil.AUTO, None)
    # Ayarlar › Dil › Tarayıcıya göre: çerez silinir
    assert dil.detect(scope(query="dil=oto", cookie="en", accept="tr")) == ("tr", dil.AUTO, None)
    assert dil.detect(scope(query="dil=oto", accept="fr")) == ("en", None, None)


def test_browser_language_redirects_and_auto_clears_cookie(client):
    r = client.get("/", headers={"Accept-Language": "de-DE,de;q=0.9"}, follow_redirects=False)
    assert r.status_code == 302 and r.headers["location"] == "/en/" and "set-cookie" not in r.headers
    r = client.get("/en/", headers={"Accept-Language": "de-DE"})
    assert '<html lang="en">' in r.text and "dil=" not in r.headers.get("set-cookie", "")
    assert "Accept-Language" in r.headers["vary"]
    r = client.get("/", headers={"Accept-Language": "tr-TR"}, follow_redirects=False)
    assert r.status_code == 200 and '<html lang="tr">' in r.text
    client.cookies.set("dil", "en")
    r = client.get("/?dil=oto", headers={"Accept-Language": "tr"}, follow_redirects=False)
    assert "dil=;" in r.headers["set-cookie"] and "Max-Age=0" in r.headers["set-cookie"]
    assert '<html lang="tr">' in r.text


def test_language_choice_links():
    tokens = dil.LANG.set("en"), dil.CHOSEN.set(None)
    try:
        assert 'href="/s/?dil=oto" aria-current="true">Browser language' in dil.choice_links("/s/")
        dil.CHOSEN.set("tr")
        links = dil.choice_links("/s/")
        assert 'href="/s/?dil=tr" aria-current="true"' in links and links.count("aria-current") == 1
    finally:
        dil.LANG.reset(tokens[0])
        dil.CHOSEN.reset(tokens[1])


def test_english_page_sets_cookie_and_root_redirects(client):
    r = client.get("/en/")
    assert r.status_code == 200 and '<html lang="en">' in r.text
    assert "dil=en" in r.headers["set-cookie"] and "SameSite=Lax" in r.headers["set-cookie"]
    r = client.get("/", cookies={"dil": "en"})
    assert r.status_code == 302 and r.headers["location"] == "/en/"
    r = client.get("/?dil=tr", cookies={"dil": "en"})
    assert r.status_code == 200 and '<html lang="tr">' in r.text and "dil=tr" in r.headers["set-cookie"]
    assert client.get("/en").headers["location"] == "/en/"


def test_template_has_no_turkish_in_english():
    html = open(ASSETS + "sohbet.html", encoding="utf-8").read()
    assert not turkish_words(dil.resolve(html, "en"))
    assert dil.resolve(html, "tr").count("⟦") == 0


def test_account_pages_and_code_mail_in_english(tmp_path):
    mailer = LogMailer(tmp_path / "e.log")
    c = TestClient(build_app(Store(tmp_path / "s.db"), mailer, Config(prefix="/")), base_url="https://chat.example.org",
                   follow_redirects=False)
    c.cookies.set("dil", "en")
    for path in ("/giris", "/kayit", "/parola"):
        page = c.get(path).text
        assert '<html lang="en">' in page and "⟦" not in page and not turkish_words(page), (path, turkish_words(page))
    page = c.post("/kayit", data={"email": "a@example.org"}).text
    assert "Enter the code" in page and 'kod.js?l=en' in page and not turkish_words(page)
    to, subject, text = mailer.sent[-1]
    assert subject.startswith("Your ") and "verification code" in text and not turkish_words(subject + text)
    js = c.get("/kod.js?l=en").text
    assert "⟦" not in js and "Sending the e-mail" in js
    page = c.post("/kayit/kod", data={"email": "a@example.org", "code": "000000", "password": "x" * 12,
                                       "password2": "y" * 12}).text
    assert "do not match" in page


def test_chat_page_in_english():
    import html as _html
    from risale_mcp import kipler, sohbet
    token = dil.LANG.set("en")
    try:
        libs = [{"id": "tefsir", "title": "Tafsir", "hint": "x"}]
        for general in (False, True):
            page = sohbet.page(Config(), "", libs, general=general, guest=True)
            assert '<html lang="en">' in page and "⟦" not in page
            shown = re.sub(r'"base": "[^"]*"', "", _html.unescape(page))     # kipin iç anahtarı (Türkçe kalır)
            assert not turkish_words(shown), turkish_words(shown)
            exists = (sohbet.ASSETS / sohbet._example_file(general)).exists()   # yoksa rehber ve örnek gizli
            assert f'data-ornek="{int(exists)}"' in page
            if exists:
                assert 'data-ornek-baslik="How does a person strengthen their faith?"' in page
        titles = {k["id"]: k for k in kipler.public(True)}
        assert titles["tarama"]["title"] == "Topic survey" and titles["tarama"]["base"] == "Konu taraması"
        assert titles["ayet"]["answered"] == "Answered as a verse study"
    finally:
        dil.LANG.reset(token)
    assert kipler.public(True)[0]["title"] == "Otomatik"


def test_server_texts_follow_page_language():
    from risale_mcp import kutuphaneler, sohbet, tercume, yerler
    system = "x " + sohbet.PAGE_LANGUAGE
    page = {"listing": [{"id": "sozler/10", "ref": "Sözler › Onuncu Söz", "why": ["named", "words"], "words": 1200}],
            "count": {"sentences": 2340, "places": 12}, "terms": ["haşir"], "query": "haşir"}
    assert sohbet.status_line(None, "list_works", {}) == "Eserlerin listesine bakılıyor"
    assert sohbet.page_language(system) == system and tercume.version() == tercume.PROMPT_VERSION
    token = dil.LANG.set("en")
    try:
        assert sohbet.status_line(None, "list_works", {}) == "Looking at the list of works"
        assert kutuphaneler.status_line("hadis", "search_hadith", {"query": "niyet"}).startswith("Searching the hadith")
        assert sohbet.page_language(system).endswith("the page's language, English.")
        assert tercume.version() == tercume.PROMPT_VERSION + "-en" and tercume.label() == "AI translation"
        block = yerler.block(page, None, lambda _: False)
        assert "Places where the topic is treated" in block and "words in 1,200 sentences" in block
        assert sohbet.L(*sohbet.CHECKING).startswith("Checking")
    finally:
        dil.LANG.reset(token)


def test_english_about_page():
    from risale_mcp import sohbet_hesap
    page = sohbet_hesap.doc_page("en/about", Config())
    assert '<html lang="en">' in page and 'href="/sohbet/hakkinda" hreflang="tr"' in page
    assert 'href="/sohbet/en/about">About</a>' in page and "{{" not in page
    assert 'hreflang="en">English</a>' in sohbet_hesap.doc_page("hakkinda", Config())


def test_english_panel_card_and_share_follow_language():
    """S13.20 tarama: panelin âyet ve hadis satırları, Kur'ân'ın adı ve kaynağı, paylaşım kartı, manifest, paylaşılan
    turun dili."""
    from risale_mcp import ayet_isareti, cite_dili, paylasim, sohbet, sohbet_hesap
    config = Config(site="https://chat.example", prefix="/sohbet/")
    dil.LANG.set("tr")                                     # önceki testler bağlamda dil bırakabilir
    assert sohbet_hesap.card_image() == "paylasim.jpg"
    assert sohbet_hesap.manifest(config)["start_url"] == "/sohbet/"
    turn = paylasim.turn_of("Soru?", {"markdown": "Cevap"}, 0)
    assert "lang" not in turn                              # Türkçede alan yok: eski imzalar değişmez
    assert paylasim.turn_of("Q?", {"markdown": "A", "lang": "en"}, 0)["lang"] == "en"
    assert "lang" in paylasim.TURN_KEYS
    token = dil.LANG.set("en")
    try:
        assert sohbet_hesap.card_image() == "paylasim-en.jpg"
        assert (sohbet.ASSETS / sohbet_hesap.card_image()).exists()
        assert sohbet_hesap.manifest(config)["start_url"] == "/sohbet/en/"
        assert sohbet.library_title("hadis") == "Hadith"
        assert dil.L(ayet_isareti.TITLE, ayet_isareti.TITLE_EN) == "The Qur'an"
        assert cite_dili.embedded_line("Hadis: Buhârî, Ezân: 148 (doğrulanmadı)", dil.current()) == \
            "Hadith: Buhârî, Ezân: 148 (not verified)"
    finally:
        dil.LANG.reset(token)


def test_js_has_no_template_in_plain_quotes():
    """`${…}` yalnız ters tırnaklı şablonda çalışır: tek tırnakta okuyucu kodu görür (S13.20'de "Yükleniyor…")."""
    from risale_mcp import sohbet
    js = (sohbet.ASSETS / "sohbet.js").read_text(encoding="utf-8")
    assert not re.findall(r"'[^'`\n]*\$\{[^'\n]*'", js)


def test_manifest_language_from_address_without_cookie(client):
    r = client.get("/manifest.webmanifest?l=en", headers={"Accept-Language": "tr"})
    assert r.json()["start_url"] == "/en/" and "set-cookie" not in r.headers
    assert client.get("/manifest.webmanifest", headers={"Accept-Language": "de"}).json()["start_url"] == "/"


def test_js_source_names_match_python():
    """Eski konuşmanın Kur'ân kaynak satırı sayfanın dilinde (sohbet.js `SOURCE_NAMES` = `ayet_isareti.SOURCE_*`)."""
    from risale_mcp import ayet_isareti as a, sohbet
    js = (sohbet.ASSETS / "sohbet.js").read_text(encoding="utf-8")
    for tr, en in ((a.SOURCE_TURK, a.SOURCE_TURK_EN), (a.SOURCE_MEDINE, a.SOURCE_MEDINE_EN)):
        assert f'"{tr}": "{en}"' in js
    assert f'L("{a.TITLE}", "{a.TITLE_EN}")' in js


def _cookies_for(host: str, path: str = "/", cookie: str | None = None, accept: str = "tr", html: bool = True):
    """Ara katmandan geçen bir isteğin `Set-Cookie` satırları."""
    import asyncio
    sent = []

    async def app(scope, receive, send):
        kind = b"text/html; charset=utf-8" if html else b"application/json"
        await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", kind)]})
        await send({"type": "http.response.body", "body": b""})

    async def send(message):
        sent.append(message)

    headers = [(b"host", host.encode()), (b"accept-language", accept.encode()), (b"x-forwarded-proto", b"https")]
    if cookie:
        headers.append((b"cookie", cookie.encode()))
    path, _, query = path.partition("?")
    scope = {"type": "http", "path": path, "query_string": query.encode(), "headers": headers}
    asyncio.run(dil.LangMiddleware(app, "/")(scope, None, send))
    return [v.decode() for k, v in sent[0]["headers"] if k == b"set-cookie"]


def test_language_cookie_shared_with_ayinedar_sites():
    """S13.20 (2026-12-14): ayinedar.org altında dil çerezi alan adının tamamında, sitelerle ortak; eski, yalnız sohbete
    ait çerez her yazışta silinir; yerelde çerez eskisi gibi."""
    chosen = _cookies_for("chat.ayinedar.org", "/?dil=en")
    assert chosen == ["dil=; Max-Age=0; Path=/; SameSite=Lax; Secure",
                      "dil=en; Max-Age=31536000; Domain=ayinedar.org; Path=/; SameSite=Lax; Secure"]
    auto = _cookies_for("chat.ayinedar.org", "/?dil=oto", cookie="dil=en")
    assert "dil=; Max-Age=0; Domain=ayinedar.org; Path=/; SameSite=Lax; Secure" in auto
    moved = _cookies_for("chat.ayinedar.org", "/", cookie="dil=tr", accept="de")       # eski çerez ortak biçime taşınır
    assert moved[-1].startswith("dil=tr; Max-Age=31536000; Domain=ayinedar.org")
    assert _cookies_for("chat.ayinedar.org", "/api/x", cookie="dil=tr", html=False) == []
    assert _cookies_for("chat.ayinedar.org", "/") == []                                 # seçim yoksa çerez yok
    assert _cookies_for("127.0.0.1", "/?dil=en") == ["dil=en; Max-Age=31536000; Path=/; SameSite=Lax; Secure"]
    assert not dil.shared([(b"host", b"ayinedar.org.evil.com")]) and dil.shared([(b"host", b"ayinedar.org:443")])
