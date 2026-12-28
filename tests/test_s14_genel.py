"""S14.4: genel sayfanın talimatı, "Risale-i Nur'dan" kipi ve iki düzeltme (öneksiz yabancı kimlik, başlık gibi söz)."""
import sqlite3
from types import SimpleNamespace

from risale_mcp import kipler, kutuphaneler, sohbet


def test_legacy_instructions_untouched_and_general_differs():
    old, new = sohbet.instructions("X"), sohbet.instructions("X", general=True)
    assert "Risale-i Nur chat page" in old and "only from the Risale-i Nur" in old
    assert "Qur'an and the Sunna come first" in new and "Risale-i Nur chat page" not in new
    assert "law books of the schools" in new and "only from the Risale-i Nur." not in new
    assert old.split("Rules:")[1].split("Layers that")[0] == new.split("Rules:")[1]   # kaynağa bağlılık kuralları aynı
    assert "Layers that are not the author's words" in old and "Layers that" not in new    # S19.6: genelde kütüphanede


def test_risale_mode_hidden_unless_general():
    assert "risale" not in [k["id"] for k in kipler.public()]
    assert "risale" in [k["id"] for k in kipler.public(general=True)]
    assert kipler.get("risale").risale_only


def test_library_block_general():
    old = kutuphaneler.instructions(("klasik",))
    new = kutuphaneler.instructions(("klasik",), general=True)
    assert "Keep the Risale-i Nur first" in old and "Keep each library apart" in new
    assert "refers its reader to and relies" in old and "classical works of the Islamic sciences" in new
    assert kutuphaneler.instructions((), general=True).startswith("Only the Risale-i Nur and the Qur'an are open")
    assert kutuphaneler.instructions(()) == ""


def test_title_like():
    assert sohbet._title_like("Kitâbu Esrâri's-Salât ve Mühimmâtihâ")
    assert not sohbet._title_like("Namaz kalplerin anahtarıdır; onda sırlar açılır")
    assert not sohbet._title_like("Bu dünya bir misafirhanedir.")


def test_prefix_foreign():
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE sentences (id TEXT); CREATE TABLE nodes (id TEXT);"
                       "INSERT INTO sentences VALUES ('sozler/10/c001');")
    checker = SimpleNamespace(library=SimpleNamespace(conn=conn))
    read = {"klasik:ihya/4/3/4/c041", "klasik:ihya/4/3/4", "hadis:bukhari/1"}
    assert sohbet._prefix_foreign(checker, "ihya/4/3/4/c041", read) == "klasik:ihya/4/3/4/c041"
    assert sohbet._prefix_foreign(checker, "ihya/4/3/4/c040..c041", read) == "klasik:ihya/4/3/4/c040..c041"
    assert sohbet._prefix_foreign(checker, "sozler/10/c001", read) == "sozler/10/c001"        # Risale'de var
    assert sohbet._prefix_foreign(checker, "yok/1", read) == "yok/1"                          # hiçbir yerde okunmadı


def test_unprefixed_foreign_mark_gets_translation_fix():
    """B16 Tur 7 (BL40): öneksiz yazılmış klasik işaretinin önündeki tırnaklı Türkçe söz modelin tercümesidir: önek
    metne de yazılınca S14.4'ün onarımı onu görür, söz alıntı diye denetlenmez ("doğrulanamadı" almaz)."""
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE sentences (id TEXT); CREATE TABLE nodes (id TEXT);"
                       "INSERT INTO sentences VALUES ('sozler/10/c001');")
    checker = SimpleNamespace(library=SimpleNamespace(conn=conn))
    read = {"klasik:mufredat/06/061"}
    text = ('Râgıb ayırır: "Hüküm, bir şeyi başka bir şey hakkında söylemektir" [[mufredat/06/061/c008]]. '
            'Risale: "Bu dünya bir misafirhanedir" [[sozler/10/c001]]')
    fixed = sohbet._foreign_quote_fixes(sohbet._prefix_marks(checker, text, read))
    assert "[[klasik:mufredat/06/061/c008]]" in fixed and '"Hüküm' not in fixed
    assert '"Bu dünya bir misafirhanedir" [[sozler/10/c001]]' in fixed        # Risale'nin alıntısı dokunulmaz
    found = {i: q for i, q, _ in sohbet.marks(fixed)}
    assert found["klasik:mufredat/06/061/c008"] is None
    assert found["sozler/10/c001"] == "Bu dünya bir misafirhanedir"


