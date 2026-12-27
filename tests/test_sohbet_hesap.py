"""S12.2: sohbet hesapları, e-posta doğrulama kodu, sınırlar."""

import re

import pytest
from starlette.testclient import TestClient

from risale_mcp import sohbet_hesap as sh
from risale_mcp.sohbet_hesap import COOKIE, Config, IpLimiter, LogMailer, Refused, Store, TooSoon, build_app

PW = "uzun-bir-parola"


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "sohbet.db")


@pytest.fixture
def mailer(tmp_path):
    return LogMailer(tmp_path / "eposta.log")


@pytest.fixture
def client(store, mailer):
    return TestClient(build_app(store, mailer, Config()), base_url="https://risalemcp.com", follow_redirects=False)


def last_code(mailer) -> str:
    return re.search(r"\b(\d{6})\b", mailer.sent[-1][2]).group(1)


def test_code_creates_account_then_resets_password(store):
    code, existing = store.new_code("Ali@Example.com", 100, now=1000)
    assert not existing and re.fullmatch(r"\d{6}", code)
    assert store.redeem("ali@example.com", code, PW, now=1010) is True
    assert store.login("ali@example.com", PW, now=1020) == (True, None)
    token = store.open_session("ali@example.com", now=1030)
    code, existing = store.new_code("ali@example.com", 100, now=2000)
    assert existing
    assert store.redeem("ali@example.com", code, "yeni-parola-123", now=2010) is False
    assert store.check(token, now=2020) is None                      # parola yenilenince oturumlar kapanır
    assert store.login("ali@example.com", "yeni-parola-123", now=2030)[0]


def test_code_single_use_expiry_and_attempts(store):
    code, _ = store.new_code("a@b.co", 100, now=1000)
    assert store.redeem("a@b.co", code, PW, now=1001)
    with pytest.raises(Refused):
        store.redeem("a@b.co", code, PW, now=1002)                   # bir kez
    code, _ = store.new_code("a@b.co", 100, now=2000)
    with pytest.raises(Refused, match="süresi"):
        store.redeem("a@b.co", code, PW, now=2000 + sh.CODE_MINUTES * 60 + 1)
    code, _ = store.new_code("a@b.co", 100, now=3000)
    wrong = f"{(int(code) + 1) % 10 ** 6:06d}"
    for _ in range(sh.CODE_ATTEMPTS):
        with pytest.raises(Refused):
            store.redeem("a@b.co", wrong, PW, now=3001)
    with pytest.raises(Refused, match="süresi"):
        store.redeem("a@b.co", code, PW, now=3002)                   # hak bitince doğru kod da geçmez


def test_short_password_does_not_spend_code(store):
    code, _ = store.new_code("a@b.co", 100, now=1000)
    with pytest.raises(Refused, match="en az"):
        store.redeem("a@b.co", code, "kisa", now=1001)
    assert store.redeem("a@b.co", code, PW, now=1002)


def test_send_limits(store):
    store.new_code("a@b.co", 100, now=1000)
    with pytest.raises(TooSoon):
        store.new_code("a@b.co", 100, now=1000 + sh.RESEND_SECONDS - 1)
    t = 1000
    for _ in range(sh.CODES_PER_EMAIL_DAY - 1):
        t += sh.RESEND_SECONDS + 1
        store.new_code("a@b.co", 100, now=t)
    with pytest.raises(Refused, match="bugün"):
        store.new_code("a@b.co", 100, now=t + sh.RESEND_SECONDS + 1)
    store.new_code("a@b.co", 100, now=t + 86400 + 1)                  # ertesi gün yeniden


def test_daily_site_limit(store):
    store.new_code("x1@b.co", 2, now=1000)
    store.new_code("x2@b.co", 2, now=1000)
    with pytest.raises(Refused, match="Bugünlük"):
        store.new_code("x3@b.co", 2, now=1000)


def test_ip_limiter_in_memory():
    lim = IpLimiter(per_hour=2)
    assert lim.allow("1.2.3.4", 0) and lim.allow("1.2.3.4", 1)
    assert not lim.allow("1.2.3.4", 2)
    assert lim.allow("5.6.7.8", 2)
    assert lim.allow("1.2.3.4", 3601)


def test_lockout(store):
    code, _ = store.new_code("a@b.co", 100, now=1000)
    store.redeem("a@b.co", code, PW, now=1000)
    for _ in range(sh.MAX_FAILURES):
        assert not store.login("a@b.co", "yanlis-parola", now=1100)[0]
    ok, msg = store.login("a@b.co", PW, now=1101)
    assert not ok and "Çok fazla" in msg


