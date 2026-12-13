"""S13.20: sohbet sayfasının dili (Türkçe ya da İngilizce).

Kullanıcının kararı (2026-12-13): sitelerin öbür sayfalarının İngilizcesi var, eksik kalan sohbetti; yalnız İngilizce
(Arapça arayüz E8'in yanında ayrı iş). İçerik İngilizce olmaz: alıntı Türkçe asıldan, yanında modelin damgalı
tercümesi; model cevabı sorunun dilinde yazar (`sohbet.SHAPE`).

Dil her istek için bir bağlam değişkenindedir (`LANG`); `LangMiddleware` onu sırayla şunlardan kurar: `X-Dil` başlığı
(sayfanın `fetch` istekleri), adres (`{önek}en/` İngilizce sohbet sayfası), `?dil=tr|en`, `dil` çerezi; hiçbiri yoksa
Türkçe. Adresle ya da `?dil=` ile gelen seçim çereze yazılır: giriş, kayıt, kod sayfaları ve kod e-postası o dille
açılır. Çerezi İngilizce olan okuyucu kök adrese gelince `{önek}en/`'e gönderilir (`home_redirect`); Türkçeye dönüş
`?dil=tr` ile. Çerez yalnız dil seçimini taşır (gizlilik sayfaları söyler).

Metin seçimi: Python'da `L("Türkçe", "English")`; şablonlarda (`sohbet.html`, hesap sayfalarının kalıpları)
`⟦Türkçe|English⟧` işareti, `resolve()` sayfanın diline göre çözer (`{{…}}` değil: `.format` kalıplarındaki CSS ve JS
süslü parantezleriyle karışır). JS'te `L("…", "…")` (`sohbet.js` başında).

Dile bağlı olanlar: sohbet sayfası ve hesap sayfaları, kod e-postası, durum satırları ve cevabın ekleri (dayandığı
okumalar, yer listeleri, işaretsiz söz uyarısı), hata ve hak iletileri, kip ve kütüphane adları (`kipler.ENGLISH`,
`kutuphaneler.LIBRARY_EN`; içerideki anahtar Türkçe kalır), örnek sorular (`EXAMPLES_EN`), belgeler (`en/about`,
`en/privacy`, `en/terms`). Dili belli olmayan soru sayfanın dilinde cevaplanır (`sohbet.page_language`). Arapçanın
tercümesi İngilizce sayfada İngilizceye yapılır, önbellekte ayrı (`tercume.version`). Otomatik kipin kurallarında dar
İngilizce kalıplar var (`yonlendirici`). İngilizce örnek konuşma (`ornek-konusma-en.json`) yoksa örnek ve rehber
gizlenir. Çatının kütüphane sayfasının İngilizcesi `site-ayinedar/en/library.html` (`scripts/site-uret.py`).
"""

from __future__ import annotations

import re
from contextvars import ContextVar

LANGS = ("tr", "en")
COOKIE = "dil"
COOKIE_DAYS = 365
LANG: ContextVar[str] = ContextVar("dil", default="tr")
MARK = re.compile(r"⟦([^⟦⟧|]*)\|([^⟦⟧]*)⟧")


def current() -> str:
    return LANG.get()


def en() -> bool:
    return LANG.get() == "en"


def L(tr: str, en_: str) -> str:
    """Sayfanın dilindeki metin."""
    return en_ if LANG.get() == "en" else tr


def resolve(text: str, lang: str | None = None) -> str:
    """`⟦Türkçe|English⟧` işaretlerini dile göre çözer."""
    i = 2 if (lang or LANG.get()) == "en" else 1
    return MARK.sub(lambda m: m.group(i), text)


def _cookie(headers: list[tuple[bytes, bytes]]) -> str | None:
    for k, v in headers:
        if k == b"cookie":
            for part in v.decode("latin-1").split(";"):
                name, _, value = part.strip().partition("=")
                if name == COOKIE and value in LANGS:
                    return value
    return None


def _header(headers: list[tuple[bytes, bytes]]) -> str | None:
    for k, v in headers:
        if k == b"x-dil":
            value = v.decode("latin-1").strip()
            return value if value in LANGS else None
    return None


def _query(scope) -> str | None:
    from urllib.parse import parse_qs
    value = parse_qs(scope.get("query_string", b"").decode("latin-1")).get("dil", [""])[0]
    return value if value in LANGS else None


def detect(scope, prefix: str = "/") -> tuple[str, str | None]:
    """(dil, çereze yazılacak dil ya da None)."""
    headers = scope.get("headers") or []
    path = scope.get("path", "")
    if (lang := _header(headers)) is not None:
        return lang, None
    english_page = path == f"{prefix}en" or (path.startswith(f"{prefix}en/")
                                             and not path.startswith((f"{prefix}en/privacy", f"{prefix}en/terms", f"{prefix}en/about")))
    if english_page:
        return "en", "en" if _cookie(headers) != "en" else None
    if (lang := _query(scope)) is not None:
        return lang, lang if _cookie(headers) != lang else None
    return _cookie(headers) or "tr", None


class LangMiddleware:
    """Saf ASGI (SSE cevap akışını tamponlamaz): dili bağlama koyar, gerekirse çerezi yazar."""

    def __init__(self, app, prefix: str = "/"):
        self.app = app
        self.prefix = prefix

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        lang, store = detect(scope, self.prefix)
        token = LANG.set(lang)
        if store is None:
            try:
                return await self.app(scope, receive, send)
            finally:
                LANG.reset(token)
        https = any(k == b"x-forwarded-proto" and v == b"https" for k, v in scope.get("headers") or []) \
            or scope.get("scheme") == "https"
        cookie = (f"{COOKIE}={store}; Max-Age={COOKIE_DAYS * 86400}; Path={self.prefix}; SameSite=Lax"
                  + ("; Secure" if https else ""))

        async def send_with_cookie(message):
            if message["type"] == "http.response.start":
                message = {**message, "headers": [*message.get("headers", []), (b"set-cookie", cookie.encode())]}
            await send(message)

        try:
            return await self.app(scope, receive, send_with_cookie)
        finally:
            LANG.reset(token)


def html_lang() -> str:
    return LANG.get()


def locale() -> str:
    """Tarih ve sayı biçimi için (`og:locale` gibi)."""
    return "en_US" if en() else "tr_TR"
