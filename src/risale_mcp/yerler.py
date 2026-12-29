"""A5.3–A5.4: konu taramasının sonundaki "Konunun geçtiği yerler" (sohbetin; modele gitmez).

Önceden iki ek vardı, ikisi de taramanın dosyasından (`dosya.py`): "Konunun geçtiği öbür yerler" (dört aramanın puanı,
ilk 65 adaydan anılmayan ve okunmayanların ilk 15'i) ve "Kelimelerin geçtiği bütün yerler" (yalnız kelimenin geçtiği
yerler, cümle sayısıyla). Kullanıcının kararları (2026-11-30): tek liste; araştırmak isteyen okuyucu buna bakar, işe
yarayan "buradan okumaya devam"dır, çıplak sayı değil.

- **Sıra** dosyanın puanıdır (adıyla, başlıkta, kelimeyle, anlamca); hüküm değildir. Her satır neden orada olduğunu
  söyler ("34 cümlede kelime", "anlamca yakın"). Bu cevapta ya da konuşmada okunan ve anılan yer listeden düşmez,
  `read` işaretiyle kalır.
- **Kütüphaneler:** açık öbür kütüphaneler önce (tefsirde âyetler, hadiste rivayetler, klasikte bölümler; bütün
  veriden, `tarama_kutuphaneler`), sonra Risale-i Nur. "Yalnız Risale-i Nur" seçiminde yalnız Risale.
- **Biçim:** cevabın markdown'ında `:::yerler` ile `:::` arasında tek satır JSON (`block`); sayfa 10'ar 10'ar gösterir.
  Modelin geçmişine giden kısa liste (`sohbet.other_places`) ayrıdır.
- **Konkordans** (`concordance`): okuyucu bir satıra dokununca o yerde kelimelerin geçtiği cümleler (en çok
  `library.CONCORDANCE`), kelimeler işaretli (`marks`); Risale'de anlamca en yakın cümleler de. Tefsirde âyetin
  kendisi ve her müfessirin cümleleri.
"""

import json
import re

from risale_mcp import normalize
from risale_mcp.dil import L, en
from risale_mcp.search import _PROCLITICS, has_arabic

LIBRARY_ORDER = ("tefsir", "hadis", "klasik")
WHY_RISALE = {"named": "adıyla", "heading": "başlıkta", "meaning": "anlamca yakın"}
WHY_RISALE_EN = {"named": "by name", "heading": "in a heading", "meaning": "close in meaning"}
NOTE = ("Sıra okumaya yardımdır, hüküm değildir. Kelime sayıları kelimeye göredir, aynı harflerle yazılan başka "
        "kelimeler de girmiş olabilir. Bu konuşmada okunan yerler işaretli.")
NOTE_EN = ("The order is an aid to reading, not a judgement. Word counts go by the word: other words spelled with the "
           "same letters may be included. The places read in this conversation are marked.")
PLACE_WORD = {"tefsir": "âyet", "hadis": "rivayet", "klasik": "bölüm"}
PLACE_WORD_EN = {"tefsir": "verses", "hadis": "reports", "klasik": "sections"}
# S13.20: İngilizce sayfada listelerin başlıkları
LIST_TITLES = {"tefsir": ("Tefsirlerde, âyetler", "In the tafsirs, verses"),
               "hadis": ("Hadis kitaplarında, rivayetler", "In the hadith collections, reports"),
               "klasik": ("Klasik eserlerde, bölümler", "In the classical works, sections")}
_TOKEN = re.compile(r"\w+")


def _number(n: int) -> str:
    return f"{n:,}" if en() else f"{n:,}".replace(",", ".")


def _why_words(n: int) -> str:
    return L(f"{_number(n)} cümlede kelime", f"words in {_number(n)} sentences")


def risale_list(page: dict, count: dict | None, terms: list[str], read) -> dict | None:
    """Taramanın dosyasından (`listing`) Risale'nin listesi."""
    rows = []
    for c in page.get("listing") or []:
        why = [L(WHY_RISALE[w], WHY_RISALE_EN[w]) if w != "words" else _why_words(c.get("words") or 0)
               for w in c.get("why") or []]
        works = []
        for x in c.get("also_in") or []:
            work = x["ref"].split(" › ")[0]
            if work not in works:
                works.append(work)
        row = {"id": c["id"], "ref": c["ref"], "why": why, "read": bool(read(c["id"]))}
        if works:
            row["also"] = L(f"{', '.join(works)}'ta da", f"also in {', '.join(works)}")
        if c.get("closest"):
            row["closest"] = c["closest"]
        rows.append(row)
    if not rows:
        return None
    count = count or {}
    summary = []
    if terms:
        summary.append(L("kelimeler: ", "words: ") + ", ".join(terms))
    if count.get("sentences"):
        summary.append(L(f"kelimeler {_number(count['sentences'])} cümlede, {_number(count.get('places', 0))} yerde geçiyor",
                         f"the words occur in {_number(count['sentences'])} sentences, "
                         f"{_number(count.get('places', 0))} places"))
    return {"lib": "risale", "title": L("Risale-i Nur'da", "In the Risale-i Nur"), "summary": " · ".join(summary), "query": page.get("query"),
            "kind": "place", "rows": rows, "total": max(page.get("listing_total") or 0, len(rows))}


