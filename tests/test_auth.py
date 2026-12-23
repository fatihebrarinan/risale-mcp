"""Açık HTTP sunucusu (`auth.py`): hesapsız ve sınırlı erişim, gizli hata ayıklama ve iç erişim adresleri, kullanım kaydı.
Hesaplı giriş (OAuth) 2026-12-23'te silindi; testleri de git'te (`1e8e0d5`)."""

import json
import sqlite3
import sys
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from risale_mcp.auth import DEBUG_DAYS, DEBUG_USER, USAGE_DAYS, AuthStore, check_password, hash_password
from risale_mcp.library import Library
from risale_mcp.server import create_server, http_app

PUBLIC = "https://mcp.example"
MCP_HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


@pytest.fixture
def store(tmp_path):
    return AuthStore(tmp_path / "auth.db")


def test_password_hash_roundtrip():
    stored = hash_password("parola")                       # okuma platformunun ve sohbetin hesapları kullanır
    assert check_password("parola", stored) and not check_password("Parola", stored)


def test_params_are_kept_only_for_the_debug_address_and_expire(store):
    for user in (DEBUG_USER, "(iç:sohbet)", None):
        store.log(user, None, "tools/call", "search", 5, None, {"params": {"query": "x"}})
    assert [r["user"] for r in store.usage() if r["params"]] == [DEBUG_USER]
    store._run("UPDATE usage SET ts = ts - ?", ((DEBUG_DAYS + 1) * 86400,))
    AuthStore(store.path)                                 # açılışta süresi geçen parametreler silinir
    assert all(r["params"] is None for r in store.usage())


def test_database_from_the_account_days_still_opens(tmp_path):
    """Sunuculardaki `auth.db`'de OAuth'un tabloları durur: açılır, onlara dokunulmaz, eski kayıtlar okunur."""
    path = tmp_path / "auth.db"
    with sqlite3.connect(path) as old:
        old.executescript("CREATE TABLE users (name TEXT PRIMARY KEY, password TEXT NOT NULL, debug INTEGER);"
                          "INSERT INTO users VALUES ('eski', 'x', 1);"
                          "CREATE TABLE usage (ts REAL NOT NULL, user TEXT, client_id TEXT, method TEXT NOT NULL, name TEXT,"
                          " params TEXT, ms INTEGER NOT NULL, error TEXT);")
        old.execute("INSERT INTO usage VALUES (strftime('%s', 'now'), 'eski', 'c1', 'tools/call', 'search', NULL, 3, NULL)")
    store = AuthStore(path)
    assert store._run("SELECT name FROM users")[0]["name"] == "eski"
    store.log(None, None, "tools/call", "cite", 1, None)
    assert {r["name"] for r in store.usage()} == {"search", "cite"}


@pytest.mark.parametrize("argv", [["--public-url", PUBLIC], ["--open"], [],
                                  ["--no-auth", "--host", "0.0.0.0"], ["--no-auth", "--public-url", PUBLIC, "--open"]])
def test_http_is_never_opened_by_accident(argv, small_db, monkeypatch):
    from risale_mcp import server
    monkeypatch.setattr(server.uvicorn, "run", lambda *a, **k: pytest.fail("sunucu açıldı"))
    monkeypatch.setattr(sys, "argv", ["risale-mcp", "--db", str(small_db[0]), "--transport", "streamable-http", *argv])
    with pytest.raises(SystemExit) as stop:
        server.main()
    assert isinstance(stop.value.code, str)


def test_stdio_server_has_no_auth(small_db):
    assert create_server(Library(small_db[0])).settings.auth is None


def test_icon_is_served(opened):
    assert opened.get("/favicon.ico").status_code == 200
    assert opened.get("/icon.png").headers["content-type"] == "image/png"
    for variant in ("hadis", "tefsir", "klasik"):                 # öbür sunucuların simgesini kök sunucu verir
        assert opened.get(f"/icon-{variant}.png").headers["content-type"] == "image/png"
        assert opened.get(f"/icon-{variant}.svg").status_code == 200


def test_server_info_carries_icons(small_db):
    remote = create_server(Library(small_db[0]), PUBLIC, AuthStore(Path(small_db[0]).parent / "a.db"))
    assert remote._lowlevel_server.icons[0].src == f"{PUBLIC}/icon.png"
    local = create_server(Library(small_db[0]))
    assert local._lowlevel_server.icons[0].src.startswith("data:image/png;base64,")


