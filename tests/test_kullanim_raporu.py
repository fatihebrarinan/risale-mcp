"""S29: sabah kullanım raporu. Kullanıcının hesapları okuyucu sayılarına girmez, eklenti sayıları kimliksiz
isteklerden, ayrı makinedeki sunucu sayılarını yalnız `rapor` anahtarıyla verir."""

import sqlite3
from datetime import datetime, timedelta

from starlette.testclient import TestClient

from risale_mcp import kullanim_raporu as kr
from risale_mcp.auth import AuthStore
from risale_mcp.library import Library
from risale_mcp.sayac import SCHEMA as SAYAC_SCHEMA, TZ
from risale_mcp.server import create_server, http_app
from risale_mcp.sohbet_hesap import SCHEMA as SOHBET_SCHEMA

NOW = datetime(2026, 12, 18, 8, 0, tzinfo=TZ).timestamp()
DUN = "2026-12-17"
OWN = {"ben@example.org"}


def at(day: str, hour: int = 12) -> float:
    return datetime.fromisoformat(day).replace(hour=hour, tzinfo=TZ).timestamp()


def sohbet_db(path):
    conn = sqlite3.connect(path)
    conn.executescript(SOHBET_SCHEMA + SAYAC_SCHEMA)
    q = ("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, seconds,"
         " outcome) VALUES (?, ?, 'm', 1, 1, 0, 0, 0, 0, 0, 1, ?)")
    for email, outcome in [("okuyucu@example.org", "done"), ("okuyucu@example.org", "done"), ("ben@example.org", "done"),
                           ("misafir:abc", "done"), ("baska@example.org", "error"), ("ben@example.org", "error")]:
        conn.execute(q, (at(DUN), email, outcome))
    conn.execute(q, (at("2026-12-01"), "okuyucu@example.org", "done"))       # geri gelen okuyucu
    conn.execute(q, (at("2026-12-01"), "ben@example.org", "done"))
    conn.execute(q, (at("2026-12-18", 7), "okuyucu@example.org", "done"))   # bugün: rapora girmez
    for email in ("yeni@example.org", "ben@example.org"):
        conn.execute("INSERT INTO users (email, password, created) VALUES (?, 'x', ?)", (email, at(DUN)))
    for email, vote in [("okuyucu@example.org", 1), ("ben@example.org", -1), (None, 0)]:
        conn.execute("INSERT INTO feedback (ts, email, vote) VALUES (?, ?, ?)", (at(DUN), email, vote))
    conn.executemany("INSERT INTO visits VALUES (?, ?, ?, ?)", [(DUN, "cati:*", 20, 9), (DUN, "sohbet:acilis", 15, 11),
                                                                (DUN, "olay:gelis-ig", 3, 2)])
    conn.commit()
    conn.close()


def auth_db(path):
    store = AuthStore(path)
    hadis = AuthStore(path, server="hadis")
    day0 = datetime.fromisoformat(DUN) - timedelta(days=6)
    rows = []
    for i in range(7):                                   # genel: her gün 10 çağrı, dün 400 (olağan dışı)
        day = (day0 + timedelta(days=i)).date().isoformat()
        n = 400 if day == DUN else 10
        rows += [(at(day, 0 if day == DUN else 12), None, "tools/call", "read_section", None, "genel")] * n
    rows += [(at(DUN), None, "initialize", None, None, "genel")] * 3
    rows += [(at(DUN), None, "tools/call", "search", "boom", "genel")]
    rows += [(at(DUN), "(iç:sohbet)", "tools/call", "search", None, "genel")] * 5
    rows += [(at(DUN), "(debug)", "tools/call", "search", None, "genel")] * 50       # sayılmaz
    rows += [(at(DUN), None, "tools/call", "get_hadith", None, "hadis")] * 7
    store.conn.executemany("INSERT INTO usage (ts, user, method, name, error, server, ms) VALUES (?, ?, ?, ?, ?, ?, 1)",
                           rows)
    return store, hadis


def test_counts_keep_the_users_own_accounts_apart(tmp_path):
    sohbet_db(tmp_path / "sohbet.db")
    auth_db(tmp_path / "auth.db")
    data = kr.collect(tmp_path / "sohbet.db", tmp_path / "auth.db", 7, {"Ben@example.org "}, now=NOW)
    assert data["days"][-1] == DUN and len(data["days"]) == 7
    dun = data["chat"][DUN]
    assert (dun["questions"], dun["accounts"], dun["guest"], dun["own"], dun["errors"], dun["new"]) == (3, 1, 1, 1, 1, 1)
    assert (dun["site"], dun["chat_open"]) == (9, 11)
    assert data["votes"] == {"evet": 1, "kısmen": 1, "hayır": 0}
    assert data["arrivals"]["Instagram'dan geliş"] == 2
    assert "Soru soran hesap: 1," in data["returns"]          # ben@ sayılmaz
    genel = data["plugins"]["genel"][DUN]
    assert (genel["calls"], genel["connections"], genel["errors"], genel["internal"]) == (401, 3, 1, 5)
    assert genel["peak"] == [0, 400]
    assert data["plugins"]["hadis"][DUN]["calls"] == 7
    assert kr.spikes(data["plugins"]["genel"]) == [DUN] and kr.spikes(data["plugins"]["hadis"]) == []


def test_report_text_and_html(tmp_path):
    sohbet_db(tmp_path / "sohbet.db")
    auth_db(tmp_path / "auth.db")
    data = kr.collect(tmp_path / "sohbet.db", tmp_path / "auth.db", 7, OWN,
                      remote={"tefsir": "http://127.0.0.1:9/kullanim/yok"}, now=NOW)
    assert kr.subject(data) == "Âyinedâr · 17 Aralık: 3 soru, 1 hesap"
    text = kr.render_text(data)
    assert "Olağan dışı: Risale-i Nur, 17 Aralık günü 401 çağrı (en yoğun saat 00.00, 400 çağrı)" in text
    assert "Tefsir: sayılar alınamadı" in text and ";" not in text      # okuyucuya giden Türkçede noktalı virgül yok
    page = kr.render_html(data)
    assert page.startswith("<!DOCTYPE html>") and "<table" in page and "ben@example.org" not in page + text


def test_remote_usage_needs_the_report_key(small_db, tmp_path):
    store, _ = auth_db(tmp_path / "auth.db")
    server = create_server(Library(small_db[0]), "https://mcp.example", store, anonymous_semantic=0, open_access=True)
    with TestClient(http_app(server, "https://mcp.example", open_store=store), base_url="https://mcp.example") as client:
        key = store.new_internal_key("rapor")
        other = store.new_internal_key("sohbet")
        got = client.get(f"/kullanim/{key}?gun=3").json()
        assert got["server"] == "genel" and len(got["days"]) == 3
        assert client.get(f"/kullanim/{other}").status_code == 404
        assert client.get("/kullanim/yanlis").status_code == 404
        mcp = client.post(f"/mcp/{key}", headers={"Accept": "application/json, text/event-stream",
                                                   "Content-Type": "application/json"},
                          json={"jsonrpc": "2.0", "id": 1, "method": "ping"})
        assert mcp.status_code == 404                         # rapor anahtarı MCP'yi açmaz