def test_wrong_library_hint():
    assert "hadis_get_hadith with id='bukhari/1'" in sohbet.wrong_library_hint("get_hadith", {"id": "bukhari/1"})
    assert "klasik_get_passage" in sohbet.wrong_library_hint("get_passage", {"id": "serhul-mevakif/5/2/6/c210"})
    assert "hadis_get_hadith with id='malik/342'" in sohbet.wrong_library_hint("get_passage", {"id": "malik/342"})
    assert sohbet.wrong_library_hint("get_passage", {"id": "sozler/10/c001"}) == ""


def test_wrong_library_hint_in_other_libraries():
    """B16 Tur 6 (KL11): klasik_get_passage'a search_all'ın önekli hadis kimliği geldi, ipucu yoktu."""
    hint = sohbet.wrong_library_hint("get_passage", {"id": "hadis:sifa/s04518"}, tool_library="klasik")
    assert "not a Classical Islamic Library id" in hint and "hadis_get_hadith with id='sifa/s04518'" in hint
    assert "hadis_get_hadith with id='sifa/s04518'" in sohbet.wrong_library_hint("get_passage", {"id": "hadis:sifa/s04518"})
    hint = sohbet.wrong_library_hint("get_hadith", {"id": "serhul-mevakif/6/1/5/p001"}, tool_library="hadis")
    assert "klasik_get_passage with id='serhul-mevakif/6/1/5/p001'" in hint
    assert "tefsir_read_section" in sohbet.wrong_library_hint("read_chapter", {"section": "razi/2/3"}, tool_library="hadis")
    # kendi kütüphanesinin kimliği (hata başka sebepten) ve kapalı kütüphane: ek yok
    assert sohbet.wrong_library_hint("get_passage", {"id": "klasik:ihya/k29/8/p001"}, tool_library="klasik") == ""
    assert sohbet.wrong_library_hint("get_passage", {"id": "hadis:sifa/s04518"}, ("klasik",), "klasik") == ""


def test_search_all_only_in_general():
    import asyncio
    chat = sohbet.Chat(sohbet._library(), None)
    names = lambda general: [t["name"] for t in asyncio.run(chat.tools("serbest", (), general))[0]]
    assert "search_all" in names(True) and "search_all" not in names(False)
    tools = asyncio.run(chat.tools("serbest", (), True))[0]
    assert next(t for t in tools if t["name"] == "risale_search")["description"].startswith("[Risale-i Nur Library]")
    assert "search_all first" in sohbet.instructions("X", general=True)
    assert "search_all" not in sohbet.instructions("X")


def test_risale_mode_is_todays_page():
    """"Risale-i Nur'dan" kipi: genel sayfa açıkken de bugünkü talimat, bugünkü araçlar, kütüphanesiz."""
    import asyncio
    general = sohbet.Chat(sohbet._library(), None, settings=sohbet.Settings(general=True))
    today = sohbet.Chat(sohbet._library(), None)
    assert kipler.get("risale").risale_only
    assert general.system_for((), (), False) == today.system_for((), ())
    assert asyncio.run(general.tools("risale", (), False)) == asyncio.run(today.tools("serbest", ()))
    assert sohbet.wrong_library_hint("get_hadith", {"id": "bukhari/1"}, ()) == ""      # kapalı kütüphane önerilmez


