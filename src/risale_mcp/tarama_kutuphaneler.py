"""S15.2: konu taramasının öbür kütüphanelere genişlemesi ve kavram eki.

Konu taramasının Risale dosyası (`dosya.py`) aynen kalır. Okuyucunun açtığı öbür kütüphaneler varsa (genel sayfa,
"Yalnız Risale-i Nur" seçili değilken) dosyaya her biri için kısa bir bölüm eklenir. Kullanıcının kararları (2026-11-30,
`PLANLAR.md` S15; `docs/s14-acilis-plani.md` 2.10):

- **Arapça kelimeyle:** öbür kütüphanelerin metni Arapçadır. Türkçe sorguyla anlamca arama orada zayıftır (hadiste
  "ihlas" ilgisiz rivayetler getirdi), Arapça kelimeyle arama güçlüdür. Model konunun Arapça kelimelerini
  (`arabic`) ve kısa bir Arapça ifadesini (`arabic_query`) verir; ikisi yoksa anlamca arama konunun kendisiyle yapılır.
- **Tefsirde âyet:** tefsir isabetleri âyet birimlerine düşer; aynı âyette birçok müfessir konuyu işliyorsa o âyet
  konunun âyetlerinden biridir (mekanik, hüküm değil). Dosya âyetleri müfessir sayısıyla verir: cevabın Kur'ân kısmı
  bunlardır (K2: önce Kur'ân ve Sünnet).
- **Hadiste rivayet:** kelimeyle bulunanlar kitap sırasıyla (`hadis_dosyasi.BOOK_ORDER`), sonra anlamca yakınlar.
- **Klasik eserlerde bölüm:** isabetler bölüme toplanır.
- **Kavram eki** (kavram ve terim ayrı mod değildir): konu bir terimse (`concept`) risaleoku.com lügatının maddesi
  (nâşirin, müellifin değil), et-Ta'rîfât'ın tarifi ve el-Müfredât'ın kök maddesi. Risale'nin kendi tarifi taramanın
  adaylarından gelir: "… demektir" cümlesini mekanik bulmak tutmadı ("Demek" çoğu yerde "öyleyse"; "takva" ve
  "sabır" için hiç sonuç yok).

Sayılar kelime aramasının toplamıdır (`total`, `by_work`), sayım değildir: aynı kelime konudan başka yerde de geçer.

**A5.2 (2026-11-30): bütün veriden.** Kelime isabetleri sunucuların iç aracıyla (`count_places`, yalnız iç erişim)
tek istekte sayılır: tefsirde âyete toplanmış, klasikte bölüm bölüm, hadiste rivayetler kitap sırasıyla. Önceden
örneklemdi (tefsirde ilk 100, öbürlerinde ilk 40 isabet). Modele giden dosya aynı biçimdedir; sayfanın listesi
(`_all`, modele gitmez) en çok `PAGE_ROWS` satır ve toplamlarıyla cevabın sonundaki "Konunun geçtiği yerler"
ekine girer (`sohbet.places_block`).
"""

import asyncio
import json
import re

from risale_mcp.hadis_dosyasi import BOOK_ORDER, _call, _short

WORD_SEARCH = 40            # hadiste modele giden rivayetler için kelime araması
MEANING_SEARCH = 20         # kütüphane başına anlamca aramada istenen
VERSES = 8                  # tefsirden dosyaya giren en çok âyet
REPORTS = 8                 # hadisten dosyaya giren en çok rivayet
MEANING_REPORTS = 3         # bunlardan anlamca yakınlara ayrılan
SECTIONS = 6                # klasikten dosyaya giren en çok bölüm
TEXT = 200
SPAN = 5                    # bundan uzun birim aralığı âyetlere açılmaz (sunucudaki `library.VERSE_SPAN` ile aynı)
PAGE_ROWS = 300             # sayfanın listesinde kütüphane başına en çok satır
DICTIONARIES = ("tarifat/", "mufredat/")     # klasikteki sözlükler kavram ekinde
_UNIT = re.compile(r"^([a-z]+)/(\d+)/([\d-]+)")      # tefsir birimi: eser/sûre/âyet(ler)


def _or(words: list[str]) -> str:
    words = [w.strip() for w in words if w and w.strip()]
    return " OR ".join(dict.fromkeys(words))


