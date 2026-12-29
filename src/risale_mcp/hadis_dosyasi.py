"""S15.1: sohbetin hadis dosyası (`hadith_file`, S34'ten beri her soruda modelin elinde). Âyet çalışmasının (`ayet_dosyasi.py`) kalıbı:
dosyayı sunucu mekanik olarak kurar, model okuyacağını seçer, cevapta anılmayanları sunucu ekler.

Kullanıcının kararları (2026-11-30, `PLANLAR.md` S15):

- **Asıl kaynak hadis kütüphanesidir.** Dosya önce rivayetleri verir: sözün kelimeleriyle bulunanlar (kelime araması),
  okuyucunun verdiği künyenin bölgesindekiler ve anlamca yakın olanlar; her biri neden geldiğiyle, kitabıyla,
  âlimlerin katmanlarıyla (Zehebî, Şuayb el-Arnaût, muhakkik: kitabın verdiği hâliyle) ve kitap uyarısıyla (Keşfü'l-Hafâ).
- **Risale yalnız o hadisi anıyorsa girer:** kelimeyle ya da künyeyle bulunan rivayete kayıtlı bağı olan yerler
  (`in_risale`; anlamca yakın rivayetin bağı başka bir hadisin olabilir, alınmaz) ve Risale'de bu Arapçanın
  hadis parçası olarak geçtiği yerler (`find_hadith`, dayanağıyla). İkisi de yoksa dosyada Risale bölümü yoktur ve
  talimat cevapta Risale'yi anmayı yasaklar; hafif talimatta (D17.2) dosya Risale'yi hiç anmaz.
- **Hüküm verilmez:** dosya derece uydurmaz, yalnız kaynağın katmanını taşır. Kelimeyle bulunamamak hadis değildir
  demek değildir.

Model sözü okuyucunun yazdığı gibi verir; Arapçasını biliyorsa `arabic` olarak da verir (yalnız arama anahtarıdır,
bulunmadıkça bulgu sayılmaz). Dosya modele kısa gider: rivayetin metni kısaltılır, okunacak olan `hadis_get_hadith`
ile okunur.
"""

import asyncio
import json
import re

from risale_mcp import osmanlica

WORD_HITS = 10              # kelime aramasından dosyaya giren en çok rivayet
WORD_SEARCH = 30            # kelime aramasında istenen (kitap sırasıyla dizilip `WORD_HITS`'e kesilir)
# Kelimeyle bulunanlar kitapların kütüphanedeki sırasıyla (`lib_books.ord`: Kütüb-i Sitte önde, derlemeler ve
# Keşfü'l-Hafâ sonda): kelime araması kısa metni öne çıkarıyor, "Ameller niyetlere göredir"de Keşfü'l-Hafâ'nın tek
# satırlık kayıtları Müslim, Tirmizî ve Nesâî'nin önüne geçiyordu (S15.1 ölçümü, G5).
BOOK_ORDER = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik", "musned", "darimi", "semail",
              "mucem-sagir", "mustedrek", "delail", "sifa", "ihsan", "mecma", "kenz", "feyz", "kesfulhafa")
MEANING_HITS = 6            # anlamca aramadan en çok rivayet
CITATION_HITS = 6           # künyenin bölgesinden en çok rivayet
DETAILED = 10               # katmanları ve Risale bağları okunan rivayet (get_hadith)
TEXT_CHARS = 320            # dosyadaki rivayet metninin en çok karakteri
RISALE_PLACES = 8           # Risale'de en çok yer
_ARABIC = re.compile(r"[؀-ۿ]")
_ARABIC_RUN = re.compile(r"[؀-ۿ][؀-ۿ\s]*[؀-ۿ]")


def arabic_of(saying: str, arabic: str = "") -> str:
    """Aramanın Arapçası: modelin verdiği, yoksa okuyucunun sözündeki en uzun Arapça kısım."""
    if arabic and _ARABIC.search(arabic):
        return arabic.strip()
    runs = _ARABIC_RUN.findall(saying or "")
    return max(runs, key=len).strip() if runs else ""


def _short(text: str, n: int = TEXT_CHARS) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[:n].rstrip() + "…"


