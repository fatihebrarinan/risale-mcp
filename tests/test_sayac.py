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
