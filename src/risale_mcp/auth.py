"""Aşama 12: sunucunun kimlik doğrulaması (OAuth 2.1) ve kullanım kaydı.

Askıda (kullanıcının kararı, 2026-10-29): OpenAI'ın eklenti portalı sunucunun OAuth bilgisini görünce OAuth'ta
ısrar etti. Genel sunucu açık kipte çalışır (`risale-mcp … --open`): OAuth uç noktaları, giriş sayfası ve `sign_in`
yoktur; herkes hesapsız ve sınırlıdır (`OpenGate`: dakika sınırı; anlamsal aramanın günlük sınırı araçta). Kullanım
kaydı sürer (kullanıcısız). Hata ayıklama için gizli adres `/mcp/<anahtar>` (`auth debug-url --new`): o adrese gelen
istekler `DEBUG_USER` adıyla, girdileriyle `DEBUG_DAYS` gün kaydedilir ve sınırlara takılmaz. İç erişim için de gizli
adres vardır (S13.17, `auth internal-key --new sohbet`): sohbet sayfası hadis, tefsir ve klasik sunucularını oradan
çağırır; istekler `(iç:<ad>)` adıyla, girdisiz kaydedilir (hesapsızlarınki gibi) ve ortak sınırlara takılmaz. Aşağıdaki OAuth kodu ve
testleri yerinde durur; ortak derlemler gibi erişimi kısıtlı bir sunucu gerekirse yeniden açılır.

Sunucu internete açıldığında (claude.ai özel bağlayıcısı, uzaktaki Claude Code) yalnızca hesabı olan kişiler
erişir. MCP SDK'sının yerleşik yetkilendirme sunucusu kullanılır: üst veri (RFC 8414, RFC 9728), dinamik istemci
kaydı (RFC 7591), PKCE S256 ve jeton uç noktası SDK'dadır. Bu modül SDK'nın "sağlayıcı"sıdır: istemcileri,
yetkilendirme kodlarını ve jetonları saklar, giriş sayfasını sunar, kullanıcıları ve kullanım kaydını tutar.

ChatGPT de aynı akışla bağlanır; geri dönüş adresi belgelenmemiştir (sitelerde `…/connector_platform_oauth_redirect`,
sonda `/` ile ya da onsuz, ve `https://chatgpt.com/connector/oauth/…` geçer): üçü de kabul edilir (`CHATGPT_CALLBACKS`).

Claude'un gereksinimleri (https://claude.com/docs/connectors/building/authentication, 2026-10-28'de okundu):
- Geri dönüş adresi `https://claude.ai/api/mcp/auth_callback` (ileride `claude.com`); Claude Code yerel adrese
  (`http://localhost:<port>/callback`, `http://127.0.0.1:<port>/callback`) döner ve port her oturumda değişir:
  yerel adreslerde port karşılaştırılmaz (`Client.validate_redirect_uri`).
- Geçersiz ya da kullanılmış yenileme jetonu `invalid_grant` alır; yenileme jetonu her kullanımda yenilenir.
- Kayıt yalnızca bu adresleri kabul eder; başka adrese dönen bir istemci kaydedilemez.

Hesaplar (kullanıcının kararı: kişi başına hesap, herkese bütün derlem açık):
- `users`: kullanıcı adı ve parolanın scrypt özeti. Arka arkaya yanlış parolada hesap bir süre kilitlenir.
- Jetonlar ve kodlar rastgele üretilir, veritabanında yalnızca SHA-256 özetleri durur. Erişim jetonu 1 saat,
  yenileme jetonu 30 gün geçerlidir; kullanıcı silinince ya da oturumu kapatılınca jetonları silinir.
- `usage`: her MCP isteği (kim, ne zaman, hangi yöntem ve araç, süre, hata) kaydedilir. Parametreler (arama
  sorguları, alıntılar) konuşma içeriğidir ve kaydedilmez: Anthropic'in dizin politikası (Software Directory
  Policy 1E, 1G) gereksiz konuşma verisinin kayıt için bile toplanmasını yasaklar (kullanıcının kararı,
  2026-10-29). Kayıtlar `USAGE_DAYS` gün tutulur (gizlilik politikası: site/gizlilik.html); daha eskileri günde
  bir silinir.
- Ayrıntılı kayıt (kullanıcının kararı, 2026-10-29: kendi hesabından başka istemcilerde, ör. ChatGPT'de, araç
  kullanımını incelemek için): `users.debug` açık hesabın isteklerinde `params` sütunu araç girdilerini, sonucun
  boyunu ve hata iletisini taşır (JSON). Bayrak yalnızca komutla açılır (`auth debug <ad> on`), varsayılan kapalıdır;
  parametreler `DEBUG_DAYS` gün sonra, bayrak kapanınca hemen boşaltılır. Bayrağı kapalı hesapların ve hesapsızların
  `params`'ı hiç yazılmaz, eski kayıtlardan kalanlar her açılışta boşaltılır. Gizlilik politikası bunu söyler.

Hesapsız erişim (kullanıcının kararı, 2026-10-28; Claude'un "lazy authentication"ı,
https://claude.com/docs/connectors/building/lazy-authentication.md): `--anonymous` ile `Authorization` başlığı
taşımayan istekler de geçer (`AnonymousGate`). Jeton taşıyan istek eskisi gibi denetlenir (geçersizse 401, Claude
jetonu yeniler). Giriş gerektiren araç (`sign_in`) hesapsız çağrılınca HTTP 401 + `WWW-Authenticate` döner; Claude
sohbette "Bağlan" kartı gösterir, giriş sonrası aynı çağrıyı tekrarlar. Hesapsızlar için anlamsal aramanın günlük
toplam sınırı vardır (`ANON_SEMANTIC_PER_DAY`), bütün hesapsız istekler dakikada `ANON_PER_MINUTE` ile sınırlıdır
(claude.ai'nin istekleri hep aynı Anthropic adreslerinden geldiği için sınır adres başına değil, topludur).


Uzak sunucuda: gizli adres sunucu başınadır (2026-11-07): `scripts/sunucu.sh auth debug-url --new`
(`https://mcp.risalemcp.com/mcp/<anahtar>`), hadis için `scripts/sunucu.sh auth --server hadis debug-url --new`, tefsir
ve klasik için `[PROFIL=klasik] scripts/tefsir-sunucu.sh auth debug-url --new` (kayıt o makinede). Okuma
`scripts/sunucu.sh auth usage --user '(debug)' --params [--only hadis]`, kapatma `--revoke`. İç araçlar
(`server.INTERNAL_TOOLS`) yalnız iç erişim adresinden ya da süreç içinden çağrılır; dışarıdan gelen çağrı (`is_outside_request`)
"Unknown tool" alır.
Veri `data/auth.db`'dedir (git'e eklenmez); `risale.db` her kurulumda sıfırdan yazıldığı için oraya konmaz.

Yönetim: `risale-mcp auth add-user <ad>`, `passwd`, `remove-user`, `users`, `sessions`, `revoke`, `usage`, `debug`.
"""

