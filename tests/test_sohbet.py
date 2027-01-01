"""S12.3: sohbet servisi. Gerçek API çağrılmaz: sahte istemci akışı taklit eder; araçlar ve atıf denetimi gerçek genel
veritabanıyla (yoksa atlanır)."""

import asyncio
import json
import time
from types import SimpleNamespace as NS

import pytest

from risale_mcp import sohbet
from risale_mcp.profiles import GENEL

pytest.importorskip("starlette")
needs_db = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")

C32 = "sozler/10/on-iki-hakikat/hakikat-09/c032"
TEXT_32 = "Teşkilce, sûretçe birbirinden ayrı, hiç şaşırtmaz."


def test_instructions_are_the_chats_own():
    from risale_mcp import server
    text = sohbet.instructions("Risale MCP")
    assert text.startswith("You answer readers' questions on the Risale-i Nur chat page of Risale MCP")
    assert "[[sozler/10/on-iki-hakikat/hakikat-09/c032]]" in text and "never put a section id after a quotation" in text
    # MCP'ye özgü kısımlar yok
    for phrase in ("cite once", "cite returns", "call each server", "another connector", "Use the web",
                   "model_readings", "permission of their sources"):
        assert phrase not in text, phrase
    # kaynağa bağlılığın blokları ortak: iki talimatta da aynen, kopya değil
    for block in (server.FIND, server.READ, server.GROUNDED, server.NEVER_INVENT, server.TEXT_APART):
        assert block in text and block in server.INSTRUCTIONS
    # alıntı kuralı sohbetin kendisinin: satır içi kısa alıntı işaretiyle serbest (sayfa onu da denetler)
    assert sohbet.QUOTE_EXACTLY in text and server.QUOTE_EXACTLY not in text
    assert server.QUOTE_EXACTLY in server.INSTRUCTIONS
    assert server.risale_layers(connectors=False).split("\n")[0] == "Layers that are not the author's words:"
    assert "Dictionary (lookup_word)" in text and "Dictionary" not in sohbet.instructions("R", lugat=False)


def test_mcp_instructions_keep_their_blocks():
    """Bloklara bölünme MCP'nin metnini değiştirmedi (ayrıntılı denetim araç çıktısı kaydında)."""
    from risale_mcp import server
    assert server.INSTRUCTIONS.startswith(server.RISALE_INTRO + "\nWorkflow:\n1. Find:")
    assert server.INSTRUCTIONS.endswith(server.risale_layers())
    assert "another connector's text" in server.INSTRUCTIONS and "model_readings" in server.INSTRUCTIONS
    assert "{old_names}" not in server.INSTRUCTIONS


def test_marks_quotes():
    text = ('Giriş [[a/c001]] cümlesi.\n\n> "Birinci satır\n> ikinci satır" [[b/c002..c004]]\n\n'
            '> "Ayrı blok"\n[[c/c009]]\n\nSatır içi "sekiz harften uzun söz" [[d/c001]] ve "kısa" [[e/c001]].')
    got = [(i, q) for i, q, _ in sohbet.marks(text)]
    assert got == [("a/c001", None), ("b/c002..c004", "Birinci satır\nikinci satır"), ("c/c009", "Ayrı blok"),
                   ("d/c001", "sekiz harften uzun söz"), ("e/c001", None)]
    for ident, _, (start, end) in sohbet.marks(text):
        assert text[start:end].strip("[]").strip() == ident


def test_marks_translation_is_not_a_quote():
    """B16 Tur 3 (C8): damgalı tercümenin tırnaklı sözü alıntı değildir; damgasız söz alıntıdır."""
    text = ('Arapça aslı: Yapay zekâ tercümesi: "Bana bir şey parlayıp göründü" [[a/c001]] ve '
            '**Yapay zekâ tercümesi:** "ikinci tercüme cümlesi" [[b/c002]]; metin "sekiz harften uzun söz" [[c/c003]].')
    got = [(i, q) for i, q, _ in sohbet.marks(text)]
    assert got == [("a/c001", None), ("b/c002", None), ("c/c003", "sekiz harften uzun söz")]


def test_strip_own_sources():
    text = "Cevap [[a/c001]].\n\n**Kaynaklar**\n[1] Sözler › …"
    assert sohbet.strip_own_sources(text) == "Cevap [[a/c001]]."
    assert sohbet.strip_own_sources("Kaynaklar demek") == "Kaynaklar demek"


class FakeChecker:
    def sources(self, items):
        out = []
        for n, item in enumerate(items, 1):
            record = {"n": n, "id": item["id"], "cite_as": f"Yol {item['id']}"}
            if "yanlis" in item.get("quote", ""):
                record["problem"] = "The quoted words are not in these sentences."
            out.append(record)
        return {"sources": out}

    def _quote_sentences(self, quote, node, limit):     # başka yerde de bulunmaz
        return []

    def refresh(self):                                   # kaynak adı yok
        return NS(execute=lambda *a: NS(fetchone=lambda: None))


def test_check_numbers_and_problems():
    text = '> "doğru söz" [[x/c001]]\n\nBir daha [[x/c001]], başka [[y/c002]].\n\n> "yanlis söz" [[z/c003]]'
    checked = sohbet.check(FakeChecker(), text)
    assert checked.markdown == '> "doğru söz" [1]\n\nBir daha [1], başka [2].\n\n> "yanlis söz" [3]'
    assert [s["n"] for s in checked.sources] == [1, 2, 3]
    assert [p["id"] for p in checked.problems] == ["z/c003"]
    assert checked.sources[2]["unverified"] and "unverified" not in checked.sources[0]
    assert checked.counts == {"fixed": 0, "repaired": 0, "unverified": 1, "dropped": 0, "leaks": 0, "paragraphs": 1,
                              "unmarked": 0, "unmarked_found": 0, "unmarked_near": 0, "unmarked_missing": 0,
                              "unmarked_foreign": 0, "unmarked_own": 0}
    assert checked.raw == text


def test_cost():
    usage = NS(input_tokens=1000, output_tokens=500, cache_creation_input_tokens=8000, cache_read_input_tokens=20000)
    expected = (1000 * 0.10 + 8000 * 0.10 * 1.25 + 20000 * 0.10 * 0.10 + 500 * 0.50) / 1e6
    assert sohbet.cost("claude-haiku-5-5", usage) == pytest.approx(expected)


def test_openrouter_cost_and_request():
    """D17.7: OpenRouter'da önbellek yazma ek ücretsiz, okuma ucun oranıyla, hepsine komisyon; istek modeli çevirir."""
    usage = NS(input_tokens=1000, output_tokens=500, cache_creation_input_tokens=None, cache_read_input_tokens=20000)
    expected = 1.055 * (1000 * 0.045 + 20000 * 0.045 * 0.0556 + 500 * 0.27) / 1e6
    assert sohbet.cost("or-flash-cohere", usage) == pytest.approx(expected)

    from risale_mcp import saglayici
    seen = {}
    inner = NS(messages=NS(stream=lambda **params: seen.update(params) or "stream"))
    client = saglayici.OpenRouterClient(inner)
    assert saglayici.provider("or-flash") == "openrouter"
    assert client.messages.stream(model="or-flash", max_tokens=10, messages=[]) == "stream"
    assert seen["model"] == saglayici.OPENROUTER_SLUG
    prefs = seen["extra_body"]["provider"]
    assert prefs["zdr"] and prefs["allow_fallbacks"] and prefs["only"] == prefs["order"] == list(saglayici.OPENROUTER["or-flash"])
    client.messages.stream(model="or-flash-deepinfra", messages=[])
    assert seen["extra_body"]["provider"]["allow_fallbacks"] is False      # tek uçta yedeğe düşmez


def test_translation_through_openrouter():
    """B25: tercümenin modeli OpenRouter'daki Haiku'dur, akışsız çağrı da metni saklamayan uçlarla sınırlıdır; hizmetin
    kullandığı iki model de gizlilik sayfalarının saydığı OpenRouter'dadır (Anthropic anahtarı gerekmez)."""
    from risale_mcp import saglayici, tercume
    seen = {}
    client = saglayici.OpenRouterClient(NS(messages=NS(stream=None, create=lambda **params: seen.update(params) or "ok")))
    assert client.messages.create(model=tercume.MODEL, max_tokens=10, messages=[]) == "ok"
    assert seen["model"] == "anthropic/claude-haiku-5.5"
    prefs = seen["extra_body"]["provider"]
    assert prefs["zdr"] and prefs["only"] == ["google-vertex/global", "amazon-bedrock"]
    assert {saglayici.provider(m) for m in (sohbet.MODEL, tercume.MODEL)} == {"openrouter"}
    assert tercume.MODEL in sohbet.PRICES


# ------------------------------------------------------------ sahte istemciyle döngü

def text_block(text):
    return NS(type="text", text=text)


def tool_block(ident, name, args):
    return NS(type="tool_use", id=ident, name=name, input=args)


class FakeStream:
    def __init__(self, message):
        self.message = message

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def __aiter__(self):
        async def gen():
            for block in self.message.content:
                if block.type == "text":
                    yield NS(type="text", text=block.text)
        return gen()

    async def get_final_message(self):
        return self.message


class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        self.messages = self

    def stream(self, **params):
        self.calls.append({**params, "messages": list(params["messages"])})    # o anki hâli
        return FakeStream(self.replies.pop(0))


def reply(*blocks, stop="end_turn"):
    usage = NS(input_tokens=100, output_tokens=50, cache_creation_input_tokens=0, cache_read_input_tokens=0)
    return NS(content=list(blocks), stop_reason=stop, usage=usage)


def run(chat, question, history=()):
    async def go():
        return [event async for event in chat.ask(list(history), question)]
    return asyncio.run(go())


@pytest.fixture(scope="module")
def library():
    from risale_mcp.library import Library
    return Library(GENEL.db, GENEL.vectors)


