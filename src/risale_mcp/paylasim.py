"""S13.19.1: sohbetin paylaşım bağlantısı (`chat.ayinedar.org/p/<kimlik>`).

Kullanıcının kararları (2026-11-29, `PLANLAR.md` S13.19.1): büyük sohbet uygulamalarının yolu.

- **Donmuş kopya.** Okuyucu bir cevabın altındaki "Paylaş"la konuşmanın o cevaba kadarki kısmını ya da yalnız o
  cevabı paylaşır. Kopya `shares` tablosuna yazılır: konuşma sonra sürse de bağlantı değişmez. Sahibi kaldırır;
  saklanan konuşmadan paylaşıldıysa konuşma silinince, hesap silinince de gider (yabancı anahtarlar). Hesapsız
  okuyucunun bağlantısı sahipsizdir: kaldırma anahtarını tarayıcı tutar, sunucu yalnız özetini.
- **Metni sunucu verir.** Saklanan konuşmada turlar veritabanından okunur. Saklanmayan konuşmada (hesapsız okuyucu,
  saklama kapalı) cevabın bittiği anda sunucu turu imzalar (`seal`: turun JSON metni ve HMAC'i, anahtar `keys`
  tablosunda); paylaşırken tarayıcı imzalı metni olduğu gibi geri gönderir. İmzasız ya da bozuk tur kabul edilmez:
  sayfaya hiç verilmemiş bir alıntı "Âyinedâr dedi" diye paylaşılamaz.
- **Arama motorlarına kapalı** (`noindex`, `X-Robots-Tag`), seçenek yok (bir şirketin "bulunabilir yap" seçeneği
  özel konuşmaları arama sonuçlarına düşürmüştü). Sayfa yapay zekâ cevabı olduğunu söyler; "Bildir" sayacı artırır,
  ekibe haber gider; yönetici kaldırır:

    uv run --extra sohbet python -m risale_mcp.sohbet paylasim liste | kaldir <kimlik>
"""

import hashlib
import hmac
import json
import re
import secrets
import time

SEAL_VERSION = 1
MAX_BYTES = 600_000            # bir paylaşımın JSON'u (en çok 11 tur)
PER_DAY = 30                   # hesap ya da tarayıcı başına günde yeni bağlantı
NOTIFY_AT = {1, 5, 25}         # bildirim sayısı bu eşiklere gelince ekibe haber
TURN_KEYS = ("q", "markdown", "sources", "mode", "libraries", "corrected", "steps", "ts", "lang", "place")


def _key(store) -> bytes:
    rows = store._run("SELECT value FROM keys WHERE name = 'paylasim'")
    if not rows:
        store._run("INSERT OR IGNORE INTO keys (name, value) VALUES ('paylasim', ?)", (secrets.token_hex(32),))
        rows = store._run("SELECT value FROM keys WHERE name = 'paylasim'")
    return bytes.fromhex(rows[0][0])


def turn_of(question: str, done: dict, ts: float) -> dict:
    """Paylaşılan turun alanları (cevabın sayfada görünen hâli; modelin ham metni ve araç kaydı girmez)."""
    return {"q": question.strip(), "markdown": done["markdown"], "sources": done.get("sources") or [],
            "mode": done.get("mode") or "serbest", "libraries": list(done.get("libraries") or []),
            "corrected": bool(done.get("corrected")), "steps": list(done.get("steps") or []), "ts": round(ts),
            # S13.20: Türkçe olmayan cevabın dili (Kaynaklar başlığı); Türkçede alan yok, eski imzalar değişmez
            **({"lang": done["lang"]} if done.get("lang") not in (None, "tr") else {}),
            **({"place": done["place"]} if done.get("place") else {})}                      # S38: rastgele yer


def seal(store, question: str, done: dict, now: float | None = None) -> dict:
    """Cevap biterken turu imzalar: `{"seal": <JSON metni>, "sig": <HMAC>}`; tarayıcı ikisini olduğu gibi saklar."""
    payload = {"v": SEAL_VERSION, **turn_of(question, done, time.time() if now is None else now)}
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return {"seal": text, "sig": hmac.new(_key(store), text.encode(), hashlib.sha256).hexdigest()}


def opened(store, item) -> dict | None:
    """İmzası tutan turu açar; tutmayan, bozuk ya da eksik turda None."""
    if not isinstance(item, dict):
        return None
    text, sig = item.get("seal"), item.get("sig")
    if not isinstance(text, str) or not isinstance(sig, str) or len(text) > MAX_BYTES:
        return None
    want = hmac.new(_key(store), text.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, sig):
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if not isinstance(data, dict) or data.get("v") != SEAL_VERSION or not isinstance(data.get("markdown"), str):
        return None
    return {k: data.get(k) for k in TURN_KEYS}


def summary(markdown: str, n: int = 180) -> str:
    """Paylaşım kartının açıklaması: cevabın ilk düz yazısı (alıntı, ek ve numaralar atılır)."""
    text = re.sub(r":::(?:ek|yerler).*?:::", " ", markdown, flags=re.S)
    lines = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith((">", "#", "|", ":::"))]
    text = re.sub(r"\[\d+\]|\*\*|__|[*_`]", "", " ".join(lines))
    text = " ".join(text.split())
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