def test_prefixed_names():
    import asyncio
    chat = sohbet.Chat(sohbet._library(), None, settings=sohbet.Settings(general=True))
    names = [t["name"] for t in asyncio.run(chat.tools("serbest", ("tefsir",), True))[0]]
    assert "risale_get_passage" in names and "get_ayah" in names and "get_passage" not in names
    assert sohbet.internal_name("risale_get_passage") == "get_passage"
    assert sohbet.internal_name("tefsir_get_passage") == "tefsir_get_passage"
    assert sohbet.internal_name("get_ayah") == "get_ayah"
    text = chat.system_for(("tefsir",), (), True)
    assert "risale_get_passage" in text and "tefsir_get_passage" in text and "tefsir_risale_" not in text


def test_survey_spans_the_open_libraries_in_general():
    """S15.2 (2026-11-30): genel sayfada tarama artık açık kütüphanelerde de (önce "Risale-i Nur'da konu taraması")."""
    today = {k["id"]: k for k in kipler.public()}
    general = {k["id"]: k for k in kipler.public(general=True)}
    assert today["tarama"]["title"] == "Konu taraması" and "risale_only" not in today["tarama"]
    assert general["tarama"]["title"] == "Konu taraması" and "risale_only" not in general["tarama"]
    assert general["risale"]["risale_only"] and "risale_only" not in general["otomatik"]
    assert general["serbest"]["hidden"] and list(general)[:3] == ["otomatik", "serbest", "risale"]   # S15.3
    assert not kipler.risale_only(kipler.get("tarama"), True)
    assert "tefsir.verses" in kipler.get("tarama").general_instructions


def test_s14_8_general_instructions_do_not_push_the_risale():
    new = sohbet.instructions("X", general=True)
    assert "fullest Turkish voice" not in new and "never leave it out" not in new
    assert "no library has to be quoted" in new and "rests on one library" in new
    assert "answer it from the Risale first" in new             # soru Risale'yi soruyorsa
    general = kutuphaneler.instructions(("klasik",), general=True)
    assert "only what the question needs" not in general
    assert "only what the question needs" in kutuphaneler.instructions(("klasik",))     # Risale sayfası aynı


def test_s14_8_one_rule_for_both_translations():
    for text in (sohbet.instructions("X"), sohbet.instructions("X", general=True)):
        assert "never join the two names in one label" in text and "never inside a block quote" in text


def test_s14_8_search_all_order_and_equal_counts():
    import asyncio
    import json
    asked = {}

    class Server:
        async def call_tool(self, name, args):
            asked["risale"] = args["limit"]
            return SimpleNamespace(content=[SimpleNamespace(text='{"results":[{"id":"sozler/1/c001"}]}')], is_error=False)

    class Libraries:
        async def call(self, k, name, args):
            asked[k] = args["limit"]
            return '{"results":[{"id":"x/1"}]}', False
    fake = SimpleNamespace(server=Server(), libraries=Libraries())
    out = json.loads(asyncio.run(sohbet.Chat._search_all(fake, "kader", ("tefsir", "hadis", "klasik"))))
    assert list(out)[:4] == ["Tafsir Library", "Risale-i Nur Library", "Hadith Library", "Classical Islamic Library"]
    assert len(set(asked.values())) == 1


