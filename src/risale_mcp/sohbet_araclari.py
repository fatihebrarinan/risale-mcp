"""S35: sohbetin genel sayfasında modelin gördüğü araçlar (kullanıcının fikri ve kararı, 2026-12-30).

Dört kütüphane açıkken model 41 araç görüyordu, çünkü aynı iş her kütüphanede ayrı araçtı (`risale_get_passage`,
`tefsir_get_passage`…): kayıtlı 447 cevapta 7'si hiç, 5'i cevapların yüzde birinden azında çağrılmıştı, yeni bir
kütüphane ≈10 araç daha demekti. Şimdi iş başına bir araç var, kütüphane parametredir ya da kimlikten bulunur (eser
kimlikleri katalogda tektir): `read`, `search_words`, `search_all`, `outline`, `verse_file`, `hadith_file`, `survey`,
`get_ayah`, `lookup_word`.

Bu modül yalnız ön yüzdür, veriye dokunmaz:

- `tools`: modele giden araçlar, açık kütüphanelere göre (kapalı kütüphane seçeneklerde görünmez).
- `route`: modelin çağrısını bugünkü iç araçlara çevirir (`read("tefsir:razi/2/3")` -> `tefsir_read_section`).
  Çağrı kaydı, durum satırları, alıntı denetimi, okuma kaydı ve yer listeleri iç adlarla çalışmayı sürdürür.
  Eski adla gelen çağrıya karışmaz (None), o da çalışır.
- `for_model`: sonucun modele giden hâli: öbür kütüphanelerin kimlikleri önekli (model kütüphaneyi artık araç adından
  bilemez, işarete öneki buradan kopyalar), iletilerdeki araç adları yeni. Kayda sonucun aslı girer.
- `system`, `note`: talimatın ve önceki cevapların okuma notunun yeni adlara göre hâli. MCP talimatı ve kütüphane
  blokları kendi yerlerinde aynen durur, çünkü eklentiler eski adları kullanır.

Tefsir kapalıyken `verse_file` Risale'nin `find_ayah`'ına, Hadis kapalıyken `hadith_file` `find_hadith`'e gider.
"Yalnız Risale-i Nur" seçimi ve MCP eklentileri değişmedi. Eski düzen `SOHBET_ARACLAR=eski` ile döner; kullanıcı
memnunsa 10 Ocak 2027'de silinir (`PLANLAR.md` S35.4).
"""

import json
import re
from dataclasses import dataclass, field

LIBRARIES = ("risale", "tefsir", "hadis", "klasik")
LABELS = {"risale": "Risale-i Nur Library", "tefsir": "Tafsir Library", "hadis": "Hadith Library",
          "klasik": "Classical Islamic Library"}
RISALE_GROUPS = ("eski-said", "ana-cilt", "mecmua", "hizb", "osmanlica")
EACH_LIMIT = 6              # `search_words` birkaç kütüphanede birden ararken kütüphane başına sonuç


@dataclass
class Route:
    """`calls`: iç araçlar (önekli ad, girdi); birden çoksa sonuç kütüphane kütüphane verilir. `error`: modele ileti."""
    calls: list[tuple[str, dict]] = field(default_factory=list)
    error: str = ""


# ---------------------------------------------------------------- araçların tanımı

def _open(chosen: tuple[str, ...], risale: bool) -> tuple[str, ...]:
    return tuple(k for k in LIBRARIES if (risale if k == "risale" else k in chosen))


def _groups(libraries: tuple[str, ...]) -> str:
    parts = []
    if "klasik" in libraries:
        parts.append("klasik: belagat (rhetoric, language, terms), kelam, tasavvuf, siyer (the Prophet's life), fikih "
                     "(law)")
    if "risale" in libraries:
        parts.append("risale: " + ", ".join(RISALE_GROUPS))
    return "; ".join(parts)


