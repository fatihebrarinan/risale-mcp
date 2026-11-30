"""S15.2: konu taramasının öbür kütüphanelere genişlemesi ve kavram eki.

Konu taramasının Risale dosyası (`dosya.py`) aynen kalır. Okuyucunun açtığı öbür kütüphaneler varsa (genel sayfa,
"Risale-i Nur'dan" seçili değilken) dosyaya her biri için kısa bir bölüm eklenir. Kullanıcının kararları (2026-11-30,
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
"""

import asyncio
import json
import re

from risale_mcp.hadis_dosyasi import BOOK_ORDER, _call, _short

WORD_SEARCH = 40            # kütüphane başına kelime aramasında istenen
MEANING_SEARCH = 20         # kütüphane başına anlamca aramada istenen
VERSES = 8                  # tefsirden dosyaya giren en çok âyet
REPORTS = 8                 # hadisten dosyaya giren en çok rivayet
MEANING_REPORTS = 3         # bunlardan anlamca yakınlara ayrılan
SECTIONS = 6                # klasikten dosyaya giren en çok bölüm
TEXT = 200
WORD_PAGES = 2              # tefsirde kelime aramasının sayfası (50'şer): âyete toplamak için örnek büyük olmalı
SPAN = 5                    # bundan uzun birim aralığı âyetlere açılmaz
_UNIT = re.compile(r"^([a-z]+)/(\d+)/([\d-]+)")      # tefsir birimi: eser/sûre/âyet(ler)


def _or(words: list[str]) -> str:
    words = [w.strip() for w in words if w and w.strip()]
    return " OR ".join(dict.fromkeys(words))


def _section(sentence_id: str) -> str:
    return sentence_id.rsplit("/c", 1)[0] if re.search(r"/c\d{3}$", sentence_id) else sentence_id


async def _pages(client, query: str, pages: int) -> dict | None:
    """Kelime aramasının ilk `pages` sayfası (sayfa en çok 50) tek sonuçta."""
    found = await asyncio.gather(*(_call(client, "search", {"query": query, "limit": 50, "offset": 50 * i})
                                   for i in range(pages)))
    if not found[0]:
        return None
    return {"total": found[0].get("total"), "by_work": found[0].get("by_work"),
            "results": [r for f in found if f for r in f.get("results", [])]}


def _verses(sura: str, ayahs: str) -> list[str]:
    """Birimin âyetleri: kısa aralık tek tek açılır ("7:28-30" → 7:28, 7:29, 7:30; aynı âyette buluşsunlar), uzun
    aralık (bütün bir bölüm) yalnız başıyla."""
    a, _, b = ayahs.partition("-")
    first, last = int(a), int(b or a)
    if last - first + 1 > SPAN:
        return [f"{sura}:{first}"]
    return [f"{sura}:{n}" for n in range(first, last + 1)]