@needs_db
def test_loop_with_tool_and_correction(library):
    client = FakeClient([
        reply(tool_block("t1", "get_passage", {"id": C32}), stop="tool_use"),
        reply(text_block(f'Metinde:\n\n> "Teşkilce, sûretçe birbirinden ayrı, hiç yanılmaz." [[{C32}]]')),
        reply(text_block(f'Metinde:\n\n> "{TEXT_32}" [[{C32}]]\n\nKaynaklar\n[1] uydurma')),
    ])
    chat = sohbet.Chat(library, client, settings=sohbet.Settings(model_fix=True))     # yol (a), varsayılan kapalı
    events = run(chat, "Dokuzuncu Hakikat ne der?")
    kinds = [e for e, _ in events]
    assert kinds[-1] == "done" and "restart" in kinds and "clear" in kinds
    assert any(e == "status" and d.get("step") and d["text"].startswith("Sözler › Onuncu Söz") and d["text"].endswith(" okunuyor") for e, d in events)
    assert ("status", {"text": sohbet.CHECKING[0]}) in events and ("status", {"text": sohbet.THINKING_FIRST[0]}) in events
    done = events[-1][1]
    assert done["corrected"] is True and done["problems"] == 0
    answer, _, scope = done["markdown"].partition("\n\n:::ek ")
    assert answer == f'Metinde:\n\n> "{TEXT_32}" [1]'
    assert scope.startswith("Bu cevabın dayandığı okumalar: 1 yer kısmen okundu")       # S13.14: tek cümle okundu
    assert done["raw"].rstrip().endswith("[[" + C32 + "]]") or ":::ek" not in done["raw"]   # not geçmişe girmez
    assert done["sources"][0]["cite_as"].startswith("Sözler › Onuncu Söz")
    assert f"[[{C32}]]" in done["raw"] and "uydurma" not in done["raw"]
    # araç tanımları sunucudan, `cite` yok; talimat ve araçlar önbellekte
    params = client.calls[0]
    names = {t["name"] for t in params["tools"]}
    assert "cite" not in names and {"semantic_search", "read_section", "get_passage"} <= names
    assert params["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert params["model"] == sohbet.MODEL
    # aracın sonucu modele gitti; düzeltme isteği okuyucunun sözü değil
    tool_result = client.calls[1]["messages"][2]["content"][0]
    assert tool_result["tool_use_id"] == "t1" and TEXT_32 in tool_result["content"]
    assert client.calls[2]["messages"][-1]["content"].startswith("[Automatic check")


@needs_db
def test_timing_is_measured_and_logged(library, tmp_path):
    """S23.1: ilk kalan metin son turun ilk parçasıdır (araç isteyen turun silinen metni sayılmaz); iki araç isteyen
    tur paralel kazancı ve çok araçlı turu sayar; süreler kullanım satırına ve rapora gider."""
    from risale_mcp.sohbet_hesap import Store
    client = FakeClient([
        reply(text_block("Bakayım."), tool_block("t1", "get_passage", {"id": C32}),
              tool_block("t2", "list_works", {}), stop="tool_use"),
        reply(text_block(f'> "{TEXT_32}" [[{C32}]]')),
    ])
    chat = sohbet.Chat(library, client)
    tally = sohbet.Tally()

    async def go():
        return [event async for event in chat.ask([], "Dokuzuncu Hakikat ne der?", tally)]
    events = asyncio.run(go())
    assert events[-1][0] == "done"
    timing = tally.timing()
    assert timing["multi_rounds"] == 1 and timing["parallel_gain"] >= 0
    assert timing["first_text"] is not None and timing["first_text"] >= timing["tool_seconds"]
    assert timing["model_seconds"] >= 0 and timing["check_seconds"] >= 0
    store = Store(tmp_path / "s.db")
    sohbet.log_usage(store, "a@b.c", "m", tally, 3.0, "done", events[-1][1])
    sohbet.log_usage(store, "a@b.c", "m", sohbet.Tally(), 5.0, "done", events[-1][1])
    row = store._run("SELECT first_text, multi_rounds FROM usage ORDER BY seconds")[0]
    assert row["first_text"] == timing["first_text"] and row["multi_rounds"] == 1
    lines = sohbet.timing_report(store, 0)
    assert len(lines) == 1 and "2 cevap" in lines[0] and "ölçülen 2" in lines[0] and "çok araçlı turu olan 1" in lines[0]


@needs_db
def test_thinking_setting(library):
    """S23.2: `acik` parametre göndermez (bugünkü), `ilk` yalnız ilk turda düşünür, `kapali` hiçbir turda."""
    def calls(mode):
        client = FakeClient([reply(tool_block("t1", "list_works", {}), stop="tool_use"), reply(text_block("Cevap."))])
        run(sohbet.Chat(library, client, settings=sohbet.Settings(thinking=mode)), "soru")
        return [c.get("thinking") for c in client.calls]
    off = {"type": "disabled"}
    assert calls("acik") == [None, None]
    assert calls("ilk") == [None, off]
    assert calls("kapali") == [off, off]


def short_run(chat, question):
    async def go():
        return [e async for e in chat.ask([], question, model=f"{sohbet.MODEL}+{sohbet.SHORT}")]
    return asyncio.run(go())


@needs_db
def test_short_answer(library):
    """S13.19.6: kısa cevapta okuyucunun isteği sorunun önünde (`SHORT_NOTE`), düşünme açık, tur sınırı yok."""
    client = FakeClient([reply(text_block("Cevap."))])
    short_run(sohbet.Chat(library, client), "soru")
    call = client.calls[0]
    assert "thinking" not in call and "tools" in call
    assert call["messages"][-1]["content"].startswith(sohbet.SHORT_NOTE)
    client = FakeClient([reply(text_block("Cevap."))])
    run(sohbet.Chat(library, client), "soru")
    assert sohbet.SHORT_NOTE not in client.calls[0]["messages"][-1]["content"]


@needs_db
def test_problem_after_correction_is_flagged(library):
    wrong = f'> "hiç yanılmaz ve uydurma" [[{C32}]]'
    chat = sohbet.Chat(library, FakeClient([reply(text_block(wrong)), reply(text_block(wrong))]),
                       settings=sohbet.Settings(model_fix=True))
    done = run(chat, "soru")[-1][1]
    assert done["problems"] == 1 and "problem" in done["sources"][0] and done["corrected"]


# ------------------------------------------------------------ S12.9: düzeltmeyi sunucu yapar

C31 = "sozler/10/on-iki-hakikat/hakikat-09/c031"
SINEK = "Bütün hayvanatı icâd etmek, bir sinek icâdı kadar kudretine kolay gelir bir Zât’tır."
SINEK_A, SINEK_B = "sozler/10/parca-04/c025", "sozler/25/sule-02/nur-02/nukte-06/sir-07/c041"


@pytest.fixture(scope="module")
def checker(library):
    from risale_mcp.citations import CitationChecker
    return CitationChecker(library)


@needs_db
def test_server_moves_quote_to_its_sentence(checker):
    checked = sohbet.check(checker, f'> "{TEXT_32}" [[{C31}]]')
    assert checked.problems and checked.counts["fixed"] == 1 and checked.counts["unverified"] == 0
    assert checked.sources[0]["id"] == C32 and "problem" not in checked.sources[0]
    assert checked.sources[0]["source_name"] == "e-Risale"
    assert checked.raw == f'> "{TEXT_32}" [[{C32}]]' and checked.markdown == f'> "{TEXT_32}" [1]'


@needs_db
def test_server_prefers_read_section(checker):
    other = "sozler/1/c001"
    assert sohbet.check(checker, f'> "{SINEK}" [[{other}]]').sources[0]["id"] == SINEK_A    # okunan yok: kitap sırası
    assert sohbet.check(checker, f'> "{SINEK}" [[{other}]]', {SINEK_B}).sources[0]["id"] == SINEK_B
    # işaretin bölümündeki yer okunmuş yerden sonra gelir
    assert sohbet.check(checker, f'> "{SINEK}" [[{SINEK_B[:-4]}c001]]').sources[0]["id"] == SINEK_B


@needs_db
def test_server_trims_and_drops_marks_without_quote(checker):
    section = C32.rsplit("/", 1)[0]
    checked = sohbet.check(checker, f"Uzun aralık [[{section}/c001..c020]]. Uydurma [[{section}/c999]] yer.")
    assert checked.sources[0]["id"] == f"{section}/c001..c008" and "problem" not in checked.sources[0]
    assert checked.counts["fixed"] == 1 and checked.counts["dropped"] == 1
    assert checked.markdown == "Uzun aralık [1]. Uydurma yer."
    assert "c999" not in checked.raw


@needs_db
def test_own_translation_after_label_is_not_unverified(checker):
    """B16 Tur 3 (C8): 2026-11-28'deki cevap; tercüme Arapça cümlenin işaretini taşır, "doğrulanamadı" almaz. Aynı
    yerden damgasız uydurma söz yine doğrulanamaz."""
    ident = "el-mesnevi-el-arabi/sule/c365"
    text = (f'Yapay zekâ tercümesi: "Bana bir şey parlayıp göründü, ama net olarak belirmedi." [[{ident}]]\n\n'
            f'Metin: "Bana bir şey parlayıp göründü, ama net olarak belirmedi." [[{ident}]]')
    checked = sohbet.check(checker, text)
    assert checked.sources[0]["id"] == ident and not checked.sources[0].get("unverified")
    assert checked.counts["unverified"] == 1 and checked.sources[1].get("unverified")


@needs_db
def test_unverified_quote_gets_its_own_number(checker):
    text = f'> "{TEXT_32}" [[{C32}]]\n\n> "Bu söz eserlerde hiç geçmez, uydurmadır efendim." [[{C32}]]'
    checked = sohbet.check(checker, text)
    assert checked.markdown.endswith("[1]\n\n> \"Bu söz eserlerde hiç geçmez, uydurmadır efendim.\" [2]")
    assert [s["id"] for s in checked.sources] == [C32, C32]
    assert "problem" not in checked.sources[0] and checked.sources[1]["unverified"]
    assert checked.counts["unverified"] == 1 and checked.counts["fixed"] == 0


def test_read_ids_only_from_reading_tools():
    calls = [("read_section", {}, '{"id":"a/b/c001","x":[{"id":"a/b/c002/h1/c001"}]}', False),
             ("search", {}, '{"id":"z/c001"}', False), ("get_passage", {}, '{"id":"y/c001"}', True)]
    assert sohbet.read_ids(calls) == {"a/b/c001", "a/b/c002/h1/c001"}


def test_paragraph_counts():
    text = "## Başlık\n\nGiriş paragrafı.\n\n> alıntı [[a/c001]]\n\nYorum [[a/c001]] burada.\n\nSon söz.\n\n---"
    assert sohbet._paragraphs(text) == {"paragraphs": 3, "unmarked": 2}


@needs_db
def test_tool_error_reaches_model(library):
    client = FakeClient([reply(tool_block("t1", "get_passage", {"id": "yok/c001"}), stop="tool_use"),
                         reply(text_block("Bulamadım."))])
    done = run(sohbet.Chat(library, client), "soru")[-1]
    assert done[0] == "done" and done[1]["sources"] == []
    result = client.calls[1]["messages"][-1]["content"][0]
    assert result["is_error"] is True and "No sentence" in result["content"]


@needs_db
def test_earlier_reads_note(library):
    """S13.4 (c): önceki cevabın çağırdığı araçlar sonraki soruda sayfa notu olarak gider."""
    client = FakeClient([reply(tool_block("t1", "get_passage", {"id": "yok/c001", "context": 0}), stop="tool_use"),
                         reply(text_block("Bulamadım."))])
    done = run(sohbet.Chat(library, client), "soru")[-1][1]
    assert done["reads"] == ["get_passage(id=yok/c001, context=0) -> error"]
    chat = sohbet.Chat(library, FakeClient([]))
    sent = chat.messages([{"q": "bir", "a": "cevap", "r": done["reads"]}, {"q": "iki", "a": "cevap"},
                          {"q": "üç", "a": "cevap", "r": []}], "dört")
    last = sent[-1]["content"]
    assert last.startswith("[Page note") and last.endswith("]\n\ndört")
    assert "Answer 1: get_passage(id=yok/c001, context=0) -> error" in last
    assert "Answer 2: not recorded." in last and "Answer 3: no tools called." in last
    assert chat.messages([], "tek")[-1]["content"] == "tek"
    assert "Never call an earlier statement unchecked" in chat.system and "only from get_ayah" in chat.system
    # S13.7 (3): okuma çağrısının ardına okunan yerin başlığı; eski turlarda da (not kurulurken bulunur)
    sent = chat.messages([{"q": "bir", "a": "cevap", "r": [
        "get_passage(id=lemalar/2/nukte-05/mesele-02/c008..c013)", "read_section(section=sozler/10, max_words=1500)",
        "get_outline(section=sozler/23, depth=2)", "search(query=tevekkül, limit=40)"]}], "iki")
    last = sent[-1]["content"]
    assert ("get_passage(id=lemalar/2/nukte-05/mesele-02/c008..c013) = read: Lem'alar › İkinci Lem'a › Beşinci Nükte"
            in last)
    assert "read_section(section=sozler/10, max_words=1500) = read: Sözler › Onuncu Söz;" in last
    assert "get_outline(section=sozler/23, depth=2) = outline of: Sözler › " in last
    assert last.count(" = ") == 3
    assert "never say you have not read a place" in chat.system and "not even to say" in chat.system
    assert chat.system.index("6. Verses of the Qur'an") > chat.system.index("5. Earlier answers")   # S16.4
    assert "Writing dates: say when or where" in chat.system


@needs_db
def test_limits(library):
    chat = sohbet.Chat(library, FakeClient([]))
    with pytest.raises(sohbet.Refusal):
        run(chat, "")
    with pytest.raises(sohbet.Refusal):
        run(chat, "soru", [{"q": "a", "a": "b"}] * sohbet.MAX_TURNS)
    calls = [reply(tool_block(f"t{i}", "list_works", {}), stop="tool_use") for i in range(sohbet.MAX_ROUNDS)]
    events = run(sohbet.Chat(library, FakeClient(calls)), "soru")
    assert events[-1][0] == "error"


@needs_db
def test_web_routes(library, tmp_path):
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    code, _ = store.new_code("a@b.co", 10)
    store.redeem("a@b.co", code, "uzun-bir-parola")
    config = Config()
    client = FakeClient([reply(text_block(f'> "{TEXT_32}" [[{C32}]]'))])
    app = sohbet.build(sohbet.Chat(library, client, config), store, LogMailer(tmp_path / "e.log"), config)
    web = TestClient(app, base_url="https://testserver")
    assert web.post("/sohbet/api/sor", json={"question": "x"}).status_code == 401
    web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
    page = web.get("/sohbet/")
    assert page.status_code == 200 and "soru-formu" in page.text and "script-src 'self'" in page.headers["content-security-policy"]
    assert web.get("/sohbet/static/sohbet.js").status_code == 200
    # S13.8, S28.4: Arapçanın yazı tipi (kesre işareti U+06EA) ortak tasarımın kopyasından
    font = web.get("/sohbet/static/tasarim/fonts/ayinedar-arapca.woff2")
    assert font.status_code == 200 and font.headers["content-type"] == "font/woff2"
    assert web.get("/sohbet/static/tasarim/ayinedar.css").headers["content-type"].startswith("text/css")
    assert "static/tasarim/ayinedar.css" in page.text
    # S28.5: simgelerin ve paylaşım resminin adresi sürümlü (bir yıl önbellekte kalırlar)
    v = sohbet.sohbet_hesap.image_version()
    assert page.text.count("static/icon-kucuk.svg?v=") == 1 and page.text.count('name="theme-color"') == 2
    assert web.get(f"/sohbet/static/paylasim.jpg?v={v}").headers["content-type"] == "image/jpeg"
    assert web.get(f"/sohbet/static/favicon.ico?v={v}").headers["content-type"] == "image/x-icon"
    assert web.get("/sohbet/static/../sohbet.py").status_code == 404
    for bad in ("%2e%2e/sohbet.py", "fonts/%2e%2e/%2e%2e/sohbet.css", "fonts%2f..%2f..%2fsohbet.css", "ornek.html", "fonts"):
        assert web.get(f"/sohbet/static/tasarim/{bad}").status_code == 404, bad
    # servis yeni açılmış, henüz soru yok: atıf dizini kurulmadan da kaynağın metni açılır (2026-11-25 hatası)
    assert web.get("/sohbet/api/metin", params={"id": C32}).status_code == 200
    assert web.get("/sohbet/api/metin", params={"id": "sozler/31"}).status_code == 200
    r = web.post("/sohbet/api/sor", json={"question": "Dokuzuncu Hakikat?", "history": []})
    assert "event: done" in r.text and '"[1]' not in r.text
    row = store._run("SELECT * FROM usage")[0]
    assert row["email"] == "a@b.co" and row["outcome"] == "done" and row["sources"] == 1
    assert row["fixed"] == 0 and row["unmarked"] == 0 and row["paragraphs"] == 0
    passage = web.get("/sohbet/api/metin", params={"id": C32}).json()
    assert any(s["target"] for s in passage["sentences"])
    assert web.get("/sohbet/api/metin", params={"id": "sozler/31"}).json()["section_ref"] == "Sözler › Otuzbirinci Söz"
    # S12.12: geri bildirim; soru ve cevap yalnız kutu işaretliyse
    assert web.post("/sohbet/api/geri-bildirim", json={"vote": 1, "note": "iyi", "question": "q", "answer": "a"}).json()["ok"]
    assert web.post("/sohbet/api/geri-bildirim", json={"vote": -1, "share": True, "question": "q", "answer": "a"}).json()["ok"]
    assert web.post("/sohbet/api/geri-bildirim", json={"vote": 5}).status_code == 400
    # S26 (3): "Kısmen" 0; mantıksal değer ve yazıyla sayı geçmez
    for bad in (True, "1", None):
        assert web.post("/sohbet/api/geri-bildirim", json={"vote": bad}).status_code == 400
    rows = store._run("SELECT vote, note, question, answer FROM feedback ORDER BY ts")
    assert [tuple(r) for r in rows] == [(1, "iyi", None, None), (-1, None, "q", "a")]
    # S13.4: oy tıklanınca gider, not ve onay kutusu aynı satırı günceller; kutu kalkınca soru ve cevap silinir
    fid = web.post("/sohbet/api/geri-bildirim", json={"vote": 0}).json()["id"]
    assert store._run("SELECT vote FROM feedback WHERE rowid = ?", (fid,))[0][0] == 0
    assert web.post("/sohbet/api/geri-bildirim", json={"id": fid, "vote": -1, "note": "eksik", "share": True,
                                                       "question": "q2", "answer": "a2"}).json()["id"] == fid
    assert tuple(store._run("SELECT vote, note, question FROM feedback WHERE rowid = ?", (fid,))[0]) == (-1, "eksik", "q2")
    web.post("/sohbet/api/geri-bildirim", json={"id": fid, "vote": -1, "note": "eksik", "share": False})
    assert tuple(store._run("SELECT question, answer FROM feedback WHERE rowid = ?", (fid,))[0]) == (None, None)
    assert store._run("SELECT COUNT(*) FROM feedback")[0][0] == 3
    assert web.post("/sohbet/api/geri-bildirim", json={"id": 9999, "vote": 1}).status_code == 404
    assert web.post("/sohbet/api/geri-bildirim", json={"id": "1", "vote": 1}).status_code == 400
    rows = store._run("SELECT vote FROM feedback ORDER BY ts")
    store.remove_user("a@b.co")
    assert store._run("SELECT email FROM usage")[0]["email"] is None
    assert [tuple(r) for r in store._run("SELECT email, vote, note, question, answer FROM feedback ORDER BY ts")] == [
        (None, 1, None, None, None), (None, -1, None, None, None), (None, -1, None, None, None)]


class FlakyClient(FakeClient):
    """İlk akış ortada kopar."""
    def __init__(self, replies):
        super().__init__(replies)
        self.failed = False

    def stream(self, **params):
        if not self.failed:
            import anthropic
            import httpx2
            self.failed = True
            self.calls.append(params)
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com"))
        return super().stream(**params)


@needs_db
def test_stream_retry_after_dropped_connection(library):
    pytest.importorskip("anthropic")
    client = FlakyClient([reply(text_block("Cevap."))])
    events = run(sohbet.Chat(library, client), "soru")
    assert events[-1][0] == "done" and ("status", {"text": "Bağlantı yenileniyor…"}) in events


class BrokenStreamClient(FakeClient):
    """B24.1: akış başladıktan sonra kopar: SDK bunu kendi hatasına çevirmez, `httpx2.ReadError` gelir."""
    failed = False

    def stream(self, **params):
        inner = super().stream(**params) if self.failed else None
        client = self

        class Broken:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *exc):
                return False

            async def __aiter__(self):
                import httpx2
                client.failed = True
                raise httpx2.ReadError("")
                yield
        return inner or Broken()


@needs_db
def test_stream_retry_after_read_error(library):
    pytest.importorskip("httpx2")
    events = run(sohbet.Chat(library, BrokenStreamClient([reply(text_block("Cevap."))])), "soru")
    assert events[-1][0] == "done" and ("status", {"text": "Bağlantı yenileniyor…"}) in events


def test_bare_ids_are_problems_and_dropped():
    text = ('Temsil başta verilir (sozler/1/c016). Nefse hitap eder (c033), çöl (c034–c036) diye.\n\n'
            '> "söz" [[sozler/1/c040]]')
    checked = sohbet.check(FakeChecker(), text)
    assert [p["id"] for p in checked.problems] == ["(sozler/1/c016)", "(c033)", "(c034–c036)"]
    assert checked.markdown == 'Temsil başta verilir. Nefse hitap eder, çöl diye.\n\n> "söz" [1]'
    assert sohbet.check(FakeChecker(), "Hiç kimlik yok, 2:255 ve c-vitamini.").problems == []


@needs_db
def test_section_marks_are_section_references(checker):
    subtitle = "Otuz üç Penceredir Bir cihette Otuzüçüncü Mektûb ve bir cihette Otuzüçüncü Söz"
    checked = sohbet.check(checker, f'Otuz Birinci Söz\'de [[sozler/31]]. Alt başlık: "{subtitle}" [[sozler/33]].')
    assert [(s["id"], s["cite_as"], s.get("section")) for s in checked.sources] == [
        ("sozler/31", "Sözler › Otuzbirinci Söz", True), ("sozler/33", "Sözler › Otuzüçüncü Söz", True)]
    assert checked.counts["dropped"] == 0 and checked.markdown.startswith("Otuz Birinci Söz'de [1].")
    # B16 Tur 21 (AM110): "…" ile kısaltılmış alt başlık da başlık alıntısıdır (doğrulanamadı diye kalıyordu)
    short = sohbet.check(checker, 'Alt başlık: "Otuz üç Penceredir… Otuzüçüncü Söz" [[sozler/33]].')
    assert short.sources[0].get("section") and not short.sources[0].get("unverified") and not short.problems
    wrong = sohbet.check(checker, 'Alt başlık: "Otuz üç Penceredir… Birinci Lem\'a" [[sozler/33]].')
    assert not wrong.sources[0].get("section")
    # bölüm kimliğinin ardındaki gerçek alıntı bölümün içindeki cümlesine taşınır
    moved = sohbet.check(checker, f'> "{TEXT_32}" [[sozler/10]]')
    assert moved.sources[0]["id"] == C32 and moved.counts["fixed"] == 1
    opening = checker.library.read_on("sozler/31")
    assert opening["section_ref"] == "Sözler › Otuzbirinci Söz" and not any(s["target"] for s in opening["sentences"])


# ------------------------------------------------------------ S12.4: kota ve bütçe

def _usage(store, email, cost, ts):
    store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
               "seconds, outcome) VALUES (?, ?, 'm', 1, 0, 0, 0, 0, 0, ?, 1, 'done')", (ts, email, cost))


def test_quota_and_budget(tmp_path, monkeypatch):
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    limits = sohbet.Limits(questions=3, daily=1.0, monthly=2.0, alert=0.5)
    now = 1_795_000_000.0                                   # 2026-11-17 civarı
    day, month = sohbet._starts(now)
    assert day <= now < day + 86400 and month <= day
    _usage(store, "a@b.co", 0.1, day - 10)                  # dün: sayılmaz
    for _ in range(2):
        _usage(store, "a@b.co", 0.1, now)
    assert sohbet.refusal(store, "a@b.co", limits, now) is None
    _usage(store, "a@b.co", 0.1, now)
    assert "soru hakkınız (3)" in sohbet.refusal(store, "a@b.co", limits, now)
    assert sohbet.refusal(store, "c@d.co", limits, now) is None
    # sınırsız hesap: soru sınırı yok, bütçe tavanı var
    import dataclasses
    free = dataclasses.replace(limits, unlimited=frozenset({"a@b.co"}))
    assert sohbet.refusal(store, "a@b.co", free, now) is None
    monkeypatch.setenv("SOHBET_SINIRSIZ", " A@B.co , x@y.co")
    assert sohbet.Limits.from_env().unlimited == {"a@b.co", "x@y.co"}
    _usage(store, "c@d.co", 0.7, now)                       # bugün 1,0 $
    assert "Bugünlük sohbet bütçesi" in sohbet.refusal(store, "a@b.co", free, now)
    assert "Bugünlük sohbet bütçesi" in sohbet.refusal(store, "c@d.co", limits, now)
    assert sohbet.spent(store, now) == pytest.approx((1.0, 1.1))
    # eşikler bir kez, aşıldığı soruda
    assert sohbet.alerts((0.4, 1.4), (0.6, 1.6), limits) == ["Günlük harcama 0.60 $ oldu (uyarı eşiği 0.5 $)",
                                                             "Aylık harcama 1.60 $ (tavanın %80'i: 1.6 $)"]
    assert sohbet.alerts((0.6, 0.6), (0.7, 0.7), limits) == []
    assert len(sohbet.alerts((0.9, 1.9), (1.1, 2.1), limits)) == 2


@needs_db
def test_quota_refuses_at_route(library, tmp_path):
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    code, _ = store.new_code("a@b.co", 10)
    store.redeem("a@b.co", code, "uzun-bir-parola")
    client = FakeClient([reply(text_block("Cevap."))])
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config(),
                       sohbet.Limits(questions=1))
    web = TestClient(app, base_url="https://testserver")
    web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
    first = web.post("/sohbet/api/sor", json={"question": "soru", "history": []})
    assert '"remaining": 0' in first.text
    second = web.post("/sohbet/api/sor", json={"question": "soru", "history": []})
    assert second.status_code == 429 and "soru hakkınız (1)" in second.json()["error"]


def test_title_of():
    assert sohbet.title_of("  Haşrin   aklî\ndelilleri? ") == "Haşrin aklî delilleri?"
    long = "kelime " * 30
    title = sohbet.title_of(long)
    assert title.endswith("…") and len(title) <= sohbet.MAX_TITLE + 1 and not title[:-1].endswith(" ")