def test_web_flow(client, mailer):
    home = client.get("/sohbet/")                      # S13.15.6: girişsiz açılış kökte, yönlendirmesiz
    assert home.status_code == 200 and 'action="/sohbet/kayit"' in home.text and "noindex" not in home.text
    r = client.post("/sohbet/kayit", data={"email": "Okur@Example.com"})
    assert r.status_code == 200 and "Kodu yazın" in r.text
    assert mailer.sent[-1][0] == "okur@example.com" and "hesap açmak" in mailer.sent[-1][2]
    r = client.post("/sohbet/kayit/kod", data={"email": "okur@example.com", "code": last_code(mailer),
                                                 "password": PW, "password2": PW})
    assert r.status_code == 303 and COOKIE in r.cookies
    assert "okur@example.com" in client.get("/sohbet/").text
    assert client.get("/sohbet/api/ben").json() == {"email": "okur@example.com"}
    r = client.post("/sohbet/cikis")
    assert r.headers["location"] == "/sohbet/giris?cikis=1"
    client.cookies.clear()
    assert client.get("/sohbet/api/ben").status_code == 401
    r = client.post("/sohbet/giris", data={"email": "okur@example.com", "password": PW, "next": "//kotu.example"})
    assert r.status_code == 303 and r.headers["location"] == "/sohbet/"           # açık yönlendirme yok


def test_web_register_and_reset_are_separate(client, store, mailer):
    """S16.3 (kullanıcının kararı, 2026-11-29): kayıtlı adrese kayıt kodu gitmez, "zaten kayıtlı" denir; parola
    yenileme ayrı kapıdır ve yalnız kayıtlı adrese gönderir."""
    code, _ = store.new_code("var@b.co", 100, now=1)
    store.redeem("var@b.co", code, PW, now=2)
    sent = len(mailer.sent)
    a = client.post("/sohbet/kayit", data={"email": "var@b.co"})
    assert a.status_code == 409 and "zaten kayıtlı" in a.text and 'href="/sohbet/giris"' in a.text
    assert len(mailer.sent) == sent                                   # kod gitmedi
    b = client.post("/sohbet/parola", data={"email": "yok@b.co"})
    assert b.status_code == 404 and "kayıtlı bir hesap yok" in b.text and len(mailer.sent) == sent
    c = client.post("/sohbet/parola", data={"email": "var@b.co"})
    assert c.status_code == 200 and "yeni parolanızı" in c.text and 'action="/sohbet/parola"' in c.text
    assert "parolasını yenilemek" in mailer.sent[-1][2]
    r = client.post("/sohbet/kayit/kod", data={"email": "var@b.co", "code": last_code(mailer),
                                               "password": PW + "x", "password2": PW + "x"})
    assert r.status_code == 303
    client.cookies.clear()
    assert 'href="/sohbet/parola"' in client.get("/sohbet/giris").text    # girişte "Parolamı unuttum"


def test_web_delete_account(client, store, mailer):
    client.post("/sohbet/kayit", data={"email": "sil@b.co"})
    client.post("/sohbet/kayit/kod", data={"email": "sil@b.co", "code": last_code(mailer), "password": PW,
                                           "password2": PW})
    assert client.post("/sohbet/hesap", data={"password": "yanlis-parola"}).status_code == 401
    assert store.exists("sil@b.co")
    r = client.post("/sohbet/hesap", data={"password": PW})
    assert r.status_code == 200 and not store.exists("sil@b.co")


def test_mail_failure_is_reported(store, tmp_path):
    class Broken:
        def send(self, *a):
            raise OSError("ağ yok")
    c = TestClient(build_app(store, Broken(), Config()), base_url="https://risalemcp.com")
    r = c.post("/sohbet/kayit", data={"email": "a@b.co"})
    assert r.status_code == 502 and "gönderilemedi" in r.text


def test_config_prefix_is_portable(store, mailer, monkeypatch):
    monkeypatch.setenv("SOHBET_PREFIX", "/")
    monkeypatch.setenv("SOHBET_NAME", "Yeni Ad")
    config = Config.from_env()
    assert config.prefix == "/"
    c = TestClient(build_app(store, mailer, config), base_url="https://yeni.example", follow_redirects=False)
    home = c.get("/")
    assert home.status_code == 200 and 'action="/kayit"' in home.text
    assert "Yeni Ad" in c.get("/giris").text


