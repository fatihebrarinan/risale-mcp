"""S35: sohbetin 9 aracı (`sohbet_araclari.py`): çağrının yönü, modele giden sonuç, talimatta kalan eski ad."""

import asyncio
import dataclasses
import json
import re
from types import SimpleNamespace as NS

import pytest

from risale_mcp import sohbet
from risale_mcp import sohbet_araclari as a
from risale_mcp.profiles import GENEL

ALL = ("tefsir", "hadis", "klasik")
OLD = re.compile(r"\b(?:risale|tefsir|hadis|klasik)_(?!refs|only)|get_passage|read_section|get_outline|find_ayah|"
                 r"find_hadith|get_hadith|list_works|semantic_search|find_sentence|text_links")


def calls(name, args, chosen=ALL, risale=True):
    r = a.route(name, args, chosen, risale)
    assert not r.error, r.error
    return r.calls


@pytest.mark.parametrize("ident, expected", [
    ("sozler/10", ("read_section", {"section": "sozler/10"})),
    ("risale:sozler/10/c010..c015", ("get_passage", {"id": "sozler/10/c010..c015"})),
    ("sozler/10/c032/h1/c002", ("get_passage", {"id": "sozler/10/c032/h1/c002"})),
    ("tefsir:razi/2/3", ("tefsir_read_section", {"section": "razi/2/3"})),
    ("razi/2/3/p012", ("tefsir_get_passage", {"id": "razi/2/3/p012"})),
    ("tefsir:razi/2/3/p012..tefsir:razi/2/3/p014", ("tefsir_get_passage", {"id": "razi/2/3/p012..razi/2/3/p014"})),
    ("hadis:tarifat/2/c001", ("klasik_get_passage", {"id": "tarifat/2/c001"})),      # yanlış önek: eser belirler
    ("hadis:bukhari/1", ("hadis_get_hadith", {"id": "bukhari/1"})),
    ("musned:14870", ("hadis_get_hadith", {"id": "musned/14870"})),
    ("sifa/s00007", ("hadis_get_hadith", {"id": "sifa/s00007"})),
    ("bukhari/192-2", ("hadis_get_hadith", {"id": "bukhari/192-2"})),
    ("hadis:bukhari/k02/b001", ("hadis_read_chapter", {"id": "bukhari/k02/b001"})),
    ("hadis:darimi/n001", ("hadis_read_chapter", {"id": "darimi/n001"})),
    ("Buharî, Ezân: 148", ("hadis_find_by_citation", {"citation": "Buharî, Ezân: 148"})),
    ("Müsned 14870", ("hadis_find_by_citation", {"citation": "Müsned 14870"})),
    ("kunye/12", ("hadis_get_parallels", {"id": "kunye/12"})),
    ("kuran:2:255", ("get_ayah", {"sura": "2", "ayah": 255})),
    ("8:2-4", ("get_ayah", {"sura": "8", "ayah": 2, "end": 4})),
    ("Sözler › Onuncu Söz", ("read_section", {"section": "Sözler › Onuncu Söz"})),
    ("Mefâtîhu'l-Gayb › سورة البقرة › آية 3", ("tefsir_read_section", {"section": "Mefâtîhu'l-Gayb › سورة البقرة › آية 3"})),
])
def test_read_finds_the_library(ident, expected):
    assert calls("read", {"id": ident}) == [expected]


def test_read_passes_only_what_the_tool_takes():
    assert calls("read", {"id": "sozler/10", "max_words": 900, "context": 3, "cursor": "x"}) \
        == [("read_section", {"section": "sozler/10", "cursor": "x", "max_words": 900})]
    assert calls("read", {"id": "sozler/10/c001", "max_words": 900, "context": 3}) \
        == [("get_passage", {"id": "sozler/10/c001", "context": 3})]
    assert calls("read", {"id": "bukhari/k02/b001", "cursor": "20"}) \
        == [("hadis_read_chapter", {"id": "bukhari/k02/b001", "cursor": 20})]