def test_clean_name():
    assert sohbet.clean_name('  "80 km yolda  namaz."\n') == "80 km yolda namaz"
    assert sohbet.clean_name("**Râzî'de Bakara 30** [[a/c001]]") == "Râzî'de Bakara 30"
    assert sohbet.clean_name('İşârâtü\'l-İ\'câz\'da "emir"') == 'İşârâtü\'l-İ\'câz\'da "emir"'
    for bad in ("", "?", "ad\nbir satır daha", "kelime " * 20):
        assert sohbet.clean_name(bad) is None


@needs_db
def test_model_names_new_conversation(library, tmp_path, monkeypatch):
    """S41: yeni saklanan konuşmanın adını model koyar; ad gelmezse ilk sorudan; ikinci soruda, saklanmayan konuşmada ve
    rastgele yerde istek gitmez; maliyeti sorunun kullanım satırına eklenir."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    monkeypatch.setattr(sohbet, "NAME_WAIT", 0.2)
    store = Store(tmp_path / "s.db")
    code, _ = store.new_code("a@b.co", 10)
    store.redeem("a@b.co", code, "uzun-bir-parola")
    asked, names = [], []

    async def create(**params):
        asked.append(params)
        answer = names.pop(0)
        if isinstance(answer, Exception):
            raise answer
        if answer is None:
            await asyncio.sleep(30)                          # gelmeyen ad cevabı bekletmez
        return reply(text_block(answer))
    client = FakeClient([reply(text_block(f"Cevap {i} [[sozler/1/c001]].")) for i in range(7)])
    client.create = create
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config())
    with TestClient(app, base_url="https://testserver") as web:
        web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))

        def ask(question, **body):
            text = web.post("/sohbet/api/sor", json={"question": question, **body}).text
            assert "event: done" in text
            return text
        listing = lambda: web.get("/sohbet/api/konusmalar").json()["conversations"]      # noqa: E731
        names[:] = ['"Yolculukta namaz."']
        assert '"title": "Yolculukta namaz"' in ask("80 km uzağa gidiyorum, kısaltayım mı?")
        sent = asked[0]
        assert sent["model"] == sohbet.split_model(sohbet.Settings().model)[0] and sent["thinking"] == {"type": "disabled"}
        assert "80 km uzağa" in sent["messages"][0]["content"] and "[[" not in sent["messages"][0]["content"]
        one = listing()[0]
        assert one["title"] == "Yolculukta namaz"
        costs = [r["cost"] for r in store._run("SELECT cost FROM usage")]
        ask("Peki 90?", conversation=one["id"])                                          # ikinci soru
        costs += [r["cost"] for r in store._run("SELECT cost FROM usage ORDER BY ts DESC LIMIT 1")]
        assert len(asked) == 1 and costs[0] > costs[1]
        ask("Bir yer metni.\n\n— Sözler › Birinci Söz (Risale-i Nur)\n\nBu yer ne anlatıyor?")
        assert len(asked) == 1 and listing()[0]["title"] == "Sözler › Birinci Söz"
        names[:] = [RuntimeError("yok")]
        ask("Hata olan soru?")
        assert listing()[0]["title"] == "Hata olan soru?"
        names[:] = [None]
        ask("Adı gelmeyen soru?")
        assert listing()[0]["title"] == "Adı gelmeyen soru?"
        web.post("/sohbet/api/ayarlar", json={"keep": False})
        ask("Saklanmayan?")
        assert len(asked) == 3 and len(listing()) == 4


@needs_db
def test_conversations_stored(library, tmp_path):
    """S13.1: konuşma hesapta saklanır; geçmiş sunucudan okunur; başkasının konuşması görünmez; silme ve ayar."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    for email in ("a@b.co", "c@d.co"):
        code, _ = store.new_code(email, 10)
        store.redeem(email, code, "uzun-bir-parola")
    client = FakeClient([reply(text_block(f'> "{TEXT_32}" [[{C32}]]')), reply(text_block("İkinci cevap.")),
                         reply(text_block("Geçici cevap."))])
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config())
    web = TestClient(app, base_url="https://testserver")
    web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
    status = web.get("/sohbet/api/durum").json()
    assert status == {"email": "a@b.co", "keep": True, "tour": False, "questions": 10, "remaining": 10}
    # S13.23.6: rehber görüldü; örnek konuşmanın dosyası
    assert web.post("/sohbet/api/ayarlar", json={"tour_seen": True}).json() == {"ok": True, "keep": True}
    assert web.get("/sohbet/api/durum").json()["tour"] is True
    example = web.get("/sohbet/static/ornek-konusma.json").json()
    turn = example["turns"][0]
    assert turn["q"] == sohbet.EXAMPLE_QUESTION and turn["markdown"] and turn["sources"]

    first = web.post("/sohbet/api/sor", json={"question": "Dokuzuncu Hakikat ne der?"})
    assert '"conversation": "' in first.text and '"n": 0' in first.text
    listed = web.get("/sohbet/api/konusmalar").json()["conversations"]
    assert len(listed) == 1 and listed[0]["title"] == "Dokuzuncu Hakikat ne der?"
    ident = listed[0]["id"]
    # ikinci soru: tarayıcının geçmişi yok sayılır, sunucu kendi kaydını gönderir
    web.post("/sohbet/api/sor", json={"question": "Devamı?", "conversation": ident, "history": [{"q": "x", "a": "y"}]})
    sent = client.calls[1]["messages"]
    assert [m["role"] for m in sent] == ["user", "assistant", "user"] and sent[0]["content"] == "Dokuzuncu Hakikat ne der?"
    assert sent[2]["content"].startswith("[Page note") and "Answer 1: no tools called." in sent[2]["content"]
    got = web.get("/sohbet/api/konusma", params={"id": ident}).json()
    assert [t["q"] for t in got["turns"]] == ["Dokuzuncu Hakikat ne der?", "Devamı?"]
    assert got["turns"][0]["sources"][0]["id"] == C32 and "a" not in got["turns"][0]
    # oy saklanan tura da yazılır
    web.post("/sohbet/api/geri-bildirim", json={"vote": 1, "conversation": ident, "n": 1})
    turn = web.get("/sohbet/api/konusma", params={"id": ident}).json()["turns"][1]
    assert turn["feedback"] == 1 and turn["fnote"] == "" and turn["fshare"] is False
    # S32: konuşma yeniden açılınca seçim ve not değişir, aynı satır güncellenir
    web.post("/sohbet/api/geri-bildirim", json={"id": turn["fid"], "vote": 0, "note": "eksik", "conversation": ident, "n": 1})
    again = web.get("/sohbet/api/konusma", params={"id": ident}).json()["turns"][1]
    assert (again["feedback"], again["fid"], again["fnote"]) == (0, turn["fid"], "eksik")
    assert store._run("SELECT COUNT(*) FROM feedback")[0][0] == 1
    assert web.post("/sohbet/api/konusma/ad", json={"id": ident, "title": "  Yeni   ad "}).json()["ok"]
    assert web.get("/sohbet/api/konusmalar").json()["conversations"][0]["title"] == "Yeni ad"
    assert web.get("/sohbet/api/durum").json()["remaining"] == 8

    # başkası göremez, değiştiremez, silemez, devam edemez
    other = TestClient(app, base_url="https://testserver")
    other.cookies.set("sohbet_oturum", store.open_session("c@d.co"))
    assert other.get("/sohbet/api/konusma", params={"id": ident}).status_code == 404
    assert other.get("/sohbet/api/konusmalar").json()["conversations"] == []
    assert other.post("/sohbet/api/konusma/ad", json={"id": ident, "title": "x"}).status_code == 400
    assert other.post("/sohbet/api/konusma/sil", json={"id": ident}).json()["deleted"] == 0
    assert other.post("/sohbet/api/sor", json={"question": "q", "conversation": ident}).status_code == 404

    # saklama kapalı: konuşma açılmaz, geçmiş tarayıcıdan gelir
    assert web.post("/sohbet/api/ayarlar", json={"keep": False}).json()["keep"] is False
    temp = web.post("/sohbet/api/sor", json={"question": "Geçici?", "history": [{"q": "önce", "a": "cevap"}]})
    assert '"conversation"' not in temp.text and client.calls[2]["messages"][0]["content"] == "önce"
    assert len(web.get("/sohbet/api/konusmalar").json()["conversations"]) == 1
    assert web.post("/sohbet/api/ayarlar", json={"keep": "evet"}).status_code == 400

    # silme: tek tek ve hepsi; hesap silinince konuşmalar da gider
    assert web.post("/sohbet/api/konusma/sil", json={"id": ident}).json()["deleted"] == 1
    assert store._run("SELECT COUNT(*) FROM turns")[0][0] == 0
    store._run("UPDATE users SET keep_history = 1 WHERE email = 'a@b.co'")
    client.replies += [reply(text_block("Bir.")), reply(text_block("İki."))]
    web.post("/sohbet/api/sor", json={"question": "Bir"})
    web.post("/sohbet/api/sor", json={"question": "İki"})
    assert web.post("/sohbet/api/konusma/sil", json={"all": True}).json()["deleted"] == 2
    client.replies.append(reply(text_block("Üç.")))
    web.post("/sohbet/api/sor", json={"question": "Üç"})
    assert store._run("SELECT COUNT(*) FROM turns")[0][0] == 1
    store.remove_user("a@b.co")
    assert store._run("SELECT COUNT(*) FROM conversations")[0][0] == 0
    assert store._run("SELECT COUNT(*) FROM turns")[0][0] == 0


def test_old_database_gets_keep_history(tmp_path):
    import sqlite3
    from risale_mcp.sohbet_hesap import Store
    path = tmp_path / "eski.db"
    with sqlite3.connect(path) as c:
        c.execute("CREATE TABLE users (email TEXT PRIMARY KEY, password TEXT NOT NULL, created REAL NOT NULL, "
                  "failures INTEGER NOT NULL DEFAULT 0, locked_until REAL NOT NULL DEFAULT 0, last_login REAL)")
        c.execute("INSERT INTO users (email, password, created) VALUES ('a@b.co', 'x', 0)")
    store = Store(path)
    assert sohbet.Conversations(store).keeps("a@b.co") is True


@needs_db
def test_source_text_arabic_refs(library):
    """S13.7 (1): metin panelinde âyet ve hadis satırı, hadisin notu ve nâşirin meali (Kaynaklar listesinde değil)."""
    chat = sohbet.Chat(library, FakeClient([]))
    base = "sualar/13/talebe-i-ulumun-hatta-uykusu-dahi"
    data = sohbet.source_text(chat, f"{base}/c004..c010")
    by_id = {s["id"]: s for s in data["sentences"]}
    hadis = by_id[f"{base}/c004"]["refs"]
    assert [(r["line"], r["meal"], r["publisher"]) for r in hadis] == [
        ("Hadis: el-Aclûnî, Keşfü'l-Hafâ: 1:55 (doğrulanmadı)", "İşlerin en hayırlısı zorlu olanıdır.", True)]
    assert sohbet._ibare_labels([by_id[f"{base}/c004"]["arabic"][0]["text"]]) == [hadis[0]["ibare"]]
    assert [(r["line"], r["meal"]) for r in by_id[f"{base}/c010"]["refs"]] == [
        ("Âyet: Âl-i İmrân Sûresi, 3:173", "Bize Allah yeter. O ne güzel vekildir.")]
    assert "refs" not in by_id[f"{base}/c005"]


@needs_db
def test_source_text_meal_ibare(library):
    """S42: her meal kendi Arapça ibaresiyle; aynı âyetin adresi sonda bir kez (kullanıcının gösterdiği yer)."""
    base = "isaratul-icaz/sure-i-bakara/7/mukaddime-2/yedincisi"
    data = sohbet.source_text(sohbet.Chat(library, FakeClient([])), f"{base}/c050..c052")
    by_id = {s["id"]: s for s in data["sentences"]}
    assert by_id[f"{base}/c050"]["refs"] == [
        {"ibare": "خَتَمَ", "meal": "Mühürledi."}, {"ibare": "غِشَاوَةٌ", "meal": "Perde."},
        {"ibare": "خَتَمَ اللّٰهُ", "meal": "Allah mühürledi."}, {"line": "Bakara Sûresi, 2:7", "publisher": True}]
    assert by_id[f"{base}/c052"]["refs"] == [
        {"ibare": "خَتَمَ", "meal": "Mühürledi.", "line": "Bakara Sûresi, 2:7", "publisher": True}]


def test_ref_rows():
    """S42: cümlenin tamamı Arapçaysa eski biçim; ayrı adresler kendi satırında; mealsizler adresin önünde birlikte."""
    part = lambda text, line, meal=None: {"text": text, "line": line, "meal": meal}
    assert sohbet._ref_rows("«اب» .", [part("اب", "Âyet: x", "m")]) == [{"line": "Âyet: x", "meal": "m"}]
    rows = sohbet._ref_rows("اب ile جد", [part("اب", "x", "m"), part("جد", "y", "n")])
    assert [sohbet.ref_line(r, "nâşirin meali") for r in rows] == [
        "\u200eاب\u200e : m · x · nâşirin meali", "\u200eجد\u200e : n · y · nâşirin meali"]
    rows = sohbet._ref_rows("اب ile جد", [part("اب", "x"), part("جد", "x")])
    assert rows == [{"ibare": "اب ، جد", "line": "x"}] and sohbet.ref_line(rows[0], "p") == "\u200eاب ، جد\u200e · x"
    rows = sohbet._ref_rows("اب ile جد", [part("اب", "", "m"), part("جد", "", "n")])     # adressiz mealler
    assert [sohbet.ref_line(r, "p") for r in rows] == ["\u200eاب\u200e : m", "\u200eجد\u200e : n", "p"]
    # uzun ibare kısalır, aynı başlayanlar ayrışana kadar uzar, baştaki ve sondaki işaret düşer
    assert sohbet._ibare_labels(["﴿ ا ب ج د ه و ز ح ﴾"]) == ["ا ب ج د…"]
    assert sohbet._ibare_labels(["ا ب ج د ه و ز ح", "ا ب ج د ي و ز ح"]) == ["ا ب ج د ه…", "ا ب ج د ي…"]


@needs_db
def test_source_text_no_internal_marker(library):
    """S42: kaynağın "REF-TODO" işareti adres diye görünmez."""
    ident = "nokta/kisim-01/burhan-03/birincisi/c009"
    data = sohbet.source_text(sohbet.Chat(library, FakeClient([])), ident)
    refs = [r for s in data["sentences"] if s["id"] == ident for r in s["refs"]]
    assert len(refs) == 4 and not any("REF-" in r.get("line", "") for r in refs)


@needs_db
def test_inline_quote_is_checked_like_a_block(checker):
    """Sohbette cümleye örülmüş kısa alıntı serbest (2026-11-26): sayfa onu da denetler ve asıl yerine taşır."""
    checked = sohbet.check(checker, f'Müellif şöyle der: "{TEXT_32}" [[{C31}]] ve devam eder.')
    assert checked.counts["fixed"] == 1 and checked.sources[0]["id"] == C32
    assert checked.markdown == f'Müellif şöyle der: "{TEXT_32}" [1] ve devam eder.'


@needs_db
def test_s13_11_quote_over_two_sentences_moves_to_their_range(checker):
    # Sonnet, Lemeât: iki cümlelik alıntı ilk cümleye işaretlendi; dizin cümle başına olduğu için taşınamıyordu.
    # Yanındaki, aralıkta kalan işaret de düşer (tek numara).
    quote = "Şu eserimde üstadım; Kur'ân'dır. Kitabım; hayattır."
    checked = sohbet.check(checker, f'"{quote}" [[lemeat/ifade-i-meram/c018]] [[lemeat/ifade-i-meram/c019]]\n')
    assert [s["id"] for s in checked.sources] == ["lemeat/ifade-i-meram/c018..c019"]
    assert checked.markdown == f'"{quote}" [1]\n' and checked.counts["unverified"] == 0


@needs_db
def test_s13_11_moved_mark_next_to_same_mark_is_one_number(checker):
    quote = "Bu benim değil; Risale‑i Nur’un kerâmetidir."
    base = "emirdag-lahikasi/emirdag-lahikasi-1/32"
    checked = sohbet.check(checker, f'"{quote}" [[{base}/c006..c007]] [[{base}/c008]]')
    assert checked.markdown == f'"{quote}" [1]' and checked.raw == f'"{quote}" [[{base}/c008]]'


@needs_db
def test_s13_11_publisher_meal_is_not_unverified(checker):
    # Sonnet, ümitsizlik: hadisin nâşir mealini tırnakla verip işaretledi; "doğrulanamadı" görünüyordu.
    ident = "hutbe-i-samiye/arabi-hutbe-i-samiye-eserinin-tercumesi/kelime-02/c010"
    checked = sohbet.check(checker, f'"Bir şey bütünüyle elde edilmezse, tamâmen de terk edilmez." [[{ident}]]')
    assert checked.counts["unverified"] == 0 and not checked.problems
    assert checked.sources[0]["id"] == ident and "problem" not in checked.sources[0]
    # meale benzemeyen uydurma söz yine doğrulanamaz
    assert sohbet.check(checker, f'"Bu söz ne metinde ne mealde geçer, uydurmadır." [[{ident}]]').counts["unverified"] == 1


@needs_db
def test_s13_11_block_quote_mid_line_gets_its_own_line(checker):
    text = ('Şöyle söyler: > "Eski Said’in en son te\'lifi ve yirmi gün Ramazan’da te\'lif edilen, kendi kendine manzûm '
            'gelen “Lemeât” risalesidir." [[lemalar/32/c001]] > "Sözler Mecmuası’nda neşredilmiştir." [[lemalar/32/c002]]')
    checked = sohbet.check(checker, text)
    lines = checked.markdown.split("\n")
    assert lines[0] == "Şöyle söyler:" and lines[2].startswith('> "Eski') and lines[4] == '> "Sözler Mecmuası’nda neşredilmiştir." [2]'
    assert sohbet._split_blocks("a > b ve c") == "a > b ve c"          # karşılaştırma dokunulmaz


def test_s13_11_lone_sentence_number_is_a_leak():
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}), "Bir cümlesi (c013 sonrası karşılaştırma) yok.")
    assert checked.markdown == "Bir cümlesi (sonrası karşılaştırma) yok." and checked.counts["leaks"] == 1


