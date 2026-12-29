"""S13.12: kip kaydı. Bir kip, sohbetin bir soruyu nasıl ele aldığının tarifidir: okuyucuya görünen adı ve açıklaması,
modele giden kısa talimatı (sayfa notu olarak), modele açılan ek araçları, cevaptan sonra sunucunun eklediği mekanik
listeler. Kayıt **tek kaynaktır** (kullanıcının kararı, 2026-11-26): ileride MCP hazır komutları ve eklentinin
skill'leri de buradan üretilir (`docs/kipler-plani.md`). Kipler şimdilik okuyucunun açık seçimiyle çalışır;
yönlendirici (otomatik kip) aynı kaydı kullanacak.

Yalınlık ilkesi: serbest soru bugünkü akıştır; kipin parçaları yalnız o kip seçilince devreye girer.

Okuyucuya görünen adı "mod"dur (kullanıcının kararı, 2026-11-27). Menü (S15, 2026-11-30; az mod, kafa karışmasın):
Otomatik (varsayılan), Risale-i Nur'dan, Konu taraması, Âyet çalışması, Hadis çalışması; serbest soru Otomatik'in
içindedir (kayıtta `hidden`). Otomatik kurallarla seçer (`yonlendirici.py`), seçtiğinde cevabın başında not ve
"Serbest soru olarak sor" (`turns.auto`). "Risale-i Nur'dan" okuyucu kapatana kadar sürer (istekte `risale`), öbür
modlar tek soru, sonra okuyucunun kalıcı seçimine dönülür. Tur `turns.mode`'a yazılır. Kiplerin dosyaları: konu
taraması `dosya.py` (Risale'yi anan soruda yalnız Risale, `yonlendirici.mentions_risale`; anmıyorsa açık kütüphaneler,
`tarama_kutuphaneler.py`), âyet çalışması `ayet_dosyasi.py`, hadis çalışması `hadis_dosyasi.py`; taramanın sonundaki
tek liste "Konunun geçtiği yerler" `yerler.py`.
"""

import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Kip:
    id: str
    title: str                     # okuyucuya (Türkçe)
    hint: str                      # okuyucuya kısa açıklama, giriş kutusunun yer tutucusu
    instructions: str = ""         # modele (İngilizce), sorunun önünde sayfa notu olarak
    tools: tuple[str, ...] = ()    # bu kipte açılan ek araçlar (sohbetin kendi araçları)
    post: tuple[str, ...] = ()     # cevaptan sonra sunucunun eklediği listeler
    scope: tuple[str, ...] = field(default=("risale",))   # varsayılan kapsam (ileride: kuran, tefsir, hadis, klasik)
    libraries: tuple[str, ...] = ()   # S13.17: kipin kendiliğinden açtığı öbür kütüphaneler (okuyucunun seçimine eklenir)
    # S14.4: genel sayfanın kipi (yalnız `SOHBET_GENEL` açıkken görünür); `risale_only`: bugünkü Risale talimatı,
    # yalnız Risale'nin araçları (okuyucunun açtığı kütüphaneler de kapanır)
    general_only: bool = False
    risale_only: bool = False
    # S14.2 (2.10, kullanıcının kararı 2026-11-28): genel sayfada da Risale'ye ait kip (konu taraması yalnız Risale'de
    # tarar): orada adı `general_title`, davranışı "Risale-i Nur'dan" gibi (bugünkü talimat, yalnız Risale)
    risale_scope: bool = False
    general_title: str = ""
    general_hint: str = ""          # S14.5: genel sayfadaki açıklama (boşsa `hint`)
    # S15.2: genel sayfada (öbür kütüphaneler açıkken) modele giden talimat (boşsa `instructions`)
    general_instructions: str = ""
    hidden: bool = False            # S15.3: menüde görünmez (serbest soru Otomatik'in içindedir)
    with_title: str = ""            # S15.3: Otomatik'in notundaki adı ("Âyet çalışmasıyla cevaplandı")