def test_closed_library_is_said():
    assert "closed" in a.route("read", {"id": "tefsir:razi/2/3"}, ("hadis",), True).error
    assert "closed" in a.route("read", {"id": "sozler/10"}, ALL, False).error
    assert "closed" in a.route("search_words", {"query": "x", "library": "klasik"}, ("hadis",), True).error
    # Hadis kapalıyken Risale'deki hadisin rivayeti Risale'nin sunucusundan
    assert calls("read", {"id": "bukhari/1"}, ()) == [("get_hadith", {"id": "bukhari/1"})]


def test_search_scope():
    assert calls("search_words", {"query": "ihlâs"}) == [("search", {"query": "ihlâs"})]
    many = calls("search_words", {"query": "الصبر"})
    assert [n for n, _ in many] == ["tefsir_search", "hadis_search_hadith", "klasik_search"]
    assert all(x["limit"] == a.EACH_LIMIT for _, x in many)
    assert calls("search_words", {"query": "الصبر"}, ()) == [("search", {"query": "الصبر"})]
    assert calls("search_words", {"query": "الصبر", "library": "risale"}) == [("search", {"query": "الصبر"})]
    assert calls("search_words", {"query": "الصبر", "work": "klasik:ihya"}) \
        == [("klasik_search", {"query": "الصبر", "work": "ihya"})]
    assert calls("search_words", {"query": "النية", "work": "bukhari"}) \
        == [("hadis_search_hadith", {"query": "النية", "book": "bukhari"})]
    assert calls("search_words", {"narrator": "النواس بن سمعان"}) \
        == [("hadis_search_hadith", {"narrator": "النواس بن سمعان"})]
    assert calls("search_all", {"query": "sabır"}) == [("search_all", {"query": "sabır"})]
    assert calls("search_all", {"query": "sabır", "group": "fikih"}) \
        == [("klasik_semantic_search", {"query": "sabır", "group": "fikih"})]
    assert calls("search_all", {"query": "sabır", "library": "hadis", "limit": 50}) \
        == [("hadis_semantic_search", {"query": "sabır", "limit": 30})]
    assert a.route("search_words", {}, ALL).error


def test_verse_and_hadith_files_without_their_library():
    verse = {"sura": "2", "ayah": 255}
    assert calls("verse_file", verse) == [("verse_file", verse)]
    assert calls("verse_file", {**verse, "risale_only": True}) == [("find_ayah", verse)]
    assert calls("verse_file", verse, ("hadis",)) == [("find_ayah", verse)]
    assert calls("verse_file", {"sura": "Fatiha"}) == [("find_ayah", {"sura": "Fatiha"})]
    assert calls("hadith_file", {"saying": "x", "arabic": "النية"}, ()) == [("find_hadith", {"text": "النية"})]
    assert calls("hadith_file", {"saying": "x"}) == [("hadith_file", {"saying": "x"})]


def test_outline():
    assert calls("outline", {"id": "klasik", "group": "fikih"}) == [("klasik_list_works", {"group": "fikih"})]
    assert calls("outline", {"id": "hadis"}) == [("hadis_list_books", {})]
    assert calls("outline", {"id": "bukhari", "depth": 6}) == [("hadis_get_outline", {"id": "bukhari", "depth": 4})]
    assert calls("outline", {"id": "tefsir:razi/2", "depth": 1}) \
        == [("tefsir_get_outline", {"section": "razi/2", "depth": 1})]