@needs_db
def test_quote_of_short_sentences_marked_with_its_last_moves_to_the_range(checker):
    """B20 Tur 1 (DK02): dört kısa cümlelik alıntı yalnız sonuncusuyla işaretlenmişti, ilk cümle iki kelime olduğu
    için yeniden yerleştirilmiyordu."""
    quote = "Rubûbiyet'ine karışmamalı. Tedbiri O'na bırakmalı. Hikmetine i'timâd etmeli. Rahmetini ittiham etmemeli."
    checked = sohbet.check(checker, f'> "{quote}" [[sozler/23/mebhas-01/nokta-05/c039]]')
    assert checked.counts["fixed"] == 1 and checked.counts["unverified"] == 0
    assert checked.sources[0]["id"] == "sozler/23/mebhas-01/nokta-05/c036..c039"



@needs_db
def test_mark_without_the_hasiye_path_goes_to_the_hasiye_read(checker):
    """B20 Tur 2 (MN06): Ta'likat'ın Arapçasında hâşiye cümleleri `…/hadd/c062..c065` diye işaretlendi (ana metinde 38
    cümle var), işaret siliniyordu. Model hâşiyeyi okuduysa o aralığa gider; okumadıysa silinir."""
    home = "talikat-arabi/hadd/c001/h1"
    read = {f"{home}/c{i:03d}" for i in range(1, 70)}
    text = "Cevabı mantıkçıların hadd ve resmi böyle sınırladıklarıdır [[talikat-arabi/hadd/c062..c065]]. Son."
    checked = sohbet.check(checker, text, read)
    assert [s["id"] for s in checked.sources] == [f"{home}/c062..c065"] and checked.counts["dropped"] == 0
    checked = sohbet.check(checker, text, set())
    assert checked.sources == [] and checked.counts["dropped"] == 1


@needs_db
def test_block_of_separately_quoted_paragraphs_with_one_mark_is_checked_piece_by_piece(checker):
    """B20 Tur 2 (FK07): iki ayrı tırnaklı paragraf tek blokta tek işaretle (c004..c007) yazıldı, ikisi de metinde
    aynen var, ama arada c005–c006 olduğu için tek söz diye aranınca "doğrulanamadı" oluyordu."""
    text = ('> "Ruhsat‑ı şer\'iye olan kasr-ı namaz ve takdim-te\'hir; vesâit-i nakliye bir kararda olmadığı için, '
            'onlara bina edilmez."\n>\n> "Elcevab: Tayyare ve şimendiferde abdest alıp, vaktinde namazını kılmak, '
            'yayan serbest gidenlerden daha ziyâde müşkülât bulunduğu için, ruhsata sebebiyet verir." '
            '[[barla-lahikasi/kastamonu-ve-emirdagi-hayatinda-iken/293/c004..c007]]\n\nSon.')
    checked = sohbet.check(checker, text)
    assert checked.counts["unverified"] == 0 and not any(x.get("unverified") for x in checked.sources)
    assert sohbet._quote_text('"Bir söz burada."\n\n"İkinci söz burada."') == "Bir söz burada. … İkinci söz burada."

def test_lone_id_with_a_suffix_leaves_no_suffix():
    """B20 Tur 1 (UM01): "c007'deki cümle" kimliği silinince "'deki cümle" kalıyordu: ek de gider."""
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}),
                           "Ümitsizlik alıyor: c007'deki cümle bunu söyler. Aynısı sozler/10/c012’de de var.")
    assert checked.markdown == "Ümitsizlik alıyor: cümle bunu söyler. Aynısı de var." and checked.counts["leaks"] == 2


def test_half_closed_mark_is_completed_not_left_as_a_stub():
    """B20 Tur 2 (FK07): "([[klasik:…/p050])" tek ayraçla kapanmıştı, kimlik düz kimlik diye silinince okuyucuya
    "([[klasik:])" kalıyordu."""
    text = "Kitap bunu delil gösterir ([[klasik:kessaful-kina/5/13/1/p050]). Sonra devam eder."
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}), text, foreign=lambda *a, **k: [])
    assert checked.markdown == "Kitap bunu delil gösterir. Sonra devam eder." and checked.counts["leaks"] == 0
    assert sohbet.HALF_CLOSED_MARK.sub(r"[[\1]]", "a [[x/c001]] b [[y/c002] c") == "a [[x/c001]] b [[y/c002]] c"


def test_ids_joined_by_a_conjunction_leave_no_empty_parens():
    """B16 Tur 14 (BS74): "(p031 ve p042)" silinince "(ve )" kalıyordu."""
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}), "Ayrı tutar (p031 ve p042). Sonra (p038) bina eder (asm).")
    assert checked.markdown == "Ayrı tutar. Sonra bina eder (asm)." and checked.counts["leaks"] == 3


def test_a_dropped_mark_leaves_no_empty_parens():
    """B16 Tur 26 (RH132): düşen işaretin ayracı kalıyordu ("başlığı altındadır ()."); işaretin iki yanı ayrı
    parçalar olduğu için kimlik temizliği görmüyordu."""
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}),
                           'Bâbın adı "Bâbu fi\'r-rahme" başlığı altındadır ([[hadis:abudawud/k32/b066]]). Sonra (asm).')
    assert checked.markdown == 'Bâbın adı "Bâbu fi\'r-rahme" başlığı altındadır. Sonra (asm).'
    assert checked.counts["dropped"] == 1 and "()" not in checked.raw


def test_s13_11_colon_without_quote_becomes_full_stop():
    assert sohbet._dangling_colons("Sonra iki yön belirtilir: [[a/c002]]\n\nBu yönler…") == \
        "Sonra iki yön belirtilir. [[a/c002]]\n\nBu yönler…"
    kept = "Şöyle der: [[a/c002]]\n\n> \"…\""                          # ardından blok gelirse dokunulmaz
    assert sohbet._dangling_colons(kept) == kept
    assert sohbet._dangling_colons("Üç yer: [[a/c002]]\n- bir") == "Üç yer: [[a/c002]]\n- bir"


def test_s13_11_colon_before_heading_and_sentence_numbers():
    assert sohbet._dangling_colons("Tekrar ettiğini belirtiyor: [[a/c005]]\n\n**Yorum**") == \
        "Tekrar ettiğini belirtiyor. [[a/c005]]\n\n**Yorum**"
    checked = sohbet.check(NS(refresh=lambda: None, nodes={}), "1. **Şu'le, İkinci Kısım** (46. cümle), şöyle geçer.")
    assert checked.markdown == "1. **Şu'le, İkinci Kısım**, şöyle geçer."


def test_s13_12_survey_tool_and_other_places(library):
    import json as _json
    chat = sohbet.Chat(library, client=None)
    assert chat.messages([], "ihlas")[-1]["content"] == "ihlas"            # S34: soru tarifsiz gider
    assert asyncio.run(chat.tools())[0][-1]["name"] == "survey"
    dossier = {"candidates": [{"id": "lemalar/20", "ref": "Lem'alar › Yirminci Lem'a"},
                              {"id": "lemalar/21", "ref": "Lem'alar › Yirmibirinci Lem'a"}],
               "others": [{"id": "sualar/13", "ref": "Şualar › Onüçüncü Şuâ"}]}
    calls = [("survey", {"topic": "ihlas"}, _json.dumps(dossier), False)]
    listed = sohbet.other_places(calls, [{"id": "lemalar/20/sebeb-02/c007"}])
    assert listed.startswith("**Konunun geçtiği öbür yerler**")
    assert "Yirmibirinci" in listed and "Onüçüncü" in listed and "Yirminci Lem'a" not in listed
    assert sohbet.other_places([], []) == ""


@needs_db
def test_s13_12_survey_tool_runs_locally(library):
    import json as _json
    chat = sohbet.Chat(library, client=None)
    block = NS(id="t1", name="survey", input={"topic": "ihlas", "terms": ["ihlâs*", "ihlas*"]})
    result = asyncio.run(chat._call_tool(block))
    assert not result.get("is_error")
    ids = [c["id"] for c in _json.loads(result["content"])["candidates"]]
    assert set(ids[:2]) == {"lemalar/20", "lemalar/21"}          # sıra anlamsal aramaya göre değişebilir
    assert asyncio.run(chat._call_tool(NS(id="t2", name="survey", input={})))["is_error"]


def test_s13_13_other_places_skip_earlier_reads_and_full_list():
    import json as _json
    dossier = {"candidates": [{"id": "nokta/kisim-02", "ref": "Nokta › İkinci Kısım"},
                              {"id": "sualar/11", "ref": "Şualar › Meyve Risalesi",
                               "also_in": [{"id": "tarihce-i-hayat/x", "ref": "Tarihçe-i Hayat › X"}]},
                              {"id": "sualar/9", "ref": "Şualar › Dokuzuncu Şuâ"},
                              {"id": "muhakemat/makale-03", "ref": "Muhakemat › Unsuru'l-Akîde"}]}
    calls = [("survey", {"topic": "haşir"}, _json.dumps(dossier), False),
             ("read_section", {"section": "sualar/9", "max_words": 1800}, "{}", False)]
    history = [{"q": "haşir", "a": "… [[muhakemat/makale-03/maksad-03/c003]] …",
                "r": ["read_section(section=nokta/kisim-02/hasir, max_words=900)"]}]
    earlier = sohbet.earlier_places(history)
    assert earlier == {"nokta/kisim-02/hasir", "muhakemat/makale-03/maksad-03/c003"}
    listed = sohbet.other_places(calls, [], earlier)
    # önceki turda okunan (Nokta), alıntılanan (Muhakemat) ve bu cevapta okunan (Dokuzuncu Şuâ) "okunmadı" diye girmez
    assert listed.splitlines()[2:] == ["- Şualar › Meyve Risalesi (Tarihçe-i Hayat'ta da)"]


def test_a5_3_one_list_of_places():
    """A5.3: taramanın iki eki tek listede: öbür kütüphaneler önce, Risale sonra; satır neden orada olduğunu ve
    okunup okunmadığını söyler; sayfaya JSON bloğu."""
    import json as _json
    from risale_mcp import yerler
    page = {"listing": [{"id": "sozler/10", "ref": "Sözler › Onuncu Söz", "why": ["heading", "words", "meaning"],
                         "words": 80, "closest": ["sozler/10/c002"]},
                        {"id": "sualar/11", "ref": "Şualar › Meyve Risalesi", "why": ["meaning"], "words": 0,
                         "also_in": [{"id": "tarihce-i-hayat/x", "ref": "Tarihçe-i Hayat › X"}]}],
            "listing_total": 2, "query": "haşir* OR haşr*", "count": {"sentences": 80, "places": 1},
            "terms": ["haşir*", "haşr*"]}
    libraries = {"tefsir": {"query": "الحشر", "words": ["الحشر"], "total": 2340, "by_work": {"razi": 610, "alusi": 420},
                            "places_total": 900, "rows": [{"verse": "59:2", "ref": "Haşr 59:2", "works": 9,
                                                           "sentences": 14, "why": ["words"],
                                                           "units": ["razi/59/2", "alusi/59/2-4"]}]}}
    read = sohbet.mentioned_fn([], [{"id": "tefsir:razi/59/2/c003"}], {"sualar/11/mesele-01"})
    text = yerler.block(page, libraries, read)
    assert text.startswith(":::yerler\n") and text.endswith("\n:::")
    data = _json.loads(text.splitlines()[1])
    assert data["title"] == "Konunun geçtiği yerler: Tefsirlerde 900 âyet · Risale-i Nur'da 2 yer"
    tefsir, risale = data["lists"]
    assert tefsir["lib"] == "tefsir" and risale["lib"] == "risale"
    assert tefsir["rows"][0]["read"] and tefsir["rows"][0]["why"] == ["9 tefsir", "14 cümlede kelime"]
    assert "Fahreddîn er-Râzî 610" in tefsir["summary"] and tefsir["words"] == ["الحشر"]
    onuncu, meyve = risale["rows"]
    assert onuncu["why"] == ["başlıkta", "80 cümlede kelime", "anlamca yakın"] and not onuncu["read"]
    assert meyve["read"] and meyve["also"] == "Tarihçe-i Hayat'ta da" and meyve["why"] == ["anlamca yakın"]
    assert "kelimeler 80 cümlede, 1 yerde geçiyor" in risale["summary"]
    assert ";" not in text                                   # okuyucuya giden metinde noktalı virgül yok
    assert yerler.block(None, {}, read) == ""
    # "Risale-i Nur'dan" modunda öbür kütüphane yok: yalnız Risale
    only = _json.loads(yerler.block(page, None, read).splitlines()[1])
    assert [x["lib"] for x in only["lists"]] == ["risale"]


def test_a5_4_concordance_marks_words():
    from risale_mcp import yerler
    text = "Haşrin ispatı; haşir ve neşir. Hasret değil."
    spans = [text[a:b] for a, b in yerler.marks(text, "haşir* OR haşr*", word_starts=True)]
    # arama gibi sayar: ş = s olduğu için "haşr*" "Hasret"i de tutar (kullanıcının kararı, 2026-11-26; sayım da öyle)
    assert spans == ["Haşrin", "haşir", "Hasret"]
    arabic = "فصبر جميل والصبر خير وبالصبرين"
    assert [arabic[a:b] for a, b in yerler.marks(arabic, "الصبر OR صبر")] == ["فصبر", "والصبر"]


@needs_db
def test_s13_13_survey_counts_and_keeps_the_full_list_from_the_model(library):
    import json as _json
    from risale_mcp import dosya
    result = dosya.survey(library, "haşir", ["haşir*", "haşr*"])
    places = {p["id"]: p for p in result["places"]}
    assert result["count"]["places"] == len(result["places"]) and "total_places" not in result
    assert result["count"]["sentences"] == sum(p["sentences"] for p in result["places"])
    # Tarihçe'deki Meyve parçası Meyve'ye katılır; Dokuzuncu Şuâ (Onuncu Söz'ün lâhikası) ayrı risale kalır
    meyve = "tarihce-i-hayat/besinci-kisim-denizli-hayati/meyvenin-altinci-ve-yedinci-meseleleri"
    assert meyve not in places and meyve in [x["id"] for x in places["sualar/11"]["also_in"]]
    assert "sualar/9" in places and "sozler/10" in places
    chat = sohbet.Chat(library, client=None)
    block = NS(id="t1", name="survey", input={"topic": "haşir", "terms": ["haşir*", "haşr*"]})
    out = asyncio.run(chat._call_tool(block))
    assert sohbet.PAGE_ONLY in out and "places" not in _json.loads(out["content"])


def test_s13_14_scope_note():
    import json as _json
    page1 = {"section": "nokta/kisim-02/hasir", "ref": "Nokta › İkinci Kısım › Haşir",
             "coverage": {"sentences": "1–65", "of": 350},
             "points_to": [{"sentence": "nokta/kisim-02/hasir/c003",
                            "to": [{"id": "isaratul-icaz", "ref": "İşaratü'l-İ'caz"}]}]}
    whole = {"section": "sozler/29/maksad-02/esas-02", "ref": "Sözler › Yirmidokuzuncu Söz › İkinci Maksad › İkinci Esâs",
             "points_to": [{"sentence": "sozler/29/maksad-02/esas-02/c009", "to": [{"id": "nokta", "ref": "Nokta"}]}]}
    passage = {"section": "sualar/9/mukaddime", "section_ref": "Şualar › Dokuzuncu Şuâ › Mukaddime",
               "of_section": {"sentences": 1, "of": 1}, "sentences": [{"id": "sualar/9/mukaddime/c001"}]}
    calls = [("search", {"query": "haşir"}, '{"results": [{"id": "sozler/10/c002"}]}', False),
             ("read_section", {"section": "nokta/kisim-02/hasir"}, _json.dumps(page1), False),
             ("read_section", {"section": "sozler/29/maksad-02/esas-02"}, _json.dumps(whole), False),
             ("get_passage", {"id": "sualar/9/mukaddime/c001"}, _json.dumps(passage), False)]
    sources = [{"id": "sozler/10/c002", "cite_as": "Sözler › Onuncu Söz › “Geçen…”"},
               {"id": "nokta/kisim-02/hasir/c005", "cite_as": "Nokta › İkinci Kısım › Haşir › “İşte…”"},
               {"id": "sualar/9/mukaddime/c001", "cite_as": "Şualar › Dokuzuncu Şuâ › Mukaddime › “Haşir…”"}]
    note = sohbet.scope_note(calls, sources)
    lines = note.splitlines()
    assert lines[0] == (":::ek Bu cevabın dayandığı okumalar: 1 yer kısmen okundu, 1 gönderme okunmadı, "
                        "1 yer okunmadan") and lines[-1] == ":::"
    assert "Nokta › İkinci Kısım › Haşir (65/350 cümle)" in note
    assert "İşaratü'l-İ'caz (gönderen: nokta/kisim-02/hasir)" in note            # kütüphanesiz: kimlik
    assert "Nokta (gönderen" not in note                                        # okunan Nokta'nın içi: izlendi
    assert "Okunmadan, yalnız arama sonucundan dayanılanlar:** Sözler › Onuncu Söz" in note
    assert "Okunanlar:** Sözler › Yirmidokuzuncu Söz › İkinci Maksad › İkinci Esâs" in note
    # önceki turda okunan gönderme hedefi okunmamış sayılmaz; okuma yoksa not yok
    earlier = [{"q": "x", "a": "", "r": ["read_section(section=isaratul-icaz/sure-i-bakara/4, max_words=900)"]}]
    assert "gönderme okunmadı" not in sohbet.scope_note(calls, sources, earlier)
    assert sohbet.scope_note(calls[:1], sources) == ""
    # gönderme yalnız cevabın dayandığı bölümden: Nokta'ya dayanılmadıysa İşârât göndermesi gösterilmez
    assert "gönderme okunmadı" not in sohbet.scope_note(calls, [s for s in sources if not s["id"].startswith("nokta")])



def test_scope_note_paths_in_english():
    """S13.20 (2026-12-14): İngilizce sayfada kapsam notunun yolları Kaynaklar'daki gibi İngilizce; Türkçede aynen."""
    import json as _json
    from risale_mcp import dil

    class Checker:
        nodes = {"sualar/7/bab-2/menzil-3": None}

        def localize(self, ref, node_id, lang):
            return ref.replace("Şualar › Yedinci Şuâ", "The Rays › The Seventh Ray")

    page = {"section": "sualar/7/bab-2/menzil-3", "ref": "Şualar › Yedinci Şuâ › Üçüncü Menzil",
            "coverage": {"sentences": "1–9", "of": 14}}
    calls = [("read_section", {"section": page["section"]}, _json.dumps(page), False)]
    assert "Şualar › Yedinci Şuâ › Üçüncü Menzil (9/14 cümle)" in sohbet.scope_note(calls, [], checker=Checker())
    token = dil.LANG.set("en")
    try:
        note = sohbet.scope_note(calls, [], checker=Checker())
    finally:
        dil.LANG.reset(token)
    assert "The Rays › The Seventh Ray › Üçüncü Menzil (9/14 sentences)" in note

