"""S30.1: telefon uygulamasının API'si (`{önek}api/v1/…`). Sözleşme `docs/s30-uygulama-plani.md`.

**Kural ve kota tek yerdedir.** Buradaki uçlar soru, konuşma, metin, tercüme ve paylaşım için sitenin işleyicilerini
çağırır (`sohbet.routes` › `home.handlers`): isteği onların biçimine çevirir (`_inner`: Bearer anahtarı çerez yerine
geçer, `ayinedar.app` işareti konur), yanıtı sözleşmenin biçimine. Cevap bloklara `bloklar.py`'de çevrilir.

- **Uyum:** v1'de alan silinmez, anlamı değişmez, yalnız eklenir (`tests/test_sohbet_v1.py` alanları kilitler).
  Mağazadaki eski sürümler aylarca yaşar. Bozan değişiklik v2'dir. Uygulama sürümünü `X-Ayinedar-App: android/1.0.0`
  ile söyler, `SOHBET_APP_MIN`'den eskiyse her uç 426 `upgrade` döner (`config` hariç).
- **Hata:** `{"error": {"code", "message"}}`; uygulama koda bakar, ileti okuyucuya gösterilir. Kodlar `CODES`.
- **Kimlik:** `Authorization: Bearer <anahtar>`. Hesabın anahtarı `sessions`'ta özetiyle durur (90 gün, kullandıkça
  uzar), hesapsızınki (`misafir.…`) sunucunun imzasını taşır, saklanmaz. Çerez okunmaz (siteler arası istek sahteciliği
  olmaz).
- **Google girişi:** belirteci istemci getirir, imzası denetlenir (`sohbet_hesap.google_app_email`); nonce sunucudan,
  bir kez kullanılır. iPhone'da Google'ın iOS istemcisi (`google_client_id_ios`) ve Apple ile giriş (`apple_sign_in`,
  `sohbet_hesap.apple_person`; S31.3). İkisi de sunucuda ayarlanmadıysa uygulama düğmeyi göstermez.
- **Yapay zekâ izni** (`ai_notice`; App Store kuralı 5.1.2(i), S31.2): iPhone ilk sorudan önce sorunun kime gittiğini
  söyler, onay alır. Metin sunucudadır, sağlayıcı değişince `AI_NOTICE_V` artar ve onay yeniden istenir.
- **Akış** (`ask`, `ask/stream?from=N`): `job`, `status`, `block` (`i`, `count`, `block`), `reset`, `done`, `error`.
  Her olayın `id`'si işin iç olay sırasıdır: kopan bağlantı `from` ile döner, önce `reset` ve blokların o anki hâli
  gelir. 15 saniyelik sessizlikte yorum satırı gider (mobil ağ bağlantıyı kapatmasın).
- **Cevap "aldım" denince silinir** (`ask/received`, `job` olayının `id`'siyle), yazılınca değil: arkaya geçen
  telefonun bağlantısına yazılan cevap ulaşmamış olabilir (S30.5, kullanıcının telefonunda görüldü). Denmezse
  en çok `sohbet.JOB_KEEP` bellekte bekler.
- **Saklanmayan konuşma** (hesapsız ya da saklama kapalı): cevapla gelen `turn` telefonda durur, uygulama içine bakmaz;
  devam sorusunda (`turns`), paylaşmada, geri bildirimde ve bildirmede geri gönderilir (imzalı, `paylasim.seal`).
- **Bildirme** (`report`; Google Play'in yapay zekâ içeriği şartı): soru ve cevap `reports`'a yazılır, ekibe yalnız
  sayısı bildirilir; okuma `sohbet_v1 bildirilenler`.

    uv run --extra sohbet python -m risale_mcp.sohbet_v1 bildirilenler [--days 30]
"""

from __future__ import annotations

import argparse
import asyncio
import functools
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from urllib.parse import urlencode

from risale_mcp import bloklar, paylasim, sohbet_hesap, tercume
from risale_mcp.dil import L

CODES = ("signed_out", "invalid", "not_found", "busy", "quota", "guest_quota", "budget", "limit", "refused", "upgrade",
         "exists", "missing", "too_soon", "mail", "wrong_password", "server")
BY_STATUS = {400: "invalid", 401: "signed_out", 404: "not_found", 415: "invalid", 429: "limit"}
REASONS = ("offensive", "wrong_source", "wrong_content", "other")
MAX_BODY = 2_000_000                    # saklanmayan konuşmanın turları geri gelir
BLOCK_EVERY = 0.25                      # akışta blok yenileme aralığı, sn
PING = 15                               # sn
NONCE_MINUTES = 10
AI_NOTICE_V = 1                         # sorunun gittiği sağlayıcı değişince artar (gizlilik sayfasıyla birlikte)
GUEST_PREFIX = "misafir."
REPORTS_PER_DAY = 20
GUESTS_PER_HOUR = 60                    # bağlantı başına yeni hesapsız anahtar
LIBS = ("tefsir", "hadis", "klasik")