async def _call(client, name: str, args: dict) -> dict | None:
    try:
        text, error = await client.call(name, args)
    except Exception:
        import logging
        logging.exception("sohbet: hadis dosyası %s", name)
        return None
    if error:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _loose(words: list[str]) -> str:
    """Son kelimenin sonu yıldızlı: lafız farkı ("بالنيات" / "بالنية", Müslim ve Nesâî'nin rivayeti)."""
    last = words[-1]
    return " ".join(words[:-1] + [last[:-2] + "*"]) if len(last) >= 5 else ""


async def _word_search(client, arabic: str) -> list[dict]:
    """Önce bütün kelimeler (son kelimenin sonu serbest olanla birlikte); bulunmazsa ilk beş, sonra ilk üç kelime
    (müellif ve nâşirler sözü kısaltarak da anar)."""
    words = arabic.split()
    tries = [[arabic] + ([_loose(words)] if _loose(words) else [])] + \
        ([[" ".join(words[:5])]] if len(words) > 5 else []) + ([[" ".join(words[:3])]] if len(words) > 3 else [])
    for queries in tries:
        found = await asyncio.gather(*(_call(client, "search_hadith", {"query": q, "limit": WORD_SEARCH})
                                       for q in queries))
        rows, seen = [], set()
        for data in found:
            for row in (data or {}).get("results", []):
                if row["id"] not in seen:
                    seen.add(row["id"])
                    rows.append(row)
        if rows:
            rank = {b: i for i, b in enumerate(BOOK_ORDER)}
            rows = sorted(rows, key=lambda r: rank.get(r.get("book"), len(BOOK_ORDER)))     # sıralama kararlı
            kept, per_book = [], {}
            for row in rows:              # bir kitap dosyayı doldurmasın (İbn Mâce'nin dört tekrarı)
                if per_book.get(row.get("book"), 0) < 2:
                    per_book[row.get("book")] = per_book.get(row.get("book"), 0) + 1
                    kept.append(row)
            return kept[:WORD_HITS]
    return []


async def hadith_part(client, saying: str, arabic: str, citation: str) -> dict:
    """Hadis kütüphanesinde sözün rivayetleri, her biri neden geldiğiyle; ilk `DETAILED`'ın katmanları ve Risale
    bağlarıyla."""
    words, meaning, cited = await asyncio.gather(
        _word_search(client, arabic) if arabic else asyncio.sleep(0, []),
        _call(client, "semantic_search", {"query": (saying + " " + arabic).strip(), "limit": MEANING_HITS}),
        _call(client, "find_by_citation", {"citation": citation}) if citation else asyncio.sleep(0, None))
    found: dict[str, dict] = {}

    def add(row: dict, why: str) -> None:
        entry = found.setdefault(row["id"], {"id": row["id"], "cite_as": row.get("cite_as"), "why": [],
                                             "text": _short(row.get("text"))})
        if row.get("book_note"):
            entry["book_note"] = row["book_note"]
        if why not in entry["why"]:
            entry["why"].append(why)
    for row in words:
        add(row, "words")
    citations = []
    for c in (cited or {}).get("citations", []):
        citations.append({"citation": c.get("citation"), "found": c.get("found"), **({"note": c["note"]}
                                                                                  if c.get("note") else {})})
        for row in (c.get("reports") or [])[:CITATION_HITS]:
            add(row, "citation")
    for row in (meaning or {}).get("results", []):
        add(row, f"meaning {row.get('similarity')}" if row.get("similarity") is not None else "meaning")
    reports = list(found.values())
    details = await asyncio.gather(*(_call(client, "get_hadith", {"id": r["id"]}) for r in reports[:DETAILED]))
    for report, full in zip(reports, details):
        if not full:
            continue
        if full.get("matn"):
            report["text"] = _short(full["matn"])
        if full.get("layers"):
            report["layers"] = [{"by": x.get("by"), "text": _short(x.get("text"), 200)} for x in full["layers"]]
        if full.get("in_risale"):
            report["in_risale"] = [{"id": p["id"], "cite_as": p.get("cite_as"),
                                    **({"relation": p["relation"]} if p.get("relation") else {})}
                                   for p in full["in_risale"]]
    out = {"reports": reports, "by_words": bool(words)}
    if citations:
        out["citations"] = citations
    if not reports:
        out["note"] = "No report was found in these books by these words or by meaning."
    elif not words:
        out["note"] = ("No report has these words" if arabic else "No Arabic wording was given, so no word search "
                       "was made") + ": the reports listed came by meaning or citation and may not be this saying."
    return out


