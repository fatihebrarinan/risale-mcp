"""S43: okuyucunun üzerinde çalıştığı bölüm modelin önünde (`okunan_yer.py`)."""

import asyncio

import pytest

from risale_mcp import okunan_yer, sohbet
from risale_mcp.profiles import GENEL
from test_sohbet import FakeClient, reply, text_block

needs_db = pytest.mark.skipif(not GENEL.db.exists(), reason="genel veritabanı yok")
B7, B8 = "isaratul-icaz/sure-i-bakara/7", "isaratul-icaz/sure-i-bakara/8"
M2 = f"{B7}/mukaddime-2"


@pytest.fixture(scope="module")
def library():
    from risale_mcp.library import Library
    return Library(GENEL.db, GENEL.vectors)


def turn(q, ids, read=None):
    return {"q": q, "a": " ".join(f"söz [[{i}]]" for i in ids), "r": [f"read_section(section={r})" for r in read or []]}


@needs_db
def test_place_when_reader_says_it(library):
    """İlk soruda yerini söyleyen okuyucuda hemen: kapsayan bölüm bütünüyle, haritası ve sonraki âyetle."""
    place = okunan_yer.find([turn("Bakara 7'yi okuyorum", [f"{M2}/c001"], [M2])], library)
    assert place.section == B7 and place.whole and place.cursor is None
    assert f"<{M2}/yedincisi>" in place.text and "\nc109: " in place.text
    assert "What comes after it:\n- 8. Âyetin Tefsiri" in place.text
    assert f"{M2}/yedincisi/c109" in sohbet.read_ids([place.call])
    assert okunan_yer.find([], library) is None and okunan_yer.find(None, library) is None


@needs_db
def test_two_answers_when_not_said(library):
    general = "Tabiat sebeplere nasıl bakar?"
    one = [turn(general, [f"{M2}/c001"], [M2])]
    assert okunan_yer.find(one, library) is None
    assert okunan_yer.find(one + [turn("Peki neden?", [f"{M2}/c002"], [M2])], library).section == B7
    other = turn("Peki neden?", ["sozler/23/mebhas-01/nokta-01/c001"], ["sozler/23/mebhas-01/nokta-01"])
    assert okunan_yer.find(one + [other], library) is None


@needs_db
def test_place_moves_and_holds(library):
    start = [turn("İkinci Bir Mukaddime'deyim", [f"{M2}/c001"], [M2])]
    # başka eserlerden alıntılar, öbür kütüphaneler ve kaynaksız cevap yeri değiştirmez
    for ids in (["sozler/10/mukaddime/isaret-03/c004"], ["klasik:ihya/k21/1/p003", "kuran:2:7"], []):
        assert okunan_yer.find(start + [turn("başka?", ids, ["sozler/10/mukaddime/isaret-03"])], library).section == B7
    # verilen metne dayanan cevap (yeniden okuma yok) yeri tutar; aynı eserde ilerleyince değişir
    held = start + [turn("sonra?", [f"{M2}/yedincisi/c036..c042"])]
    assert okunan_yer.find(held, library).section == B7
    assert okunan_yer.find(held + [turn("Bakara 8", [f"{B8}/c010"], [B8])], library).section == B8
    # okunmadan, yalnız aramadan alıntılanan yer sayılmaz
    assert okunan_yer.find([turn("okuyorum", [f"{B8}/c010"])], library) is None


@needs_db
def test_named(library):
    c = "sozler/10/on-iki-hakikat/hakikat-09"
    def said(q):
        return okunan_yer.named(q, library, c, c + "/c032")
    assert said("Onuncu Söz Dokuzuncu Hakikat ne anlatıyor?") and said("10. Söz'ü açar mısın")
    assert said("Teşkilce sûretçe birbirinden ayrı hiç şaşırtmaz ne demek?") and said("devam edelim")
    assert not said("Haşrin delilleri nelerdir?") and not said("Sözler'de haşir nasıl anlatılır?")


@needs_db
def test_footnote_of_a_heading(library):
    note = "asar-i-bediiyye/nutuklar/hakikat-01/h1/c001"
    assert okunan_yer.find([turn("okuyorum", [note], ["asar-i-bediiyye/nutuklar/hakikat-01"])], library)


@needs_db
def test_window_for_long_sections(library):
    """Sığmayan bölümde kaldığı yerin çevresi; yakın ilerlemede pencere oynamaz (önbellek), sonuna gelince ilerler."""
    finder = okunan_yer._Finder(library)
    section = library.conn.execute(
        "SELECT s.node_id FROM sentences s JOIN works w ON w.slug = s.work WHERE s.hasiye = 0 AND w.language = 'tr'"
        " AND w.group_name <> 'osmanlica' GROUP BY s.node_id HAVING SUM(LENGTH(s.text)) > 45000 AND COUNT(*) > 250"
        " ORDER BY MIN(s.seq) LIMIT 1").fetchone()["node_id"]
    assert finder.words(finder.node(section)) > okunan_yer.WORDS
    ids = [r["id"] for r in library.conn.execute(
        "SELECT id FROM sentences WHERE node_id = ? AND hasiye = 0 ORDER BY seq", (section,))]
    def at(*steps):
        place = okunan_yer.find([turn("okuyorum", [ids[i]], [section]) for i in steps], library)
        assert not place.whole and ids[steps[-1]] in place.result
        return place
    first = at(100)
    assert at(100, 103).text == first.text
    assert at(100, len(ids) - 5).cursor != first.cursor