def test_each_server_announces_its_own_icon():
    from risale_mcp.server import _icons
    assert _icons(PUBLIC, "hadis")[0].src == f"{PUBLIC}/icon-hadis.png"
    assert _icons(PUBLIC, "klasik")[1].src == f"{PUBLIC}/icon-klasik.svg"
    assert _icons(None, "tefsir")[0].src != _icons(None)[0].src     # gömülü simge de kendisinin


def test_usage_older_than_the_retention_period_is_deleted(store):
    store.log("fatih", None, "tools/call", "search", 5, None)
    store._run("UPDATE usage SET ts = ts - ?", ((USAGE_DAYS + 1) * 86400,))
    store._pruned = 0.0
    store.log("fatih", None, "tools/call", "cite", 3, None)
    assert [row["name"] for row in store.usage()] == ["cite"]


@pytest.fixture
def opened(small_db, store):
    server = create_server(Library(small_db[0]), PUBLIC, store, anonymous_semantic=0)
    with TestClient(http_app(server, PUBLIC, store), base_url=PUBLIC, follow_redirects=False) as client:
        yield client


def open_path_session(client, path: str = "/mcp", extra: dict | None = None) -> tuple[str, dict]:
    headers = {**MCP_HEADERS, **(extra or {})}
    response = client.post(path, headers=headers, json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "openai-mcp", "version": "1"}}})
    assert response.status_code == 200, response.text
    if session := response.headers.get("mcp-session-id"):
        headers["Mcp-Session-Id"] = session
    client.post(path, headers=headers, json={"jsonrpc": "2.0", "method": "notifications/initialized"})
    return path, headers