def tools(base: list[dict], chosen: tuple[str, ...] = (), risale: bool = True) -> list[dict]:
    """Modele giden araçlar, sabit sırayla. `base`: Risale sunucusunun araçları (`get_ayah` ve `lookup_word` oradan)."""
    from risale_mcp import toplama
    libraries = _open(chosen, risale)
    by_name = {t["name"]: t for t in base}
    library = {"type": "string", "enum": list(libraries), "description": "Only this library."}
    work = {"type": "string", "description": "Only this work or hadith collection (its id, e.g. sozler, razi, bukhari)."}
    group = {"type": "string", "description": f"Only this group of works. {_groups(libraries)}."}
    offset = {"type": "integer", "minimum": 0, "default": 0, "description": "Skip this many results."}
    limit = {"type": "integer", "minimum": 1, "maximum": 50}
    scope = {"library": library, "work": work, **({"group": group} if _groups(libraries) else {})}
    kinds = ["a section (sozler/10, tefsir:razi/2/3, klasik:tarifat/2: its text in order, in pages)",
             "a sentence or part, or a range 'first..last' (sozler/10/c010..c015), with context sentences around it"]
    if "hadis" in libraries:
        kinds += ["a report (hadis:bukhari/1)", "a chapter of a hadith collection",
                  "a hadith reference as books write it ('Buharî, Ezân: 148', 'Müsned 14870')"]

    out = [_get_ayah(by_name["get_ayah"])]
    out.append({
        "name": "search_all",
        "description": ("Find passages by meaning. Without a scope it searches every open library at once and returns, "
                        "library by library, the closest sentences or reports and the sections where the topic "
                        "concentrates; with library, work or group, more results from there alone. Similarity is "
                        "comparable only within one library (a question in Turkish scores higher in the Turkish "
                        "Risale). Use it first for a question in today's words; then read the candidates that answer "
                        "it best."),
        "input_schema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "The question or topic, in any language."},
            **scope, "limit": {**limit, "default": 10, "description": "Results, when a scope is given."},
            "offset": offset}, "required": ["query"]},
    })
    narrator = {"narrator": {"type": "string", "description": (
        "Hadith collections: a Companion's or narrator's name in Arabic, searched in the chain, e.g. 'النواس بن سمعان'; "
        "with or without query.")}} if "hadis" in libraries else {}
    out.append({
        "name": "search_words",
        "description": ("Find sentences by the text's own words, names and terms, best matches first, with the total, "
                        "the matches per work and matching section titles; also the way to find a sentence the reader "
                        "quotes. The Risale-i Nur is in Turkish, the other libraries in Arabic: without a scope, "
                        "Arabic words are searched in the open Arabic libraries and Turkish words in the Risale (for "
                        "its Arabic, give library risale). An unquoted "
                        "Arabic word also matches its forms with attached و ف ب ل ك and the article. If nothing "
                        "matches, search fewer and more distinctive words."),
        "input_schema": {"type": "object", "properties": {
            "query": {"type": "string", "description": (
                "Words (all must occur), \"exact phrase\", prefix*, OR, -exclude, NEAR(a b, 5). Vowel marks and "
                "Turkish letters are optional.")},
            **scope, **narrator,
            "limit": {**limit, "description": f"Results (default 20 in one library, {EACH_LIMIT} in each of several)."},
            "offset": offset}, "required": [] if narrator else ["query"]},
    })
    out.append({
        "name": "read",
        "description": ("Read the text of any id the tools return, in whichever library it is: " + "; ".join(kinds) +
                        ". Sentences come with their ids, printed volume and page where known, and the layers that "
                        "are not the author's (notes, commentary, the publisher's translations) marked."),
        "input_schema": {"type": "object", "properties": {
            "id": {"type": "string", "description": "The id exactly as a tool returned it, or a hadith reference."},
            "context": {"type": "integer", "minimum": 0, "maximum": 20, "default": 0,
                        "description": "For a sentence or range: neighbouring sentences to add on each side."},
            "max_words": {"type": "integer", "minimum": 200, "maximum": 8000, "default": 1500,
                          "description": "For a section: the approximate size of one page."},
            "cursor": {"type": "string", "description": "next_cursor from the previous page, to continue."}},
            "required": ["id"]},
    })
    out.append({
        "name": "outline",
        "description": ("See what there is to read: the works of a library (ids, authors, editions; when a work of "
                        "the Risale was written), or the heading tree of a work, section or hadith collection with "
                        "the size of each part."),
        "input_schema": {"type": "object", "properties": {
            "id": {"type": "string", "description": (f"A library ({', '.join(libraries)}) for its works, or a work or "
                                                     "section id for its headings.")},
            **({"group": group} if _groups(libraries) else {}),
            "depth": {"type": "integer", "minimum": 0, "maximum": 6, "default": 2,
                      "description": "How many levels of headings."}}, "required": ["id"]},
    })
    if risale and "lookup_word" in by_name:
        out.append({k: by_name["lookup_word"][k] for k in ("name", "description", "input_schema")})
    out += _gather(toplama, libraries)
    return [{**t, "description": rename(t["description"])} for t in out]


