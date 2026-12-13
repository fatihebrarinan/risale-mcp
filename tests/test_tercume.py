"""S21: kaynağın Arapçasının yapay zekâ tercümesi (`tercume.py`)."""

import asyncio
from types import SimpleNamespace

import pytest

from risale_mcp import tercume
from risale_mcp.sohbet import Limits
from risale_mcp.sohbet_hesap import Store

AR = ["قال الله تعالى في كتابه العزيز", "وهذا دليل على فضل العلم", "ثم قال بعد ذلك كلاما آخر",
      "والعلم نور يقذفه الله في القلب", "فمن أراد الآخرة فعليه بالعلم"]
IDS = [f"ihya/1/1/1/c00{i}" for i in range(1, 6)]


class FakeClient:
    def __init__(self, reply=None):
        self.calls = []
        self.reply = reply
        self.messages = self

    async def create(self, **params):
        self.calls.append(params)
        prompt = params["messages"][0]["content"]
        n = prompt.split("Translate these sentences:")[1].count("\n[")
        text = self.reply if self.reply is not None else "\n".join(f"[{i}] tercüme {i}" for i in range(1, n + 1))
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)],
                               usage=SimpleNamespace(input_tokens=500, output_tokens=200))


class FakeLibraries:
    def available(self):
        return ("klasik",)

    async def call(self, lib, name, args):
        import json
        ident = args["id"]
        if ".." in ident:
            first, last = ident.split("..")
            lo, hi = int(first[-3:]), int(last[-3:])
        else:
            lo = hi = int(ident[-3:])
        c = args["context"]
        rows = [{"id": IDS[i], "text": AR[i], "target": lo - 1 <= i <= hi - 1}
                for i in range(max(0, lo - 1 - c), min(len(AR), hi + c))]
        return json.dumps({"section_ref": "İhyâ › Kitâbü'l-İlm", "sentences": rows}), False


def translator(tmp_path, client=None, limits=tercume.TranslationLimits(account=4, guest=2, reader=6)):
    client = client or FakeClient()
    # D17.8: sohbetin modeli başka sağlayıcıda olsa da tercüme kendi modelinin istemcisini ister
    chat = SimpleNamespace(client=None, client_for={"claude-haiku-5-5": client}.__getitem__, libraries=FakeLibraries(),
                           settings=SimpleNamespace(model="or-flash"))
    return tercume.Translator(chat, Store(tmp_path / "s.db"), model="claude-haiku-5-5", limits=limits)


def run(coro):
    return asyncio.run(coro)


def test_arabic():
    assert tercume.arabic(AR[0])
    assert not tercume.arabic("Hamd Allah'a mahsustur, الحمد لله.")


def test_run_ranges():
    assert tercume._run(["a/b/c003", "a/b/c005"]) == "a/b/c003..c005"
    assert tercume._run(["a/b/c003"]) == "a/b/c003"
    assert tercume._run(["a/b/c001", "a/b/c020"]) is None          # 8'i aşan: tek tek
    assert tercume._run(["a/b/c001", "a/x/c002"]) is None          # iki bölüm


def test_numbered_reply_must_be_complete():
    with pytest.raises(tercume.TranslationError):
        run(tercume.call_model(FakeClient("[1] bir"), "m", "", [], ["a", "b"], []))
    with pytest.raises(tercume.TranslationError):
        run(tercume.call_model(FakeClient("[1] bir\n[1] yine"), "m", "", [], ["a"], []))
    texts, _ = run(tercume.call_model(FakeClient("[1] bir\nsürer\n[2] iki"), "m", "", [], ["a", "b"], []))
    assert texts == ["bir sürer", "iki"]


def test_translate_caches_and_counts(tmp_path):
    t = translator(tmp_path)
    out = run(t.translate("a@b.c", "klasik", IDS[1:3], Limits()))
    assert [x["id"] for x in out["translations"]] == IDS[1:3]
    assert out["label"] == tercume.LABEL
    prompt = t.chat.client_for("claude-haiku-5-5").calls[0]["messages"][0]["content"]
    assert "Context before" in prompt and AR[0] in prompt and "[2] " + AR[2] in prompt
    assert tercume.translated_today(t.store, "a@b.c") == 2
    run(t.translate("x@y.z", "klasik", IDS[1:3], Limits()))            # önbellekten: model çağrılmaz, hak düşmez
    assert len(t.chat.client_for("claude-haiku-5-5").calls) == 1
    assert tercume.translated_today(t.store, "x@y.z") == 0


def test_limits(tmp_path):
    t = translator(tmp_path)
    run(t.translate("misafir:abc", "klasik", IDS[0:2], Limits()))
    with pytest.raises(tercume.TranslationError) as e:
        run(t.translate("misafir:abc", "klasik", IDS[2:3], Limits()))
    assert e.value.limit and e.value.signup
    t = translator(tmp_path / "2")
    run(t.translate("a@b.c", "klasik", IDS[0:3], Limits()))
    with pytest.raises(tercume.TranslationError) as e:                  # 4 hakkın 3'ü kullanılınca 2 cümle sığmaz
        run(t.translate("a@b.c", "klasik", IDS[3:5], Limits()))
    assert "1 cümle daha" in str(e.value) and e.value.limit and not e.value.signup


