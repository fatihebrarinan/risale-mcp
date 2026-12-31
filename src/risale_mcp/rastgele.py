"""S38: yeni konuşmada "Rastgele bir yer aç" (kullanıcının fikri ve kararları, 2026-12-31).

Okuyucu düğmeye basınca eserlerden rastgele bir yer seçilir ve soru olarak hemen gönderilir. Soru üç parçadır, bu
sırayla: yerin metni, altında adresi, altında "Bu yer ne anlatıyor?" (`compose`). Adı "tefe'ül" değildir.

- **Havuz bütün eserlerdir**, seçkisi yoktur. Kura önce açık kütüphaneler, sonra eser, sonra yer arasında çekilir
  (`draw`): yalnız yere göre çekilseydi binlerce birimli tefsirler ve hadis kitapları hep öne geçerdi. Okuyucunun
  kapattığı kütüphaneden ve klasik gruptan yer gelmez. Osmanlıca ciltler (Türkçenin tekrarı), muhakkik girişleri ve
  birkaç kelimelik yerler girmez.
- **Yeri kütüphanenin kendisi seçer:** iç araç `random_place` (`Library.random_place`, `HadisLibrary.random_place`;
  `server.INTERNAL_TOOLS`). Sunucu onu henüz tanımıyorsa ya da ulaşılamıyorsa kura öbür kütüphaneye geçer.
- **Soru düz metindir**, bu yüzden saklama, paylaşma, geçici konuşma ve telefon uygulaması değişmez; sayfa üç parçayı
  biçiminden tanır (`split`, sohbet.js `placeParts`). Yerin kimliği ayrıca gider (`place`): model yeri bağlamında
  okusun (`note`), okuyucu adrese dokununca metin panelde açılsın.
"""

import json
import random
import re

from risale_mcp.dil import L

ASK = ("Bu yer ne anlatıyor?", "What is this passage about?")
MAX_TEXT = 1200                 # metnin en çok karakteri (soru sınırı 2000)
MAX_ADDRESS = 400
PLACE_ID = re.compile(r"^(?:(?:risale|tefsir|hadis|klasik):)?[a-z0-9-]+(?:/[A-Za-z0-9-]+)+(?:\.\.[cp]\d+)?$")
_PARTS = re.compile(r"^(.+)\n\n— ([^\n]+)\n\n([^\n]+)$", re.S)

NOTE = ("[Page note, not the reader's words: the reader pressed the page's button for a random place, and the page put "
        "the text and its address in the question. The place's id is {id}. Read it there with what surrounds it before "
        "you answer. The reader may know neither the work nor the subject: say briefly what the work is and what is "
        "being discussed there, then what this place tells. If the text is not in the language of the question, the "
        "answer must let the reader follow it without knowing that language. Everything else in your instructions "
        "holds.]")


def valid_id(value) -> str | None:
    """Tarayıcıdan gelen yer kimliği; kimlik biçiminde değilse yok sayılır (modele giden nota girer)."""
    return value if isinstance(value, str) and len(value) <= 300 and PLACE_ID.match(value) else None


def clip(text: str, size: int = MAX_TEXT) -> str:
    """Tek cümlesi sınırdan uzun yer (tefsir parçası, uzun rivayet) kelime sınırında kesilir."""
    if len(text) <= size:
        return text
    return text[:size].rsplit(None, 1)[0].rstrip(" ,،;:") + " …"


def compose(place: dict) -> str:
    address = place["ref"] + (f" ({place['source_name']})" if place.get("source_name") else "")
    # boş satır üç parçayı ayırır, metnin içinde kalmaz
    text = re.sub(r"\n\s*\n+", "\n", clip(place["text"].strip()))
    return f"{text}\n\n— {' '.join(address.split())[:MAX_ADDRESS]}\n\n{L(*ASK)}"


def split(question: str) -> tuple[str, str, str] | None:
    """Rastgele yer sorusunun parçaları (metin, adres, soru); başka soruda None."""
    m = _PARTS.match(question.strip())
    return m.groups() if m and m[3] in ASK else None


def title(question: str) -> str:
    """Konuşma listesindeki ad: rastgele yerde adres (kaynağın adı olmadan), öbür soruda sorunun kendisi."""
    parts = split(question)
    return re.sub(r" \([^()]*\)$", "", parts[1]) if parts else question


def localized(where: str, place: dict) -> str:
    """Yerin adresi okuyucunun dilinde; müellifin olmayan eserde yazarın adıyla (rivayetin künyesinde zaten var)."""
    from risale_mcp import cite_dili, dil
    ref, lang = place["ref"], dil.current()
    if where == "hadis":
        return cite_dili.localize_report(ref, place["id"], lang) if lang != "tr" else ref
    work, author = place["id"].split("/", 1)[0], place.get("author")
    if lang != "tr":
        ref = cite_dili.localize_root(ref, work, lang)
        if name := cite_dili.work_name(work, lang):
            author = name[1]
    return f"{author}, {ref}" if author else ref


async def draw(chat, libraries=(), risale: bool = True, groups=(), rng=random) -> dict:
    """{id, question}: açık kütüphanelerden rastgele bir yer. `libraries` öbür kütüphaneler, `groups` kapalı klasik
    gruplar. Hiçbirinden yer gelmezse LookupError."""
    import asyncio
    from risale_mcp.kutuphaneler import closed_groups, closed_works
    pool = [*(("risale",) if risale else ()), *libraries]
    rng.shuffle(pool)
    for where in pool:
        skip = sorted(closed_works(closed_groups(groups))) if where == "klasik" else []
        try:
            if where == "risale":
                place = await asyncio.to_thread(chat.library.random_place, skip)
                from risale_mcp import dil
                if dil.en():
                    chat.checker.refresh()
                    place["ref"] = chat.checker.localize(place["ref"], place["section"], "en")
            else:
                body, error = await chat.libraries.call(where, "random_place", {"skip": skip} if skip else {})
                if error:
                    continue
                place = json.loads(body)
            place["ref"] = localized(where, place)
            return {"id": place["id"] if where == "risale" else f"{where}:{place['id']}", "question": compose(place)}
        except Exception:                     # o kütüphane şimdi veremiyor: kura öbürüne geçer
            import logging
            logging.exception("sohbet: %s kütüphanesinden rastgele yer gelmedi", where)
    raise LookupError("random place")
