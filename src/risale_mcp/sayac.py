"""S17.1: ziyaret sayacı (kullanıcının kararı, 2026-11-29; `PLANLAR.md` › S17).

Kendi sunucumuzda, dış servis yok. Saklanan yalnız gün, sayfa ve iki sayı (`visits`: açılış ve yaklaşık tekil
ziyaretçi). Çerez konmaz, IP adresi ve tarayıcı bilgisi saklanmaz: tekil ziyaretçi için adres ve tarayıcı adı günlük
rastgele bir tuzla özetlenir, özet yalnız bellekte durur; gün değişince ya da servis yeniden başlayınca tuz ve özetler
silinir (yeniden başlayınca o günün tekil sayısı biraz şişer: sayı yaklaşıktır). Botlar tarayıcı adından süzülür.

Sayılan yerler:
- çatının (`ayinedar.org`) sayfaları: `site.js` aynı alan adına küçük bir istek atar (`/sayac`, gövdesi sayfanın yolu),
  Caddy sohbet servisine geçirir; sayfa adı `cati:<yol>`;
- sohbetin girişsiz sayfaları: açılış (kökteki hesap oluşturma), kayıt, giriş, parola (`sohbet:<ad>`).
- S26 (kullanıcının kararları, 2026-12-11): sohbet sayfasındaki olaylar (`EVENTS`; sayfa `navigator.sendBeacon` ile
  `/olay`'a adını gönderir), sayfa adı `olay:<ad>`; aynı kişisiz yol: gün, ad, toplam ve yaklaşık tekil kişi.
Kod istenen, hesap açılan ve soru soran sayıları zaten veritabanındadır (`daily_codes`, `users`, `usage`); rapor
onları da yan yana koyar. S26: olayların tablosu, "Aradığınızı buldunuz mu?" cevapları (`feedback.vote`: 1 evet, 0
kısmen, -1 hayır) ve geri gelme (`returns`: yalnız hesaplı okuyucular, kullanım kaydından; hesapsızın kimliği ertesi
gün silindiği için onun geri gelişi ölçülemez, bilerek):

    uv run python -m risale_mcp.sayac [--gun 7]      # sunucuda: scripts/sunucu.sh sohbet-sayac
"""

from __future__ import annotations

