"""Sohbetin toplama araçları (S13.12, S14.4, S15; S34'ten beri kipsiz). `survey` (konu taraması, `dosya.py`,
`tarama_kutuphaneler.py`), `verse_file` (âyet dosyası, `ayet_dosyasi.py`), `hadith_file` (hadis dosyası,
`hadis_dosyasi.py`) ve genel sayfanın ilk araması `search_all`.

S34 (kullanıcının kararı, 2026-12-29): sohbette mod yoktur. Önceden okuyucu ya da sorunun kelimelerine bakan bir
yönlendirici bir mod seçiyor, mod da cevabın tarifini dayatıyordu: "Bakara 7'nin mukaddemesindeyim" diyen soru âyet
çalışmasına gidiyordu. Şimdi üç toplama aracı her soruda (devam sorusunda da) modelin elindedir, ne zaman gerektiğini
`WHEN`'den anlar, çağırmak zorunlu değildir. Kaynağa bağlılığın araca özgü kuralları (hüküm yok, anlamca yakın rivayet,
tefsirin seçimi, talebe imzası) sonucun `use` alanındadır (`USE`): yalnız araç çağrılınca okunur, cevabın biçimine
karışmaz. Cevabın altındaki yer listeleri de çağrılan araca bağlıdır (`sohbet.Chat._file_places`, `yerler.py`).

S35'ten beri genel sayfada modelin gördüğü araçları `sohbet_araclari.py` kurar, buradaki tanımları ve `USE`'u kullanır.

Kapsam okuyucunun kütüphane seçimidir; "Yalnız Risale-i Nur" seçimi istekte `mode: "risale"` diye gider
(`sohbet.RISALE_ONLY`). Eski mod adları (açık kalmış sekme, eski konuşma) serbest soru sayılır. Ölçümler `KAYIT.md` › S34.
"""

SURVEY_TOOL = {
    "name": "survey",
    "description": ("Gather every candidate place where a topic is treated: in the Risale-i Nur (treatises named in "
                    "the query, matching headings, sentences with the topic's words (word starts with *), and "
                    "meaning) and, with arabic or arabic_query, in the other open libraries. Returns the Risale's "
                    "candidates ranked, each with why it came (named, heading, words in N "
                    "sentences, meaning), its size, focus (subsections to read), the closest sentences, and signed "
                    "(who signs a letter)."),
    "input_schema": {
        "type": "object",
        "properties": {
            "topic": {"type": "string", "description": "The topic in the reader's words (today's language is fine)."},
            "terms": {"type": "array", "items": {"type": "string"},
                      "description": ("The text's own words for it, old and suffixed forms with * (ihlâs*, ihlas*), "
                                      "and treatise names if any (İhlâs Risalesi).")},
            "arabic": {"type": "array", "items": {"type": "string"},
                       "description": ("The topic's Arabic words without the article, with its root (إخلاص, خلص): "
                                       "searched in the other open libraries.")},
            "arabic_query": {"type": "string",
                             "description": ("A short Arabic phrase of the topic, best the Qur'an's own wording if it "
                                             "has one (مخلصين له الدين): searched by words in the tafsirs and by "
                                             "meaning in every open library.")},
            "concept": {"type": "boolean",
                        "description": "True if the reader asks what a term means: adds its dictionary definitions."},
        },
        "required": ["topic"],
    },
}
VERSE_TOOL = {
    "name": "verse_file",
    "description": ("Gather a verse study's file: the verse with the Türkiye Diyanet Vakfı translation, the tafsir "
                    "units treating it in the order of their authors' death, each with its share of this verse "
                    "(read_first lists the most extensive), and the places in the Risale-i Nur tied to it (kind, "
                    "strength, evidence sentence) and the sections quoting it."),
    "input_schema": {
        "type": "object",
        "properties": {
            "sura": {"type": "string", "description": "Sura number (1–114) or name, e.g. '2' or 'Bakara'."},
            "ayah": {"type": "integer", "minimum": 1, "description": "Verse number."},
        },
        "required": ["sura", "ayah"],
    },
}
HADITH_TOOL = {
    "name": "hadith_file",
    "description": ("Gather a hadith study's file: the reports in the hadith collections that carry a saying (by its "
                    "Arabic words, by a citation, by meaning), each with why it came, the scholars' layers and the "
                    "book's warning; and the places in the Risale-i Nur only if the Risale quotes the saying or is tied "
                    "to these reports."),
    "input_schema": {
        "type": "object",
        "properties": {
            "saying": {"type": "string", "description": "The saying as the reader wrote it (any language)."},
            "arabic": {"type": "string", "description": ("Its Arabic wording, if the reader gave it or it has a "
                                                         "well-known one (a search key only).")},
            "citation": {"type": "string", "description": "A reference the reader gave, e.g. 'Buharî, Ezân: 148'."},
            "about_risale": {"type": "boolean", "description": ("True if the reader asks about the Risale-i Nur (names "
                                                                "it or Bediüzzaman, or asks where it uses the saying).")},
        },
        "required": ["saying"],
    },
}
# S14.4 (genel setin ölçümü, 2026-11-28): genel sayfada model ilk aramayı Risale'nin `semantic_search`'üyle yapıyor,
# Türkçe ve zengin sonuçla yetinip öbür kütüphanelere hiç bakmıyordu (yalnız Risale'den cevaplanan yedi sorunun
# yedisinde ilk adım buydu). Bu araç anlamca aramayı bütün açık kütüphanelerde birlikte yapar ve sonuçları kütüphane
# kütüphane, yan yana verir: tek listede sıralansa Türkçe soru Türkçe külliyatta hep yüksek puan alır.
SEARCH_ALL_TOOL = {
    "name": "search_all",
    "description": ("Find passages by meaning in every open library at once (the tafsirs, the Risale-i Nur, the "
                    "hadith collections, the classical works, as open). Returns, library by library, the closest "
                    "sentences or reports (id with the library's name, work, excerpt) and the sections where the topic "
                    "concentrates. Similarity is comparable only within one library (a question in Turkish scores "
                    "higher in the Turkish Risale). Use it first for a question in today's words; then read the "
                    "candidates that answer the question best, in their own library."),
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "The question or topic, in any language."}},
        "required": ["query"],
    },
}
LOCAL_TOOLS = {"survey": SURVEY_TOOL, "verse_file": VERSE_TOOL, "hadith_file": HADITH_TOOL,
               "search_all": SEARCH_ALL_TOOL}


