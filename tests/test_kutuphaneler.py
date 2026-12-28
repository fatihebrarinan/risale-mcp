"""S13.17: sohbetin öbür kütüphaneleri: seçim, araçlar, işaret denetimi, uzak MCP istemcisi."""

import asyncio
import dataclasses
import json
import socket
import threading
import time

import pytest

from risale_mcp import kutuphaneler as k
from risale_mcp import sohbet


class FakeChecker:
    """Risale tarafı (test_sohbet'teki gibi): her kimlik bulunur, "yanlis" geçen alıntı tutmaz."""

    nodes: dict = {}

    def sources(self, items):
        out = []
        for n, item in enumerate(items, 1):
            record = {"n": n, "id": item["id"], "cite_as": f"Yol {item['id']}"}
            if "yanlis" in item.get("quote", ""):
                record["problem"] = "The quoted words are not in these sentences."
            out.append(record)
        return {"sources": out}

    def _quote_sentences(self, quote, node, limit):
        return []

    def refresh(self):
        from types import SimpleNamespace as NS
        return NS(execute=lambda *a: NS(fetchone=lambda: None, fetchall=lambda: []))


def test_split_id_and_selection():
    assert k.split_id("tefsir:ibnkesir/2/255/c001") == ("tefsir", "ibnkesir/2/255/c001")
    assert k.split_id("hadis:bukhari/1") == ("hadis", "bukhari/1")
    assert k.split_id("risale:sozler/10/c001") == (None, "sozler/10/c001")
    assert k.split_id("sozler/10/c001") == (None, "sozler/10/c001")
    assert k.selected(["klasik", "yok", "tefsir", "tefsir"]) == ("tefsir", "klasik")      # sabit sıra
    assert k.selected("tefsir") == () and k.selected(None) == ()


class FakeClient:
    """Öbür kütüphanenin sunucusu: araç listesi, cite ve okuma."""

    def __init__(self, texts: dict[str, str], tools=("search", "find_ayah", "get_ayah", "cite", "get_passage")):
        self.texts, self.names, self.calls = texts, tools, []

    async def list_tools(self):
        return [{"name": n, "description": f"{n} açıklaması", "input_schema": {"type": "object"}} for n in self.names]

    async def call(self, name, args):
        self.calls.append((name, args))
        if name == "cite":
            out = []
            for i, item in enumerate(args["sources"], 1):
                if item["id"] not in self.texts:
                    out.append({"n": i, "id": item["id"], "status": "unknown_id", "problem": "No sentence"})
                elif item.get("quote") and (sohbet.HAREKE.sub("", item["quote"])          # cite harekeyi saymaz
                                            not in sohbet.HAREKE.sub("", self.texts[item["id"]])):
                    out.append({"n": i, "id": item["id"], "status": "problem", "cite_as": f"Eser › {item['id']}",
                                "problem": "The quoted words are not in these sentences.", "source_name": "OpenITI"})
                else:
                    out.append({"n": i, "id": item["id"], "status": "ok", "cite_as": f"Eser › {item['id']}",
                                "source_name": "OpenITI"})
            return json.dumps({"sources": out}), False
        if name == "get_outline":
            if args["section"] == "ibnkesir/2/255":
                return json.dumps({"id": args["section"], "ref": "Tefsîr › آية 255"}), False
            return "Unknown section", True
        if name == "search":
            return "x" * (k.MAX_RESULT + 10), False
        return "{}", False


def test_tools_are_prefixed_without_cite_and_get_ayah():
    libs = k.Kutuphaneler({"tefsir": FakeClient({})})
    tools = asyncio.run(libs.tools("tefsir"))
    assert [t["name"] for t in tools] == ["tefsir_search", "tefsir_find_ayah", "tefsir_get_passage"]
    assert tools[0]["description"].startswith("[Tafsir Library] ")
    assert libs.owner("tefsir_find_ayah", ("tefsir",)) == ("tefsir", "find_ayah")
    assert libs.owner("tefsir_find_ayah", ()) is None                 # seçilmemiş kütüphanenin aracı çalışmaz
    assert libs.owner("find_ayah", ("tefsir",)) is None and libs.owner("hadis_get_hadith", ("hadis",)) is None
    assert libs.available() == ("tefsir",) and [p["id"] for p in libs.public()] == ["tefsir"]


def test_long_results_are_cut():
    libs = k.Kutuphaneler({"tefsir": FakeClient({})})
    text, error = asyncio.run(libs.call("tefsir", "search", {"query": "x"}))
    assert not error and len(text) < k.MAX_RESULT + 200 and "Result cut" in text