# K21.1 (a) (B19, kullanıcının kararı 2026-12-07): Feyzü'l-Kadîr ve Keşfü'l-Hafâ'nın bir maddesi birçok sözü anar;
# maddeye bağlı Risale yeri başka bir sözün yeri olabilir (DM109: "الدنيا مزرعة الآخرة" maddesine "حب الدنيا رأس كل
# خطيئة" yeri bağlıydı). Bu kitaplarda yer, hadis parçası aranan Arapçanın kelimelerinin en az `ENTRY_SHARE`'ini
# taşıyorsa alınır. Maddenin şerhinde anılan söz (`relation: mentioned`, K9.1 C) rivayet bağı değildir, hiç alınmaz.
ENTRY_BOOKS = ("feyz/", "kesfulhafa/")
ENTRY_SHARE = 0.5


def _place_words(library, sentence_id: str) -> set[str]:
    """Cümlenin hadis parçalarının kelimeleri (iskelet)."""
    from risale_mcp.hadis import words
    rows = library.conn.execute(
        "SELECT substr(p.text, a.span_start + 1, a.span_end - a.span_start) FROM arabic a"
        " JOIN paragraphs p ON p.id = a.paragraph_id WHERE a.sentence_id = ? AND a.hadith_key IS NOT NULL",
        (sentence_id,)).fetchall()
    return {w for (text,) in rows for w in words(text or "")}


def _same_saying(library, arabic: str, sentence_id: str) -> bool:
    from risale_mcp.hadis import words
    wanted = set(words(arabic))
    return not wanted or len(wanted & _place_words(library, sentence_id)) >= ENTRY_SHARE * len(wanted)


def risale_part(library, arabic: str, reports: list[dict]) -> dict:
    """Risale yalnız o hadisi anıyorsa: rivayete kayıtlı bağı olan yerler ve bu Arapçanın Risale'de hadis parçası
    olarak geçtiği yerler (dayanağıyla). Hiçbiri yoksa boş."""
    linked: dict[str, dict] = {}
    for r in reports:
        if not any(w in ("words", "citation") for w in r.get("why", [])):     # anlamca yakın: başka bir hadis olabilir
            continue
        places = [p for p in r.get("in_risale", []) if p.get("relation") != "mentioned"]
        if r["id"].startswith(ENTRY_BOOKS):
            places = [p for p in places if _same_saying(library, arabic, p["id"])]
        for p in osmanlica.split(places, key=lambda p: p["id"])[0]:   # Osmanlıca: tekrar; yalnız onlardaysa yer (Tur 17)
            linked.setdefault(p["id"], {"id": p["id"], "cite_as": p.get("cite_as"), "reports": []})["reports"].append(r["id"])
    parts = []
    if arabic:
        try:
            data = library.find_hadith(arabic, limit=RISALE_PLACES)
        except Exception:
            data = {}
        for part in data.get("parts", []):
            every = [{"id": p["id"], "ref": p["ref"]} for p in part.get("places", [])]
            places = osmanlica.split(every, key=lambda p: p["id"])[0]     # B16 Tur 17: yalnız Osmanlıcada
            if not places:
                continue
            parts.append({"hadith_support": part.get("hadith_support"), "occurrences": len(places),
                          "publisher_footnotes": [c.get("citation") for c in part.get("cited_in", [])][:5],
                          "places": places[:RISALE_PLACES], "_places": places})
    if not linked and not parts:
        return {}
    out: dict = {}
    if linked:
        out["linked"] = list(linked.values())[:RISALE_PLACES]
    if parts:
        out["quoted"] = [{k: v for k, v in part.items() if k != "_places"} for part in parts]
        out["quoted_note"] = ("publisher_footnotes are references the publishers printed in their editions, not the "
                              "author's words: never say the Risale gives them as its source.")
    out["_all"] = [{"id": p["id"], "ref": p.get("cite_as"), "why": "linked"} for p in linked.values()] + \
        [{**p, "why": "quoted"} for part in parts for p in part["_places"]]
    return out


NOTE_RISALE_NONE = ("The Risale-i Nur has no recorded tie to these reports and does not quote these Arabic words as a "
                    "hadith: write no Risale section and do not mention the Risale.")