SURVEY_INSTRUCTIONS = """\
Mode chosen by the reader: topic survey (where a topic is treated across the works).
1. First call survey once, with the topic and its words: the words the text itself would use, old and suffixed \
forms with * (ihlâs*, ihlas*; sabr*, sabır*; ye's, me'yus*), and names of treatises if the reader used one; set \
concept to true if the reader asks what a term means. The page gathers the candidate places from every search \
(names, headings, words, meaning) and returns them ranked, each with why it came and where to read (focus); with \
concept, also the publisher's dictionary entry (name it as the risaleoku.com dictionary, never as the author's words).
2. Read the central candidates (their focus, with read_section or get_passage): usually four to six. A word match \
alone is not a treatment; a candidate signed by a student is a student's letter.
3. Answer: the places grouped by work, the central ones first, each with what it says, quoted and marked. Name only \
places you read. Do not write a list of further places yourself: the page adds at the end one list of all the \
candidates, those you read marked, with the word counts. If the reader asks how many, give the page's \
count (sentences and places with the words); the number of candidates is not a count."""

SURVEY_GENERAL_INSTRUCTIONS = """\
Mode chosen by the reader: topic survey (where a topic is treated, across the open libraries).
1. First call survey once, with: topic; terms, the Risale-i Nur's own Turkish words for it, old and suffixed forms \
with * (ihlâs*, ihlas*; sabr*, sabır*), and treatise names if the reader used one; arabic, the topic's Arabic words \
without the article, with its root for al-Mufradat (إخلاص، مخلص، خلص); arabic_query, a short Arabic phrase of the \
topic, best the Qur'an's own wording if it has one (مخلصين له الدين); concept true if the reader asks what a term \
means. The page returns the Risale's \
candidates ranked (why, focus) and, for each open library, its candidates: tefsir.verses (verses where several \
exegetes treat the topic), hadis.reports, klasik.sections; with concept, the dictionary entry (the publisher's), \
al-Ta'rifat's definition and al-Mufradat's root entry.
2. Read what you will use: in each library that gave relevant candidates, the two to four central ones (the verses \
most exegetes treat, reports found by words first, classical sections, the Risale's top candidates and their focus). \
A word match alone is not a treatment; a candidate signed by a student is a student's letter.
3. Answer grouped by library, each place in a sentence or two with its quotation marked: if concept, open with a \
short definition part (the dictionary named as the risaleoku.com dictionary, al-Ta'rifat, al-Mufradat); then the \
Qur'an: the verses you read, each mark [[kuran:<sura>:<verse>]] on its own line; then the hadith books; then those \
who explain them, by relevance: the Risale-i Nur, the tafsirs (what the exegetes say at those verses), the classical \
works. If the question asks about the Risale-i Nur (names it or Bediüzzaman), the Risale comes first. Leave out a \
library that gave nothing relevant, without comment. Name only places you read. Do not write a list of further places \
yourself: the page adds the list of all the candidates. If the reader asks how many, give the page's counts \
(count, word_total), which count words, not treatments."""

VERSE_INSTRUCTIONS = """\
Mode chosen by the reader: verse study (one verse of the Qur'an, in the Risale-i Nur and in the classical tafsirs).
1. Call verse_file once with the verse (sura number or name, verse number). If the reader named the verse by its \
words or its common name and you are not sure which it is, find it first (search, get_ayah). verse_file returns the \
verse with the Türkiye Diyanet Vakfı translation; the places in the Risale-i Nur tied to it (kind of tie, strong \
first) and the sections that quote it; and the tafsir units that treat it, in the order of their authors' death, \
with how much each devotes to this verse (share) and read_first: the units that treat it most extensively.
2. Read the Risale's strong ties first (read_section or get_passage at their evidence), then the tafsir units in \
read_first with tefsir_read_section (max_words about 1200; at most four units; go further only if the question \
needs it). Never choose a tafsir by its fame: follow read_first unless the reader names a work.
3. Answer in this order, with short headings: the verse and its translation (name it as the Türkiye Diyanet Vakfı \
translation); in the Risale-i Nur (name each tie by its kind; a Risale passage is never called a tafsir of the \
verse; if there is no tie, say so plainly and give where it is quoted); in the tafsirs (each work apart, strictly in \
the order verse_file lists them, which is the order of their authors' death, never by the order you read them; its \
Arabic quoted exactly with your labelled translation); then your interpretation \
under its own heading, where any relation between the works is yours. Do not list the units or places you did not \
read: the page adds them. Follow verse_file's note about the Hadith Library."""