def test_unreachable_library_is_an_error_the_model_reads():
    class Down(FakeClient):
        async def call(self, name, args):
            raise k.Unavailable("tefsir: ConnectError")
    text, error = asyncio.run(k.Kutuphaneler({"tefsir": Down({})}).call("tefsir", "search", {}))
    assert error and "cannot be reached" in text


def test_instructions_only_for_chosen():
    assert k.instructions(()) == ""
    text = k.instructions(("tefsir", "hadis"), ("klasik",))
    assert "Tafsir Library (tools tefsir_" in text and "Hadith Library (tools hadis_" in text
    assert "Classical Islamic Library (tools" not in text and "Not reachable now: Classical Islamic Library" in text
    assert "[[tefsir:ibnkesir/2/255/c001]]" in text and "Yapay zekâ tercümesi:" in text
    assert "Never give a legal ruling" in text                       # hassas alan (S13.14)


def test_status_lines():
    assert k.status_line("tefsir", "find_ayah", {"sura": "Bakara", "ayah": 255}) == \
        "Tefsirlerde Bakara 255 âyetinin birimleri aranıyor"
    assert k.status_line("hadis", "get_hadith", {"id": "bukhari/1"}) == "Hadis kitabında bukhari/1 okunuyor"
    assert k.status_line("klasik", "get_outline", {}) == "Klasik eserler kütüphanesine bakılıyor"


TEXTS = {"ibnkesir/2/255/c001": "هذه آية الكرسي ولها شأن عظيم", "bukhari/1": "إنما الأعمال بالنيات"}


def _check(text, clients):
    libs = k.Kutuphaneler(clients)
    loop = asyncio.new_event_loop()
    foreign = lambda lib, items: loop.run_until_complete(libs.verify(lib, items))    # noqa: E731
    try:
        return sohbet.check(FakeChecker(), text, foreign=foreign)
    finally:
        loop.close()


def test_foreign_marks_are_checked_and_numbered_with_risale():
    tefsir, hadis = FakeClient(TEXTS), FakeClient(TEXTS)
    text = ('Risale [[a/c001]].\n\n> "هذه آية الكرسي" [[tefsir:ibnkesir/2/255/c001]]\n\n'
            'Rivayet "إنما الأعمال بالنيات" [[hadis:bukhari/1]] ve yine [[tefsir:ibnkesir/2/255/c001]].\n\n'
            '> "لم يقله أحد" [[tefsir:ibnkesir/2/255/c001]]\n\nBölüm [[tefsir:ibnkesir/2/255]]. Yok [[tefsir:yok/c009]].'
            ' Kapalı [[klasik:tarifat/2/c001]].')
    checked = _check(text, {"tefsir": tefsir, "hadis": hadis})
    by_id = {}
    for s in checked.sources:
        by_id.setdefault(s["id"], []).append(s)
    assert [s["n"] for s in checked.sources] == [1, 2, 3, 4, 5]
    ok = by_id["tefsir:ibnkesir/2/255/c001"]
    assert ok[0]["library"] == "tefsir" and ok[0]["library_title"] == "Tefsir" and not ok[0].get("unverified")
    assert ok[0]["cite_as"] == "Eser › ibnkesir/2/255/c001" and ok[0]["source_name"] == "OpenITI"
    assert ok[1]["unverified"] and "not in these sentences" in ok[1]["problem"]       # tutmayan alıntı ayrı numara
    assert by_id["hadis:bukhari/1"][0]["library"] == "hadis"
    assert by_id["tefsir:ibnkesir/2/255"][0]["section"] and by_id["tefsir:ibnkesir/2/255"][0]["cite_as"] == "Tefsîr › آية 255"
    assert "tefsir:yok/c009" not in by_id and "klasik:tarifat/2/c001" not in by_id    # bilinmeyen ve açık olmayan
    assert checked.counts["unverified"] == 1 and checked.counts["dropped"] == 2
    assert "[[tefsir:ibnkesir/2/255/c001]]" in checked.raw and "[[tefsir:yok/c009]]" not in checked.raw
    assert "[2]" in checked.markdown and "[[" not in checked.markdown
    cites = [c for c in tefsir.calls if c[0] == "cite"]
    assert len(cites) == 1                                                        # kütüphane başına tek denetim
    assert {"id": "ibnkesir/2/255/c001", "quote": "هذه آية الكرسي"} in cites[0][1]["sources"]


