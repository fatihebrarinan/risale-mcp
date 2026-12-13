"""S13.20: sohbet sayfasının dili (Türkçe ya da İngilizce).

Kullanıcının kararı (2026-12-13): sitelerin öbür sayfalarının İngilizcesi var, eksik kalan sohbetti; yalnız İngilizce
(Arapça arayüz E8'in yanında ayrı iş). İçerik İngilizce olmaz: alıntı Türkçe asıldan, yanında modelin damgalı
tercümesi; model cevabı sorunun dilinde yazar (`sohbet.SHAPE`).

Dil her istek için bir bağlam değişkenindedir (`LANG`); `LangMiddleware` onu sırayla şunlardan kurar: `X-Dil` başlığı
(sayfanın `fetch` istekleri), adres (`{önek}en/` İngilizce sohbet sayfası), `?dil=tr|en`, `dil` çerezi, tarayıcının
dili (`Accept-Language`; kullanıcının kararı, 2026-12-13: temadaki "Sistem" gibi, Türkçe tarayıcıya Türkçe, başka her
dile İngilizce); hiçbiri yoksa Türkçe. Arama motoru botlarında tarayıcının dili sayılmaz (kök adres Türkçe dizine
girsin). `?dil=` ile gelen seçim çereze yazılır, `?dil=oto` çerezi siler (Ayarlar › Dil › "Tarayıcıya göre"). Adres
(`{önek}en/`) çereze yalnız tarayıcının dilinden farklıysa yazılır: tarayıcısı İngilizce olan okuyucu otomatik kipte
kalır. Giriş, kayıt, kod sayfaları ve kod e-postası da bu dille açılır. Dili İngilizce olan okuyucu kök adrese gelince
`{önek}en/`'e gönderilir (`home`); Türkçeye dönüş `?dil=tr` ile. Sayfa yanıtları `Vary: Accept-Language, Cookie`
taşır. Çerez yalnız dil seçimini taşır, tarayıcının dili saklanmaz (gizlilik sayfaları söyler).

Ortak seçim (kullanıcının kararı, 2026-12-14): `ayinedar.org` altında çerez alan adının tamamındadır
(`Domain=ayinedar.org; Path=/`), sitelerin TR/EN düğmesi de aynı çereze yazar ve sayfaların başındaki satır onu okur
(`scripts/site-uret.py` `lang_redirect`, `site/site.js`): bir yerde seçilen dil her yerde geçer, "Tarayıcıya göre"
her yerde siler. Eskiden yalnız sohbete yazılan çerez (alan adsız, `Path={önek}`) her yazışta silinir. Çerezi olan
okuyucunun sayfa yanıtında çerez ortak biçimde yeniden yazılır (aynı adlı iki çerez kalmasın: tarayıcı ikisini de
gönderir, hangisinin önce geleceği belli değildir). Öbür adreslerde (yerel geliştirme) çerez eskisi gibi yalnız sohbetin.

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
CHOSEN: ContextVar[str | None] = ContextVar("dil_secimi", default=None)   # çerezdeki seçim; None: tarayıcıya göre
AUTO = "oto"
SHARED_DOMAIN = "ayinedar.org"            # dil seçimi bu alan adının bütün sayfalarında ortak
BOT = re.compile(r"bot|crawl|spider|slurp|facebookexternalhit|embedly|preview|lighthouse", re.I)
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
    return value if value in LANGS or value == AUTO else None


def browser(headers: list[tuple[bytes, bytes]]) -> str | None:
    """Tarayıcının dili (`Accept-Language`): en yüksek ağırlıklı dil Türkçe ise tr, başka bir dilse en; başlık yoksa ya
    da istek bir arama motoru botundansa None."""
    accept = agent = ""
    for k, v in headers:
        if k == b"accept-language":
            accept = v.decode("latin-1")
        elif k == b"user-agent":
            agent = v.decode("latin-1")
    if BOT.search(agent):
        return None
    best, weight = None, -1.0
    for part in accept.split(","):
        tag, _, params = part.strip().partition(";")
        tag = tag.strip().lower()
        if not tag or tag == "*":
            continue
        q = 1.0
        for param in params.split(";"):
            name, _, value = param.strip().partition("=")
            if name == "q":
                try:
                    q = float(value)
                except ValueError:
                    q = 0.0
        if q > weight:
            best, weight = tag, q
    if best is None or weight <= 0:
        return None
    return "tr" if best.split("-")[0] == "tr" else "en"


def detect(scope, prefix: str = "/") -> tuple[str, str | None, str | None]:
    """(dil, çereze yazılacak değer ya da None, çerezdeki seçim). Çereze yazılacak değer `AUTO` ise çerez silinir."""
    headers = scope.get("headers") or []
    path = scope.get("path", "")
    cookie = _cookie(headers)
    auto = browser(headers) or "tr"
    if (lang := _header(headers)) is not None:
        return lang, None, cookie
    english_page = path == f"{prefix}en" or (path.startswith(f"{prefix}en/")
                                             and not path.startswith((f"{prefix}en/privacy", f"{prefix}en/terms", f"{prefix}en/about")))
    if english_page:      # çereze yalnız tarayıcının dilinden farklıysa (tarayıcısı İngilizce olan otomatikte kalır)
        if cookie == "en":
            return "en", None, "en"
        if auto == "en":
            return "en", AUTO if cookie else None, None
        return "en", "en", "en"
    if (lang := _query(scope)) is not None:
        if lang == AUTO:
            return auto, AUTO if cookie else None, None
        return lang, lang if cookie != lang else None, lang
    return cookie or auto, None, cookie


def _host(headers: list[tuple[bytes, bytes]]) -> str:
    for k, v in headers:
        if k == b"host":
            return v.decode("latin-1").split(":")[0].strip().lower()
    return ""


def shared(headers: list[tuple[bytes, bytes]]) -> bool:
    host = _host(headers)
    return host == SHARED_DOMAIN or host.endswith("." + SHARED_DOMAIN)


def set_cookies(value: str | None, prefix: str, https: bool, common: bool) -> list[str]:
    """Dil çerezinin `Set-Cookie` satırları: `value` None ise silinir. Ortak adreste çerez alan adının tamamına yazılır
    ve sohbetin eski, alan adsız çerezi silinir."""
    secure = "; Secure" if https else ""
    age = 0 if value is None else COOKIE_DAYS * 86400
    if not common:
        return [f"{COOKIE}={value or ''}; Max-Age={age}; Path={prefix}; SameSite=Lax{secure}"]
    return [f"{COOKIE}=; Max-Age=0; Path={prefix}; SameSite=Lax{secure}",
            f"{COOKIE}={value or ''}; Max-Age={age}; Domain={SHARED_DOMAIN}; Path=/; SameSite=Lax{secure}"]


class LangMiddleware:
    """Saf ASGI (SSE cevap akışını tamponlamaz): dili bağlama koyar, gerekirse çerezi yazar."""

    def __init__(self, app, prefix: str = "/"):
        self.app = app
        self.prefix = prefix

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        lang, store, chosen = detect(scope, self.prefix)
        token, token_chosen = LANG.set(lang), CHOSEN.set(chosen)
        request = scope.get("headers") or []
        https = any(k == b"x-forwarded-proto" and v == b"https" for k, v in request) or scope.get("scheme") == "https"
        common = shared(request)
        extra = []
        if store is not None:
            extra = set_cookies(None if store == AUTO else store, self.prefix, https, common)
        elif common and chosen is not None:
            # çerezi olan okuyucu: sayfa yanıtında ortak biçimde yeniden yazılır (eski, yalnız sohbete ait çerez gider)
            extra = None

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                html = any(k.lower() == b"content-type" and v.startswith(b"text/html") for k, v in headers)
                vary = [(b"vary", b"Accept-Language, Cookie")] if html else []     # sayfa dile göre değişir
                cookies = extra if extra is not None else (set_cookies(chosen, self.prefix, https, common) if html else [])
                new = [(b"set-cookie", c.encode()) for c in cookies]
                if new or vary:
                    message = {**message, "headers": [*headers, *new, *vary]}
            await send(message)

        try:
            return await self.app(scope, receive, send_with_headers)
        finally:
            LANG.reset(token)
            CHOSEN.reset(token_chosen)


def choice_links(prefix: str) -> str:
    """Ayarlar › Dil: "Tarayıcıya göre · Türkçe · English"; seçili olan `aria-current` taşır (temadaki "Sistem" gibi)."""
    import html
    p = html.escape(prefix)
    chosen = CHOSEN.get()
    current = lambda value: ' aria-current="true"' if chosen == value else ""   # noqa: E731
    return (f'<a href="{p}?dil={AUTO}"{current(None)}>{L("Tarayıcıya göre", "Browser language")}</a>'
            f'<a href="{p}?dil=tr"{current("tr")} lang="tr">Türkçe</a>'
            f'<a href="{p}en/"{current("en")} lang="en">English</a>')


def html_lang() -> str:
    return LANG.get()


def locale() -> str:
    """Tarih ve sayı biçimi için (`og:locale` gibi)."""
    return "en_US" if en() else "tr_TR"
