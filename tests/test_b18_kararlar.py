"""B18.3'ün kararları (2026-12-06): veri gerektirmeyen kurallar."""

from risale_mcp import search as fts
from risale_mcp.citations import CITE_NOTE
from risale_mcp.hadis_library import CAUTION, CITE_NOTE as HADIS_CITE_NOTE
from risale_mcp.library import PARALLEL_WORKS, _dhal_dal_keys, _same_as_source, cite, short_path
from risale_mcp.quran import skeleton


def test_long_middle_heading_is_shortened_in_citation():
    """K18.1: eserin adı ve en alttaki başlık tam, aradaki 12 kelimeden uzun başlık ilk 8 kelime ve "…"."""
    long = " ".join(f"k{i}" for i in range(20))
    ref = f"et-Tabakātü'l-Kübrâ › {long} › Kısa Başlık"
    assert short_path(ref) == "et-Tabakātü'l-Kübrâ › k0 k1 k2 k3 k4 k5 k6 k7… › Kısa Başlık"
    leaf = f"Emirdağ Lahikası › {long}"
    assert short_path(leaf) == leaf                                  # en alttaki başlık kısalmaz
    assert cite(ref, "İlk kelimeler").endswith("› Kısa Başlık › “İlk kelimeler”")
    twelve = " ".join(["k"] * 12)
    assert short_path(f"A › {twelve} › B") == f"A › {twelve} › B"


def test_spelling_variants_become_or_groups():
    """K13.1 ve K27.3: kelime öbür yazımıyla OR'lanır; tırnaklı ifade ve dışlanan kelime olduğu gibi kalır."""
    assert fts.to_fts("iktisat", variants={"iktisat": ["iktisad"]}) == '(("iktisat" OR "iktisad"))'
    assert fts.to_fts('"iktisat" -kalp', variants={"iktisat": ["iktisad"], "kalp": ["kalb"]}) == '(("iktisat")) NOT "kalp"'
    assert fts.to_fts("iktisat*", variants={"iktisat": ["iktisad"]}) == '(("iktisat"* OR "iktisad"*))'
    arabic = fts.to_fts("هاذم", variants={"هاذم": ["هادم"]})
    assert '"هاذم"' in arabic and '"هادم"' in arabic and '"والهادم"' in arabic
    assert fts.plain_words('iktisat "kalp" -harp OR NEAR(a b, 5) هاذم') == ["iktisat", "هاذم"]


def test_dhal_dal_keys_change_one_word_at_a_time():
    """K27.3: "هاذم اللذات"ın iskeletinde yalnız birinci kelime değişen biçim de denenir ("اللذات" bozulmadan)."""
    keys = _dhal_dal_keys("هاذم اللذات")
    assert skeleton("هادم") + skeleton("اللذات") in keys
    assert skeleton("هاذم") + skeleton("اللذات") not in keys        # asıl iskelet zaten aranmıştı
    assert _dhal_dal_keys("كتاب") == []


def test_meal_equal_to_source_is_not_a_translation():
    """K22.2: meal alanı künyeyle aynıysa (yazım farkıyla da) meal değildir."""
    assert _same_as_source("İmam-i Gazâli, İhyâu Ulûmi'd-Dîn, 3:75.", "İmam-ı Gazâlî, İhyâu Ulûmi'd-Dîn, 3:75.")
    assert not _same_as_source("Hikmet, mü'minin kaybolmuş malıdır.", "Tirmizî, İlim: 19.")
    assert not _same_as_source(None, "Tirmizî, İlim: 19.")


def test_parallel_works_are_symmetric():
    """K6.3: aslı Arapça eserle Türkçesi iki yönde de eşlenir."""
    assert PARALLEL_WORKS["isaratul-icaz-arabi"] == "isaratul-icaz"
    assert PARALLEL_WORKS["isaratul-icaz"] == "isaratul-icaz-arabi"
    assert len(PARALLEL_WORKS) == 8