# ------------------------------------------------------------ S13.16: küçük açıklar

IFADE = "lemalar/29/ifade-i-meram/c001"


def test_s13_16_unclear_language_is_turkish():
    assert "whose language is unclear" in sohbet.instructions("Risale MCP")


@needs_db
def test_s13_16_wrong_piece_of_joined_quote_is_replaced_by_the_text(checker):
    checked = sohbet.check(checker, f'> "Kur\'ân-ı Mu\'cizü\'l-Beyânın … gibi âyetlerle emrettiği tefekküre teşvik '
                                    f'ettiği …" [[{IFADE}]]')
    assert checked.counts["repaired"] == 1 and checked.counts["unverified"] == 0
    assert "tefekkür mesleğine teşvik ettiği" in checked.markdown and "tefekküre teşvik" not in checked.markdown
    assert "problem" not in checked.sources[0]


@needs_db
def test_s13_16_piece_without_counterpart_is_dropped(checker):
    checked = sohbet.check(checker, f'> "On üç seneden beri kalbim … uçan kuşlar gibi gökte gezen fikirler …" [[{IFADE}]]')
    assert checked.counts["repaired"] == 1 and "kuşlar" not in checked.markdown
    assert '"On üç seneden beri kalbim …" [1]' in checked.markdown


@needs_db
def test_s13_16_quote_with_no_true_piece_stays_unverified(checker):
    checked = sohbet.check(checker, f'> "Tamamen uydurma sözler burada … başka sözler de" [[{IFADE}]]')
    assert checked.counts["repaired"] == 0 and checked.counts["unverified"] == 1


@needs_db
def test_s13_16_unmarked_quote_gets_its_source_or_a_warning(checker):
    text = ('Hadiste "Bazen bir saat tefekkür, bir sene ibadet hükmündedir" denir. Metin "bir saat tefekkür bir sene '
            'ibâdet hükmünde olduğunu" der; "tefekkür" önemlidir.\n\n'
            f'Başka yerde "{SINEK[:60]}" denir [[{SINEK_A}]].\n\n'
            f'> "{TEXT_32}"\n\n> "Bu söz hiçbir eserde bulunmayan uydurma bir sözdür."')
    checked = sohbet.check(checker, text)
    assert checked.counts["unmarked_found"] == 2 and checked.counts["unmarked_missing"] == 2
    assert 'hükmündedir" (⚠ eserlerde bu sözlerle bulunamadı)' in checked.markdown
    assert 'olduğunu" [1]' in checked.markdown and checked.sources[0]["id"] == IFADE
    assert f'"{TEXT_32}" [' in checked.markdown
    assert checked.markdown.count("[2]") == 1          # işareti aynı cümlede sonra gelen söz ikinci kez işaretlenmez
    assert '"tefekkür" önemlidir' in checked.markdown


@needs_db
def test_s13_16_unmarked_translation_and_arabic_are_left_alone(checker):
    meal = checker.refresh().execute("SELECT text FROM quran_translations WHERE sura = 2 AND ayah = 255").fetchone()[0]
    words = " ".join(meal.split()[:8]).strip('".,;:')
    checked = sohbet.check(checker, f'Vakıf meali: "{words}" der. Âyet "لَعَلَّكُمْ تَتَفَكَّرُونَ يَا قَوْمِ" diye geçer.')
    assert checked.counts["unmarked_found"] == 0 and checked.counts["unmarked_missing"] == 0
    assert "⚠" not in checked.markdown


@needs_db
def test_s13_16_unmarked_near_quote_of_a_read_sentence_takes_the_texts_words(checker):
    # golden K2 (2026-11-26): model "Ben filân reisin adıyla gezerim" yazdı, metin "ismiyle"
    text = 'Haydutla karşılaşınca "Ben filân reisin adıyla gezerim" der.'
    checked = sohbet.check(checker, text, read={"sozler/1/c026"})
    assert checked.counts["unmarked_near"] == 1 and checked.counts["unmarked_missing"] == 0
    assert '"Ben, filân reisin ismiyle gezerim" [1] der.' in checked.markdown
    assert checked.sources[0]["id"] == "sozler/1/c026"
    # okunmamışsa uyarı kalır
    assert sohbet.check(checker, text).counts["unmarked_missing"] == 1


# ------------------------------------------------------------ B13: tarayıcıdan bağımsız cevap

def test_job_follow_replays_from_offset():
    async def go():
        job = sohbet.Job("soru", "serbest", [], None)
        job.push("status", {"text": "a"})
        job.push("delta", {"text": "b"})

        async def later():
            await asyncio.sleep(0.01)
            job.push("done", {"raw": "b"})
            job.finish()
        asyncio.get_running_loop().create_task(later())
        return [line async for line in job.follow(1)]
    got = asyncio.run(go())
    assert [g.split("\n")[0] for g in got] == ["event: delta", "event: done"]


def test_only_finished_answers_count(tmp_path):
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    now = time.time()
    for outcome in ("done", "cancelled", "error"):
        store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
                   "seconds, outcome) VALUES (?, 'a@b.co', 'm', 1, 0, 0, 0, 0, 0, 0.01, 1, ?)", (now, outcome))
    assert sohbet.asked_today(store, "a@b.co", now) == 1


class GatedStream(FakeStream):
    """Kapı açılana kadar bekleyen model akışı (cevap sürerken sayfanın yeniden bağlanması)."""
    gate = None

    async def __aenter__(self):
        while not GatedStream.gate.is_set():
            await asyncio.sleep(0.01)
        return self


@needs_db
def test_answer_survives_and_resumes(library, tmp_path):
    import threading
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    code, _ = store.new_code("a@b.co", 10)
    store.redeem("a@b.co", code, "uzun-bir-parola")
    client = FakeClient([reply(text_block("Cevap."))])
    client.stream = lambda **params: (client.calls.append(params), GatedStream(client.replies.pop(0)))[1]
    GatedStream.gate = threading.Event()
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config())
    with TestClient(app, base_url="https://testserver") as web:
        web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
        assert web.get("/sohbet/api/sor/devam").status_code == 204
        first = {}
        thread = threading.Thread(target=lambda: first.update(r=web.post("/sohbet/api/sor", json={"question": "Soru?"})))
        thread.start()
        for _ in range(200):                               # iş başladı mı
            peek = web.get("/sohbet/api/sor/devam", params={"peek": 1})
            if peek.status_code == 200:
                break
            time.sleep(0.01)
        meta = peek.json()
        assert meta["question"] == "Soru?" and meta["finished"] is False and meta["conversation"] is None
        assert web.post("/sohbet/api/sor", json={"question": "İkinci"}).status_code == 429
        second = {}
        again = threading.Thread(target=lambda: second.update(r=web.get("/sohbet/api/sor/devam", params={"from": 0})))
        again.start()
        time.sleep(0.05)
        GatedStream.gate.set()
        thread.join(5)
        again.join(5)
        assert "event: done" in first["r"].text and "event: done" in second["r"].text
        assert '"conversation": "' in second["r"].text      # yeniden bağlanan sayfa konuşmayı da öğrenir
        # yazıldı ama ulaşmamış olabilir (telefon arkadaydı): sayfa "aldım" diyene kadar yeniden alınır
        late = web.get("/sohbet/api/sor/devam", params={"from": 1})
        ident = first["r"].headers["x-cevap"]
        assert "event: done" in late.text and late.headers["x-cevap"] == ident == meta["id"]
        for given, status in (("baska", 200), (ident, 204)):
            assert web.post("/sohbet/api/sor/alindi", json={"id": given}).json() == {"ok": True}
            assert web.get("/sohbet/api/sor/devam").status_code == status
        assert store._run("SELECT outcome FROM usage")[0][0] == "done"
        assert len(web.get("/sohbet/api/konusmalar").json()["conversations"]) == 1


@needs_db
@pytest.mark.parametrize("what", ["biri", "hepsi", "hepsi-yeni", "baskasi", "hesap"])
def test_deleting_stops_the_running_answer(library, tmp_path, what):
    """S40: cevap yazılırken konuşması silinirse cevap durur ve yazılmaz ("hepsini sil"den sonra yeni konuşma olarak
    yazılıyordu); başka konuşmanın silinmesi cevaba dokunmaz; silinen hesabın adresi kullanım satırında kalmaz."""
    import threading
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    code, _ = store.new_code("a@b.co", 10)
    store.redeem("a@b.co", code, "uzun-bir-parola")
    done = {"raw": "", "markdown": "Eski.", "sources": []}
    one, two = (sohbet.Conversations(store).add("a@b.co", None, q, done)[0] for q in ("bir", "iki"))
    client = FakeClient([reply(text_block("Cevap."))])
    client.stream = lambda **params: GatedStream(client.replies.pop(0))
    gate = GatedStream.gate = threading.Event()
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config())
    with TestClient(app, base_url="https://testserver") as web:
        web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
        body = {"question": "Yeni"} if what in ("hepsi-yeni", "hesap") else {"question": "Yeni", "conversation": one}
        got = {}
        thread = threading.Thread(target=lambda: got.update(r=web.post("/sohbet/api/sor", json=body)))
        thread.start()
        for _ in range(200):
            if web.get("/sohbet/api/sor/devam", params={"peek": 1}).status_code == 200:
                break
            time.sleep(0.01)
        if what == "hesap":
            store.remove_user("a@b.co")
        else:
            gone = {"biri": {"id": one}, "baskasi": {"id": two}}.get(what, {"all": True})
            assert web.post("/sohbet/api/konusma/sil", json=gone).json()["ok"]
        if what in ("baskasi", "hesap"):                 # öbürlerinde cevap kapı açılmadan durmalı
            gate.set()
        thread.join(5)
        gate.set()
        assert not thread.is_alive()
        text = got["r"].text
        rows = [tuple(r) for r in store._run("SELECT email, outcome FROM usage")]
        left = [r["question"] for r in store._run("SELECT question FROM turns ORDER BY ts")]
        if what == "baskasi":
            assert "event: done" in text and left == ["bir", "Yeni"] and rows == [("a@b.co", "done")]
        elif what == "hesap":
            assert left == [] and [r[0] for r in rows] == [None]
        else:
            assert sohbet.REMOVED in text and "event: done" not in text
            assert left == (["iki"] if what == "biri" else []) and rows == [("a@b.co", "cancelled")]
            assert sohbet.asked_today(store, "a@b.co") == 0


@needs_db
def test_example_conversation_still_valid(library):
    """S13.23.6: ilk girişteki örnek konuşmanın her kaynağı veritabanında durur (kimlik değişirse örnek
    `sohbet ornek` ile yeniden üretilir ve kullanıcıya gösterilir)."""
    import json
    data = json.loads(sohbet.EXAMPLE_FILE.read_text(encoding="utf-8"))
    turn = data["turns"][0]
    assert turn["q"] == sohbet.EXAMPLE_QUESTION and turn["markdown"]
    for source in turn["sources"]:
        assert library.passage(source["id"])["sentences"], source["id"]


# ------------------------------------------------------------ S14.8: işaretsiz sözün yanlış uyarıları

def test_s14_8_own_lines_follow_the_interpretation_heading():
    lines = ["## Metnin söylediği", '"a b c d"', "## Yorum", '"e f g h"', "**Ara başlık**", '"i j k l"',
             "## Sonuç", '"m n o p"', "**Yorum (bana ait)**", '"q r s t"', "**Başka**", '"u v w x"']
    assert sohbet._own_lines(lines) == {2, 3, 4, 5, 8, 9}


@needs_db
def test_s14_8_own_words_under_interpretation_get_no_warning(checker):
    made_up = "Bu söz hiçbir eserde bulunmayan uydurma bir sözdür"
    text = f'## Metnin söylediği\n\nMetin "{made_up}" der.\n\n## Yorum\n\nBugün "{made_up}" diye sorulur.'
    checked = sohbet.check(checker, text)
    assert checked.counts["unmarked_missing"] == 1 and checked.counts["unmarked_own"] == 1
    assert checked.markdown.count("⚠") == 1
    # Yorum'daki söz eserlerde bulunursa yine işaret alır
    found = sohbet.check(checker, f'**Yorum**\n\nMetin "{TEXT_32}" der.')
    assert found.counts["unmarked_found"] == 1 and "⚠" not in found.markdown


@needs_db
def test_d17_2_light_prose_is_own_zone_but_unmarked_block_still_warns(checker):
    """D17.2: hafif talimatta başlıksız düz yazının tırnaklı örnek cümlesi uyarı almaz, bulunan söz işaret alır,
    işaretsiz alıntı bloğu yine uyarı alır."""
    made_up = "Bu söz hiçbir eserde bulunmayan uydurma bir sözdür"
    prose = f'Çocuğunuza "{made_up}" diye sorabilirsiniz.'
    assert "⚠" in sohbet.check(checker, prose).markdown                     # bugünkü
    light = sohbet.check(checker, prose, own_prose=True)
    assert "⚠" not in light.markdown and light.counts["unmarked_own"] == 1
    found = sohbet.check(checker, f'Metin "{TEXT_32}" der.', own_prose=True)
    assert found.counts["unmarked_found"] == 1 and "⚠" not in found.markdown
    block = sohbet.check(checker, f'Şöyle der:\n\n> "{made_up}"', own_prose=True)
    assert "⚠" in block.markdown


@needs_db
def test_s14_8_closing_quote_of_a_marked_or_short_quote_opens_no_new_quote(checker):
    # T2 (2026-11-28): kısa Arapça sözün kapanış tırnağı ile sonraki tırnak arası "söz" sayılıyordu
    text = ('Âyetteki "هم" sözündeki çoğul zamirin üç topluluğa işaret ettiği ve cümlenin "عليهم" ile bağlandığı. '
            f'Metin "{SINEK[:60]}" [[{SINEK_A}]] der, sonra "tefekkür" gelir ve başka bir uzun ifade burada durur.')
    checked = sohbet.check(checker, text)
    assert checked.counts["unmarked_missing"] == 0 and "⚠" not in checked.markdown


@needs_db
def test_s14_8_subtitle_and_lugat_meaning_are_not_quotes(checker):
    conn = checker.refresh()
    subtitle = conn.execute("SELECT subtitle FROM nodes WHERE id = 'sozler/31'").fetchone()[0]
    meaning = conn.execute("SELECT meaning FROM lugat WHERE meaning LIKE '% % % % %' LIMIT 1").fetchone()[0]
    words = " ".join(meaning.split()[:6]).strip('".,;:')
    checked = sohbet.check(checker, f'Bu söz "{subtitle}" diye anılır. Lügatte "{words}" denir.')
    assert checked.counts["unmarked_missing"] == 0, checked.markdown


def test_s14_8_nested_guillemets_do_not_split_the_outer_quote():
    line = 'Dördüncü Kelâm, "«اَنَا» ile tâbir edilen benlik"i, yani kendisine bir vücut verme, "ikinci söz" der.'
    assert [q.group(2) for q in sohbet._unmarked_quotes_in(line)] == ["«اَنَا» ile tâbir edilen benlik", "ikinci söz"]


def test_s14_8_doubly_quoted_words_are_one_quote():
    line = 'Kendi sınırını çizer: "“Buraya kadar benim, ondan sonra O’nundur.”" der ve "ikinci söz burada" gelir.'
    assert [q.group(2) for q in sohbet._unmarked_quotes_in(line)] == ["Buraya kadar benim, ondan sonra O’nundur.",
                                                                      "ikinci söz burada"]


@needs_db
def test_s14_8_hizbul_kuran_is_hidden_from_the_chats_searches_only():
    from risale_mcp.library import Library
    hizb = "hizbul-kuranil-muazzam"
    query = "الحمد لله رب العالمين"
    plain = Library(GENEL.db, GENEL.vectors)                 # MCP sunucusunun Library'si gibi
    assert hizb in plain.search(query, limit=50)["by_work"]
    chat_library = Library(GENEL.db, GENEL.vectors)
    chat_library.search_excluded = sohbet.SEARCH_EXCLUDED
    found = chat_library.search(query, limit=50)
    assert hizb not in found["by_work"] and not any(r["id"].startswith(hizb + "/") for r in found["results"])
    assert chat_library.search(query, work=hizb)["total"] > 0          # eser verilirse aranır
    assert chat_library.search(query, group="hizb")["by_work"].get(hizb)
    seen = []

    class Index:                                              # ağsız: aramaya giden eser kümesi
        unindexed = 0

        def search(self, query, works, limit, offset):
            seen.append(works)
            return [], []
    chat_library._semantic_index = lambda: Index()
    chat_library.semantic_search("Kur'ân'dan dua ve hamd")
    chat_library.semantic_search("Kur'ân'dan dua ve hamd", work=hizb)
    assert hizb not in seen[0] and "sozler" in seen[0] and seen[1] == {hizb}
    # find_ayah: Lokmân 31:18 Hizb'de geçer (G19); sohbette yeri gelmez
    assert any(r["id"].startswith(hizb + "/") for r in plain.find_ayah("31", 18)["results"])
    hidden = chat_library.find_ayah("31", 18)
    assert not any(r["id"].startswith(hizb + "/") for r in hidden["results"])
    assert hidden["total"] == len(hidden["results"]) or hidden["total"] > 0


@needs_db
def test_s14_8_marked_quote_with_a_slip_takes_the_texts_words(checker):
    # Risale seti (2026-11-28): bir kelime farklı (K3) ve atlanmış ibare (K2) "doğrulanamadı" oluyordu
    one = sohbet.check(checker, '> "Mâdem herşeyin mikdar‑ı muntazaması, kaderi vâzıhan gösterir." '
                                '[[sozler/26/mebhas-03/mukaddime/c008]]')
    assert one.counts["repaired"] == 1 and one.counts["unverified"] == 0
    assert '"Hem, herşeyin mikdar‑ı muntazaması, kaderi vâzıhan gösterir' in one.markdown
    two = sohbet.check(checker, 'Şöyle der: "İmâm‑ı Ali\'nin Risale-i Nur\'a dair üçüncü bir kerâmetidir" '
                                '[[sualar/8/bir-ifade-i-meram/c010]].')
    assert two.counts["repaired"] == 1
    assert '"İmâm‑ı Ali’nin (Radıyallahu Anh) Risale-i Nur’a dair üçüncü bir kerâmetidir" [1]' in two.markdown
    far = sohbet.check(checker, '> "Her şey ölçülüdür ve bu ölçü kaderi gösterir." [[sozler/26/mebhas-03/mukaddime/c008]]')
    assert far.counts["repaired"] == 0 and far.counts["unverified"] == 1