@needs_db
def test_chat_puts_text_first_and_counts_it_read(library):
    answer = reply(text_block(f"Göz kalbin aynasıdır [[{M2}/yedincisi/c060]]."))
    history = [turn("Bakara 7'yi okuyorum", [f"{M2}/c001"], [M2])]

    def ask(**kw):
        client = FakeClient([answer])
        chat = sohbet.Chat(library, client)
        async def go():
            return [e async for e in chat.ask(history, "Bunu açar mısın?", **kw)]
        return chat, client, asyncio.run(go())[-1][1]
    chat, client, done = ask(study=True)
    sent = client.calls[0]["messages"]
    assert done["reads"] == [f"page_text(section={B7})"]
    assert "okunmadan" not in done["markdown"]
    assert sent[0]["content"].startswith("[Page note") and f"<{M2}/yedincisi>" in sent[0]["content"]
    assert "do not search for it or read it again" in sent[-1]["content"]
    assert ask()[2]["reads"] == []                                  # izinsiz hesapta bugünkü gibi
    assert chat.studies(True) and not chat.studies(False)
    assert sohbet.Settings(place="kapali").place == "kapali"


@needs_db
def test_note_keeps_conversation_start_stable(library):
    """Yer değişmedikçe istemin başı bayt bayt aynı (sağlayıcının önbelleği)."""
    chat = sohbet.Chat(library, FakeClient([]))
    one = [turn("Bakara 7'yi okuyorum", [f"{M2}/c001"], [M2])]
    two = one + [turn("sonra?", [f"{M2}/c002"])]
    a, b = (chat.messages(h, "soru", reading=okunan_yer.find(h, library)) for h in (one, two))
    assert a[:2] == b[:2]


def test_cited_texts():
    """S43.4: son iki cevabın kaynakları, en yenisi önce; iç içe ve bitişik aralıklar birleşir."""
    history = [turn("bir", ["hadis:muslim/1"]), turn("iki", ["klasik:ihya/k21/1/p003", "klasik:ihya/k21/1/p004", "hadis:bukhari/69"]),
               turn("üç", ["kuran:2:7", f"{M2}/yedincisi/c028..c031", "sozler/10/c005", "risale:sozler/10/c004..c006", B7])]
    got = okunan_yer.cited(history, B7)
    assert [(c.tool, c.ident) for c in got] == [
        ("get_ayah", "kuran:2:7"), ("get_passage", "sozler/10/c004..c006"),
        ("klasik_get_passage", "klasik:ihya/k21/1/p003..p004"), ("hadis_get_hadith", "hadis:bukhari/69")]
    assert got[0].args == {"sura": "2", "ayah": 7} and got[2].args == {"id": "ihya/k21/1/p003..p004", "context": 0}
    assert okunan_yer.covers(got[2], "klasik:ihya/k21/1/p004") and not okunan_yer.covers(got[2], "klasik:ihya/k21/1/p005")
    assert okunan_yer.cited([]) == [] and okunan_yer.cited(None) == []
    fitted = okunan_yer.fit([(got[0], "a" * 7000), (got[1], "b" * 2000), (got[3], "c" * 900)])
    assert [i.ident for i, _ in fitted] == ["kuran:2:7", "hadis:bukhari/69"]
    assert "note" not in okunan_yer.slim('{"id":"x","note":"n","text":"t","isnad":"i","matn":"m"}')


class FakeLibraries:
    """Öbür kütüphaneler: yalnız hadis açık; `slow` ise cevap gecikir."""
    def __init__(self, slow=False):
        self.calls, self.slow = [], slow

    def available(self):
        return ("hadis",)

    def owner(self, name, chosen):
        head, _, tool = name.partition("_")
        return (head, tool) if head in chosen else None

    async def tools(self, kutuphane):
        return []

    async def call(self, kutuphane, name, args):
        self.calls.append((kutuphane, name, args))
        if self.slow:
            await asyncio.sleep(5)
        return '{"id":"bukhari/69","isnad":"sened","matn":"metin","text":"sened metin","grades":["derece"]}', False

    async def verify(self, kutuphane, items, lang="tr"):
        return [{"n": n, "id": i["id"], "cite_as": "Buhârî, 69"} for n, i in enumerate(items, 1)]


@needs_db
def test_desk_reaches_the_model(library, monkeypatch):
    history = [turn("Bu hadis nedir?", ["hadis:bukhari/69"])]

    def run_it(**kw):
        client, other = FakeClient([reply(text_block("Derecesi şudur [[hadis:bukhari/69]]."))]), FakeLibraries(kw.pop("slow", False))
        chat = sohbet.Chat(library, client, libraries=other)
        async def go():
            return [e async for e in chat.ask(history, "Derecesi ne?", libraries=("hadis",), **kw)]
        done = asyncio.run(go())[-1][1]
        return client.calls[0]["messages"][-1]["content"], other, done
    sent, other, done = run_it(study=True)
    assert "hadis:bukhari/69: " in sent and "derece" in sent and '"text"' not in sent and sent.endswith("Derecesi ne?")
    assert other.calls[0] == ("hadis", "get_hadith", {"id": "bukhari/69"})
    assert "page_text(id=hadis:bukhari/69)" in done["reads"]
    sent, other, done = run_it()                                   # kapalıyken bugünkü gibi
    assert "the texts your last answers cited" not in sent and done["reads"] == []
    monkeypatch.setattr(sohbet, "DESK_WAIT", 0.05)                 # geciken kütüphane soruyu bekletmez
    assert "the texts your last answers cited" not in run_it(study=True, slow=True)[0]
