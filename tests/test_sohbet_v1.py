"""S30.1: telefon uygulamasının API'si (`sohbet_v1.py`)."""

import re
import json
import threading
import time
from types import SimpleNamespace

import pytest

from risale_mcp import sohbet, sohbet_hesap, sohbet_v1
from risale_mcp.sohbet_hesap import Config, LogMailer, Refused, Store
from test_sohbet import C32, TEXT_32, FakeClient, GatedStream, library, needs_db, reply, text_block  # noqa: F401

pytestmark = needs_db
API = "/sohbet/api/v1/"
PASSWORD = "uzun-bir-parola"
QUOTED = f'Şöyle der:\n\n> "{TEXT_32}" [[{C32}]]\n\nBu kadar.'


@pytest.fixture
def world(library, tmp_path):  # noqa: F811
    from starlette.testclient import TestClient
    store, config = Store(tmp_path / "s.db"), Config(google_id="web-istemci", google_secret="x")
    client = FakeClient([])
    app = sohbet.build(sohbet.Chat(library, client, config), store, LogMailer(tmp_path / "e.log"), config)

    def account(email="a@b.co"):
        code, _ = store.new_code(email, 10)
        store.redeem(email, code, PASSWORD)
        return {"Authorization": f"Bearer {store.open_session(email, app=True)}"}
    with TestClient(app, base_url="https://testserver") as web:
        yield SimpleNamespace(web=web, store=store, client=client, account=account, config=config, log=tmp_path / "e.log")


def events(text):
    out = []
    for chunk in text.split("\n\n"):
        fields = dict(line.split(": ", 1) for line in chunk.splitlines() if ": " in line and not line.startswith(":"))
        if "event" in fields:
            out.append((fields["event"], json.loads(fields["data"]), int(fields.get("id", 0))))
    return out