def test_misspelled_book_resolves_to_the_report_read():
    """B16 Tur 4: model okuduğu tirmidhi/3364'ü [[hadis:tirmizi/3364]] diye yazmıştı; işaret düşüyordu."""
    hadis = FakeClient({"tirmidhi/3364": "انسب لنا ربك فأنزل الله", "bukhari/1": "إنما الأعمال بالنيات"})
    libs = k.Kutuphaneler({"hadis": hadis})
    loop = asyncio.new_event_loop()
    foreign = lambda lib, items: loop.run_until_complete(libs.verify(lib, items))    # noqa: E731
    try:
        text = 'Rivayet [[hadis:tirmizi/3364]]. Okunmamış [[hadis:tirmizi/1]]. Başka sayı [[hadis:tirmizi/9]].'
        checked = sohbet.check(FakeChecker(), text, foreign=foreign,
                               foreign_read={"hadis:tirmidhi/3364", "hadis:bukhari/1"})
    finally:
        loop.close()
    assert [s["id"] for s in checked.sources] == ["hadis:tirmidhi/3364"]
    assert checked.counts["fixed"] == 1 and checked.counts["dropped"] == 2      # benzemeyen ve okunmayan düşer
    assert sohbet._read_spelling("hadis", "buhari/1", {"hadis:bukhari/1"}) == "bukhari/1"
    assert sohbet._read_spelling("hadis", "musned/1", {"hadis:bukhari/1"}) is None


def test_without_libraries_foreign_marks_are_dropped():
    checked = sohbet.check(FakeChecker(), 'Söz [[tefsir:ibnkesir/2/255/c001]] ve [[risale:a/c001]].')
    assert [s["id"] for s in checked.sources] == ["a/c001"] and checked.counts["dropped"] == 1


def test_hadith_text_for_the_panel():
    """Sunucu `read_on`'u henüz tanımıyorsa (kod gönderilmeden önce) ilk görünüm `get_hadith`'ten, devamsız."""
    class Hadis(FakeClient):
        async def call(self, name, args):
            if name == "read_on":
                return "Unknown tool: read_on", True
            assert name == "get_hadith"
            return json.dumps({"id": args["id"], "isnad": "حدثنا", "matn": "إنما الأعمال", "cite_as": "Buhârî, no. 1"}), False
    lib = k.Kutuphaneler({"hadis": Hadis({})})
    text = asyncio.run(lib.text("hadis", "bukhari/1"))
    assert text["section_ref"] == "Buhârî, no. 1"
    assert [(s["text"], s["target"]) for s in text["sentences"]] == [("حدثنا", False), ("إنما الأعمال", True)]
    with pytest.raises(LookupError):
        asyncio.run(lib.text("hadis", "bukhari/1", "after"))


def test_hadith_panel_reads_on_in_the_chapter():
    """E7.6: hadis sunucusunun iç aracı `read_on` aynı bâbın önceki ve sonraki rivayetini verir."""
    class Hadis(FakeClient):
        async def call(self, name, args):
            assert name == "read_on"
            return json.dumps({"sentences": [{"id": "bukhari/3", "p": "bukhari/3", "text": "أول ما بدئ", "target": False,
                                              "heading": ["Buhârî, no. 3"]}], "more_after": True}), False
    text = asyncio.run(k.Kutuphaneler({"hadis": Hadis({})}).text("hadis", "bukhari/2", "after"))
    assert text["sentences"][0]["id"] == "bukhari/3" and text["more_after"]


class Readable(FakeClient):
    """get_passage ve search de veren öbür kütüphane (B16 Tur 3, C3)."""

    async def call(self, name, args):
        if name == "get_passage":
            self.calls.append((name, args))
            if args["id"] not in self.texts:
                return "No sentence", True
            return json.dumps({"sentences": [{"id": args["id"], "text": self.texts[args["id"]]}]}), False
        if name == "search":
            self.calls.append((name, args))
            words = args["query"].split()
            hits = [i for i, t in self.texts.items() if i.startswith(args["work"] + "/") and all(w in t for w in words)]
            return json.dumps({"results": [{"id": i} for i in hits]}), False
        return await super().call(name, args)


TABERI = {"taberi/2/286/p003": "حدثنا القاسم قال ثنا الحسين لما نزلت ضج المؤمنون منها",
          "taberi/2/286/p010": "ولا يضيق عليها في أمر دينها فيؤاخذها بهمة إن همت",
          "taberi/2/286/p011": "قال أبو جعفر وهذا قول آخر"}


def _check_with_tools(text, clients):
    libs = k.Kutuphaneler(clients)
    loop = asyncio.new_event_loop()
    foreign = lambda lib, items: loop.run_until_complete(libs.verify(lib, items))       # noqa: E731
    tool = lambda lib, name, args: loop.run_until_complete(libs.call(lib, name, args))  # noqa: E731
    try:
        return sohbet.check(FakeChecker(), text, foreign=foreign, foreign_tool=tool)
    finally:
        loop.close()