# K21.1 (b) (B19, kullanıcının kararı 2026-12-07; S15'teki "ikisi de yoksa Risale bölümü yok" kararını değiştirir):
# okuyucu Risale'yi sorduysa yasak yerine arama: Risale sözü hadis diye işaretlemeden ya da Türkçesiyle kullanabilir.
NOTE_RISALE_ASKED = ("The Risale-i Nur does not quote these Arabic words as a marked hadith and has no recorded tie to "
                     "these reports. The reader asks about the Risale: search the saying's words in the works (search "
                     "for its Arabic and Turkish words, semantic_search for its meaning) and read what you find. Where "
                     "the Risale uses the saying without calling it a hadith, say so; where it calls it a hadith "
                     "(\"Hadîs-i Şerîfte\"), quote that; if you find nothing, say you could not find it in the works.")
NOTE = ("Reports are candidates: read the ones you use with hadis_get_hadith. layers are other scholars' notes and "
        "grades as the edition gives them (name the scholar); book_note warns about the book. Never rule on a "
        "report yourself. Not found by these words never means it is not a hadith.")


async def hadith_file(library, libraries, saying: str, arabic: str = "", citation: str = "",
                      risale: bool = True, silent_none: bool = False, about_risale: bool = False) -> dict:
    """Modele giden dosya; `_page`: cevaptan sonra eklenen liste için bütün yerler (modele gitmez). `risale` (B15.6):
    okuyucu Risale'yi kapattıysa Risale'nin kısmı yok, rivayetlerin Risale bağları da süzülür. `silent_none` (D17.2,
    kullanıcının kararı 2026-12-05; hafif talimatla): Risale'de yer yoksa dosya Risale'yi hiç anmaz (`NOTE_RISALE_NONE`
    gitmez: model onu okuyup "Risale'de bulamadım" diye aktarıyordu). `about_risale` (K21.1 b, B19): okuyucu
    Risale'yi sorduysa ve yer yoksa `NOTE_RISALE_ASKED` gider (hafif talimatta da)."""
    saying = (saying or "").strip()
    if not saying and not arabic and not citation:
        raise LookupError("Give the saying (as the reader wrote it), its Arabic wording or a citation.")
    arabic = arabic_of(saying, arabic)
    if "hadis" not in libraries.available():
        return {"error": "The Hadith Library is not available on this page; say so.", "_page": None}
    hadis = await hadith_part(libraries.clients["hadis"], saying, arabic, (citation or "").strip())
    if not risale:
        from risale_mcp.kutuphaneler import trim
        hadis = json.loads(trim(json.dumps(hadis, ensure_ascii=False), False))
    part = await asyncio.to_thread(risale_part, library, arabic, hadis["reports"]) if risale else None
    out = {"saying": saying, **({"arabic_searched": arabic} if arabic else {}), "hadith": hadis}
    if not risale:
        out["risale"] = "closed by the reader for this question"
    elif part:
        out["risale"] = {k: v for k, v in part.items() if not k.startswith("_")}
    elif about_risale:                  # K21.1 (b): okuyucu Risale'yi sordu
        out["risale"] = NOTE_RISALE_ASKED
    elif not silent_none:
        out["risale"] = NOTE_RISALE_NONE
    out["note"] = NOTE
    out["_page"] = {"reports": [{"id": r["id"], "cite_as": r.get("cite_as"), "why": r.get("why", []),
                                 **({"book_note": True} if r.get("book_note") else {})} for r in hadis["reports"]],
                    "risale": part.get("_all", []) if part else []}
    return out


WHY_REPORT = {"words": "sözün kelimeleriyle", "citation": "künyenin bölgesinde", "meaning": "anlamca yakın"}
WHY_RISALE = {"linked": "rivayete bağlı", "quoted": "hadis olarak alıntılanıyor"}
BOOK_NOTE = "dilde dolaşan sözlerin kitabı: burada bulunmak sağlam demek değildir"
PLACES_NOTE = ("Rivayetler sayfanın aramasından adaylardır, sıra okumaya yardımdır, hüküm değildir. Anlamca yakın "
               "rivayet başka bir söz olabilir. Bu konuşmada okunan yerler işaretli.")
