"""S13.17 (3): sohbetin âyet dosyası (`verse_file`, S34'ten beri her soruda modelin elinde). Konu taramasının (`dosya.py`) kalıbı: dosyayı
sunucu mekanik olarak kurar, model okuyacağını seçer, cevapta anılmayanları sunucu ekler.

Kullanıcının kararları (2026-11-26):

- **Sabit tefsir yok:** âyeti en kapsamlı işleyen tefsirler önce okunur. Ölçü birimin bu âyete düşen payıdır: birimin
  kelime sayısı bölü kapsadığı âyet sayısı (çok âyetlik birim payını bölüşür). Birim yoksa âyetin eserde başka
  yerlerde alıntılanma sayısı ikinci ölçüdür. Pay kelimeyle ölçülür (`get_outline`'ın `words`'ü): cümle sayısı
  noktalaması seyrek baskılarda (Râzî'nin cümleleri çok uzun) kapsamı göstermiyordu. `read_first` en kapsamlı dört birimdir; cevapta tefsirler yine
  müellifin vefat sırasıyla durur.
- **Risale önce gelir** (eksen): âyetle bağ kuran yerler (türü, gücü, kanıt cümlesi; güçlüler önce) ve âyetin
  alıntılandığı bölümler (alıntı sayısıyla). Risale'nin bağı "tefsir" diye anılmaz.
- **Hadis yalnız okuyucu açarsa:** dosya hadis kütüphanesinin açık olup olmadığını söyler; kapalıysa ve hadis
  önemliyse model okuyucuya açmasını söyler.

Dosya modele kısa gider (tefsirin `find_ayah`'ı Âyetü'l-Kürsî'de 50 KB'tı, kesiliyordu); birimlerin metni gitmez.
"""

import asyncio
import json
import re

from risale_mcp import osmanlica

RISALE_TIES = 8              # dosyadaki en çok bağ
RISALE_PLACES = 8            # âyetin alıntılandığı en çok bölüm
READ_FIRST = 4               # önce okunacak tefsir birimi
_VERSES = re.compile(r"(\d+):(\d+)(?:\s*[-–]\s*(\d+))?")


def _verse_count(verses: str) -> int:
    m = _VERSES.search(verses or "")
    if not m:
        return 1
    return max(1, int(m.group(3) or m.group(2)) - int(m.group(2)) + 1)


def risale_part(library, sura: str, ayah: int) -> dict:
    """Âyetin Risale'deki bağları ve alıntılandığı bölümler."""
    first = library.find_ayah(sura, ayah, limit=50)
    rows, offset = list(first.get("results", [])), 50
    while offset < min(first.get("total", 0), 400):
        rows += library.find_ayah(sura, ayah, limit=50, offset=offset).get("results", [])
        offset += 50
    places: dict[str, dict] = {}
    # B16 Tur 6: Osmanlıca ciltler Türkçenin tekrarı (hadis dosyası gibi); Tur 17: âyet yalnız Osmanlıca ciltte
    # bulunduysa (genelde 13 âyet) yerler onlardır, atılırsa âyet Risale'de geçmiyor görünür
    for row in osmanlica.split(rows, key=lambda r: r["id"])[0]:
        section = row["id"].rsplit("/c", 1)[0]
        place = places.setdefault(section, {"section": section, "ref": row["ref"].rsplit(" › ", 1)[0],
                                            "sentences": 0, "first": row["id"]})
        place["sentences"] += 1
    ranked = sorted(places.values(), key=lambda p: -p["sentences"])
    ties = [{"section": t["section"], "ref": t["ref"], "kind": t["kind"], "strength": t["strength"],
             "scope": t["scope"], **({"evidence": t["evidence"]["id"]} if t.get("evidence") else {})}
            for t in first.get("links", [])[:RISALE_TIES]]
    return {"ties": ties, "quoted_sentences": first.get("total", 0), "quoted_places": len(places),
            "places": ranked[:RISALE_PLACES], "_all_places": ranked}


