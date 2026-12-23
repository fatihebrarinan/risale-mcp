"""Sunucunun erişimi ve kullanım kaydı.

**Açık kip** (kullanıcının kararı, 2026-10-29): genel sunucular `risale-mcp … --open` ile çalışır, herkes hesapsız ve
sınırlıdır (`OpenGate`: dakika sınırı; anlamsal aramanın günlük sınırı araçta, `ANON_SEMANTIC_PER_DAY`). Sınır adres
başına değil toplamdır: claude.ai'nin istekleri hep aynı adreslerden gelir. Hesaplı giriş (OAuth 2.1: istemci kaydı,
giriş sayfası, jetonlar, `sign_in`) OpenAI'ın portalı OAuth görünce onda ısrar ettiği için askıya alınmıştı; kodu
2026-12-23'te silindi (kullanıcının kararı). Erişimi kısıtlı bir sunucu gerekirse son hâli git'te: `1e8e0d5`. Eski
`auth.db`'lerdeki `users`, `clients`, `requests`, `codes`, `tokens` tablolarına dokunulmaz, okunmaz da.

**Gizli adresler** (`/mcp/<anahtar>`, sunucu başına; anahtarın yalnız SHA-256 özeti saklanır, dışarıdan gelen işaret
başlıkları her istekte silinir):
- Hata ayıklama (`auth debug-url --new`): istekler `DEBUG_USER` adıyla, girdileriyle `DEBUG_DAYS` gün kaydedilir ve
  sınırlara takılmaz.
- İç erişim (S13.17, `auth internal-key --new sohbet`): sohbet sayfası hadis, tefsir ve klasik sunucularını oradan
  çağırır; istekler `(iç:<ad>)` adıyla, girdisiz kaydedilir ve ortak sınırlara takılmaz. İç araçlar
  (`server.INTERNAL_TOOLS`) yalnız buradan ya da süreç içinden çağrılır; dışarıdan gelen çağrı (`is_outside_request`)
  "Unknown tool" alır. `rapor` adlı anahtar yalnız `/kullanim/<anahtar>`'ı açar (S29).

**Kullanım kaydı** (`usage`): her MCP isteği (ne zaman, hangi yöntem ve araç, süre, hata türü) kaydedilir. Parametreler
(arama sorguları, alıntılar) konuşma içeriğidir ve kaydedilmez: Anthropic'in dizin politikası (Software Directory
Policy 1E, 1G) gereksiz konuşma verisinin kayıt için bile toplanmasını yasaklar (kullanıcının kararı, 2026-10-29); tek
istisna hata ayıklama adresidir. Kayıtlar `USAGE_DAYS` gün tutulur (gizlilik politikası: site/gizlilik.html), eskileri
günde bir silinir.

Uzak sunucuda: `scripts/sunucu.sh auth debug-url --new` (`https://mcp.risalemcp.com/mcp/<anahtar>`), hadis için
`scripts/sunucu.sh auth --server hadis debug-url --new`, tefsir ve klasik için
`[PROFIL=klasik] scripts/tefsir-sunucu.sh auth debug-url --new` (kayıt o makinede). Okuma
`scripts/sunucu.sh auth usage --user '(debug)' --params [--only hadis]`, kapatma `--revoke`.
Veri `data/auth.db`'dedir (git'e eklenmez); `risale.db` her kurulumda sıfırdan yazıldığı için oraya konmaz.

Yönetim: `risale-mcp auth usage`, `debug-url`, `internal-key`. Parola özeti (`hash_password`, `check_password`) ve
kilit sayıları okuma platformunun ve sohbetin kendi hesapları içindir (`site_auth.py`, `sohbet_hesap.py`).
"""

import argparse
import base64
import contextvars
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import sys
import threading
import time
from pathlib import Path

from risale_mcp.paths import DATA_DIR

AUTH_DB = DATA_DIR / "auth.db"
MAX_FAILURES = 5                       # bundan sonra hesap kilitlenir; her yeni hatada süre ikiye katlanır
LOCK_SECONDS = 60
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