async def tefsir_part(client, arabic: list[str], query: str, phrase: str = "") -> dict:
    """Âyetler: kelimelerin ve (varsa) Arapça ifadenin geçtiği birimler âyete toplanır; aynı âyette konuyu işleyen
    müfessir sayısı sırayı verir. Ölçüm (S15.2, "ihlas"): kelimelerle 3:179, 12:24 öne çıkıyordu; Kur'ân'ın lafzıyla
    ("مخلصين له الدين") 98:5, 7:29, 40:14, ikisi birlikte en iyisi."""
    words, said, meaning = await asyncio.gather(
        _pages(client, _or(arabic), WORD_PAGES) if arabic else asyncio.sleep(0, None),
        _pages(client, phrase, WORD_PAGES) if phrase else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": MEANING_SEARCH}))
    verses: dict[str, dict] = {}

    def add(row: dict, why: str) -> None:
        m = _UNIT.match(row.get("id", ""))
        if not m:
            return
        work, sura, ayahs = m.groups()
        for key in _verses(sura, ayahs):
            verse = verses.setdefault(key, {"verse": key, "works": {}, "why": set()})
            verse["why"].add(why)
            verse["works"].setdefault(work, {"unit": f"{work}/{sura}/{ayahs}", "author": row.get("author"),
                                             "sentence": row["id"]})
    for data, why in ((words, "words"), (said, "phrase"), (meaning, "meaning")):
        for row in (data or {}).get("results", []):
            add(row, why)
    ranked = sorted(verses.values(), key=lambda v: (-len(v["works"]), -len(v["why"])))
    out = {"verses": [{"verse": v["verse"], "why": sorted(v["why"]), "works": len(v["works"]),
                       "units": [{"id": "tefsir:" + w["unit"], "author": w["author"],
                                  "closest": "tefsir:" + w["sentence"]} for w in list(v["works"].values())[:4]]}
                      for v in ranked[:VERSES]]}
    if words:
        out["word_total"], out["by_work"] = words.get("total"), words.get("by_work")
    out["_all"] = [{"ids": ["tefsir:" + w["unit"] for w in v["works"].values()],
                    "ref": f"{_sura_name(v['verse'])} ({len(v['works'])} tefsir)"} for v in ranked]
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
    words, meaning = await asyncio.gather(
        _call(client, "search_hadith", {"query": _or(arabic), "limit": WORD_SEARCH}) if arabic
        else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": REPORTS}))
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
    if words:
        out["word_total"] = words.get("total")
    out["_all"] = [{"id": r["id"], "ref": r["cite_as"]} for r in reports]
    return out


async def klasik_part(client, arabic: list[str], query: str) -> dict:
    words, meaning = await asyncio.gather(
        _call(client, "search", {"query": _or(arabic), "limit": WORD_SEARCH}) if arabic else asyncio.sleep(0, None),
        _call(client, "semantic_search", {"query": query, "limit": MEANING_SEARCH}))
    sections: dict[str, dict] = {}
    for data, why in ((words, "words"), (meaning, "meaning")):
        for row in (data or {}).get("results", []):
            if (row.get("id") or "").startswith(("tarifat/", "mufredat/")):      # sözlükler kavram ekinde
                continue
            key = _section(row["id"])
            entry = sections.setdefault(key, {"id": "klasik:" + key, "ref": row.get("cite_as", "").rsplit(" › ", 1)[0],
                                              "author": row.get("author"), "hits": 0, "why": set(),
                                              "closest": "klasik:" + row["id"]})
            entry["hits"] += 1
            entry["why"].add(why)
    ranked = sorted(sections.values(), key=lambda s: (-len(s["why"]), -s["hits"]))
    out = {"sections": [{**s, "why": sorted(s["why"])} for s in ranked[:SECTIONS]]}
    if words:
        out["word_total"], out["by_work"] = words.get("total"), words.get("by_work")
    out["_all"] = [{"id": s["id"], "ref": _short_ref(s["ref"])} for s in ranked]
    return out


async def concept_part(library, libraries, chosen: tuple[str, ...], terms: list[str], arabic: list[str]) -> dict:
    """Kavram eki: lügat (Risale veritabanında), et-Ta'rîfât ve el-Müfredât (klasik açıksa)."""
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
            _call(client, "search", {"query": _or(arabic), "work": "tarifat", "limit": 4}),
            _call(client, "search", {"query": _or(arabic), "work": "mufredat", "limit": 3}))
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
                          arabic_query: str) -> dict:
    """Açık her kütüphane için dosya bölümü; `_page` (modele gitmez) sondaki liste için bütün adaylar."""
    open_ = [k for k in chosen if k in PARTS and k in libraries.available()]
    if not open_:
        return {}
    phrase = (arabic_query or "").strip()
    query = phrase or topic
    found = await asyncio.gather(*((tefsir_part(libraries.clients[k], arabic, query, phrase) if k == "tefsir" else
                                    PARTS[k](libraries.clients[k], arabic, query)) for k in open_),
                                 return_exceptions=True)
    out, page, counts = {}, {}, {}
    for k, part in zip(open_, found):
        if isinstance(part, Exception):
            out[k] = {"error": "not reachable now"}
            continue
        page[k] = part.pop("_all", [])
        if part.get("word_total") is not None:          # sondaki "bütün yerler" ekine yalnız sayı (yer listesi değil)
            counts[k] = {"words": list(dict.fromkeys(arabic)), "total": part["word_total"],
                         "by_work": part.get("by_work") or {}}
        out[k] = part
    if counts:
        page[COUNTS] = counts
    out["note"] = NOTE
    out["_page"] = page
    return out