def test_rejects_bad_requests(tmp_path):
    t = translator(tmp_path)
    for lib, ids in (("x", IDS[:1]), ("klasik", []), ("klasik", ["../etc"]), ("klasik", IDS + IDS)):
        with pytest.raises(tercume.TranslationError):
            run(t.translate("a@b.c", lib, ids, Limits()))


def test_published_counterpart():
    nodes = {"isaratul-icaz/sure-i-bakara/6": SimpleNamespace(id="isaratul-icaz/sure-i-bakara/6", ref="İşârât › 6")}
    checker = SimpleNamespace(nodes=nodes, refresh=lambda: None)
    pub = tercume.published(checker, "isaratul-icaz-arabi/sure-i-bakara/6/c003")
    assert pub == {"id": "isaratul-icaz/sure-i-bakara/6", "ref": "İşârât › 6"}
    assert tercume.published(checker, "ihya/1/1/1/c003") is None


def test_reader_key_hides_email():
    key = tercume.reader_key("Okur@Ornek.org")
    assert key.startswith("okuma:") and "ornek" not in key
    assert tercume.allowance(key, tercume.TranslationLimits()) == tercume.TranslationLimits().reader


def test_long_selection_is_cut(tmp_path, monkeypatch):
    monkeypatch.setattr(tercume, "MAX_CHARS", len(AR[0]) + len(AR[1]) + 1)
    t = translator(tmp_path, limits=tercume.TranslationLimits(account=10))
    out = run(t.translate("a@b.c", "klasik", IDS[0:4], Limits()))
    assert [x["id"] for x in out["translations"]] == IDS[0:2] and out["partial"]
    out = run(t.translate("a@b.c", "klasik", IDS[0:4], Limits()))     # ikisi önbellekte: sonraki ikisi sığar
    assert [x["id"] for x in out["translations"]] == IDS[0:4] and not out["partial"]


def test_stored_and_ready(tmp_path):
    t = translator(tmp_path)
    run(t.translate("a@b.c", "klasik", IDS[0:2], Limits()))
    found = t.stored("klasik", IDS + ["../x"])
    assert set(found) == set(IDS[0:2]) and found[IDS[0]][0] == tercume.digest(AR[0])
    rows = [{"id": IDS[0], "text": AR[0]}, {"id": IDS[1], "text": AR[1] + " تغير"}, {"id": IDS[2], "text": AR[2]}]
    assert t.ready("klasik", rows) == {IDS[0]: found[IDS[0]][1]}       # metni değişen cümlenin eski tercümesi gelmez
    assert t.ready("kuran", rows) == {}


def test_no_semicolons_for_readers():
    assert tercume.shown("durmaktadır; çünkü tasdik ; tektir") == "durmaktadır, çünkü tasdik, tektir"


TR = "Ey nefsim! Bu dünyada misafirsin, bir gün gideceksin."


def test_turkish_sentences_only_on_english_page(tmp_path):
    """S13.20: İngilizce sayfada Türkçe cümle de çevrilir (Türkçe kaynak istemiyle); Türkçe sayfada yalnız Arapça."""
    from risale_mcp import dil
    saved = AR[1]
    AR[1] = TR
    token = dil.LANG.set("tr")
    try:
        assert not tercume.translatable(TR) and tercume.translatable(AR[0]) and not tercume.translatable(" ")
        t = translator(tmp_path)
        with pytest.raises(tercume.TranslationError):
            run(t.translate("a@b.c", "klasik", IDS[1:2], Limits()))
        assert t.ready("klasik", [{"id": IDS[1], "text": TR}]) == {}
        dil.LANG.set("en")
        assert tercume.translatable(TR) and tercume.version() == "t1-en"
        out = run(t.translate("a@b.c", "klasik", IDS[0:2], Limits()))
        assert [x["id"] for x in out["translations"]] == IDS[0:2] and out["label"] == tercume.LABEL_EN
        call = t.chat.client_for("claude-haiku-5-5").calls[-1]
        assert call["system"] == tercume.SYSTEM_EN_TURKISH
        assert t.ready("klasik", [{"id": IDS[1], "text": TR}]) == {IDS[1]: "tercüme 2"}
        run(t.translate("a@b.c", "klasik", IDS[2:3], Limits()))            # yalnız Arapça seçim: Arapça istemi
        assert t.chat.client_for("claude-haiku-5-5").calls[-1]["system"] == tercume.SYSTEM_EN
    finally:
        dil.LANG.reset(token)
        AR[1] = saved
    assert tercume.system(False, [TR]) == tercume.SYSTEM