def test_foreign_quote_is_moved_and_mended_with_that_librarys_tools():
    # B16 Tur 3 (C3): yanlış kimlik ve bir harf farkı birlikte (AY02'de yalnız harf farkıydı: p010, "فلا"/"ولا")
    text = '> "فلا يضيق عليها في أمر دينها فيؤاخذها بهمة" [[tefsir:taberi/2/286/p003]]\n\nSon.'
    checked = _check_with_tools(text, {"tefsir": Readable(TABERI)})
    assert [s["id"] for s in checked.sources] == ["tefsir:taberi/2/286/p010"]
    assert not checked.sources[0].get("unverified") and checked.counts["fixed"] == 1
    assert "ولا يضيق عليها في أمر دينها فيؤاخذها بهمة" in checked.markdown and "فلا يضيق" not in checked.markdown


def test_foreign_quote_mended_in_place_and_unfound_stays_unverified():
    text = ('> "ولا يضيق عليهم في أمر دينها" [[tefsir:taberi/2/286/p010]]\n\n'
            '> "كلام لا يوجد في الكتاب أصلا" [[tefsir:taberi/2/286/p011]]')
    checked = _check_with_tools(text, {"tefsir": Readable(TABERI)})
    by_id = {s["id"]: s for s in checked.sources}
    assert not by_id["tefsir:taberi/2/286/p010"].get("unverified") and checked.counts["repaired"] == 1
    assert "ولا يضيق عليها في أمر دينها" in checked.markdown
    assert by_id["tefsir:taberi/2/286/p011"]["unverified"] and checked.counts["unverified"] == 1


class Neighbours(Readable):
    """get_passage komşularıyla (context) ve cite aralıkla ("a..p035")."""

    def _range(self, ident):
        first, _, last = ident.partition("..")
        if not last:
            return [first]
        last = f"{first.rpartition('/')[0]}/{last}"
        ids = sorted(self.texts)
        return ids[ids.index(first):ids.index(last) + 1] if first in ids and last in ids else []

    async def call(self, name, args):
        if name == "get_passage" and args.get("context"):
            self.calls.append((name, args))
            ids, span = sorted(self.texts), self._range(args["id"])
            i, j, c = ids.index(span[0]), ids.index(span[-1]), args["context"]
            return json.dumps({"sentences": [{"id": x, "text": self.texts[x], "target": x in span}
                                             for x in ids[max(0, i - c):j + c + 1]]}), False
        if name == "cite":
            self.calls.append((name, args))
            out = []
            for n, item in enumerate(args["sources"], 1):
                body = " ".join(self.texts[x] for x in self._range(item["id"]))
                ok = body and (not item.get("quote") or all(
                    p.strip() in body for p in item["quote"].replace("...", "…").split("…")))
                out.append({"n": n, "id": item["id"], "status": "ok" if ok else "problem",
                            "cite_as": f"Eser › {item['id']}", "source_name": "OpenITI",
                            **({} if ok else {"problem": "The quoted words are not in these sentences."})})
            return json.dumps({"sources": out}), False
        return await super().call(name, args)


def test_foreign_quote_across_two_parts_becomes_a_range():
    """B16 Tur 14 (BS74): alıntı basılı sayfa sınırında bölünen iki parçaya yayılıyor, model yalnız ikincisini
    gösterdi: iki parçalık aralığa taşınır, "doğrulanamadı" olmaz."""
    texts = {"bursevi/18/64-65/p034": "لا يزيد فى كماله بل كل منهما من حيث هو بالنظر",
             "bursevi/18/64-65/p035": "الى ذاته مع قطع النظر كمال محض لا يتصور فى واحد منهما نقصان أصلا",
             "bursevi/18/64-65/p036": "كلام آخر"}
    text = ('Ona göre: "كل منهما من حيث هو بالنظر الى ذاته ... كمال محض لا يتصور فى واحد منهما نقصان أصلا" '
            '[[tefsir:bursevi/18/64-65/p035]] Son.')
    checked = _check_with_tools(text, {"tefsir": Neighbours(texts)})
    assert [s["id"] for s in checked.sources] == ["tefsir:bursevi/18/64-65/p034..p035"]
    assert not checked.sources[0].get("unverified")