def test_s19_6_general_page_does_not_put_the_risale_first():
    """S19.6 (kullanıcının kararı, 2026-11-30): genel sayfada Risale'yi öne alan kalıntılar; Risale sayfası aynı."""
    import asyncio
    chat = sohbet.Chat(sohbet._library(), None, settings=sohbet.Settings(general=True))
    text = chat.system_for(("tefsir", "hadis", "klasik"), (), True)
    assert "never with a library's or an author's name" in text and "say so as you open it" not in text
    assert "the tools without a library name" not in text and "The author's firmness" not in text
    assert "with its library's own tools: tefsir_get_passage" in text
    assert "its places in the Risale-i Nur first" not in text
    assert text.index("Tafsir Library (tools") < text.index("Risale-i Nur Library (tools risale_")
    assert "Dictionary (risale_lookup_word)" in text.split("Risale-i Nur Library (tools risale_")[1]   # lügat da orada
    today = sohbet.instructions("X")
    assert "Layers that are not the author's words" in today and "The author's firmness" in today
    assert "its places in the Risale-i Nur first" in kutuphaneler.instructions(("tefsir",))
    names = [t["name"] for t in asyncio.run(chat.tools("ayet", ("tefsir",), True))[0]]
    assert names[:2] == ["get_ayah", "search_all"] and names.index("tefsir_find_ayah") < names.index("risale_find_ayah")
    assert names[-1] == "verse_file"
    verse = kipler.get("ayet")
    general = verse.general_instructions
    assert general.index("in the tafsirs (each work") < general.index("in the Risale-i Nur (name each tie")
    assert verse.instructions.index("in the Risale-i Nur (name") < verse.instructions.index("in the tafsirs (each")
    assert "Risale" not in sohbet.UNMARKED_NOTE_LIBRARIES
    assert "in the Risale usually three to five" not in kipler.get("tarama").general_instructions


def test_s33_free_reading_changes_only_the_reading():
    """S33: serbest hâl yalnız yorumun cümlelerini değiştirir, kaynağa bağlılık kuralları ve hafif talimat aynı kalır."""
    from risale_mcp import kipler, sohbet
    for general in (False, True):
        light = sohbet.instructions("Âyinedâr", general=general, light=True)
        free = sohbet.instructions("Âyinedâr", general=general, light=True, free=True)
        rules = light[light.index("\nRules:\n"):]
        assert free.endswith(rules) and free != light
        assert "here you are free" in free and "never give from memory a verse" in free
        assert "when the question invites it, think" not in free and "explains what the text says and how" not in free
        for kept in ("never present your words as tafsir or a fatwa", "it never grades", "For a question outside them"):
            assert kept in free
    assert "for your own thinking too. Everything else in your instructions holds.]" in sohbet.SHORT_NOTE_FREE
    for general in (False, True):
        assert "then your own reading, if you have one," in kipler.text(kipler.get("ayet"), general, True, True)
        assert "if you have one" not in kipler.text(kipler.get("ayet"), general, True)


def test_s33_intent_only_adds_the_paragraph():
    """S33.4: niyet hâli bugünkü talimata yalnız paragrafı ekler, iş akışından önce."""
    from risale_mcp import sohbet
    for general in (False, True):
        light = sohbet.instructions("Âyinedâr", general=general, light=True)
        out = sohbet.instructions("Âyinedâr", general=general, light=True, intent=True)
        assert out.replace(sohbet.INTENT, "") == light and out.index(sohbet.INTENT) < out.index("\nWorkflow:")


def test_s33_switch_opens_each_state_and_both(monkeypatch):
    """S33.5: `SOHBET_TALIMAT` hâlleri; `serbest+niyet` varsayılandır, `hafif` eskisine döner."""
    from risale_mcp import sohbet
    for value, want in ((None, (True, True)), ("hafif", (False, False)), ("serbest", (True, False)),
                        ("niyet", (False, True)), ("serbest+niyet", (True, True)), ("bugunku", (False, False))):
        monkeypatch.delenv("SOHBET_TALIMAT", raising=False)
        if value:
            monkeypatch.setenv("SOHBET_TALIMAT", value)
        settings = sohbet.Settings.from_env()
        assert (settings.free, settings.intent) == want and settings.light == (value != "bugunku")
    both = sohbet.instructions("Âyinedâr", general=True, light=True, free=True, intent=True)
    assert both.replace(sohbet.INTENT, "") == sohbet.instructions("Âyinedâr", general=True, light=True, free=True)
