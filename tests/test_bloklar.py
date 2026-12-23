"""S30.1: cevabın bloklara çevrilmesi (`bloklar.py`)."""

from risale_mcp import bloklar

RISALE = {"n": 1, "id": "sozler/10/c004", "cite_as": "Sözler › Onuncu Söz › “Bir köy muhtarsız…”", "source_name": "e-Risale"}
NEXT = {"n": 2, "id": "sozler/10/c005..c006", "cite_as": "Sözler › Onuncu Söz › “Bir iğne ustasız…” ile başlayan 2 cümle",
        "source_name": "e-Risale"}
AYAH = {"n": 3, "id": "kuran:8:2", "cite_as": "Enfâl Sûresi, 8:2", "library": "kuran", "library_title": "Kur'ân-ı Kerîm"}
HADITH = {"n": 4, "id": "hadis:mecma/159", "cite_as": "Mecmaü'z-Zevâid, no. 159", "library": "hadis", "library_title": "Hadis"}
BAD = {"n": 5, "id": "lemalar/2/c001", "cite_as": "Lem'alar › İkinci Lem'a › “…”", "problem": "quote_not_found", "unverified": True}


def one(markdown, *sources):
    got = bloklar.convert(markdown, list(sources))
    assert not bloklar.lost(markdown, got["blocks"])
    return got["blocks"], got["sources"]


def test_paragraph_spans_and_refs():
    (b,), sources = one("Sabır **üç** *kısımdır* [1]. Şu [9] kaynaksız.", RISALE)
    assert b["type"] == "paragraph" and b["text"].startswith("Sabır üç kısımdır")
    assert {"t": "üç", "b": True} in b["spans"] and {"t": "kısımdır", "i": True} in b["spans"]
    assert {"ref": 1, "id": "sozler/10/c004"} in b["spans"]
    assert "[9]" in b["text"] and "[1]" not in b["text"]
    assert sources[0]["header"] == "Sözler › Onuncu Söz" and sources[0]["label"] == "“Bir köy muhtarsız…”"


def test_neighbours_merge_and_renumber():
    blocks, sources = one("A [1] B [2] C [4]", RISALE, NEXT, HADITH)
    assert [s["n"] for s in sources] == [1, 2]
    assert sources[0]["id"] == "sozler/10/c004..c006"
    assert sources[0]["label"] == "“Bir köy muhtarsız…” ile başlayan 3 cümle"
    assert (sources[1]["header"], sources[1]["label"], sources[1]["layer"]) == ("Hadis", "Mecmaü'z-Zevâid, no. 159", "hadis")
    assert [s["ref"] for s in blocks[0]["spans"] if "ref" in s] == [1, 1, 2]
    assert [s["id"] for s in blocks[0]["spans"] if "ref" in s][1] == NEXT["id"]       # atfın kendi cümleleri kaybolmaz


def test_unverified_does_not_merge():
    _, sources = one("A [1] B [5]", RISALE, BAD)
    assert [s["verified"] for s in sources] == [True, False]


def test_quote_with_ai_translation():
    (q, p), _ = one('> «الدين النصيحة» [4]\n\n*Yapay zekâ tercümesi:* "Din nasihattir."\n\nDevam.', HADITH)
    assert (q["layer"], q["script"], q["verified"], q["refs"]) == ("hadis", "arabic", True, [{"n": 1, "id": HADITH["id"]}])
    assert q["text"] == "«الدين النصيحة»"
    assert (q["translation"]["by"], q["translation"]["text"]) == ("ai", '"Din nasihattir."')
    assert p["text"] == "Devam."


def test_translation_after_a_stray_number():
    (q,), _ = one('> «الدين النصيحة»\n\n[4] Yapay zekâ tercümesi: "Din nasihattir."', HADITH)
    assert q["refs"][0]["n"] == 1 and q["translation"]["by"] == "ai" and q["layer"] == "hadis"


def test_translation_in_parentheses_loses_its_shell():
    (q,), _ = one('> «الدين النصيحة» [4]\n\n(Yapay zekâ tercümesi: "Din nasihattir.")', HADITH)
    assert q["translation"]["text"] == '"Din nasihattir."'