# ------------------------------------------------------------ S16.4: âyetin işareti

@needs_db
def test_verse_mark_alone_shows_verse_and_translation(checker):
    from risale_mcp import ayet_isareti
    text = f"Enfâl Sûresi'nde müminler şöyle anlatılır:\n\n[[kuran:8:2]]\n\nÂyet imanın arttığını söyler [[{C32}]]."
    checked = sohbet.check(checker, text)
    assert not checked.problems
    md = checked.markdown
    assert "\n\n> " in md and "﴿٢﴾ [1]" in md and "Enfâl Sûresi, 8:2 · Türkiye Diyanet Vakfı meali: “Müminler ancak" in md
    assert "[[" not in md and checked.raw.count("[[kuran:8:2]]") == 1          # geçmişe işaret gider, âyet değil
    first = checked.sources[0]
    assert first == {"n": 1, "id": "kuran:8:2", "cite_as": "Enfâl Sûresi, 8:2", "library": "kuran",
                     "library_title": "Kur'ân-ı Kerîm", "source_name": first["source_name"]}
    assert first["source_name"] in (ayet_isareti.SOURCE_TURK, ayet_isareti.SOURCE_MEDINE)
    assert checked.sources[1]["id"] == C32


@needs_db
def test_verse_mark_after_colon_is_shown(checker):
    """B16 (A1): "…şu âyetler okundu: [[kuran:96:1-5]]" yalnız numara olmaz, âyet ayrı satırda gösterilir."""
    checked = sohbet.check(checker, "Üçüncü seferde şu âyetler okundu: [[kuran:8:2]]\n\nSonra eve döndü.")
    md = checked.markdown
    assert "okundu:\n\n> " in md and "﴿٢﴾ [1]" in md and "Türkiye Diyanet Vakfı meali" in md
    inline = sohbet.check(checker, "İman artar [[kuran:8:2]] ve sürer.").markdown
    assert "> " not in inline and "[1]" in inline                       # cümlenin içinde: yalnız numara


@needs_db
def test_verse_mark_quoted_alone_on_its_line_is_shown(checker):
    """B16 Tur 27 (KS139): `> "Âyet: [[kuran:2:17]]"` yalnız numara oluyordu ("> \"Âyet: [1]\"")."""
    for line in ('> "Âyet: [[kuran:8:2]]"', '"[[kuran:8:2]]"', '> “Âyet-i kerîme: [[kuran:8:2]]”'):
        md = sohbet.check(checker, f"Müminler şöyle anlatılır:\n\n{line}\n\nSonra eve döndü.").markdown
        assert "﴿٢﴾ [1]" in md and "Türkiye Diyanet Vakfı meali" in md and "Âyet" not in md and '"' not in md, md
    said = sohbet.check(checker, '> "Müminler ancak [[kuran:8:2]]" dedi.').markdown
    assert "Türkiye Diyanet Vakfı meali" not in said                    # cümlenin parçası: dokunulmaz


@needs_db
def test_verse_mark_inline_range_cut_and_unknown(checker):
    checked = sohbet.check(checker, "İman artar [[kuran:8:2-4]]. Bilinmeyen [[kuran:115:1]] yer.")
    assert checked.markdown == "İman artar [1]. Bilinmeyen yer."                 # cümle içinde yalnız numara
    assert checked.sources[0]["cite_as"] == "Enfâl Sûresi, 8:2-4" and checked.counts["dropped"] == 1
    long = sohbet.check(checker, "[[kuran:2:1-20]]")
    assert long.sources[0]["id"] == "kuran:2:1-8" and "ilk 8 âyeti gösterildi" in long.markdown
    # birlikte tercüme edilen âyetler: meal bir kez, aralığıyla
    shared = sohbet.check(checker, "[[kuran:3:166-167]]").markdown
    assert shared.count("İki birliğin karşılaştığı gün") == 1 and "166-167. âyetler birlikte" in shared


@needs_db
def test_verse_passage_for_side_panel(checker):
    from risale_mcp import ayet_isareti
    p = ayet_isareti.passage(checker.refresh(), "kuran:8:2-3")
    assert p["section_ref"] == "Kur'ân-ı Kerîm › Enfâl Sûresi, 8:2-3" and len(p["sentences"]) == 2
    assert p["sentences"][0]["refs"][0]["line"].startswith("Türkiye Diyanet Vakfı meali: Müminler")


def test_instructions_use_verse_marks():
    for general in (False, True):
        text = sohbet.instructions("Âyinedâr", general=general)
        assert "[[kuran:8:2]]" in text and "copy the vowelled Arabic" not in text


def test_scope_note_skips_verse_marks():
    calls = [("search_all", {"query": "iman"}, "{}", None)]
    note = sohbet.scope_note(calls, [{"n": 1, "id": "kuran:8:2", "cite_as": "Enfâl Sûresi, 8:2", "library": "kuran"}])
    assert "Enfâl" not in note


# ------------------------------------------------------------ S17.2: hesapsız soru

@needs_db
def test_guest_questions(library, tmp_path):
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    client = FakeClient([reply(text_block("Cevap."))] * 10)
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config(),
                       sohbet.Limits(guest_questions=2, guest_ip=3))
    web = TestClient(app, base_url="https://testserver")
    page = web.get("/sohbet/")
    assert page.status_code == 200 and 'data-misafir="1"' in page.text and 'name="robots"' not in page.text
    assert "soru-formu" in page.text and web.cookies.get(sohbet.GUEST_COOKIE)
    status = web.get("/sohbet/api/durum").json()
    assert status["guest"] is True and status["remaining"] is None and status["questions"] is None   # hak söylenmez
    assert web.get("/sohbet/api/konusmalar").status_code == 401             # saklanan konuşma yok
    for _ in range(2):
        r = web.post("/sohbet/api/sor", json={"question": "soru", "history": []})
        assert "event: done" in r.text and '"remaining": null' in r.text
    third = web.post("/sohbet/api/sor", json={"question": "soru", "history": []})
    assert third.status_code == 429 and third.json()["signup"] and third.json()["error"] == sohbet.GUEST_DONE
    assert not any(ch.isdigit() for ch in sohbet.GUEST_DONE)
    assert all(r["email"].startswith(sohbet.GUEST) for r in store._run("SELECT email FROM usage"))
    # çerezi silen yeni kimlik alır ama bağlantının günlük sınırına takılır (3)
    web.cookies.clear()
    web.get("/sohbet/")
    assert "event: done" in web.post("/sohbet/api/sor", json={"question": "soru", "history": []}).text
    blocked = web.post("/sohbet/api/sor", json={"question": "soru", "history": []})
    assert blocked.status_code == 429 and blocked.json()["error"] == sohbet.GUEST_DONE
    # ertesi gün çerezin özeti silinir, yalnız "misafir" kalır
    store._run("INSERT INTO reports (ts, email, reason) VALUES (?, 'misafir:abc', 'other')", (time.time(),))
    sohbet.forget_guests(store, now=time.time() + 2 * 86400)
    for table in ("usage", "reports"):
        assert {r["email"] for r in store._run(f"SELECT email FROM {table}")} == {"misafir"}


def test_guest_budget_share(tmp_path):
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
               "seconds, outcome) VALUES (?, 'misafir:abc', 'm', 1, 0, 0, 0, 0, 0, 2.5, 1, 'done')", (time.time(),))
    limits = sohbet.Limits(guest_daily=2.0)
    assert "ayrılan pay" in sohbet.guest_refusal(store, "misafir:yeni", limits, 0)
    assert sohbet.refusal(store, "a@b.co", limits) is None                 # hesaplı okuyucunun payı ayrı


# ------------------------------------------------------------ S13.19.1: paylaşım bağlantısı

def _done(text: str) -> dict:
    """SSE cevabının `done` olayı."""
    import json
    for chunk in text.split("\n\n"):
        if chunk.startswith("event: done"):
            return json.loads(chunk.split("data: ", 1)[1])
    raise AssertionError("done yok")


def test_seal_rejects_tampering(tmp_path):
    from risale_mcp import paylasim
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    sealed = paylasim.seal(store, " Soru? ", {"markdown": "Cevap [1]", "sources": [{"n": 1, "id": C32}]}, now=5)
    turn = paylasim.opened(store, sealed)
    assert turn["q"] == "Soru?" and turn["markdown"] == "Cevap [1]" and turn["ts"] == 5
    forged = {"seal": sealed["seal"].replace("Cevap", "Uydurma"), "sig": sealed["sig"]}
    assert paylasim.opened(store, forged) is None
    assert paylasim.opened(store, {"seal": sealed["seal"]}) is None and paylasim.opened(store, "x") is None
    assert paylasim.opened(Store(tmp_path / "baska.db"), sealed) is None       # başka sunucunun anahtarı
    assert paylasim.summary("> \"alıntı\" [1]\n\nKısa **cevap** [2] burada.\n\n:::ek\nek\n:::") == "Kısa cevap burada."


@needs_db
def test_share_stored_conversation(library, tmp_path, monkeypatch):
    """Saklanan konuşma: turlar veritabanından; buraya kadarı ve yalnız bu cevap; aynı kopya aynı bağlantı;
    sayfa herkese açık ve noindex, kaynağın metni çerezsiz okunur; konuşma silinince bağlantı gider."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    sent = []
    monkeypatch.setattr(sohbet, "notify", sent.append)        # telefona bildirim gitmesin
    store = Store(tmp_path / "s.db")
    for email in ("a@b.co", "c@d.co"):
        code, _ = store.new_code(email, 10)
        store.redeem(email, code, "uzun-bir-parola")
    client = FakeClient([reply(text_block(f'> "{TEXT_32}" [[{C32}]]')), reply(text_block("İkinci </script> cevap.")),
                         reply(text_block("Üçüncü."))])
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config())
    web = TestClient(app, base_url="https://testserver")
    web.cookies.set("sohbet_oturum", store.open_session("a@b.co"))
    first = _done(web.post("/sohbet/api/sor", json={"question": "Dokuzuncu Hakikat ne der?"}).text)
    assert "seal" not in first                       # saklanan turun imzası gerekmez
    ident = first["conversation"]
    web.post("/sohbet/api/sor", json={"question": "Devamı?", "conversation": ident})
    whole = web.post("/sohbet/api/paylas", json={"scope": "konusma", "conversation": ident, "n": 1}).json()
    assert whole["url"].endswith("/sohbet/p/" + whole["id"]) and "key" not in whole
    again = web.post("/sohbet/api/paylas", json={"scope": "konusma", "conversation": ident, "n": 1}).json()
    assert again["id"] == whole["id"]
    one = web.post("/sohbet/api/paylas", json={"scope": "cevap", "conversation": ident, "n": 1}).json()
    assert one["id"] != whole["id"]
    assert web.post("/sohbet/api/paylas", json={"scope": "konusma", "conversation": ident, "n": 5}).status_code == 404
    assert web.post("/sohbet/api/paylas", json={"scope": "hepsi", "conversation": ident, "n": 1}).status_code == 400
    assert [s["id"] for s in web.get("/sohbet/api/paylasimlar").json()["shares"]] == [one["id"], whole["id"]]

    viewer = TestClient(app, base_url="https://testserver")          # çerezsiz okuyucu
    shown = viewer.get(f"/sohbet/p/{whole['id']}")
    assert shown.status_code == 200 and shown.headers["x-robots-tag"] == "noindex"
    assert '<meta name="robots" content="noindex">' in shown.text and 'id="paylasim-veri"' in shown.text
    assert "<title>Dokuzuncu Hakikat ne der? · " in shown.text and 'property="og:title"' in shown.text
    assert "</script> cevap" not in shown.text and "\\u003c/script> cevap" in shown.text    # gömülü JSON kaçışlı
    data = shown.text.split('id="paylasim-veri">', 1)[1].split("</script>", 1)[0]
    import json
    snap = json.loads(data)
    assert [t["q"] for t in snap["turns"]] == ["Dokuzuncu Hakikat ne der?", "Devamı?"] and "raw" not in snap["turns"][0]
    assert snap["turns"][0]["sources"][0]["id"] == C32
    only = json.loads(viewer.get(f"/sohbet/p/{one['id']}").text.split('id="paylasim-veri">', 1)[1].split("</script>")[0])
    assert [t["q"] for t in only["turns"]] == ["Devamı?"]
    assert viewer.get("/sohbet/api/metin", params={"id": C32}).status_code == 401
    assert viewer.get("/sohbet/api/metin", params={"id": C32, "paylasim": whole["id"]}).status_code == 200
    assert viewer.get("/sohbet/p/yok-boyle").status_code == 404
    # bildirim: bir kez sayılır
    for _ in range(2):
        assert viewer.post("/sohbet/api/paylasim/bildir", json={"id": whole["id"]}).json()["ok"]
    assert store._run("SELECT reports FROM shares WHERE id = ?", (whole["id"],))[0][0] == 1
    assert len(sent) == 1 and whole["id"] in sent[0]

    # başkası kaldıramaz, sahibi kaldırır; konuşma silinince öbürü de gider
    other = TestClient(app, base_url="https://testserver")
    other.cookies.set("sohbet_oturum", store.open_session("c@d.co"))
    assert other.post("/sohbet/api/paylasim/sil", json={"id": one["id"]}).status_code == 404
    assert other.post("/sohbet/api/paylas", json={"scope": "konusma", "conversation": ident, "n": 0}).status_code == 404
    assert web.post("/sohbet/api/paylasim/sil", json={"id": one["id"]}).json()["ok"]
    assert viewer.get(f"/sohbet/p/{one['id']}").status_code == 404
    web.post("/sohbet/api/konusma/sil", json={"id": ident})
    assert viewer.get(f"/sohbet/p/{whole['id']}").status_code == 404
    # hesap silinince paylaşımları da gider
    web.post("/sohbet/api/sor", json={"question": "Yeni"})
    conv = web.get("/sohbet/api/konusmalar").json()["conversations"][0]["id"]
    web.post("/sohbet/api/paylas", json={"scope": "cevap", "conversation": conv, "n": 0})
    store.remove_user("a@b.co")
    assert store._run("SELECT COUNT(*) FROM shares")[0][0] == 0


@needs_db
def test_share_guest_sealed(library, tmp_path):
    """Hesapsız okuyucu: cevap imzalı gelir, imzalı turlar paylaşılır; değiştirilen tur reddedilir; kaldırma
    anahtarıyla."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    store = Store(tmp_path / "s.db")
    client = FakeClient([reply(text_block("Birinci.")), reply(text_block("İkinci."))])
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config(),
                       sohbet.Limits(guest_questions=5, guest_ip=5))
    web = TestClient(app, base_url="https://testserver")
    web.get("/sohbet/")
    a = _done(web.post("/sohbet/api/sor", json={"question": "Bir?", "history": []}).text)
    b = _done(web.post("/sohbet/api/sor", json={"question": "İki?", "history": [{"q": "Bir?", "a": a["raw"]}]}).text)
    turns = [{"seal": t["seal"], "sig": t["sig"]} for t in (a, b)]
    made = web.post("/sohbet/api/paylas", json={"scope": "konusma", "turns": turns}).json()
    assert made["key"] and store._run("SELECT owner FROM shares")[0][0] is None
    snap = TestClient(app, base_url="https://testserver").get(f"/sohbet/p/{made['id']}").text
    assert "Bir?" in snap and "İki?" in snap
    forged = [turns[0], {"seal": turns[1]["seal"].replace("İkinci", "Uydurma"), "sig": turns[1]["sig"]}]
    bad = web.post("/sohbet/api/paylas", json={"scope": "konusma", "turns": forged})
    assert bad.status_code == 400 and "paylaşılamıyor" in bad.json()["error"]
    assert web.post("/sohbet/api/paylas", json={"scope": "cevap", "turns": [{"q": "x"}]}).status_code == 400
    assert web.post("/sohbet/api/paylasim/sil", json={"id": made["id"], "key": "yanlis"}).status_code == 404
    assert web.post("/sohbet/api/paylasim/sil", json={"id": made["id"], "key": made["key"]}).json()["ok"]
    assert web.get(f"/sohbet/p/{made['id']}").status_code == 404


def test_b15_6_closed_risale_hides_its_tools_and_rules(library):
    """B15.6: genel sayfada Risale kapalıyken araçları gitmez (Kur'ân'ın get_ayah'ı kalır), kuralları düşer, eski
    adla çağrısı reddedilir."""
    chat = sohbet.Chat(library, client=None)
    tools, _ = asyncio.run(chat.tools((), general=True, risale_off=True))
    names = [t["name"] for t in tools]
    assert "get_ayah" in names and not [n for n in names if n.startswith("risale_")]
    assert any(n.startswith("risale_") for n in [t["name"] for t in asyncio.run(chat.tools((), general=True))[0]])
    system = chat.system_for(("tefsir",), general=True, risale_off=True)
    assert "closed the Risale-i Nur library" in system and chat.risale_general not in system
    result = asyncio.run(chat._call_tool(NS(id="t1", name="search", input={"query": "x"}), ("tefsir",),
                                         sohbet.Closed(risale=True)))
    assert result["is_error"] and "closed the Risale-i Nur" in result["content"]


# ------------------------------------------------------------ S13.19.3: devamını oku

H9 = "sozler/10/on-iki-hakikat/hakikat-09"
READ_BUDGET = {"tr": 300, "ar": 150}       # library.READ_BUDGET (kullanıcının kararı, 2026-12-02)


def _words(rows):
    return sum(len(r["text"].split()) for r in rows)


@needs_db
def test_read_on_first_view_is_the_whole_paragraph(library):
    """İlk görünüm: Türkçede işaretli cümlenin paragrafı bütün, vurgu yalnız işaretli cümlede; modelin notu gitmez."""
    data = library.read_on(f"{H9}/c005")
    paragraphs = {s["p"] for s in data["sentences"]}
    assert len(paragraphs) == 1 and data["sentences"][0]["id"] == f"{H9}/c001"
    assert [s["id"] for s in data["sentences"] if s["target"]] == [f"{H9}/c005"]
    assert data["more_before"] and data["more_after"] and "note" not in data
    assert data["section_ref"] == "Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat"