import argparse
import base64
import contextvars
import getpass
import hashlib
import hmac
import html
import json
import re
import secrets
import sqlite3
import sys
import threading
import time
from collections.abc import Awaitable, Callable
from pathlib import Path
from urllib.parse import urlparse

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    AuthorizeError,
    RefreshToken,
    RegistrationError,
    construct_redirect_uri,
)
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions, RevocationOptions
from mcp.shared.auth import InvalidRedirectUriError, OAuthClientInformationFull, OAuthToken
from pydantic import AnyUrl
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response

from risale_mcp.paths import DATA_DIR

AUTH_DB = DATA_DIR / "auth.db"
SCOPE = "risale:read"
ACCESS_TTL = 3600
REFRESH_TTL = 30 * 24 * 3600
CODE_TTL = 300
REQUEST_TTL = 600                      # giriş sayfasında bekleyen yetkilendirme isteği
MAX_FAILURES = 5                       # bundan sonra hesap kilitlenir; her yeni hatada süre ikiye katlanır
LOCK_SECONDS = 60
LOOPBACK = {"localhost", "127.0.0.1", "[::1]", "::1"}
HOSTED_CALLBACKS = {"https://claude.ai/api/mcp/auth_callback", "https://claude.com/api/mcp/auth_callback",
                    "https://chatgpt.com/connector_platform_oauth_redirect",
                    "https://chatgpt.com/connector_platform_oauth_redirect/"}
CHATGPT_CALLBACK_PREFIX = "https://chatgpt.com/connector/oauth/"

USAGE_DAYS = 90                        # kullanım kaydının saklama süresi (gizlilik politikasında yazılı)
DEBUG_DAYS = 7                         # ayrıntılı kayıttaki parametrelerin saklama süresi (gizlilik politikasında yazılı)
# Dışarıdan görünen adres: her sunucu kendi alt alan adında /mcp/<anahtar> (S4.6, 2026-11-16). Eski yollar
# (mcp.risalemcp.com/hadis/<anahtar>) Caddy'de sürer, ilgili sürecin /mcp/<anahtar>'ına çevrilir.
DEBUG_URLS = {"genel": "https://mcp.risalemcp.com/mcp", "hadis": "https://hadis.risalemcp.com/mcp",
              "tefsir": "https://tefsir.risalemcp.com/mcp", "klasik": "https://klasik.risalemcp.com/mcp"}