def test_foreign_quote_over_four_parts_marked_with_a_wrong_range_finds_its_window():
    """B20 Tur 2 (FK07): İbn Rüşd'ün dört görüşü p009..p012'ye yayılıyor, model p012..p013 yazdı: alıntı "doğrulanamadı"
    oluyordu (önceki onarım yalnız tek parçalık işaretin bir komşusuna bakıyordu)."""
    texts = {"bidaye/4/2/p008": "قال", "bidaye/4/2/p009": "فمنهم من رأى أن القصر هو فرض",
             "bidaye/4/2/p010": "ومنهم من رأى أنهما فرض مخير", "bidaye/4/2/p011": "ومنهم من رأى أن القصر سنة",
             "bidaye/4/2/p012": "ومنهم من رأى أنه رخصة", "bidaye/4/2/p013": "وبالرابع قال الشافعي"}
    quote = " ".join(texts[f"bidaye/4/2/p{i:03d}"] for i in range(9, 13))
    checked = _check_with_tools(f'> "{quote}" [[klasik:bidaye/4/2/p012..p013]]\n\nSon.', {"klasik": Neighbours(texts)})
    assert [s["id"] for s in checked.sources] == ["klasik:bidaye/4/2/p009..p012"]
    assert not checked.sources[0].get("unverified")


def test_vowel_marks_the_model_added_to_an_unvowelled_source_are_dropped():
    """B20 Tur 2 (YS08): Keşşâf'ın harekesiz metni modelin harekesiyle alıntılanmıştı; denetim harekeyi saymadığı için
    tutuyordu, okuyucu modelin harekesini müfessirin metni diye görüyordu. Harekeli kaynakta (Buhârî) dokunulmaz."""
    texts = {"kessaf/36/77-83/p016": "فإن قلت: ما حقيقة قوله أن يقول له كن فيكون؟",
             "kessaf/36/77-83/p017": "وَنَحْنُ نَقُولُ قَوْلُهُ حَقٌّ"}
    text = ('> "فَإِنْ قُلْتَ: مَا حَقِيقَةُ قَوْلِهِ" [[tefsir:kessaf/36/77-83/p016]]\n\n'
            '> "وَنَحْنُ نَقُولُ قَوْلُهُ حَقٌّ" [[tefsir:kessaf/36/77-83/p017]]\n\nSon.')
    checked = _check_with_tools(text, {"tefsir": Readable(texts)})
    assert '> "فإن قلت: ما حقيقة قوله" [1]' in checked.markdown
    assert '> "وَنَحْنُ نَقُولُ قَوْلُهُ حَقٌّ" [2]' in checked.markdown
    assert not any(s.get("unverified") for s in checked.sources)
    # B26: kayıt modelin harekeli sözüyle saklıydı, harekesi atılan alıntının adresi "bulunamadı" görünüyordu
    assert [s["cite_as"] for s in checked.sources] == ["Eser › kessaf/36/77-83/p016", "Eser › kessaf/36/77-83/p017"]
    assert all(s.get("source_name") for s in checked.sources)


def test_outside_record_prefers_the_same_quote_then_a_verified_one():
    """B26: aynı kaynağın tutmayan alıntısının kaydı doğrulanmış kaynağa geçmez, başka kaynağınki hiç geçmez."""
    bad, good = {"cite_as": "A", "problem": "x"}, {"cite_as": "A"}
    outside = {("hadis", "muslim/1", "yanlış"): bad, ("hadis", "muslim/1", "harekeli"): good}
    assert sohbet._outside_record(outside, ("hadis", "muslim/1"), "harekesiz") is good
    assert sohbet._outside_record(outside, ("hadis", "muslim/1"), "yanlış") is bad
    assert sohbet._outside_record(outside, ("hadis", "muslim/2"), None) == {}
    assert sohbet._outside_record({("hadis", "muslim/1", "yanlış"): bad}, ("hadis", "muslim/1"), None) == {}


# ---------------------------------------------------------------- uzak istemci: gerçek bir HTTP sunucusuna

def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def remote_server(small_db, tmp_path):
    uvicorn = pytest.importorskip("uvicorn")
    from risale_mcp.auth import AuthStore
    from risale_mcp.library import Library
    from risale_mcp.server import create_server, http_app
    public = "https://tefsir.example"
    store = AuthStore(tmp_path / "auth.db", server="tefsir")
    key = store.new_internal_key("sohbet")
    server = create_server(Library(small_db[0]), public, store, profile="genel")
    port = _free_port()
    config = uvicorn.Config(http_app(server, public, store), host="127.0.0.1", port=port, log_level="error")
    running = uvicorn.Server(config)
    thread = threading.Thread(target=running.run, daemon=True)
    thread.start()
    for _ in range(100):
        if running.started:
            break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}/mcp/{key}", store
    running.should_exit = True
    thread.join(5)