@needs_db
def test_read_on_stops_at_a_paragraph_end_and_crosses_sections(library):
    """Devamı: pay (300 kelime) dolunca paragraf sonunda durur; bölüm sınırında yeni bölümün başlığıyla sürer;
    öncesinde başka bölüme geçilirse çapanın başlığı da gelir."""
    first = library.read_on(f"{H9}/c005")
    more = library.read_on(first["sentences"][-1]["id"], "after")
    rows = more["sentences"]
    assert _words(rows) >= READ_BUDGET["tr"]
    following = library.read_on(rows[-1]["id"], "after")["sentences"][0]
    assert following["p"] != rows[-1]["p"]                     # paragrafın ortasında durmadı
    h8_last = library.conn.execute(
        "SELECT id FROM sentences WHERE node_id = ? AND hasiye = 0 ORDER BY seq DESC LIMIT 1",
        (H9.replace("09", "08"),)).fetchone()[0]
    crossing = library.read_on(h8_last, "after")["sentences"]
    assert crossing[0]["heading"] == ["Dokuzuncu Hakikat"] and not any(s.get("heading") for s in crossing[1:])
    back = library.read_on(f"{H9}/c001", "before")
    assert back["anchor_heading"] == ["Dokuzuncu Hakikat"]
    assert [s["id"] for s in back["sentences"]][-1] == h8_last  # okuma sırasıyla, çapaya bitişik


@needs_db
def test_read_on_hasiye_citation_opens_its_main_sentence(library):
    """Hâşiyeye atıf (29. Lem'a'nın Türkçesi hâşiyededir): panel bağlı olduğu ana metin cümlesini gösterir, hâşiyenin
    atfedilen cümleleri `target`, öbür hâşiye cümleleri değil; Öncesi ve Devamı açıktır (2026-12-06)."""
    main = "lemalar/29/bab-04/fasil-01/c045"
    data = library.read_on(f"{main}/h3/c002..c003")
    assert main in [s["id"] for s in data["sentences"]] and not any(s["target"] for s in data["sentences"])
    notes = next(s["hasiye"] for s in data["sentences"] if s["id"] == main)
    assert [h["id"] for h in notes if h["target"]] == [f"{main}/h3/c002", f"{main}/h3/c003"]
    assert len({h["id"].rsplit("/", 1)[0] for h in notes}) == 3           # h1, h2, h3 ayrı kutular
    assert data["more_before"] and data["more_after"]
    assert data["section_ref"].startswith("Lem'alar › Yirmi Dokuzuncu Lem'a")


@needs_db
def test_read_on_section_and_work_edges(library):
    opening = library.read_on("sozler/31")
    assert opening["section_ref"] == "Sözler › Otuzbirinci Söz" and not any(s["target"] for s in opening["sentences"])
    first = library.conn.execute("SELECT id FROM sentences WHERE work = 'sozler' AND hasiye = 0 "
                                 "ORDER BY seq LIMIT 1").fetchone()[0]
    edge = library.read_on(first, "before")
    assert edge["sentences"] == [] and edge["more_before"] is False
    with pytest.raises(Exception):
        library.read_on(first, "sideways")


def test_fully_quoted_meal_gets_no_second_quote():
    """B16 Tur 22 (YS112): Vakıf'ın baştan sona tırnaklı meali (“"Ey Rabbim! …"”) ikinci tırnak almaz."""
    from risale_mcp import ayet_isareti as A
    v = A.Verses(12, 101, 101, "Yûsuf Sûresi, 12:101", [(101, "تَوَفَّنِي")], [(101, 101, '"Ey Rabbim! … kat!"')], "x")
    assert A.block(v, 1).endswith(f'{A.MEAL}: "Ey Rabbim! … kat!"')
    v.meals = [(101, 101, "Beni müslüman olarak öldür.")]
    assert A.block(v, 1).endswith(f"{A.MEAL}: “Beni müslüman olarak öldür.”")


@needs_db
def test_ayah_read_on(checker):
    """Âyette en çok 5 âyet ya da 80 kelime, en az bir âyet; sûre sınırında sûrenin adı; Kur'ân'ın ucunda durur."""
    from risale_mcp import ayet_isareti as A
    conn = checker.refresh()
    nxt = A.read_on(conn, "kuran:2:286", "after")
    assert nxt["sentences"][0]["id"] == "kuran:3:1" and nxt["sentences"][0]["heading"] == ["Âl-i İmrân Sûresi"]
    assert 1 <= len(nxt["sentences"]) <= A.READ_AYAHS
    assert all(r["line"].startswith(A.MEAL) for s in nxt["sentences"] for r in s["refs"])
    long = A.read_on(conn, "kuran:2:281", "after")
    assert [s["id"] for s in long["sentences"]] == ["kuran:2:282"]     # uzun âyet tek başına
    back = A.read_on(conn, "kuran:3:1", "before")
    assert back["sentences"][-1]["id"] == "kuran:2:286" and back["anchor_heading"] == ["Âl-i İmrân Sûresi"]
    assert A.read_on(conn, "kuran:114:6", "after") == {"sentences": [], "more_before": False, "more_after": False}
    assert A.passage(conn, "kuran:1:1")["more_before"] is False


@needs_db
def test_source_text_reads_on(library):
    """Sayfanın metin ucu (`api/metin?yon=sonra`) Risale'de `read_on`'a gider."""
    chat = sohbet.Chat(library, FakeClient([]))
    out = sohbet.source_text(chat, f"{H9}/c032", "after")
    assert out["sentences"] and not any(s["target"] for s in out["sentences"])


@needs_db
def test_unmarked_quran_phrase_goes_to_the_verse(checker):
    """B16 (A3): tırnaklı Kur'ân sözü onu alıntılayan Risale cümlesine değil âyete bağlanır."""
    text, _ = sohbet.unmarked_quotes(checker, 'Âyet "من ذا الذي يشفع عنده" der.')
    assert "[[kuran:2:255]]" in text
    assert sohbet._in_quran("يعلم ما بين أيديهم") is None                  # dört âyette: hangisi belli değil
    assert sohbet._in_quran("يعلم ما بين أيديهم", "[[kuran:2:255]]") == "kuran:2:255"
    assert sohbet._in_quran("bir Türkçe söz burada") is None


@needs_db
def test_mark_right_after_the_sentence_belongs_to_its_quote(checker):
    """B16 Tur 17 (TM86): cümlenin noktasından hemen sonra gelen işaret o cümledeki sözün işaretidir; söz ayrıca
    aranırsa aynı cümleyi kapsayan ikinci kaynak çıkıyordu ("[8] der. [9]")."""
    line = ('Yazar, ayrıntıları okuyana bırakır ve "incelerini sen kendin istihrâc et" der. [[sozler/8/c141..c142]] '
            "Buna göre fark nereye baktıklarındadır.")
    text, counts = sohbet.unmarked_quotes(checker, line)
    assert text == line and counts["unmarked_found"] == 0
    # işaretsiz cümlede söz yine aranır
    text, counts = sohbet.unmarked_quotes(checker, 'Yazar "incelerini sen kendin istihrâc et" der. Sonra başka söz.')
    assert counts["unmarked_found"] == 1 and "[[sozler/8/c142]]" in text


@needs_db
def test_a_later_mark_of_the_run_covers_the_quote(checker):
    """B16 Tur 26 (MH131): noktadan sonra yan yana iki işaret ("…bakar". [[c042]] [[c045]]); söz ikincisindeyse
    söze üçüncü işaret konmaz ("[8]. [9] [8]" çıkıyordu). Hiçbiri kapsamıyorsa söz yine kendi işaretini alır."""
    esas = "sozler/12/esas-01"
    line = (f'Buna karşılık mânâ-yı ismî ile bakan kişi "mevcûdâta mevcûdât hesabına bakar". [[{esas}/c042]] '
            f"[[{esas}/c045]]")
    text, counts = sohbet.unmarked_quotes(checker, line)
    assert text == line and counts["unmarked_found"] == 0
    other = line.replace("c045", "c043")
    text, counts = sohbet.unmarked_quotes(checker, other)
    assert counts["unmarked_found"] == 1 and f'bakar" [[{esas}/c045]]' in text


@needs_db
def test_mark_later_in_the_sentence_covers_a_near_quote(checker):
    """B16 Tur 19 (AC100): aynı cümlenin sonundaki işaret (araya başka söz girse de) sözün cümlesini kapsıyorsa
    yakın karşılıklı söz de ikinci kaynak almaz ("[8] … [9]" aynı cümle); sözleri yine metninkiyle değişir."""
    nokta = "sozler/23/mebhas-01/nokta-04"
    line = (f'Yazar bu farkı "hayvan ve insanın dünyaya gelişlerindeki farklar" üzerinden bir delil sayar ve '
            f'"bir bürhân‑ı kâtı\'dır" diye kesin bir hüküm verir [[{nokta}/c005..c006]]. Sonra başka söz.')
    read = {f"{nokta}/c{n:03d}" for n in range(1, 21)}
    text, counts = sohbet.unmarked_quotes(checker, line, read)
    assert text.count("[[") == 1 and "gelmelerindeki farkları" in text and counts["unmarked_near"] == 1
    # kapsamayan işaret: söz kendi işaretini alır
    other = line.replace("c005..c006", "c019")
    text, _ = sohbet.unmarked_quotes(checker, other, read)
    assert f"[[{nokta}/c005]]" in text and "gelmelerindeki farkları" in text


@needs_db
def test_quote_prefers_its_own_marks_sentences(checker):
    """B16 Tur 22 (MC111): cümlenin sonundaki işaretin cümlelerinde yakın karşılığı olan söz, başka eserde aynen geçen
    (okunmamış) cümleye bağlanmaz; sözleri metninkiyle değişir, ikinci işaret konmaz."""
    sec = "hanimlar-rehberi/gayet-ehemmiyetli-bir-hakikata-gayet"
    line = (f'Metne göre Risale talebelerinin evleri de "küçük bir Medrese-i Nuriye" olmalıdır. '
            f'[[{sec}/c054..c058]]')
    text, counts = sohbet.unmarked_quotes(checker, line, {f"{sec}/c{n:03d}" for n in range(1, 60)})
    assert text.count("[[") == 1 and "emirdag" not in text and counts["unmarked_near"] == 1
    assert '"küçük Medrese-i Nuriye"' in text
    assert sohbet._mark_ids(f"{sec}/c054..c056") == [f"{sec}/c054", f"{sec}/c055", f"{sec}/c056"]
    assert sohbet._mark_ids("kuran:2:255") == ["kuran:2:255"]


@needs_db
def test_verse_address_above_the_verse_is_not_a_quote(checker):
    """B16 Tur 14 (BS74): âyet işaretinin üstüne alıntı bloğu gibi yazılan adres uyarı almaz."""
    text = "> Kehf Sûresi, 18:65:\n\n[[kuran:18:65]]\n"
    out, counts = sohbet.unmarked_quotes(checker, text, note=sohbet.UNMARKED_NOTE_LIBRARIES)
    assert out == text and counts["unmarked_missing"] == 0
    for address in ("Kehf Sûresi, 18:65:", "Bakara 2:255", "Sûre-i Yâsîn, 36:82", "Âl-i İmrân Sûresi, 3:190-191"):
        assert sohbet.VERSE_ADDRESS.match(address), address
    assert not sohbet.VERSE_ADDRESS.match("Bu söz âyetin bir mânâsını gösteriyor, sonra 18:65 gelir ve uzar")


def test_same_sentence_number_and_cyrillic():
    """B16 (A4 ve Kiril harfleri)."""
    assert sohbet._same_sentence("“Abdest bozulur, temâs etme!” [7] hükmünü koymuştur. [7]") == \
        "“Abdest bozulur, temâs etme!” [7] hükmünü koymuştur."
    assert sohbet._same_sentence("Bir şey [7]. Başka cümle [7].") == "Bir şey [7]. Başka cümle [7]."
    assert sohbet._same_sentence("Bir [2] ve [3] sonra [2].") == "Bir [2] ve [3] sonra [2]."
    assert sohbet.latin_words("Varaka (Verakа) ve bi'ситtu, Русский kalır") == \
        ("Varaka (Veraka) ve bi'sittu, Русский kalır", 2)


@needs_db
def test_b16_unmarked_warning_spares_question_translation_gloss_and_plain_yorum(checker):
    """B16 Tur 2 (HD06, SY04): okuyucunun sorusundaki söz, tercümenin ardındaki açıklama paragrafı ve düz "Yorum:" ile
    açılan yorum uyarı almaz; bunların dışındaki uydurma söz yine alır."""
    q = "\"İlim Çin'de de olsa arayınız\" hadis midir?"
    checked = sohbet.check(checker, "\"İlim Çin'de de olsa arayınız\" sözü kitaplarda geçer.", question=q)
    assert "⚠" not in checked.markdown and checked.counts["unmarked_question"] == 1
    lines = sohbet.unmarked_quotes(checker, "\n\n".join([
        "İbn Hişâm şöyle verir:",
        '> "هذا ما صالح عليه محمد بن عبد الله سهيل بن عمرو" [[klasik:ibn-hisam/184/3/p002]]',
        "Yapay zekâ tercümesi: Bu, Muhammed b. Abdullah'ın Süheyl b. Amr ile yaptığı sulhtur.",
        'Buradaki "Gizli baskın ve hainlik" ise "sinsi akın ve ihanet" diye de anlaşılabilir.',
        'Sonra gelen "Bu söz hiçbir eserde bulunmayan uydurma bir sözdür" der.',
        'Yorum: Buhârî\'deki "bir sonraki yıl girip üç gün kalma" maddesi âyetle örtüşür.']))[0].split("\n\n")
    assert "⚠" not in lines[3] and "⚠" in lines[4] and "⚠" not in lines[5]


@needs_db
def test_b16_nested_quote_inside_a_marked_quote_gets_no_mark_in_the_middle(checker):
    """B16 Tur 5 (BL31): işaretli sözün içindeki iç tırnak ("Dört Nokta"yı) dış sözün açılışıyla eşleşip söz ortasına
    işaret alıyordu (`münâsebetiyle " [7]Dört Nokta"yı`). Önünde boşluk olan düz tırnak kapanış değildir."""
    lines = [
        'Bu Türkçe metinde şöyle geçer: "Bu tefsir, Kur\'ânın vücûh-u i\'câzından yalnız nazmındaki i\'câzı hàrika bir '
        'tarzda göstermesi münâsebetiyle "Dört Nokta"yı beyân ediyoruz." [[isaratul-icaz/mukaddemat/dort-nokta/c004]]',
        '"O nazımdaki cezâlet ve metâneti, "İşârâtü\'l‑İ\'câz" baştan aşağıya kadar bu cezâlet‑i nazmiyeyi beyân eder." '
        '[[sozler/25/sule-01/sua-01/suret-02/nokta-01/c002]]']
    for line in lines:
        assert sohbet.unmarked_quotes(checker, line)[0] == line
    # düz tırnaklı işaretsiz söz yine aranır
    text, counts = sohbet.unmarked_quotes(checker, 'Metin "Bu söz hiçbir eserde bulunmayan uydurma bir sözdür" der.')
    assert counts["unmarked_missing"] == 1


def test_mark_cluster_pairs_with_the_quotes_before_it():
    """B16 Tur 6 (AH17): art arda üç sözün işaretleri sonda küme; ilk işaret son sözü alıp taşınıyordu ("[3] [2] [3]")."""
    text = ('söylenir: "Demek, niyet bir rûhtur." "O rûhun rûhu da ihlâstır." Aynı yerde: '
            '"Öyle ise necât, halâs ancak ihlâs iledir." [[m/c006]] [[m/c007]] [[m/c008]]')
    assert [(i, q) for i, q, _ in sohbet.marks(text)] == [
        ("m/c006", "Demek, niyet bir rûhtur."), ("m/c007", "O rûhun rûhu da ihlâstır."),
        ("m/c008", "Öyle ise necât, halâs ancak ihlâs iledir.")]
    assert sohbet._clustered(text) == {"Demek, niyet bir rûhtur.", "O rûhun rûhu da ihlâstır.",
                                       "Öyle ise necât, halâs ancak ihlâs iledir."}
    # sayı tutmazsa bugünkü gibi: son söz ilk işarete
    two = 'Bir: "Demek, niyet bir rûhtur." "O rûhun rûhu da ihlâstır." [[m/c006]] [[m/c007]] [[m/c008]]'
    assert [q for _, q, _ in sohbet.marks(two)] == ["O rûhun rûhu da ihlâstır.", None, None]
    assert sohbet._clustered(two) == set()
    one = '"Demek, niyet bir rûhtur." [[m/c006]] [[m/c007]]'
    assert [q for _, q, _ in sohbet.marks(one)] == ["Demek, niyet bir rûhtur.", None]


def test_b16_tur11_translation_out_of_block_leaves_no_empty_quote_line():
    """B16 Tur 11 (IS60): "> alıntı\\n>\\n> Yapay zekâ tercümesi: …" tercüme bloktan çıkınca alıntının altında boş `>`
    satırı kalıyordu."""
    text = ('> "أن لا تطلق الاستعارة" [[klasik:esrarul-belaga/28/c004]]\n>\n'
            '> Yapay zekâ tercümesi: "istiâre denmez"\n\nSonra.')
    out = sohbet._translations_out_of_blocks(text)
    assert out.split("\n") == ['> "أن لا تطلق الاستعارة" [[klasik:esrarul-belaga/28/c004]]', "",
                               'Yapay zekâ tercümesi: "istiâre denmez"', "", "Sonra."]
    assert sohbet._translations_out_of_blocks("> a\n>\n> b") == "> a\n>\n> b"   # tercümesiz blok değişmez


@needs_db
def test_b16_unmarked_arabic_hadith_wording_is_not_tied_to_a_translators_arabic(checker):
    """B16 Tur 12 (HD64): hadisin lafzı ("إنما بعثت لأتمم مكارم الأخلاق") hadis kitabının paragrafında da, işaretsiz
    giriş cümlesinde de Hutbe-i Şamiye'nin Arapçasına (İhsan Kasım'ın tercümesi) bağlanıyordu. Öbür kütüphanenin
    paragrafındaki Arapça söz Risale'de aranmaz; mütercimin Arapçasında bulunan söz işaret almaz."""
    lines = sohbet.unmarked_quotes(checker, "\n\n".join([
        'Bu sözün Arapça karşılığı olan "إنما بعثت لأتمم مكارم الأخلاق" ifadesi hadis kitaplarında geçer.',
        '- Kenzü\'l-Ummâl: Sözü "إنما بعثت لأتمم مكارم الأخلاق" lafzıyla kaydeder. [[hadis:kenz/5217]]']))[0]
    assert "hutbe-i-samiye-arabi" not in lines
    assert sohbet._translator_arabic("hutbe-i-samiye-arabi/x/c002")
    assert not sohbet._translator_arabic("isaratul-icaz-arabi/x/c002") and not sohbet._translator_arabic("sozler/1/c001")
    # öbür kütüphanenin paragrafındaki Kur'ân sözü yine âyetine bağlanır
    text, _ = sohbet.unmarked_quotes(checker, 'Kurtubî "من ذا الذي يشفع عنده" der. [[tefsir:kurtubi/2/255/p001]]')
    assert "[[kuran:2:255]]" in text


