"""S34: modsuz sohbet (`SOHBET_MODSUZ`): kip seçilmez, toplama araçları her soruda modelin elindedir, ekler çağrılan
araca bağlıdır."""

import asyncio
import json
from types import SimpleNamespace as NS

import pytest

from risale_mcp import ayet_dosyasi, hadis_dosyasi, kipler, sohbet
from risale_mcp.profiles import GENEL
from tests.test_sohbet import FakeClient, library, reply, text_block  # noqa: F401

needs_db = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")
MODELESS = sohbet.Settings(general=True, free=True, intent=True, modeless=True)


def test_open_tools_follow_the_open_libraries():
    names = lambda chosen: [t["name"] for t in kipler.open_tools(chosen)]      # noqa: E731
    assert names(()) == ["survey"]
    assert names(("tefsir",)) == ["survey", "verse_file"]
    assert names(("tefsir", "hadis", "klasik")) == ["survey", "verse_file", "hadith_file"]
    for tool in kipler.open_tools(("tefsir", "hadis")):
        assert tool["description"].startswith("Call it first when") and "at the start of a" not in tool["description"]
    assert "risale_only" in kipler.open_tools(("hadis",))[0]["input_schema"]["properties"]
    assert "risale_only" not in kipler.SURVEY_TOOL["input_schema"]["properties"]      # asıl tanım değişmez
    assert "risale_only" not in kipler.open_tools(())[0]["input_schema"]["properties"]


def ask(library, question, mode="otomatik", history=(), **more):
    client = FakeClient([reply(text_block("Cevap."))])
    chat = sohbet.Chat(library, client, settings=MODELESS)

    async def go():
        return [e async for e in chat.ask(list(history), question, None, mode, (), **more)]
    return asyncio.run(go())[-1][1], client.calls[0]


@needs_db
def test_no_mode_is_chosen(library):
    """"Bakara 7" yalnız okunan yeri söylüyordu, kural âyet çalışmasını açıyordu (2026-12-29)."""
    question = "İşârât okuyorum, Bakara 7'nin mukaddemesinde sekizincisindeyim."
    for mode in ("otomatik", "serbest", "ayet", "hadis", "tarama", None):      # uygulama ve açık sekmeler eski adı yollar
        done, call = ask(library, question, mode)
        assert done["mode"] == "serbest" and "auto" not in done
        assert call["messages"][-1]["content"] == question                     # tarif gitmez
        assert "survey" in {t["name"] for t in call["tools"]}
    done, call = ask(library, "Peki nerelerde geçiyor?", history=[{"q": "Sabır", "a": "Cevap."}])
    assert "survey" in {t["name"] for t in call["tools"]}                      # devam sorusunda da


@needs_db
def test_risale_only_stays(library):
    for more in ({"mode": "risale"}, {"mode": "otomatik", "risale_base": True}):
        done, call = ask(library, "Sabır", **more)
        assert done["mode"] == "risale" and done["libraries"] == []
        names = {t["name"] for t in call["tools"]}
        assert "survey" in names and "search_all" not in names and "verse_file" not in names


def test_general_instructions_name_the_tools():
    light = sohbet.instructions("X", general=True, light=True)
    assert "verse_file" not in light and "hadith_file" not in light
    text = sohbet.instructions("X", general=True, light=True, modeless=True)
    assert "call survey" in text and "verse_file" in text and "hadith_file" in text
    assert sohbet.instructions("X", light=True, modeless=True) == sohbet.instructions("X", light=True)


@needs_db
def test_use_goes_with_the_result_only_when_modeless(library):
    block = NS(id="t1", name="survey", input={"topic": "ihlas", "terms": ["ihlâs*"]})
    for settings, there in ((MODELESS, True), (sohbet.Settings(general=True), False)):
        out = asyncio.run(sohbet.Chat(library, None, settings=settings)._call_tool(block))
        assert ("use" in json.loads(out["content"])) is there


@needs_db
def test_lists_follow_the_called_tools(library, monkeypatch):
    """İki araç çağrılırsa iki liste de gelir (eskiden sonuncusu öbürünü eziyordu)."""
    async def call(self, block, args, chosen=(), closed=None):
        page = {"verse_file": {"risale": [], "tefsir": [args.get("ayah")]}, "hadith_file": {"reports": ["r"]}}[block.name]
        return {"type": "tool_result", "tool_use_id": block.id, "content": "{}", sohbet.PAGE_ONLY: page}
    monkeypatch.setattr(sohbet.Chat, "_call_local", call)
    monkeypatch.setattr(ayet_dosyasi, "verse_places", lambda page, s, r: f"ÂYET {page['tefsir'][0]}")
    monkeypatch.setattr(hadis_dosyasi, "hadith_places", lambda page, s, r: "SÖZ")
    uses = [NS(type="tool_use", id=f"u{i}", name=n, input=a) for i, (n, a) in enumerate(
        [("verse_file", {"sura": "2", "ayah": 7}), ("verse_file", {"sura": "2", "ayah": 8}), ("hadith_file", {})])]
    client = FakeClient([reply(*uses, stop="tool_use"), reply(text_block("Cevap."))])
    chat = sohbet.Chat(library, client, settings=MODELESS)

    async def go():
        return [e async for e in chat.ask([], "soru")]
    text = asyncio.run(go())[-1][1]["markdown"]
    assert text.index("ÂYET 7") < text.index("ÂYET 8") < text.index("SÖZ")