DEBUG_USER = "(debug)"                 # açık kipte hata ayıklama adresinden gelen isteklerin kayıttaki kullanıcısı
DEBUG_HEADER = b"x-risale-debug"       # OpenGate'in hata ayıklama isteğine eklediği başlık (dışarıdan geleni siler)
INTERNAL_HEADER = b"x-risale-internal" # OpenGate'in iç erişim isteğine eklediği başlık, değeri anahtarın adı
REPORT_KEY = "rapor"                   # S29: bu adlı iç erişim anahtarı yalnız `/kullanim/<anahtar>`'ı açar, /mcp'yi açmaz

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    name          TEXT PRIMARY KEY,
    password      TEXT NOT NULL,
    created       REAL NOT NULL,
    failures      INTEGER NOT NULL DEFAULT 0,
    locked_until  REAL NOT NULL DEFAULT 0,
    debug         INTEGER NOT NULL DEFAULT 0      -- ayrıntılı kayıt (parametreler); yalnızca komutla açılır
);
CREATE TABLE IF NOT EXISTS clients (
    client_id TEXT PRIMARY KEY,
    info      TEXT NOT NULL,
    created   REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS requests (
    id        TEXT PRIMARY KEY,
    client_id TEXT NOT NULL,
    params    TEXT NOT NULL,
    expires   REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS codes (
    hash      TEXT PRIMARY KEY,
    data      TEXT NOT NULL,
    expires   REAL NOT NULL
);
-- kind: access | refresh. Aynı girişten doğan jetonlar `session`'ı paylaşır (oturum kapatma için).
CREATE TABLE IF NOT EXISTS tokens (
    hash      TEXT PRIMARY KEY,
    kind      TEXT NOT NULL,
    session   TEXT NOT NULL,
    user      TEXT NOT NULL,
    client_id TEXT NOT NULL,
    scopes    TEXT NOT NULL,
    resource  TEXT,
    created   REAL NOT NULL,
    expires   REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS tokens_user ON tokens(user);
CREATE INDEX IF NOT EXISTS tokens_session ON tokens(session);
CREATE TABLE IF NOT EXISTS usage (
    ts        REAL NOT NULL,
    user      TEXT,
    client_id TEXT,
    method    TEXT NOT NULL,
    name      TEXT,
    params    TEXT,
    ms        INTEGER NOT NULL,
    error     TEXT
);
CREATE INDEX IF NOT EXISTS usage_ts ON usage(ts);
-- açık kipin gizli hata ayıklama adresi (/mcp/<anahtar>); anahtarın yalnızca SHA-256 özeti, sunucu başına bir tane
CREATE TABLE IF NOT EXISTS debug_keys (
    hash      TEXT PRIMARY KEY,
    created   REAL NOT NULL,
    server    TEXT NOT NULL DEFAULT 'genel'
);
-- iç erişim adresi (S13.17): sınırsız, girdisiz kayıt; ad başına ve sunucu başına bir anahtar
CREATE TABLE IF NOT EXISTS internal_keys (
    hash      TEXT PRIMARY KEY,
    name      TEXT NOT NULL,
    created   REAL NOT NULL,
    server    TEXT NOT NULL
);
"""


def _digest(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    n, r, p = 2**14, 8, 1
    key = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${base64.b64encode(salt).decode()}${base64.b64encode(key).decode()}"


def check_password(password: str, stored: str) -> bool:
    _, n, r, p, salt, key = stored.split("$")
    got = hashlib.scrypt(password.encode(), salt=base64.b64decode(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    return hmac.compare_digest(got, base64.b64decode(key))


def _is_loopback(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "http" and (parsed.hostname or "") in LOOPBACK


def allowed_redirect(url: str) -> bool:
    """Claude'un ve ChatGPT'nin barındırılan uygulamaları ya da yerel adres (Claude Code, MCP Inspector)."""
    return (url in HOSTED_CALLBACKS or _is_loopback(url)
            or (url.startswith(CHATGPT_CALLBACK_PREFIX) and ".." not in url and "?" not in url and "#" not in url))


class Client(OAuthClientInformationFull):
    """Yerel geri dönüş adreslerinde port karşılaştırılmaz (RFC 8252 §7.3; Claude Code her oturumda başka port)."""

    def validate_redirect_uri(self, redirect_uri: AnyUrl | None) -> AnyUrl:
        if redirect_uri is not None and _is_loopback(str(redirect_uri)):
            wanted = urlparse(str(redirect_uri))
            for registered in self.redirect_uris or []:
                have = urlparse(str(registered))
                if _is_loopback(str(registered)) and have.hostname == wanted.hostname and have.path == wanted.path:
                    return redirect_uri
            raise InvalidRedirectUriError(f"Redirect URI '{redirect_uri}' not registered for client")
        return super().validate_redirect_uri(redirect_uri)


class AuthStore:
    """`data/auth.db`: kullanıcılar, istemciler, kodlar, jetonlar, kullanım kaydı."""

    def __init__(self, path: Path = AUTH_DB, server: str = "genel") -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.server = server              # aynı makinedeki sunucular (genel, hadis) tek kaydı paylaşır
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        if "debug" not in {row["name"] for row in self.conn.execute("PRAGMA table_info(users)")}:
            self.conn.execute("ALTER TABLE users ADD COLUMN debug INTEGER NOT NULL DEFAULT 0")
        if "server" not in {row["name"] for row in self.conn.execute("PRAGMA table_info(usage)")}:
            self.conn.execute("ALTER TABLE usage ADD COLUMN server TEXT")      # eski kayıtlar: genel
        if "server" not in {row["name"] for row in self.conn.execute("PRAGMA table_info(debug_keys)")}:
            self.conn.execute("ALTER TABLE debug_keys ADD COLUMN server TEXT NOT NULL DEFAULT 'genel'")
        self._clear_params(time.time())
        self._pruned = 0.0

    def _clear_params(self, now: float) -> None:
        """Ayrıntılı kaydı açık olmayan hesapların ve `DEBUG_DAYS`'i geçmiş kayıtların parametreleri silinir."""
        self.conn.execute("UPDATE usage SET params = NULL WHERE params IS NOT NULL AND (ts < ? OR user IS NULL"
                          " OR (user != ? AND user NOT IN (SELECT name FROM users WHERE debug = 1)))",
                          (now - DEBUG_DAYS * 86400, DEBUG_USER))

    def _run(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self.conn.execute(sql, params).fetchall()

    # ------------------------------------------------------------ kullanıcılar

    def add_user(self, name: str, password: str) -> None:
        if self._run("SELECT 1 FROM users WHERE name = ?", (name,)):
            raise ValueError(f"{name!r} zaten var")
        self._run("INSERT INTO users (name, password, created) VALUES (?, ?, ?)", (name, hash_password(password), time.time()))

    def set_password(self, name: str, password: str) -> None:
        if not self._run("SELECT 1 FROM users WHERE name = ?", (name,)):
            raise ValueError(f"{name!r} diye bir kullanıcı yok")
        self._run("UPDATE users SET password = ?, failures = 0, locked_until = 0 WHERE name = ?",
                  (hash_password(password), name))
        self.revoke(user=name)

    def remove_user(self, name: str) -> None:
        if not self._run("SELECT 1 FROM users WHERE name = ?", (name,)):
            raise ValueError(f"{name!r} diye bir kullanıcı yok")
        self.revoke(user=name)
        self._run("DELETE FROM users WHERE name = ?", (name,))

    def users(self) -> list[sqlite3.Row]:
        return self._run("SELECT name, created, failures, locked_until, debug FROM users ORDER BY name")

    def set_debug(self, name: str, on: bool) -> None:
        """Ayrıntılı kaydı açar ya da kapatır; kapanınca hesabın kayıtlı parametreleri hemen silinir."""
        if not self._run("SELECT 1 FROM users WHERE name = ?", (name,)):
            raise ValueError(f"{name!r} diye bir kullanıcı yok")
        self._run("UPDATE users SET debug = ? WHERE name = ?", (int(on), name))
        if not on:
            self._run("UPDATE usage SET params = NULL WHERE user = ?", (name,))

    def debugged(self, name: str | None) -> bool:
        return name == DEBUG_USER or (bool(name) and bool(self._run("SELECT 1 FROM users WHERE name = ? AND debug = 1",
                                                                     (name,))))

    # ------------------------------------------------------------ açık kipin hata ayıklama adresi

    # Anahtar sunucu başınadır (`self.server`): aynı makinedeki genel ve hadis sunucusu tek auth.db'yi paylaşır,
    # birinin adresini yenilemek ya da kapatmak öbürününkine dokunmaz.

    def new_debug_key(self) -> str:
        """Bu sunucuya yeni anahtar; eskisi geçersiz olur. Anahtarın kendisi yalnızca bir kez gösterilir."""
        key = secrets.token_urlsafe(24)
        self._run("DELETE FROM debug_keys WHERE server = ?", (self.server,))
        self._run("INSERT INTO debug_keys (hash, created, server) VALUES (?, ?, ?)",
                  (_digest(key), time.time(), self.server))
        return key

    def revoke_debug_key(self) -> None:
        """Bu sunucunun adresini kapatır, o adresten kaydedilmiş parametreleri siler."""
        self._run("DELETE FROM debug_keys WHERE server = ?", (self.server,))
        self._run("UPDATE usage SET params = NULL WHERE user = ? AND coalesce(server, 'genel') = ?",
                  (DEBUG_USER, self.server))

    def is_debug_key(self, key: str) -> bool:
        return bool(key) and bool(self._run("SELECT 1 FROM debug_keys WHERE hash = ? AND server = ?",
                                            (_digest(key), self.server)))

    # ------------------------------------------------------------ iç erişim adresi (S13.17)

    def new_internal_key(self, name: str) -> str:
        """Bu sunucuya `name` adlı iç erişim anahtarı; aynı adın eskisi geçersiz olur."""
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,30}", name):
            raise ValueError("Ad küçük harf, rakam ve tireden oluşmalı (ör. sohbet).")
        key = secrets.token_urlsafe(32)
        self._run("DELETE FROM internal_keys WHERE server = ? AND name = ?", (self.server, name))
        self._run("INSERT INTO internal_keys (hash, name, created, server) VALUES (?, ?, ?, ?)",
                  (_digest(key), name, time.time(), self.server))
        return key

    def revoke_internal_key(self, name: str) -> bool:
        return bool(self._run("DELETE FROM internal_keys WHERE server = ? AND name = ? RETURNING 1", (self.server, name)))

    def internal_key_name(self, key: str) -> str | None:
        rows = self._run("SELECT name FROM internal_keys WHERE hash = ? AND server = ?", (_digest(key), self.server)) \
            if key else []
        return rows[0]["name"] if rows else None

    def internal_keys(self) -> list[sqlite3.Row]:
        return self._run("SELECT name, created FROM internal_keys WHERE server = ? ORDER BY name", (self.server,))

    def login(self, name: str, password: str, now: float | None = None) -> tuple[bool, str | None]:
        """(başarılı mı, hata iletisi). Yanlış denemeler sayılır, sınırı aşan hesap kilitlenir."""
        now = now or time.time()
        rows = self._run("SELECT * FROM users WHERE name = ?", (name,))
        if not rows:
            hash_password(password)                     # süre farkından kullanıcı adı anlaşılmasın
            return False, "Kullanıcı adı ya da parola yanlış."
        user = rows[0]
        if user["locked_until"] > now:
            return False, f"Çok fazla yanlış deneme. {int(user['locked_until'] - now) + 1} saniye sonra tekrar deneyin."
        if check_password(password, user["password"]):
            self._run("UPDATE users SET failures = 0, locked_until = 0 WHERE name = ?", (name,))
            return True, None
        failures = user["failures"] + 1
        locked = now + LOCK_SECONDS * 2 ** (failures - MAX_FAILURES) if failures >= MAX_FAILURES else 0
        self._run("UPDATE users SET failures = ?, locked_until = ? WHERE name = ?", (failures, locked, name))
        return False, "Kullanıcı adı ya da parola yanlış."

    # ------------------------------------------------------------ oturumlar

    def sessions(self, user: str | None = None) -> list[sqlite3.Row]:
        sql = ("SELECT session, user, client_id, min(created) AS started, max(expires) AS expires FROM tokens"
               " WHERE kind = 'refresh' AND expires > ?" + (" AND user = ?" if user else "") +
               " GROUP BY session ORDER BY started")
        return self._run(sql, (time.time(), user) if user else (time.time(),))

    def revoke(self, user: str | None = None, session: str | None = None) -> int:
        if session:
            rows = self._run("DELETE FROM tokens WHERE session = ? RETURNING hash", (session,))
        elif user:
            rows = self._run("DELETE FROM tokens WHERE user = ? RETURNING hash", (user,))
        else:
            rows = self._run("DELETE FROM tokens RETURNING hash")
        return len(rows)

    def client_name(self, client_id: str) -> str:
        rows = self._run("SELECT info FROM clients WHERE client_id = ?", (client_id,))
        return (json.loads(rows[0]["info"]).get("client_name") or client_id) if rows else client_id

    # ------------------------------------------------------------ kullanım kaydı

    def log(self, user: str | None, client_id: str | None, method: str, name: str | None,
            ms: int, error: str | None, detail: dict | None = None) -> None:
        """`detail` (araç girdileri, sonuç) yalnızca ayrıntılı kaydı açık hesapta yazılır."""
        now = time.time()
        if now - self._pruned > 86400:                   # saklama süresini aşanlar günde bir silinir
            self._pruned = now
            self._run("DELETE FROM usage WHERE ts < ?", (now - USAGE_DAYS * 86400,))
            with self._lock:
                self._clear_params(now)
        params = json.dumps(detail, ensure_ascii=False) if detail is not None and self.debugged(user) else None
        self._run("INSERT INTO usage (ts, user, client_id, method, name, params, ms, error, server)"
                  " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (now, user, client_id, method, name, params, ms, error,
                                                          self.server))

    def anonymous_calls(self, tool: str, since: float) -> int:
        return self._run("SELECT count(*) FROM usage WHERE user IS NULL AND method = 'tools/call' AND name = ?"
                         " AND ts >= ? AND COALESCE(server, 'genel') = ?", (tool, since, self.server))[0][0]

    def usage(self, user: str | None = None, limit: int = 50, server: str | None = None) -> list[sqlite3.Row]:
        where, params = [], []
        if user:
            where.append("user = ?"); params.append(user)
        if server:
            where.append("coalesce(server, 'genel') = ?"); params.append(server)
        sql = "SELECT * FROM usage" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY ts DESC LIMIT ?"
        return self._run(sql, (*params, limit))


class Provider:
    """MCP SDK'sının yetkilendirme sunucusu sağlayıcısı (`OAuthAuthorizationServerProvider`)."""

    def __init__(self, store: AuthStore, public_url: str) -> None:
        self.store = store
        self.public_url = public_url.rstrip("/")
        self.resource = f"{self.public_url}/mcp"

    # istemciler
    async def get_client(self, client_id: str) -> Client | None:
        rows = self.store._run("SELECT info FROM clients WHERE client_id = ?", (client_id,))
        return Client.model_validate_json(rows[0]["info"]) if rows else None

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        bad = [str(u) for u in client_info.redirect_uris or [] if not allowed_redirect(str(u))]
        if bad or not client_info.redirect_uris:
            raise RegistrationError("invalid_redirect_uri",
                                    f"only Claude's or ChatGPT's callback or a loopback address is allowed, not {bad}")
        self.store._run("INSERT INTO clients VALUES (?, ?, ?)",
                        (client_info.client_id, client_info.model_dump_json(), time.time()))

    # yetkilendirme: giriş sayfasına yönlendirir; kod giriş başarılı olunca `complete` ile verilir
    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        if params.resource and params.resource.rstrip("/") != self.resource:
            raise AuthorizeError("invalid_target", f"this server's resource is {self.resource}")
        request_id = secrets.token_urlsafe(24)
        now = time.time()
        self.store._run("DELETE FROM requests WHERE expires < ?", (now,))
        self.store._run("INSERT INTO requests VALUES (?, ?, ?, ?)",
                        (request_id, client.client_id, params.model_dump_json(), now + REQUEST_TTL))
        return f"{self.public_url}/login?request={request_id}"

    def pending(self, request_id: str) -> tuple[str, AuthorizationParams] | None:
        rows = self.store._run("SELECT * FROM requests WHERE id = ? AND expires > ?", (request_id, time.time()))
        if not rows:
            return None
        return rows[0]["client_id"], AuthorizationParams.model_validate_json(rows[0]["params"])

    def complete(self, request_id: str, user: str | None) -> str | None:
        """Giriş bitti: istemcinin geri dönüş adresi (kodla ya da `access_denied` hatasıyla)."""
        found = self.pending(request_id)
        if found is None:
            return None
        self.store._run("DELETE FROM requests WHERE id = ?", (request_id,))
        client_id, params = found
        if user is None:
            return construct_redirect_uri(str(params.redirect_uri), error="access_denied", state=params.state)
        code = secrets.token_urlsafe(32)
        data = AuthorizationCode(
            code="", scopes=params.scopes or [SCOPE], expires_at=time.time() + CODE_TTL, client_id=client_id,
            code_challenge=params.code_challenge, redirect_uri=params.redirect_uri,
            redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
            resource=params.resource, subject=user)
        self.store._run("INSERT INTO codes VALUES (?, ?, ?)", (_digest(code), data.model_dump_json(), data.expires_at))
        return construct_redirect_uri(str(params.redirect_uri), code=code, state=params.state)

    async def load_authorization_code(self, client: OAuthClientInformationFull, authorization_code: str
                                      ) -> AuthorizationCode | None:
        rows = self.store._run("SELECT data FROM codes WHERE hash = ?", (_digest(authorization_code),))
        if not rows:
            return None
        code = AuthorizationCode.model_validate_json(rows[0]["data"])
        return code.model_copy(update={"code": authorization_code}) if code.client_id == client.client_id else None

    async def exchange_authorization_code(self, client: OAuthClientInformationFull,
                                          authorization_code: AuthorizationCode) -> OAuthToken:
        self.store._run("DELETE FROM codes WHERE hash = ?", (_digest(authorization_code.code),))   # tek kullanımlık
        return self._issue(secrets.token_hex(8), authorization_code.subject or "", client.client_id,
                           authorization_code.scopes, authorization_code.resource)

    # jetonlar
    def _issue(self, session: str, user: str, client_id: str, scopes: list[str], resource: str | None) -> OAuthToken:
        now = time.time()
        access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        for token, kind, ttl in ((access, "access", ACCESS_TTL), (refresh, "refresh", REFRESH_TTL)):
            self.store._run("INSERT INTO tokens VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (_digest(token), kind, session, user, client_id, " ".join(scopes), resource, now, now + ttl))
        return OAuthToken(access_token=access, token_type="Bearer", expires_in=ACCESS_TTL,
                          scope=" ".join(scopes), refresh_token=refresh)

    def _token(self, token: str, kind: str) -> sqlite3.Row | None:
        rows = self.store._run("SELECT * FROM tokens WHERE hash = ? AND kind = ? AND expires > ?",
                               (_digest(token), kind, time.time()))
        return rows[0] if rows else None

    async def load_refresh_token(self, client: OAuthClientInformationFull, refresh_token: str) -> RefreshToken | None:
        row = self._token(refresh_token, "refresh")
        if row is None or row["client_id"] != client.client_id:
            return None
        return RefreshToken(token=refresh_token, client_id=row["client_id"], scopes=row["scopes"].split(),
                            expires_at=int(row["expires"]), resource=row["resource"], subject=row["user"])

    async def exchange_refresh_token(self, client: OAuthClientInformationFull, refresh_token: RefreshToken,
                                     scopes: list[str]) -> OAuthToken:
        row = self._token(refresh_token.token, "refresh")
        session = row["session"] if row else secrets.token_hex(8)
        # Döndürme: eski yenileme jetonu ve aynı oturumun erişim jetonları geçersiz olur.
        self.store._run("DELETE FROM tokens WHERE session = ?", (session,))
        return self._issue(session, refresh_token.subject or "", client.client_id, scopes, refresh_token.resource)

    async def load_access_token(self, token: str) -> AccessToken | None:
        row = self._token(token, "access")
        if row is None or (row["resource"] and row["resource"].rstrip("/") != self.resource):
            return None
        return AccessToken(token=token, client_id=row["client_id"], scopes=row["scopes"].split(),
                           expires_at=int(row["expires"]), resource=row["resource"], subject=row["user"])

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        self.store._run("DELETE FROM tokens WHERE hash = ?", (_digest(token.token),))


def settings(public_url: str) -> AuthSettings:
    base = public_url.rstrip("/")
    return AuthSettings(
        issuer_url=base, resource_server_url=f"{base}/mcp", required_scopes=[SCOPE],
        validate_token_resource=False,           # `Provider.load_access_token` jetonun kaynağını kendisi denetler
        client_registration_options=ClientRegistrationOptions(enabled=True, valid_scopes=[SCOPE],
                                                              default_scopes=[SCOPE]),
        revocation_options=RevocationOptions(enabled=True))


# ---------------------------------------------------------------- giriş sayfası

_PAGE = """<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Risale-i Nur MCP: giriş</title>
<style>body{{font-family:system-ui,sans-serif;max-width:26rem;margin:3rem auto;padding:0 1rem;color:#222}}
label{{display:block;margin:.8rem 0 .2rem}}input{{width:100%;padding:.5rem;font-size:1rem;box-sizing:border-box}}
button{{margin-top:1rem;padding:.6rem 1rem;font-size:1rem}}.err{{color:#b00020}}.who{{background:#f4f4f4;padding:.6rem}}
</style></head><body><h1>Risale-i Nur MCP</h1>
<p class="who"><b>{client}</b> bu sunucudaki metinleri okumak için izin istiyor. Giriş başarılı olursa
<b>{host}</b> adresine dönülecek.</p>{warning}{error}
<form method="post"><input type="hidden" name="request" value="{request}">
<label for="u">Kullanıcı adı</label><input id="u" name="username" autocomplete="username" required autofocus>
<label for="p">Parola</label><input id="p" name="password" type="password" autocomplete="current-password" required>
<button type="submit" name="action" value="allow">Giriş yap ve izin ver</button>
<button type="submit" name="action" value="deny" formnovalidate>Vazgeç</button></form></body></html>"""


def _page(provider: Provider, request_id: str, error: str | None = None, status: int = 200) -> Response:
    found = provider.pending(request_id)
    if found is None:
        return HTMLResponse("<p>Bu giriş isteğinin süresi doldu. Bağlantıyı yeniden başlatın.</p>", status_code=400)
    client_id, params = found
    target = str(params.redirect_uri)
    warning = ("<p class='err'>Bu istek bu bilgisayardaki bir programa (yerel adres) dönecek. Bağlantıyı siz "
               "başlatmadıysanız izin vermeyin.</p>") if _is_loopback(target) else ""
    return HTMLResponse(_PAGE.format(
        client=html.escape(provider.store.client_name(client_id)), host=html.escape(urlparse(target).netloc),
        warning=warning, error=f"<p class='err'>{html.escape(error)}</p>" if error else "",
        request=html.escape(request_id)), status_code=status, headers={"Cache-Control": "no-store"})


def login_endpoint(provider: Provider) -> Callable[[Request], Awaitable[Response]]:
    async def login(request: Request) -> Response:
        if request.method == "GET":
            return _page(provider, request.query_params.get("request", ""))
        form = await request.form()
        request_id = str(form.get("request", ""))
        if provider.pending(request_id) is None:
            return _page(provider, request_id)
        if form.get("action") == "deny":
            return RedirectResponse(provider.complete(request_id, None), status_code=302)
        user = str(form.get("username", "")).strip()
        ok, error = provider.store.login(user, str(form.get("password", "")))
        if not ok:
            return _page(provider, request_id, error, status=401)
        return RedirectResponse(provider.complete(request_id, user), status_code=302)
    return login


# ---------------------------------------------------------------- kullanım kaydı (MCP ara katmanı)

_DEBUG_REQUEST: contextvars.ContextVar[bool] = contextvars.ContextVar("risale_debug_request", default=False)
_INTERNAL_REQUEST: contextvars.ContextVar[str | None] = contextvars.ContextVar("risale_internal_request", default=None)
# A5.1: istek dışarıdan (HTTP, ne iç erişim ne hata ayıklama adresi) mı geldi; süreç içi çağrıda (sohbetin yerel
# kütüphanesi, testler) ve stdio'da yanlıştır. İç araçlar (`server.INTERNAL_TOOLS`) dışarıdan gelen çağrıyı reddeder.
_OUTSIDE_REQUEST: contextvars.ContextVar[bool] = contextvars.ContextVar("risale_outside_request", default=False)


def is_debug_request() -> bool:
    """İstek açık kipin hata ayıklama adresinden mi geldi."""
    return _DEBUG_REQUEST.get()


def is_unlimited_request() -> bool:
    """İstek hata ayıklama ya da iç erişim adresinden mi geldi (araçlar ortak sınırı bunlarda uygulamaz)."""
    return _DEBUG_REQUEST.get() or _INTERNAL_REQUEST.get() is not None


def is_outside_request() -> bool:
    """İstek dışarıdan mı geldi (iç araçları göremez ve çağıramaz)."""
    return _OUTSIDE_REQUEST.get()


def _internal_header(ctx) -> str | None:
    request = getattr(ctx, "request", None)
    headers = getattr(request, "headers", None)
    return (headers.get(INTERNAL_HEADER.decode()) or None) if headers else None


def _debug_header(ctx) -> bool:
    request = getattr(ctx, "request", None)
    headers = getattr(request, "headers", None)
    return bool(headers) and headers.get(DEBUG_HEADER.decode()) == "1"


def usage_middleware(store: AuthStore):
    """Her MCP isteğini (bildirimler hariç) kaydeder: kim, hangi yöntem ve araç, süre, hata. Parametreler ve
    sonuç (`_detail`) yalnızca ayrıntılı kaydı açık hesapta ya da hata ayıklama adresinden gelen istekte yazılır
    (`AuthStore.log`)."""
    async def middleware(ctx, call_next):
        debug = _debug_header(ctx)
        internal = None if debug else _internal_header(ctx)
        _DEBUG_REQUEST.set(debug)
        _INTERNAL_REQUEST.set(internal)
        _OUTSIDE_REQUEST.set(not debug and internal is None)
        if ctx.request_id is None:                      # bildirim
            return await call_next(ctx)
        start = time.perf_counter()
        error = result = message = None
        try:
            result = await call_next(ctx)
            return result
        except Exception as exc:
            error = type(exc).__name__                   # ileti sorgudan parça taşıyabilir; yalnızca tür
            message = str(exc)
            raise
        finally:
            token = get_access_token()
            params = ctx.params if isinstance(ctx.params, dict) else None
            name = params.get("name") or params.get("uri") if params else None
            if ctx.method not in ("ping",):
                user = DEBUG_USER if debug else f"(iç:{internal})" if internal else token.subject if token else None
                store.log(user, token.client_id if token else None, ctx.method,
                          name, int((time.perf_counter() - start) * 1000), error,
                          _detail(params, result, message, client_name(ctx)))
    return middleware


def _detail(params: dict | None, result, message: str | None, client: str | None = None) -> dict:
    """Ayrıntılı kayıt: istemcinin adı, isteğin parametreleri (`_meta` hariç), sonucun boyu; araç hatasında
    iletinin kendisi."""
    detail: dict = {"client": client, "params": {k: v for k, v in (params or {}).items() if k != "_meta"}}
    if message is not None:
        detail["error"] = message
    if result is not None:
        data = result.model_dump(mode="json", by_alias=True, exclude_none=True) if hasattr(result, "model_dump") \
            else result
        texts = [c.get("text", "") for c in data.get("content", []) if isinstance(c, dict)] \
            if isinstance(data, dict) else []
        detail["result_chars"] = sum(map(len, texts)) if texts else len(json.dumps(data, ensure_ascii=False))
        if isinstance(data, dict) and data.get("isError"):
            detail["error"] = " ".join(texts)
    return detail


def client_name(ctx) -> str | None:
    """İstemcinin kendini tanıttığı ad (`clientInfo.name`; ChatGPT "openai-mcp"), verilmediyse None."""
    try:
        params = ctx.session.client_params
    except Exception:
        return None
    return params.client_info.name if params is not None and params.client_info is not None else None


# Claude'un "lazy authentication"ını bilmeyen istemciler: `sign_in` aracı onlara gösterilmez. ChatGPT eklentiyi
# "kimlik doğrulama yok" ile eklenince jeton hiç göndermez; araç 401 alır, taramada çalışmayan araç görünür.
NO_LAZY_AUTH_CLIENTS = ("openai",)


def is_no_lazy_auth_client(name: str | None) -> bool:
    return bool(name) and any(part in name.lower() for part in NO_LAZY_AUTH_CLIENTS)


def hide_sign_in_middleware():
    """`tools/list` sonucundan `sign_in`'i, giriş kartı gösteremeyen istemciler için çıkarır."""
    async def middleware(ctx, call_next):
        result = await call_next(ctx)
        if ctx.method != "tools/list" or not is_no_lazy_auth_client(client_name(ctx)):
            return result
        if isinstance(result, dict):
            return {**result, "tools": [t for t in result.get("tools", []) if t.get("name") not in PROTECTED_TOOLS]}
        return result.model_copy(update={"tools": [t for t in result.tools if t.name not in PROTECTED_TOOLS]})
    return middleware


# ---------------------------------------------------------------- hesapsız erişim

ANON_PER_MINUTE = 120                  # bütün hesapsız MCP istekleri, toplam
ANON_SEMANTIC_PER_DAY = 2000           # hesapsızların günlük anlamsal arama sınırı, toplam
PROTECTED_TOOLS = frozenset({"sign_in"})


def start_of_day(now: float | None = None) -> float:
    t = time.localtime(now or time.time())
    return time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))


def _calls_protected_tool(body: bytes) -> bool:
    try:
        data = json.loads(body)
    except ValueError:
        return False
    for message in data if isinstance(data, list) else [data]:
        if isinstance(message, dict) and message.get("method") == "tools/call" \
                and (message.get("params") or {}).get("name") in PROTECTED_TOOLS:
            return True
    return False


class OpenGate:
    """Açık kip (OAuth askıda; kullanıcının kararı, 2026-10-29): bütün uygulamanın önündeki kapı. `/mcp`'ye gelen
    istekler dakikada toplam `per_minute` ile sınırlıdır (429). Gizli hata ayıklama adresi `/mcp/<anahtar>`
    `/mcp`'ye çevrilir, isteğe `DEBUG_HEADER` eklenir (kayıtta parametreleriyle, sınırsız); dışarıdan gelen aynı
    başlık her istekte silinir. Yanlış anahtar 404 alır. İç erişim adresi de `/mcp/<anahtar>`'dır (anahtarlar ayrı
    tabloda): isteğe `INTERNAL_HEADER` eklenir (sınırsız, girdisiz kayıt)."""

    def __init__(self, app, store: AuthStore, per_minute: int = ANON_PER_MINUTE) -> None:
        self.app, self.store, self.per_minute = app, store, per_minute
        self.recent: list[float] = []

    async def __call__(self, scope, receive, send) -> None:
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        headers = [(k, v) for k, v in scope.get("headers", []) if k not in (DEBUG_HEADER, INTERNAL_HEADER)]
        path = scope.get("path", "")
        if path.startswith("/kullanim/") and scope.get("method") == "GET":
            return await self._usage(scope, send, path[len("/kullanim/"):].strip("/"))
        if path.startswith("/mcp/"):
            key = path[len("/mcp/"):].strip("/")
            if self.store.is_debug_key(key):
                added = (DEBUG_HEADER, b"1")
            elif (name := self.store.internal_key_name(key)) and name != REPORT_KEY:
                added = (INTERNAL_HEADER, name.encode())
            else:
                return await AnonymousGate._reply(send, 404, {"error": "not_found"}, [])
            scope = {**scope, "path": "/mcp", "raw_path": b"/mcp", "headers": [*headers, added]}
            return await self.app(scope, receive, send)
        scope = {**scope, "headers": headers}
        if path == "/mcp":
            now = time.monotonic()
            self.recent = [t for t in self.recent if now - t < 60] + [now]
            if len(self.recent) > self.per_minute:
                return await AnonymousGate._reply(send, 429, {
                    "error": "too_many_requests", "error_description": "Public access is busy; try again shortly."},
                    [(b"retry-after", b"30")])
        await self.app(scope, receive, send)

    async def _usage(self, scope, send, key: str) -> None:
        """S29: bu sunucunun gün başına kullanım sayıları (`kullanim_raporu.remote_payload`); yalnız `rapor` adlı iç
        erişim anahtarıyla, yoksa 404. Parametre, kullanıcı ve adres yoktur, yalnız sayılar."""
        if self.store.internal_key_name(key) != REPORT_KEY:
            return await AnonymousGate._reply(send, 404, {"error": "not_found"}, [])
        from urllib.parse import parse_qs
        from risale_mcp.kullanim_raporu import remote_payload
        days = (parse_qs(scope.get("query_string", b"").decode()).get("gun") or ["7"])[0]
        try:
            days = int(days)
        except ValueError:
            days = 7
        with self.store._lock:
            payload = remote_payload(self.store.conn, self.store.server, days)
        await AnonymousGate._reply(send, 200, payload, [])


class AnonymousGate:
    """`/mcp` önündeki kapı: jetonlu istek SDK'nın denetimine (`protected`), jetonsuz istek doğrudan MCP'ye
    (`inner`) gider; jetonsuz `sign_in` çağrısı 401 alır, hesapsız istekler dakika sınırını aşınca 429."""

    def __init__(self, protected, inner, resource_metadata_url: str, per_minute: int = ANON_PER_MINUTE) -> None:
        self.protected, self.inner = protected, inner
        self.challenge = (f'Bearer error="invalid_token", error_description="Sign in to use this tool", '
                          f'resource_metadata="{resource_metadata_url}", scope="{SCOPE}"')
        self.per_minute = per_minute
        self.recent: list[float] = []

    async def __call__(self, scope, receive, send) -> None:
        if any(name == b"authorization" for name, _ in scope.get("headers", [])):
            return await self.protected(scope, receive, send)
        body, more = b"", True
        if scope.get("method") == "POST":
            while more:
                message = await receive()
                body += message.get("body", b"")
                more = message.get("more_body", False)
            if _calls_protected_tool(body):
                return await self._reply(send, 401, {"error": "invalid_token",
                                                     "error_description": "Sign in to use this tool"},
                                         [(b"www-authenticate", self.challenge.encode())])
        now = time.monotonic()
        self.recent = [t for t in self.recent if now - t < 60] + [now]
        if len(self.recent) > self.per_minute:
            return await self._reply(send, 429, {"error": "too_many_requests",
                                                 "error_description": "Public access is busy; try again shortly."},
                                     [(b"retry-after", b"30")])
        replayed = False

        async def replay():
            nonlocal replayed
            if scope.get("method") == "POST" and not replayed:
                replayed = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()
        await self.inner(scope, replay, send)

    @staticmethod
    async def _reply(send, status: int, payload: dict, headers: list[tuple[bytes, bytes]]) -> None:
        data = json.dumps(payload).encode()
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(data)).encode()),
                                *headers]})
        await send({"type": "http.response.body", "body": data})