# Aracın açıklamasının önüne giden "ne zaman" ve sonucuyla giden "nasıl kullanılır" sözleri (S34)
WHEN = {
    "survey": ("Call it first when the reader asks where, in which works or treatises, or how widely a topic is "
               "treated, or wants all its places: one search finds only some of them. Not for a question one good "
               "passage answers, nor for finding a word inside a passage. "),
    "verse_file": ("Call it first when the reader asks what a verse means, how the commentators or the Risale-i Nur "
                   "read it, or where it occurs or is treated, in the Risale-i Nur alone too: it counts and lists all "
                   "the places, a search shows only the first ones. Not when the verse only says where the reader is (\"I am at the "
                   "part on Bakara 7 in this book\"): then read that passage itself. "),
    "hadith_file": ("Call it first when the reader asks about a saying as a hadith: whether it is one, its source, its "
                    "books, its grade or its wording, or where the Risale-i Nur uses it: the file lists all the places it "
                    "finds. Not for a question that only needs a report as support. "),
}
USE = {
    "survey": ("Read the central candidates before you rely on them; a word match alone is not a treatment, and a "
               "candidate signed by a student is that student's letter. Say what each place you name says; name only "
               "places you read. The page adds the full list of candidates itself."),
    "verse_file": ("Read what the question needs (tefsir_read_section with max_words about 1200, risale_read_section or "
                   "risale_get_passage), not everything listed. Choose tafsirs by read_first, never by fame, unless "
                   "the reader names one; give each work apart, in the order listed (the order of their authors' "
                   "death). A Risale-i Nur passage tied to the verse is never called a tafsir of it, and the kinds of "
                   "ties are this file's labels, not words for the reader. The page adds the list of places itself."),
    "hadith_file": ("Read the reports you use with hadis_get_hadith. A report that came only by meaning is this saying "
                    "only if its words show it: say so when you use one. Give the scholars' layers with the scholar's "
                    "name and the book's warning in your own words. Never weigh the reports against each other (\"the "
                    "real source\", \"the safest\"). Read a Risale-i Nur place before quoting it. The page adds the "
                    "list of reports itself."),
}
RISALE_ONLY_ARG = {"type": "boolean", "description": ("True if the reader asks only about the Risale-i Nur or "
                                                      "Bediüzzaman: the other libraries are left out.")}


def open_tools(chosen: tuple[str, ...] = ()) -> list[dict]:
    """Her soruda açık toplama araçları; âyet dosyası Tefsir, hadis dosyası Hadis açıksa."""
    names = ["survey", *(["verse_file"] if "tefsir" in chosen else []), *(["hadith_file"] if "hadis" in chosen else [])]
    out = []
    for name in names:
        tool = LOCAL_TOOLS[name]
        description = WHEN[name] + tool["description"]
        schema = tool["input_schema"]
        if name == "survey" and chosen:
            schema = {**schema, "properties": {**schema["properties"], "risale_only": RISALE_ONLY_ARG}}
        out.append({**tool, "description": description, "input_schema": schema})
    return out