def test_remote_client_lists_and_calls_tools(remote_server):
    url, store = remote_server
    lib = dataclasses.replace(k.KUTUPHANELER["tefsir"], host="tefsir.example")
    remote = k.Remote(lib, url)

    async def go():
        tools = await remote.list_tools()
        text, error = await remote.call("search", {"query": "kiyamet"})
        remote.session = "eskimis-oturum"                       # oturum düşmüşse bir kez yeniden açılır
        again, _ = await remote.call("search", {"query": "kiyamet"})
        return tools, text, error, again
    tools, text, error, again = asyncio.run(go())
    assert "search" in [t["name"] for t in tools] and not error
    assert "sozler/10/hakikat-01" in text and "sozler/10/hakikat-01" in again
    logged = [r for r in store.usage() if r["name"] == "search"]
    assert logged and all(r["user"] == "(iç:sohbet)" and r["params"] is None for r in logged)


def test_remote_client_with_a_wrong_key_is_unavailable(remote_server):
    url, _ = remote_server
    lib = dataclasses.replace(k.KUTUPHANELER["tefsir"], host="tefsir.example")
    remote = k.Remote(lib, url.rsplit("/", 1)[0] + "/yanlis-anahtar")
    with pytest.raises(k.Unavailable):
        asyncio.run(remote.list_tools())


def test_mark_after_the_translation_goes_back_to_the_quotation():
    """Haiku işareti tercüme satırının altına yazıyordu: alıntı denetlenmiyordu (2026-11-26 denemesi)."""
    tefsir = FakeClient(TEXTS)
    text = ('> هذه آية الكرسي\n\nYapay zekâ tercümesi: "Bu, Kürsî âyetidir ve şanı büyüktür."\n\n'
            '[[tefsir:ibnkesir/2/255/c001]]\n\n> لم يقله أحد\n\nYapay zekâ tercümesi: "Kimse söylemedi." '
            '[[tefsir:ibnkesir/2/255/c001]]')
    checked = _check(text, {"tefsir": tefsir})
    sent = [c[1]["sources"] for c in tefsir.calls if c[0] == "cite"][0]
    assert {"id": "ibnkesir/2/255/c001", "quote": "هذه آية الكرسي"} in sent
    assert {"id": "ibnkesir/2/255/c001", "quote": "لم يقله أحد"} in sent
    assert "⚠" not in checked.markdown                     # tercüme işaretsiz alıntı sayılmaz
    assert checked.markdown.index("[1]") < checked.markdown.index("Yapay zekâ tercümesi")
    assert checked.counts["unverified"] == 1


def test_foreign_reads_count_as_read():
    calls = [("tefsir_read_section", {"section": "ibnkesir/2/255"},
              '{"section":"ibnkesir/2/255","items":[{"sentences":[{"id":"ibnkesir/2/255/c001"}]}]}', False),
             ("hadis_get_hadith", {"id": "bukhari/1"}, '{"id":"bukhari/1"}', False),
             ("tefsir_search", {"query": "x"}, '{"id":"kessaf/2/7/c001"}', False)]
    got = sohbet.foreign_read_ids(calls)
    assert {"tefsir:ibnkesir/2/255", "tefsir:ibnkesir/2/255/c001", "hadis:bukhari/1"} <= got
    assert "tefsir:kessaf/2/7/c001" not in got              # arama okuma değildir


def test_translation_inside_the_block_is_taken_out():
    """Haiku tercümeyi alıntı bloğuna koyuyordu: alıntı tutmuyor, tercüme "⚠ bulunamadı" alıyordu (tur 7)."""
    tefsir = FakeClient(TEXTS)
    text = ('> هذه آية الكرسي\n> Yapay zekâ tercümesi: "Bu, Kürsî âyetidir ve şanı büyüktür." '
            '[[tefsir:ibnkesir/2/255/c001]]')
    checked = _check(text, {"tefsir": tefsir})
    sent = [c[1]["sources"] for c in tefsir.calls if c[0] == "cite"][0]
    assert sent == [{"id": "ibnkesir/2/255/c001", "quote": "هذه آية الكرسي"}]
    assert "> Yapay" not in checked.markdown and "\nYapay zekâ tercümesi:" in checked.markdown
    assert "⚠" not in checked.markdown and not checked.counts["unverified"]