# S13.20: İngilizce sayfada
WHY_REPORT_EN = {"words": "by the saying's words", "citation": "near the cited place", "meaning": "close in meaning"}
WHY_RISALE_EN = {"linked": "linked to the report", "quoted": "quoted as a hadith"}
BOOK_NOTE_EN = "a book of sayings current on people's tongues: being found here does not mean sound"
PLACES_NOTE_EN = ("The reports are candidates from the page's search; the order is an aid to reading, not a judgement. "
                  "A report close in meaning may be another saying. The places read in this conversation are marked.")


RISALE_NOTE = "Sıra okumaya yardımdır, hüküm değildir. Bu konuşmada okunan yerler işaretli."
RISALE_NOTE_EN = "The order is an aid to reading, not a judgement. The places read in this conversation are marked."


def looked_up(library, calls: list, covered: set[str] = frozenset()) -> list[dict]:
    """S34 (kullanıcının kararı, 2026-12-29): modelin Risale'de arattığı (`find_hadith`) sözlerin yerleri,
    `hadith_places` için (`ayet_dosyasi.looked_up`'ın eşi). Aynı söz başka lafızla arandıysa tek liste. `covered`:
    çağrılan hadis dosyasının yerleri."""
    pages, seen = [], set(covered)
    for name, args, _, error in calls:
        if name != "find_hadith" or error:
            continue
        places = risale_part(library, str((args or {}).get("text") or ""), []).get("_all", [])
        if {p["id"] for p in places} - seen:
            seen |= {p["id"] for p in places}
            pages.append({"reports": [], "risale": places})
    return pages


def hadith_places(page: dict | None, sources: list[dict], read: set[str]) -> str:
    """Cevaptan sonra, kapalı ek "Sözün geçtiği yerler" (2026-11-30, kullanıcının isteği: taramadaki gibi tıklanır,
    10'ar 10'ar): dosyadaki rivayetler, neden geldikleriyle, ve Risale'deki yerler (mekanik liste; sırası hüküm
    değildir). Okunan ve anılan yer `read` işaretiyle kalır. `read`: okunanlar (rivayetler `hadis:` önekli, Risale'ninkiler
    öneksiz)."""
    from risale_mcp import yerler
    from risale_mcp.dil import en, L
    if not isinstance(page, dict) or not page:
        return ""
    used = yerler.used_fn(sources, read)
    why_report, why_risale = (WHY_REPORT_EN, WHY_RISALE_EN) if en() else (WHY_REPORT, WHY_RISALE)
    reports = []
    for r in page.get("reports", []):
        why = []
        for w in r.get("why") or []:
            label = why_report.get(str(w).split()[0])
            if label and label not in why:
                why.append(label)
        if r.get("book_note"):
            why.append(L(BOOK_NOTE, BOOK_NOTE_EN))
        reports.append({"id": "hadis:" + r["id"], "ref": r.get("cite_as") or r["id"], "why": why,
                        "read": used("hadis:" + r["id"])})
    seen, risale = set(), []
    for p in page.get("risale", []):
        section = p["id"].rsplit("/c", 1)[0]
        if section in seen:
            continue
        seen.add(section)
        risale.append({"id": p["id"], "ref": (p.get("ref") or p["id"]).rsplit(" › ", 1)[0],
                       "why": [why_risale[p["why"]]] if p.get("why") in why_risale else [],
                       "read": used(p["id"]) or used(section)})
    lists = [{"lib": "hadis", "title": L("Hadis kitaplarında, rivayetler", "In the hadith collections, reports"),
              "kind": "report", "rows": reports},
             {"lib": "risale", "title": L("Risale-i Nur'da", "In the Risale-i Nur"), "kind": "passage", "rows": risale}]
    parts = [L(f"Hadis kitaplarında {len(reports)} rivayet", f"{len(reports)} reports in the hadith collections")] \
        if reports else []
    if risale:
        parts.append(L(f"Risale-i Nur'da {len(risale)} yer", f"{len(risale)} places in the Risale-i Nur"))
    return yerler.file_block(L("Sözün geçtiği yerler: ", "Places of the saying: ") + " · ".join(parts),
                             L(PLACES_NOTE, PLACES_NOTE_EN) if reports else L(RISALE_NOTE, RISALE_NOTE_EN), L("Sözün geçtiği yer", "A place of the saying"), lists)