def test_notes_name_their_owner_and_the_second_connector():
    """K7.1 ve K16.1."""
    assert CAUTION["kesfulhafa"].startswith("This library's note, not the book's")
    for note in (CITE_NOTE, HADIS_CITE_NOTE):
        assert "another connector's cite" in note and "first" in note


# ------------------------------------------------------------ K12.1, K29.2, K4.1

from types import SimpleNamespace as NS

from risale_mcp import ayet_isareti, cite_dili, sohbet


def test_cite_language_codes():
    assert cite_dili.language(None) == "tr" and cite_dili.language("") == "tr"
    assert cite_dili.language("EN-us") == "en" and cite_dili.language("ar") == "ar"
    assert cite_dili.language("de") == "en"                         # öbür diller İngilizceye düşer
    assert cite_dili.heading("fr") == "Sources" and cite_dili.heading(None) == "Kaynaklar"


def test_cite_fixed_words_follow_the_language():
    """K12.1: aralık, yoldaki numara, hâşiye, alt satırın öneki ve notları okuyucunun dilinde; adlar aynı."""
    quoted = "Sözler › Birinci Söz › “Bismillah her hayrın başıdır”"
    assert cite_dili.range_phrase(quoted, 3, "cümle", "tr") == quoted + " ile başlayan 3 cümle"
    assert cite_dili.range_phrase(quoted, 3, "cümle", "en") == "Sözler › Birinci Söz › 3 sentences beginning “Bismillah her hayrın başıdır”"
    assert cite_dili.range_phrase(quoted, 2, "parça", "ar").endswith("› جزءان أولهما “Bismillah her hayrın başıdır”")
    ref = "Sözler › Onuncu Söz › 32. cümle › Hâşiye 2"
    assert cite_dili.path(ref, "en") == "Sözler › Onuncu Söz › sentence 32 › Footnote 2"
    assert cite_dili.path(ref, "tr") == ref
    assert cite_dili.path("Tefsir › Bakara › 4.–7. parça › Şerh", "ar") == "Tefsir › Bakara › الجزء 4–7 › شرح"
    line = "Hadis: Tirmizî, İlim: 19 (iktibas, doğrulanmadı)"
    assert cite_dili.embedded_line(line, "en") == "Hadith: Tirmizî, İlim: 19 (adapted, not verified)"
    assert cite_dili.embedded_line("Hadis: Buhârî (Fethu'l-Bârî), 1:5", "en") == "Hadith: Buhârî (Fethu'l-Bârî), 1:5"
    assert cite_dili.embedded_line("Âyet: Bakara Sûresi, 2:255", "ar") == "آية: Bakara Sûresi, 2:255"


def test_answer_language():
    assert cite_dili.detect('Risale-i Nur\'da sabır için şöyle denir ve bu böyledir:\n> "The quote" [[x/c001]]') == "tr"
    assert cite_dili.detect("The author says that patience is the key to relief, and this is in the Words.") == "en"
    assert cite_dili.detect("يقول المؤلف إن الصبر مفتاح الفرج") == "ar"
    assert cite_dili.detect("Haşir") == "tr"                         # belirsizse sayfanın dili


class LanguageChecker:
    def __init__(self):
        self.languages = []

    def sources(self, items, language=None):
        self.languages.append(language)
        return {"sources": [{"n": n, "id": i["id"], "cite_as": f"Yol {i['id']}"} for n, i in enumerate(items, 1)]}

    def _quote_sentences(self, quote, node, limit):
        return []

    def refresh(self):
        return NS(execute=lambda *a: NS(fetchone=lambda: None))