def test_quoted_rendering_next_to_foreign_marks_is_not_searched_in_the_risale(monkeypatch):
    monkeypatch.setattr(sohbet, "_place_unmarked", lambda checker, quote, read, context="", foreign=False: "")     # Risale'de yok
    text = ('Taberî halifeyi "yeryüzünde birbirinin yerine geçen nesil" diye anlar. Şöyle der:\n\n'
            '> هذه آية الكرسي [[tefsir:ibnkesir/2/255/c001]]\n\n'
            'Risale ise "hiç kimsenin söylemediği bir söz burada" der. Bakınız [[a/c001]].')
    checked = _check(text, {"tefsir": FakeClient(TEXTS)})
    first, _, second = checked.markdown.split("\n\n")[:3]
    assert "⚠" not in first and "⚠" in second
    assert checked.counts["unmarked_foreign"] == 1 and checked.counts["unmarked_missing"] == 1


def test_translation_label_variants(monkeypatch):
    monkeypatch.setattr(sohbet, "_place_unmarked", lambda checker, quote, read, context="", foreign=False: "")
    tefsir = FakeClient(TEXTS)
    text = ('> هذه آية الكرسي\n> Yapay zekâ tercümesi (AI translation): "This is the Throne Verse, it is great." '
            '[[tefsir:ibnkesir/2/255/c001]]\n\nRisale der ki (Yapay zekâ tercümesi: "bu satır modelin kendi '
            'tercümesidir") ve geçer.')
    checked = _check(text, {"tefsir": tefsir})
    assert "⚠" not in checked.markdown and "> Yapay" not in checked.markdown
    assert [c[1]["sources"] for c in tefsir.calls if c[0] == "cite"][0] == [
        {"id": "ibnkesir/2/255/c001", "quote": "هذه آية الكرسي"}]


def test_warning_text_when_libraries_are_open(monkeypatch):
    monkeypatch.setattr(sohbet, "_place_unmarked", lambda checker, quote, read, context="", foreign=False: "")
    text = 'Risale ise "hiç kimsenin söylemediği bir söz burada" der. Bakınız [[a/c001]].'
    assert sohbet.UNMARKED_NOTE_LIBRARIES in _check(text, {"tefsir": FakeClient(TEXTS)}).markdown
    assert sohbet.UNMARKED_NOTE in sohbet.check(FakeChecker(), text).markdown      # yalnız Risale: eski metin


def test_libraries_used_earlier_stay_open():
    history = [{"q": "Bakara 255", "a": 'Râzî: > "…" [[tefsir:razi/2/255/c004]] ve [[sozler/10/c001]]'},
               {"q": "devam", "a": "[[hadis:bukhari/1]] [[tefsir:alusi/2/255/c001]]"}]
    assert sohbet.used_libraries(history) == ("tefsir", "hadis")
    assert sohbet.used_libraries([]) == ()


def test_s14_8_unknown_report_points_to_find_by_citation():
    class Missing(FakeClient):
        async def call(self, name, args):
            return f"Error executing tool {name}: No report with id '{args.get('id')}'.", True
    libs = k.Kutuphaneler({"hadis": Missing({})})
    text, error = asyncio.run(libs.call("hadis", "get_hadith", {"id": "muslim:4927"}))
    assert error and "hadis_find_by_citation" in text and "never build one from memory" in text
    text, error = asyncio.run(libs.call("hadis", "search_hadith", {"query": "x"}))
    assert "find_by_citation" not in text


def test_b15_6_risale_fields_are_trimmed_when_closed():
    """B15.6: Risale kapalıyken öbür kütüphanelerin ve Kur'ân'ın sonuçlarındaki Risale alanları süzülür."""
    text = json.dumps({"ayah": 255, "risale": [{"id": "sozler/1"}], "risale_note": "x", "results": [
        {"id": "razi/2/255/p001", "in_risale": [1]}], "ayahs": [{"quoted_in_works": 3, "linked_in_works": {}}]})
    trimmed = json.loads(k.trim(text, risale=False))
    assert trimmed == {"ayah": 255, "results": [{"id": "razi/2/255/p001"}], "ayahs": [{}]}
    assert k.trim(text) == text and k.trim("not json", risale=False) == "not json"
    note = k.instructions(("tefsir",), general=True, risale=False)
    assert "beside the Risale-i Nur" not in note and note.endswith(k.RISALE_CLOSED)


