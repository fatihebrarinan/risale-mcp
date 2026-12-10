"""S17.1: ziyaret sayacı (kişisiz: gün, sayfa, iki sayı)."""

import sqlite3

from starlette.testclient import TestClient

from risale_mcp import sayac
from risale_mcp.sohbet_hesap import Config, IpLimiter, LogMailer, Store, build_app

BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"


def rows(store: Store) -> dict:
    with sqlite3.connect(store.path) as c:
        return {(d, p): (v, u) for d, p, v, u in c.execute("SELECT day, page, views, uniques FROM visits")}


def test_counter_uniques_bots_and_new_day(tmp_path):
    store = Store(tmp_path / "s.db")
    counter = sayac.Counter(store._conn)
    t = 1_764_400_000.0                                       # sabit an
    day = sayac.today(t)
    assert counter.hit("cati:/", "1.2.3.4", BROWSER, now=t)
    assert counter.hit("cati:/", "1.2.3.4", BROWSER, now=t + 5)   # aynı kişi: açılış artar, tekil artmaz
    assert counter.hit("cati:/yenilikler.html", "1.2.3.4", BROWSER, now=t + 9)
    assert counter.hit("cati:/", "5.6.7.8", BROWSER, now=t + 9)
    assert not counter.hit("cati:/", "9.9.9.9", "Googlebot/2.1", now=t)
    assert not counter.hit("cati:/", "9.9.9.9", None, now=t)
    r = rows(store)
    assert r[(day, "cati:/")] == (3, 2) and r[(day, "cati:/yenilikler.html")] == (1, 1)
    assert r[(day, "cati:*")] == (4, 2)                       # bütün çatı: iki kişi
    with sqlite3.connect(store.path) as c:                    # adres ya da tarayıcı hiçbir yerde yok
        dump = "\n".join(c.iterdump())
    assert "1.2.3.4" not in dump and "Chrome" not in dump
    counter.hit("cati:/", "1.2.3.4", BROWSER, now=t + 86400)  # yeni gün: tuz yenilenir, yeniden tekil
    assert rows(store)[(sayac.today(t + 86400), "cati:/")] == (1, 1)


def test_page_path():
    assert sayac.page_path("/yenilikler/index.html?x=1#a") == "/yenilikler/"
    assert sayac.page_path("/") == "/"
    assert sayac.page_path("javascript:alert(1)") is None and sayac.page_path("/<script>") is None


def test_web_counts_signed_out_pages_and_beacon(tmp_path):
    store = Store(tmp_path / "s.db")
    app = build_app(store, LogMailer(tmp_path / "e.log"), Config(prefix="/"), IpLimiter())
    client = TestClient(app, headers={"user-agent": BROWSER})
    client.get("/"), client.get("/kayit"), client.get("/giris"), client.get("/parola")
    r = client.post("/sayac", content="/yenilikler.html")
    assert r.status_code == 204
    assert client.post("/sayac", content="<bad>").status_code == 204          # sayılmaz, hata da vermez
    got = {p: v for (_, p), v in rows(store).items()}
    assert got["sohbet:acilis"] == (1, 1) and got["sohbet:kayit"] == (1, 1) and got["sohbet:giris"] == (1, 1)
    assert got["sohbet:parola"] == (1, 1) and got["sohbet:*"] == (4, 1) and got["cati:/yenilikler.html"] == (1, 1)
    assert "cati:<bad>" not in got
    with sqlite3.connect(store.path) as c:
        text = sayac.report(c, 2)
    assert "| Gün | Çatı |" in text and "/yenilikler.html: 1/1" in text


def test_events_are_counted_without_a_person(tmp_path):
    """S26 (1): sohbet sayfasının olayları `olay:<ad>` diye sayılır; listede olmayan ad sayılmaz, hesap okunmaz."""
    store = Store(tmp_path / "s.db")
    app = build_app(store, LogMailer(tmp_path / "e.log"), Config(prefix="/"), IpLimiter())
    client = TestClient(app, headers={"user-agent": BROWSER})
    for name in ("kaynak-acildi", "kaynak-acildi", "turkcesi", "<script>", "olmayan-olay"):
        assert client.post("/olay", content=name).status_code == 204
    got = {p: v for (_, p), v in rows(store).items()}
    assert got["olay:kaynak-acildi"] == (2, 1) and got["olay:turkcesi"] == (1, 1) and got["olay:*"] == (3, 1)
    assert not any("script" in p or "olmayan" in p for p in got)
    assert TestClient(app, headers={"user-agent": "Googlebot/2.1"}).post("/olay", content="turkcesi").status_code == 204
    assert {p: v for (_, p), v in rows(store).items()}["olay:turkcesi"] == (1, 1)     # bot sayılmaz
    with sqlite3.connect(store.path) as c:
        text = sayac.report(c, 2)
    assert "| Kaynak metni açıldı |" in text and "1/2" in text and "Geri gelme" in text


def test_returns_and_answers(tmp_path):
    """S26 (2), (3): geri gelme yalnız hesaplılarda; "Aradığınızı buldunuz mu?" cevapları sayılır."""
    store = Store(tmp_path / "s.db")
    now = 1_765_400_000.0
    day = 86400
    asked = [("a@b.co", 20), ("a@b.co", 5), ("c@d.co", 20), ("c@d.co", 19), ("e@f.co", 2), ("misafir", 3)]
    for email, ago in asked:
        store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
                   "seconds, outcome) VALUES (?, ?, 'm', 1, 0, 0, 0, 0, 0, 0, 1, 'done')", (now - ago * day, email))
    for vote in (1, 1, 0, -1):
        store._run("INSERT INTO feedback (ts, email, vote) VALUES (?, 'x', ?)", (now - day, vote))
    with sqlite3.connect(store.path) as c:
        text = sayac.returns(c, now)
        answers = sayac.answers_line(c, sayac.today(now - 7 * day))
    assert "Soru soran hesap: 3, birden çok günde soran: 2 (%67)" in text
    assert "en az 7 gün geçmiş hesap: 2, ilk haftasından sonra yeniden soran: 1 (%50)" in text
    assert "Son 7 günde soran hesap: 2, bunlardan ilk sorusu daha eski olan: 1" in text
    assert "evet 2, kısmen 1, hayır 1" in answers