def open_call(client, session, tool: str, arguments: dict | None = None):
    path, headers = session
    return client.post(path, headers=headers, json={"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                                                    "params": {"name": tool, "arguments": arguments or {}}})


def test_there_is_no_sign_in(opened):
    for path in ("/.well-known/oauth-protected-resource/mcp", "/.well-known/oauth-authorization-server", "/login"):
        assert opened.get(path).status_code == 404, path
    session = open_path_session(opened)
    listed = opened.post("/mcp", headers=session[1], json={"jsonrpc": "2.0", "id": 3, "method": "tools/list"}).text
    assert "sign_in" not in listed and "semantic_search" in listed


def test_open_mode_is_logged_without_parameters_and_limited(opened, store):
    session = open_path_session(opened)
    assert "sozler/10/hakikat-01" in open_call(opened, session, "search", {"query": "kiyamet"}).text
    assert "daily limit" in open_call(opened, session, "semantic_search", {"query": "kıyamet"}).text
    logged = [r for r in store.usage() if r["name"] == "search"]
    assert logged and logged[0]["user"] is None and logged[0]["params"] is None


def test_debug_address_logs_parameters_and_is_not_limited(opened, store):
    key = store.new_debug_key()
    session = open_path_session(opened, f"/mcp/{key}")
    assert "sozler/10/hakikat-01" in open_call(opened, session, "search", {"query": "kiyamet"}).text
    assert "daily limit" not in open_call(opened, session, "semantic_search", {"query": "kıyamet"}).text
    logged = [r for r in store.usage() if r["name"] == "search"]
    assert logged[0]["user"] == "(debug)" and json.loads(logged[0]["params"])["params"]["arguments"] == {"query": "kiyamet"}
    AuthStore(store.path)                                  # açılışta silinmez (7 gün)
    assert any(r["params"] for r in store.usage())
    store.revoke_debug_key()
    assert all(r["params"] is None for r in store.usage())
    assert opened.post(f"/mcp/{key}", headers=MCP_HEADERS, json={"jsonrpc": "2.0", "id": 1, "method": "ping"}).status_code == 404


def test_debug_keys_are_per_server(store):
    hadis = AuthStore(store.path, server="hadis")
    genel_key, hadis_key = store.new_debug_key(), hadis.new_debug_key()
    assert store.is_debug_key(genel_key) and not store.is_debug_key(hadis_key)
    assert hadis.is_debug_key(hadis_key) and not hadis.is_debug_key(genel_key)
    hadis.revoke_debug_key()                               # öbür sunucunun adresi açık kalır
    assert store.is_debug_key(genel_key) and not hadis.is_debug_key(hadis_key)


def test_internal_address_is_unlimited_and_logs_no_parameters(opened, store):
    """S13.17: sohbetin iç erişim adresi ortak sınıra takılmaz, girdileri kaydedilmez."""
    key = store.new_internal_key("sohbet")
    session = open_path_session(opened, f"/mcp/{key}")
    for _ in range(3):                                     # hesapsızların sınırı dolsa da
        open_call(opened, session, "semantic_search", {"query": "kıyamet"})
    assert "daily limit" not in open_call(opened, session, "semantic_search", {"query": "kıyamet"}).text
    logged = [r for r in store.usage() if r["name"] == "semantic_search"]
    assert logged and all(r["user"] == "(iç:sohbet)" and r["params"] is None for r in logged)
    assert store.anonymous_calls("semantic_search", 0) == 0          # hesapsızların sayımına girmez
    assert [r["name"] for r in store.internal_keys()] == ["sohbet"]
    newer = store.new_internal_key("sohbet")                         # aynı adın eskisi geçersiz
    assert store.internal_key_name(key) is None and store.internal_key_name(newer) == "sohbet"
    assert store.revoke_internal_key("sohbet") and not store.internal_key_name(newer)
    assert opened.post(f"/mcp/{newer}", headers=MCP_HEADERS, json={"jsonrpc": "2.0", "id": 1, "method": "ping"}).status_code == 404


def test_internal_keys_are_per_server_and_named(store):
    hadis = AuthStore(store.path, server="hadis")
    key = hadis.new_internal_key("sohbet")
    assert hadis.internal_key_name(key) == "sohbet" and store.internal_key_name(key) is None
    with pytest.raises(ValueError):
        store.new_internal_key("Sohbet Sayfası")


def test_internal_header_from_outside_is_ignored(opened, store):
    session = open_path_session(opened, extra={"X-Risale-Internal": "sohbet"})
    open_call(opened, session, "search", {"query": "kiyamet"})
    logged = [r for r in store.usage() if r["name"] == "search"]
    assert logged[0]["user"] is None


def test_internal_tool_is_hidden_and_only_for_the_internal_address(small_db, store):
    """A5.1: `count_places` hiçbir listede yok; dışarıdan çağrı reddedilir, iç erişim adresinden çalışır."""
    server = create_server(Library(small_db[0]), PUBLIC, store, anonymous_semantic=0, profile="klasik")
    with TestClient(http_app(server, PUBLIC, store), base_url=PUBLIC, follow_redirects=False) as client:
        outside = open_path_session(client)
        listed = client.post("/mcp", headers=outside[1], json={"jsonrpc": "2.0", "id": 3, "method": "tools/list"}).text
        assert "count_places" not in listed and "semantic_search" in listed
        refused = open_call(client, outside, "count_places", {"query": "kiyamet"}).text
        assert "Unknown tool" in refused and "total" not in refused
        inside = open_path_session(client, f"/mcp/{store.new_internal_key('sohbet')}")
        listed = client.post(inside[0], headers=inside[1], json={"jsonrpc": "2.0", "id": 3, "method": "tools/list"}).text
        assert "count_places" not in listed                    # iç erişimde de listelenmez (sohbet adıyla çağırır)
        counted = open_call(client, inside, "count_places", {"query": "kiyamet"}).text
        assert '\\"total\\":' in counted and "places_total" in counted


def test_debug_header_from_outside_is_ignored(opened, store):
    session = open_path_session(opened, extra={"X-Risale-Debug": "1"})
    open_call(opened, session, "search", {"query": "kiyamet"})
    logged = [r for r in store.usage() if r["name"] == "search"]
    assert logged[0]["user"] is None and logged[0]["params"] is None


def test_open_mode_has_a_per_minute_limit(opened):
    opened.app.per_minute = 2
    statuses = [opened.post("/mcp", headers=MCP_HEADERS, json={"jsonrpc": "2.0", "id": i, "method": "ping"}).status_code
                for i in range(4)]
    assert statuses[-1] == 429


def test_subdomain_server_serves_its_own_icon_and_landing():
    import asyncio
    from risale_mcp.server import _landing, _own_static, STATIC
    own = _own_static("hadis")
    assert own["/icon.png"][0] == "icon-hadis.png" and own["/favicon.ico"][0] == "favicon-hadis.ico"
    assert _own_static("")["/icon.png"][0] == "icon.png" and set(own) == set(STATIC)
    page = asyncio.run(_landing("klasik")(None)).body.decode()
    assert "<title>Classical Islamic Library</title>" in page and 'rel="icon" href="/favicon.ico"' in page


def test_subdomain_server_also_accepts_the_old_host():
    from risale_mcp.server import http_security
    security = http_security("https://hadis.risalemcp.com", ["mcp.risalemcp.com"])
    assert {"hadis.risalemcp.com", "mcp.risalemcp.com"} <= set(security.allowed_hosts)
    assert "https://mcp.risalemcp.com" in security.allowed_origins