def _get_ayah(tool: dict) -> dict:
    return {k: tool[k] for k in ("name", "description", "input_schema")}


def _gather(toplama, libraries: tuple[str, ...]) -> list[dict]:
    """Toplama araçları; âyet ve hadis dosyası Tefsir ya da Hadis kapalıyken de, Risale'nin yerleri için."""
    chosen = tuple(k for k in libraries if k != "risale")
    out = [t for t in toplama.open_tools(chosen) if t["name"] == "survey"]
    if "risale" in libraries or "tefsir" in libraries:
        tool = toplama.VERSE_TOOL
        schema = {**tool["input_schema"], "required": ["sura"], "properties": {
            **tool["input_schema"]["properties"],
            "ayah": {"type": "integer", "minimum": 1, "description": "Verse number; without it, where the works quote "
                                                                     "any verse of the sura."},
            **({"risale_only": toplama.RISALE_ONLY_ARG} if len(libraries) > 1 and "risale" in libraries else {})}}
        out.append({**tool, "description": toplama.WHEN["verse_file"] + tool["description"], "input_schema": schema})
    if "risale" in libraries or "hadis" in libraries:
        tool = toplama.HADITH_TOOL
        out.append({**tool, "description": toplama.WHEN["hadith_file"] + tool["description"]})
    return out


# ---------------------------------------------------------------- kimlik -> kütüphane

_PREFIX = re.compile(r"^(risale|tefsir|hadis|klasik):(?=\S)")
_AYAH = re.compile(r"^(?:kuran:)?(\d{1,3}):(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?$")
_SENTENCE = re.compile(r"/[cp]\d{3,}(?:/[hs]\d+(?:/c\d{3,})?)?$")
_REPORT = re.compile(r"^[a-z-]+/s?\d+(?:-\d+)?$")
_ARABIC = re.compile(r"[\u0600-\u06ff]")
_ID = re.compile(r"^[a-z][a-z0-9-]*/[A-Za-z0-9/_-]+(?:\.\.[A-Za-z0-9/_:-]+)?$")


def _slugs() -> dict[str, str]:
    from risale_mcp.sohbet import _foreign_slugs
    return _foreign_slugs()


def split(ident: str) -> tuple[str, str]:
    """(kütüphane, öneksiz kimlik). Önek yanlışsa eserin kendi kütüphanesi geçerlidir; bilinmeyen eser Risale'dedir."""
    ident = str(ident or "").strip().strip("[]")
    named = _PREFIX.match(ident)
    bare = _PREFIX.sub("", ident)
    first, dots, last = bare.partition("..")
    bare = first + dots + _PREFIX.sub("", last)
    library = _slugs().get(re.split(r"[/:]", bare, maxsplit=1)[0])
    if library is None and bare.startswith("kunye/"):
        library = "hadis"
    if library == "hadis":                               # "musned:14870"
        bare = bare.replace(":", "/", 1)
    return library or (named.group(1) if named else "risale"), bare


def _of_path(path: str) -> str:
    """Başlık yolunun ("Mefâtîhu'l-Gayb › …") kütüphanesi, eserin adından."""
    title = path.split("›", 1)[0].strip()
    from risale_mcp.catalog.klasik import KLASIK_WORKS
    from risale_mcp.catalog.tefsir import TEFSIR_WORKS
    for library, works in (("tefsir", TEFSIR_WORKS), ("klasik", KLASIK_WORKS)):
        if any(w.title == title for w in works):
            return library
    return "risale"


def _name(library: str, tool: str) -> str:
    return tool if library == "risale" else f"{library}_{tool}"


def _given(**args) -> dict:
    return {k: v for k, v in args.items() if v not in (None, "")}


def _closed(library: str, what: str = "") -> Route:
    return Route(error=(f"{what + ' belongs to the ' if what else 'The '}{LABELS[library]}, which the reader closed for "
                        "this question; use the open libraries."))


# ---------------------------------------------------------------- çağrının yönü