def library_list(k: str, part: dict, read) -> dict | None:
    """Öbür kütüphanenin listesi (`tarama_kutuphaneler`'in `_all`'ı)."""
    from risale_mcp.tarama_kutuphaneler import by_work_line, title_of, unit_of
    rows = []
    for r in part.get("rows") or []:
        why = []
        if k == "tefsir":
            why.append(L(f"{r.get('works', 0)} tefsir", f"{r.get('works', 0)} tafsirs"))
            if r.get("sentences"):
                why.append(_why_words(r["sentences"]))
            if "phrase" in (r.get("why") or []):
                why.append(L("ifadeyle", "by the phrase"))
        elif k == "klasik" and r.get("sentences"):
            why.append(_why_words(r["sentences"]))
        if "meaning" in (r.get("why") or []):
            why.append(L("anlamca yakın", "close in meaning"))
        ids = [f"tefsir:{u}" for u in r.get("units") or []] or [r.get("id")]   # tefsirin birimleri öneksiz gelir
        row = {"ref": r.get("ref") or r.get("id"), "why": why, "read": any(read(i) for i in ids if i)}
        if k == "tefsir":
            row["verse"], row["units"] = r["verse"], r.get("units") or []
        else:
            row["id"] = r["id"]
        rows.append(row)
    if not rows:
        return None
    summary = []                         # Arapça kelimeler ayrı alanda (`words`): sayfa onları ayrı yön kutusunda gösterir
    if part.get("total"):
        detail = by_work_line(k, part.get("by_work") or {}, part.get("labels"))
        summary.append(f"{_number(part['total'])} {unit_of(k)}" + (f" ({detail})" if detail else ""))
    title = L(*LIST_TITLES[k])
    return {"lib": k, "title": title, "summary": " · ".join(summary), "words": part.get("words") or [],
            "query": part.get("query"),
            "kind": "verse" if k == "tefsir" else "report" if k == "hadis" else "place", "rows": rows,
            "total": max(part.get("places_total") or 0, len(rows)), "label": title_of(k)}


def block(page: dict | None, libraries: dict | None, read) -> str:
    """`:::yerler` bloğu; listesi olmayan taramada boş. `page`: Risale'nin sayfa verisi (`listing`, `count`, `terms`,
    `query`); `libraries`: öbür kütüphanelerin `_all`'ları; `read(kimlik)`: bu konuşmada okundu ya da anıldı mı."""
    lists = [x for k in LIBRARY_ORDER if (x := library_list(k, (libraries or {}).get(k) or {}, read))]
    if page and (risale := risale_list(page, page.get("count"), page.get("terms") or [], read)):
        lists.append(risale)
    if not lists:
        return ""
    parts = []
    for x in lists:
        word = L(PLACE_WORD.get(x["lib"], "yer"), PLACE_WORD_EN.get(x["lib"], "places"))
        parts.append(f"{x.get('label', x['title']).split(',')[0]} {_number(x['total'])} {word}")
    title = L("Konunun geçtiği yerler: ", "Places where the topic is treated: ") + " · ".join(parts)
    data = {"v": 1, "title": title, "note": L(NOTE, NOTE_EN), "lists": lists}
    return ":::yerler\n" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n:::"


def file_block(title: str, note: str, side: str, lists: list[dict]) -> str:
    """Hadis ve âyet çalışmasının eki (S15.1, S13.17; 2026-11-30): taramanınkiyle aynı `:::yerler` biçimi, ama satıra
    dokununca yerin kendi metni açılır (`kind: passage`; hadiste rivayet). `side`: metin panelinin başlığı. Okunan ve
    anılan yer listede `read` işaretiyle kalır (taramadaki gibi)."""
    lists = [x for x in lists if x.get("rows")]
    if not lists:
        return ""
    for x in lists:
        x.setdefault("total", len(x["rows"]))
    data = {"v": 1, "title": title, "note": note, "side": side, "lists": lists}
    return ":::yerler\n" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n:::"