def test_several_publisher_translations_belong_to_one_quote():
    for gap in ("\n\n", "\n"):                                 # ayrı paragrafta ya da alt alta
        (q, p), _ = one(f'> "Söz لَا تَقْنَطُوا ve مَا لَا يُدْرَكُ" [1]\n\nnâşirin meali: Ümid kesmeyin!{gap}nâşirin meali: Terk edilmez.\n\nDevam.', RISALE)
        assert (q["translation"]["by"], q["translation"]["text"]) == ("publisher", "Ümid kesmeyin!\nTerk edilmez.")
        assert p["text"] == "Devam."


def test_verse_block():
    (q,), _ = one("> اِنَّمَا الْمُؤْمِنُونَ ﴿٢﴾ [3]\n\nEnfâl Sûresi, 8:2 · Türkiye Diyanet Vakfı meali: “Müminler ancak…”", AYAH)
    assert (q["script"], q["layer"]) == ("quran", "kuran")
    assert q["translation"] | {"spans": 0} == {"by": "vakif", "label": "Türkiye Diyanet Vakfı meali", "text": "“Müminler ancak…”",
                                              "spans": 0, "ref": "Enfâl Sûresi, 8:2"}


def test_a_verse_quoted_only_in_turkish_is_latin():
    assert bloklar.script_of("Ey iman edenler! Sabır ve namaz ile yardım isteyin.", "kuran")[1] == "latin"
    assert bloklar.script_of("إِنَّ اللَّهَ مَعَ الصَّابِرِينَ", "kuran")[1] == "quran"


def test_paragraphs_inside_a_quote_are_kept():
    (q,), _ = one('> "Bir."\n>\n> "İki." [1]', RISALE)
    assert q["text"] == '"Bir."\n\n"İki."' and "\n\n" in "".join(s.get("t", "") for s in q["spans"])


def test_quote_without_source_is_not_verified():
    (q,), _ = one("> Kaynaksız söz")
    assert q["refs"] == [] and q["verified"] is False and "layer" not in q


def test_arabic_inside_turkish_is_marked():
    (b,), _ = one("Metinde لَا تَقْنَطُوا مِنْ رَحْمَةِ اللّٰهِ geçer.")
    assert [s for s in b["spans"] if s.get("ar")] == [{"t": "لَا تَقْنَطُوا مِنْ رَحْمَةِ اللّٰهِ", "ar": True}]


def test_lists_folds_places_and_broken_places():
    md = ('## Başlık\n\n- bir [1]\n- iki\n  devamı\n\n1. x\n2. y\n\n:::ek Okunanlar\n- **Sözler**: üç\n\n> alıntı [1]\n:::\n\n'
          ':::yerler\n{"v":1,"title":"Yerler","note":"n","lists":[{"lib":"tefsir","title":"Tefsir","query":"صبر","total":9,'
          '"rows":[{"ref":"Râzî › 2:45","units":["tefsir:razi/2/45"],"why":["3 kez"],"also":"anlamca","read":true}]}]}\n:::\n\n'
          ':::yerler\n{bozuk\n:::\n\nSon')
    (h, ul, ol, fold, places, last), _ = one(md, RISALE)
    assert (h["type"], h["level"]) == ("heading", 1)
    assert [x["text"] for x in ul["items"]] == ["bir", "iki devamı"] and not ul["ordered"] and ol["ordered"]
    assert (fold["title"], [b["type"] for b in fold["blocks"]]) == ("Okunanlar", ["list", "quote"])
    row = places["lists"][0]["rows"][0]
    assert row == {"ref": "Râzî › 2:45", "ids": ["tefsir:razi/2/45"], "why": ["3 kez", "anlamca"], "read": True}
    assert places["lists"][0]["total"] == 9 and last["text"] == "Son"


def test_every_block_has_text():
    blocks, _ = one("# A\n\nb\n\n- c\n\n> d\n\n---\n\n| x | y |\n|---|---|", RISALE)
    assert all(isinstance(b["text"], str) for b in blocks)
    assert blocks[-1]["type"] == "paragraph" and "| x | y |" in blocks[-1]["text"]        # tablo düz metin