class AuthStore:
    """`data/auth.db`: kullanım kaydı ve gizli adreslerin anahtarları."""

    def __init__(self, path: Path = AUTH_DB, server: str = "genel") -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.server = server              # aynı makinedeki sunucular (genel, hadis) tek kaydı paylaşır
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        if "server" not in {row["name"] for row in self.conn.execute("PRAGMA table_info(usage)")}:
            self.conn.execute("ALTER TABLE usage ADD COLUMN server TEXT")      # eski kayıtlar: genel
        if "server" not in {row["name"] for row in self.conn.execute("PRAGMA table_info(debug_keys)")}:
            self.conn.execute("ALTER TABLE debug_keys ADD COLUMN server TEXT NOT NULL DEFAULT 'genel'")
        self._clear_params(time.time())
        self._pruned = 0.0

    def _clear_params(self, now: float) -> None:
        """Hata ayıklama adresinden gelmeyen ve `DEBUG_DAYS`'i geçmiş kayıtların parametreleri silinir."""
        self.conn.execute("UPDATE usage SET params = NULL WHERE params IS NOT NULL"
                          " AND (ts < ? OR user IS NULL OR user != ?)",
                          (now - DEBUG_DAYS * 86400, DEBUG_USER))

    def _run(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self.conn.execute(sql, params).fetchall()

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

    # ------------------------------------------------------------ kullanım kaydı

    def log(self, user: str | None, client_id: str | None, method: str, name: str | None,
            ms: int, error: str | None, detail: dict | None = None) -> None:
        """`detail` (araç girdileri, sonuç) yalnızca hata ayıklama adresinden gelen istekte yazılır. `client_id` eski
        kayıtların sütunudur, yenilerde boştur."""
        now = time.time()
        if now - self._pruned > 86400:                   # saklama süresini aşanlar günde bir silinir
            self._pruned = now
            self._run("DELETE FROM usage WHERE ts < ?", (now - USAGE_DAYS * 86400,))
            with self._lock:
                self._clear_params(now)
        params = json.dumps(detail, ensure_ascii=False) if detail is not None and user == DEBUG_USER else None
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
    sonuç (`_detail`) yalnızca hata ayıklama adresinden gelen istekte yazılır (`AuthStore.log`)."""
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
            params = ctx.params if isinstance(ctx.params, dict) else None
            name = params.get("name") or params.get("uri") if params else None
            if ctx.method not in ("ping",):
                user = DEBUG_USER if debug else f"(iç:{internal})" if internal else None
                store.log(user, None, ctx.method,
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


# ---------------------------------------------------------------- hesapsız erişim

ANON_PER_MINUTE = 120                  # bütün hesapsız MCP istekleri, toplam
ANON_SEMANTIC_PER_DAY = 2000           # hesapsızların günlük anlamsal arama sınırı, toplam


def start_of_day(now: float | None = None) -> float:
    t = time.localtime(now or time.time())
    return time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))


async def _reply(send, status: int, payload: dict, headers: list[tuple[bytes, bytes]]) -> None:
    data = json.dumps(payload).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(data)).encode()),
                            *headers]})
    await send({"type": "http.response.body", "body": data})


class OpenGate:
    """Açık kip (kullanıcının kararı, 2026-10-29): bütün uygulamanın önündeki kapı. `/mcp`'ye gelen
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
                return await _reply(send, 404, {"error": "not_found"}, [])
            scope = {**scope, "path": "/mcp", "raw_path": b"/mcp", "headers": [*headers, added]}
            return await self.app(scope, receive, send)
        scope = {**scope, "headers": headers}
        if path == "/mcp":
            now = time.monotonic()
            self.recent = [t for t in self.recent if now - t < 60] + [now]
            if len(self.recent) > self.per_minute:
                return await _reply(send, 429, {
                    "error": "too_many_requests", "error_description": "Public access is busy; try again shortly."},
                    [(b"retry-after", b"30")])
        await self.app(scope, receive, send)

    async def _usage(self, scope, send, key: str) -> None:
        """S29: bu sunucunun gün başına kullanım sayıları (`kullanim_raporu.remote_payload`); yalnız `rapor` adlı iç
        erişim anahtarıyla, yoksa 404. Parametre, kullanıcı ve adres yoktur, yalnız sayılar."""
        if self.store.internal_key_name(key) != REPORT_KEY:
            return await _reply(send, 404, {"error": "not_found"}, [])
        from urllib.parse import parse_qs
        from risale_mcp.kullanim_raporu import remote_payload
        days = (parse_qs(scope.get("query_string", b"").decode()).get("gun") or ["7"])[0]
        try:
            days = int(days)
        except ValueError:
            days = 7
        with self.store._lock:
            payload = remote_payload(self.store.conn, self.store.server, days)
        await _reply(send, 200, payload, [])


# ---------------------------------------------------------------- komut satırı

def _when(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="risale-mcp auth", description="Kullanım kaydı ve gizli adresler.")
    parser.add_argument("--db", type=Path, default=AUTH_DB)
    parser.add_argument("--server", choices=sorted(DEBUG_URLS), default="genel",
                        help="hangi sunucunun hata ayıklama adresi (genel ve hadis aynı auth.db'de, anahtarları ayrı)")
    sub = parser.add_subparsers(dest="command", required=True)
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
    args = parser.parse_args(argv)
    store = AuthStore(args.db, server=args.server)
    try:
        if args.command == "usage":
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
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