def used_fn(sources: list[dict], read: set[str]):
    """Bu cevapta anılan ya da okunan yer mi (kimliğin kendisi, içindeki ya da üstündeki bölüm)."""
    cited = {str(s.get("id") or "").split("..")[0] for s in sources} | set(read)

    def used(place: str) -> bool:
        return any(c == place or c.startswith(place + "/") or place.startswith(c + "/") for c in cited if c)
    return used


# ------------------------------------------------------------ konkordans

def _terms(query: str) -> list[tuple[list[str], bool]]:
    """Sorgunun terimleri: (normalleşmiş kelimeler, kelime başı mı). OR, NOT ve dışlananlar atılır."""
    out = []
    for raw in re.split(r"\s+OR\s+", query or ""):
        raw = raw.strip().strip("()")
        if not raw or raw.startswith("-"):
            continue
        prefix = raw.endswith("*")
        words = normalize.search_words(raw.rstrip("*").strip('"'))
        if words:
            out.append((words, prefix))
    return out


def _arabic_core(word: str) -> str:
    """Önekleri (و ف ب ل ك ve birleşimleri, harf-i tarif) atılmış Arapça kelime."""
    for p in sorted(_PROCLITICS, key=len, reverse=True):
        for article in ("ال", "ل", ""):
            head = p + article
            if head and word.startswith(head) and len(word) - len(head) >= 2:
                return word[len(head):]
    return word


def marks(text: str, query: str, word_starts: bool = False) -> list[list[int]]:
    """Cümlede sorgunun kelimelerinin konumları ([başlangıç, son]); arama gibi: Türkçe şapka ve çengel, ı = i, Arapça
    hareke yok sayılır, Arapça kelime önekli biçimleriyle; `word_starts` (Risale'nin taraması) her kelime başı."""
    terms = _terms(query)
    if not terms:
        return []
    out = []
    for m in _TOKEN.finditer(text):
        token = normalize.search_words(m.group())
        if not token:
            continue
        token = token[0]
        for words, prefix in terms:
            hit = False
            for w in words:
                if has_arabic(w):
                    hit = _arabic_core(token) == _arabic_core(w) or (prefix and _arabic_core(token).startswith(_arabic_core(w)))
                else:
                    hit = token.startswith(w) if (prefix or word_starts) else token == w
                if hit:
                    break
            if hit:
                out.append([m.start(), m.end()])
                break
    return out


def concordance_groups(found: dict, query: str, word_starts: bool = False) -> list[dict]:
    """`count_places(within=…)` sonucundan panelin grupları, kelimeler işaretli."""
    groups = []
    for g in found.get("sections") or []:
        groups.append({"id": g["id"], "ref": g.get("ref"), "more": bool(g.get("more")),
                       "sentences": [{"id": s["id"], "text": s["text"], "marks": marks(s["text"], query, word_starts)}
                                     for s in g.get("sentences") or []]})
    return groups


async def concordance(chat, lib: str, ids: list[str], query: str, closest: list[str] = (), verse: str = "") -> dict:
    """`api/yerler`: okuyucunun dokunduğu satırın paneli. `ids` satırın yeri (tefsirde âyetin birimleri, önekli),
    `query` listenin sorgusu. Risale süreç içinde, öbür kütüphaneler iç araçla (`count_places`, `within`)."""
    import asyncio
    from risale_mcp.kutuphaneler import split_id
    out: dict = {"groups": []}
    if lib == "risale":
        library = chat.library
        found = await asyncio.to_thread(library.count_places, query, "section", 1, ids[:1], True)
        out["groups"] = concordance_groups(found, query, True)
        if closest:
            conn = chat.checker.refresh()
            rows = dict(conn.execute("SELECT id, text FROM sentences WHERE id IN (%s)" % ",".join("?" * len(closest)),
                                     list(closest)).fetchall())
            out["closest"] = [{"id": i, "text": rows[i]} for i in closest if i in rows]
    elif lib in ("tefsir", "klasik"):
        if lib not in chat.libraries.available():
            raise LookupError(lib)
        local = [split_id(i)[1] for i in ids]
        text, error = await chat.libraries.clients[lib].call("count_places", {"query": query, "within": local})
        if error:
            raise LookupError(text)
        groups = concordance_groups(json.loads(text), query)
        for g in groups:
            g["id"] = f"{lib}:{g['id']}"
            for s in g["sentences"]:
                s["id"] = f"{lib}:{s['id']}"
        out["groups"] = groups
        if lib == "tefsir" and verse:
            from risale_mcp import ayet_isareti
            conn = chat.checker.refresh()
            try:
                out["verse"] = await asyncio.to_thread(ayet_isareti.passage, conn, f"{ayet_isareti.PREFIX}{verse}")
            except LookupError:
                pass
    else:
        raise LookupError(lib)
    return out