def test_draft_hides_unfinished_marks_and_shows_verses():
    marks = {"sozler/10/c004": {**RISALE, "mark": "sozler/10/c004"}, "kuran:8:2": {**AYAH, "n": 2, "mark": "kuran:8:2"}}
    verses = {"kuran:8:2": "> اِنَّمَا الْمُؤْمِنُونَ [2]\n\nEnfâl Sûresi, 8:2 · Türkiye Diyanet Vakfı meali: “…”"}
    got = bloklar.draft("Söz [[sozler/10/c004]] ve [[bilinmeyen/1]]\n[[kuran:8:2]]\nSonra [[sozler/1", marks, verses)
    assert [b["type"] for b in got] == ["paragraph", "quote", "paragraph"]
    assert "[[" not in "".join(b["text"] for b in got) and got[2]["text"] == "Sonra"
    assert got[1]["translation"]["by"] == "vakif" and "verified" not in got[1]


def test_plain_has_quotes_translations_and_sources():
    text = bloklar.plain(bloklar.convert('Giriş [1]\n\n> «الدين» [4]\n\nYapay zekâ tercümesi: "Din."', [RISALE, HADITH]))
    assert "Giriş [1]" in text and "> «الدين» [2]" in text and 'Yapay zekâ tercümesi: "Din."' in text
    assert "[2] Hadis › Mecmaü'z-Zevâid, no. 159" in text


def test_quran_text_matches_the_page():
    """Sayfanın (`sohbet.js` HAMDULLAH) ve sunucunun dönüşüm tablosu aynıdır."""
    import re
    from risale_mcp.sohbet_hesap import ASSETS
    js = (ASSETS / "sohbet.js").read_text(encoding="utf-8")
    table = re.search(r"const HAMDULLAH = \{(.*?)\};", js, re.S)[1]

    def char(text):
        return re.sub(r"\\u\{([0-9A-F]+)\}|\\u([0-9A-F]{4})", lambda m: chr(int(m[1] or m[2], 16)), text)
    page = {char(a): char(b) for a, b in re.findall(r'"([^"]+)": "([^"]*)"', table)}
    assert page == {chr(k): v or "" for k, v in bloklar._HAMDULLAH.items()}


def test_the_contract_schema_covers_the_answer():
    """Sözleşme `uygulama/api-v1.schema.json`: belgesiz alan ve `null` çıkmaz."""
    import json
    from jsonschema import Draft202012Validator
    from risale_mcp.paths import ROOT
    schema = json.loads((ROOT / "uygulama" / "api-v1.schema.json").read_text(encoding="utf-8"))
    unreachable = {"n": 6, "id": "tefsir:razi/2/255/c004", "cite_as": None, "library": "tefsir", "library_title": "Tefsir",
                   "problem": "The library could not check this source.", "unverified": True}
    md = ('# B\n\nSöz **k** `x` [1] [6] لَا تَقْنَطُوا مِنْ\n\n> «الدين» [4]\n\nYapay zekâ tercümesi: "Din."\n\n> Kaynaksız\n\n- a\n\n---\n\n'
          ':::ek E\n1. b\n:::\n\n:::yerler\n{"v":1,"title":"Y","lists":[{"lib":"risale","title":"R","query":"q","total":1,'
          '"rows":[{"ref":"S","id":"sozler/10","why":["1 kez"]}]}]}\n:::')
    got = bloklar.convert(md, [RISALE, HADITH, unreachable])
    Draft202012Validator(schema).validate({**got, "mode": "serbest", "steps": [], "corrected": False})
    assert {b["type"] for b in got["blocks"]} == {"heading", "paragraph", "quote", "list", "divider", "fold", "places"}
    lost_one = next(s for s in got["sources"] if s["layer"] == "tefsir")
    assert lost_one["label"] == "Kaynağa ulaşılamadı" and "source_name" not in lost_one and not lost_one["verified"]