def _clean(words: list[str]) -> list[str]:
    return list(dict.fromkeys(w.strip() for w in words if w and w.strip()))


def _section(sentence_id: str) -> str:
    return sentence_id.rsplit("/", 1)[0] if re.search(r"/[cp]\d{3,}$", sentence_id) else sentence_id


def _verses(sura: str, ayahs: str) -> list[str]:
    """Birimin âyetleri: kısa aralık tek tek açılır ("7:28-30" → 7:28, 7:29, 7:30; aynı âyette buluşsunlar), uzun
    aralık (bütün bir bölüm) yalnız başıyla."""
    a, _, b = ayahs.partition("-")
    first, last = int(a), int(b or a)
    if last - first + 1 > SPAN:
        return [f"{sura}:{first}"]
    return [f"{sura}:{n}" for n in range(first, last + 1)]


def _author(slug: str) -> str | None:
    from risale_mcp import catalog
    try:
        return catalog.get_work(slug).author or None
    except Exception:
        return None


async def tefsir_part(client, arabic: list[str], query: str, phrase: str = "") -> dict:
    """Âyetler: kelimelerin ve (varsa) Arapça ifadenin geçtiği birimler âyete toplanır; aynı âyette konuyu işleyen
    müfessir sayısı sırayı verir. Ölçüm (S15.2, "ihlas"): kelimelerle 3:179, 12:24 öne çıkıyordu; Kur'ân'ın lafzıyla
    ("مخلصين له الدين") 98:5, 7:29, 40:14, ikisi birlikte en iyisi. A5.2: kelimeler ve ifade bütün veriden sayılır
    (sunucuda âyete toplanmış), anlamca arama ilk `MEANING_SEARCH`."""
    words_query = _or(arabic)
    words, said, meaning = await asyncio.gather(
        _call(client, "count_places", {"query": words_query, "by": "verse"}) if arabic else asyncio.sleep(0, None),
        _call(client, "count_places", {"query": phrase, "by": "verse"}) if phrase else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": MEANING_SEARCH}))
    verses: dict[str, dict] = {}

    def verse(key: str) -> dict:
        return verses.setdefault(key, {"verse": key, "units": {}, "why": set(), "sentences": 0, "closest": None})
    for data, why in ((words, "words"), (said, "phrase")):
        for place in (data or {}).get("places", []):
            v = verse(place["verse"])
            v["why"].add(why)
            v["sentences"] = max(v["sentences"], place.get("sentences") or 0)
            for unit in place.get("units") or []:
                v["units"].setdefault(unit.split("/")[0], unit)
    for row in (meaning or {}).get("results", []):
        m = _UNIT.match(row.get("id", ""))
        if not m:
            continue
        work, sura, ayahs = m.groups()
        for key in _verses(sura, ayahs):
            v = verse(key)
            v["why"].add("meaning")
            v["units"].setdefault(work, f"{work}/{sura}/{ayahs}")
            v["closest"] = v["closest"] or row["id"]
    ranked = sorted(verses.values(), key=lambda v: (-len(v["units"]), -len(v["why"]), -v["sentences"]))
    out = {"verses": [{"verse": v["verse"], "why": sorted(v["why"]), "works": len(v["units"]),
                       "units": [{"id": "tefsir:" + u, "author": _author(w)} for w, u in list(v["units"].items())[:4]],
                       **({"closest": "tefsir:" + v["closest"]} if v["closest"] else {})}
                      for v in ranked[:VERSES]]}
    if words:
        out["word_total"], out["by_work"] = words.get("total"), words.get("by_work")
    out["_all"] = {"query": words_query, "words": _clean(arabic), "total": (words or {}).get("total"),
                   "by_work": (words or {}).get("by_work") or {},
                   "places_total": max(len(verses), (words or {}).get("places_total") or 0),
                   "rows": [{"verse": v["verse"], "ref": _sura_name(v["verse"]), "works": len(v["units"]),
                             "sentences": v["sentences"], "why": sorted(v["why"]),
                             "units": list(v["units"].values())} for v in ranked[:PAGE_ROWS]]}   # öneksiz (boyut)
    return out


def _sura_name(verse: str) -> str:
    from risale_mcp.quran import SURA_NAMES
    sura = int(verse.split(":")[0])
    return f"{SURA_NAMES[sura - 1]} {verse}" if 1 <= sura <= len(SURA_NAMES) else verse


def _short_ref(ref: str) -> str:
    """Klasik bölümün atfı kısaltılır: eser adı ve son başlık (İhyâ'nın yolları uzun Arapça başlıklardır)."""
    parts = [p for p in (ref or "").split(" › ") if p]
    return " › ".join([parts[0], parts[-1]]) if len(parts) > 2 else (ref or "")


async def hadis_part(client, arabic: list[str], query: str) -> dict:
    """Modele: kelimeyle beş, anlamca üç rivayet (metinleriyle). Sayfaya: bunlar önce, sonra kelimelerin geçtiği
    bütün rivayetler kitap sırasıyla (`count_places`)."""
    words_query = _or(arabic)
    words, meaning, counted = await asyncio.gather(
        _call(client, "search_hadith", {"query": words_query, "limit": WORD_SEARCH}) if arabic
        else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": REPORTS}),
        _call(client, "count_places", {"query": words_query}) if arabic else asyncio.sleep(0, None))
    rank = {b: i for i, b in enumerate(BOOK_ORDER)}
    rows, per_book = [], {}
    for row in sorted((words or {}).get("results", []), key=lambda r: rank.get(r.get("book"), len(BOOK_ORDER))):
        if per_book.get(row.get("book"), 0) < 2:
            per_book[row.get("book")] = per_book.get(row.get("book"), 0) + 1
            rows.append((row, "words"))
    rows = rows[:REPORTS - MEANING_REPORTS] + [(row, "meaning") for row in (meaning or {}).get("results", [])] + \
        rows[REPORTS - MEANING_REPORTS:]          # anlamca yakınlar da yer bulsun ("خلص" kaçmak anlamında da geçer)
    seen, reports = set(), []
    for row, why in rows:
        if row["id"] in seen:
            continue
        seen.add(row["id"])
        reports.append({"id": "hadis:" + row["id"], "cite_as": row.get("cite_as"), "why": why,
                        "text": _short(row.get("text"), TEXT), **({"book_note": row["book_note"]}
                                                                    if row.get("book_note") else {})})
    out = {"reports": reports[:REPORTS]}
    total = (counted or {}).get("total", (words or {}).get("total"))
    if words or counted:
        out["word_total"] = total
    # sayfanın listesi: anlamca yakınlar (kelimesi geçmeyebilir) önce, sonra kelimelerin geçtiği rivayetler kitap sırasıyla
    listed = [{"id": r["id"], "ref": r["cite_as"], "why": ["meaning"]} for r in reports if r["why"] == "meaning"]
    known = {r["id"] for r in listed}
    listed += [{"id": "hadis:" + r["id"], "ref": r["cite_as"], "why": ["words"]}
               for r in (counted or {}).get("places", []) if "hadis:" + r["id"] not in known]
    out["_all"] = {"query": words_query, "words": _clean(arabic), "total": total,
                   "by_work": (counted or {}).get("by_book") or {}, "labels": (counted or {}).get("book_titles") or {},
                   "places_total": max(len(listed), (counted or {}).get("places_total") or 0),
                   "rows": listed[:PAGE_ROWS]}
    return out


async def klasik_part(client, arabic: list[str], query: str) -> dict:
    """Bölümler: kelimelerin geçtiği bölümler bütün veriden (`count_places`), anlamca yakınlar; ikisinde birden
    gelen önce, sonra kelime cümlesi çok olan. Sözlükler (et-Ta'rîfât, el-Müfredât) kavram ekindedir."""
    words_query = _or(arabic)
    counted, meaning = await asyncio.gather(
        _call(client, "count_places", {"query": words_query}) if arabic else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": MEANING_SEARCH}))
    sections: dict[str, dict] = {}
    for place in (counted or {}).get("places", []):
        if place["id"].startswith(DICTIONARIES):
            continue
        sections[place["id"]] = {"id": "klasik:" + place["id"], "ref": place.get("ref") or place["id"],
                                 "hits": place.get("sentences") or 0, "why": {"words"}, "closest": None}
    for row in (meaning or {}).get("results", []):
        if (row.get("id") or "").startswith(DICTIONARIES):
            continue
        key = _section(row["id"])
        entry = sections.setdefault(key, {"id": "klasik:" + key, "ref": row.get("cite_as", "").rsplit(" › ", 1)[0],
                                          "hits": 0, "why": set(), "closest": None})
        entry["why"].add("meaning")
        entry["closest"] = entry["closest"] or "klasik:" + row["id"]
        entry.setdefault("author", row.get("author"))
    for key, entry in sections.items():
        entry["author"] = entry.get("author") or _author(key.split("/")[0])
    ranked = sorted(sections.values(), key=lambda s: (-len(s["why"]), -s["hits"]))
    out = {"sections": [{k: v for k, v in {**s, "why": sorted(s["why"])}.items() if v is not None}
                        for s in ranked[:SECTIONS]]}
    if counted:
        out["word_total"], out["by_work"] = counted.get("total"), counted.get("by_work")
    out["_all"] = {"query": words_query, "words": _clean(arabic), "total": (counted or {}).get("total"),
                   "by_work": (counted or {}).get("by_work") or {}, "places_total": len(ranked),
                   "rows": [{"id": s["id"], "ref": _short_ref(s["ref"]), "sentences": s["hits"],
                             "why": sorted(s["why"])} for s in ranked[:PAGE_ROWS]]}
    return out




async def concept_part(library, libraries, chosen: tuple[str, ...], terms: list[str], arabic: list[str],
                       closed_works: frozenset = frozenset()) -> dict:
    """Kavram eki: lügat (Risale veritabanında; Risale kapalıysa `library` None, B15.6), et-Ta'rîfât ve el-Müfredât
    (klasik açıksa ve grupları kapalı değilse, B15.7)."""
    out: dict = {}
    words = [t.rstrip("*").strip() for t in terms if t and t.rstrip("*").strip()][:4]
    if words and hasattr(library, "lookup_words"):
        try:
            found = await asyncio.to_thread(library.lookup_words, words)
            entries = [{"word": e["word"], "meaning": e["meaning"]} for r in found.get("results", [])
                       for e in r.get("entries", [])[:1]]
            if entries:
                out["dictionary"] = {"by": found.get("dictionary"), "entries": entries,
                                     "note": "The publisher's dictionary, not the author's words: name it, never "
                                             "quote it as the text."}
        except Exception:
            pass
    if "klasik" in chosen and arabic and "klasik" in libraries.available():
        client = libraries.clients["klasik"]
        tarifat, mufredat = await asyncio.gather(
            _call(client, "search", {"query": _or(arabic), "work": "tarifat", "limit": 4})
            if "tarifat" not in closed_works else asyncio.sleep(0, None),
            _call(client, "search", {"query": _or(arabic), "work": "mufredat", "limit": 3})
            if "mufredat" not in closed_works else asyncio.sleep(0, None))
        if rows := (tarifat or {}).get("results"):
            out["tarifat"] = [{"id": "klasik:" + r["id"], "text": _short(r.get("text"), TEXT)} for r in rows]
        sections = (mufredat or {}).get("matching_sections") or []
        if sections or (mufredat or {}).get("results"):
            out["mufredat"] = ([{"id": "klasik:" + s["id"], "ref": s.get("ref")} for s in sections[:2]] or
                               [{"id": "klasik:" + r["id"], "text": _short(r.get("text"), TEXT)}
                                for r in mufredat["results"][:2]])
    return out


PARTS = {"tefsir": tefsir_part, "hadis": hadis_part, "klasik": klasik_part}
NOTE = ("Other libraries, in Arabic: candidates, not evidence; read what you use with that library's tools "
        "(tefsir_read_section, hadis_get_hadith, klasik_get_passage) and mark it with its library's name. word_total "
        "counts sentences or reports with the words, not treatments. tefsir.verses are verses where several "
        "exegetes' units carry the topic: the Qur'an part of the answer, a common address, not a relation.")


async def other_libraries(libraries, chosen: tuple[str, ...], topic: str, arabic: list[str],
                          arabic_query: str, closed_works: frozenset = frozenset()) -> dict:
    """Açık her kütüphane için dosya bölümü; `_page` (modele gitmez) sondaki liste için: kütüphane başına sorgu,
    kelimeler, toplamlar ve satırlar. `closed_works` (B15.7): kapalı klasik grupların eserleri süzülür."""
    open_ = [k for k in chosen if k in PARTS and k in libraries.available()]
    if not open_:
        return {}
    phrase = (arabic_query or "").strip()
    query = phrase or topic
    found = await asyncio.gather(*((tefsir_part(libraries.clients[k], arabic, query, phrase) if k == "tefsir" else
                                    PARTS[k](libraries.clients[k], arabic, query)) for k in open_),
                                 return_exceptions=True)
    out, page = {}, {}
    for k, part in zip(open_, found):
        if isinstance(part, Exception):
            out[k] = {"error": "not reachable now"}
            continue
        if k == "klasik" and closed_works:
            from risale_mcp.kutuphaneler import trim
            part = json.loads(trim(json.dumps(part, ensure_ascii=False), True, closed_works))
        page[k] = part.pop("_all", None) or {}
        out[k] = part
    out["note"] = NOTE
    out["_page"] = page
    return out


TITLES = {"tefsir": "Tefsirlerde", "hadis": "Hadis kitaplarında", "klasik": "Klasik eserlerde"}
UNITS = {"tefsir": "cümle", "hadis": "rivayet", "klasik": "cümle"}
TITLES_EN = {"tefsir": "In the tafsirs", "hadis": "In the hadith collections", "klasik": "In the classical works"}
UNITS_EN = {"tefsir": "sentences", "hadis": "reports", "klasik": "sentences"}


def title_of(k: str) -> str:
    """Okuyucuya giden başlık, sayfanın dilinde (S13.20)."""
    from risale_mcp.dil import L
    return L(TITLES[k], TITLES_EN[k])


def unit_of(k: str) -> str:
    from risale_mcp.dil import L
    return L(UNITS[k], UNITS_EN[k])
COUNT_WORKS = 5             # sayı satırında adıyla anılan en çok eser


def number(n: int) -> str:
    """Türkçe binlik ayırıcıyla: 2340 -> "2.340"."""
    from risale_mcp.dil import en
    return f"{n:,}" if en() else f"{n:,}".replace(",", ".")


def work_label(kutuphane: str, slug: str, labels: dict | None = None) -> str:
    """Tefsirde müfessirin adı (eserler müfessiriyle bilinir), klasikte eserin adı (Gazâlî'nin iki eseri var), hadiste
    kitabın adı (hadis sunucusunun verdiği `labels`)."""
    if labels and slug in labels:
        return labels[slug]
    from risale_mcp import catalog
    try:
        work = catalog.get_work(slug)
    except Exception:
        return slug
    return (work.author if kutuphane == "tefsir" else work.title) or slug


def by_work_line(kutuphane: str, by_work: dict, labels: dict | None = None) -> str:
    """"Fahreddîn er-Râzî 301, Şihâbüddîn el-Âlûsî 299 …" (çok olan önce, en çok `COUNT_WORKS`)."""
    works = sorted((by_work or {}).items(), key=lambda kv: -kv[1])
    line = ", ".join(f"{work_label(kutuphane, w, labels)} {number(n)}" for w, n in works[:COUNT_WORKS])
    return line + (" …" if len(works) > COUNT_WORKS else "")


def other_library_lines(page: dict | None, mentioned) -> list[str]:
    """Modelin geçmişine giden kısa liste ("öbür yerler"): öbür kütüphanelerin okunmayan adayları, kütüphane başına
    bir satır (tefsirde âyet: birimlerinden biri anıldıysa anılmış)."""
    lines = []
    for k in ("tefsir", "hadis", "klasik"):
        rows = [r for r in ((page or {}).get(k) or {}).get("rows", [])
                if not any(mentioned(i) for i in r.get("units") or [r.get("id")])]
        if rows:
            refs = [f"{r['ref']} ({r['works']} tefsir)" if k == "tefsir" else r["ref"] or r.get("id") for r in rows]
            lines.append(f"- **{title_of(k)}:** " + " · ".join(refs[:10]) + (" …" if len(rows) > 10 else ""))
    return lines


def dumps(data) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