import hashlib
import re
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS visits (     -- S17.1: gün başına sayfa açılışı ve yaklaşık tekil ziyaretçi; kişi yok
    day     TEXT NOT NULL,              -- YYYY-AA-GG (Türkiye saati)
    page    TEXT NOT NULL,              -- cati:/yol, cati:* (bütün çatı), sohbet:acilis…
    views   INTEGER NOT NULL DEFAULT 0,
    uniques INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, page)
);
"""
TZ = timezone(timedelta(hours=3))             # Türkiye saati: "bugün" okuyucunun günü
BOT = re.compile(r"bot|crawl|spider|slurp|preview|fetch|curl|wget|python|httpx|aiohttp|go-http|java/|headless|"
                 r"lighthouse|monitor|uptime|facebookexternalhit|whatsapp|telegram|discord|slack|embedly|"
                 r"bingpreview|google-|feed|rss", re.I)
PATH = re.compile(r"^/[A-Za-z0-9/._-]{0,150}$")
UPSERT = ("INSERT INTO visits (day, page, views, uniques) VALUES (?, ?, 1, ?) ON CONFLICT(day, page) "
          "DO UPDATE SET views = views + 1, uniques = uniques + excluded.uniques")
MAX_SEEN = 200_000                            # bellekte bir günde tutulan en çok özet (taşarsa tekil sayılmaz)
# S26 (1): sayılan olaylar (ad -> rapordaki adı); başka ad sayılmaz
EVENTS = {"panel-acildi": "Kaynaklar paneli açıldı", "kaynak-acildi": "Kaynak metni açıldı",
          "turkcesi": "\"Türkçesi\"", "kopyalama": "Kopyalama", "ornek-soru": "Örnek soru",
          "rastgele-yer": "Rastgele bir yer aç",
          "paylasim-baglanti": "Paylaşım bağlantısı oluşturuldu", "paylasim-kopyala": "Paylaşım bağlantısı kopyalandı",
          "paylasim-sistem": "Cihazın paylaş menüsü", "paylasilan-acildi": "Paylaşılan sayfa açıldı",
          "yarida-kapatma": "Cevap bitmeden sayfa kapandı",
          # S24: WhatsApp, gelinen yer (`?k=`), uygulama içi tarayıcı (Instagram kartı B22 (7) ile kalktı)
          "paylasim-whatsapp": "WhatsApp'ta paylaşıldı",
          "gelis-ig": "Instagram'dan geliş", "gelis-wa": "WhatsApp'tan geliş",
          "gelis-paylasim": "Paylaşılan sayfadan \"Siz de sorun\"", "uygulama-ici": "Uygulama içi tarayıcıda açıldı",
          "tarayicida-ac": "\"Tarayıcıda açın\""}


def today(now: float | None = None) -> str:
    return datetime.fromtimestamp(time.time() if now is None else now, TZ).strftime("%Y-%m-%d")


def is_bot(agent: str | None) -> bool:
    return not agent or bool(BOT.search(agent))


def event_name(raw: str) -> str | None:
    """S26: sayfanın gönderdiği olay adı; listede yoksa None."""
    name = (raw or "").strip()[:40]
    return name if name in EVENTS else None


def page_path(raw: str) -> str | None:
    """Çatının sayfa yolu: sorgu ve çapa atılır, "index.html" kök sayılır; tuhaf yol sayılmaz."""
    path = (raw or "").strip().split("?", 1)[0].split("#", 1)[0][:160]
    if path.endswith("/index.html"):
        path = path[:-len("index.html")]
    return path if PATH.match(path) else None


class Counter:
    def __init__(self, connect):
        """`connect()`: sohbet veritabanına bağlantı (Store'unki)."""
        self.connect = connect
        self.day = ""
        self.salt = b""
        self.seen: set[bytes] = set()
        self._write(lambda conn: conn.executescript(SCHEMA))

    def _write(self, work) -> None:
        conn = self.connect()
        try:
            with conn:
                work(conn)
        finally:
            conn.close()

    def _visitor(self, ip: str, agent: str, now: float | None) -> bytes:
        day = today(now)
        if day != self.day:                   # yeni gün: tuz ve özetler silinir
            self.day, self.salt, self.seen = day, secrets.token_bytes(16), set()
        return hashlib.sha256(self.salt + ip.encode() + b"\0" + agent.encode()).digest()[:12]

    def hit(self, page: str, ip: str, agent: str | None, now: float | None = None) -> bool:
        """Bir açılış; bot ya da geçersiz sayfa sayılmaz. Sayıldıysa True."""
        if is_bot(agent) or not page:
            return False
        visitor = self._visitor(ip, agent or "", now)
        pages = [page] + ([page.split(":", 1)[0] + ":*"] if ":" in page else [])
        rows = []
        for name in pages:
            key = name.encode() + b"\0" + visitor
            new = key not in self.seen and len(self.seen) < MAX_SEEN
            if new:
                self.seen.add(key)
            rows.append((self.day, name, int(new)))
        self._write(lambda conn: conn.executemany(UPSERT, rows))
        return True


# ---------------------------------------------------------------- rapor

def report(conn: sqlite3.Connection, days: int = 7, now: float | None = None) -> str:
    conn.executescript(SCHEMA)
    end = datetime.fromtimestamp(time.time() if now is None else now, TZ).date()
    dates = [(end - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]
    visits = {(d, p): (v, u) for d, p, v, u in conn.execute("SELECT day, page, views, uniques FROM visits WHERE day >= ?",
                                                            (dates[0],))}

    def local_day(ts: float) -> str:
        return datetime.fromtimestamp(ts, TZ).strftime("%Y-%m-%d")

    codes = {d: n for d, n in conn.execute("SELECT day, n FROM daily_codes")}     # UTC günü (adressiz sayım)
    accounts: dict[str, int] = {}
    for (created,) in conn.execute("SELECT created FROM users"):
        accounts[local_day(created)] = accounts.get(local_day(created), 0) + 1
    asked: dict[str, set] = {}
    questions: dict[str, int] = {}
    for ts, email in conn.execute("SELECT ts, email FROM usage WHERE outcome = 'done' AND ts >= ?",
                                  (datetime.fromisoformat(dates[0]).replace(tzinfo=TZ).timestamp(),)):
        d = local_day(ts)
        questions[d] = questions.get(d, 0) + 1
        asked.setdefault(d, set()).add(email)

    def cell(d: str, page: str) -> str:
        v, u = visits.get((d, page), (0, 0))
        return f"{u}/{v}" if v else "-"

    cols = [("Çatı", "cati:*"), ("Çatı ana sayfa", "cati:/"), ("Sohbet açılış", "sohbet:acilis"),
            ("Kayıt", "sohbet:kayit"), ("Giriş", "sohbet:giris"), ("Parola", "sohbet:parola")]
    head = ["Gün"] + [c for c, _ in cols] + ["Kod", "Yeni hesap", "Soran hesap", "Soru"]
    lines = ["Sayfalar: tekil/açılış (tekil yaklaşık). Kod UTC günüyle, öbürleri Türkiye saatiyle.", "",
             "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for d in dates:
        row = [d] + [cell(d, p) for _, p in cols] + [str(codes.get(d, 0)), str(accounts.get(d, 0)),
                                                      str(len(asked.get(d, ()))), str(questions.get(d, 0))]
        lines.append("| " + " | ".join(row) + " |")
    top = conn.execute("SELECT page, SUM(views) v, SUM(uniques) u FROM visits WHERE day >= ? AND page LIKE 'cati:/%' "
                       "GROUP BY page ORDER BY v DESC LIMIT 12", (dates[0],)).fetchall()
    if top:
        lines += ["", f"Çatının en çok açılan sayfaları (son {days} gün, tekil/açılış):"]
        lines += [f"- {p[5:]}: {u}/{v}" for p, v, u in top]
    # S26 (1): sohbet sayfasındaki olaylar, gün başına tekil/toplam
    shown = dates[-7:]
    lines += ["", "Sohbetteki olaylar (tekil kişi/toplam, son 7 gün):", "",
              "| Olay | " + " | ".join(d[5:] for d in shown) + " |", "|" + "---|" * (len(shown) + 1)]
    for name, label in EVENTS.items():
        lines.append(f"| {label} | " + " | ".join(cell(d, f"olay:{name}") for d in shown) + " |")
    lines += ["", answers_line(conn, dates[0]), "", returns(conn, now)]
    return "\n".join(lines)


def answers_line(conn: sqlite3.Connection, since_day: str) -> str:
    """S26 (3): "Aradığınızı buldunuz mu?" cevapları (eski 👍/👎 evet ve hayır sayılır)."""
    since = datetime.fromisoformat(since_day).replace(tzinfo=TZ).timestamp()
    got = dict(conn.execute("SELECT vote, COUNT(*) FROM feedback WHERE ts >= ? GROUP BY vote", (since,)).fetchall())
    return (f"\"Aradığınızı buldunuz mu?\" ({since_day}'den beri): evet {got.get(1, 0)}, kısmen {got.get(0, 0)}, "
            f"hayır {got.get(-1, 0)}")


def asker_days(conn: sqlite3.Connection, exclude: set[str] = frozenset()) -> dict[str, set]:
    """Hesap başına soru sorduğu günler, kullanım kaydından (saklandığı kadar geriye, 90 gün). S29: `exclude`'daki
    hesaplar (kullanıcının kendi hesapları) sayılmaz."""
    days: dict[str, set] = {}
    for ts, email in conn.execute("SELECT ts, email FROM usage WHERE outcome = 'done' AND email IS NOT NULL "
                                  "AND email NOT LIKE 'misafir%'"):
        if email in exclude:
            continue
        days.setdefault(email, set()).add(datetime.fromtimestamp(ts, TZ).date())
    return days


def returns(conn: sqlite3.Connection, now: float | None = None) -> str:
    """S26 (2): hesaplı okuyucuların geri gelişi (`asker_days`)."""
    now = time.time() if now is None else now
    days = asker_days(conn)
    today_ = datetime.fromtimestamp(now, TZ).date()
    week = timedelta(days=7)

    def pct(a: int, b: int) -> str:
        return f"%{round(100 * a / b)}" if b else "-"
    many = sum(len(d) > 1 for d in days.values())
    old = [d for d in days.values() if min(d) <= today_ - week]
    back = sum(any(x >= min(d) + week for x in d) for d in old)
    recent = [d for d in days.values() if max(d) > today_ - week]
    again = sum(min(d) <= today_ - week for d in recent)
    return "\n".join([
        "Geri gelme (yalnız hesaplı okuyucular, kullanım kaydının saklandığı 90 gün, hesapsızın kimliği ertesi gün "
        "silinir, geri gelişi ölçülmez):",
        f"- Soru soran hesap: {len(days)}, birden çok günde soran: {many} ({pct(many, len(days))})",
        f"- İlk sorusundan en az 7 gün geçmiş hesap: {len(old)}, ilk haftasından sonra yeniden soran: {back} "
        f"({pct(back, len(old))})",
        f"- Son 7 günde soran hesap: {len(recent)}, bunlardan ilk sorusu daha eski olan: {again}"])


def main() -> None:
    import argparse
    from risale_mcp import paths
    ap = argparse.ArgumentParser(description="S17.1: ziyaret sayacının raporu")
    ap.add_argument("--gun", type=int, default=7)
    ap.add_argument("--db", default=str(paths.DATA_DIR / "sohbet.db"))
    args = ap.parse_args()
    conn = sqlite3.connect(args.db)
    print(report(conn, args.gun))


if __name__ == "__main__":
    main()