async def tefsir_part(client, sura: int, ayah: int) -> dict:
    """Tefsirlerde âyeti işleyen birimler, vefat sırasıyla, bu âyete düşen paylarıyla."""
    text, error = await client.call("find_ayah", {"sura": str(sura), "ayah": ayah})
    if error:
        return {"error": text[:300]}
    data = json.loads(text)
    works = []
    for w in data.get("classical_works", []):
        units = w.get("units", [])
        entry = {"work": w["work"], "title": w.get("title"), "author": w.get("author"),
                 "quoted_elsewhere": len([q for q in w.get("quotations", []) if not any(
                     q["id"].startswith(u["section"] + "/") for u in units)])}
        if units:
            unit = units[0]
            outline, oerr = await client.call("get_outline", {"section": unit["section"], "depth": 0})
            node = json.loads(outline) if not oerr else {}
            verses = _verse_count(unit.get("verses", ""))
            words = node.get("words") or node.get("sentences", 0) * 20     # eski sunucu: kelime sayısı yok
            entry.update({"unit": unit["section"], "ref": unit.get("ref"), "verses": unit.get("verses"),
                          "words": words, "share": round(words / verses)})
        works.append(entry)
    ranked = sorted((w for w in works if w.get("unit")), key=lambda w: -w["share"])
    out = {"works": works, "read_first": [w["unit"] for w in ranked[:READ_FIRST]]}
    if by_word := await _by_word(client, sura, ayah):
        out["by_word"] = by_word
        out["by_word_note"] = BY_WORD_NOTE
    return out


BY_WORD_NOTE = ("by_word: for each word of the verse, the parts of each tafsir that explain it (a lemma: the words "
                "the commentator quotes before explaining them; detected mechanically, a reading aid). When the "
                "question is about a word or phrase of the verse, read those ranges with tefsir_get_passage "
                "instead of the whole unit; quote and cite each tafsir apart.")


async def _by_word(client, sura: int, ayah: int) -> list[dict] | None:
    """A6.4: âyetin sözleri ve her sözü şerh eden tefsir parçaları (iç araç `get_lemma`; metinsiz, kısa). Araç yoksa
    (eski sunucu) None."""
    text, error = await client.call("get_lemma", {"sura": str(sura), "ayah": ayah})
    if error:
        return None
    data = json.loads(text)
    words = {w["n"]: {"n": w["n"], "word": w["word"], "explained_by": []} for w in data["verse"]["words"]}
    for c in data.get("commentaries", []):
        for lem in c["lemmas"]:
            m = re.match(r"\d+:(\d+):(\d+)(?:-(\d+))?", lem["words"])
            if not m or int(m.group(1)) != ayah:
                continue
            first, last = int(m.group(2)), int(m.group(3) or m.group(2))
            for n in range(first, last + 1):
                if n in words:
                    words[n]["explained_by"].append({"work": c["work"], "id": lem["id"], "parts": lem["parts"]})
    return [w for w in words.values() if w["explained_by"]] or None


async def verse_file(library, libraries, sura: str, ayah: int, hadis_open: bool, risale: bool = True) -> dict:
    """Modele giden dosya; `_page`: sayfanın cevaptan sonra eklediği liste için bütün yerler (modele gitmez).
    `risale` (B15.6): okuyucu Risale'yi kapattıysa Risale'nin kısmı yok."""
    number = library._sura_number(sura)
    verse = library.ayahs(str(number), ayah)["ayahs"][0]
    translation = next((t for t in verse.get("translations", []) if t.get("text")), None)
    part = (await asyncio.to_thread(risale_part, library, str(number), ayah) if risale
            else {"closed": "The reader closed the Risale-i Nur library for this question.", "_all_places": []})
    out = {"verse": {"ref": verse["ref"], "text": verse["text"],
                     **({"translation": translation["text"], "translation_by": translation["translator"]}
                        if translation else {})},
           "risale": {k: v for k, v in part.items() if not k.startswith("_")}}
    if "tefsir" in libraries.available():
        try:
            out["tefsir"] = await tefsir_part(libraries.clients["tefsir"], number, ayah)
        except Exception:
            import logging
            logging.exception("sohbet: âyet dosyasının tefsir kısmı")
            out["tefsir"] = {"error": "The Tafsir Library could not be reached; say so."}
    else:
        out["tefsir"] = {"error": "The Tafsir Library is not available on this page."}
    out["hadis"] = ("open: use the hadis_ tools if a hadith matters to the verse" if hadis_open else
                    "closed: if a hadith matters to this verse, tell the reader in one sentence that opening the "
                    "Hadis library above the question box gives more on it")
    out["_page"] = {"risale": part["_all_places"], "tefsir": (out["tefsir"].get("works") or [])}
    return out


PLACES_NOTE = ("Tefsirler müelliflerinin vefat sırasıyla, Risale'nin yerleri âyetin geçtiği cümle sayısıyla. Sıra "
               "okumaya yardımdır, hüküm değildir. Bu konuşmada okunan yerler işaretli.")