def test_chat_passes_the_answer_language():
    checker = LanguageChecker()
    checked = sohbet.check(checker, "The author says that patience is the key, and this is what the text says [[x/c001]].")
    assert checked.lang == "en" and checker.languages[-1] == "en"          # kaynakça satırları; ilk denetim dilsiz
    turkish = sohbet.check(LanguageChecker(), "Müellif sabrın ferahın anahtarı olduğunu söyler ve bu böyledir [[x/c001]].")
    assert turkish.lang == "tr"
    assert sohbet.answer_text({"markdown": "x", "sources": [{"n": 1, "cite_as": "Yol"}], "lang": "en"}).splitlines()[2] == "Sources"


def test_verse_block_has_no_turkish_meal_in_another_language():
    """K29.2: meal yalnız okuyucunun dilinde varsa (bugün yalnız Türkçe)."""
    v = ayet_isareti.Verses(5, 6, 6, "Mâide Sûresi, 5:6", [(6, "يَٓا اَيُّهَا الَّذ۪ينَ اٰمَنُٓوا")],
                            [(6, 6, "Ey iman edenler!")], "Tanzil")
    assert ayet_isareti.MEAL in ayet_isareti.block(v, 1)
    english = ayet_isareti.block(v, 1, "en")
    assert ayet_isareti.MEAL not in english and "Ey iman" not in english and english.endswith("Mâide Sûresi, 5:6")


def test_publisher_meal_label_in_answer_text():
    """K4.1: meal diye kabul edilen tırnaklı sözün kaynakça satırı nâşirin meali olduğunu söyler."""
    text = sohbet.answer_text({"markdown": "x", "sources": [{"n": 1, "cite_as": "Yol", "publisher_meal": True}]})
    assert text.endswith(f"[1] Yol ({sohbet.PUBLISHER_MEAL_LABEL})")


# ------------------------------------------------------------ K30.2

import json  # noqa: E402


def _read_call(section, first, last, of=120):
    result = {"section": section, "ref": "X › Bölüm", "coverage": {"sentences": f"{first}–{last}", "of": of}}
    return ("read_section", {"section": section}, json.dumps(result), False)


def test_reads_line_carries_coverage_past_the_length_limit():
    assert sohbet.reads([_read_call("x/1", 1, 40)]) == ["read_section(section=x/1) -> sentences 1–40/120"]
    whole = ("read_section", {"section": "x/2"}, json.dumps({"section": "x/2", "ref": "X"}), False)
    assert sohbet.reads([whole]) == ["read_section(section=x/2) -> whole section"]
    line = sohbet.reads([_read_call("x/" + "a" * 300, 1, 40)])[0]
    assert len(line) <= sohbet.MAX_READ_LINE and line.endswith("… -> sentences 1–40/120")
    assert sohbet.reads([("search", {"query": "haşir"}, "{}", False)]) == ["search(query=haşir)"]


def test_scope_note_merges_earlier_turns_coverage():
    """K30.2: önceki turda 1–40, bu turda 41–80 okunduysa kısmen okunan 80/120 cümledir; kapsamsız eski kayıt sayılmaz."""
    calls = [_read_call("x/1", 41, 80)]
    assert "(40/120 cümle)" in sohbet.scope_note(calls, [])
    assert "(80/120 cümle)" in sohbet.scope_note(calls, [], [{"r": ["read_section(section=x/1) -> sentences 1–40/120"]}])
    assert "(40/120 cümle)" in sohbet.scope_note(calls, [], [{"r": ["read_section(section=x/1)"]}])
    assert "Kısmen okunanlar" not in sohbet.scope_note(calls, [], [{"r": ["read_section(section=x/1) -> whole section"]}])


# ------------------------------------------------------------ K30.1, K20.1

from risale_mcp import pointers  # noqa: E402
from risale_mcp.normalize import search_words  # noqa: E402