# ---------------------------------------------------------------- komut satırı

def _ask_password() -> str:
    first = getpass.getpass("Parola: ")
    if len(first) < 10:
        sys.exit("Parola en az 10 karakter olmalı.")
    if getpass.getpass("Parola (tekrar): ") != first:
        sys.exit("Parolalar aynı değil.")
    return first


def _when(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="risale-mcp auth", description="Hesaplar, oturumlar ve kullanım kaydı.")
    parser.add_argument("--db", type=Path, default=AUTH_DB)
    parser.add_argument("--server", choices=sorted(DEBUG_URLS), default="genel",
                        help="hangi sunucunun hata ayıklama adresi (genel ve hadis aynı auth.db'de, anahtarları ayrı)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("add-user", "passwd", "remove-user"):
        p = sub.add_parser(name)
        p.add_argument("user")
        if name == "add-user":
            p.add_argument("--generate", action="store_true", help="rastgele parola üret ve göster")
    sub.add_parser("users")
    p = sub.add_parser("sessions")
    p.add_argument("--user")
    p = sub.add_parser("revoke", help="oturumları kapat")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--user")
    group.add_argument("--session")
    group.add_argument("--all", action="store_true")
    p = sub.add_parser("usage")
    p.add_argument("--user")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--params", action="store_true", help="ayrıntılı kayıttaki parametreleri de göster")
    p.add_argument("--only", metavar="SUNUCU", help="yalnız bu sunucunun kaydı (genel, hadis, tefsir)")
    p = sub.add_parser("debug-url", help="açık kipin gizli hata ayıklama adresi: yeni anahtar ya da kapatma")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--new", action="store_true")
    group.add_argument("--revoke", action="store_true")
    p.add_argument("--base", help="adresin anahtardan önceki kısmı (varsayılan sunucunun alt alan adı, …/mcp)")
    p = sub.add_parser("internal-key", help="iç erişim adresi (S13.17; sohbet sayfası): yeni anahtar, kapatma, liste")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--new", metavar="AD")
    group.add_argument("--revoke", metavar="AD")
    group.add_argument("--list", action="store_true")
    p.add_argument("--base", help="adresin anahtardan önceki kısmı (varsayılan sunucunun alt alan adı, …/mcp)")
    p = sub.add_parser("debug", help="hesabın ayrıntılı kaydını aç ya da kapat")
    p.add_argument("user")
    p.add_argument("state", choices=["on", "off"])
    args = parser.parse_args(argv)
    store = AuthStore(args.db, server=args.server)
    try:
        if args.command == "add-user":
            password = secrets.token_urlsafe(15) if args.generate else _ask_password()
            store.add_user(args.user, password)
            print(f"{args.user} eklendi." + (f" Parola: {password}" if args.generate else ""))
        elif args.command == "passwd":
            store.set_password(args.user, _ask_password())
            print(f"{args.user}: parola değişti, açık oturumları kapatıldı.")
        elif args.command == "remove-user":
            store.remove_user(args.user)
            print(f"{args.user} silindi, oturumları kapatıldı.")
        elif args.command == "users":
            for u in store.users():
                lock = f", kilitli {_when(u['locked_until'])}'e kadar" if u["locked_until"] > time.time() else ""
                debug = ", ayrıntılı kayıt açık" if u["debug"] else ""
                print(f"{u['name']:20} {_when(u['created'])}{lock}{debug}")
        elif args.command == "sessions":
            for s in store.sessions(args.user):
                print(f"{s['session']}  {s['user']:16} {store.client_name(s['client_id']):24} "
                      f"başladı {_when(s['started'])}, bitiş {_when(s['expires'])}")
        elif args.command == "revoke":
            count = store.revoke(user=args.user, session=args.session) if not args.all else store.revoke()
            print(f"{count} jeton silindi.")
        elif args.command == "usage":
            for u in reversed(store.usage(args.user, args.limit, args.only)):
                status = f"HATA {u['error']}" if u["error"] else f"{u['ms']} ms"
                print(f"{_when(u['ts'])} {u['server'] or 'genel':6} {u['user'] or '-':12} {u['method']:16} "
                      f"{u['name'] or '':18} {status}")
                if args.params and u["params"]:
                    print(f"    {u['params']}")
        elif args.command == "debug-url":
            if args.revoke:
                store.revoke_debug_key()
                print(f"{args.server}: hata ayıklama adresi kapatıldı, kayıtlı parametreleri silindi.")
            else:
                print(f"{(args.base or DEBUG_URLS[args.server]).rstrip('/')}/{store.new_debug_key()}\n"
                      f"(eski adres geçersiz; bu adrese gelen istekler girdileriyle {DEBUG_DAYS} gün saklanır)")
        elif args.command == "internal-key":
            if args.list:
                for row in store.internal_keys():
                    print(f"{row['name']:12} {_when(row['created'])}")
            elif args.revoke:
                print(f"{args.server}: {args.revoke} " + ("kapatıldı." if store.revoke_internal_key(args.revoke)
                                                          else "diye bir anahtar yok."))
            else:
                print(f"{(args.base or DEBUG_URLS[args.server]).rstrip('/')}/{store.new_internal_key(args.new)}\n"
                      f"(aynı adın eski adresi geçersiz; bu adrese gelen istekler sınırsız, girdisiz kaydedilir)")
        elif args.command == "debug":
            store.set_debug(args.user, args.state == "on")
            print(f"{args.user}: ayrıntılı kayıt " + ("açık; parametreler {} gün saklanır.".format(DEBUG_DAYS)
                                                     if args.state == "on" else "kapalı; kayıtlı parametreler silindi."))
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