# S19.6 (kullanıcının kararı, 2026-11-30): genel sayfada âyetin ardından tefsirler, sonra Risale; soru Risale'yi
# soruyorsa Risale önce. Risale sayfasının âyet çalışması (`VERSE_INSTRUCTIONS`) aynı kalır.
VERSE_GENERAL_INSTRUCTIONS = """\
Mode chosen by the reader: verse study (one verse of the Qur'an, in the classical tafsirs and in the Risale-i Nur).
1. Call verse_file once with the verse (sura number or name, verse number). If the reader named the verse by its \
words or its common name and you are not sure which it is, find it first (search, get_ayah). verse_file returns the \
verse with the Türkiye Diyanet Vakfı translation; the tafsir units that treat it, in the order of their authors' \
death, with how much each devotes to this verse (share) and read_first: the units that treat it most extensively; \
and the places in the Risale-i Nur tied to it (kind of tie, strong first) and the sections that quote it.
2. Read the tafsir units in read_first with tefsir_read_section (max_words about 1200; at most four units; go \
further only if the question needs it), then the Risale's strong ties (risale_read_section or risale_get_passage at \
their evidence). Never choose a tafsir by its fame: follow read_first unless the reader names a work.
3. Answer in this order, with short headings: the verse and its translation (name it as the Türkiye Diyanet Vakfı \
translation); in the tafsirs (each work apart, strictly in the order verse_file lists them, which is the order of \
their authors' death, never by the order you read them; its Arabic quoted exactly with your labelled translation); in \
the Risale-i Nur (name each tie by its kind; a Risale passage is never called a tafsir of the verse; if there is no \
tie, say so plainly and give where it is quoted); then your interpretation under its own heading, where any relation \
between the works is yours. If the reader asks about the Risale-i Nur (names it or Bediüzzaman), give the Risale part \
before the tafsirs. Do not list the units or places you did not read: the page adds them. Follow verse_file's note \
about the Hadith Library."""

HADITH_INSTRUCTIONS = """\
Mode chosen by the reader: hadith study (a saying presented as a hadith, in the hadith collections first).
1. Call hadith_file once with the saying as the reader wrote it; add arabic with its Arabic wording if the reader \
gave it or it has a well-known Arabic wording (only a search key: it counts as found only if the file finds it), and \
citation if the reader gave a reference (Buharî, Ezân: 148); set about_risale if the reader asks about the Risale-i Nur \
or Bediüzzaman. The file returns the reports, each with why it came \
(words: the Arabic occurs in it; citation: in the cited chapter's region; meaning: close in meaning, possibly another \
saying), the scholars' layers as the edition gives them, the book's warning (book_note), and the Risale-i Nur's \
places only if the Risale quotes this saying or is tied to these reports.
2. Read with hadis_get_hadith the reports that carry the saying (words first, then citation; at most five). A \
report that came only by meaning is this saying only if its words show it: say so when you use one.
3. Open with one or two sentences on what the books hold: in which books the saying's words were found (a report \
whose why is words), or, if none came by words, that it was not found with these words in these books, which never \
means it is not a hadith. Then, with short headings: in the hadith books (each report apart: book and number, its \
words quoted exactly in a block, the layers with the scholar's name, the book_note in your own words); every \
translation of yours, in a block or in a sentence, begins with "Yapay zekâ tercümesi:" (in English "AI translation:"); then, only if the file gives \
risale places, in the Risale-i Nur (read the places with get_passage before quoting; give the hadith_support \
evidence in plain words; publisher_footnotes are the publishers' references, never the Risale's own: do not say the \
Risale names a source unless its text does); if the file says there is no Risale tie, write no Risale section and \
do not mention the Risale, unless the reader asks about it: then follow the file's risale note; if the reader asks where the Risale-i Nur quotes it, give that part first. Never rule \
on a report yourself, and never weigh the reports against each other ("the \
real source", "the safest"): give what each book says. Keep any interpretation short, under its own heading. Do not \
list the reports or places you did not read: the page adds them."""