def test_result_carries_the_library_prefix():
    """Model kütüphaneyi araç adından bilemez: işarete yazacağı önek sonuçta durur."""
    raw = json.dumps({"section": "razi/2/3", "work": "razi", "sentences": [{"id": "razi/2/3/p012", "text": "x/y"}],
                      "in_risale": [{"id": "sozler/10/c001"}], "book_note": "read_chapter",
                      "note": "read it with get_passage(id, context=2) or read_section."})
    text, error = a.for_model([("tefsir_get_passage", raw, False)], ALL)
    data = json.loads(text)
    assert not error and data["section"] == "tefsir:razi/2/3" and data["work"] == "razi"
    assert data["sentences"][0] == {"id": "tefsir:razi/2/3/p012", "text": "x/y"}
    assert data["in_risale"][0]["id"] == "sozler/10/c001" and data["book_note"] == "read_chapter"
    assert data["note"] == "read it with read(id, context=2) or read."
    text, error = a.for_model([("search", '{"results":[]}', False), ("hadis_search_hadith", "down", True)], ALL)
    assert not error and json.loads(text) == {"Risale-i Nur Library": {"results": []}, "Hadith Library": {"error": "down"}}


@pytest.fixture(scope="module")
def chat():
    if not GENEL.db.exists():
        pytest.skip("veritabanı yok")
    from risale_mcp.library import Library
    return sohbet.Chat(Library(GENEL.db, GENEL.vectors), None,
                       settings=sohbet.Settings(general=True, free=True, intent=True, compact=True),
                       libraries=NS(available=lambda: ALL, owner=lambda *_: None))


@pytest.mark.parametrize("chosen, risale_off", [(ALL, False), (ALL, True), ((), False), (("klasik",), True),
                                                (("hadis",), False), (("tefsir",), False)])
def test_no_old_tool_name_reaches_the_model(chat, chosen, risale_off):
    tools, _ = asyncio.run(chat.tools(chosen, True, risale_off))
    names = [t["name"] for t in tools]
    assert len(names) <= 9 and len(set(names)) == len(names)
    assert not OLD.findall(json.dumps(tools)) and not OLD.findall(chat.system_for(chosen, (), True, risale_off))
    closed = [k for k in a.LIBRARIES if k not in chosen and (k != "risale" or risale_off)]
    enum = next(t for t in tools if t["name"] == "read") and next(
        t for t in tools if t["name"] == "search_all")["input_schema"]["properties"]["library"]["enum"]
    assert not set(enum) & set(closed)


def test_every_prompt_replacement_is_used(chat):
    """`server.py` ya da kütüphane blokları değişirse yeni yüzün cümleleri sessizce düşmesin."""
    old = dataclasses.replace(chat.settings, compact=False)
    new, chat.settings = chat.settings, old
    try:
        text = chat.system_for(ALL, (), True)
        assert not [o[:50] for o, _ in a.PROMPT if o not in text]
        assert a.CLOSED_RISALE[0] in chat.system_for(ALL, (), True, True)
        assert len(asyncio.run(chat.tools((), True))[0]) > 9            # eski düzen duruyor
    finally:
        chat.settings = new
    from risale_mcp import toplama, ayet_dosyasi, hadis_dosyasi
    for text in ("open: use the hadis_ tools if a hadith matters", *toplama.USE.values(), ayet_dosyasi.BY_WORD_NOTE, hadis_dosyasi.NOTE):
        assert not OLD.findall(a.rename(text))


def test_calls_are_recorded_with_inner_names(chat):
    """Kaynaklar paneli, okuma kaydı ve yer listeleri iç adlarla çalışır: kayda iç ad ve sonucun aslı girer."""
    line, work = chat._compact_call(NS(id="t1", name="read", input={"id": "sozler/10", "max_words": 200}), (), sohbet.Closed())
    result, done = asyncio.run(work)
    assert "Onuncu Söz" in line and not result.get("is_error") and done[0][0] == "read_section"
    assert json.loads(done[0][2]["content"])["section"] == "sozler/10"
    line, work = chat._compact_call(NS(id="t2", name="read", input={"id": "razi/2/3"}), (), sohbet.Closed())
    result, done = asyncio.run(work)
    assert result["is_error"] and "closed" in result["content"]


def test_reads_note_uses_the_new_names():
    assert a.note("Answer 1: tefsir_read_section(section=razi/2/3) -> whole section; get_outline(section=sozler)") \
        == "Answer 1: read(section=razi/2/3) -> whole section; outline(section=sozler)"