def ai_notice() -> str:
    """Okuyucunun onayladığı söz (S31.2). Adı geçenler gizlilik sayfasındakilerdir (`tests/test_sohbet_v1.py`)."""
    return L("Cevabı yapay zekâ yazar. Bunun için sorunuz ve bu konuşmadaki önceki sorularla cevaplar OpenRouter (ABD) üzerinden "
             "modeli çalıştıran DeepInfra'ya ya da Pareto Inference'a (ABD) gönderilir. Eserlerde anlama göre arama yapılırsa arama "
             "ifadesi Voyage AI'a gider. Adınız ve e-posta adresiniz gönderilmez. Sorunuza kişisel bilgi yazmayın.",
             "Answers are written by AI. For this, your question and the earlier questions and answers in this conversation are sent "
             "through OpenRouter (United States) to DeepInfra or Pareto Inference (United States), which run the model. When the works "
             "are searched by meaning, the search phrase goes to Voyage AI. Your name and e-mail address are not sent. Do not put "
             "personal information in your question.")


class Fail(Exception):
    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


# ------------------------------------------------------------ hesapsız anahtar

def _secret(store) -> bytes:
    return hashlib.sha256(b"uygulama:" + paylasim._key(store)).digest()


def new_guest(store) -> str:
    ident = secrets.token_urlsafe(24)
    return f"{GUEST_PREFIX}{ident}.{hmac.new(_secret(store), ident.encode(), hashlib.sha256).hexdigest()[:32]}"


def guest_ident(store, token: str) -> str | None:
    """İmzası tutan anahtarın kimliği (sitedeki misafir çerezinin karşılığı)."""
    if not token.startswith(GUEST_PREFIX):
        return None
    ident, _, sig = token[len(GUEST_PREFIX):].partition(".")
    want = hmac.new(_secret(store), ident.encode(), hashlib.sha256).hexdigest()[:32]
    return ident if ident and hmac.compare_digest(want.encode(), sig.encode()) else None


# ------------------------------------------------------------ yanıtların biçimi

def answer(turn: dict) -> dict:
    """Bir turun cevabı (saklanan tur ya da `done`)."""
    return {**bloklar.convert(turn["markdown"], turn.get("sources") or [], turn.get("lang") or "tr"),
            "mode": turn.get("mode") or "serbest",
            "steps": [s if isinstance(s, str) else str(s.get("text") or "") for s in turn.get("steps") or []],
            "corrected": bool(turn.get("corrected"))}


def _full(lib: str, ident: str | None) -> str | None:
    """Öbür kütüphanenin cümlesi önekli kimlikle gider: uygulama onu olduğu gibi geri gönderir."""
    return f"{lib}:{ident}" if ident and lib in LIBS and not ident.startswith(f"{lib}:") else ident


def sentence(s: dict, lib: str, ready: dict | None = None) -> dict:
    text, script = bloklar.script_of(s.get("text") or "", lib)
    marks, at, spans = s.get("marks") or [], 0, []
    for a, b in marks:                                          # konkordans: kelimeler işaretli
        if a >= at:
            spans += [{"t": s["text"][at:a]}] if a > at else []
            spans.append({"t": s["text"][a:b], "mark": True})
            at = b
    if spans and at < len(s["text"]):
        spans.append({"t": s["text"][at:]})
    notes: dict[str, dict] = {}
    for h in s.get("hasiye") or []:                             # `…/h2/c003`, `…/s1/c001`: her hâşiye bir kutu
        key = re.sub(r"/c\d{3,}$", "", str(h.get("id") or ""))
        note = notes.setdefault(key, {"commentary": bool(re.search(r"/s\d+$", key)), "text": "", "target": False})
        note["text"] = f"{note['text']} {h.get('text') or ''}".strip()
        note["target"] = note["target"] or bool(h.get("target"))
    several = sum(not n["commentary"] for n in notes.values()) > 1
    for key, note in notes.items():
        n = (re.search(r"(\d+)$", key) or [""])[0]
        note["label"] = (L("Şerh", "Commentary") if note["commentary"]
                         else L("Hâşiye", "Footnote") + (f" {n}" if several else ""))
    refs = []
    for r in s.get("refs") or []:
        meal = f"{L('nâşirin meali', 'publisher translation')}: {r['meal']}" if r.get("meal") else ""
        if line := " · ".join(x for x in (r.get("line"), meal) if x):
            refs.append(line)
    out = {"id": _full(lib, s.get("id")), "text": text, "script": script, "target": bool(s.get("target")),
           "translatable": lib != "kuran" and tercume.translatable(s.get("text") or "")}
    if s.get("p"):
        out["paragraph"] = s["p"]
    if s.get("heading"):
        out["heading"] = " › ".join(s["heading"])
    if spans:
        out["spans"] = spans
    if refs:
        out["refs"] = refs
    if notes:
        out["notes"] = list(notes.values())
    if ready and s.get("id") in ready:
        out["translation"] = {"by": "ai", "label": tercume.label(), "text": ready[s["id"]]}
    return out