COUNTS = "_counts"           # sayfa verisinde öbür kütüphanelerin kelime sayıları (kütüphane adıyla karışmasın)
COUNT_TITLES = {"tefsir": ("Tefsirlerde", "cümle"), "hadis": ("Hadis kitaplarında", "rivayet"),
                "klasik": ("Klasik eserlerde", "cümle")}
COUNT_WORKS = 5             # sayı satırında adıyla anılan en çok eser


def number(n: int) -> str:
    """Türkçe binlik ayırıcıyla: 2340 -> "2.340"."""
    return f"{n:,}".replace(",", ".")


def _work_label(kutuphane: str, slug: str) -> str:
    """Tefsirde müfessirin adı (eserler müfessiriyle bilinir), klasikte eserin adı (Gazâlî'nin iki eseri var)."""
    from risale_mcp import catalog
    try:
        work = catalog.get_work(slug)
    except Exception:
        return slug
    return (work.author if kutuphane == "tefsir" else work.title) or slug


def count_lines(page: dict | None) -> tuple[list[str], list[str]]:
    """S15.4: taramanın "bütün yerler" ekinde öbür kütüphanelerin kelime sayıları: (başlığa girecek kısa sayılar,
    gövde satırları). Yer listesi verilmez: tefsirde bir kelime binlerce cümlede geçer ve sayfaya yalnız ilk
    isabetler gelir; sayılar kelime aramasının toplamıdır (`total`, `by_work`). Kelimeler Risale'ninkiyle aynı
    değildir (modelin Arapça kelimeleri), bu yüzden ayrı satırda kendi kelimeleriyle durur."""
    counts = (page or {}).get(COUNTS) or {}
    short, lines = [], []
    for k in ("tefsir", "hadis", "klasik"):
        c = counts.get(k)
        if not c or not c.get("total"):
            continue
        title, unit = COUNT_TITLES[k]
        short.append(f"{title.lower()} {number(c['total'])} {unit}")
        works = sorted((c.get("by_work") or {}).items(), key=lambda kv: -kv[1])
        detail = ", ".join(f"{_work_label(k, w)} {number(n)}" for w, n in works[:COUNT_WORKS])
        if len(works) > COUNT_WORKS:
            detail += " …"
        lines.append(f"- {title}: {number(c['total'])} {unit}" + (f" ({detail})" if detail else ""))
    if lines and (words := next((c["words"] for c in counts.values() if c.get("words")), None)):
        lines.insert(0, f"**Öbür kütüphanelerde**, Arapça kelimelerle ({'، '.join(words)}). Burada yalnız sayı "
                        "verilir, yer listesi verilmez:")
    return short, lines


def other_library_lines(page: dict | None, mentioned) -> list[str]:
    """Sondaki "öbür yerler" listesine öbür kütüphanelerin okunmayan adayları (kütüphane başına bir satır)."""
    titles = {"tefsir": "Tefsirlerde", "hadis": "Hadis kitaplarında", "klasik": "Klasik eserlerde"}
    lines = []
    for k in ("tefsir", "hadis", "klasik"):
        rows = [r for r in (page or {}).get(k, [])          # tefsirde âyet: birimlerinden biri anıldıysa anılmış
                if not any(mentioned(i) for i in r.get("ids") or [r.get("id")])]
        if rows:
            lines.append(f"- **{titles[k]}:** " + " · ".join(r["ref"] or r["id"] for r in rows[:10]) +
                         (" …" if len(rows) > 10 else ""))
    return lines


def dumps(data) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