class Shares:
    def __init__(self, store) -> None:
        self.store = store

    def create(self, turns: list[dict], title: str, owner: str | None = None, conversation: str | None = None,
               now: float | None = None) -> dict:
        """Kopyayı yazar. Hesapta aynı kopya ikinci kez istenirse aynı bağlantı döner. Hesapsızda kaldırma anahtarı
        (`key`) yalnız bu cevapta verilir."""
        now = time.time() if now is None else now
        body = json.dumps([{k: t.get(k) for k in TURN_KEYS} for t in turns], ensure_ascii=False,
                          separators=(",", ":"))
        if not turns or len(body.encode()) > MAX_BYTES:
            raise ValueError("size")
        digest = hashlib.sha256(body.encode()).hexdigest()
        if owner:
            rows = self.store._run("SELECT id, created FROM shares WHERE owner = ? AND digest = ?", (owner, digest))
            if rows:
                return {"id": rows[0]["id"], "created": rows[0]["created"]}
        ident = secrets.token_urlsafe(9)
        key = None if owner else secrets.token_urlsafe(18)
        self.store._run("INSERT INTO shares (id, created, owner, conversation, key, digest, title, turns) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (ident, now, owner, conversation, _hash(key) if key else None, digest, title, body))
        return {"id": ident, "created": now, **({"key": key} if key else {})}

    def get(self, ident: str) -> dict | None:
        rows = self.store._run("SELECT id, created, title, turns FROM shares WHERE id = ?", (ident,))
        if not rows:
            return None
        r = rows[0]
        return {"id": r["id"], "created": r["created"], "title": r["title"], "turns": json.loads(r["turns"])}

    def exists(self, ident: str) -> bool:
        return bool(ident) and bool(self.store._run("SELECT 1 FROM shares WHERE id = ?", (ident,)))

    def listing(self, owner: str) -> list[dict]:
        rows = self.store._run("SELECT id, created, title FROM shares WHERE owner = ? ORDER BY created DESC", (owner,))
        return [dict(r) for r in rows]

    def delete(self, ident: str, owner: str | None = None, key: str | None = None) -> bool:
        """Sahibi (hesap) ya da kaldırma anahtarını bilen siler."""
        with self.store._conn() as c:
            if owner:
                return c.execute("DELETE FROM shares WHERE id = ? AND owner = ?", (ident, owner)).rowcount == 1
            if key:
                return c.execute("DELETE FROM shares WHERE id = ? AND owner IS NULL AND key = ?",
                                 (ident, _hash(key))).rowcount == 1
        return False

    def remove(self, ident: str) -> bool:
        """Yönetici: kötüye kullanılan bağlantıyı kaldırır."""
        with self.store._conn() as c:
            return c.execute("DELETE FROM shares WHERE id = ?", (ident,)).rowcount == 1

    def report(self, ident: str) -> int | None:
        rows = self.store._run("UPDATE shares SET reports = reports + 1 WHERE id = ? RETURNING reports", (ident,))
        return rows[0][0] if rows else None

    def made_today(self, owner: str, now: float | None = None) -> int:
        now = time.time() if now is None else now
        return self.store._run("SELECT COUNT(*) FROM shares WHERE owner = ? AND created >= ?",
                               (owner, now - 86400))[0][0]

    def admin_listing(self) -> list[dict]:
        rows = self.store._run("SELECT id, created, owner IS NOT NULL AS account, conversation IS NOT NULL AS stored, "
                               "reports, title FROM shares ORDER BY reports DESC, created DESC")
        return [dict(r) for r in rows]


def head(config, share: dict) -> str:
    """Paylaşılan sayfanın başlığı ve paylaşım kartı (Open Graph); arama motorlarına kapalı kalır."""
    import html
    from risale_mcp import sohbet_hesap        # paylaşım resminin sürümü (S28.5)
    from risale_mcp import dil
    first = share["turns"][0]
    title = html.escape(share["title"])
    description = html.escape(summary(share["turns"][-1]["markdown"]) or first["q"])
    card = html.escape(f"{config.site}{config.prefix}static/{sohbet_hesap.card_image()}?v={sohbet_hesap.image_version()}")
    url = html.escape(f"{config.site}{config.prefix}p/{share['id']}")
    return (f'<meta name="description" content="{description}">'
            f'<meta property="og:type" content="article"><meta property="og:locale" content="{dil.locale()}">'
            f'<meta property="og:site_name" content="{html.escape(config.name)}"><meta property="og:title" content="{title}">'
            f'<meta property="og:description" content="{description}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{card}"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">')


def data_tag(share: dict) -> str:
    """Kopyanın verisi sayfaya gömülür (yürütülmeyen JSON betiği; CSP satır içi betiği engeller, bunu değil)."""
    text = json.dumps(share, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/json" id="paylasim-veri">{text}</script>'