def passage(data: dict, lib: str) -> dict:
    ready = data.get("translations") or {}
    pub = data.get("published")
    return {"ref": data.get("section_ref") or "", "layer": lib,
            "sentences": [sentence(s, lib, ready) for s in data.get("sentences") or []],
            "more_before": bool(data.get("more_before")), "more_after": bool(data.get("more_after")),
            **({"note": data["note"]} if data.get("note") else {}),
            **({"published": {"id": pub.get("id"), "ref": pub.get("ref")}} if pub else {})}


# ------------------------------------------------------------ akış

def sse(event: str, data: dict, ident: int | None = None) -> str:
    return (f"id: {ident}\n" if ident is not None else "") + f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


class Stream:
    """İşin olaylarını (sitenin SSE satırları) v1 olaylarına çevirir."""

    def __init__(self) -> None:
        self.text, self.marks, self.verses, self.sent = "", {}, {}, []
        self.last, self.dirty = 0.0, False

    def clear(self) -> None:
        self.text, self.marks, self.verses, self.sent, self.dirty = "", {}, {}, [], False

    def current(self) -> list[tuple[str, dict]]:
        """Değişen bloklar."""
        now = bloklar.draft(self.text, self.marks, self.verses)
        out = [("block", {"i": i, "count": len(now), "block": b}) for i, b in enumerate(now)
               if i >= len(self.sent) or self.sent[i] != b]
        if len(now) < len(self.sent) and not out and now:         # kuyruktaki blok birleşti: sayı değişti
            out = [("block", {"i": len(now) - 1, "count": len(now), "block": now[-1]})]
        self.sent, self.dirty, self.last = now, False, time.monotonic()
        return out

    def feed(self, event: str, data: dict) -> list[tuple[str, dict]]:
        if event == "delta":
            self.text += data["text"]
            self.dirty = True
            return self.current() if time.monotonic() - self.last >= BLOCK_EVERY else []
        if event == "source":
            self.marks[data["mark"]] = data
            self.dirty = True
            return []
        if event == "verse":
            self.verses[data["id"]] = data["markdown"]
            self.dirty = True
            return []
        out = self.current() if self.dirty else []
        if event == "status":
            return [*out, ("status", {"text": data.get("text") or "", "step": bool(data.get("step"))})]
        if event in ("clear", "restart"):
            had = bool(self.text)
            self.clear()
            return ([("reset", {})] if had else []) + (
                [("status", {"text": data["text"], "step": False})] if data.get("text") else [])
        if event == "error":
            return [("error", {"code": data.get("code") or "server", "message": data.get("message") or ""})]
        if event == "done":
            return [("done", finished(data))]
        return out


def finished(done: dict) -> dict:
    out = answer(done)
    if done.get("remaining") is not None:
        out["remaining"] = done["remaining"]
    if done.get("conversation"):
        out["conversation"], out["n"] = done["conversation"], done["n"]
    elif done.get("seal"):
        out["turn"] = {"seal": done["seal"], "sig": done["sig"], "a": done.get("raw") or "", "r": done.get("reads") or []}
    return out


def _parse(line: str) -> tuple[str, dict]:
    head, body = line.split("\n", 1)
    return head.removeprefix("event: "), json.loads(body.removeprefix("data: ").strip())


async def follow(job, start: int = 0):
    """İşin v1 akışı. `start` > 0: kopan bağlantı; önce o ana kadarki durum, sonra yeni olaylar."""
    stream, i = Stream(), 0
    yield sse("job", {"id": job.id, "question": job.question, "conversation": job.conversation, "mode": job.mode})
    events = job.follow(0)
    pending = None
    behind = min(max(0, start), len(job.events))
    try:
        while True:
            pending = pending or asyncio.ensure_future(anext(events, None))
            ready, _ = await asyncio.wait({pending}, timeout=PING)
            if not ready:
                if stream.dirty:
                    for event, data in stream.current():
                        yield sse(event, data, i)
                yield ": ping\n\n"
                continue
            line, pending = pending.result(), None
            if line is None:
                return
            i += 1
            event, data = _parse(line)
            out = stream.feed(event, data)
            if i < behind and event not in ("done", "error"):
                continue                                         # uygulamanın gördüğü olaylar yeniden oynatılır, gönderilmez
            if start and i >= behind and behind:
                behind = 0
                if event not in ("done", "error"):
                    stream.sent = []
                    out = [("reset", {}), *stream.current(), *[x for x in out if x[0] == "status"]]
            for name, payload in out:
                yield sse(name, payload, i)
    finally:
        if pending:
            pending.cancel()