def route(name: str, args: dict, chosen: tuple[str, ...] = (), risale: bool = True) -> Route | None:
    """Modelin çağrısının iç araçları; bu yüzün aracı değilse None (çağrı olduğu gibi çalışır)."""
    args = args if isinstance(args, dict) else {}
    libraries = _open(chosen, risale)
    match name:
        case "read":
            return _read(args, libraries)
        case "outline":
            return _outline(args, libraries)
        case "search_words" | "search_all":
            return _search(name, args, libraries)
        case "verse_file":
            sura, ayah = args.get("sura"), args.get("ayah")
            if ayah and "tefsir" in libraries and not (args.get("risale_only") and risale):
                return Route([(name, _given(sura=sura, ayah=ayah))])
            library = "risale" if risale else "tefsir"
            if library not in libraries:
                return _closed("tefsir")
            return Route([(_name(library, "find_ayah"), _given(sura=str(sura or ""), ayah=ayah))])
        case "hadith_file":
            if "hadis" in libraries:
                return Route([(name, args)])
            if not risale:
                return _closed("hadis")
            return Route([("find_hadith", {"text": str(args.get("arabic") or args.get("saying") or "")})])
    return None


def _read(args: dict, libraries: tuple[str, ...]) -> Route:
    ident = str(args.get("id") or args.get("section") or "").strip()
    if not ident:
        return Route(error="Give the id to read, exactly as a tool returned it.")
    page = _given(cursor=args.get("cursor"), max_words=args.get("max_words"))
    if m := _AYAH.match(ident):
        return Route([("get_ayah", _given(sura=m[1], ayah=int(m[2]), end=int(m[3]) if m[3] else None,
                                          context=min(int(args.get("context") or 0), 10) or None))])
    if "›" in ident:
        library = _of_path(ident)
        return Route([(_name(library, "read_section"), {"section": ident, **page})]) if library in libraries \
            else _closed(library, f"'{ident}'")
    library, bare = split(ident)
    if "/" not in bare and re.search(r"[\s,]", bare):    # "Buharî, Ezân: 148"
        return Route([("hadis_find_by_citation", {"citation": bare})]) if "hadis" in libraries else _closed("hadis")
    if library not in libraries:
        if library == "hadis" and "risale" in libraries and _REPORT.match(bare):
            return Route([("get_hadith", {"id": bare})])     # Risale'deki hadislerin rivayetleri Risale'nin sunucusunda da var
        return _closed(library, f"'{ident}'")
    if library == "hadis":
        if bare.startswith("kunye/"):
            return Route([("hadis_get_parallels", {"id": bare})])
        if _REPORT.match(bare):
            return Route([("hadis_get_hadith", {"id": bare})])
        if "/" not in bare:
            return Route([("hadis_get_outline", {"id": bare})])
        cursor = str(args.get("cursor") or "")
        return Route([("hadis_read_chapter", {"id": bare, **({"cursor": int(cursor)} if cursor.isdigit() else {})})])
    if ".." in bare or _SENTENCE.search(bare):
        return Route([(_name(library, "get_passage"), {"id": bare, **_given(context=args.get("context"))})])
    return Route([(_name(library, "read_section"), {"section": bare, **page})])


def _outline(args: dict, libraries: tuple[str, ...]) -> Route:
    ident = str(args.get("id") or "").strip()
    group = str(args.get("group") or "").strip()
    if not ident and group:
        ident = _group_library(group) or ""
    if not ident:
        return Route([(_name(k, "list_books" if k == "hadis" else "list_works"), {}) for k in libraries])
    if ident in LIBRARIES:
        if ident not in libraries:
            return _closed(ident)
        return Route([(_name(ident, "list_books"), {}) if ident == "hadis"
                      else (_name(ident, "list_works"), _given(group=group))])
    library, bare = (_of_path(ident), ident) if "›" in ident else split(ident)
    if library not in libraries:
        return _closed(library, f"'{ident}'")
    if library == "hadis":
        depth = args.get("depth")
        return Route([("hadis_get_outline", {"id": bare, **({"depth": min(int(depth), 4)} if depth is not None else {})})])
    return Route([(_name(library, "get_outline"), {"section": bare, **_given(depth=args.get("depth"))})])


def _group_library(group: str) -> str | None:
    from risale_mcp.kutuphaneler import KLASIK_GROUP_TITLES
    return ("klasik" if group in KLASIK_GROUP_TITLES else "risale" if group in RISALE_GROUPS
            else "tefsir" if group == "tefsir" else None)


