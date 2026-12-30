"""S12.2: sohbet sayfasının hesapları (`risalemcp.com/sohbet/`), e-posta doğrulama koduyla.

Kullanıcının kararları (2026-11-25): sohbet için hesap şart; herkes kendisi açar ama adresini e-postayla gelen kodla
doğrular (sınırsız hesap açılmasın). Hesaplar davetli bölümün hesapları değildir (`site_auth.py`): ayrı veritabanı
`data/sohbet.db`, ayrı çerez. Sebep: kendi açılan hesap `/taslak/` ya da `/oku/`'ya hiçbir yoldan giremesin; sohbet
ileride kendi alan adına taşınacak (S12.8); saklananlar ayrı anlatılır. Parola özeti ve kilit kuralı `auth.py`'dekidir.

Akış: (1) adres yazılır, (2) adrese 6 haneli kod gider (10 dk, en çok 5 deneme), (3) kod ve yeni parola yazılır: hesap
yoksa açılır, varsa parolası değişir (oturumları kapanır), giriş yapılmış olur. S16.3'ten beri (kullanıcının kararı,
2026-11-29) iki kapısı var: kayıt (`kayit`) kayıtlı adrese kod göndermez, "zaten kayıtlı, giriş yapın" der; parola
yenileme (`parola`, girişteki "Parolamı unuttum") yalnız kayıtlı adrese gönderir. Bedeli bilerek kabul edildi: bir
adresin kayıtlı olduğu anlaşılabilir (önceden sayfa bunu söylemiyordu). Kodu doğrulayan uç (`kayit/kod`) ortaktır.

Sınırlar (kötüye kullanım ve e-posta servisinin kotası): aynı adrese 60 sn'de bir, günde en çok 5 kod; aynı IP'den
saatte en çok 10 kod (IP yalnız bellekte sayılır, yazılmaz); bütün site günde en çok `SOHBET_GUNLUK_KOD` (200) kod.
Doğrulama hesapları zorlaştırır, engellemez: asıl sınır kişi başı soru kotası ve bütçe tavanıdır (S12.4).
Alıcıya ulaşmayan ileti (kod sayfası akıbetini `failed` öğrenince) adres başına sayımdan düşer (`refund_send`):
okuyucu ulaşmayan kodlar yüzünden kilitlenmesin; 60 sn ve IP sınırı yine işler.

Scaleway'in engel listesi (2026-11-28): alıcı sunucu "kutu dolu" ya da "adres yok" deyince Scaleway adresi kendisi
bir süre (kutu dolu: 7 gün) engeller, sonraki iletiler alıcıya hiç gitmeden düşer (`flags: blocklisted`). Kod sayfası
bunu okuyucuya söyler ve destek adresine yazmasını ister. Engel kendiliğinden kaldırılmaz (dolu kutuya yeniden yeniden
göndermek alan adının itibarını zedeler), yönetici okuyucunun haberiyle kaldırır:
`eposta-engel` (liste), `eposta-engel kaldir <e-posta>` (Scaleway'deki engeli ve adresin günlük kod sayımını siler).

Saklananlar (gizlilik politikası söyler, S12.6): e-posta, parola özeti, açılış ve son giriş zamanı, yanlış deneme
sayısı; bekleyen kodun yalnız özeti ve zamanları (kullanılınca ya da bir gün sonra silinir); oturumun özeti; günlük
gönderilen kod sayısı (adressiz); sohbetin kullanım satırları (`usage`, soru ve cevap yok; hesap silinince adsız);
S13.1'den beri saklanan konuşmalar (`conversations`, `turns`; ayar `users.keep_history`, varsayılan açık; yalnız
sahibine gösterilir, ekip okumaz; kullanıcı tek tek ya da hepsini siler, hesapla birlikte hepsi gider).
Hesabı kullanıcı kendisi siler (`hesap`).

S18 (kullanıcının kararı, 2026-11-29): "Google ile devam et" (`SOHBET_GOOGLE_ID`, `SOHBET_GOOGLE_SECRET`; yoksa düğme
çıkmaz). Google'dan yalnız doğrulanmış e-posta alınır, hesap adresle bağlanır; Google'la açılan hesabın parolası
boştur (parolayla girişte ne yapacağı söylenir, silerken adresini yazar). Kuralları aşağıda "S18: Google ile giriş".

Taşınabilirlik (S12.8): yol öneki, sitenin adresi, sayfadaki ad ve gönderen adres ayardandır (`Config`, ortam
değişkenleri `SOHBET_*`); sayfalarda sabit adres yok.

E-posta: `ScalewayMailer` (Scaleway Transactional Email, AB; `SCW_SECRET_KEY`, `SCW_PROJECT_ID`), geliştirmede
`LogMailer` (kodu dosyaya yazar; yalnız `--dev`). Anahtar yoksa servis `--dev` olmadan açılmaz.

E-postanın adresi: gönderen `noreply@ayinedar.org` (Scaleway'de doğrulandı), Reply-To destek adresi
(`destek@ayinedar.org`, Cloudflare yönlendirmesi). Kökteki SPF'te `include:_spf.tem.scaleway.com`; MX kayıtları
`destek@` yönlendirmesinindir, dokunulmaz. Kod e-postasında bağlantı yok (Proton'un süzgeci yeni alan adına bağlantıyı
reddetti). Kod sayfası iletinin akıbetini sayfaya özgü jetonla sorar (S13.23.1, `kayit/eposta`, `delivery`: teslim
süresi ya da teslim edilemeyişin sebebi); son iletilerin teslim süreleri `eposta-sure [--n 30]`.

Sayfanın bu modüldeki parçaları: tanıtımlı hesap oluşturma `HERO` (genel sayfada `HERO_GENERAL`, `general_page()`;
S17.2'den beri `/kayit`'te, kök hesapsız sohbettir), ilk girişteki rehberin görüldüğü `users.tour_seen` (S13.23.6;
yeniden `#tanitim` ya da Ayarlar › Belgeler), güvenlik başlıkları `SECURITY` (saf ASGI; HSTS Caddy'de), PWA (manifesto,
yalnız çevrimdışı sayfası olan `sw.js`), kendi gizlilik, şartlar ve Hakkında sayfaları girişsiz (`/gizlilik`,
`/sartlar`, `/en/privacy`, `/en/terms`, `/hakkinda`; `sohbet_assets/`, `DOCS`, tarih `POLICY_DATE`). Sitenin ana
politikasına sohbetin verisi girmez (eklentilerinkidir); saklanan değişirse bu sayfalar da değişir. Sayfanın düzeni
(konuşmalar, Kaynaklar, ayarlar, temalar, ayna figürü) `sohbet_assets/sohbet.js` başında; örnek konuşma
`sohbet_assets/ornek-konusma.json` (genel sayfada `ornek-konusma-genel.json`; `sohbet ornek` üretir, kullanıcı seçer).
    uv run python -m risale_mcp.sohbet_hesap serve [--port 8010] [--dev]
    uv run python -m risale_mcp.sohbet_hesap users | remove-user <e-posta> | revoke <e-posta>
    scripts/sunucu.sh sohbet eposta-engel [kaldir <e-posta>]     # sunucuda
"""

import argparse
import asyncio
import functools
import hashlib
import html
import json
import os
import re
import secrets
import sqlite3
import time
import urllib.request
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote, urlencode

from risale_mcp import dil
from risale_mcp.auth import LOCK_SECONDS, MAX_FAILURES, check_password, hash_password
from risale_mcp.paths import DATA_DIR, INTERIM_DIR

DB = DATA_DIR / "sohbet.db"
COOKIE = "sohbet_oturum"
SESSION_DAYS = 30
APP_SESSION_DAYS = 90                    # S30.1: telefon uygulamasının oturumu, kullandıkça uzar
ASSETS = Path(__file__).parent / "sohbet_assets"
MIN_PASSWORD = 10
CODE_MINUTES = 10
CODE_ATTEMPTS = 5
RESEND_SECONDS = 60
CODES_PER_EMAIL_DAY = 5
CODES_PER_IP_HOUR = 10
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_DUMMY = hash_password(secrets.token_hex(8))
NO_PASSWORD = ("Bu hesabın parolası yok, Google ile açıldı. \u201cGoogle ile devam et\u201d düğmesini kullanın ya da "
               "\u201cParolamı unuttum\u201d ile bir parola belirleyin.")
NO_PASSWORD_EN = ("This account has no password: it was opened with Google. Use the \u201cContinue with Google\u201d "
                  "button, or set a password with \u201cI forgot my password\u201d.")