# ------------------------------------------------------------ sayfanın örnek soruları

@functools.lru_cache(maxsize=4)
def examples(name: str = "EXAMPLES_GENERAL") -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Örnek sorular tek yerdedir (`sohbet.js`); biçimi `[["tür", ["soru", …]], …]`."""
    js = (sohbet_hesap.ASSETS / "sohbet.js").read_text(encoding="utf-8")
    m = re.search(rf"^const {name} = (\[.*?^\]);", js, re.S | re.M)
    body = re.sub(r"^\s*//.*$", "", m[1], flags=re.M)
    data = json.loads(re.sub(r",(\s*[\]}])", r"\1", body))
    return tuple((label, tuple(questions)) for label, questions in data)


def version(text: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", text)[:3])


# ------------------------------------------------------------ uçlar

def routes(chat, store, config, handlers: dict, codes) -> list:
    from starlette.requests import Request
    from starlette.responses import JSONResponse, Response, StreamingResponse
    from starlette.routing import Route
    from risale_mcp import kipler, sohbet

    base = f"{config.prefix}api/v1/"
    headers = {"Cache-Control": "no-store"}
    convs = handlers["conversations"]
    nonces: dict[str, float] = {}
    guests = sohbet_hesap.IpLimiter(GUESTS_PER_HOUR)

    def reply(data: dict, status: int = 200) -> JSONResponse:
        return JSONResponse(data, status_code=status, headers=headers)

    def bearer(request: Request) -> str:
        kind, _, token = request.headers.get("authorization", "").partition(" ")
        return token.strip()[:200] if kind.lower() == "bearer" else ""

    async def body_of(request: Request) -> dict:
        if not request.headers.get("content-type", "").startswith("application/json"):
            raise Fail("invalid", L("geçersiz istek", "invalid request"), 415)
        size, parts = 0, []
        async for part in request.stream():
            size += len(part)
            if size > MAX_BODY:
                raise Fail("invalid", L("İstek çok büyük.", "The request is too large."), 413)
            parts.append(part)
        try:
            body = json.loads(b"".join(parts) or b"{}")
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise Fail("invalid", L("geçersiz istek", "invalid request"))
        return body

    def text_of(body: dict, key: str, limit: int) -> str:
        value = body.get(key)
        return value[:limit] if isinstance(value, str) else ""

    def _inner(request: Request, query: dict | None = None, body: dict | None = None) -> Request:
        """Aynı istek, sitenin işleyicisinin okuyacağı biçimde."""
        token = bearer(request)
        cookie = ""
        if ident := guest_ident(store, token):
            cookie = f"{sohbet.GUEST_COOKIE}={ident}"
        elif re.fullmatch(r"[A-Za-z0-9_-]{20,100}", token):
            cookie = f"{sohbet_hesap.COOKIE}={token}"
        raw = json.dumps(body or {}).encode()
        scope = {**request.scope, "ayinedar.app": True,
                 "query_string": urlencode({k: v for k, v in (query or {}).items() if v not in (None, "")}).encode(),
                 "headers": [(k, v) for k, v in request.scope["headers"]
                             if k not in (b"cookie", b"authorization", b"content-type", b"content-length")]
                 + [(b"content-type", b"application/json")] + ([(b"cookie", cookie.encode())] if cookie else [])}
        for cached in ("state",):
            scope.pop(cached, None)

        async def receive():
            return {"type": "http.request", "body": raw, "more_body": False}
        return Request(scope, receive)

    def failed(response) -> Fail:
        try:
            data = json.loads(response.body)
        except ValueError:
            data = {}
        code = data.get("code") or BY_STATUS.get(response.status_code, "server")
        return Fail(code, str(data.get("error") or L("Bir hata oldu.", "Something went wrong.")), response.status_code)

    async def call(name: str, request: Request, query: dict | None = None, body: dict | None = None) -> dict:
        response = await handlers[name](_inner(request, query, body))
        if response.status_code >= 400:
            raise failed(response)
        return json.loads(response.body)

    def account(request: Request) -> str:
        email = handlers["user"](_inner(request))
        if not email:
            raise Fail("signed_out", L("Oturumunuz kapanmış, yeniden giriş yapın.", "You have been signed out. Please sign in again."), 401)
        return email

    def reader(request: Request) -> str:
        who = handlers["actor"](_inner(request))
        if not who:
            raise Fail("signed_out", L("Oturumunuz kapanmış, yeniden giriş yapın.", "You have been signed out. Please sign in again."), 401)
        return who

    def seals(body: dict) -> list[dict]:
        turns = body.get("turns") if isinstance(body.get("turns"), list) else []
        return [t for t in turns if isinstance(t, dict)][:sohbet.MAX_TURNS + 1]

    def chosen_turn(request: Request, body: dict) -> dict:
        """Geri bildirimin ve bildirmenin konusu olan cevap: saklanan konuşmadan ya da imzalı turdan. Uygulamanın
        yazdığı metne güvenilmez."""
        if isinstance(body.get("conversation"), str) and isinstance(body.get("n"), int):
            found = convs.turns(account(request), body["conversation"][:64]) or []
            turn = next((t for t in found if t["n"] == body["n"]), None)
        else:
            turn = paylasim.opened(store, body.get("turn"))
        if not turn:
            raise Fail("not_found", L("Bu cevap bulunamadı.", "This answer was not found."), 404)
        return turn

    # -------------------------------------------------------- genel

    async def configuration(request: Request):
        page = config.site + config.prefix
        name = ("EXAMPLES_GENERAL" if chat.settings.general else "EXAMPLES") + L("", "_EN")
        return reply({"v": 1, "min_version": os.environ.get("SOHBET_APP_MIN", "0"),
                      "notice": os.environ.get("SOHBET_APP_DUYURU") or None,
                      "google_client_id": config.google_id or None, "support": config.support,
                      "google_client_id_ios": config.google_ios_id or None, "apple_sign_in": config.apple,
                      "ai_notice": {"v": AI_NOTICE_V, "text": ai_notice()},
                      "links": {"privacy": page + L("gizlilik", "en/privacy"), "terms": page + L("sartlar", "en/terms"),
                                "about": page + L("hakkinda", "en/about"),
                                "delete_account": f"{page}hesap"},
                      "max_question": sohbet.MAX_QUESTION, "max_turns": sohbet.MAX_TURNS,
                      "min_password": sohbet_hesap.MIN_PASSWORD, "report_reasons": list(REASONS),
                      "libraries": [{"id": x["id"], "title": x["title"], "hint": x["hint"]} for x in chat.libraries.public()],
                      "examples": [{"title": t, "questions": list(q)} for t, q in examples(name)]})

    async def guest(request: Request):
        if not guests.allow(handlers["client_ip"](request)):
            raise Fail("limit", L("Bu bağlantıdan çok istek geldi. Biraz sonra yeniden deneyin ya da hesap açın.",
                                  "Too many requests came from this connection. Try again later or open an account."), 429)
        return reply({"token": new_guest(store)})

    # -------------------------------------------------------- giriş

    def session(email: str) -> JSONResponse:
        return reply({"token": store.open_session(email, app=True), "email": sohbet_hesap.norm_email(email)})

    def new_nonce(ready: bool, who: str) -> JSONResponse:
        now = time.time()
        for k in [k for k, t in nonces.items() if t < now - NONCE_MINUTES * 60]:
            del nonces[k]
        if not ready or len(nonces) > 5000:
            raise Fail("server", L(f"{who} ile giriş şu an yapılamıyor.", f"Signing in with {who} is not possible right now."), 503)
        nonce = secrets.token_urlsafe(24)
        nonces[nonce] = now
        return reply({"nonce": nonce})

    def use_nonce(body: dict, who: str) -> str:
        nonce = text_of(body, "nonce", 100)
        if nonces.pop(nonce, 0) < time.time() - NONCE_MINUTES * 60:
            raise Fail("invalid", L(f"{who} ile girişin süresi doldu. Yeniden deneyin.", f"Signing in with {who} timed out. Try again."))
        return nonce

    async def google_nonce(request: Request):
        return new_nonce(bool(config.google_id), "Google")

    async def apple_nonce(request: Request):
        return new_nonce(config.apple, "Apple")

    async def google(request: Request):
        body = await body_of(request)
        nonce = use_nonce(body, "Google")
        try:
            email = await asyncio.to_thread(sohbet_hesap.google_app_email, config, text_of(body, "id_token", 5000), nonce)
        except sohbet_hesap.Refused as e:
            raise Fail("refused", str(e), 401) from None
        store.google_login(email)
        return session(email)

    async def apple(request: Request):
        body = await body_of(request)
        nonce = use_nonce(body, "Apple")
        token, code_ = text_of(body, "identity_token", 5000), text_of(body, "code", 1000)
        try:
            sub, email = await asyncio.to_thread(sohbet_hesap.apple_person, config, token, nonce)
            refresh = await asyncio.to_thread(sohbet_hesap.apple_refresh, config, code_)
            email = store.apple_login(sub, email, refresh)
        except sohbet_hesap.Refused as e:
            raise Fail("refused", str(e), 401) from None
        return session(email)

    async def login(request: Request):
        body = await body_of(request)
        email = text_of(body, "email", 200)
        ok, error = await asyncio.to_thread(store.login, email, text_of(body, "password", 1000))
        if not ok:
            raise Fail("wrong_password", error, 401)
        return session(email)

    async def code(request: Request):
        body = await body_of(request)
        purpose = body.get("purpose")
        if purpose not in ("register", "reset"):
            raise Fail("invalid", L("geçersiz istek", "invalid request"))
        try:
            token = await codes.send(sohbet_hesap.norm_email(text_of(body, "email", 200)), purpose == "reset",
                                     handlers["client_ip"](request))
        except sohbet_hesap.CodeRefused as e:
            kind, status = {"invalid_email": ("invalid", 400), "exists": ("exists", 409), "missing": ("missing", 404),
                            "too_soon": ("too_soon", 429), "mail": ("mail", 502)}.get(e.reason, ("limit", 429))
            raise Fail(kind, str(e), status) from None
        return reply({"sent": True, "delivery": token or None, "minutes": sohbet_hesap.CODE_MINUTES})

    async def delivery(request: Request):
        return reply(await codes.status(request.query_params.get("delivery", "")))

    async def redeem(request: Request):
        body = await body_of(request)
        email = sohbet_hesap.norm_email(text_of(body, "email", 200))
        try:
            await asyncio.to_thread(store.redeem, email, text_of(body, "code", 20), text_of(body, "password", 1000))
        except sohbet_hesap.Refused as e:
            raise Fail("refused", str(e)) from None
        return session(email)

    async def logout(request: Request):
        store.close_session(bearer(request))
        return reply({"ok": True})

    # -------------------------------------------------------- hesap

    async def me(request: Request):
        data = await call("status", request)
        if data.get("guest"):                                    # hak sayısı hesapsıza söylenmez (kullanıcının kararı)
            return reply({"guest": True, "keep": False})
        return reply({"guest": False, "email": data["email"], "keep": data["keep"], "remaining": data["remaining"],
                      "questions": data["questions"], "has_password": store.has_password(data["email"])})

    async def settings(request: Request):
        body = await body_of(request)
        return reply({"keep": (await call("settings", request, body={"keep": body.get("keep")}))["keep"]})

    async def delete(request: Request):
        """Hesabı siler; onay sitedeki gibi parolayla, parolasız hesapta adresi yazarak."""
        email, body = account(request), await body_of(request)
        if store.has_password(email):
            ok, error = await asyncio.to_thread(store.login, email, text_of(body, "password", 1000))
        else:
            ok = sohbet_hesap.norm_email(text_of(body, "email", 200)) == email
            error = L("Yazdığınız adres bu hesabın adresi değil.", "The address you wrote is not this account's address.")
        if not ok:
            raise Fail("wrong_password", error, 403)
        await asyncio.to_thread(sohbet_hesap.close_account, store, config, email)
        return reply({"ok": True})

    # -------------------------------------------------------- soru

    def streaming(job, start: int) -> StreamingResponse:
        return StreamingResponse(follow(job, start), media_type="text/event-stream", headers={**headers, "X-Accel-Buffering": "no"})

    async def ask(request: Request):
        body = await body_of(request)
        libraries = body.get("libraries")
        inner = {"question": text_of(body, "question", sohbet.MAX_QUESTION + 1),
                 "mode": body.get("mode") if isinstance(body.get("mode"), str) else kipler.AUTO,
                 "libraries": libraries if isinstance(libraries, list) else list(chat.libraries.available()),
                 "length": sohbet.DETAILED if body.get("length") == "detailed" else None}
        if isinstance(body.get("conversation"), str):
            inner["conversation"] = body["conversation"]
        else:
            opened = [(paylasim.opened(store, t), t) for t in seals(body)]
            if any(t is None for t, _ in opened):
                raise Fail("invalid", L("Bu konuşma sürdürülemiyor, yeni bir konuşma başlatın.",
                                        "This conversation cannot be continued. Please start a new one."))
            inner["history"] = [{"q": t["q"], "a": raw.get("a"), "r": raw.get("r")} for t, raw in opened]
        started = await handlers["start"](_inner(request, body=inner))
        if isinstance(started, Response):
            raise failed(started)
        return streaming(started[1], 0)

    async def stream(request: Request):
        who = reader(request)
        job = handlers["waiting"](who, True)
        if job is None:
            return Response(status_code=204, headers=headers)
        after = request.query_params.get("from") or request.headers.get("last-event-id") or "0"
        return streaming(job, int(after) if after.isdecimal() and len(after) < 9 else 0)

    async def received(request: Request):
        """Uygulama cevabın tamamını aldı: bellekten silinir."""
        who, body = reader(request), await body_of(request)
        handlers["delivered"](who, True, body.get("job"))
        return reply({"ok": True})

    # -------------------------------------------------------- konuşmalar

    async def conversations(request: Request):
        return reply({"conversations": (await call("listing", request))["conversations"]})

    async def conversation(request: Request):
        found = await call("conversation", request, {"id": request.query_params.get("id", "")})
        return reply({"id": found["id"], "title": found["title"], "turns": [
            {"n": t["n"], "ts": t["ts"], "question": t["q"], "feedback": t["feedback"], "answer": answer(t),
             # S32: okuyucunun kendi geri bildirimi, sonradan değiştirebilsin
             **({"feedback_id": t["fid"], "note": t["fnote"], "shared": t["fshare"]} if t.get("fid") else {})}
            for t in found["turns"]]})

    async def rename(request: Request):
        body = await body_of(request)
        await call("rename", request, body={"id": body.get("id"), "title": body.get("title")})
        return reply({"ok": True})

    async def remove(request: Request):
        body = await body_of(request)
        done = await call("remove", request, body={"all": True} if body.get("all") is True else {"id": body.get("id")})
        return reply({"ok": True, "deleted": done["deleted"]})

    # -------------------------------------------------------- kaynaklar

    def on(value: str | None) -> str:
        return "1" if value == "1" else ""

    async def text(request: Request):
        q = request.query_params
        ident = q.get("id", "")
        data = await call("text", request, {"id": ident, "yon": {"after": "sonra", "before": "once"}.get(q.get("dir", ""), q.get("dir")),
                                            "tr": on(q.get("translations"))})
        lib = ident.split(":", 1)[0] if ident.startswith(("kuran:", *(f"{x}:" for x in LIBS))) else "risale"
        return reply(passage(data, lib))

    async def places(request: Request):
        q = request.query_params
        lib = q.get("layer", "")
        data = await call("places", request, {"lib": lib, "id": q.get("ids"), "q": q.get("query"), "closest": q.get("closest"),
                                              "verse": q.get("verse"), "tr": on(q.get("translations"))})
        ready = data.get("translations") or {}
        return reply({"layer": lib, "groups": [
            {"id": g.get("id"), "ref": g.get("ref") or g.get("id") or "", "more": bool(g.get("more")),
             "sentences": [sentence(s, lib, ready) for s in g.get("sentences") or []]}
            for g in data.get("groups") or [] if g.get("sentences")],
            "closest": [sentence(s, lib, ready) for s in data.get("closest") or []],
            **({"verse": passage(data["verse"], "kuran")} if data.get("verse") else {})})

    async def translate(request: Request):
        """Önekli cümle kimlikleri (metnin `id`'leri); hepsi bir kütüphaneden."""
        ids = (await body_of(request)).get("ids")
        if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
            raise Fail("invalid", L("geçersiz istek", "invalid request"))
        split = [i.split(":", 1) if i.startswith(tuple(f"{x}:" for x in LIBS)) else ["risale", i] for i in ids]
        if len({lib for lib, _ in split}) > 1:
            raise Fail("invalid", L("geçersiz istek", "invalid request"))
        lib = split[0][0]
        data = await call("translate", request, body={"lib": lib, "ids": [i for _, i in split]})
        return reply({"translations": [{"id": _full(lib, t["id"]), "by": "ai", "label": data.get("label") or tercume.label(),
                                        "text": t["text"]} for t in data.get("translations") or []],
                      "partial": bool(data.get("partial"))})

    # -------------------------------------------------------- paylaşım, geri bildirim, bildirme

    async def share(request: Request):
        body = await body_of(request)
        scope = {"conversation": "konusma", "answer": "cevap"}.get(str(body.get("scope")))
        inner = {"scope": scope, "conversation": body.get("conversation"), "n": body.get("n"),
                 "turns": [{"seal": t.get("seal"), "sig": t.get("sig")} for t in seals(body)]}
        made = await call("share", request, body=inner)
        return reply({"id": made["id"], "url": made["url"], "created": made["created"],
                      **({"key": made["key"]} if made.get("key") else {})})

    async def unshare(request: Request):
        body = await body_of(request)
        await call("unshare", request, body={"id": body.get("id"), "key": body.get("key")})
        return reply({"ok": True})

    async def shares(request: Request):
        return reply({"shares": (await call("shares", request))["shares"]})

    async def feedback(request: Request):
        """Soru ve cevap yalnız `share` ile gider; metni sunucu kendi kaydından yazar."""
        body = await body_of(request)
        inner = {k: body[k] for k in ("vote", "note", "id", "conversation", "n") if k in body}
        if body.get("share") is True:
            turn = chosen_turn(request, body)
            inner.update(share=True, question=turn["q"], answer=bloklar.plain(answer(turn)))
        return reply({"id": (await call("feedback", request, body=inner))["id"]})

    async def report(request: Request):
        who, body = reader(request), await body_of(request)
        if body.get("reason") not in REASONS:
            raise Fail("invalid", L("geçersiz istek", "invalid request"))
        turn, now = chosen_turn(request, body), time.time()
        if store._run("SELECT COUNT(*) FROM reports WHERE email = ? AND ts >= ?", (who, now - 86400))[0][0] >= REPORTS_PER_DAY:
            raise Fail("limit", L("Bugün için yeterince bildirim gönderdiniz, teşekkürler.",
                                  "You have sent enough reports for today. Thank you."), 429)
        store._run("INSERT INTO reports (ts, email, reason, note, question, answer) VALUES (?, ?, ?, ?, ?, ?)",
                   (now, who, body["reason"], text_of(body, "note", sohbet.MAX_NOTE).strip() or None,
                    turn["q"][:sohbet.MAX_SHARED], bloklar.plain(answer(turn))[:sohbet.MAX_SHARED]))
        store._run("DELETE FROM reports WHERE ts < ?", (now - sohbet.FEEDBACK_DAYS * 86400,))
        sohbet.notify(f"Uygulama: bir cevap bildirildi ({body['reason']})")
        return reply({"ok": True})

    async def unknown(request: Request):
        raise Fail("not_found", L("yok", "not found"), 404)

    def guarded(handler, always: bool = False):
        @functools.wraps(handler)
        async def run(request: Request):
            try:
                app = request.headers.get("x-ayinedar-app", "")
                minimum = os.environ.get("SOHBET_APP_MIN", "0")
                if not always and app and version(app) < version(minimum):
                    raise Fail("upgrade", L("Uygulamanın bu sürümü artık desteklenmiyor, lütfen güncelleyin.",
                                            "This version of the app is no longer supported. Please update it."), 426)
                return await handler(request)
            except Fail as e:
                return reply({"error": {"code": e.code, "message": e.message}}, e.status)
            except Exception:
                import logging
                logging.exception("sohbet: api/v1")
                return reply({"error": {"code": "server", "message": L("Bir hata oldu, biraz sonra yeniden deneyin.",
                                                                       "Something went wrong. Please try again shortly.")}}, 500)
        return run

    get = {"config": configuration, "auth/code/status": delivery, "me": me, "ask/stream": stream,
           "conversations": conversations, "conversation": conversation, "text": text, "places": places, "shares": shares}
    post = {"guest": guest, "auth/google/nonce": google_nonce, "auth/google": google,
            "auth/apple/nonce": apple_nonce, "auth/apple": apple, "auth/login": login, "auth/code": code,
            "auth/redeem": redeem, "auth/logout": logout, "me/settings": settings, "me/delete": delete, "ask": ask,
            "ask/received": received,
            "conversation/rename": rename, "conversation/delete": remove, "translate": translate, "share": share,
            "share/delete": unshare, "feedback": feedback, "report": report}
    return [*(Route(base + path, guarded(h, path == "config"), methods=["GET"]) for path, h in get.items()),
            *(Route(base + path, guarded(h), methods=["POST"]) for path, h in post.items()),
            Route(base + "{path:path}", guarded(unknown), methods=["GET", "POST"])]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="telefon uygulamasının API'si (S30.1)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("bildirilenler", help="uygulamada bildirilen cevaplar")
    p.add_argument("--days", type=int, default=30)
    args = parser.parse_args(argv)
    rows = sohbet_hesap.Store()._run("SELECT * FROM reports WHERE ts >= ? ORDER BY ts DESC", (time.time() - args.days * 86400,))
    for r in rows:
        print(f"--- {time.strftime('%Y-%m-%d %H:%M', time.localtime(r['ts']))}  {r['reason']}  {r['note'] or ''}\n"
              f"{r['question'] or ''}\n\n{r['answer'] or ''}\n")
    print(f"{len(rows)} bildirim")


if __name__ == "__main__":
    main()