# D17.2 (kullanıcının kararları, 2026-12-05): hafif talimatta kiplerin biçim kuralları gevşer: hadis çalışması
# kontrol listesi gibi doldurulmaz (bulunmayan katman, uyarı ya da Risale bağı raporlanmaz), âyet çalışmasında başlık ve
# ayrı "yorum" başlığı şartı yok. Kaynağa bağlılık (okumadan dayanmamak, hüküm ve tartı yok, tercüme etiketi) aynı.
HADITH_LIGHT = """\
Mode chosen by the reader: hadith study (a saying presented as a hadith, in the hadith collections first).
1. Call hadith_file once with the saying as the reader wrote it; add arabic with its Arabic wording if the reader \
gave it or it has a well-known Arabic wording (only a search key: it counts as found only if the file finds it), and \
citation if the reader gave a reference (Buharî, Ezân: 148); set about_risale if the reader asks about the Risale-i Nur \
or Bediüzzaman. The file returns the reports, each with why it came \
(words: the Arabic occurs in it; citation: in the cited chapter's region; meaning: close in meaning, possibly another \
saying), the scholars' layers as the edition gives them, the book's warning (book_note), and the Risale-i Nur's \
places only if the Risale quotes this saying or is tied to these reports.
2. Read with hadis_get_hadith the reports that carry the saying (words first, then citation; at most five). A \
report that came only by meaning is this saying only if its words show it: say so when you use one.
3. Open with what the books hold: in which books the saying's words were found (a report whose why is words), or, if \
none came by words, that it was not found with these words in these books, which never means it is not a hadith. \
Then each report you read: book and number, its words quoted exactly in a block, your translation beginning with \
"Yapay zekâ tercümesi:" (in English "AI translation:"), and, where the file gives them, the layers with the scholar's name and the book's warning in \
your own words. Give the Risale-i Nur's places when the file gives them (read them with get_passage before quoting; \
the hadith_support evidence in plain words; publisher_footnotes are the publishers' references, never the Risale's \
own); if the reader asks where the Risale-i Nur quotes it, give that first. Say what you found, not what is absent. \
Never rule on a report yourself, and never weigh the reports against each other ("the real source", "the safest"): \
give what each book says. Do not list the reports or places you did not read: the page adds them."""


VERSE_LIGHT = (     # (eski, yeni): âyet çalışmasının iki talimatında da birer kez geçer (`text` denetler)
    ("3. Answer in this order, with short headings:", "3. Answer in this order:"),
    ("if there is no tie, say so plainly and give where it is quoted", "with no tie, give where it is quoted, if anywhere"),
    ("then your interpretation under its own heading, where any relation between the works is yours",
     "then, when the question invites it, your own reading, where any relation between the works is yours"))

VERSE_FREE = ("then, when the question invites it, your own reading,", "then your own reading, if you have one,")     # S33