RISALE_NOTE = ("Risale'nin yerleri âyetin geçtiği cümle sayısıyla sıralı. Sıra okumaya yardımdır, hüküm değildir. Bu "
               "konuşmada okunan yerler işaretli.")
RISALE_NOTE_EN = ("The Risale's places by the number of sentences quoting the verse. The order is an aid to reading, not "
                  "a judgement. The places read in this conversation are marked.")
PLACES_NOTE_EN = ("The tafsirs in the order of their authors' death, the Risale's places by the number of sentences "
                  "quoting the verse. The order is an aid to reading, not a judgement. The places read in this "
                  "conversation are marked.")


def looked_up(library, calls: list, covered: set[tuple[int, int]] = frozenset()) -> list[dict]:
    """S34 (kullanıcının kararı, 2026-12-29): modelin Risale'de arattığı (`find_ayah`) âyetlerin yerleri, `verse_places`
    için. Model dosyayı çağırmaya zorlanmaz, sayfa listeyi kendisi ekler. Yalnız Risale: tefsirlerin payı ≈2,5 sn
    sürüyor, Risale'ninki 0,02. `covered`: dosyası zaten çağrılan âyetler."""
    pages, seen = [], set(covered)
    for name, args, _, error in calls:
        if name != "find_ayah" or error or not (args or {}).get("ayah"):
            continue
        try:
            sura, ayah = library._sura_number(str(args.get("sura") or "")), int(args["ayah"])
            if (sura, ayah) in seen:
                continue
            seen.add((sura, ayah))
            places = risale_part(library, str(sura), ayah)["_all_places"]
            ref = library.ayahs(str(sura), ayah)["ayahs"][0]["ref"]
        except (LookupError, TypeError, ValueError):
            continue
        if places:
            pages.append({"risale": places, "tefsir": [], "ref": ref})
    return pages


def verse_places(page: dict | None, sources: list[dict], read: set[str]) -> str:
    """Cevaptan sonra, kapalı ek "Âyetin geçtiği yerler" (2026-11-30: hadis çalışmasınınkiyle aynı, taramadaki gibi
    tıklanır, 10'ar 10'ar): âyeti işleyen tefsir birimleri ve Risale'nin alıntı yerleri (mekanik liste; sırası hüküm
    değildir). Okunan ve anılan yer `read` işaretiyle kalır. `page`: dosyanın `_page`'i; `read`: okunan yerler
    (Risale'nin kimlikleri öneksiz, öbür kütüphaneninkiler `tefsir:` önekli)."""
    from risale_mcp import yerler
    from risale_mcp.dil import L
    if not isinstance(page, dict) or not page:
        return ""
    used = yerler.used_fn(sources, read)
    tefsir = [{"id": "tefsir:" + w["unit"], "ref": f"{w['author']}, {w['title']}",
               "why": [L(f"{w['words']:,} kelime".replace(",", "."), f"{w['words']:,} words")] if w.get("words") else [],
               "read": used("tefsir:" + w["unit"])}
              for w in page.get("tefsir", []) if w.get("unit")]
    risale = [{"id": p.get("first") or p["section"], "ref": p["ref"], "why": [L(f"{p['sentences']} cümlede", f"in {p['sentences']} sentences")],
               "read": used(p["section"])}
              for p in page.get("risale", [])]
    parts = [L(f"Tefsirlerde {len(tefsir)} birim", f"{len(tefsir)} units in the tafsirs")] if tefsir else []
    if risale:
        parts.append(L(f"Risale-i Nur'da {len(risale)} yer", f"{len(risale)} places in the Risale-i Nur"))
    lists = [{"lib": "tefsir", "title": L("Tefsirlerde, bu âyeti işleyen birimler", "In the tafsirs, the units treating "
                                          "this verse"), "kind": "passage", "rows": tefsir},
             {"lib": "risale", "title": L("Risale-i Nur'da, âyetin alıntılandığı yerler", "In the Risale-i Nur, the "
                                          "places quoting the verse"), "kind": "passage", "rows": risale}]
    title = L("Âyetin geçtiği yerler", "Places of the verse") + (f" ({page['ref']})" if page.get("ref") else "") + ": "
    return yerler.file_block(title + " · ".join(parts),
                             L(PLACES_NOTE, PLACES_NOTE_EN) if tefsir else L(RISALE_NOTE, RISALE_NOTE_EN), L("Âyetin geçtiği yer", "A place of the verse"), lists)