def conforms(name, data):
    from jsonschema import Draft202012Validator
    from risale_mcp.paths import ROOT
    schema = json.loads((ROOT / "uygulama" / "api-v1.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator({**schema, "$ref": f"#/$defs/{name}"}).validate(data)


EVENTS = {"job": "EventJob", "status": "EventStatus", "block": "EventBlock", "reset": "EventReset", "done": "Answer",
          "error": "EventError"}


def ask(w, headers, answer=QUOTED, **body):
    w.client.replies.append(reply(text_block(answer)))
    r = w.web.post(API + "ask", json={"question": "Soru?", **body}, headers=headers)
    assert r.status_code == 200, r.text
    for name, data, _ in (got := events(r.text)):
        conforms(EVENTS[name], data)
    return got


def test_errors_have_codes(world):
    for method, path, code, status in (("get", "me", "signed_out", 401), ("get", "conversations", "signed_out", 401),
                                       ("post", "ask", "signed_out", 401), ("get", "yok", "not_found", 404)):
        r = getattr(world.web, method)(API + path, **({"json": {"question": "x"}} if method == "post" else {}))
        assert (r.status_code, r.json()["error"]["code"]) == (status, code), path
        conforms("Error", r.json())
    assert world.web.post(API + "auth/login", content="x").json()["error"]["code"] == "invalid"
    assert set(sohbet_v1.BY_STATUS.values()) <= set(sohbet_v1.CODES)


def test_cookie_is_not_read(world):
    world.account()
    world.web.cookies.set("sohbet_oturum", world.store.open_session("a@b.co"))
    assert world.web.get("/sohbet/api/ben").status_code == 200          # sitede açık
    assert world.web.get(API + "me").status_code == 401                 # API yalnız Bearer


def test_config_and_minimum_version(world, monkeypatch):
    c = world.web.get(API + "config").json()
    assert c["v"] == 1 and c["google_client_id"] == "web-istemci" and len(c["examples"]) > 5
    assert c["links"]["delete_account"].endswith("/hesap")
    assert c["links"]["privacy"].endswith("/gizlilik")
    english = world.web.get(API + "config", headers={"X-Dil": "en"}).json()                # S30.9
    assert [english["links"][k].rsplit("/en/")[-1] for k in ("privacy", "terms", "about")] == ["privacy", "terms", "about"]
    assert len(english["examples"]) > 5 and english["examples"] != c["examples"]
    r = world.web.post(API + "auth/login", headers={"X-Dil": "en"}, json={"email": "yok@ornek.org", "password": "x" * 12})
    assert r.status_code >= 400 and not re.search("[çğışİ]", r.json()["error"]["message"])
    monkeypatch.setenv("SOHBET_APP_MIN", "1.2.0")
    old, new = {"X-Ayinedar-App": "android/1.1.9"}, {"X-Ayinedar-App": "android/1.10.0"}
    r = world.web.post(API + "guest", headers=old)
    assert r.status_code == 426 and r.json()["error"]["code"] == "upgrade"
    assert world.web.get(API + "config", headers=old).json()["min_version"] == "1.2.0"
    assert world.web.post(API + "guest", headers=new).status_code == 200


def test_ask_streams_blocks_and_keeps_the_conversation(world):
    head = world.account()
    got = ask(world, head)
    names = [e[0] for e in got]
    assert names[0] == "job" and names[-1] == "done" and "status" in names and "block" in names
    assert [e[2] for e in got] == sorted(e[2] for e in got)
    done = got[-1][1]
    assert set(done) == {"v", "lang", "blocks", "sources", "mode", "steps", "corrected", "remaining", "conversation", "n"}
    assert [b["type"] for b in done["blocks"]] == ["paragraph", "quote", "paragraph"]
    quote = done["blocks"][1]
    assert quote["verified"] and quote["layer"] == "risale" and quote["refs"] == [{"n": 1, "id": C32}]
    assert set(done["sources"][0]) == {"n", "id", "layer", "header", "label", "source_name", "verified"}
    listed = world.web.get(API + "conversations", headers=head).json()["conversations"]
    assert [c["id"] for c in listed] == [done["conversation"]]
    kept = world.web.get(API + "conversation", params={"id": done["conversation"]}, headers=head).json()
    assert kept["turns"][0]["answer"]["blocks"] == done["blocks"] and kept["turns"][0]["question"] == "Soru?"
    # devam sorusu, ad, silme
    second = ask(world, head, "İkinci.", conversation=done["conversation"])[-1][1]
    assert second["n"] == 1
    assert world.web.post(API + "conversation/rename", json={"id": done["conversation"], "title": "Yeni"}, headers=head).status_code == 200
    assert world.web.post(API + "conversation/delete", json={"id": done["conversation"]}, headers=head).json()["deleted"] == 1
    r = world.web.get(API + "conversation", params={"id": done["conversation"]}, headers=head)
    assert (r.status_code, r.json()["error"]["code"]) == (404, "not_found")


def test_guest_asks_continues_shares_and_reaches_the_limit(world):
    token = world.web.post(API + "guest").json()["token"]
    head = {"Authorization": f"Bearer {token}"}
    assert world.web.get(API + "me", headers=head).json() == {"guest": True, "keep": False}
    assert world.web.get(API + "me", headers={"Authorization": f"Bearer {token[:-1]}x"}).status_code == 401   # imza
    done = ask(world, head)[-1][1]
    assert "remaining" not in done and "conversation" not in done
    turn = done["turn"]
    ask(world, head, "İkinci.", turns=[turn])
    sent = world.client.calls[-1]["messages"]
    assert [m["role"] for m in sent[:3]] == ["user", "assistant", "user"]
    forged = {**turn, "seal": turn["seal"].replace("Soru?", "Başka")}
    r = world.web.post(API + "ask", json={"question": "x", "turns": [forged]}, headers=head)
    assert (r.status_code, r.json()["error"]["code"]) == (400, "invalid")
    made = world.web.post(API + "share", json={"scope": "answer", "turns": [turn]}, headers=head).json()
    assert made["url"].endswith("/p/" + made["id"]) and world.web.get(f"/sohbet/p/{made['id']}").status_code == 200
    assert world.web.post(API + "share/delete", json={"id": made["id"], "key": made["key"]}, headers=head).json() == {"ok": True}
    ask(world, head, "Üçüncü.")
    r = world.web.post(API + "ask", json={"question": "x"}, headers=head)
    assert (r.status_code, r.json()["error"]["code"]) == (429, "guest_quota")
    assert world.web.get(API + "conversations", headers=head).status_code == 401


def test_app_guests_do_not_share_the_sites_connection_limit(world):
    for _ in range(4):                                   # aynı adresten 12 soru: sitede sınır 10
        head = {"Authorization": f"Bearer {world.web.post(API + 'guest').json()['token']}"}
        for _ in range(3):
            assert ask(world, head, "Cevap.")[-1][0] == "done"


def test_quota_code(world):
    head = world.account()
    now = time.time()
    for _ in range(10):
        world.store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
                         "seconds, outcome) VALUES (?, 'a@b.co', 'm', 1, 0, 0, 0, 0, 0, 0, 1, 'done')", (now,))
    r = world.web.post(API + "ask", json={"question": "x"}, headers=head)
    assert (r.status_code, r.json()["error"]["code"]) == (429, "quota")


def test_dropped_connection_resumes_and_site_does_not_take_the_answer(world):
    head = world.account()
    world.client.replies.append(reply(text_block("Birinci bölüm.\n\nİkinci bölüm.")))
    world.client.stream = lambda **p: (world.client.calls.append(p), GatedStream(world.client.replies.pop(0)))[1]
    GatedStream.gate = threading.Event()
    assert world.web.get(API + "ask/stream", headers=head).status_code == 204
    first = {}
    thread = threading.Thread(target=lambda: first.update(r=world.web.post(API + "ask", json={"question": "S?"}, headers=head)))
    thread.start()
    deadline = time.time() + 5
    while time.time() < deadline and not world.client.calls:       # soruyla yoklanmaz: önce varan yoklama kapıda kalırdı
        time.sleep(0.01)
    assert world.web.post(API + "ask", json={"question": "x"}, headers=head).json()["error"]["code"] == "busy"
    world.web.cookies.set("sohbet_oturum", world.store.open_session("a@b.co"))
    assert world.web.get("/sohbet/api/sor/devam").status_code == 204       # sitede açık sayfa uygulamanın cevabını almaz
    again = {}
    other = threading.Thread(target=lambda: again.update(r=world.web.get(API + "ask/stream", params={"from": 1}, headers=head)))
    other.start()
    time.sleep(0.05)
    GatedStream.gate.set()
    thread.join(5)
    other.join(5)
    a, b = events(first["r"].text), events(again["r"].text)
    assert a[-1][0] == b[-1][0] == "done" and a[-1][1]["blocks"] == b[-1][1]["blocks"]
    # yazıldı ama ulaşmamış olabilir (telefon arkadaydı): "aldım" denene kadar yeniden alınır
    late = events(world.web.get(API + "ask/stream", params={"from": 1}, headers=head).text)
    assert late[-1][0] == "done" and late[-1][1]["blocks"] == a[-1][1]["blocks"] and late[0][1]["id"] == a[0][1]["id"]
    for job, status in (("baska", 200), (a[0][1]["id"], 204)):
        assert world.web.post(API + "ask/received", json={"job": job}, headers=head).json() == {"ok": True}
        assert world.web.get(API + "ask/stream", headers=head).status_code == status


def test_follow_replays_the_current_state():
    import asyncio

    async def go(start):
        job = sohbet.Job("S?", "serbest", [], None, True)
        for event, data in (("status", {"text": "bakılıyor"}), ("delta", {"text": "Eski."}), ("clear", {}),
                            ("delta", {"text": "Bir.\n\n"}), ("delta", {"text": "İki"}), ("status", {"text": "denetleniyor"})):
            job.push(event, data)
        job.push("done", {"markdown": "Bir.\n\nİki.", "sources": []})
        job.finish()
        return events("".join([x async for x in sohbet_v1.follow(job, start)]))
    fresh, resumed = asyncio.run(go(0)), asyncio.run(go(5))
    assert "reset" in [e[0] for e in fresh]
    assert [e[0] for e in resumed] == ["job", "reset", "block", "block", "status", "done"]
    assert [e[1]["block"]["text"] for e in resumed if e[0] == "block"] == ["Bir.", "İki"]
    assert resumed[-1][1]["blocks"] == fresh[-1][1]["blocks"]


def test_text_and_reading_on(world):
    head = {"Authorization": f"Bearer {world.web.post(API + 'guest').json()['token']}"}
    page = world.web.get(API + "text", params={"id": C32}, headers=head).json()
    assert page["ref"].startswith("Sözler › Onuncu Söz") and page["layer"] == "risale" and page["more_after"]
    target = next(s for s in page["sentences"] if s["target"])
    assert target["id"] == C32 and {"id", "text", "script", "target", "translatable", "paragraph"} <= set(target)
    more = world.web.get(API + "text", params={"id": page["sentences"][-1]["id"], "dir": "after"}, headers=head).json()
    assert more["sentences"] and more["sentences"][0]["id"] != page["sentences"][-1]["id"]
    verse = world.web.get(API + "text", params={"id": "kuran:2:255"}, headers=head).json()
    for data in (page, more, verse):
        conforms("Passage", data)
    assert verse["layer"] == "kuran" and verse["sentences"][0]["script"] == "quran"
    assert world.web.get(API + "text", params={"id": "yok/1"}, headers=head).json()["error"]["code"] == "not_found"


def test_sentence_shape():
    s = sohbet_v1.sentence({"id": "razi/2/3/p012", "text": "abc def ghi", "marks": [[4, 7]], "refs": [{"line": "Âyet: x", "meal": "m"}],
                            "hasiye": [{"id": "a/c001/h1/c001", "text": "bir"}, {"id": "a/c001/h1/c002", "text": "iki", "target": True},
                                       {"id": "a/c001/h2/c001", "text": "üç"}, {"id": "a/c001/s1/c001", "text": "şerh"}]}, "tefsir")
    assert s["id"] == "tefsir:razi/2/3/p012" and s["spans"][1] == {"t": "def", "mark": True}
    assert [(n["label"], n["text"], n["target"]) for n in s["notes"]] == [
        ("Hâşiye 1", "bir iki", True), ("Hâşiye 2", "üç", False), ("Şerh", "şerh", False)]
    assert s["refs"] == ["Âyet: x · nâşirin meali: m"]


def test_code_login_and_logout(world):
    import re
    web = world.web
    r = web.post(API + "auth/code", json={"email": "Yeni@b.co", "purpose": "register"})
    assert r.json()["sent"] is True
    code = re.findall(r"\b(\d{6})\b", world.log.read_text(encoding="utf-8"))[-1]
    assert web.post(API + "auth/code", json={"email": "yeni@b.co", "purpose": "register"}).json()["error"]["code"] == "too_soon"
    assert web.post(API + "auth/redeem", json={"email": "yeni@b.co", "code": "000000" if code != "000000" else "1", "password": PASSWORD}
                    ).json()["error"]["code"] == "refused"
    token = web.post(API + "auth/redeem", json={"email": "yeni@b.co", "code": code, "password": PASSWORD}).json()["token"]
    head = {"Authorization": f"Bearer {token}"}
    assert web.get(API + "me", headers=head).json()["email"] == "yeni@b.co"
    assert web.post(API + "auth/code", json={"email": "yeni@b.co", "purpose": "register"}).json()["error"]["code"] == "exists"
    assert web.post(API + "auth/code", json={"email": "yok@b.co", "purpose": "reset"}).json()["error"]["code"] == "missing"
    web.post(API + "auth/logout", headers=head, json={})
    assert web.get(API + "me", headers=head).status_code == 401
    assert web.post(API + "auth/login", json={"email": "yeni@b.co", "password": "yanlis-parola"}).json()["error"]["code"] == "wrong_password"
    assert web.post(API + "auth/login", json={"email": "yeni@b.co", "password": PASSWORD}).json()["token"]


def test_app_session_slides_site_session_does_not(tmp_path):
    store, day = Store(tmp_path / "s.db"), 86400
    store.google_login("a@b.co", now=0)
    app, site = store.open_session("a@b.co", now=0, app=True), store.open_session("a@b.co", now=0)
    assert store.check(app, now=80 * day) and store.check(app, now=160 * day)
    assert not store.check(app, now=251 * day)
    assert store.check(site, now=20 * day) and not store.check(site, now=31 * day)


@pytest.fixture(scope="module")
def google_key():
    from cryptography.hazmat.primitives.asymmetric import rsa
    return rsa.generate_private_key(public_exponent=65537, key_size=2048), rsa.generate_private_key(public_exponent=65537, key_size=2048)


def test_google_token_signature_is_checked(google_key):
    import jwt
    real, attacker = google_key
    keys = SimpleNamespace(get_signing_key_from_jwt=lambda token: SimpleNamespace(key=real.public_key()))
    config = Config(google_id="web-istemci", google_secret="x")
    good = {"iss": "https://accounts.google.com", "aud": "web-istemci", "exp": time.time() + 600, "nonce": "n",
            "email": "A@b.co", "email_verified": True}

    def email(claims, key=real, nonce="n", algorithm="RS256"):
        return sohbet_hesap.google_app_email(config, jwt.encode(claims, key, algorithm=algorithm), nonce, keys)
    assert email(good) == "a@b.co"
    with pytest.raises(Refused):
        email(good, key=attacker)                                       # başkasının imzası
    with pytest.raises(Refused):
        email(good, key=None, algorithm="none")                         # imzasız
    for change in ({"aud": "baska"}, {"iss": "https://kotu.example"}, {"exp": time.time() - 600}, {"email_verified": False},
                   {"nonce": "eski"}):
        with pytest.raises(Refused):
            email({**good, **change})
    with pytest.raises(Refused):
        email({k: v for k, v in good.items() if k != "nonce"})


def test_google_login_route_uses_the_nonce_once(world, monkeypatch):
    seen = []
    monkeypatch.setattr(sohbet_hesap, "google_app_email", lambda config, token, nonce, keys=None: seen.append(nonce) or "g@b.co")
    nonce = world.web.post(API + "auth/google/nonce").json()["nonce"]
    r = world.web.post(API + "auth/google", json={"id_token": "t", "nonce": nonce})
    head = {"Authorization": f"Bearer {r.json()['token']}"}
    assert world.web.get(API + "me", headers=head).json()["has_password"] is False and seen == [nonce]
    assert world.web.post(API + "auth/google", json={"id_token": "t", "nonce": nonce}).status_code == 400
    assert world.web.post(API + "auth/google", json={"id_token": "t", "nonce": "uydurma"}).status_code == 400
    # parolasız hesap adresini yazarak silinir
    assert world.web.post(API + "me/delete", json={"email": "x@b.co"}, headers=head).json()["error"]["code"] == "wrong_password"
    assert world.web.post(API + "me/delete", json={"email": "G@b.co"}, headers=head).json() == {"ok": True}
    assert not world.store.exists("g@b.co") and world.web.get(API + "me", headers=head).status_code == 401


def test_feedback_and_report(world, monkeypatch):
    told = []
    monkeypatch.setattr(sohbet, "notify", told.append)
    head = world.account()
    done = ask(world, head)[-1][1]
    where = {"conversation": done["conversation"], "n": 0}
    ident = world.web.post(API + "feedback", json={"vote": 1, **where}, headers=head).json()["id"]
    world.web.post(API + "feedback", json={"id": ident, "vote": -1, "note": "eksik", "share": True, "answer": "uydurma", **where}, headers=head)
    row = world.store._run("SELECT vote, note, question, answer FROM feedback")[0]
    assert (row["vote"], row["note"], row["question"]) == (-1, "eksik", "Soru?") and TEXT_32 in row["answer"]
    turn = world.web.get(API + "conversation", params={"id": done["conversation"]}, headers=head).json()["turns"][0]
    assert (turn["feedback"], turn["feedback_id"], turn["note"], turn["shared"]) == (-1, ident, "eksik", True)    # S32
    assert world.web.post(API + "report", json={"reason": "yok", **where}, headers=head).status_code == 400
    assert world.web.post(API + "report", json={"reason": "wrong_source", "note": "n", **where}, headers=head).json() == {"ok": True}
    row = world.store._run("SELECT * FROM reports")[0]
    assert (row["reason"], row["question"]) == ("wrong_source", "Soru?") and TEXT_32 in row["answer"]
    assert len(told) == 1 and "Soru?" not in told[0]                    # bildirimde soru gitmez
    other = world.account("c@d.co")
    assert world.web.post(API + "report", json={"reason": "other", **where}, headers=other).status_code == 404   # başkasının konuşması
    assert world.web.post(API + "me/delete", json={"password": PASSWORD}, headers=head).json() == {"ok": True}
    row = world.store._run("SELECT email, note, question, answer FROM reports")[0]
    assert tuple(row) == (None, None, None, None)


# ---------------------------------------------------------------- S31: iPhone

def test_google_token_of_the_iphone_client(google_key):
    import jwt
    real, _ = google_key
    keys = SimpleNamespace(get_signing_key_from_jwt=lambda token: SimpleNamespace(key=real.public_key()))
    claims = {"iss": "https://accounts.google.com", "aud": "ios-istemci", "exp": time.time() + 600, "nonce": "n",
              "email": "a@b.co", "email_verified": True}
    token = jwt.encode(claims, real, algorithm="RS256")
    both = Config(google_id="web-istemci", google_secret="x", google_ios_id="ios-istemci")
    assert sohbet_hesap.google_app_email(both, token, "n", keys) == "a@b.co"
    with pytest.raises(Refused):                                        # iOS istemcisi ayarlı değilse geçmez
        sohbet_hesap.google_app_email(Config(google_id="web-istemci", google_secret="x"), token, "n", keys)


def test_apple_token_is_checked(google_key):
    import jwt
    real, attacker = google_key
    keys = SimpleNamespace(get_signing_key_from_jwt=lambda token: SimpleNamespace(key=real.public_key()))
    config = Config(apple_id="org.ayinedar.app")
    good = {"iss": "https://appleid.apple.com", "aud": "org.ayinedar.app", "exp": time.time() + 600, "nonce": "n",
            "sub": "001.abc", "email": "X@privaterelay.appleid.com", "email_verified": "true"}

    def person(claims, key=real, algorithm="RS256"):
        return sohbet_hesap.apple_person(config, jwt.encode(claims, key, algorithm=algorithm), "n", keys)
    assert person(good) == ("001.abc", "x@privaterelay.appleid.com")
    assert person({**good, "email_verified": False}) == ("001.abc", None)               # doğrulanmamış adres sayılmaz
    assert person({k: v for k, v in good.items() if k != "email"}) == ("001.abc", None)
    for change in ({"aud": "baska"}, {"iss": "https://kotu.example"}, {"exp": time.time() - 600}, {"nonce": "eski"}):
        with pytest.raises(Refused):
            person({**good, **change})
    for key, algorithm in ((attacker, "RS256"), (None, "none")):
        with pytest.raises(Refused):
            person(good, key, algorithm)


def test_apple_is_closed_until_every_key_is_set(world):
    c = world.web.get(API + "config").json()
    assert c["apple_sign_in"] is False and c["google_client_id_ios"] is None
    assert world.web.post(API + "auth/apple/nonce").status_code == 503


def test_apple_login_and_deletion_revokes(world, monkeypatch):
    for name in ("apple_id", "apple_team", "apple_key_id", "apple_key"):
        object.__setattr__(world.config, name, "x")                     # dondurulmuş ayar, yalnız bu testin
    people, calls = [("001", "a@b.co"), ("001", None), ("002", None)], []

    def post(config, path, fields):
        calls.append((path, fields.get("code") or fields.get("token")))
        return {"refresh_token": "iptal-" + fields["code"]} if path == "token" else {}
    monkeypatch.setattr(sohbet_hesap, "apple_person", lambda config, token, nonce, keys=None: people.pop(0))
    monkeypatch.setattr(sohbet_hesap, "_apple_post", post)
    assert world.web.get(API + "config").json()["apple_sign_in"] is True

    def enter(code):
        nonce = world.web.post(API + "auth/apple/nonce").json()["nonce"]
        return world.web.post(API + "auth/apple", json={"identity_token": "t", "code": code, "nonce": nonce}), nonce
    first, nonce = enter("k1")
    assert first.json()["email"] == "a@b.co"
    assert world.web.post(API + "auth/apple", json={"identity_token": "t", "code": "k", "nonce": nonce}).status_code == 400
    again, _ = enter("k2")                                              # Apple adresi vermese de kişi tanınır
    assert again.json()["email"] == "a@b.co"
    assert enter("k3")[0].status_code == 401                            # tanınmayan kişi, adres yok
    head = {"Authorization": f"Bearer {again.json()['token']}"}
    assert world.web.post(API + "me/delete", json={"email": "a@b.co"}, headers=head).json() == {"ok": True}
    assert calls[-1] == ("revoke", "iptal-k2")
    assert not world.store.exists("a@b.co") and world.store.apple_tokens("a@b.co") == []


def test_account_is_deleted_even_if_apple_does_not_answer(world, monkeypatch):
    for name in ("apple_id", "apple_team", "apple_key_id", "apple_key"):
        object.__setattr__(world.config, name, "x")                     # dondurulmuş ayar, yalnız bu testin

    def down(*a):
        raise OSError("yok")
    monkeypatch.setattr(sohbet_hesap, "_apple_post", down)
    world.store.apple_login("001", "a@b.co", "r")
    sohbet_hesap.close_account(world.store, world.config, "a@b.co")
    assert not world.store.exists("a@b.co")


def test_apple_client_secret_is_signed_with_our_key(monkeypatch):
    import io
    import jwt
    from cryptography.hazmat.primitives import serialization as s
    from cryptography.hazmat.primitives.asymmetric import ec
    from urllib.parse import parse_qs
    key = ec.generate_private_key(ec.SECP256R1())
    pem = key.private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()).decode()
    monkeypatch.setenv("SOHBET_APPLE_KEY", pem.strip().replace("\n", "\\n"))             # .env'de tek satır
    for name, value in (("ID", "org.ayinedar.app"), ("TEAM", "TAKIM"), ("KEY_ID", "ANAHTAR")):
        monkeypatch.setenv(f"SOHBET_APPLE_{name}", value)
    config, sent = Config.from_env(), []
    assert config.apple
    monkeypatch.setattr(sohbet_hesap.urllib.request, "urlopen", lambda r, timeout: sent.append(r) or io.BytesIO(b'{"refresh_token": "r"}'))
    assert sohbet_hesap.apple_refresh(config, "kod") == "r"
    fields = parse_qs(sent[0].data.decode())
    secret = fields["client_secret"][0]
    assert sent[0].full_url == "https://appleid.apple.com/auth/token" and fields["code"] == ["kod"]
    assert jwt.get_unverified_header(secret)["kid"] == "ANAHTAR"
    claims = jwt.decode(secret, key.public_key(), algorithms=["ES256"], audience="https://appleid.apple.com")
    assert claims["iss"] == "TAKIM" and claims["sub"] == "org.ayinedar.app"


def test_ai_notice_names_the_providers_of_the_privacy_page(world):
    """App Store 5.1.2(i): onay istenen söz sorunun gittiği yerleri adıyla söyler, gizlilik sayfasıyla aynıdır."""
    pages = {"tr": "gizlilik.html", "en": "en-privacy.html"}
    for lang, page in pages.items():
        notice = world.web.get(API + "config", headers={"X-Dil": lang}).json()["ai_notice"]
        policy = (sohbet.ASSETS / page).read_text(encoding="utf-8")
        assert notice["v"] == sohbet_v1.AI_NOTICE_V and ";" not in notice["text"].replace("&", "")
        for name in ("OpenRouter", "DeepInfra", "Pareto Inference", "Voyage AI"):
            assert name in notice["text"] and name in policy