KIPLER: dict[str, Kip] = {k.id: k for k in (
    # S15.3 (kullanıcının kararı, 2026-11-30): varsayılan Otomatik; kurallar yalnız açık durumlarda bir kip seçer
    # (`yonlendirici.py`), tutmazsa soru serbest soru olarak cevaplanır. Serbest soru menüden çıktı, kayıtta kalır
    # (eski turlar, "Serbest soru olarak sor", ölçüm).
    Kip("otomatik", "Otomatik", "Sorunuzu yazın, soruya uygun mod kendiliğinden seçilsin"),
    Kip("serbest", "Serbest soru", "Risale-i Nur'a dair bir soru yazın", general_hint="Bir soru yazın", hidden=True),
    # S14.1 K2 (kullanıcının kararı, 2026-11-28): "Risale-i Nur'dan cevapla" seçeneği; açıkken bugünkü davranış aynen
    Kip("risale", "Risale-i Nur'dan", "Cevap yalnız Risale-i Nur'dan gelsin (siz kapatana kadar)", general_only=True,
        risale_only=True),
    # S15.2 (kullanıcının kararı, 2026-11-30): genel sayfada açık kütüphanelerde de tarar (2.10'daki "Risale-i Nur'da
    # konu taraması" kalktı); "Risale-i Nur'dan" seçiliyken yalnız Risale
    Kip("tarama", "Konu taraması", "Bir konu yazın, eserlerde geçtiği yerleri toplayalım",
        instructions=SURVEY_INSTRUCTIONS, tools=("survey",), post=("other_places",),
        general_instructions=SURVEY_GENERAL_INSTRUCTIONS, with_title="Konu taramasıyla",
        general_hint="Bir konu yazın, kütüphanelerde geçtiği yerleri toplayalım"),
    Kip("ayet", "Âyet çalışması", "Bir âyet yazın (Bakara 255, Âyetü'l-Kürsî), Risale'de ve tefsirlerde birlikte bakalım",
        instructions=VERSE_INSTRUCTIONS, tools=("verse_file",), post=("verse_places",), libraries=("tefsir",),
        general_instructions=VERSE_GENERAL_INSTRUCTIONS, with_title="Âyet çalışmasıyla",
        general_hint="Bir âyet yazın (Bakara 255, Âyetü'l-Kürsî), tefsirlerde ve Risale-i Nur'da birlikte bakalım"),
    # S15.1 (kullanıcının kararı, 2026-11-30): asıl kaynak hadis kitapları; Risale yalnız o hadisi anıyorsa
    Kip("hadis", "Hadis çalışması", "Bir söz ya da hadis yazın, hadis kitaplarında arayalım",
        instructions=HADITH_INSTRUCTIONS, tools=("hadith_file",), post=("hadith_places",), libraries=("hadis",),
        with_title="Hadis çalışmasıyla"),
)}
DEFAULT = "serbest"
AUTO = "otomatik"


def get(kip_id: str | None) -> Kip:
    return KIPLER.get(kip_id or DEFAULT, KIPLER[DEFAULT])


def risale_only(kip: Kip, general: bool) -> bool:
    """Bu kip bu sayfada yalnız Risale mi (bugünkü talimat, öbür kütüphaneler kapalı)."""
    return kip.risale_only or (general and kip.risale_scope)


# S13.20: İngilizce sayfada kiplerin adı, açıklaması ve cevabın başındaki not ("… cevaplandı"); `base` Türkçe kalır
# (sayfa örnek kartlarını kipe onunla bağlar)
ENGLISH = {
    "otomatik": ("Automatic", "Write your question and the suitable mode is chosen by itself", ""),
    "serbest": ("Free question", "Write a question about the Risale-i Nur", "Write a question"),
    "risale": ("From the Risale-i Nur", "The answer comes only from the Risale-i Nur (until you turn it off)", ""),
    "tarama": ("Topic survey", "Write a topic and we will gather the places in the works where it is treated",
               "Write a topic and we will gather the places in the libraries where it is treated"),
    "ayet": ("Verse study", "Write a verse (Baqara 255, Ayat al-Kursi) and we will look at it in the Risale and the "
             "tafsirs together", "Write a verse (Baqara 255, Ayat al-Kursi) and we will look at it in the tafsirs and "
             "the Risale-i Nur together"),
    "hadis": ("Hadith study", "Write a saying or a hadith and we will search the hadith collections", ""),
}