def test_trigger_words():
    """K30.1: "yazdır…" ve "yazdığı/yazdıkları" tetiklemez; "yazdığım/yazdığımız", "yazdıklarım", "havâle" tetikler."""
    yes = ["Bunu Haşir Risalesi'nde yazdığım için", "yazdığımız gibi", "yazdıklarımda", "havâle ediyoruz", "yazdım"]
    no = ["Bunu yazdırdım", "onun yazdığı mektup", "talebelerin yazdıkları", "yazdırmak"]
    assert all(pointers._trigger(search_words(s)) for s in yes)
    assert not any(pointers._trigger(search_words(s)) for s in no)


def test_part_of_a_genitive_type_is_not_a_target():
    """K20.1: "Yirmiikinci Söz'ün Sekizinci Lem'ası" Söz'ün içindeki Lem'adır, eski adlı Sekizinci Lem'a değil; içinde
    bulunmazsa hiçbir yer (b: "Otuzüçüncü Söz'ün Yirmiyedinci Mektûb'u" Otuz Üç Pencere değil); kurallı eski ad
    ("Otuz Birinci Mektub'un Otuzuncu Lem'ası") çözülür."""
    exists = lambda i: i in {"sozler/22", "sozler/10", "lemalar/30", "sikke-i-tasdik-i-gaybi/lema-08"}
    child = lambda owner, slug: {("sozler/22", "lema-08"): "sozler/22/makam-02/lema-08"}.get((owner, slug))
    assert pointers._numbered("Yirmiikinci Söz’ün Sekizinci Lem'ası’nı izâh eden", exists, child) == [
        "sozler/22/makam-02/lema-08"]
    assert pointers._numbered("Yirmiikinci Söz’ün Sekizinci Lem'ası’nı izâh eden", exists) == []
    assert pointers._numbered("Otuzüçüncü Söz'ün Yirmiyedinci Mektûb'udur", lambda i: i == "sozler/33", child) == []
    assert pointers._numbered("Sekizinci Lem'a", exists) == ["sikke-i-tasdik-i-gaybi/lema-08"]
    assert "lemalar/30" in pointers._numbered("Otuz Birinci Mektub'un Otuzuncu Lem'ası", exists)
    assert pointers._numbered("Onuncu Söz ve Sekizinci Lem'a", exists) == ["sozler/10", "sikke-i-tasdik-i-gaybi/lema-08"]


def test_zeyl_heading_points_to_its_place():
    """K20.1: zeyl başlığı andığı yere gönderir (GB103); başlığın kendi atası sayılmaz, zeyl demeyen başlık sayılmaz."""
    nodes = {"mektubat/22/hatime", "mektubat/22", "lemalar/25", "mektubat/17"}
    exists, ref = (lambda i: i in nodes), (lambda i: f"Yol {i}")
    zeyl = {"section": "barla-lahikasi/kisim-03/218", "title": "Yirmi İkinci Mektub'un Hatimesindeki bahse bir zeyildir"}
    assert pointers.find([], "barla-lahikasi/kisim-03", exists, ref, [zeyl]) == [
        {"heading": "barla-lahikasi/kisim-03/218", "to": [{"id": "mektubat/22/hatime", "ref": "Yol mektubat/22/hatime"}]}]
    # a: metni başka yerde olan yer tutucu göndermez (text_elsewhere söyler); asıl yer zeylin aslına gönderir
    own = {"section": "lemalar/25/zeyl", "title": "Yirmibeşinci Lem'anın Zeyli", "subtitle": "Onyedinci Mektûb olup"}
    assert pointers.find([], "lemalar/25", exists, ref, [own]) == []
    copy = {"section": "mektubat/17", "title": "Onyedinci Mektûb", "subtitle": "Yirmibeşinci Lem'anın Zeyli"}
    assert pointers.find([], "mektubat/17", exists, ref, [copy])[0]["to"] == [{"id": "lemalar/25", "ref": "Yol lemalar/25"}]
    plain = {"section": "x/1", "title": "Onyedinci Mektûb hakkında"}
    assert pointers.find([], "x", exists, ref, [plain]) == []