def test_b16_lone_number_paragraph_joins_the_prose_before_it():
    """B16 Tur 12 (QR63): ayrı satıra yazılan işaret tek başına "[5]" paragrafı oluyordu; önceki düz paragrafın sonuna
    geçer. Başlık, alıntı bloğu, tercüme ve iki noktayla biten satırın ardındaki numaraya dokunulmaz."""
    text = "He wiped over his turban.\n\n[5]\n\nSome who allowed part:\n\n[6]\n\nNext."
    assert sohbet._lone_numbers(text) == "He wiped over his turban. [5]\n\nSome who allowed part:\n\n[6]\n\nNext."
    for kept in ['> "وأجمع العلماء"\n\n[3]', "**Başlık**\n\n[2]", "Yapay zekâ tercümesi: söz.\n\n[4] [5]",
                 "## Başlık\n\n[1]"]:
        assert sohbet._lone_numbers(kept) == kept
    assert sohbet._lone_numbers("Biri dedi.\n\n[7] [8]") == "Biri dedi. [7] [8]"


@needs_db
def test_b16_quote_from_the_title_of_a_read_section_is_no_unsourced_saying(checker):
    """B16 Tur 13 (LS70): okunan Lâhika mektubunun iki cümlelik başlığından bir parça ("Kur'ân hizmeti bize siyaseti
    yasak etmiş") "kaynağı gösterilmemiş söz" uyarısı alıyordu; tam başlık tanınıyordu, parçası değil."""
    line = 'Kastamonu Lahikası\'nda "Kur\'ân hizmeti bize siyaseti yasak etmiş" başlıklı bölümde şöyle denir.'
    read = {"kastamonu-lahikasi/1-105-mektuplar/87/c035"}
    text, counts = sohbet.unmarked_quotes(checker, line, read)
    assert text == line and counts["unmarked_missing"] == 0
    # okunmamış bölümün başlığı sayılmaz: söz yine aranır
    assert sohbet.unmarked_quotes(checker, line)[1]["unmarked_missing"] == 1


def test_b16_latin_reading_of_read_arabic_is_no_unsourced_saying(checker):
    """B16 Tur 16 (K15.2, DR79): okunan cümlenin Arapçasının Latin harfli okunuşu ("es-selâmü aleyke yâ Resûlallah")
    "kaynağı gösterilmemiş söz" uyarısı alıyordu; okunuş tercüme de özet de değildir."""
    line = 'Ağaç ve taş ona "es-selâmü aleyke yâ Resûlallah" derdi.'
    read = {"mektubat/19/mucizat-i-ahmediye-asm/isaret-11/misal-03/c001"}
    text, counts = sohbet.unmarked_quotes(checker, line, read)
    assert text == line and counts["unmarked_missing"] == 0
    # Arapçası okunmamışsa okunuş tanınmaz: söz yine aranır
    assert sohbet.unmarked_quotes(checker, line)[1]["unmarked_missing"] == 1
    # Türkçe bir söz, okunan cümlede Arapça olsa da okunuş sayılmaz
    turkish = 'Risale "dağ ve taş Peygambere selâm verirdi" der.'
    assert sohbet.unmarked_quotes(checker, turkish, read)[1]["unmarked_missing"] == 1


def test_b16_latin_reading_with_ta_marbuta_and_tanwin(checker):
    """B16 Tur 23 (CB120): "Fe'tû bi sûratin min mislihi" (okunan İşârât cümlesindeki فَأْتُوا بِسُورَةٍ مِنْ مِثْلِه۪)
    uyarı alıyordu: iskelette ة "h" sayılıyor, "sûratin"in tenvini yazıda yok."""
    line = '"Fe\'tû bi sûratin min mislihi" ifadesinin açıklaması da eserde yer alır.'
    read = {"isaratul-icaz/sure-i-bakara/23-24-ayetlerin-tefsiri-nubuvvet-hakkinda/icazin-vecihleri/c068"}
    text, counts = sohbet.unmarked_quotes(checker, line, read)
    assert text == line and counts["unmarked_missing"] == 0
    assert sohbet.unmarked_quotes(checker, line)[1]["unmarked_missing"] == 1


def test_b16_arabic_and_latin_skeletons():
    assert sohbet._arabic_skeleton("اَلسَّلَامُ عَلَيْكَ يَا رَسُولَ اللّٰهِ") == \
        sohbet._latin_skeleton("es-selâmü aleyke yâ Resûlallah")
    assert sohbet._latin_skeleton("Bismillahirrahmanirrahim") == \
        sohbet._arabic_skeleton("بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّح۪يمِ")
    # B16 Tur 23 (CB120): tâ-i merbûta vasılda "t", ardındaki tenvin yazıda yok
    verse = "فَأْتُوا بِسُورَةٍ مِنْ مِثْلِه۪"
    assert sohbet._latin_skeleton("Fe'tû bi sûratin min mislihi") == sohbet._arabic_skeleton(verse, "t")
    assert sohbet._latin_skeleton("Fe'tû bi sûratin min mislihi") != sohbet._arabic_skeleton(verse)
    assert sohbet._latin_skeleton("min") == "mn"


def test_light_instructions_keep_grounding():
    """D17.2: hafif talimatta biçim kuralları kalkar, kaynağa bağlılık kuralları aynen kalır."""
    from risale_mcp import server as s
    from risale_mcp import sohbet
    for general in (False, True):
        text = sohbet.instructions("Risale MCP", general=general, light=True)
        for block in (s.GROUNDED, s.NEVER_INVENT, sohbet.QUOTE_EXACTLY, sohbet.NO_REFERENCES, sohbet.EARLIER,
                      sohbet.VERSES, sohbet.MARK_STEP, sohbet.TEXT_APART_LIGHT):
            assert block in text
        assert s.TEXT_APART not in text and '"Yorum"' not in text and "under its own heading" not in text
        assert ("Sources: the Qur'an and the Sunna" in text) == general
    assert sohbet.Settings().light is True and sohbet.EFFORT == "low"     # D17.4: varsayılan


def test_d17_2_hadith_file_counts_as_read_in_the_earlier_note():
    """D17.2: devam sorusunun sayfa notunda hadis dosyası okunmuş sayılır (model kendini gereksiz düzeltiyordu)."""
    note = sohbet.reads_note(1, ["hadith_file(saying=Kolaylaştırın)", "hadith_file(saying=x) -> error"])
    assert note.count(sohbet.HADITH_FILE_READ) == 1 and note.startswith("Answer 1: hadith_file(saying=Kolaylaştırın) =")


@needs_db
def test_model_choice(library, tmp_path, monkeypatch):
    """A7 (kullanıcının kararı, 2026-12-28): yalnız izinli hesap seçer. Seçilen model isteğe, tura ve kullanım satırına
    gider, uzunluk seçimi ayrıca geçerlidir. Uygulamadan gelen soru (seçici yok) en son seçilen modele gider. Öbür
    hesabın `durum`unda ve cevabında model yok, isteğindeki model reddedilir."""
    from starlette.testclient import TestClient
    from risale_mcp import saglayici
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    monkeypatch.setenv("OPENROUTER_API_KEY", "x")
    store = Store(tmp_path / "s.db")
    for email in ("a@b.co", "c@d.co"):
        code, _ = store.new_code(email, 10)
        store.redeem(email, code, "uzun-bir-parola")
    client = FakeClient([reply(text_block("Cevap."))] * 5)
    chat = sohbet.Chat(library, client, Config())
    chat.clients.update({m: client for m in sohbet.CHOOSABLE})
    app = sohbet.build(chat, store, LogMailer(tmp_path / "e.log"), Config(),
                       sohbet.Limits(choosers=frozenset({"a@b.co"})))
    web = TestClient(app, base_url="https://testserver")
    key = store.open_session("a@b.co")
    web.cookies.set("sohbet_oturum", key)
    status = web.get("/sohbet/api/durum").json()
    assert [m["id"] for m in status["models"]] == list(sohbet.CHOOSABLE) and status["model"] == sohbet.MODEL
    r1 = web.post("/sohbet/api/sor", json={"question": "q", "model": "or-helium"})
    assert '"model": "or-helium+kisa"' in r1.text and '"seconds": ' in r1.text
    web.post("/sohbet/api/sor", json={"question": "q", "model": "or-sonnet", "length": "ayrintili"})
    assert web.post("/sohbet/api/sor", json={"question": "q", "model": "or-haiku"}).status_code == 403
    phone = TestClient(app, base_url="https://testserver")
    r = phone.post("/sohbet/api/v1/ask", json={"question": "q"}, headers={"Authorization": f"Bearer {key}"})
    assert r.status_code == 200 and "or-sonnet" not in r.text
    other = TestClient(app, base_url="https://testserver")
    other.cookies.set("sohbet_oturum", store.open_session("c@d.co"))
    assert "models" not in other.get("/sohbet/api/durum").json()
    for model in ("or-helium", sohbet.MODEL):
        assert other.post("/sohbet/api/sor", json={"question": "q", "model": model}).status_code == 403
    r = other.post("/sohbet/api/sor", json={"question": "q"})
    assert r.status_code == 200 and '"model"' not in r.text and '"seconds"' not in r.text
    assert [c["model"] for c in client.calls] == ["or-helium", "or-sonnet", "or-sonnet", sohbet.MODEL]
    assert [r["model"] for r in store._run("SELECT model FROM usage ORDER BY rowid")] == [
        "or-helium+kisa", "or-sonnet", "or-sonnet+kisa", f"{sohbet.MODEL}+kisa"]
    ident = web.get("/sohbet/api/konusmalar").json()["conversations"][-1]["id"]
    turn = web.get("/sohbet/api/konusma", params={"id": ident}).json()["turns"][0]
    assert turn["model"] == "or-helium+kisa"
    # S36: süre ve maliyet de saklanır (konuşmalar arasında geçince kaybolmasın), seçemeyen hesapta saklanmaz
    assert f'"cost": {turn["cost"]}' in r1.text and f'"seconds": {turn["seconds"]}' in r1.text
    assert [tuple(r) for r in store._run("SELECT seconds, cost FROM turns WHERE model IS NULL")] == [(None, None)]
    for model in sohbet.CHOOSABLE:                       # ucu ve fiyatı yazılı olmayan model seçilemez
        assert model in sohbet.PRICES and model in saglayici.OPENROUTER
    assert sohbet.split_model("or-flash+kapali") == ("or-flash", "kapali") and sohbet.split_model("x") == ("x", None)


def test_old_cost_filled(tmp_path):
    """S36: sütunlar eklenirken eski cevabın süresi ve maliyeti kullanım kaydındaki tek satırından gelir."""
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    store._run("INSERT INTO users (email, password, created) VALUES ('a@b.co', '', 0)")
    store._run("INSERT INTO conversations VALUES ('k', 'a@b.co', 'k', 0, 0)")
    for n, ts, model in ((0, 10, "m"), (1, 100, "m"), (2, 200, "m"), (3, 300, None)):
        store._run("INSERT INTO turns (conversation, n, ts, question, raw, markdown, sources, model) "
                   "VALUES ('k', ?, ?, 'q', '', '', '[]', ?)", (n, ts, model))
    for ts, email, model, outcome, cost in ((10.1, "a@b.co", "m", "done", .5), (10.2, "a@b.co", "x", "done", 9), (10.3, "b@b.co", "m", "done", 9),
                                            (10.4, "a@b.co", "m", "error", 9), (100.1, "a@b.co", "m", "done", 1),
                                            (101, "a@b.co", "m", "done", 2), (300.1, "a@b.co", "m", "done", 3)):
        store._run("INSERT INTO usage (ts, email, model, rounds, tools, input, output, cache_write, cache_read, cost, "
                   "seconds, outcome) VALUES (?, ?, ?, 1, 0, 0, 0, 0, 0, ?, 7, ?)", (ts, email, model, cost, outcome))
    for column in ("seconds", "cost"):
        store._run(f"ALTER TABLE turns DROP COLUMN {column}")
    rows = Store(tmp_path / "s.db")._run("SELECT seconds, cost FROM turns ORDER BY n")
    assert [tuple(r) for r in rows] == [(7, .5), (None, None), (None, None), (None, None)]


def test_old_feedback_linked(tmp_path):
    """S32: sütun eklenirken eski seçim, yeri tek olan geri bildirime bağlanır; belirsiz olan bağlanmaz."""
    from risale_mcp.sohbet_hesap import Store
    store = Store(tmp_path / "s.db")
    store._run("INSERT INTO users (email, password, created) VALUES ('a@b.co', '', 0)")
    store._run("INSERT INTO conversations VALUES ('k', 'a@b.co', 'k', 0, 0)")
    for n, ts, vote in ((0, 10, 1), (1, 20, -1), (2, 30, None)):
        store._run("INSERT INTO turns (conversation, n, ts, question, raw, markdown, sources, feedback) "
                   "VALUES ('k', ?, ?, 'q', '', '', '[]', ?)", (n, ts, vote))
    for ts, vote in ((12, 1), (22, -1), (24, -1)):
        store._run("INSERT INTO feedback (ts, email, vote, note) VALUES (?, 'a@b.co', ?, 'not')", (ts, vote))
    store._run("ALTER TABLE turns DROP COLUMN feedback_id")
    turns = sohbet.Conversations(Store(tmp_path / "s.db")).turns("a@b.co", "k")
    assert turns[0]["fnote"] == "not" and "fid" not in turns[1] and "fid" not in turns[2]


@needs_db
def test_answer_length(library, tmp_path, monkeypatch):
    """S13.19.6 (kullanıcının kararı, 2026-12-12): uzunluk herkesin seçimi; `length` gelmezse özlü cevap (`+kisa`,
    not sorunun önünde, düşünme açık), `ayrintili` bugünkü cevap."""
    from starlette.testclient import TestClient
    from risale_mcp.sohbet_hesap import Config, LogMailer, Store
    monkeypatch.setenv("OPENROUTER_API_KEY", "x")
    store = Store(tmp_path / "s.db")
    for email in ("a@b.co", "c@d.co"):
        code, _ = store.new_code(email, 10)
        store.redeem(email, code, "uzun-bir-parola")
    client = FakeClient([reply(text_block("Cevap."))] * 2)
    app = sohbet.build(sohbet.Chat(library, client, Config()), store, LogMailer(tmp_path / "e.log"), Config(),
                       sohbet.Limits())
    other = TestClient(app, base_url="https://testserver")
    other.cookies.set("sohbet_oturum", store.open_session("c@d.co"))
    other.post("/sohbet/api/sor", json={"question": "q"})
    other.post("/sohbet/api/sor", json={"question": "q", "length": "ayrintili"})
    assert [r["model"] for r in store._run("SELECT model FROM usage ORDER BY rowid")] == [
        f"{sohbet.MODEL}+{sohbet.SHORT}", sohbet.MODEL]
    first, second = client.calls
    assert first["messages"][-1]["content"].startswith(sohbet.SHORT_NOTE) and "thinking" not in first
    assert sohbet.SHORT_NOTE not in second["messages"][-1]["content"]


@needs_db
def test_verse_shown_while_streaming(library):
    """S23.3, S23.4: işaret akışta tamamlanınca geçici kaynağı (`source`, ilk görünüş sırasıyla numara) ve âyetse âyetin
    kendisi (`verse`, aynı numarayla) hemen gelir; parçalara bölünmüş işaret de, aynı işaret bir kez; geçersiz işaret
    ve açık olmayan kütüphanenin işareti numara almaz; İngilizce cevapta meal yok. Numaralar denetimdekiyle aynı."""
    client = FakeClient([reply(text_block(f"Metin şöyle der:\n\n> \"{TEXT_32}\" [[{C32}]]\n\nEnfâl Sûresi'nde:\n\n[[kur"),
                               text_block(f"an:8:2]]\n\nSonra [[kuran:999:1]] [[hadis:bukhari/1]] ve yine [[{C32}]]."
                                          "\n\nBitti."))])
    events = run(sohbet.Chat(library, client), "Müminler nasıl anlatılır?")
    sources = [d for e, d in events if e == "source"]
    assert [(s["n"], s["mark"]) for s in sources] == [(1, C32), (2, "kuran:8:2")]
    assert sources[0]["cite_as"].startswith("Sözler › Onuncu Söz") and sources[0]["source_name"]
    assert sources[1]["library"] == "kuran" and sources[1]["cite_as"] == "Enfâl Sûresi, 8:2"
    verses = [d for e, d in events if e == "verse"]
    assert [v["id"] for v in verses] == ["kuran:8:2"]
    shown = verses[0]["markdown"]
    assert shown.startswith("> ") and " [2]\n" in shown and "Enfâl Sûresi, 8:2 · Türkiye Diyanet Vakfı meali" in shown
    kinds = [e for e, _ in events]
    done = events[-1][1]
    assert kinds.index("verse") < kinds.index("done")
    assert [(s["n"], s["id"]) for s in done["sources"]] == [(1, C32), (2, "kuran:8:2")]
    client = FakeClient([reply(text_block("The believers are described in this way, which the verse says:\n\n"
                                          "[[kuran:8:2]]\n\nThat is all."))])
    verses = [d for e, d in run(sohbet.Chat(library, client), "How are believers described?") if e == "verse"]
    assert verses and "Diyanet" not in verses[0]["markdown"] and "Enfâl" in verses[0]["markdown"]


@needs_db
def test_provisional_numbers_restart_after_tool_round(library):
    """S23.4: araç isteyen turun metni sayfada silinir (`clear`); son turun numaraları yine 1'den başlar."""
    client = FakeClient([reply(text_block("Önce [[kuran:8:2]] okuyalım."), tool_block("t1", "get_passage", {"id": C32}),
                               stop="tool_use"),
                         reply(text_block(f'> "{TEXT_32}" [[{C32}]]'))])
    events = run(sohbet.Chat(library, client), "Dokuzuncu Hakikat ne der?")
    cleared = max(i for i, (e, _) in enumerate(events) if e == "clear")
    late = [d for e, d in events[cleared:] if e == "source"]
    assert [(s["n"], s["mark"]) for s in late] == [(1, C32)]
    assert [s["id"] for s in events[-1][1]["sources"]] == [C32]