def public(general: bool = False) -> list[dict]:
    """Arayüz için: id, ad, açıklama. Genel sayfanın kipleri yalnız `general` açıkken (S14.4); genel sayfada Risale'ye
    ait kipin adı `general_title`, `risale_only` işaretiyle (sayfa kütüphane işaretini ona göre gösterir). Ad ve
    açıklama sayfanın dilinde (S13.20, `dil`)."""
    from risale_mcp import dil
    out = []
    for k in KIPLER.values():
        if not general and k.general_only:
            continue
        title = k.general_title if general and k.general_title else k.title
        hint = k.general_hint if general and k.general_hint else k.hint
        answered = f"{k.with_title} cevaplandı" if k.with_title else ""
        if dil.en() and k.id in ENGLISH:
            title, hint_en, general_hint_en = ENGLISH[k.id]
            hint = general_hint_en if general and general_hint_en else hint_en
            answered = f"Answered as a {title[0].lower() + title[1:]}" if k.with_title else ""
        out.append({"id": k.id, "title": title, "base": k.title, "hint": hint, "libraries": list(k.libraries),
                    **({"risale_only": True} if risale_only(k, general) else {}),
                    **({"answered": answered} if k.with_title else {}),
                    **({"with_title": k.with_title} if k.with_title and not dil.en() else {}),
                    **({"hidden": True} if k.hidden else {})})
    return out


# ------------------------------------------------------------ sohbetin kendi araçları

SURVEY_TOOL = {
    "name": "survey",
    "description": ("Gather every candidate place where a topic is treated: in the Risale-i Nur (treatises named in "
                    "the query, matching headings, sentences with the topic's words (word starts with *), and "
                    "meaning) and, with arabic or arabic_query, in the other open libraries. Returns the Risale's "
                    "candidates ranked, each with why it came (named, heading, words in N "
                    "sentences, meaning), its size, focus (subsections to read), the closest sentences, and signed "
                    "(who signs a letter). Call it once at the start of a topic survey."),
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
                    "strength, evidence sentence) and the sections quoting it. Call it once at the start of a verse "
                    "study."),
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
                    "to these reports. Call it once at the start of a hadith study."),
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


# S34 (kullanıcının kararı, 2026-12-29): modsuz sohbet. Kip seçilmez, cevabın tarifi yoktur: üç toplama aracı her soruda
# (devam sorusunda da) modelin elindedir, ne zaman gerektiğini açıklamasından anlar, çağırmak zorunlu değildir. Kaynağa
# bağlılığın kipe özgü kuralları (hüküm yok, anlamca yakın rivayet, tefsirin seçimi, talebe imzası) sonucun `use`
# alanındadır: yalnız araç çağrılınca okunur, cevabın biçimine karışmaz.
OPEN_WHEN = {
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
OPEN_USE = {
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
    """Modsuz sohbette her soruda açık toplama araçları; âyet dosyası Tefsir, hadis dosyası Hadis açıksa."""
    names = ["survey", *(["verse_file"] if "tefsir" in chosen else []), *(["hadith_file"] if "hadis" in chosen else [])]
    out = []
    for name in names:
        tool = LOCAL_TOOLS[name]
        description = OPEN_WHEN[name] + re.sub(r" Call it once at the start of [^.]*\.$", "", tool["description"])
        schema = tool["input_schema"]
        if name == "survey" and chosen:
            schema = {**schema, "properties": {**schema["properties"], "risale_only": RISALE_ONLY_ARG}}
        out.append({**tool, "description": description, "input_schema": schema})
    return out


def text(kip: Kip, general: bool = False, light: bool = False, free: bool = False) -> str:
    """Kipin sorunun önüne giden talimatı: genel sayfada varsa genel hâli (S15.2); `light` (D17.2) hafif hâli, `free`
    (S33) hafifin yorumu serbest hâli."""
    out = kip.general_instructions if general and kip.general_instructions else kip.instructions
    if not light or not out:
        return out
    if kip.id == "hadis":
        return HADITH_LIGHT
    if kip.id == "ayet":
        for old, new in VERSE_LIGHT + ((VERSE_FREE,) if free else ()):
            assert out.count(old) == 1, (kip.id, old)
            out = out.replace(old, new)
    return out