def test_search_engines(store, mailer, monkeypatch):
    """S13.15.6: tanıtımlı sayfalar dizine açık, kanonik adres kök; robots.txt ve site haritası; öbürleri noindex."""
    monkeypatch.setenv("SOHBET_PREFIX", "/")
    monkeypatch.setenv("SOHBET_SITE", "https://chat.example")
    c = TestClient(build_app(store, mailer, Config.from_env()), base_url="https://chat.example", follow_redirects=False)
    for path in ("/", "/kayit", "/giris"):
        page = c.get(path).text
        assert "noindex" not in page and '<link rel="canonical" href="https://chat.example/">' in page
        assert '"@type": "WebApplication"' in page and "Yapay Zekâ</title>" in page
    assert "noindex" in c.get("/cevrimdisi").text
    robots = c.get("/robots.txt")
    assert robots.status_code == 200 and "Disallow: /api/" in robots.text
    assert "Sitemap: https://chat.example/sitemap.xml" in robots.text
    sitemap = c.get("/sitemap.xml").text
    assert "<loc>https://chat.example/</loc>" in sitemap and "<loc>https://chat.example/gizlilik</loc>" in sitemap
    assert '<link rel="canonical" href="https://chat.example/gizlilik">' in c.get("/gizlilik").text


def test_policy_pages_are_public(tmp_path):
    """S12.6: sohbetin kendi gizlilik ve şartlar sayfaları girişsiz açılır, yer tutucu kalmaz, iki dil birbirine
    bağlanır; hesap sayfaları onlara bağlanır (sitenin ana sayfalarına değil)."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import DOCS, LogMailer, Store, build_app, Config
    web = TestClient(build_app(Store(tmp_path / "s.db"), LogMailer(tmp_path / "e.log"), Config()),
                     base_url="https://testserver")
    for path in DOCS:
        r = web.get(f"/sohbet/{path}")
        assert r.status_code == 200 and "{{" not in r.text, path
        if path != "hakkinda":
            assert "risalemcp.com/sohbet/" in r.text, path
    assert 'href="/sohbet/en/privacy"' in web.get("/sohbet/gizlilik").text
    for path in ("gizlilik", "en/privacy"):      # B25: tercüme OpenRouter'dan, sayfalar yeni sağlayıcıları sayar
        text = web.get(f"/sohbet/{path}").text
        assert "Anthropic" not in text and "OpenRouter" in text and "Google Cloud" in text, path
    # S30.7: Google Play hesap silmenin web adresini ister; mağaza formu bu çapalara bağlanır
    assert 'id="veri-silme"' in web.get("/sohbet/gizlilik").text            # S30.7: Play'in "veri silme URL'si"
    assert 'id="delete-data"' in web.get("/sohbet/en/privacy").text
    assert 'id="hesap-silme"' in web.get("/sohbet/gizlilik").text and 'id="uygulama"' in web.get("/sohbet/gizlilik").text
    login = web.get("/sohbet/giris").text
    assert 'href="/sohbet/gizlilik"' in login and "/gizlilik.html" not in login


def test_support_address_and_reply_to(tmp_path, monkeypatch):
    """S13.15.4: destek adresi ve ad ayardan gelir (sayfaların iletişim satırı, e-postanın Reply-To'su)."""
    import json
    from risale_mcp.sohbet_hesap import DOCS, ScalewayMailer, doc_page
    monkeypatch.setenv("SOHBET_DESTEK", "destek@yeni.example")
    monkeypatch.setenv("SOHBET_NAME", "Yeni Ad")
    config = Config.from_env()
    for path in DOCS:
        page = doc_page(path, config)
        assert "destek@yeni.example" in page and "destek@risalemcp.com" not in page, path
        assert "Yeni Ad" in page and "{{" not in page, path
    sent = []

    class Response:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b"{}"

    monkeypatch.setattr(sh.urllib.request, "urlopen", lambda req, timeout: sent.append(req) or Response())
    ScalewayMailer("anahtar", "proje", "noreply@yeni.example", "Yeni Ad", config.support).send("a@b.co", "Konu", "Metin")
    body = json.loads(sent[0].data)
    assert body["from"] == {"email": "noreply@yeni.example", "name": "Yeni Ad"}
    assert body["additional_headers"] == [{"key": "Reply-To", "value": "destek@yeni.example"}]


def test_pwa_files_are_public(store, mailer, monkeypatch):
    """S13.15.4 (3): manifesto, servis çalışanı ve çevrimdışı sayfası girişsiz açılır, ön eke uyar; servis çalışanı
    yalnız sayfa açılışlarına karışır (cevap önbelleğe alınmaz)."""
    monkeypatch.setenv("SOHBET_PREFIX", "/")
    monkeypatch.setenv("SOHBET_NAME", "Yeni Ad")
    c = TestClient(build_app(store, mailer, Config.from_env()), base_url="https://yeni.example")
    m = c.get("/manifest.webmanifest")
    assert m.status_code == 200 and m.headers["content-type"].startswith("application/manifest+json")
    data = m.json()
    assert data["start_url"] == data["scope"] == "/" and data["short_name"] == "Yeni Ad"
    assert {i["purpose"] for i in data["icons"]} == {"any", "maskable"}
    sw = c.get("/sw.js")
    assert sw.status_code == 200 and '"/cevrimdisi"' in sw.text and 'mode !== "navigate"' in sw.text
    assert c.get("/cevrimdisi").status_code == 200
    assert 'rel="manifest" href="/manifest.webmanifest"' in c.get("/kayit").text


def test_code_message_has_no_link():
    """S13.15.4: doğrulama e-postasında bağlantı yok (yeni alan adına bağlantı Proton'un süzgecine takıldı)."""
    for existing in (False, True):
        subject, text = sh.code_message(Config(), "123456", existing)
        assert "123456" in subject and "123456" in text and "http" not in text and "www." not in text


def test_security_headers_404_and_card(client):
    """S13.15.4 (5): her yanıtta güvenlik başlıkları; bilinmeyen sayfa adla 404, API'de JSON; paylaşım kartı tam adresle."""
    r = client.get("/sohbet/kayit")
    csp = r.headers["content-security-policy"]
    assert "script-src 'self'" in csp and "frame-ancestors 'none'" in csp and "unsafe-eval" not in csp
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["x-frame-options"] == "DENY"
    # S28.5: resmin adresi içeriğinin özetini taşır (bir yıl önbellekte kalır, resim değişince adres de değişir)
    card = f"/sohbet/static/paylasim.jpg?v={sh.image_version()}"
    assert f'property="og:image" content="https://risalemcp.com{card}"' in r.text
    missing = client.get("/sohbet/olmayan-sayfa")
    assert missing.status_code == 404 and "Sayfa bulunamadı" in missing.text and "content-security-policy" in missing.headers
    api = client.get("/sohbet/api/olmayan")
    assert api.status_code == 404 and api.json() == {"error": "yok"}


def test_mail_status(client, mailer):
    """S13.23.1: kod sayfası e-postanın akıbetini sayfaya özgü jetonla sorar; adres sorulmaz."""
    page = client.post("/sohbet/kayit", data={"email": "durum@b.co"}).text
    token = re.search(r'data-t="([^"]+)"', page).group(1)
    assert 'src="/sohbet/kod.js?l=tr"' in page and "Spam değil" in page
    assert client.get("/sohbet/kayit/eposta", params={"t": token}).json() == {"state": "sent", "seconds": 0}
    assert client.get("/sohbet/kayit/eposta", params={"t": "uydurma"}).json() == {"state": "gone"}
    assert client.get("/sohbet/kod.js").headers["content-type"].startswith("text/javascript")


def test_delivery_reasons():
    from risale_mcp.sohbet_hesap import delivery
    base = {"created_at": "2026-11-27T12:07:09Z", "updated_at": "2026-11-27T12:08:21Z"}
    full = delivery({**base, "status": "failed", "last_tries": [{"code": 452, "message": "4.2.2 The recipient's inbox is out of storage space."}]})
    assert full == {"state": "failed", "seconds": 72, "reason": "gelen kutunuz dolu"}
    assert delivery({**base, "status": "failed", "last_tries": [{"code": 550, "message": "5.1.1 The email account that you tried to reach does not exist"}]})["reason"].startswith("bu adreste")
    assert delivery({**base, "status": "sent"}) == {"state": "sent", "seconds": 72}
    assert delivery({"status": "sending"}) == {"state": "waiting"}


def test_delivery_blocklisted():
    """2026-11-28: Scaleway kutu dolu retinden sonra adresi engeller, ileti alıcıya gitmeden düşer."""
    from risale_mcp.sohbet_hesap import delivery
    base = {"created_at": "2026-11-28T12:38:20Z", "updated_at": "2026-11-28T12:38:20Z", "status": "failed",
            "status_details": "dropped"}
    got = delivery({**base, "last_tries": [{"code": -1, "message": "452 mailbox full"}],
                    "flags": ["blocklisted", "mailbox_full"]})
    assert got["blocked"] is True and "daha önce dolu" in got["reason"]
    first = delivery({**base, "last_tries": [{"code": 452, "message": "4.2.2 out of storage"}],
                      "flags": ["mailbox_full", "hard_bounce"]})
    assert first["reason"] == "gelen kutunuz dolu" and "blocked" not in first


class BlockedMailer(LogMailer):
    def status(self, ident):
        return {"state": "failed", "seconds": 0, "reason": "gelen kutunuz daha önce dolu olduğu için …", "blocked": True}


def test_failed_mail_refunds_daily_count(store, tmp_path):
    """Ulaşmayan kod adres başına günlük sayımdan düşer, engelde okuyucu destek adresine yönlendirilir."""
    client = TestClient(build_app(store, BlockedMailer(tmp_path / "e.log"), Config()), base_url="https://risalemcp.com",
                        follow_redirects=False)
    page = client.post("/sohbet/kayit", data={"email": "dolu@b.co"}).text
    token = re.search(r'data-t="([^"]+)"', page).group(1)
    got = client.get("/sohbet/kayit/eposta", params={"t": token}).json()
    assert "destek@risalemcp.com" in got["help"] and "blocked" not in got and ";" not in got["help"]
    client.get("/sohbet/kayit/eposta", params={"t": token})           # ikinci soru ikinci kez düşmez
    assert store._run("SELECT sends FROM codes WHERE email = 'dolu@b.co'")[0]["sends"] == "[]"
    assert "kayit/kod" in client.post("/sohbet/kayit", data={"email": "dolu@b.co"}).text   # 60 sn beklemeden


def test_reset_sends(store):
    for i in range(sh.CODES_PER_EMAIL_DAY):
        store.new_code("x@b.co", 100, now=1000 + 100 * i)
    with pytest.raises(Refused):
        store.new_code("x@b.co", 100, now=2000)
    assert store.reset_sends("X@b.co") is True
    store.new_code("x@b.co", 100, now=2000)
    store.refund_send("x@b.co", 2000)
    assert store._run("SELECT sends FROM codes WHERE email = 'x@b.co'")[0]["sends"] == "[]"


# ---------------------------------------------------------------- S18: Google ile giriş

def _id_token(**claims) -> str:
    import base64
    import json
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
    return f"{enc({'alg': 'RS256'})}.{enc(claims)}.imza"


@pytest.fixture
def google(store, mailer, monkeypatch):
    """Google'ın belirteç ucu yerine sahte: dönen iddialar `claims` ile ayarlanır."""
    config = Config(google_id="istemci.apps.googleusercontent.com", google_secret="gizli")
    claims = {"iss": "https://accounts.google.com", "aud": config.google_id, "email": "Okur@Gmail.com",
              "email_verified": True, "exp": 4102444800}
    seen = {}

    def fake_token(cfg, code, verifier):
        seen.update(code=code, verifier=verifier)
        return {"id_token": _id_token(**claims, nonce=seen["nonce"])}

    monkeypatch.setattr(sh, "google_token", fake_token)
    c = TestClient(build_app(store, mailer, config), base_url="https://risalemcp.com", follow_redirects=False)

    def start(next_: str = ""):
        r = c.get("/sohbet/google" + (f"?next={next_}" if next_ else ""))
        assert r.status_code == 302 and r.headers["location"].startswith(sh.GOOGLE_AUTH)
        from urllib.parse import parse_qs, urlparse
        q = {k: v[0] for k, v in parse_qs(urlparse(r.headers["location"]).query).items()}
        assert q["scope"] == "openid email" and q["code_challenge_method"] == "S256"
        assert q["redirect_uri"] == "https://risalemcp.com/sohbet/google/donus"
        seen["nonce"] = q["nonce"]
        return q["state"]

    return c, claims, seen, start


def test_google_button_only_when_configured(client, google):
    assert "Google ile devam et" not in client.get("/sohbet/giris").text
    assert client.get("/sohbet/google").headers["location"] == "/sohbet/giris"
    c, *_ = google
    for page in ("/sohbet/giris", "/sohbet/kayit"):
        text = c.get(page).text
        assert 'href="/sohbet/google"' in text and "Google ile devam et" in text and "accounts.google" not in text
        assert "uygulamanın" not in text
    # S24 (4): Instagram'ın içindeki tarayıcıda Google düğmesinin üstünde not (düğme kalır)
    insta = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Instagram 350.0.0"
    for page in ("/sohbet/giris", "/sohbet/kayit"):
        text = c.get(page, headers={"user-agent": insta}).text
        assert "uygulamanın (Instagram, Facebook…) içinde" in text and "Google ile devam et" in text


def test_google_creates_account_and_signs_in(google, store):
    c, claims, seen, start = google
    state = start(next_="/sohbet/%23k/abc")
    r = c.get(f"/sohbet/google/donus?state={state}&code=kod-1")
    assert r.status_code == 303 and r.headers["location"] == "/sohbet/#k/abc" and COOKIE in r.cookies
    assert seen["code"] == "kod-1" and len(seen["verifier"]) > 20
    assert c.get("/sohbet/api/ben").json() == {"email": "okur@gmail.com"}
    assert store.exists("okur@gmail.com") and not store.has_password("okur@gmail.com")
    # parolasız hesap parolayla giremez, ne yapacağı söylenir (çökmez)
    ok, error = store.login("okur@gmail.com", "herhangi-bir-parola")
    assert not ok and "Google ile" in error
    # aynı state ikinci kez kullanılamaz
    assert c.get(f"/sohbet/google/donus?state={state}&code=kod-1").status_code == 400


def test_google_joins_existing_account(google, store):
    code, _ = store.new_code("okur@gmail.com", 100, now=1)
    store.redeem("okur@gmail.com", code, PW, now=2)
    c, claims, seen, start = google
    assert c.get(f"/sohbet/google/donus?state={start()}&code=k").status_code == 303
    assert store.has_password("okur@gmail.com") and store.login("okur@gmail.com", PW)[0]   # parolası yerinde
    assert len(store.users()) == 1


def test_google_refusals(google, store):
    c, claims, seen, start = google
    state = start()
    c.cookies.delete(sh.GOOGLE_COOKIE)                    # başka tarayıcıdan dönüş
    assert c.get(f"/sohbet/google/donus?state={state}&code=k").status_code == 400
    r = c.get(f"/sohbet/google/donus?state={start()}&error=access_denied")
    assert r.status_code == 400 and "Google ile giriş yapılmadı" in r.text
    claims["email_verified"] = False
    r = c.get(f"/sohbet/google/donus?state={start()}&code=k")
    assert r.status_code == 400 and "doğrulanmamış" in r.text
    claims["email_verified"] = True
    claims["aud"] = "baska-istemci"
    assert c.get(f"/sohbet/google/donus?state={start()}&code=k").status_code == 502
    claims["aud"] = "istemci.apps.googleusercontent.com"
    claims["exp"] = 1
    assert c.get(f"/sohbet/google/donus?state={start()}&code=k").status_code == 502
    assert not store.users()


def test_google_nonce_must_match():
    config = Config(google_id="i", google_secret="s")
    token = {"id_token": _id_token(iss="accounts.google.com", aud="i", exp=4102444800, nonce="a",
                                   email="x@y.co", email_verified=True)}
    assert sh.google_email(config, token, "a") == "x@y.co"
    with pytest.raises(Refused):
        sh.google_email(config, token, "b")
    with pytest.raises(Refused):
        sh.google_email(config, {"id_token": "bozuk"}, "a")


def test_google_account_can_delete_and_set_password(google, store, mailer):
    c, claims, seen, start = google
    c.get(f"/sohbet/google/donus?state={start()}&code=k")
    page = c.get("/sohbet/hesap").text
    assert 'type="password"' not in page and 'name="email"' in page
    assert c.post("/sohbet/hesap", data={"email": "baska@gmail.com"}).status_code == 401
    # parola koymak: "Parolamı unuttum" kapısı kayıtlı adrese kod gönderir
    r = c.post("/sohbet/parola", data={"email": "okur@gmail.com"})
    assert r.status_code == 200
    r = c.post("/sohbet/kayit/kod", data={"email": "okur@gmail.com", "code": last_code(mailer),
                                         "password": PW, "password2": PW})
    assert r.status_code == 303 and store.has_password("okur@gmail.com")
    assert 'type="password"' in c.get("/sohbet/hesap").text
    assert c.post("/sohbet/hesap", data={"password": PW}).status_code == 200 and not store.exists("okur@gmail.com")