def test_b15_7_closed_classical_groups():
    groups = k.klasik_groups()
    assert [g["id"] for g in groups] == ["fikih", "siyer", "kelam", "tasavvuf", "belagat"]
    assert groups[3]["hint"].endswith("(2 eser)")
    works = k.closed_works(k.closed_groups(["tasavvuf", "bilinmeyen"]))
    assert works == {"ihya", "munkiz"}
    text = json.dumps({"results": [{"id": "ihya/1/c001"}, {"id": "tarifat/2/c001"}], "by_work": {"ihya": 3, "tarifat": 1},
                       "works": [{"id": "munkiz"}, {"id": "mufredat"}]})
    assert json.loads(k.trim(text, True, works)) == {"results": [{"id": "tarifat/2/c001"}], "by_work": {"tarifat": 1},
                                                      "works": [{"id": "mufredat"}]}
    assert k.closed_call("read_section", {"section": "ihya/3"}, works)
    assert k.closed_call("search", {"group": "tasavvuf"}, works)
    assert k.closed_call("search", {"query": "x", "work": "tarifat"}, works) is None
    note = k.instructions(("klasik",), general=True, groups=("tasavvuf",))
    assert "closed these groups for this question: tasavvuf (ihya, munkiz)" in note


def test_own_prefix_is_stripped():
    """B16 (A2): `search_all`'ın önekli kimliği aracın kendi kütüphanesine öneksiz gider."""
    from risale_mcp.kutuphaneler import own_ids
    assert own_ids("klasik", {"section": "klasik:hasiyetud-desuki/3/8/metin", "depth": 2}) == \
        {"section": "hasiyetud-desuki/3/8/metin", "depth": 2}
    assert own_ids("tefsir", {"sources": [{"id": "tefsir:razi/2/255/p001", "quote": "x"}]}) == \
        {"sources": [{"id": "razi/2/255/p001", "quote": "x"}]}
    assert own_ids("tefsir", {"id": "hadis:bukhari/3"}) == {"id": "hadis:bukhari/3"}     # başkasınınki kalır


def test_foreign_cite_gets_the_answer_language_before_it_is_verified():
    """S13.20: öbür kütüphanenin `cite`'ı cevabın diliyle çağrılır (dil önceden denetimden sonra belirleniyordu)."""
    seen = []

    def foreign(lib, items, lang="tr"):
        seen.append(lang)
        return [{"id": i["id"], "cite_as": f"{lib} {i['id']} ({lang})", "verified": True} for i in items]
    text = ("Faith grows when it is watered, and this is said plainly in the book of the report below.\n\n"
            "> \"إنما الأعمال بالنيات\" [[hadis:bukhari/1]]\n\nAI translation: \"Actions are by intentions.\"")
    checked = sohbet.check(FakeChecker(), text, foreign=foreign)
    assert seen and set(seen) == {"en"}
    assert any("(en)" in (s.get("cite_as") or "") for s in checked.sources)


def test_arabic_words_of_another_work_take_their_own_mark():
    """B24.2: işaret cümlenin sonundayken araya konan söz denetlenmiyordu; Beyzâvî'nin sözü Râzî'nin numarasını aldı."""
    words = "ولا كرسي في الحقيقة ولا قاعد"
    calls = [("search_all", {}, json.dumps({"Tafsir": {"results": [
                 {"id": "tefsir:beyzavi/2/255/c011", "text": f"وما قدروا الله حق قدره {words}."}]}}), False),
             ("tefsir_get_passage", {}, json.dumps({"sentences": [
                 {"id": "razi/2/255/p083", "text": "والقول الرابع ما اختاره القفال"}]}), False)]
    seen = sohbet.seen_texts(calls)
    assert set(seen) == {"tefsir:beyzavi/2/255/c011", "tefsir:razi/2/255/p083"}
    line = f'Râzî Kaffâl\'ın yolunu verir: "{words}" — ne kürsî ne oturan vardır ([[tefsir:razi/2/255/p083]]).'
    asked = []

    def tool(found, error=False):
        def call(library, name, args):
            asked.append((library, name, args["work"]))
            return json.dumps({"results": found}), error
        return call
    moved, count = sohbet._quotes_of_other_works(line, seen, tool([]))
    assert count == 1 and f'"{words}" [[tefsir:beyzavi/2/255/c011]] — ne' in moved and moved.endswith("p083]]).")
    assert asked == [("tefsir", "search", "razi")]
    # işaretin eserinde de varsa, eser sorulamadıysa, söz iki başka eserde geçiyorsa, işaret sözün ardındaysa: dokunulmaz
    assert sohbet._quotes_of_other_works(line, seen, tool([{"id": "razi/1"}])) == (line, 0)
    assert sohbet._quotes_of_other_works(line, seen, tool([], error=True)) == (line, 0)
    both = {**seen, "tefsir:ebussuud/2/255/p001": seen["tefsir:beyzavi/2/255/c011"]}
    assert sohbet._quotes_of_other_works(line, both, tool([])) == (line, 0)
    beside = f'Râzî: "{words}" [[tefsir:razi/2/255/p083]].'
    assert sohbet._quotes_of_other_works(beside, seen, tool([])) == (beside, 0)