def _search(name: str, args: dict, libraries: tuple[str, ...]) -> Route:
    query, narrator = str(args.get("query") or "").strip(), str(args.get("narrator") or "").strip()
    if not query and not narrator:
        return Route(error="Give the query.")
    library = str(args.get("library") or "").strip()
    if library and library not in LIBRARIES:
        return Route(error=f"Unknown library '{library}': one of {', '.join(libraries)}.")
    work, group = str(args.get("work") or "").strip(), str(args.get("group") or "").strip()
    if work in LIBRARIES:                                # kütüphanenin adı eser diye verildi
        library, work = library or work, ""
    if work:
        library, work = split(work)
    elif group:
        library = _group_library(group) or library
    elif narrator:
        library = "hadis"
    if library and library not in libraries:
        return _closed(library, f"'{work}'" if work else "")
    meaning = name == "search_all"
    if not library:
        if meaning:
            return Route([("search_all", {"query": query})])
        # Arapça kelime Arapça kütüphanelerde, öbürü Risale'de; Risale'de Arapça ancak istenince (Osmanlıca ciltler aynı
        # harflerle yazılı, Türkçenin kopyaları öne geçiyordu)
        others = tuple(k for k in libraries if k != "risale")
        many = others if others and (_ARABIC.search(query) or "risale" not in libraries) else ("risale",)
    else:
        many = (library,)
    limit = args.get("limit") or (None if len(many) == 1 else EACH_LIMIT)
    calls = []
    for k in many:
        tool = "semantic_search" if meaning else "search_hadith" if k == "hadis" else "search"
        place = _given(book=work, narrator=None if meaning else narrator) if k == "hadis" \
            else _given(work=work, group=group if group != "tefsir" else None)
        if k == "hadis" and meaning and limit:
            limit = min(int(limit), 30)
        calls.append((_name(k, tool), {**_given(query=query), **place, **_given(limit=limit,
                                                                                offset=args.get("offset") or None)}))
    return Route(calls)


# ---------------------------------------------------------------- modele giden metin

# İç araç adı -> modelin gördüğü ad. `read_chapter` yalnız önekliyken: Risale'nin hadis dayanağında aynı adlı bir
# değer var (`hadith_support: read_chapter`).
_NEW = {"get_passage": "read", "read_section": "read", "get_hadith": "read", "find_by_citation": "read",
        "get_parallels": "read", "get_outline": "outline", "list_works": "outline", "list_books": "outline",
        "semantic_search": "search_all", "search_hadith": "search_words", "find_sentence": "search_words",
        "find_ayah": "verse_file", "find_hadith": "hadith_file", "lookup_word": "lookup_word"}
_OLD_NAME = re.compile(r"(?<![\w/])(?:(?:risale|tefsir|hadis|klasik)_(" + "|".join([*_NEW, "read_chapter", "search"])
                       + r")|(" + "|".join(_NEW) + r"))(?![\w])")
_REPEATED = re.compile(r"\b(read|outline|search_words|search_all|verse_file)(?:(?:, or|,| or| and) \1\b)+(?!_)")


def rename(text: str) -> str:
    """Metindeki iç araç adları modelin gördüğü adlarla ("get_passage or read_section" -> "read")."""
    text = (text.replace("find_by_citation, read_chapter)", "read, outline)")
            .replace("get_outline, read_chapter or search", "get_outline or search")
            .replace("use the hadis_ tools if", "search them if"))
    text = _OLD_NAME.sub(lambda m: {"read_chapter": "read", "search": "search_words"}.get(m[1]) or _NEW[m[1] or m[2]], text)
    return _REPEATED.sub(r"\1", text)


SEARCH_ALL_NOTE = re.compile(r"Read what you will use with that library's own tools \([^)]*\)\.")


def _prefixed(node, slugs: dict[str, str], libraries: tuple[str, ...]):
    if isinstance(node, dict):
        return {k: v if k == "work" else _prefixed(v, slugs, libraries) for k, v in node.items()}
    if isinstance(node, list):
        return [_prefixed(v, slugs, libraries) for v in node]
    if isinstance(node, str) and len(node) < 300 and _ID.match(node):
        library = slugs.get(node.split("/", 1)[0])
        return f"{library}:{node}" if library in libraries else node
    return node


def for_model(results: list[tuple[str, str, bool]], chosen: tuple[str, ...] = ()) -> tuple[str, bool]:
    """(iç araç, sonuç, hata mı) -> (modele giden metin, hata mı). Birden çok sonuç kütüphane adıyla yan yana durur."""
    slugs = _slugs()

    def one(text: str):
        try:
            return _prefixed(json.loads(text), slugs, chosen)
        except ValueError:
            return text
    if len(results) == 1:
        _, text, error = results[0]
        data = re.sub(r"\bread_chapter\b", "read", text) if error else one(text)
        text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    else:
        error = all(e for _, _, e in results)
        out = {}
        for name, body, failed in results:
            head = name.partition("_")[0]
            out[LABELS[head if head in chosen else "risale"]] = {"error": body[:400]} if failed else one(body)
        text = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    return rename(SEARCH_ALL_NOTE.sub("Read what you will use with read.", text)), error