@dataclass(frozen=True)
class Config:
    """Alan adına ve ada bağlı her şey (S12.8: taşınınca yalnız burası değişir)."""
    prefix: str = "/sohbet/"
    site: str = "https://risalemcp.com"
    name: str = "Risale MCP"
    sender: str = "noreply@risalemcp.com"
    support: str = "destek@risalemcp.com"     # S13.15.4: sayfaların iletişim adresi ve e-postanın Reply-To'su
    home: str = "https://risalemcp.com"       # S13.15.4: çatı site (sayfa altındaki bağlantı)
    daily_codes: int = 200
    google_id: str = ""                       # S18: "Google ile devam et" (OAuth istemcisi; boşsa düğme yok)
    google_secret: str = ""
    # S31.3: iPhone uygulaması. Google'ın iOS istemcisi ayrıdır (belirtecin `aud`'u o olur). Apple ile giriş ancak dördü de
    # doluysa açılır: anahtar olmadan hesap silinince Apple'ın verdiği izin geri alınamaz (Apple'ın şartı).
    google_ios_id: str = ""
    apple_id: str = ""                        # uygulamanın kimliği (org.ayinedar.app)
    apple_team: str = ""
    apple_key_id: str = ""
    apple_key: str = ""                       # .p8 dosyasının içi

    @classmethod
    def from_env(cls) -> "Config":
        d = cls()
        prefix = os.environ.get("SOHBET_PREFIX", d.prefix)
        return cls(prefix="/" + prefix.strip("/") + "/" if prefix.strip("/") else "/",
                   site=os.environ.get("SOHBET_SITE", d.site).rstrip("/"),
                   name=os.environ.get("SOHBET_NAME", d.name),
                   sender=os.environ.get("SOHBET_FROM", d.sender),
                   support=os.environ.get("SOHBET_DESTEK", d.support),
                   home=os.environ.get("SOHBET_CATI", d.home).rstrip("/"),
                   daily_codes=int(os.environ.get("SOHBET_GUNLUK_KOD", d.daily_codes)),
                   google_id=os.environ.get("SOHBET_GOOGLE_ID", "").strip(),
                   google_secret=os.environ.get("SOHBET_GOOGLE_SECRET", "").strip(),
                   google_ios_id=os.environ.get("SOHBET_GOOGLE_IOS_ID", "").strip(),
                   apple_id=os.environ.get("SOHBET_APPLE_ID", "").strip(),
                   apple_team=os.environ.get("SOHBET_APPLE_TEAM", "").strip(),
                   apple_key_id=os.environ.get("SOHBET_APPLE_KEY_ID", "").strip(),
                   apple_key=os.environ.get("SOHBET_APPLE_KEY", "").strip().replace("\\n", "\n"))   # .env'de tek satır

    @property
    def google(self) -> bool:
        return bool(self.google_id and self.google_secret)

    @property
    def apple(self) -> bool:
        return bool(self.apple_id and self.apple_team and self.apple_key_id and self.apple_key)


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    email        TEXT PRIMARY KEY,
    password     TEXT NOT NULL,
    created      REAL NOT NULL,
    failures     INTEGER NOT NULL DEFAULT 0,
    locked_until REAL NOT NULL DEFAULT 0,
    last_login   REAL
);
CREATE TABLE IF NOT EXISTS codes (
    email     TEXT PRIMARY KEY,         -- bekleyen tek kod; yenisi eskisini geçersiz kılar
    digest    TEXT NOT NULL,            -- adres ve kodun SHA-256 özeti
    created   REAL NOT NULL,
    expires   REAL NOT NULL,
    attempts  INTEGER NOT NULL DEFAULT 0,
    sends     TEXT NOT NULL DEFAULT '[]'   -- son bir gündeki gönderim zamanları (adres başına sınır)
);
CREATE TABLE IF NOT EXISTS sessions (
    id        TEXT PRIMARY KEY,         -- çerezdeki jetonun SHA-256 özeti
    email     TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
    created   REAL NOT NULL,
    expires   REAL NOT NULL,
    last_seen REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS daily_codes (
    day TEXT PRIMARY KEY,               -- YYYY-AA-GG (UTC); adres yok
    n   INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS usage (      -- S12.3: soru başına bir satır (`sohbet.log_usage`); soru ve cevap yok
    ts          REAL NOT NULL,
    email       TEXT,                   -- hesap silinince NULL
    model       TEXT NOT NULL,
    rounds      INTEGER NOT NULL,       -- model çağrısı
    tools       INTEGER NOT NULL,       -- araç çağrısı
    input       INTEGER NOT NULL,
    output      INTEGER NOT NULL,
    cache_write INTEGER NOT NULL,
    cache_read  INTEGER NOT NULL,
    cost        REAL NOT NULL,          -- $, yaklaşık (asıl fatura Console'da)
    seconds     REAL NOT NULL,
    sources     INTEGER,                -- cevaptaki kaynak sayısı
    problems    INTEGER,                -- düzeltmeden sonra da denetimden geçmeyen
    corrected   INTEGER,                -- düzeltmeye gitti mi
    outcome     TEXT NOT NULL,          -- done | error | cancelled
    fixed       INTEGER,                -- S12.9: sunucunun yerini düzelttiği işaret
    dropped     INTEGER,                -- kimliği olmadığı için silinen alıntısız işaret
    leaks       INTEGER,                -- düz metne yazılmış, silinen kimlik
    paragraphs  INTEGER,                -- cevabın düz yazı paragrafları
    unmarked    INTEGER                 -- içinde hiç işaret olmayanlar (düz cümledeki iddianın sıklığı için)
);
CREATE INDEX IF NOT EXISTS usage_ts ON usage(ts);
CREATE TABLE IF NOT EXISTS feedback (   -- S12.12: cevaba oy (1/-1), S13.4: tıklayınca, not sonra aynı satırda; soru ve cevap yalnız kullanıcı kutuyu işaretlediyse
    ts        REAL NOT NULL,
    email     TEXT,                     -- hesap silinince NULL (not, soru ve cevap da silinir; oy kalır)
    vote      INTEGER NOT NULL,         -- 1 | -1; S26: "Aradığınızı buldunuz mu?" 1 evet, 0 kısmen, -1 hayır
    note      TEXT,
    question  TEXT,
    answer    TEXT,                     -- okuyucunun gördüğü cevap ve kaynakları, düz metin
    model     TEXT
);
CREATE INDEX IF NOT EXISTS feedback_ts ON feedback(ts);
CREATE TABLE IF NOT EXISTS conversations (   -- S13.1: saklanan konuşmalar; yalnız sahibine gösterilir, ekip okumaz
    id       TEXT PRIMARY KEY,          -- rastgele (paylaşım bağlantısı da ileride bunu kullanabilir)
    email    TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
    title    TEXT NOT NULL,             -- ilk sorudan kısaltılır; kullanıcı değiştirebilir
    created  REAL NOT NULL,
    updated  REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS conversations_user ON conversations(email, updated);
CREATE TABLE IF NOT EXISTS turns (
    conversation TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    n         INTEGER NOT NULL,         -- konuşmadaki sıra, 0'dan
    ts        REAL NOT NULL,
    question  TEXT NOT NULL,
    raw       TEXT NOT NULL,            -- modelin cevabı, işaretler düzeltilmiş (sonraki soruda geçmiş olarak gider)
    markdown  TEXT NOT NULL,            -- okuyucunun gördüğü cevap
    sources   TEXT NOT NULL,            -- Kaynaklar, JSON
    corrected INTEGER NOT NULL DEFAULT 0,
    feedback  INTEGER,                  -- okuyucunun cevabı (1 | 0 | -1, S26); geri bildirimin kendisi `feedback` tablosunda
    PRIMARY KEY (conversation, n)
);
CREATE TABLE IF NOT EXISTS shares (     -- S13.19.1: paylaşım bağlantısının donmuş kopyası (`paylasim.py`)
    id           TEXT PRIMARY KEY,      -- bağlantıdaki rastgele kimlik
    created      REAL NOT NULL,
    owner        TEXT REFERENCES users(email) ON DELETE CASCADE,          -- hesapsızda NULL
    conversation TEXT REFERENCES conversations(id) ON DELETE CASCADE,     -- saklanan konuşmadan paylaşıldıysa
    key          TEXT,                  -- hesapsızın kaldırma anahtarının özeti
    digest       TEXT NOT NULL,         -- kopyanın özeti (aynı kopya ikinci bağlantı açmasın)
    title        TEXT NOT NULL,
    turns        TEXT NOT NULL,         -- JSON: soru, cevap, Kaynaklar (sayfada görünen hâli)
    reports      INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS shares_owner ON shares(owner, created);
CREATE TABLE IF NOT EXISTS keys (       -- S13.19.1: sunucunun gizli anahtarları (paylaşım imzası)
    name  TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS apple (      -- S31.3: Apple ile giriş; hesap silinince izin `refresh` ile geri alınır
    sub     TEXT PRIMARY KEY,           -- Apple'ın bu uygulamaya verdiği kişi kimliği
    email   TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
    refresh TEXT                        -- iptal belirteci; bizim anahtarımız olmadan işe yaramaz
);
CREATE INDEX IF NOT EXISTS apple_email ON apple(email);
CREATE TABLE IF NOT EXISTS reports (    -- S30.1: uygulamada "Bu cevabı bildir"; soru ve cevap okuyucunun gönderdiğidir
    ts        REAL NOT NULL,
    email     TEXT,                     -- hesap silinince NULL (not, soru ve cevap da silinir)
    reason    TEXT NOT NULL,            -- `sohbet_v1.REASONS`
    note      TEXT,
    question  TEXT,
    answer    TEXT
);
CREATE TABLE IF NOT EXISTS translations (   -- S21: kaynağın Arapça cümlelerinin yapay zekâ tercümesi; kişiye bağlı değil
    lib      TEXT NOT NULL,             -- risale | tefsir | hadis | klasik
    id       TEXT NOT NULL,             -- cümle (ya da rivayet parçası) kimliği
    hash     TEXT NOT NULL,             -- çevrilen metnin özeti: metin değişirse yeniden çevrilir
    version  TEXT NOT NULL,             -- istem sürümü (`tercume.PROMPT_VERSION`)
    model    TEXT NOT NULL,
    text     TEXT NOT NULL,
    ts       REAL NOT NULL,
    PRIMARY KEY (lib, id, hash, version, model)
);
"""
# Sonradan eklenen sütunlar: eski veritabanına eklenir (CREATE TABLE IF NOT EXISTS var olan tabloyu değiştirmez).
ADDED_COLUMNS = {"usage": {**{c: "INTEGER" for c in ("fixed", "dropped", "leaks", "paragraphs", "unmarked")},
                           "libraries": "TEXT",      # S13.17: sorunun açık öbür kütüphaneleri ("tefsir,hadis")
                           # S23.1: süreler (sn, `sohbet.Tally.timing`): kalan metnin ilk parçası, model, araç,
                           # denetim; araçlar paralel çalışsaydı kazanılacak süre, birden çok araç isteyen tur
                           **{c: "REAL" for c in ("first_text", "model_seconds", "tool_seconds", "check_seconds",
                                                  "parallel_gain")},
                           "multi_rounds": "INTEGER"},
                 # S13.1: konuşmaları hesapta sakla (varsayılan açık; kapalıyken konuşma yalnız tarayıcıda)
                 "users": {"keep_history": "INTEGER NOT NULL DEFAULT 1",
                           "tour_seen": "INTEGER NOT NULL DEFAULT 0"},   # S13.23.6: ilk girişteki rehber görüldü
                 # S30.1: telefon uygulamasının oturumu (süresi kullandıkça uzar)
                 "sessions": {"app": "INTEGER NOT NULL DEFAULT 0"},
                 # S13.3: cevabın adımları ("… okunuyor"), JSON; S13.4 (c): çağrılan araçlar (sonraki soruda modele), JSON
                 "turns": {"steps": "TEXT", "reads": "TEXT",
                           "mode": "TEXT",           # turun kapsamı: serbest, risale (S34 öncesinde kip: tarama, ayet, hadis)
                           "libraries": "TEXT",      # S13.17: turda açık öbür kütüphaneler, JSON
                           "auto": "INTEGER",        # S34'e kadar: kipi Otomatik seçti; artık yazılmaz, okunmaz
                           "model": "TEXT",          # D17.6: okuyucunun seçtiği model (seçmediyse boş)
                           # S32: bu cevabın geri bildirimi (`feedback` satırının rowid'i): seçim ve not sonradan da
                           # değişir. Konuşma silinince bağ da gider, geri bildirimin satırı konuşmayı bilmez
                           "feedback_id": "INTEGER",
                           # S36: cevabın süresi ve yaklaşık maliyeti, `model` gibi yalnız model seçebilen hesapta
                           "seconds": "REAL", "cost": "REAL"}}
# S32'den önceki seçimler: turun seçimiyle aynı, o turla sonraki tur arasında verilmiş tek geri bildirim varsa odur
# (soru o zaman yalnız son cevabın altındaydı); birden çoksa bağlanmaz, değiştirilince yeni satır açılır.
LINK_OLD_FEEDBACK = """
WITH found AS (
    SELECT t.conversation, t.n, MIN(f.rowid) AS id FROM turns t
    JOIN conversations c ON c.id = t.conversation
    JOIN feedback f ON f.email = c.email AND f.vote = t.feedback AND f.ts >= t.ts AND f.ts < COALESCE(
        (SELECT MIN(x.ts) FROM turns x WHERE x.conversation = t.conversation AND x.n > t.n), 1e12)
    WHERE t.feedback IS NOT NULL GROUP BY t.conversation, t.n HAVING COUNT(*) = 1),
single AS (SELECT id FROM found GROUP BY id HAVING COUNT(*) = 1)
UPDATE turns SET feedback_id = (SELECT id FROM found WHERE found.conversation = turns.conversation AND found.n = turns.n)
WHERE EXISTS (SELECT 1 FROM found WHERE found.conversation = turns.conversation AND found.n = turns.n
              AND found.id IN (SELECT id FROM single))
"""
# S36'dan önceki cevapların süresi ve maliyeti kullanım kaydından: satırı cevap saklandıktan hemen sonra yazılır. Aynı
# hesabın aynı modelle o an tek satırı varsa odur, birden çoksa ya da silindiyse (90 gün) boş kalır.
FILL_OLD_COST = """
UPDATE turns SET (seconds, cost) = (
    SELECT MIN(u.seconds), MIN(u.cost) FROM usage u JOIN conversations c ON c.id = turns.conversation
    WHERE u.email = c.email AND u.model = turns.model AND u.outcome = 'done' AND u.ts BETWEEN turns.ts AND turns.ts + 5
    HAVING COUNT(*) = 1)
WHERE model IS NOT NULL
"""


def norm_email(email: str) -> str:
    return email.strip().lower()


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class Refused(ValueError):
    """Kullanıcıya gösterilecek ret (sınır, yanlış kod…)."""


class TooSoon(Refused):
    """Az önce kod gönderildi: kod sayfası açık kalır."""


class Store:
    def __init__(self, path: Path = DB) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as c:
            c.executescript(SCHEMA)
            for table, columns in ADDED_COLUMNS.items():
                have = {r["name"] for r in c.execute(f"PRAGMA table_info({table})")}
                for column, kind in columns.items():
                    if column not in have:
                        c.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
                        if column == "feedback_id":
                            c.execute(LINK_OLD_FEEDBACK)
                        if column == "cost" and table == "turns":
                            c.execute(FILL_OLD_COST)
        path.chmod(0o600)

    def _conn(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys = ON")
        return c

    def _run(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._conn() as c:
            return c.execute(sql, params).fetchall()

    # ------------------------------------------------------------ hesaplar

    def exists(self, email: str) -> bool:
        return bool(self._run("SELECT 1 FROM users WHERE email = ?", (norm_email(email),)))

    def users(self) -> list[sqlite3.Row]:
        return self._run("SELECT email, created, last_login, failures, locked_until FROM users ORDER BY created")

    def remove_user(self, email: str) -> None:
        email = norm_email(email)
        self._run("DELETE FROM sessions WHERE email = ?", (email,))
        self._run("DELETE FROM codes WHERE email = ?", (email,))
        self._run("DELETE FROM apple WHERE email = ?", (email,))
        self._run("DELETE FROM users WHERE email = ?", (email,))      # konuşmalar ve turları da (ON DELETE CASCADE)
        self._run("DELETE FROM conversations WHERE email = ?", (email,))   # yabancı anahtar kapalı eski kayıtlara karşı
        self._run("DELETE FROM shares WHERE owner = ?", (email,))           # S13.19.1: paylaşım bağlantıları da
        self._run("UPDATE usage SET email = NULL WHERE email = ?", (email,))    # maliyet sayımı kalır, adsız
        self._run("UPDATE feedback SET email = NULL, note = NULL, question = NULL, answer = NULL WHERE email = ?",
                  (email,))                                                  # oy kalır, yazdıkları silinir
        self._run("UPDATE reports SET email = NULL, note = NULL, question = NULL, answer = NULL WHERE email = ?", (email,))

    def login(self, email: str, password: str, now: float | None = None) -> tuple[bool, str | None]:
        now = time.time() if now is None else now
        email = norm_email(email)
        rows = self._run("SELECT * FROM users WHERE email = ?", (email,))
        if not rows:
            check_password(password, _DUMMY)            # süre farkından hesabın varlığı anlaşılmasın
            return False, dil.L("E-posta ya da parola yanlış.", "Wrong e-mail or password.")
        user = rows[0]
        if not user["password"]:                        # S18: Google ile açılmış, parolası yok
            check_password(password, _DUMMY)
            return False, dil.L(NO_PASSWORD, NO_PASSWORD_EN)
        if user["locked_until"] > now:
            return False, dil.L(f"Çok fazla yanlış deneme. {int(user['locked_until'] - now) + 1} saniye sonra tekrar deneyin.",
                                f"Too many wrong attempts. Try again in {int(user['locked_until'] - now) + 1} seconds.")
        if check_password(password, user["password"]):
            self._run("UPDATE users SET failures = 0, locked_until = 0, last_login = ? WHERE email = ?", (now, email))
            return True, None
        failures = user["failures"] + 1
        locked = now + LOCK_SECONDS * 2 ** (failures - MAX_FAILURES) if failures >= MAX_FAILURES else 0
        self._run("UPDATE users SET failures = ?, locked_until = ? WHERE email = ?", (failures, locked, email))
        return False, dil.L("E-posta ya da parola yanlış.", "Wrong e-mail or password.")

    def has_password(self, email: str) -> bool:
        rows = self._run("SELECT password FROM users WHERE email = ?", (norm_email(email),))
        return bool(rows and rows[0]["password"])

    def google_login(self, email: str, now: float | None = None) -> bool:
        """S18: Google'ın doğruladığı adresle giriş. Hesap yoksa parolasız açılır (parolayı sonradan "Parolamı
        unuttum" ile koyabilir); varsa aynı hesaptır, yanlış deneme kilidi kalkar. Yeni hesapsa True."""
        now = time.time() if now is None else now
        email = norm_email(email)
        if self.exists(email):
            self._run("UPDATE users SET failures = 0, locked_until = 0, last_login = ? WHERE email = ?", (now, email))
            return False
        self._run("INSERT INTO users (email, password, created, last_login) VALUES (?, '', ?, ?)", (email, now, now))
        return True

    def apple_login(self, sub: str, email: str | None, refresh: str | None, now: float | None = None) -> str:
        """S31.3: Apple'ın doğruladığı kişinin hesabı. Kişi `sub` ile tanınır: Apple e-postayı her girişte vermeyebilir,
        okuyucu Apple'daki adresini sonradan değiştirebilir. İlk girişte adresle hesap açılır ya da aynı adresli hesaba
        bağlanır (Google'daki gibi). Hesabın adresini döndürür."""
        rows = self._run("SELECT email FROM apple WHERE sub = ?", (sub,))
        known = rows[0]["email"] if rows and self.exists(rows[0]["email"]) else None
        if not (known or email):
            raise Refused(dil.L("Apple e-posta adresinizi iletmedi. E-posta koduyla hesap açabilirsiniz.",
                                "Apple did not share your e-mail address. You can open an account with an e-mail code."))
        email = norm_email(known or email)
        self.google_login(email, now)
        self._run("INSERT INTO apple (sub, email, refresh) VALUES (?, ?, ?) ON CONFLICT(sub) DO UPDATE SET "
                  "email = excluded.email, refresh = coalesce(excluded.refresh, refresh)", (sub, email, refresh))
        return email

    def apple_tokens(self, email: str) -> list[str]:
        return [r["refresh"] for r in self._run("SELECT refresh FROM apple WHERE email = ? AND refresh IS NOT NULL",
                                                (norm_email(email),))]

    # ------------------------------------------------------------ doğrulama kodu

    def new_code(self, email: str, daily_limit: int, now: float | None = None) -> tuple[str, bool]:
        """Adrese yeni kod; (kod, hesap var mı). Sınır aşılırsa `Refused`. Kod yalnız özetiyle saklanır."""
        now = time.time() if now is None else now
        email = norm_email(email)
        if not EMAIL.match(email) or len(email) > 200:
            raise Refused(dil.L("Geçerli bir e-posta adresi yazın.", "Write a valid e-mail address."))
        self._run("DELETE FROM codes WHERE expires < ? AND created < ?", (now, now - 86400))
        rows = self._run("SELECT sends FROM codes WHERE email = ?", (email,))
        sends = [t for t in json.loads(rows[0]["sends"]) if t > now - 86400] if rows else []
        if sends and now - sends[-1] < RESEND_SECONDS:
            wait = int(RESEND_SECONDS - (now - sends[-1])) + 1
            raise TooSoon(dil.L(f"Az önce bir kod gönderildi. {wait} saniye sonra yeniden isteyebilirsiniz.",
                                f"A code was sent a moment ago. You can ask again in {wait} seconds."))
        if len(sends) >= CODES_PER_EMAIL_DAY:
            raise Refused(dil.L("Bu adrese bugün çok kod gönderildi. Yarın yeniden deneyin.",
                                "Too many codes were sent to this address today. Try again tomorrow."))
        day = time.strftime("%Y-%m-%d", time.gmtime(now))
        sent_today = self._run("SELECT n FROM daily_codes WHERE day = ?", (day,))
        if sent_today and sent_today[0]["n"] >= daily_limit:
            raise Refused(dil.L("Bugünlük yeni hesap sınırına ulaşıldı. Yarın yeniden deneyin.",
                                "Today's limit for new accounts has been reached. Try again tomorrow."))
        code = f"{secrets.randbelow(10 ** 6):06d}"
        self._run("INSERT INTO codes (email, digest, created, expires, attempts, sends) VALUES (?, ?, ?, ?, 0, ?) "
                  "ON CONFLICT(email) DO UPDATE SET digest = excluded.digest, created = excluded.created, "
                  "expires = excluded.expires, attempts = 0, sends = excluded.sends",
                  (email, _digest(email + ":" + code), now, now + CODE_MINUTES * 60, json.dumps(sends + [now])))
        self._run("INSERT INTO daily_codes (day, n) VALUES (?, 1) ON CONFLICT(day) DO UPDATE SET n = n + 1", (day,))
        return code, self.exists(email)

    def refund_send(self, email: str, sent_at: float) -> None:
        """Alıcıya ulaşmayan gönderim adres başına günlük sayımdan düşer (60 sn kuralı da onunla kalkar)."""
        rows = self._run("SELECT sends FROM codes WHERE email = ?", (norm_email(email),))
        if rows:
            sends = [t for t in json.loads(rows[0]["sends"]) if t != sent_at]
            self._run("UPDATE codes SET sends = ? WHERE email = ?", (json.dumps(sends), norm_email(email)))

    def reset_sends(self, email: str) -> bool:
        """Yönetici engeli kaldırınca: adresin bekleyen kodu ve gönderim sayımı silinir."""
        email = norm_email(email)
        found = bool(self._run("SELECT 1 FROM codes WHERE email = ?", (email,)))
        self._run("DELETE FROM codes WHERE email = ?", (email,))
        return found

    def redeem(self, email: str, code: str, password: str, now: float | None = None) -> bool:
        """Kod doğruysa hesap açılır (yoksa) ya da parolası değişir (varsa; oturumları kapanır). Yeni hesapsa True."""
        now = time.time() if now is None else now
        email = norm_email(email)
        if len(password) < MIN_PASSWORD:
            raise Refused(dil.L(f"Parola en az {MIN_PASSWORD} karakter olmalı.", f"The password must be at least {MIN_PASSWORD} characters."))
        rows = self._run("SELECT digest, expires, attempts FROM codes WHERE email = ?", (email,))
        if not rows or rows[0]["expires"] < now or rows[0]["attempts"] >= CODE_ATTEMPTS:
            raise Refused(dil.L("Kodun süresi dolmuş ya da çok yanlış denendi. Yeni kod isteyin.",
                                "The code has expired or was entered wrongly too often. Ask for a new code."))
        code = re.sub(r"\s", "", code)
        if not secrets.compare_digest(rows[0]["digest"], _digest(email + ":" + code)):
            self._run("UPDATE codes SET attempts = attempts + 1 WHERE email = ?", (email,))
            left = CODE_ATTEMPTS - rows[0]["attempts"] - 1
            raise Refused(dil.L(f"Kod yanlış. {left} deneme hakkınız kaldı.", f"Wrong code. {left} attempts left.") if left
                          else dil.L("Kod yanlış. Yeni kod isteyin.", "Wrong code. Ask for a new code."))
        # kod bir kez: aynı anda iki gönderimde ikincisi işlemez
        with self._conn() as c:
            if c.execute("UPDATE codes SET expires = 0, attempts = ? WHERE email = ? AND expires >= ?",
                         (CODE_ATTEMPTS, email, now)).rowcount != 1:
                raise Refused(dil.L("Kodun süresi dolmuş ya da çok yanlış denendi. Yeni kod isteyin.",
                                "The code has expired or was entered wrongly too often. Ask for a new code."))
        new = not self.exists(email)
        if new:
            self._run("INSERT INTO users (email, password, created, last_login) VALUES (?, ?, ?, ?)",
                      (email, hash_password(password), now, now))
        else:
            self._run("UPDATE users SET password = ?, failures = 0, locked_until = 0, last_login = ? WHERE email = ?",
                      (hash_password(password), now, email))
            self.revoke(email)
        return new

    # ------------------------------------------------------------ oturumlar

    def open_session(self, email: str, now: float | None = None, app: bool = False) -> str:
        now = time.time() if now is None else now
        token = secrets.token_urlsafe(32)
        self._run("INSERT INTO sessions (id, email, created, expires, last_seen, app) VALUES (?, ?, ?, ?, ?, ?)",
                  (_digest(token), norm_email(email), now,
                   now + (APP_SESSION_DAYS if app else SESSION_DAYS) * 86400, now, int(app)))
        self._run("DELETE FROM sessions WHERE expires < ?", (now,))
        return token

    def check(self, token: str | None, now: float | None = None) -> str | None:
        if not token:
            return None
        now = time.time() if now is None else now
        rows = self._run("SELECT email, expires, last_seen, app FROM sessions WHERE id = ?", (_digest(token),))
        if not rows or rows[0]["expires"] < now:
            return None
        if now - rows[0]["last_seen"] > 600:
            expires = now + APP_SESSION_DAYS * 86400 if rows[0]["app"] else rows[0]["expires"]
            self._run("UPDATE sessions SET last_seen = ?, expires = ? WHERE id = ?", (now, expires, _digest(token)))
        return rows[0]["email"]

    def close_session(self, token: str | None) -> None:
        if token:
            self._run("DELETE FROM sessions WHERE id = ?", (_digest(token),))

    def revoke(self, email: str) -> int:
        n = len(self._run("SELECT 1 FROM sessions WHERE email = ?", (norm_email(email),)))
        self._run("DELETE FROM sessions WHERE email = ?", (norm_email(email),))
        return n


class IpLimiter:
    """IP başına saatlik kod sınırı; yalnız bellekte (IP yazılmaz). Servis yeniden başlayınca sıfırlanır."""

    def __init__(self, per_hour: int = CODES_PER_IP_HOUR) -> None:
        self.per_hour = per_hour
        self.hits: dict[str, deque] = defaultdict(deque)

    def allow(self, ip: str, now: float | None = None) -> bool:
        now = time.time() if now is None else now
        q = self.hits[ip]
        while q and q[0] < now - 3600:
            q.popleft()
        if len(q) >= self.per_hour:
            return False
        q.append(now)
        if len(self.hits) > 10000:                      # unutulan adresler birikmesin
            for k in [k for k, v in self.hits.items() if not v or v[-1] < now - 3600]:
                del self.hits[k]
        return True


# ---------------------------------------------------------------- S18: Google ile giriş

# Kullanıcının kararı (2026-11-29): e-posta kodu yanında "Google ile devam et". OpenID Connect yetki kodu akışı, PKCE
# ile. Google'dan yalnız `openid email` istenir: ad ve fotoğraf alınmaz, saklanan yine yalnız e-posta adresidir.
# Kimlik belirteci Google'ın belirteç ucundan, sunucudan sunucuya TLS ile alındığı için imzası ayrıca denetlenmez
# (OpenID Connect Core 3.1.3.7); yayıncı, alıcı, süre, nonce ve adresin doğrulanmışlığı denetlenir. Sayfa Google'ın
# betiğini yüklemez: düğme bizim uca giden düz bir bağlantıdır, Google'a okuyucu tıklayınca gidilir.
GOOGLE_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN = "https://oauth2.googleapis.com/token"
GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
GOOGLE_COOKIE = "sohbet_google"
GOOGLE_MINUTES = 10


def _b64url(data: bytes) -> str:
    import base64
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def google_redirect_uri(config: Config) -> str:
    return f"{config.site}{config.prefix}google/donus"


def google_auth_url(config: Config, state: str, verifier: str, nonce: str) -> str:
    from urllib.parse import urlencode
    challenge = _b64url(hashlib.sha256(verifier.encode()).digest())
    return GOOGLE_AUTH + "?" + urlencode({
        "client_id": config.google_id, "redirect_uri": google_redirect_uri(config), "response_type": "code",
        "scope": "openid email", "state": state, "nonce": nonce, "code_challenge": challenge,
        "code_challenge_method": "S256", "prompt": "select_account"})


def google_token(config: Config, code: str, verifier: str) -> dict:
    """Yetki kodunu belirteçle değiştirir; Google'ın cevabı (JSON). Hata `Refused`."""
    from urllib.error import HTTPError, URLError
    from urllib.parse import urlencode
    data = urlencode({"code": code, "client_id": config.google_id, "client_secret": config.google_secret,
                      "redirect_uri": google_redirect_uri(config), "grant_type": "authorization_code",
                      "code_verifier": verifier}).encode()
    req = urllib.request.Request(GOOGLE_TOKEN, data=data, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except (HTTPError, URLError, TimeoutError, ValueError) as e:
        import logging
        logging.warning("sohbet: Google belirteci alınamadı: %s", e)
        raise Refused(dil.L("Google ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Google could not be completed. Try again.")) from None


def google_email(config: Config, token: dict, nonce: str, now: float | None = None) -> str:
    """Kimlik belirtecindeki doğrulanmış e-posta; tutmayan her şey `Refused`."""
    import base64
    now = time.time() if now is None else now
    try:
        part = token["id_token"].split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except (KeyError, IndexError, ValueError, TypeError):
        raise Refused(dil.L("Google ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Google could not be completed. Try again.")) from None
    aud = claims.get("aud")
    ok = (claims.get("iss") in GOOGLE_ISSUERS and (aud == config.google_id or
                                                   (isinstance(aud, list) and config.google_id in aud))
          and float(claims.get("exp", 0)) > now and claims.get("nonce") == nonce)
    if not ok:
        raise Refused(dil.L("Google ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Google could not be completed. Try again."))
    email = norm_email(str(claims.get("email", "")))
    if not EMAIL.match(email) or claims.get("email_verified") not in (True, "true"):
        raise Refused(dil.L("Google hesabınızın e-posta adresi doğrulanmamış. E-posta koduyla hesap açabilirsiniz.",
                            "Your Google account's e-mail address is not verified. You can open an account with an e-mail code."))
    return email


GOOGLE_CERTS = "https://www.googleapis.com/oauth2/v3/certs"


@functools.lru_cache(maxsize=1)
def _google_keys():
    import jwt
    return jwt.PyJWKClient(GOOGLE_CERTS, cache_keys=True, lifespan=3600, timeout=15)


def google_app_email(config: Config, id_token: str, nonce: str, keys=None) -> str:
    """S30.1: telefon uygulamasının getirdiği kimlik belirtecindeki doğrulanmış e-posta. `google_email`'den farkı:
    belirteç Google'dan değil istemciden geldiği için **imzası Google'ın açık anahtarlarıyla denetlenir**; bu denetim
    olmadan herkes başkasının adresiyle belirteç yazıp hesabına girerdi. Tutmayan her şey `Refused`."""
    import jwt
    try:
        key = (keys or _google_keys()).get_signing_key_from_jwt(id_token).key
        claims = jwt.decode(id_token, key, algorithms=["RS256"],
                            audience=[x for x in (config.google_id, config.google_ios_id) if x],   # S31.3: iPhone'un istemcisi
                            options={"require": ["exp", "iss", "aud", "nonce"]}, leeway=30)
    except (jwt.PyJWTError, ValueError, TypeError) as e:
        import logging
        logging.warning("sohbet: uygulamanın Google belirteci tutmadı: %s", type(e).__name__)
        raise Refused(dil.L("Google ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Google could not be completed. Try again.")) from None
    if claims.get("iss") not in GOOGLE_ISSUERS or not secrets.compare_digest(str(claims.get("nonce")), nonce):
        raise Refused(dil.L("Google ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Google could not be completed. Try again."))
    email = norm_email(str(claims.get("email", "")))
    if not EMAIL.match(email) or claims.get("email_verified") not in (True, "true"):
        raise Refused(dil.L("Google hesabınızın e-posta adresi doğrulanmamış. E-posta koduyla hesap açabilirsiniz.",
                            "Your Google account's e-mail address is not verified. You can open an account with an e-mail code."))
    return email


# ---------------------------------------------------------------- Apple ile giriş (S31.3, iPhone uygulaması)
# App Store kuralı 4.8: Google girişi olan uygulama denk bir seçenek de sunar. Belirteç uygulamadan gelir, imzası Apple'ın
# açık anahtarlarıyla denetlenir. Yanındaki tek kullanımlık kod bir iptal belirtecine çevrilir (`apple.refresh`): hesap
# silinince Apple'ın verdiği izin de geri alınır (Apple'ın hesap silme şartı). "E-postamı gizle" diyenin adresi Apple'ın
# yönlendirme adresidir (…@privaterelay.appleid.com).

APPLE = "https://appleid.apple.com"


@functools.lru_cache(maxsize=1)
def _apple_keys():
    import jwt
    return jwt.PyJWKClient(f"{APPLE}/auth/keys", cache_keys=True, lifespan=3600, timeout=15)


def apple_person(config: Config, identity_token: str, nonce: str, keys=None) -> tuple[str, str | None]:
    """Belirteçteki kişi (`sub`) ve varsa doğrulanmış e-postası. Tutmayan her şey `Refused`."""
    import jwt
    refused = Refused(dil.L("Apple ile giriş tamamlanamadı. Yeniden deneyin.", "Signing in with Apple could not be completed. Try again."))
    try:
        key = (keys or _apple_keys()).get_signing_key_from_jwt(identity_token).key
        claims = jwt.decode(identity_token, key, algorithms=["RS256"], audience=config.apple_id, issuer=APPLE,
                            options={"require": ["exp", "iss", "aud", "sub", "nonce"]}, leeway=30)
    except (jwt.PyJWTError, ValueError, TypeError) as e:
        import logging
        logging.warning("sohbet: Apple belirteci tutmadı: %s", type(e).__name__)
        raise refused from None
    if not secrets.compare_digest(str(claims["nonce"]).encode(), nonce.encode()):
        raise refused
    email = norm_email(str(claims.get("email") or ""))
    return str(claims["sub"]), email if EMAIL.match(email) and claims.get("email_verified") in (True, "true") else None


def _apple_post(config: Config, path: str, fields: dict) -> dict:
    import jwt
    now = int(time.time())
    secret = jwt.encode({"iss": config.apple_team, "iat": now, "exp": now + 300, "aud": APPLE, "sub": config.apple_id},
                        config.apple_key, algorithm="ES256", headers={"kid": config.apple_key_id})
    data = urlencode({"client_id": config.apple_id, "client_secret": secret, **fields}).encode()
    with urllib.request.urlopen(urllib.request.Request(f"{APPLE}/auth/{path}", data=data), timeout=15) as r:
        body = r.read()
    return json.loads(body) if body.strip() else {}


def apple_refresh(config: Config, code: str) -> str | None:
    """Tek kullanımlık kodun iptal belirteci. Alınamazsa giriş yine olur, belirteç sonraki girişte alınır."""
    try:
        return _apple_post(config, "token", {"code": code, "grant_type": "authorization_code"}).get("refresh_token")
    except Exception as e:
        import logging
        logging.warning("sohbet: Apple'ın iptal belirteci alınamadı: %s", type(e).__name__)
        return None


def close_account(store: "Store", config: Config, email: str) -> None:
    """Hesabı siler, Apple ile girilmişse Apple'daki izni de geri alır. Apple cevap vermezse hesap yine silinir."""
    tokens = store.apple_tokens(email)
    store.remove_user(email)
    for token in tokens if config.apple else ():
        try:
            _apple_post(config, "revoke", {"token": token, "token_type_hint": "refresh_token"})
        except Exception as e:
            import logging
            logging.warning("sohbet: Apple'daki izin geri alınamadı: %s", type(e).__name__)


# ---------------------------------------------------------------- e-posta

def code_message(config: Config, code: str, existing: bool) -> tuple[str, str]:
    """(konu, düz metin)."""
    if dil.en():        # S13.20: okuyucunun sayfasının dilinde
        purpose = (f"to reset the password of your {config.name} account" if existing
                   else f"to open an account on the {config.name} chat")
        subject = f"Your {config.name} verification code: {code}"
        text = (f"Hello,\n\nYour verification code {purpose}:\n\n    {code}\n\n"
                f"The code is valid for {CODE_MINUTES} minutes. If you did not make this request, ignore this e-mail; "
                f"nothing changes in your account.\n\n{config.name}\n")
        return subject, text
    if existing:
        purpose = f"{config.name} hesabınızın parolasını yenilemek için"
    else:
        purpose = f"{config.name} sohbet sayfasında hesap açmak için"
    subject = f"{config.name} doğrulama kodunuz: {code}"
    # S13.15.4: bağlantı yok. Okuyucu kodu açık sayfaya yazar; yeni alan adına bağlantı Proton'un süzgecine takıldı
    # (2026-11-27: aynı ileti bağlantıyla reddedildi, bağlantısız geçti), bağlantısız kod e-postası oltalamaya da kapalı.
    text = (f"Merhaba,\n\n{purpose} doğrulama kodunuz:\n\n    {code}\n\n"
            f"Kod {CODE_MINUTES} dakika geçerlidir. Bu isteği siz yapmadıysanız bu e-postayı yok sayın, "
            f"hesabınızda bir şey değişmez.\n\n{config.name}\n")
    return subject, text


@dataclass
class LogMailer:
    """Geliştirme: e-postayı dosyaya yazar (gönderilmez)."""
    path: Path = INTERIM_DIR / "sohbet" / "eposta.log"
    sent: list = field(default_factory=list)

    def send(self, to: str, subject: str, text: str, html: str | None = None) -> str:
        self.sent.append((to, subject, text))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"--- {time.strftime('%F %T')} → {to}\n{subject}\n\n{text}\n")
        return f"log-{len(self.sent)}"

    def status(self, ident: str) -> dict:
        return {"state": "sent", "seconds": 0}


@dataclass
class ScalewayMailer:
    """Scaleway Transactional Email (AB, fr-par). Belge: Transactional Email API v1alpha1, `POST …/emails`."""
    secret: str
    project: str
    sender: str
    name: str
    reply_to: str = ""
    region: str = "fr-par"

    def send(self, to: str, subject: str, text: str, html: str | None = None) -> None:
        body = {"from": {"email": self.sender, "name": self.name}, "to": [{"email": to}], "subject": subject,
                "text": text, "project_id": self.project}
        if html:                    # S29: kullanım raporu tablolu gider (metin yedektir)
            body["html"] = html
        if self.reply_to:           # gönderen noreply: okuyucunun cevabı destek adresine gitsin
            body["additional_headers"] = [{"key": "Reply-To", "value": self.reply_to}]
        req = urllib.request.Request(
            f"https://api.scaleway.com/transactional-email/v1alpha1/regions/{self.region}/emails",
            data=json.dumps(body).encode(), method="POST",
            headers={"X-Auth-Token": self.secret, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            sent = json.loads(r.read() or b"{}")
        return ((sent.get("emails") or [{}])[0]).get("id", "")

    def _get(self, path: str) -> dict:
        req = urllib.request.Request(f"https://api.scaleway.com/transactional-email/v1alpha1/regions/{self.region}/{path}",
                                     headers={"X-Auth-Token": self.secret})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())

    def status(self, ident: str) -> dict:
        """S13.23.1: iletinin akıbeti (`delivery`): sent, failed ya da waiting; teslimin süresi ve sebebi."""
        return delivery(self._get(f"emails/{ident}"))

    def recent(self, count: int = 30) -> list[dict]:
        return self._get(f"emails?project_id={self.project}&page_size={count}&order_by=created_at_desc")["emails"]

    def blocklists(self) -> list[dict]:
        """Bütün alan adlarındaki engeller (Scaleway'in kendiliğinden koyduğu ve elle konan)."""
        out = []
        for d in self._get(f"domains?project_id={self.project}&page_size=100")["domains"]:
            out += self._get(f"blocklists?domain_id={d['id']}&page_size=100").get("blocklists", [])
        return out

    def unblock(self, ident: str) -> None:
        req = urllib.request.Request(
            f"https://api.scaleway.com/transactional-email/v1alpha1/regions/{self.region}/blocklists/{ident}",
            method="DELETE", headers={"X-Auth-Token": self.secret})
        urllib.request.urlopen(req, timeout=10).close()


def _ts(value: str) -> float:
    from datetime import datetime
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def delivery(email: dict) -> dict:
    """S13.23.1: Scaleway'in ileti kaydından okuyucuya gösterilecek akıbet. `seconds`: Scaleway'e verilişten alıcı
    sunucunun kabulüne (ya da reddine) kadar. Alıcının iletiyi kutuda geç göstermesi buraya girmez."""
    state = email.get("status")
    out = {"state": {"sent": "sent", "failed": "failed", "canceled": "failed"}.get(state, "waiting")}
    if out["state"] != "waiting" and email.get("created_at") and email.get("updated_at"):
        out["seconds"] = max(0, round(_ts(email["updated_at"]) - _ts(email["created_at"])))
    if out["state"] == "failed":
        last = (email.get("last_tries") or [{}])[-1]
        text = f"{last.get('code', '')} {last.get('message', '')}".lower()
        flags = set(email.get("flags") or ())
        if "mailbox_full" in flags or any(w in text for w in ("storage", "full", "quota", "4.2.2", "5.2.2")):
            out["reason"] = dil.L("gelen kutunuz dolu", "your inbox is full")
        elif "mailbox_not_found" in flags or any(w in text for w in ("does not exist", "no such", "unknown user",
                                                                       "5.1.1", "user unknown", "not found")):
            out["reason"] = dil.L("bu adreste bir e-posta kutusu bulunamadı", "no mailbox was found at this address")
        else:
            out["reason"] = dil.L("alıcının e-posta sunucusu iletiyi kabul etmedi", "the recipient's mail server did not accept the message")
        if "blocklisted" in flags:          # Scaleway önceki bir retten sonra adrese göndermeyi durdurmuş
            out["blocked"] = True
            if out["reason"] in ("gelen kutunuz dolu", "your inbox is full"):
                out["reason"] = dil.L("gelen kutunuz daha önce dolu olduğu için bu adrese gönderim bir süre durduruldu", "sending to this address was paused for a while because your inbox was full earlier")
    return out


def mailer_from_env(config: Config, dev: bool):
    secret, project = os.environ.get("SCW_SECRET_KEY"), os.environ.get("SCW_PROJECT_ID")
    if secret and project and not dev:
        return ScalewayMailer(secret, project, config.sender, config.name, config.support)
    if dev:
        return LogMailer()
    raise SystemExit("SCW_SECRET_KEY ve SCW_PROJECT_ID yok: e-posta gönderilemez (geliştirmede --dev)")


# ---------------------------------------------------------------- web

# S13.3: hesap sayfaları. Kayıt ve giriş tanıtımlıdır (solda platformun tanıtımı, arka planda yavaş kayan sekiz köşeli
# yıldız deseni; telefonda üstte), öbürleri (kod, hesabı silme) yalnız formdur. Desen satır içi SVG'dir: dışarıya istek yok.
# S13.15.6 (kullanıcının kararı, 2026-11-27): sohbet arama motorlarına açıldı. Tanıtımlı sayfalar (girişsiz açılış,
# kayıt, giriş) dizine açıktır, kanonik adresleri köktür ve yapılandırılmış veri taşır (`seo`); öbürleri (kod, hesabı
# silme, çevrimdışı) `noindex`.
# S13.23.1: kod sayfası e-postanın akıbetini sorar (`kayit/eposta?t=…`); betik yoksa sayfa yine çalışır.
CODE_JS = """(() => {
  const box = document.getElementById("eposta-durum");
  if (!box || !box.dataset.t) return;
  const url = box.dataset.url + "?t=" + encodeURIComponent(box.dataset.t);
  const say = (text, cls) => { box.textContent = text; box.className = "small " + (cls || ""); box.hidden = false; };
  say("⟦E-posta gönderiliyor…|Sending the e-mail…⟧");
  let tries = 0;
  const ask = async () => {
    tries += 1;
    let s = null;
    try { const r = await fetch(url, { credentials: "same-origin" }); if (r.ok) s = await r.json(); } catch (e) {}
    if (s && s.state === "sent") {
      const n = s.seconds;
      say("⟦✓ Kod, adresinizin e-posta sunucusuna ulaştı|✓ The code reached your address’s mail server⟧" + (n > 1 ? " ⟦(|(in ⟧" + n + "⟦ saniyede)| seconds)⟧" : "") + ⟦". Gelen "
        + "kutunuzda birkaç dakika içinde görünmezse aşağıdaki klasörlere bakın."|". If it does not "
        + "appear in your inbox within a few minutes, check the folders below."⟧, "ok");
    } else if (s && s.state === "failed") {
      say("⟦✗ E-posta bu adrese ulaştırılamadı: |✗ The e-mail could not be delivered to this address: ⟧" + s.reason + ". " + (s.help || ⟦"Adresi denetleyin ya da başka bir "
        + "adresle yeniden deneyin."|"Check the address or try again "
        + "with another address."⟧), "err");
    } else if (s && s.state === "gone") {
      box.hidden = true;
    } else if (tries < 40) {
      if (tries === 10) say("⟦E-posta hâlâ gönderim sırasında, biraz daha bekleyin.|The e-mail is still being sent, please wait a little longer.⟧");
      setTimeout(ask, tries < 10 ? 2000 : 5000);
    } else {
      say("⟦E-postanın durumu öğrenilemedi. Birkaç dakika içinde gelmezse \u201cYeni kod gönder\u201de basın.|The status of the e-mail could not be found. If it does not arrive within a few minutes, press \u201cSend a new code\u201d.⟧");
    }
  };
  setTimeout(ask, 1500);
})();
"""

SHELL = """<!doctype html>⟦<html lang="tr">|<html lang="en">⟧<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{robots}
<meta name="referrer" content="no-referrer"><title>{title}</title>{head}{tasarim}{seo}<style>{style}</style></head>
<body class="{kind}"><div class="sayfa">
{hero}<main><div class="kart">
{body}
</div>
<p class="alt-not"><a href="{home}/">{home_host}</a> · ⟦<a href="{p}hakkinda">Hakkında</a> · <a href="{p}gizlilik">Gizlilik</a> · <a href="{p}sartlar">Kullanım şartları</a>|<a href="{p}en/about">About</a> · <a href="{p}en/privacy">Privacy</a> · <a href="{p}en/terms">Terms of use</a>⟧</p>
</main></div></body></html>"""

_STAR = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'%3E"
         "%3Cg fill='none' stroke='white' stroke-width='1'%3E%3Crect x='18' y='18' width='28' height='28'/%3E"
         "%3Crect x='18' y='18' width='28' height='28' transform='rotate(45 32 32)'/%3E"
         "%3Ccircle cx='32' cy='32' r='5'/%3E%3Cpath d='M0 32h8M56 32h8M32 0v8M32 56v8'/%3E%3C/g%3E%3C/svg%3E")

# S28.4: renkler ve yazı tipleri ortak tasarımdan (static/tasarim/ayinedar.css, `tasarim_link`); tanıtım her iki temada
# koyu zeytin zemin, vurgusu koyu temanın birincil rengi.
SHELL_STYLE = """
:root { --bg: var(--ay-bg); --fg: var(--ay-text); --muted: var(--ay-muted); --line: var(--ay-line); --card: var(--ay-card);
  --accent: var(--ay-primary); --bad: var(--ay-bad); --hero: #2d3320; --hero2: #161812; --gold: #b8c58a;
  --serif: var(--ay-font-metin); }
@media (prefers-color-scheme: dark) { :root { --hero: #242a19; --hero2: #10120c; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.6 var(--ay-font-arayuz); }
a { color: inherit; }
.sayfa { min-height: 100dvh; display: flex; }
main { flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 32px 18px; }
.kart { width: 100%; max-width: 400px; }
h1 { font-size: 1.4rem; margin: 0 0 6px; } p { color: var(--muted); font-size: .92rem; }
form { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 18px; margin: 14px 0; }
label { display: block; font-size: .88rem; margin: 0 0 12px; }
input { display: block; width: 100%; margin-top: 4px; padding: 10px 12px; font: inherit; border: 1px solid var(--line);
  border-radius: 8px; background: var(--bg); color: var(--fg); }
input:focus { outline: 2px solid var(--accent); outline-offset: -1px; }
input.code { font-size: 1.4rem; letter-spacing: .3em; text-align: center; }
button { width: 100%; padding: 10px; font: inherit; font-weight: 600; border: 0; border-radius: 8px; background: var(--accent);
  color: var(--ay-on-primary); cursor: pointer; }
button:hover { filter: brightness(1.08); }
button.link { background: none; color: var(--fg); text-decoration: underline; padding: 0; width: auto; font-weight: 400; }
form.yalin { border: 0; padding: 0; background: none; }
.err { color: var(--bad); } .ok { color: var(--accent); }
input[readonly] { color: var(--muted); } .small { font-size: .82rem; }
.gecis { text-align: center; font-size: .95rem; color: var(--fg); }
.gecis a { color: var(--accent); font-weight: 600; }
.alt-not { font-size: .8rem; text-align: center; margin-top: 18px; }
a.google { display: flex; align-items: center; justify-content: center; gap: 10px; margin: 14px 0 0; padding: 10px;
  border: 1px solid #747775; border-radius: 8px; background: #fff; color: #1f1f1f; font-weight: 600; text-decoration: none; }
a.google:hover { background: #f2f2f2; }
.uyari { margin: 14px 0 0; padding: 8px 12px; border-radius: 8px; background: var(--ay-warn-bg); color: var(--ay-warn); font-size: .86rem; line-height: 1.45; }
.ya-da { display: flex; align-items: center; gap: 10px; margin: 14px 0 0; font-size: .82rem; }
.ya-da::before, .ya-da::after { content: ""; flex: 1; border-top: 1px solid var(--line); }

/* tanıtım */
.tanitim { position: relative; overflow: hidden; flex: 0 0 52%; color: #eeeee8; padding: 56px 56px 40px;
  display: flex; flex-direction: column; justify-content: center;
  background: radial-gradient(120% 90% at 15% 10%, #4b5a2a 0%, var(--hero) 45%, var(--hero2) 100%); }
.tanitim::before { content: ""; position: absolute; inset: -64px; background-image: url("STAR"); background-size: 64px 64px;
  opacity: .07; animation: kay 90s linear infinite; pointer-events: none; }
.tanitim::after { content: ""; position: absolute; width: 520px; height: 520px; right: -180px; bottom: -220px; border-radius: 50%;
  background: radial-gradient(circle, rgba(184, 197, 138, .18), transparent 65%); pointer-events: none; }
@keyframes kay { to { transform: translate(64px, 64px); } }
@media (prefers-reduced-motion: reduce) { .tanitim::before { animation: none; } }
.tanitim > * { position: relative; z-index: 1; max-width: 560px; }
.ust-yazi { font-size: .8rem; letter-spacing: .12em; text-transform: uppercase; color: var(--gold); margin: 0 0 18px;
  font-weight: 600; }
.ust-yazi .ad { font-family: var(--ay-font-ad); font-weight: 400; font-size: 1.4rem; letter-spacing: .01em;
  text-transform: none; vertical-align: -1px; }
.tanitim h2 { font-family: var(--serif); font-weight: 600; font-size: clamp(1.9rem, 3.2vw, 2.7rem); line-height: 1.18;
  margin: 0 0 16px; color: #f9f8f4; }
.tanitim .giris-yazi { color: #d8d8cf; font-size: 1.05rem; line-height: 1.65; margin: 0 0 28px; }
.ozellikler { list-style: none; padding: 0; margin: 0 0 30px; display: grid; gap: 16px; }
.ozellikler li { display: flex; gap: 14px; align-items: flex-start; }
.ozellikler svg { flex: none; width: 34px; height: 34px; padding: 7px; border-radius: 9px; background: rgba(255, 255, 255, .08);
  stroke: var(--gold); fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.ozellikler strong { display: block; color: #f9f8f4; font-size: .98rem; }
.ozellikler span { color: #c4c4b8; font-size: .9rem; }
.ornek { background: rgba(255, 255, 255, .06); border: 1px solid rgba(255, 255, 255, .12); border-radius: 14px;
  padding: 16px 18px; backdrop-filter: blur(2px); }
.ornek .soru { display: inline-block; background: rgba(255, 255, 255, .12); border-radius: 10px 10px 2px 10px;
  padding: 5px 12px; font-size: .9rem; color: #f9f8f4; margin: 0 0 10px; }
.ornek blockquote { margin: 0; padding: 4px 0 4px 14px; border-left: 3px solid var(--gold); font-family: var(--serif);
  font-size: 1.1rem; color: #f9f8f4; }
.ornek sup { color: var(--gold); font-family: var(--ay-font-arayuz); font-size: .7em; margin-left: 3px; }
.ornek .kaynak { margin: 10px 0 0; font-size: .8rem; color: #b0b0a4; }
.ornek blockquote[dir="rtl"] { border-left: 0; border-right: 3px solid var(--gold); padding: 4px 14px 4px 0;
  font-family: var(--ay-font-arapca); font-size: 1.3rem; line-height: 1.9; text-align: right; }
.ornek .tercume { margin: 8px 0 0; font-size: .88rem; color: #d8d8cf; }
.ornek .etiket { float: right; font-size: .7rem; letter-spacing: .08em; text-transform: uppercase; color: #a3a397; }
.uyari-not { font-size: .8rem; color: #a3a397; margin: 22px 0 0; }
.uyari-not a { color: var(--gold); }
@media (max-width: 899.98px) {
  .sayfa { flex-direction: column; }
  .tanitim { flex: none; padding: 36px 22px 30px; }
  .tanitim h2 { font-size: 1.75rem; }
  .ozellikler { gap: 12px; margin-bottom: 0; }
  .ornek, .uyari-not { display: none; }
  main { justify-content: flex-start; padding-top: 24px; }
}
@media (max-width: 599.98px) {      /* telefonda form ilk ekranda görünsün: özellikler gizli, tanıtım kısa */
  .tanitim { padding: 28px 20px 24px; }
  .ust-yazi { margin-bottom: 10px; }
  .tanitim h2 { font-size: 1.5rem; margin-bottom: 10px; }
  .tanitim .giris-yazi { font-size: .95rem; margin: 0; }
  .ozellikler { display: none; }
}
""".replace("STAR", _STAR)

_ICONS = {
    "kaynak": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/>'
              '<path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/><path d="M9 8h7M9 12h5"/></svg>',
    "kulliyat": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h4v16H4zM10 4h4v16h-4z"/><path d="m16 5 3.8-1 3 15.5-3.8 1z"/></svg>',
    "dil": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 21l1.9-5.4A8 8 0 1 1 21 12z"/>'
           '<path d="M9 10h6M9 14h4"/></svg>',
}

HERO = """<aside class="tanitim" ⟦aria-label="Tanıtım"|aria-label="Introduction"⟧>
<p class="ust-yazi"><span class="ad">{name}⟦</span> · Sohbet</p>|</span> · Chat</p>⟧
⟦<h2>Risale-i Nur'a sorun,<br>cevabı kaynağıyla okuyun.</h2>|<h2>Ask the Risale-i Nur,<br>read the answer with its source.</h2>⟧
⟦<p class="giris-yazi">Sorularınızı Bediüzzaman Said Nursî'nin eserlerinden, isterseniz klasik tefsirlerden, hadis
kitaplarından ve klasik eserlerden cevaplayan bir yapay zekâ. Dayandığı her söz eserlerden alıntıdır, alıntılar eserlerin
metniyle denetlenir, yeri ve kaynağıyla gösterilir.</p>|<p class="giris-yazi">An AI that answers your questions from the works of Bediüzzaman Said Nursî and, if you wish, from
classical tafsirs, hadith collections and classical works. Every statement it relies on is quoted from the works; the
quotations are checked against the text and shown with their place and source.</p>⟧
<ul class="ozellikler">
<li>{i_kaynak}<div>⟦<strong>Her alıntı kaynağıyla</strong><span>Alıntıya dokunun, metni eserdeki yerinde, öncesi ve
sonrasıyla okuyun.</span>|<strong>Every quotation with its source</strong><span>Tap a quotation to read the text in its place in the work, with
what comes before and after.</span>⟧</div></li>
<li>{i_kulliyat}<div>⟦<strong>Bütün külliyat, isterseniz daha fazlası</strong><span>Sözler'den Lâhikalara, Arapça eserlerden
Hizblere, âyetler, hadisler ve eski kelimelerin lügat anlamı. Klasik tefsirleri, hadis kitaplarını ve klasik eserleri de
açabilirsiniz.</span>|<strong>The whole collection, and more if you wish</strong><span>From the Words to the Letters, from the Arabic works
to the Hizbs, verses, hadiths and the dictionary meaning of old words. You can also turn on classical tafsirs, hadith
collections and classical works.</span>⟧</div></li>
<li>{i_dil}<div>⟦<strong>Bugünün diliyle sorun</strong><span>Metindeki kelimeyi bilmeseniz de anlamca arar, konunun geçtiği
yerleri bulur.</span>|<strong>Ask in your own words</strong><span>It searches by meaning, so it finds where a topic is treated even if you do
not know the word the text uses.</span>⟧</div></li>
</ul>
<div class="ornek">⟦<span class="etiket">Örnek</span>|<span class="etiket">Example</span>⟧
⟦<p class="soru">Ümitsizliğe düşen birine ne söylenir?</p>|<p class="soru">What can be said to someone who has fallen into despair?</p>⟧
<blockquote>Karanlıklı ye'simi, nurlu bir ricâya çevirdi.<sup>[1]</sup></blockquote>
⟦<p class="kaynak">[1] Lem|<p class="tercume">AI translation: "It turned my dark despair into a luminous hope."</p>
<p class="kaynak">[1] Lem⟧'alar › Yirmialtıncı Lem'a › Üçüncü Ricâ ⟦· Kaynak: e-Risale|· Source: e-Risale⟧</p>
</div>
<p class="uyari-not">⟦Cevaplar yapay zekânındır, tefsir ve fetva değildir, müellife mal edilmez. Ücretsizdir.
<a href="{p}hakkinda">Nasıl çalışır, sınırları neler?</a>|The answers are written by AI. They are not a tafsir or a fatwa and are not to be attributed to the author. Free of charge.
<a href="{p}en/about">How does it work, and what are its limits?</a>⟧</p>
</aside>
"""
# S14.5 (kullanıcının onayı, 2026-11-28): genel sayfanın girişi (`SOHBET_GENEL`); örnek, sohbetin "Kişi imanını nasıl
# arttırır?" sorusuna verdiği gerçek cevaptan (data/interim/sohbet/ornek-genel/iman-22.json) hadis alıntısı
HERO_GENERAL = """<aside class="tanitim" ⟦aria-label="Tanıtım"|aria-label="Introduction"⟧>
<p class="ust-yazi"><span class="ad">{name}⟦</span> · Sohbet</p>|</span> · Chat</p>⟧
⟦<h2>İslâm ilimlerinin kaynaklarına sorun,<br>cevabı kaynağıyla okuyun.</h2>|<h2>Ask the sources of the Islamic sciences,<br>read the answer with its source.</h2>⟧
⟦<p class="giris-yazi">Sorularınızı Kur'ân-ı Kerîm'den, hadis kitaplarından, klasik tefsirlerden, Risale-i Nur'dan ve
klasik eserlerden cevaplayan bir yapay zekâ. Dayandığı her söz eserlerden alıntıdır, alıntılar eserlerin metniyle
denetlenir, yeri ve kaynağıyla gösterilir.</p>|<p class="giris-yazi">An AI that answers your questions from the Qur'an, hadith collections, classical tafsirs, the
Risale-i Nur and classical works. Every statement it relies on is quoted from the works; the quotations are checked
against the text and shown with their place and source.</p>⟧
<ul class="ozellikler">
<li>{i_kaynak}<div>⟦<strong>Her alıntı kaynağıyla</strong><span>Alıntıya dokunun, metni eserdeki yerinde, öncesi ve
sonrasıyla okuyun.</span>|<strong>Every quotation with its source</strong><span>Tap a quotation to read the text in its place in the work, with
what comes before and after.</span>⟧</div></li>
<li>{i_kulliyat}<div>⟦<strong>Kur'ân ve Sünnet etrafında</strong><span>Önce âyet ve hadis, sonra onları açıklayan
tefsirler, Risale-i Nur ve klasik eserler, eski kelimelerin lügat anlamı. Dilerseniz cevabı yalnız Risale-i Nur'dan
alırsınız.</span>|<strong>Centred on the Qur'an and the Sunna</strong><span>First the verse and the hadith, then the tafsirs, the
Risale-i Nur and the classical works that explain them, and the dictionary meaning of old words. If you wish, the answer
comes from the Risale-i Nur alone.</span>⟧</div></li>
<li>{i_dil}<div>⟦<strong>Bugünün diliyle sorun</strong><span>Metindeki kelimeyi bilmeseniz de anlamca arar, konunun geçtiği
yerleri bulur.</span>|<strong>Ask in your own words</strong><span>It searches by meaning, so it finds where a topic is treated even if you do
not know the word the text uses.</span>⟧</div></li>
</ul>
<div class="ornek">⟦<span class="etiket">Örnek</span>|<span class="etiket">Example</span>⟧
⟦<p class="soru">Kişi imanını nasıl arttırır?</p>|<p class="soru">How can one increase one’s faith?</p>⟧
<blockquote dir="rtl" lang="ar">جددوا إيمانكم … أكثروا من قول لا إله إلا الله<sup>[1]</sup></blockquote>
<p class="tercume">⟦Yapay zekâ tercümesi: "İmanınızı yenileyin." … "Lâ ilâhe illallah sözünü çok söyleyin."|AI translation: "Renew your faith." … "Say lā ilāha illā Allāh often."⟧</p>
<p class="kaynak">[1] Mecmaü'z-Zevâid (Nûreddîn el-Heysemî), no. 159 ⟦· Kaynak: OpenITI|· Source: OpenITI⟧</p>
</div>
<p class="uyari-not">⟦Cevaplar yapay zekânındır, tefsir ve fetva değildir, müellife mal edilmez. Ücretsizdir.
<a href="{p}hakkinda">Nasıl çalışır, sınırları neler?</a>|The answers are written by AI. They are not a tafsir or a fatwa and are not to be attributed to the author. Free of charge.
<a href="{p}en/about">How does it work, and what are its limits?</a>⟧</p>
</aside>
"""


# S12.6: sohbet sayfasının kendi gizlilik politikası ve kullanım şartları (kullanıcının kararı, 2026-11-25: sitenin
# ana sayfaları eklentilerin dizin başvurularında gösterildi, onlara dokunulmaz; sohbet kendi alan adına taşınınca
# sayfaları da onunla gider). Metinler `sohbet_assets/`'te; tarih yayında değişir.
POLICY_DATE = ("30 Aralık 2026", "30 December 2026")
DOCS = {   # yol: (dosya, dil, başlık, öbür dildeki yol)
    "gizlilik": ("gizlilik.html", "tr", "Gizlilik", "en/privacy"),
    "sartlar": ("sartlar.html", "tr", "Kullanım şartları", "en/terms"),
    "en/privacy": ("en-privacy.html", "en", "Privacy", "gizlilik"),
    "en/terms": ("en-terms.html", "en", "Terms of use", "sartlar"),
    "hakkinda": ("hakkinda.html", "tr", "Hakkında", "en/about"),    # S13.15.4 (4)
    "en/about": ("en-about.html", "en", "About", "hakkinda"),        # S13.20
}
DOC_SHELL = """<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
<title>{title} · {name}</title>{head}{tasarim}<style>
:root {{ --bg: var(--ay-bg); --fg: var(--ay-text); --muted: var(--ay-muted); --line: var(--ay-line); --accent: var(--ay-primary); }}
body {{ margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.65 var(--ay-font-arayuz); }}
main {{ max-width: 720px; margin: 0 auto; padding: 24px 18px 48px; }}
nav {{ display: flex; justify-content: space-between; gap: 12px; font-size: .9rem; margin-bottom: 18px; }}
h1 {{ font-size: 1.5rem; margin: 0 0 4px; }} h2 {{ font-size: 1.08rem; margin: 1.6em 0 .3em; }}
.lead {{ color: var(--muted); margin-top: 0; }} a {{ color: var(--accent); }} li {{ margin: .3em 0; }}
blockquote {{ margin: 1em 0; padding: 2px 0 2px 16px; border-left: 3px solid var(--accent); color: var(--fg); }}
footer {{ margin-top: 40px; border-top: 1px solid var(--line); padding-top: 12px; font-size: .85rem; color: var(--muted); }}
footer a {{ color: inherit; }}
</style></head><body><main>
<nav><a href="{p}{chat_path}">{back}</a>{other_link}</nav>
{body}
<footer>{name} · <a href="{p}{chat_path}">{chat}</a> · <a href="{p}{about_path}">{about}</a> · <a href="{p}{privacy}">{privacy_label}</a> · <a href="{p}{terms}">{terms_label}</a> ·
<a href="https://www.instagram.com/ayinedar.ai/" rel="noopener">Instagram</a> · <a href="mailto:{support}">{support}</a></footer>
</main></body></html>"""


# S13.15.4 (3): PWA. Ana ekrana eklenen uygulama; servis çalışanı yalnız sayfa açılışlarına karışır, bağlantı yoksa
# "çevrimdışısınız" sayfasını gösterir. Soru, cevap, metin ve API önbelleğe alınmaz (eski bir cevap güncel görünmesin).
# S28.5: tarayıcı çubuğu sayfanın zemini (açık ve koyu); telefona eklenen uygulamanın rengi açık zemin
THEME = "#f9f8f4"
# S28.5: simgeler ve paylaşım resmi bir yıl önbellekte kalır (`sohbet.asset`): adresleri içeriklerinin özetini taşır,
# resim değişince adres de değişir.
IMAGES = ("favicon.ico", "icon-kucuk.svg", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png",
          "paylasim.jpg", "paylasim-en.jpg")


def card_image() -> str:
    """Paylaşım kartı sayfanın dilinde (S13.20: İngilizcesi `paylasim-en.jpg`, `scripts/paylasim-ayinedar.py sohbet-en`)."""
    return dil.L("paylasim.jpg", "paylasim-en.jpg")


@functools.cache
def image_version() -> str:
    h = hashlib.sha256()
    for name in IMAGES:
        h.update((ASSETS / name).read_bytes())
    return h.hexdigest()[:10]


THEME_META = ('<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f9f8f4">'
              '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#141411">')
SW_VERSION = "1"


def manifest(config: "Config") -> dict:
    p = config.prefix
    icon = lambda name, size, purpose="any": {"src": f"{p}static/{name}?v={image_version()}", "sizes": f"{size}x{size}",
                                              "type": "image/png", "purpose": purpose}
    return {"name": f"{config.name} · {dil.L('Sohbet', 'Chat')}", "short_name": config.name, "id": p,
            "start_url": p + dil.L("", "en/"),     # S13.20: adresi dile göre (önbellek dilleri karıştırmasın)
            "scope": p, "display": "standalone", "lang": dil.current(), "dir": "ltr", "background_color": THEME, "theme_color": THEME,
            "description": dil.resolve(DESCRIPTION_GENERAL if general_page() else dil.L(
                "Sorularınızı Bediüzzaman Said Nursî'nin eserlerinden, kaynağıyla cevaplayan yapay zekâ.",
                "An AI that answers your questions from the works of Bediüzzaman Said Nursî, with sources.")),
            "icons": [icon("icon-192.png", 192), icon("icon-512.png", 512),
                      icon("icon-maskable-512.png", 512, "maskable")]}


def service_worker(config: "Config") -> str:
    offline = json.dumps(f"{config.prefix}cevrimdisi")
    return f"""// S13.15.4: yalnız sayfa açılışı; bağlantı yoksa çevrimdışı sayfası. Başka hiçbir şey önbelleğe alınmaz.
const CACHE = "sohbet-cevrimdisi-{SW_VERSION}", OFFLINE = {offline};
self.addEventListener("install", e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.add(OFFLINE)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", e => {{
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener("fetch", e => {{
  if (e.request.mode !== "navigate") return;
  e.respondWith(fetch(e.request).catch(() => caches.match(OFFLINE)));
}});
"""


OFFLINE = """⟦<h1>Bağlantı yok</h1>
<p>İnternete bağlanamadık. Bağlantınız gelince <a href="{p}">yeniden deneyin</a>.</p>
<p>Konuşmalarınız kaybolmaz: hesabınızda saklananlar bağlantı gelince yeniden görünür.</p>|<h1>No connection</h1>
<p>We could not connect to the internet. <a href="{p}">Try again</a> when you are back online.</p>
<p>Your conversations are not lost: those kept in your account appear again when the connection returns.</p>⟧"""


# S14.5: Hakkında'da genel sayfanın cevabı nasıl kurduğu (yalnız `SOHBET_GENEL` açıkken)
HOW_GENERAL = ("<h2>Cevap nasıl kurulur?</h2>\n<p>Önce soruyla ilgili âyet ve hadis, sonra onları açıklayan eserler gelir. "
               "Her eserin sözü kendi sahibine aittir, birbirine karıştırılmaz. Cevabı yalnız Risale-i Nur'dan almak "
               "isterseniz soru kutusundaki kütüphane düğmesinden “Yalnız Risale-i Nur”u seçin.</p>\n\n")


HOW_GENERAL_EN = ("<h2>How is an answer built?</h2>\n<p>First come the verses and hadiths on the question, then the works "
                  "that explain them. Each work's words belong to its own author and are not mixed with another's. If "
                  "you want the answer from the Risale-i Nur alone, choose “Risale-i Nur only” with the library "
                  "button in the question box.</p>\n\n")


def general_page() -> bool:
    """S14.4–S14.5: genel sayfa (Kur'ân ve Sünnet merkezli) açık mı (`SOHBET_GENEL`)."""
    return os.environ.get("SOHBET_GENEL", "") not in ("", "0")


DESCRIPTION_GENERAL = ("⟦Kur'ân-ı Kerîm'e, hadis kitaplarına, klasik tefsirlere, Risale-i Nur'a ve klasik eserlere "
                       "dayanan ücretsiz yapay zekâ sohbeti. Her alıntı, eserdeki yeri ve kaynağıyla gösterilir.|"
                       "A free AI chat grounded in the Qur'an, hadith collections, classical tafsirs, the Risale-i Nur and "
                       "classical works. Every quotation is shown with its place in the work and its source.⟧")
SEO_TITLE_GENERAL = "{name} · ⟦Sohbet: Kur'ân, Hadis, Tefsir, Risale-i Nur ve Klasik Eserler için Yapay Zekâ|Chat: AI for the Qur'an, Hadith, Tafsir, the Risale-i Nur and Classical Works⟧"
DESCRIPTION = ("⟦Bediüzzaman Said Nursî'nin eserlerinden, isterseniz klasik tefsirlerden, hadis kitaplarından ve klasik "
               "İslâm eserlerinden kaynağıyla cevaplayan ücretsiz yapay zekâ sohbeti. Her alıntı, eserdeki yeri ve "
               "kaynağıyla gösterilir.|A free AI chat that answers from the works of Bediüzzaman Said Nursî and, if you "
               "wish, from classical tafsirs, hadith collections and classical Islamic works, with sources. Every quotation "
               "is shown with its place in the work and its source.⟧")
# Arama sonucunda görünen başlık (S13.15.6): bütün kütüphaneleri kapsar, "yapay zekâ" başlıkta da geçer
SEO_TITLE = "{name} · ⟦Sohbet: Risale-i Nur, Tefsir, Hadis ve Klasik Eserler için Yapay Zekâ|Chat: AI for the Risale-i Nur, Tafsir, Hadith and Classical Works⟧"
ROBOTS_TXT = """User-agent: *
Allow: /
Disallow: {p}api/
Disallow: {p}hesap
Disallow: {p}kayit/kod
Disallow: {p}cikis
Disallow: {p}cevrimdisi

Sitemap: {site}{p}sitemap.xml
"""


def seo_head(config: "Config") -> str:
    """Tanıtımlı sayfanın kanonik adresi ve yapılandırılmış verisi (WebApplication; çatıdaki kaydın aynısı)."""
    url = f"{config.site}{config.prefix}" + ("en/" if dil.en() else "")
    data = {"@context": "https://schema.org", "@type": "WebApplication", "@id": f"{url}#app",
            "name": f"{config.name} · {dil.L('Sohbet', 'Chat')}", "url": url, "applicationCategory": "EducationalApplication",
            "operatingSystem": "Web", "inLanguage": dil.current(), "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TRY"},
            "description": dil.resolve(DESCRIPTION_GENERAL if general_page() else DESCRIPTION)}
    if config.home:
        data["publisher"] = {"@type": "Organization", "name": "Âyinedâr", "url": config.home.rstrip("/") + "/"}    # B22 (5)
    return (f'<link rel="canonical" href="{html.escape(url)}">'
            f'<link rel="alternate" hreflang="tr" href="{html.escape(config.site + config.prefix)}">'
            f'<link rel="alternate" hreflang="en" href="{html.escape(config.site + config.prefix)}en/">'
            f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>')


def sitemap_xml(config: "Config") -> str:
    paths = [""] + list(DOCS)
    urls = "\n".join(f"  <url><loc>{html.escape(config.site + config.prefix + path)}</loc></url>" for path in paths)
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{urls}\n</urlset>\n")


def head_links(config: "Config", icons: bool = True) -> str:
    """S13.15.4: simgeler ve paylaşım kartı (sohbet sayfası manifesti, rengi ve simgeleri `sohbet.html`'de taşır,
    `icons=False` ile yalnız kartı alır; yazı tipleri S28.4'ten beri ortak tasarımın stilinde, `tasarim_link`).
    Paylaşım kartı (Open Graph) bağlantı WhatsApp gibi yerlerde paylaşılınca görünür; resim tam adresle verilir."""
    p, title = html.escape(config.prefix), html.escape(f"{config.name} · {dil.L('Sohbet', 'Chat')}")
    card = html.escape(f"{config.site}{config.prefix}static/{card_image()}?v={image_version()}")
    description = dil.resolve(DESCRIPTION_GENERAL if general_page() else DESCRIPTION)
    return (f'<meta name="description" content="{html.escape(description)}">'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="{dil.locale()}">'
            f'<meta property="og:site_name" content="{html.escape(config.name)}"><meta property="og:title" content="{title}">'
            f'<meta property="og:description" content="{html.escape(description)}">'
            f'<meta property="og:image" content="{card}"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
            + (f'<link rel="manifest" href="{p}manifest.webmanifest{dil.L("", "?l=en")}">{THEME_META}'
               f'<link rel="icon" href="{p}static/favicon.ico?v={image_version()}" sizes="32x32">'
               f'<link rel="icon" href="{p}static/icon-kucuk.svg?v={image_version()}" type="image/svg+xml">'
               f'<link rel="apple-touch-icon" href="{p}static/apple-touch-icon.png?v={image_version()}">'
               if icons else ""))


@functools.cache
def _tasarim_version() -> str:
    return hashlib.sha256((ASSETS / "tasarim" / "ayinedar.css").read_bytes()).hexdigest()[:10]


def tasarim_link(config: "Config") -> str:
    """S28.4: ortak tasarımın stili (renkler, yazı tipleri; sohbet sayfası sohbet.html'de kendisi yükler)."""
    return f'<link rel="stylesheet" href="{html.escape(config.prefix)}static/tasarim/ayinedar.css?v={_tasarim_version()}">'


def doc_page(path: str, config: "Config") -> str:
    """Sohbet sayfasının gizlilik politikası ya da kullanım şartları (girişsiz)."""
    file, lang, title, other = DOCS[path]
    host = config.site.split("://", 1)[-1]
    body = ((ASSETS / file).read_text(encoding="utf-8").replace("{{P}}", html.escape(config.prefix))
            .replace("{{HOST}}", html.escape(host)).replace("{{DATE}}", POLICY_DATE[0])
            .replace("{{DATE_EN}}", POLICY_DATE[1]).replace("{{NAME}}", html.escape(config.name))
            .replace("{{SUPPORT}}", html.escape(config.support))
            .replace("{{GENEL_BOLUM}}", (HOW_GENERAL if lang == "tr" else HOW_GENERAL_EN) if general_page() else ""))
    tr = lang == "tr"
    return DOC_SHELL.format(lang=lang, title=html.escape(title), name=html.escape(config.name), p=html.escape(config.prefix),
                            support=html.escape(config.support),
                            head=head_links(config) + f'<link rel="canonical" href="{html.escape(config.site + config.prefix + path)}">',
                            tasarim=tasarim_link(config),
                            body=body, back="← Sohbete dön" if tr else "← Back to the chat",
                            other_link=(f'<a href="{html.escape(config.prefix)}{other}" hreflang="{"en" if tr else "tr"}">'
                                        f'{"English" if tr else "Türkçe"}</a>' if other else ""),
                            about="Hakkında" if tr else "About", about_path="hakkinda" if tr else "en/about",
                            chat_path="" if tr else "en/",
                            chat="Sohbet" if tr else "Chat", privacy="gizlilik" if tr else "en/privacy",
                            terms="sartlar" if tr else "en/terms", privacy_label="Gizlilik" if tr else "Privacy",
                            terms_label="Kullanım şartları" if tr else "Terms of use")

LOGIN = """⟦<h1>Giriş yapın</h1>
<p>Tekrar hoş geldiniz.</p>|<h1>Sign in</h1>
<p>Welcome back.</p>⟧
{message}{google}
<form method="post" action="{p}giris">
<input type="hidden" name="next" value="{next}">
⟦<label>E-posta<input|<label>E-mail<input⟧ type="email" name="email" autocomplete="username" required value="{email}"></label>
⟦<label>Parola<input|<label>Password<input⟧ type="password" name="password" autocomplete="current-password" required></label>
⟦<button type="submit">Giriş yap</button>|<button type="submit">Sign in</button>⟧
</form>
<p class="gecis">⟦Hesabınız yok mu? <a href="{p}kayit">Hesap oluşturun</a>|No account yet? <a href="{p}kayit">Create one</a>⟧</p>
<p class="gecis small">⟦<a href="{p}parola">Parolamı unuttum</a>|<a href="{p}parola">I forgot my password</a>⟧</p>"""

REGISTER_INTRO = ("⟦E-posta adresinizi yazın, adresinize 6 haneli bir doğrulama kodu gönderelim.|"
                  "Write your e-mail address and we will send a 6-digit verification code to it.⟧")
REGISTER_INTRO_GOOGLE = ("⟦Google hesabınızla devam edin ya da e-posta adresinizi yazın, adresinize 6 haneli bir "
                         "doğrulama kodu gönderelim.|Continue with your Google account, or write your e-mail address and "
                         "we will send a 6-digit verification code to it.⟧")
REGISTER = """⟦<h1>Hesap oluşturun</h1>|<h1>Create an account</h1>⟧
<p>{intro}</p>
{message}{google}
<form method="post" action="{p}kayit">
⟦<label>E-posta<input|<label>E-mail<input⟧ type="email" name="email" autocomplete="email" required value="{email}"></label>
⟦<button type="submit">Kod gönder</button>|<button type="submit">Send a code</button>⟧
</form>
<p class="gecis">⟦Zaten hesabınız var mı? <a href="{p}giris">Giriş yapın</a>|Already have an account? <a href="{p}giris">Sign in</a>⟧</p>"""

# S16.3: parola yenileme ayrı kapı (yalnız kayıtlı adrese kod gider)
RESET = """⟦<h1>Parolanızı yenileyin</h1>
<p>Hesabınızın e-posta adresini yazın, adresinize 6 haneli bir doğrulama kodu gönderelim. Kodla yeni parolanızı
belirlersiniz.</p>|<h1>Reset your password</h1>
<p>Write your account’s e-mail address and we will send a 6-digit verification code to it. With the code you
set a new password.</p>⟧
{message}
<form method="post" action="{p}parola">
⟦<label>E-posta<input|<label>E-mail<input⟧ type="email" name="email" autocomplete="email" required value="{email}"></label>
⟦<button type="submit">Kod gönder</button>|<button type="submit">Send a code</button>⟧
</form>
<p class="gecis">⟦Parolanızı hatırladınız mı? <a href="{p}giris">Giriş yapın</a>|Remembered your password? <a href="{p}giris">Sign in</a>⟧</p>"""

# S24 (4): uygulamaların kendi içindeki tarayıcı (Instagram, Facebook…): Google orada girişi reddeder
# ("disallowed_useragent"). Algılanırsa Google düğmesinin üstünde not; sohbet sayfasında aynısını `sohbet.js` yapar.
IN_APP = re.compile(r"Instagram|FBAN|FBAV|FB_IAB|FBIOS|Snapchat|TikTok|musical_ly|BytedanceWebview|\bLine/|Twitter", re.I)
IN_APP_NOTE = ('<p class="uyari">⟦Bu sayfayı bir uygulamanın (Instagram, Facebook…) içinde açtınız. Google bu '
               'pencerelerde girişe izin vermeyebilir. E-postayla girebilir ya da sayfayı tarayıcıda açabilirsiniz: '
               'sağ üstteki menüden \u201cTarayıcıda aç\u201d.|You opened this page inside an app (Instagram, '
               'Facebook…). Google may not allow signing in there. You can sign in with e-mail or open the page in your '
               'browser: \u201cOpen in browser\u201d in the menu at the top right.⟧</p>')


def in_app(agent: str | None) -> bool:
    return bool(agent and IN_APP.search(agent))


# S18: Google düğmesi (Google'ın marka kılavuzundaki "G" ve "Google ile devam et"); betik yok, düz bağlantı
GOOGLE_BUTTON = """<a class="google" href="{p}google{query}"><svg viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">\
<path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>\
<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>\
<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>\
<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>\
⟦</svg>Google ile devam et</a>|</svg>Continue with Google</a>⟧
<p class="ya-da">⟦<span>ya da e-postayla</span>|<span>or with e-mail</span>⟧</p>"""

CODE_FORM = """⟦<h1>Kodu yazın</h1>|<h1>Enter the code</h1>⟧
<p><strong>{email_text}⟦</strong> adresine bir doğrulama kodu gönderdik. {what}|</strong>: we sent a verification code to this address. {what}⟧</p>
<p class="small" id="eposta-durum" data-t="{token}" hidden></p>
<p class="small">⟦Gelen kutunuzda göremezseniz <strong>İstenmeyen (Spam)</strong> ya da <strong>Gereksiz</strong>
klasörüne bakın. Orada bulursanız "Spam değil" diye işaretleyin, sonraki e-postalarımız gelen kutunuza düşer.|If you cannot see it in your inbox, check the <strong>Spam</strong> or <strong>Junk</strong>
folder. If you find it there, mark it "Not spam" and our next e-mails will reach your inbox.⟧</p>
{message}
<form method="post" action="{p}kayit/kod">
<input type="hidden" name="email" value="{email}">
⟦<label>Doğrulama kodu<input|<label>Verification code<input⟧ class="code" name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="7" required></label>
⟦<label>Parola (en az {min} karakter)<input|<label>Password (at least {min} characters)<input⟧ type="password" name="password" autocomplete="new-password" minlength="{min}" required></label>
⟦<label>Parola (tekrar)<input|<label>Password (again)<input⟧ type="password" name="password2" autocomplete="new-password" minlength="{min}" required></label>
⟦<button type="submit">Doğrula ve gir</button>|<button type="submit">Verify and sign in</button>⟧
<p class="small">⟦Devam ederek sohbet sayfasının <a href="{p}sartlar">kullanım şartlarını</a> ve
<a href="{p}gizlilik">gizlilik politikasını</a> kabul etmiş olursunuz.|By continuing you accept the chat’s <a href="{p}en/terms">terms of use</a> and
<a href="{p}en/privacy">privacy policy</a>.⟧</p>
</form>{script}
<form method="post" action="{p}{again}" class="yalin">
<input type="hidden" name="email" value="{email}"><button class="link" ⟦type="submit">Yeni kod gönder</button>|type="submit">Send a new code</button>⟧
</form>"""

HOME = """<h1>{name} ⟦· Sohbet</h1>
<p class="ok">Giriş yaptınız: {email}</p>
<p>Sohbet sayfası hazırlanıyor.</p>|· Chat</h1>
<p class="ok">You are signed in: {email}</p>
<p>The chat page is being prepared.</p>⟧
<form method="post" action="{p}cikis">⟦<button type="submit">Çıkış</button>|<button type="submit">Sign out</button>⟧</form>
<p>⟦<a href="{p}hesap">Hesabımı sil</a>|<a href="{p}hesap">Delete my account</a>⟧</p>"""

DELETE = """⟦<h1>Hesabı sil</h1>
<p>Hesabınız ({email}), oturumlarınız ve saklanan bütün konuşmalarınız kalıcı olarak silinir.</p>|<h1>Delete the account</h1>
<p>Your account ({email}), your sessions and all your saved conversations are deleted permanently.</p>⟧
{message}
<form method="post" action="{p}hesap">
{confirm}
⟦<button type="submit">Hesabımı kalıcı olarak sil</button>|<button type="submit">Delete my account permanently</button>⟧
</form>
<p>⟦<a href="{p}">Vazgeç</a>|<a href="{p}">Cancel</a>⟧</p>"""
DELETE_PASSWORD = '⟦<label>Parolanız<input|<label>Your password<input⟧ type="password" name="password" autocomplete="current-password" required></label>'
# S18: Google ile açılmış parolasız hesapta onay adresin kendisidir
DELETE_EMAIL = '⟦<label>Onaylamak için e-posta adresinizi yazın<input|<label>Write your e-mail address to confirm<input⟧ type="email" name="email" required></label>'


class CodeRefused(Refused):
    """Kod gönderilmedi; `reason`: invalid_email, exists, missing, connection, too_soon, limit, mail."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason


class CodeSender:
    """Doğrulama kodunun gönderimi ve akıbeti. Sayfanın formları (`build_app`) ve telefon uygulaması (`sohbet_v1`)
    aynı nesneyi kullanır: bağlantı başına sınır ikisinde ortaktır."""

    def __init__(self, store: Store, mailer, config: Config, limiter: IpLimiter | None = None) -> None:
        self.store, self.mailer, self.config, self.limiter = store, mailer, config, limiter or IpLimiter()
        # S13.23.1: jeton → [iletinin kimliği, zaman, adres, sayımdaki gönderim zamanı (düşülünce None)]
        self.sent: dict[str, list] = {}

    async def send(self, email: str, reset: bool, ip: str) -> str:
        """Kodu gönderir; akıbetinin sorulacağı jeton (iletinin kimliği yoksa boş). S16.3: kayıt (`reset` yanlış) ve
        parola yenileme aynı gönderimi kullanır, kapıları ayrıdır."""
        if not EMAIL.match(email):
            raise CodeRefused("invalid_email", dil.L("Geçerli bir e-posta adresi yazın.", "Write a valid e-mail address."))
        exists = self.store.exists(email)
        if exists and not reset:                         # S16.3: kayıtlı adrese kayıt kodu gitmez
            raise CodeRefused("exists", dil.L("Bu hesap zaten kayıtlı, lütfen giriş yapın.",
                                              "This account already exists, please sign in."))
        if reset and not exists:
            raise CodeRefused("missing", dil.L("Bu adresle kayıtlı bir hesap yok.", "There is no account with this address."))
        if not self.limiter.allow(ip):
            raise CodeRefused("connection", dil.L("Bu bağlantıdan çok kod istendi. Bir saat sonra yeniden deneyin.", "Too many codes were requested from this connection. Try again in an hour."))
        sent_at = time.time()
        try:
            code, existing = self.store.new_code(email, self.config.daily_codes, now=sent_at)
        except TooSoon as e:                             # kod zaten gönderilmiş: kod sayfası açık kalsın
            raise CodeRefused("too_soon", str(e)) from None
        except Refused as e:
            raise CodeRefused("limit", str(e)) from None
        subject, text = code_message(self.config, code, existing)
        try:
            mail_id = await asyncio.to_thread(self.mailer.send, email, subject, text) or ""   # olay döngüsünü tıkamasın
        except Exception:                                # servis hatası: kullanıcıya sade ileti, ayrıntı günlükte
            import logging
            logging.exception("sohbet: doğrulama e-postası gönderilemedi")
            raise CodeRefused("mail", dil.L("E-posta şu an gönderilemedi. Biraz sonra yeniden deneyin.", "The e-mail could not be sent right now. Try again a little later.")) from None
        if not mail_id:
            return ""
        now = time.time()
        for k in [k for k, v in self.sent.items() if v[1] < now - 1800]:
            del self.sent[k]
        token = secrets.token_urlsafe(16)
        self.sent[token] = [mail_id, now, email, sent_at]
        return token

    async def status(self, token: str) -> dict:
        """S13.23.1: kod sayfasının sorduğu akıbet. Jeton yalnız o sayfada; adres sorulmaz, başkası öğrenemez."""
        found = self.sent.get(token[:64])
        if not found:
            return {"state": "gone"}
        try:
            got = await asyncio.to_thread(self.mailer.status, found[0])
        except Exception:
            got = {"state": "waiting"}
        support = self.config.support
        if got.get("state") == "failed":
            if found[3] is not None:             # ulaşmayan kod adresin günlük sayımından düşer
                self.store.refund_send(found[2], found[3])
                found[3] = None
            if got.pop("blocked", False):
                got["help"] = (dil.L(f"Gelen kutunuzda yer açtıysanız {support} adresine yazın, engeli kaldıralım. "
                                     "Başka bir adresle de hemen deneyebilirsiniz.",
                                     f"If you have made room in your inbox, write to {support} and we will lift the "
                                     "block. You can also try another address right away.") if support else
                               dil.L("Başka bir adresle yeniden deneyin.", "Try again with another address."))
        return got


def build_app(store: Store, mailer, config: Config = Config(), limiter: IpLimiter | None = None, extra_routes=(),
              home_page=None, lifespan=None, codes: CodeSender | None = None):
    """`home_page(request, email)`: girişli kullanıcının ana sayfası (S12.3: sohbet); yoksa yer tutucu sayfa."""
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
    from starlette.routing import Route

    p = config.prefix
    codes = codes or CodeSender(store, mailer, config, limiter)
    esc = lambda s: html.escape(str(s), quote=True)
    from risale_mcp.sayac import Counter, event_name, page_path
    counter = Counter(store._conn)                         # S17.1: girişsiz sayfalar ve çatı, kişisiz

    def count(request: Request, page: str) -> None:
        if request.method == "GET":
            try:
                counter.hit(page, client_ip(request), request.headers.get("user-agent"))
            except Exception:                              # sayaç sayfayı hiçbir zaman bozmaz
                import logging
                logging.exception("sohbet: sayaç")

    hero = (HERO_GENERAL if general_page() else HERO).format(name=esc(config.name), p=p, **{f"i_{k}": v for k, v in _ICONS.items()})

    def shell(title: str, body: str, status: int = 200, intro: bool = False) -> HTMLResponse:
        full = (SEO_TITLE_GENERAL if general_page() else SEO_TITLE).format(name=config.name) if intro else f"{title} · {config.name}"
        return HTMLResponse(dil.resolve(SHELL.format(title=esc(full), name=esc(config.name), body=body, p=p, head=head_links(config),
                                         tasarim=tasarim_link(config),
                                         robots="" if intro else '<meta name="robots" content="noindex">',
                                         seo=seo_head(config) if intro else "",
                                         home=esc(config.home), home_host=esc(config.home.split("://", 1)[-1]),
                                         style=SHELL_STYLE, hero=hero if intro else "",
                                         kind="tanitimli" if intro else "yalin-sayfa")),
                            status_code=status, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    def err(text: str) -> str:
        return f'<p class="err">{esc(text)}</p>'

    def safe_next(target: str | None) -> str:
        if target and target.startswith(p) and not target.startswith("//") and "\\" not in target:
            return target
        return p

    def secure(request: Request) -> bool:
        return request.headers.get("x-forwarded-proto", request.url.scheme) == "https"

    def client_ip(request: Request) -> str:
        return request.client.host if request.client else "?"

    def signed_in(response, email: str, request: Request):
        response.set_cookie(COOKIE, store.open_session(email), max_age=SESSION_DAYS * 86400, path=p,
                            httponly=True, secure=secure(request), samesite="lax")
        return response

    def user(request: Request) -> str | None:
        return store.check(request.cookies.get(COOKIE))

    def google_button(next_: str = "", request: Request | None = None) -> str:
        if not config.google:
            return ""
        query = "?" + urlencode({"next": next_}) if next_ and next_ != p else ""
        note = IN_APP_NOTE if request is not None and in_app(request.headers.get("user-agent")) else ""
        return note + GOOGLE_BUTTON.format(p=p, query=esc(query))

    def register_intro() -> str:
        return REGISTER_INTRO_GOOGLE if config.google else REGISTER_INTRO

    # S18: bekleyen Google girişleri: state → (doğrulayıcı, nonce, dönülecek yol, zaman). Yalnız bellekte; servis
    # yeniden başlarsa okuyucu yeniden dener. state ayrıca kısa ömürlü bir çerezle tarayıcıya bağlanır.
    google_pending: dict[str, tuple[str, str, str, float]] = {}

    async def google_start(request: Request):
        if not config.google:
            return RedirectResponse(f"{p}giris", status_code=302)
        now = time.time()
        for k in [k for k, v in google_pending.items() if v[3] < now - GOOGLE_MINUTES * 60]:
            del google_pending[k]
        if len(google_pending) > 5000:                  # bellek şişmesin
            return shell(dil.L("Giriş", "Sign in"), LOGIN.format(p=p, name=esc(config.name), email="", next=esc(p), google="",
                                               message=err(dil.L("Şu an çok istek var. Biraz sonra yeniden deneyin.", "There are too many requests right now. Try again a little later."))), 429)
        state, verifier, nonce = (secrets.token_urlsafe(24) for _ in range(3))
        google_pending[state] = (verifier, nonce, safe_next(request.query_params.get("next")), now)
        response = RedirectResponse(google_auth_url(config, state, verifier, nonce), status_code=302)
        response.set_cookie(GOOGLE_COOKIE, state, max_age=GOOGLE_MINUTES * 60, path=p, httponly=True,
                            secure=secure(request), samesite="lax")
        return response

    async def google_back(request: Request):
        q = request.query_params
        state = q.get("state", "")[:100]
        pending = google_pending.pop(state, None)

        def fail(text: str, status: int = 400):
            response = shell(dil.L("Giriş", "Sign in"), LOGIN.format(p=p, name=esc(config.name), email="", next=esc(p), message=err(text),
                                                   google=google_button(request=request)), status, intro=True)
            response.delete_cookie(GOOGLE_COOKIE, path=p)
            return response

        if q.get("error"):                              # okuyucu vazgeçti ya da Google reddetti
            return fail(dil.L("Google ile giriş yapılmadı. Yeniden deneyebilir ya da e-postayla devam edebilirsiniz.",
                             "You did not sign in with Google. You can try again or continue with e-mail."))
        if (not pending or not secrets.compare_digest(request.cookies.get(GOOGLE_COOKIE, ""), state)
                or pending[3] < time.time() - GOOGLE_MINUTES * 60 or not q.get("code")):
            return fail(dil.L("Google ile girişin süresi doldu. Yeniden deneyin.", "Signing in with Google timed out. Try again."))
        verifier, nonce, next_, _ = pending
        try:
            token = await asyncio.to_thread(google_token, config, q["code"][:2000], verifier)
            email = google_email(config, token, nonce)
        except Refused as e:
            return fail(str(e), 502 if ("tamamlanamadı" in str(e) or "completed" in str(e)) else 400)
        store.google_login(email)
        response = signed_in(RedirectResponse(next_, status_code=303), email, request)
        response.delete_cookie(GOOGLE_COOKIE, path=p)
        return response

    def code_page(email: str, message: str = "", status: int = 200, token: str = "",
                  reset: bool = False) -> HTMLResponse:
        what = (dil.L("Kodu ve yeni parolanızı yazın.", "Enter the code and your new password.") if reset
                else dil.L("Kodu ve kendinize bir parola yazın.", "Enter the code and choose a password."))
        body = CODE_FORM.format(p=p, email=esc(email), email_text=esc(email), message=message, min=MIN_PASSWORD,
                                what=what, again="parola" if reset else "kayit",
                                token=esc(token), script=f'<script src="{p}kod.js?l={dil.current()}" defer></script>' if token else "")
        if token:
            body = body.replace('data-t="', f'data-url="{p}kayit/eposta" data-t="', 1)
        return shell(dil.L("Kod", "Code"), body, status)

    async def mail_status(request: Request):
        return JSONResponse(await codes.status(request.query_params.get("t", "")), headers={"Cache-Control": "no-store"})

    async def visit(request: Request):
        """S17.1: çatının sayfalarından gelen sayım (`site.js`; Caddy `ayinedar.org/sayac`'ı buraya geçirir)."""
        body = (await request.body())[:300].decode("utf-8", "replace")
        path = page_path(body)
        if path:
            try:
                counter.hit("cati:" + path, client_ip(request), request.headers.get("user-agent"))
            except Exception:
                import logging
                logging.exception("sohbet: sayaç")
        return Response(status_code=204, headers={"Cache-Control": "no-store"})

    async def event(request: Request):
        """S26 (1): sohbet sayfasındaki bir olay (`sayac.EVENTS`; `navigator.sendBeacon`), kişisiz sayılır."""
        name = event_name((await request.body())[:60].decode("utf-8", "replace"))
        if name:
            try:
                counter.hit("olay:" + name, client_ip(request), request.headers.get("user-agent"))
            except Exception:
                import logging
                logging.exception("sohbet: olay sayacı")
        return Response(status_code=204, headers={"Cache-Control": "no-store"})

    async def code_js(request: Request):
        lang = request.query_params.get("l")
        return Response(dil.resolve(CODE_JS, lang if lang in dil.LANGS else None), media_type="text/javascript",
                        headers={"Cache-Control": "public, max-age=3600"})

    async def home(request: Request):
        if request.url.path == p and dil.en():          # S13.20: İngilizce seçmiş okuyucu kökten /en/'e
            return RedirectResponse(f"{p}en/", status_code=302)
        email = user(request)
        if not email:                    # S13.3: ilk gelen hesap oluşturma sayfasını görür (altta girişe geçiş);
            # S13.15.6: yönlendirmeden, kökte (arama motorları kök adresi dizine alsın)
            count(request, "sohbet:acilis")
            if home_page and getattr(home_page, "guests", False):    # S17.2: hesap açmadan doğrudan sohbet
                return home_page(request, None)
            return shell(dil.L("Hesap", "Account"), REGISTER.format(p=p, message="", email="", google=google_button(request=request),
                                                  intro=register_intro()), intro=True)
        if home_page:
            return home_page(request, email)
        return shell(dil.L("Sohbet", "Chat"), HOME.format(p=p, name=esc(config.name), email=esc(email)))

    async def login(request: Request):
        if request.method == "GET":
            if user(request):
                return RedirectResponse(safe_next(request.query_params.get("next")), status_code=302)
            count(request, "sohbet:giris")
            msg = f'<p class="ok">{dil.L("Oturum kapatıldı.", "You have signed out.")}</p>' if request.query_params.get("cikis") else ""
            next_ = safe_next(request.query_params.get("next"))
            return shell(dil.L("Giriş", "Sign in"), LOGIN.format(p=p, name=esc(config.name), message=msg, email="", next=esc(next_),
                                               google=google_button(next_, request)), intro=True)
        form = await request.form()
        email, password = str(form.get("email", ""))[:200], str(form.get("password", ""))
        ok, error = store.login(email, password)
        if not ok:
            next_ = safe_next(str(form.get("next", "")))
            return shell(dil.L("Giriş", "Sign in"), LOGIN.format(p=p, name=esc(config.name), message=err(error), email=esc(email),
                                               next=esc(next_), google=google_button(next_, request)), 401, intro=True)
        return signed_in(RedirectResponse(safe_next(str(form.get("next", ""))), status_code=303), email, request)

    def entry_page(reset: bool, message: str = "", email: str = "", status: int = 200,
                   request: Request | None = None) -> HTMLResponse:
        if reset:
            return shell(dil.L("Parola", "Password"), RESET.format(p=p, message=message, email=esc(email)), status, intro=True)
        return shell(dil.L("Hesap", "Account"), REGISTER.format(p=p, message=message, email=esc(email), google=google_button(request=request),
                                              intro=register_intro()), status,
                     intro=True)

    async def send_code(request: Request, reset: bool):
        """S16.3: kayıt (`reset` yanlış) ve parola yenileme aynı gönderimi kullanır; kapıları ayrıdır."""
        def entry(*args, **kwargs) -> HTMLResponse:          # S24 (4): Google notu isteğin tarayıcısına göre
            return entry_page(*args, request=request, **kwargs)

        if request.method == "GET":
            count(request, "sohbet:parola" if reset else "sohbet:kayit")
            return entry(reset)
        form = await request.form()
        email = norm_email(str(form.get("email", ""))[:200])
        try:
            token = await codes.send(email, reset, client_ip(request))
        except CodeRefused as e:
            if e.reason == "exists":
                return entry(False, f'<p class="err">⟦Bu hesap zaten kayıtlı, lütfen <a href="{p}giris">giriş '
                                    f'yapın</a>. Parolanızı unuttuysanız <a href="{p}parola">yenileyin</a>.|This account '
                                    f'already exists, please <a href="{p}giris">sign in</a>. If you forgot your password, '
                                    f'<a href="{p}parola">reset it</a>.⟧</p>', email, 409)
            if e.reason == "missing":
                return entry(True, f'<p class="err">⟦Bu adresle kayıtlı bir hesap yok. <a href="{p}kayit">Hesap '
                                   f'oluşturun</a>.|There is no account with this address. <a href="{p}kayit">Create '
                                   f'one</a>.⟧</p>', email, 404)
            if e.reason == "too_soon":
                return code_page(email, err(str(e)), 429, reset=reset)
            return entry(reset, err(str(e)), email, {"invalid_email": 400, "mail": 502}.get(e.reason, 429))
        return code_page(email, token=token, reset=reset)

    async def register(request: Request):
        return await send_code(request, reset=False)

    async def reset_password(request: Request):
        return await send_code(request, reset=True)

    async def redeem(request: Request):
        form = await request.form()
        email = norm_email(str(form.get("email", ""))[:200])
        password, again = str(form.get("password", "")), str(form.get("password2", ""))
        if password != again:
            return code_page(email, err(dil.L("İki parola aynı değil.", "The two passwords do not match.")), 400, reset=store.exists(email))
        try:
            store.redeem(email, str(form.get("code", ""))[:20], password)
        except Refused as e:
            return code_page(email, err(str(e)), 400, reset=store.exists(email))
        return signed_in(RedirectResponse(p, status_code=303), email, request)

    async def logout(request: Request):
        store.close_session(request.cookies.get(COOKIE))
        response = RedirectResponse(f"{p}giris?cikis=1", status_code=303)
        response.delete_cookie(COOKIE, path=p)
        return response

    async def delete(request: Request):
        email = user(request)
        if not email:
            return RedirectResponse(f"{p}giris", status_code=302)
        confirm = DELETE_PASSWORD if store.has_password(email) else DELETE_EMAIL
        if request.method == "GET":
            return shell(dil.L("Hesabı sil", "Delete the account"), DELETE.format(p=p, email=esc(email), message="", confirm=confirm))
        form = await request.form()
        if confirm is DELETE_PASSWORD:
            ok, error = store.login(email, str(form.get("password", "")))
        else:                                           # S18: parolasız hesap: adresini yazarak onaylar
            ok = norm_email(str(form.get("email", ""))[:200]) == email
            error = dil.L("Yazdığınız adres bu hesabın adresi değil.", "The address you wrote is not this account's address.")
        if not ok:
            return shell(dil.L("Hesabı sil", "Delete the account"), DELETE.format(p=p, email=esc(email), message=err(error), confirm=confirm), 401)
        await asyncio.to_thread(close_account, store, config, email)
        response = shell(dil.L("Hesap silindi", "Account deleted"), f'<h1>⟦Hesabınız silindi|Your account has been deleted⟧</h1>'
                                                                   f'<p><a href="{p}kayit">⟦Yeni hesap açın|Open a new account⟧</a></p>')
        response.delete_cookie(COOKIE, path=p)
        return response

    async def web_manifest(request: Request):
        # S13.20: dili adresten (`?l=en`); `?dil=` çerez yazardı, tarayıcıya göre seçen okuyucu otomatikten çıkardı
        token = dil.LANG.set("en" if request.query_params.get("l") == "en" else "tr")
        try:
            body = manifest(config)
        finally:
            dil.LANG.reset(token)
        return JSONResponse(body, media_type="application/manifest+json", headers={"Cache-Control": "public, max-age=3600"})

    async def worker(request: Request):
        return Response(service_worker(config), media_type="text/javascript",
                        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": p})

    async def robots(request: Request):           # S13.15.6
        return Response(ROBOTS_TXT.format(p=p, site=config.site), media_type="text/plain; charset=utf-8",
                        headers={"Cache-Control": "public, max-age=3600"})

    async def site_map(request: Request):
        return Response(sitemap_xml(config), media_type="application/xml",
                        headers={"Cache-Control": "public, max-age=3600"})

    async def offline(request: Request):
        return shell(dil.L("Bağlantı yok", "No connection"), OFFLINE.format(p=p))

    async def document(request: Request):
        return HTMLResponse(doc_page(request.url.path[len(p):].rstrip("/"), config),
                            headers={"Cache-Control": "public, max-age=3600", "Referrer-Policy": "no-referrer"})

    async def me(request: Request):
        email = user(request)
        if not email:
            return JSONResponse({"error": dil.L("oturum yok", "not signed in")}, status_code=401,
                                headers={"Cache-Control": "no-store"})
        return JSONResponse({"email": email}, headers={"Cache-Control": "no-store"})

    async def not_found(request: Request, exc):
        if request.url.path.startswith(f"{p}api/"):
            return JSONResponse({"error": dil.L("yok", "not found")}, status_code=404)
        return shell(dil.L("Sayfa bulunamadı", "Page not found"),
                     f'<h1>⟦Sayfa bulunamadı|Page not found⟧</h1><p>⟦Aradığınız sayfa yok ya da taşındı.|The page '
                     f'you are looking for does not exist or has moved.⟧</p><p><a href="{p}">⟦Sohbete dönün|Back to '
                     f'the chat⟧</a></p>', 404)

    async def english(request: Request):
        return RedirectResponse(f"{p}en/", status_code=301)

    return SecurityHeaders(dil.LangMiddleware(Starlette(exception_handlers={404: not_found}, lifespan=lifespan, routes=[
        Route(p, home), Route(f"{p}en/", home), Route(f"{p}en", english),
        Route(f"{p}giris", login, methods=["GET", "POST"]),
        Route(f"{p}kayit", register, methods=["GET", "POST"]), Route(f"{p}kayit/kod", redeem, methods=["POST"]),
        Route(f"{p}parola", reset_password, methods=["GET", "POST"]), Route(f"{p}sayac", visit, methods=["POST"]),
        Route(f"{p}olay", event, methods=["POST"]),
        Route(f"{p}kayit/eposta", mail_status), Route(f"{p}kod.js", code_js),
        Route(f"{p}cikis", logout, methods=["POST"]), Route(f"{p}hesap", delete, methods=["GET", "POST"]),
        Route(f"{p}google", google_start), Route(f"{p}google/donus", google_back),
        Route(f"{p}api/ben", me), Route(f"{p}manifest.webmanifest", web_manifest), Route(f"{p}sw.js", worker),
        Route(f"{p}cevrimdisi", offline), Route(f"{p}robots.txt", robots), Route(f"{p}sitemap.xml", site_map),
        *[Route(f"{p}{path}", document) for path in DOCS], *extra_routes]), prefix=p))


# S13.15.4 (5): güvenlik başlıkları, her yanıtta. Betik yalnız kendi sunucumuzdan (satır içi betik yok); hesap sayfaları
# satır içi stil kullandığı için stile izin var; başka sitenin çerçevesine girmez. Saf ASGI: cevap akışını (SSE) tamponlamaz.
# HSTS Caddy'dedir (yalnız HTTPS'te anlamlı; docs/Caddyfile).
SECURITY = {
    "content-security-policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                               "img-src 'self' data:; font-src 'self'; connect-src 'self'; manifest-src 'self'; "
                               "worker-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'; "
                               "object-src 'none'",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "permissions-policy": "camera=(), microphone=(), geolocation=(), payment=()",
}


class SecurityHeaders:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def sending(message):
            if message["type"] == "http.response.start":
                have = {k.lower() for k, _ in message.get("headers", [])}
                message.setdefault("headers", [])
                message["headers"] = list(message["headers"]) + [
                    (k.encode(), v.encode()) for k, v in SECURITY.items() if k.encode() not in have]
            await send(message)

        await self.app(scope, receive, sending)


# ---------------------------------------------------------------- komut satırı

def _when(ts: float | None) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else "—"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="sohbet sayfasının hesapları (S12.2)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8010)
    p.add_argument("--dev", action="store_true", help="e-posta gönderilmez, data/interim/sohbet/eposta.log'a yazılır")
    sub.add_parser("users")
    p = sub.add_parser("eposta-sure", help="S13.23.1: son iletilerin teslim süreleri (Scaleway'in kaydından)")
    p.add_argument("--n", type=int, default=30)
    p = sub.add_parser("eposta-engel", help="Scaleway'in engel listesi; kaldir <e-posta>: engeli ve kod sayımını sil")
    p.add_argument("action", nargs="?", choices=["kaldir"])
    p.add_argument("email", nargs="?")
    for name in ("remove-user", "revoke"):
        sub.add_parser(name).add_argument("email")
    args = parser.parse_args(argv)
    from risale_mcp.env import load_env
    load_env()
    store = Store()
    if args.command == "serve":
        import uvicorn
        config = Config.from_env()
        uvicorn.run(build_app(store, mailer_from_env(config, args.dev), config), host="127.0.0.1", port=args.port,
                    proxy_headers=True, forwarded_allow_ips="127.0.0.1", access_log=False)
    elif args.command == "eposta-sure":
        config = Config.from_env()
        mailer = mailer_from_env(config, False)
        rows = mailer.recent(args.n)
        times = []
        for e in rows:
            d = delivery(e)
            to = e.get("rcpt_to") or ""
            domain = to.split("@")[-1]
            secs = d.get("seconds")
            if d["state"] == "sent" and secs is not None:
                times.append(secs)
            print(f"{_when(_ts(e['created_at']))}  {d['state']:<7} {'' if secs is None else f'{secs:>4} sn'}  "
                  f"…@{domain}  {d.get('reason', '')}")
        if times:
            times.sort()
            print(f"{len(times)} teslim: ortanca {times[len(times) // 2]} sn, en uzun {times[-1]} sn")
    elif args.command == "eposta-engel":
        mailer = mailer_from_env(Config.from_env(), False)
        blocks = mailer.blocklists()
        if args.action == "kaldir":
            if not args.email:
                raise SystemExit("adres gerekli: eposta-engel kaldir <e-posta>")
            email = norm_email(args.email)
            mine = [b for b in blocks if norm_email(b.get("email", "")) == email]
            for b in mine:
                mailer.unblock(b["id"])
            reset = store.reset_sends(email)
            print(f"{len(mine)} engel kaldırıldı" + (", kod sayımı silindi" if reset else ""))
        else:
            for b in blocks:
                ends = b.get("ends_at") or ""
                print(f"{b.get('email')}  {b.get('type')}  {b.get('created_at', '')[:16]}  bitiş {ends[:16] or '—'}  "
                      f"{b.get('reason') or ''}")
            print(f"{len(blocks)} engel")
    elif args.command == "users":
        rows = store.users()
        for u in rows:
            lock = f" kilitli ({_when(u['locked_until'])}'e kadar)" if u["locked_until"] > time.time() else ""
            print(f"{u['email']}  açıldı {_when(u['created'])}  son giriş {_when(u['last_login'])}{lock}")
        print(f"{len(rows)} hesap")
    elif args.command == "remove-user":
        close_account(store, Config.from_env(), args.email)
        print("hesap silindi")
    elif args.command == "revoke":
        print(f"{store.revoke(args.email)} oturum kapatıldı")


if __name__ == "__main__":
    main()