# Talimatın araç adı geçen cümleleri, eski -> yeni (kapalı kütüphanenin cümlesi talimatta yoktur). Kalan tek tük adları
# `rename` çevirir. Kaynak ve yorum kuralları değişmez.
PROMPT = (
    ("Through the tools below you read the Qur'an and libraries, each with its own tools named after it: the hadith "
     "collections (hadis_…), the classical tafsirs (tefsir_…) and the classical works of the Islamic sciences "
     "(klasik_…), in their original Arabic; and the Risale-i Nur (risale_…),",
     "Through the tools below you read the Qur'an and four libraries, all with the same tools: the hadith collections "
     "(hadis), the classical tafsirs (tefsir) and the classical works of the Islamic sciences (klasik), in their "
     "original Arabic; and the Risale-i Nur (risale),"),
    ("use the search tool of the library concerned (risale_search, tefsir_search, hadis_search_hadith, klasik_search). "
     "Each library has its own tools, named after it: read a Risale-i Nur id with risale_get_passage or "
     "risale_read_section, and an id marked tefsir:, hadis: or klasik: only with that library's tools. get_ayah reads",
     "use search_words. An id begins with its library's name (tefsir:, hadis:, klasik:; a Risale-i Nur id has none): "
     "copy it exactly as returned, in calls and in marks. get_ayah reads"),
    ("Read what you will rely on, in context, with its library's own tools: tefsir_get_passage or tefsir_read_section, "
     "hadis_get_hadith, klasik_get_passage or klasik_read_section, and in the Risale-i Nur risale_get_passage (a "
     "sentence or a range first..last, with context) or risale_read_section. In the Risale-i Nur,",
     "Read what you will rely on, in context, with read: it takes any id (a sentence or a range first..last with "
     "context, a section, a report). In the Risale-i Nur,"),
    ("a verse the question is about: verse_file; to look a verse up: tefsir_find_ayah and risale_find_ayah;",
     "a verse the question is about, or where a verse is treated: verse_file;"),
    ("reports on a subject: the hadis_ tools (risale_find_hadith only when the question asks about the Risale-i Nur);",
     "reports on a subject: search_all or search_words in hadis;"),
    ("For a verse, tefsir_find_ayah gives,", "For a verse, verse_file gives,"),
    ("agrees with or rejects another unless tefsir_text_links records it; a relation you notice yourself is your "
     "interpretation.", "agrees with or rejects another; a relation you notice yourself is your interpretation."),
    ("hadis_get_parallels lists the reports that share a report's wording (a group, kunye/N): found by words,",
     "A report's parallels are groups (kunye/N) of reports that share its wording, read by the group's id: found by "
     "words,"),
    ("the unit is the report (id bukhari/1, musned/14870)", "the unit is the report (id hadis:bukhari/1, hadis:musned/14870)"),
    ("use risale_find_hadith (Risale tools) first.", "use hadith_file with about_risale."),
    ("klasik_search and klasik_semantic_search take group", "search_words and search_all take group"),
    ("klasik_list_works gives,", "outline with id klasik gives,"),
    ("(written, in risale_list_works, risale_get_outline and risale_read_section)", "(written, in outline and read)"),
    ("Tafsir Library (tools tefsir_…)", "Tafsir Library (tefsir)"),
    ("Hadith Library (tools hadis_…)", "Hadith Library (hadis)"),
    ("Classical Islamic Library (tools klasik_…)", "Classical Islamic Library (klasik)"),
    ("Risale-i Nur Library (tools risale_…)", "Risale-i Nur Library (risale)"),
)
CLOSED_RISALE = ("its tools (risale_…) are not available and the other libraries' results leave out its places.",
                 "it cannot be read and the other libraries' results leave out its places.")


def system(text: str) -> str:
    for old, new in (*PROMPT, CLOSED_RISALE):
        text = text.replace(old, new)
    return rename(text)


def note(text: str) -> str:
    """Önceki cevapların okuma notu ("tefsir_read_section(section=razi/2/3)" -> "read(section=razi/2/3)")."""
    return rename(text)
