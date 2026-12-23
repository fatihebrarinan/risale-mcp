"""S30.1: sohbetin denetlenmiş cevabını (markdown ve kaynaklar) bloklara çevirir (`/api/v1`, telefon uygulaması).

Sözleşme ve gerekçe `docs/s30-uygulama-plani.md`. İlke: uygulama ince, sunucu kalın. Alıntıyı ayırmak, numaralamak,
tercümeyi alıntısına bağlamak, Kur'ân'ın görüntü kodlaması burada yapılır, uygulama hazır blokları çizer. Sitenin
çizimi `sohbet_assets/sohbet.js`'tedir (`markdown`, `numberSources`, `pieceLabel`, `quranText`); kurallar onunla aynıdır,
biri değişirse öbürü de değişir.

- **Bloklar:** `paragraph`, `heading` (`level`), `list` (`ordered`, `items`), `quote`, `fold` (kapalı ek, `blocks`),
  `places` (konunun geçtiği yerler, `lists`), `divider`. Yorum ayrı blok değildir (kullanıcının kararı, 2026-12-23).
  Her blok `text` taşır (düz metin, numarasız): eski sürüm tanımadığı bloğu onunla gösterir. Metindeki `\n` satır,
  `\n\n` paragraf arasıdır (iki paragraflı alıntı), uygulama onları korur.
- **`spans`:** parçalar `{"t": …}`, isteğe bağlı `b`, `i`, `code`, `ar` (Latin metnin içindeki Arapça); kaynak numarası
  `{"ref": n, "id": …}` (`n` cevabın Kaynaklar'ındaki numara, `id` atfın kendi cümleleri).
- **`quote`:** `layer` (kuran, hadis, tefsir, risale, klasik; numarasızsa yok), `script` (quran, arabic, latin), `refs`,
  `verified`, `translation` (`by`: ai, vakif, publisher; `label`, `text`, varsa `ref`), `publisher_translation`
  (tırnaktaki söz nâşirin meali). Alıntının birkaç yerinin art arda gelen mealleri tek `translation`dadır, `\n` ile.
- **Kaynaklar** cevap başına numaralanır (sitede konuşma boyunca): bitişik ya da örtüşen cümleler tek kaynakta birleşir,
  en çok 8 cümle.
- Akışta da kullanılır (`draft`): denetlenmemiş taslaktaki işaretler geçici numarayla, bitmemişi gizlenerek.

Saf fonksiyonlar, veritabanı istemez. Ölçüsü kayıp olmamasıdır: `words` cevabın bütün kelimelerini, `lost` bloklarda
bulunmayanları verir (`tests/test_bloklar.py`; biçimin şeması `uygulama/api-v1.schema.json`; kayıtlı cevaplarda `scripts/s30-blok-denetim.py`).
"""

from __future__ import annotations

import json
import re
from collections import Counter

from risale_mcp.dil import L

VERSION = 1
PIECE_MAX = 8                                   # bir kaynakta birleşen en çok cümle (sohbet.js)
KURAN_TITLES = ("Kur'ân-ı Kerîm", "The Qur'an")

# ------------------------------------------------------------ Arapça

_AR = "\u0600-\u06ff\u0750-\u077f\u0870-\u08ff\ufb50-\ufdff\ufe70-\ufeff\U00010ec0-\U00010eff"
_AR_RUN = re.compile(rf"[{_AR}](?:[{_AR}\s\u200c-\u200f«»﴾﴿().,:!0-9-]*[{_AR}﴾])?")
_AR_LETTER = re.compile(rf"[{_AR}]")

# B9: `quranText`'in karşılığı (Hamdullah kodlaması → Diyanet'in standart Unicode'u), yalnız görüntü
_HAMDULLAH = str.maketrans({
    "\u06ea": "\u0656", "\u06dc": "\u0615", "\u06d8": "\u0617", "\u06d6": "\u08d5", "\u06d7": "\u08d7",
    "\u06e0": "\u08de", "\u06e2": "\u06d8", "\u06df": "\u08d6", "\u06ec": "\U00010efe", "\u06eb": "\U00010eff",
    "\u06e8": "\u08d9", "\u06d4": "\U00010efd", "\u069a": "\u06e9", "\u202a": None, "\u202c": None})
_HAMDULLAH_ONLY = re.compile("[\u06ea\u06dc\u06d6\u06d7\u06e0\u06e2\u06df\u06ec\u06eb\u06e8\u06d4\u069a]")
RISALE_HAMDULLAH = re.compile("[\u06d6-\u06d8\u06dc\u06df\u06e0\u06e2\u06e8\u06eb\u06ec\u069a]")
_JUZ = re.compile(r"(^|\s)[٠-٩]+\s+(?=[\u0621-\u064a])")


def quran_text(text: str, risale: bool = False) -> str:
    if not _HAMDULLAH_ONLY.search(text) and not (risale and "\u06d8" in text) and not re.search(r"(^|\s)[٠-٩]+\s", text):
        return text
    text = _JUZ.sub(r"\1", text)
    return re.sub("\u06d4([\u0621-\u064a])", "\\1\u06d4", text).translate(_HAMDULLAH)


def arabic(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(bool(_AR_LETTER.match(c)) for c in letters) / len(letters) >= 0.5


def script_of(text: str, layer: str | None) -> tuple[str, str]:
    """(görüntü metni, `quran` | `arabic` | `latin`). Kur'ân'ın yazı tipi yalnız âyette ve Risale'nin Kur'ân
    işaretleri taşıyan Arapçasında."""
    if layer == "kuran" and arabic(text):          # âyetin meali tek başına alıntılanmışsa Türkçe metindir
        return quran_text(text), "quran"
    if layer == "risale" and RISALE_HAMDULLAH.search(text):
        return quran_text(text, True), "quran" if arabic(text) else "latin"
    return text, "arabic" if arabic(text) else "latin"


# ------------------------------------------------------------ kaynaklar

_SENTENCE = re.compile(r"^(.+)/([cp])(\d{3,})(?:\.\.[cp](\d{3,}))?$")
_TAIL = re.compile(r" ile başlayan \d+ (?:cümle|parça)$")
_HEAD = re.compile(r"^\d+ (?:sentences|parts) beginning ")


def layer_of(source: dict) -> str:
    return source.get("library") or ("kuran" if str(source.get("id") or "").startswith("kuran:") else "risale")


def _bad(source: dict) -> bool:
    return bool(source.get("problem") or source.get("unverified"))


def _span(source: dict) -> tuple[str, int, int, str] | None:
    if not source.get("id") or _bad(source):
        return None
    m = _SENTENCE.match(source["id"])
    if not m or re.search(r"/c\d{3,}/[hs]\d+$", m[1]):          # hâşiye ve şerh cümlesi birleşmez
        return None
    return m[1], int(m[3]), int(m[4] or m[3]), m[2]


def _split_cite(cite: str | None) -> tuple[str, str]:
    if not cite:
        return L("Adresi bulunamadı", "Address not found"), ""
    head, sep, tail = cite.rpartition(" › ")
    return (head, tail) if sep else (cite, "")


def number(sources: list[dict]) -> tuple[dict[int, int], list[dict]]:
    """Cevabın kaynakları → ({cevaptaki numara: gösterilen numara}, Kaynaklar listesi)."""
    pieces: list[dict] = []
    single: dict[str, dict] = {}
    shown: dict[int, int] = {}
    for source in sources or []:
        span, piece = _span(source), None
        key = f"{source.get('id')}{'!' if _bad(source) else ''}" if source.get("id") else f"#{source.get('n')}"
        if span:
            node, start, end, _ = span
            piece = next((p for p in pieces if p["node"] == node and start <= p["end"] + 1 and end >= p["start"] - 1
                          and max(p["end"], end) - min(p["start"], start) + 1 <= PIECE_MAX), None)
            if piece:
                if start < piece["start"]:
                    piece["start"], piece["first"] = start, source
                piece["end"] = max(piece["end"], end)
        else:
            piece = single.get(key)
        if piece is None:
            piece = {"node": span and span[0], "start": span and span[1], "end": span and span[2],
                     "letter": span and span[3], "first": source, "members": []}
            pieces.append(piece)
            if not span:
                single[key] = piece
        piece["members"].append(source)
        shown[source["n"]] = pieces.index(piece) + 1
    return shown, [_source(i + 1, p) for i, p in enumerate(pieces)]


def _source(n: int, piece: dict) -> dict:
    first, cite = piece["first"], piece["first"].get("cite_as") or ""
    head, tail = _split_cite(cite)
    layer = layer_of(first)
    if first.get("library") and " › " not in cite:              # künyesi tek parça (hadis, âyet): başlık kütüphanenin adı
        head = L(*KURAN_TITLES) if layer == "kuran" else first.get("library_title") or layer
        label = cite or L("Kaynağa ulaşılamadı", "The source could not be reached")
    elif not piece["node"]:
        label = tail or L("Bölümün tamamı", "The whole section")
    else:
        part = piece["letter"] == "p"
        incipit, count = _HEAD.sub("", _TAIL.sub("", tail)), piece["end"] - piece["start"] + 1
        label = incipit if count == 1 else L(
            f"{incipit} ile başlayan {count} {'parça' if part else 'cümle'}",
            f"{count} {'parts' if part else 'sentences'} beginning {incipit}")
    ident = first.get("id")
    if piece["node"]:
        mark = lambda k: f"{piece['letter']}{k:03d}"            # noqa: E731
        ident = f"{piece['node']}/{mark(piece['start'])}"
        if piece["end"] > piece["start"]:
            ident += f"..{mark(piece['end'])}"
    return {"n": n, "id": ident, "layer": layer, "header": head, "label": label,
            "verified": not any(_bad(m) for m in piece["members"]),
            **({"source_name": first["source_name"]} if first.get("source_name") else {}),
            **({"publisher_translation": True} if any(m.get("publisher_meal") for m in piece["members"]) else {})}


# ------------------------------------------------------------ satır içi

_INLINE = re.compile(r"`(?P<code>[^`]+)`|\*\*(?P<b>[^*]+)\*\*|(?<!\*)\*(?P<i>[^*\s][^*]*)\*(?!\*)"
                     r"|(?<![\w_])_(?P<u>\([^_\n]+\))_(?![\w_])|\[(?P<ref>\d+)\]")
_REF = re.compile(r"[ \t]*\[(\d+)\]")


class _Refs:
    def __init__(self, sources: list[dict]) -> None:
        self.by = {s["n"]: s for s in sources or []}
        self.shown, self.listing = number(sources)

    def get(self, n: int) -> dict | None:
        s = self.by.get(n)
        return {"ref": self.shown[n], "id": s.get("id")} if s else None


def _spans(text: str, refs: _Refs, split_arabic: bool = True, **flags) -> list[dict]:
    out: list[dict] = []

    def add(piece: str) -> None:
        at = 0
        for m in _AR_RUN.finditer(piece) if split_arabic else ():
            if m.start() > at:
                out.append({"t": piece[at:m.start()], **flags})
            out.append({"t": m[0], **flags, "ar": True})
            at = m.end()
        if at < len(piece):
            out.append({"t": piece[at:], **flags})
    at = 0
    for m in _INLINE.finditer(text):
        kind = m.lastgroup
        if kind == "ref" and not (ref := refs.get(int(m["ref"]))):
            continue                                            # kaynağı olmayan [5]: metnin kendisi
        add(text[at:m.start()])
        at = m.end()
        if kind == "ref":
            out.append(ref)
        elif kind == "code":
            out.append({"t": m["code"], **flags, "code": True})
        else:
            out += _spans(m[kind], refs, split_arabic, **{**flags, "b" if kind == "b" else "i": True})
    add(text[at:])
    return out


def _plain(spans: list[dict]) -> str:
    return re.sub(r"[ \t]+(?=\n|$)", "", "".join(s.get("t", "") for s in spans)).strip()


def _paragraph(text: str, refs: _Refs) -> dict:
    spans = _spans(text, refs)
    return {"type": "paragraph", "text": _plain(spans), "spans": spans}


# ------------------------------------------------------------ alıntı ve tercümesi

_AI = r"(?:Yapay zek[âa] tercümesi|AI translation|Translation \(AI\)|ترجمة بالذكاء الاصطناعي)(?:\s*\([^()\n]{0,40}\))?"
_OPEN = r"[ \t]*(?P<open>[*_(]{0,3})"
AI_LINE = re.compile(rf"^{_OPEN}(?P<label>{_AI})(?P<shut>[*_]{{0,2}})[ \t]*:[ \t]*(?P<shut2>[*_]{{0,2}})[ \t]*(?P<text>\S.*)$", re.I)
VAKIF_LINE = re.compile(r"^[ \t]*(?P<ref>[^·\n]{3,60}?) · (?P<label>Türkiye Diyanet Vakfı (?:meali|translation[^:\n]*)):"
                        r"[ \t]*(?P<text>\S.*)$")
PUBLISHER_LINE = re.compile(rf"^{_OPEN}(?P<label>nâşirin meali|publisher's translation)(?P<shut>[*_]{{0,2}})[ \t]*:"
                            r"[ \t]*(?P<shut2>[*_]{0,2})[ \t]*(?P<text>\S.*)$", re.I)


def _unwrap(m: re.Match) -> str:
    """Etiketle birlikte açılan italik, kalın ya da parantez metnin sonunda kapanır: kabuk atılır."""
    text = m["text"].rstrip()
    opened = m["open"]
    for mark in reversed((m["shut"] or "") + (m["shut2"] or "")):       # "**Etiket:**": etiketle kapandı
        if mark in opened:
            i = opened.rindex(mark)
            opened = opened[:i] + opened[i + 1:]
    for mark in reversed(opened):
        end = {"(": ")"}.get(mark, mark)
        if text.endswith(end) and not (mark == "(" and text.count("(") >= text.count(")")):
            text = text[:-1].rstrip()
        elif mark == "(" and (tail := re.search(r"\)([ \t]*(?:\[\d+\][ \t]*)*\.?)$", text)) and text.count(")") > text.count("("):
            text = text[:tail.start()] + tail[1]
    return text


def _translation(line: str, refs: _Refs) -> dict | None:
    for by, pattern in (("ai", AI_LINE), ("vakif", VAKIF_LINE), ("publisher", PUBLISHER_LINE)):
        if m := pattern.match(line):
            spans = _spans(m["text"].strip() if by == "vakif" else _unwrap(m), refs)
            return {"by": by, "label": m["label"], "text": _plain(spans), "spans": spans,
                    **({"ref": m["ref"].strip()} if by == "vakif" else {})}
    return None


def _quote(lines: list[str], refs: _Refs) -> dict:
    # içindeki boş satır paragraf arasıdır; alıntı içi başlık ve liste işareti olduğu gibi metindir
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    numbers = [int(n) for n in re.findall(r"\[(\d+)\]", body) if int(n) in refs.by]
    body = _REF.sub(lambda m: "" if int(m[1]) in refs.by else m[0], body).strip()
    cited = _cited(numbers, refs)
    body, script = script_of(body, cited.get("layer"))
    spans = _spans(body, refs, split_arabic=script == "latin")
    return {"type": "quote", "text": _plain(spans), "spans": spans, "script": script, **cited}


def _cited(numbers: list[int], refs: _Refs) -> dict:
    """Alıntının kaynağa bağlı alanları."""
    cited = [refs.by[n] for n in dict.fromkeys(numbers) if n in refs.by]
    layers = list(dict.fromkeys(layer_of(s) for s in cited))
    return {**({"layer": layers[0]} if len(layers) == 1 else {}),
            "refs": [{"n": refs.shown[s["n"]], "id": s.get("id")} for s in cited],
            "verified": bool(cited) and not any(_bad(s) for s in cited),
            **({"publisher_translation": True} if cited and all(s.get("publisher_meal") for s in cited) else {})}


# ------------------------------------------------------------ yerler

def _places(raw: str) -> dict | None:
    try:
        data = json.loads(raw)
        lists = [{"layer": x.get("lib") or "risale", "title": x.get("title") or "", "summary": x.get("summary") or "",
                  "words": x.get("words") or [], "query": x.get("query") or "",
                  "opens": "text" if x.get("kind") == "passage" or x.get("lib") == "hadis" else "places",
                  "total": x.get("total") or len(x.get("rows") or []),
                  "rows": [{"ref": r.get("ref") or r.get("id") or "", "ids": r.get("units") or ([r["id"]] if r.get("id") else []),
                            "why": [w for w in [*(r.get("why") or []), r.get("also")] if w],
                            **({"verse": r["verse"]} if r.get("verse") else {}),
                            **({"closest": r["closest"]} if r.get("closest") else {}),
                            **({"read": True} if r.get("read") else {})} for r in x.get("rows") or []]}
                 for x in data.get("lists") or []]
    except (ValueError, AttributeError, TypeError):
        return None                                             # bozuk blok gösterilmez (sayfadaki gibi)
    title = data.get("title") or L("Konunun geçtiği yerler", "Where the topic is treated")
    text = "\n".join([title, *(f"{x['title']}\n" + "\n".join(r["ref"] for r in x["rows"]) for x in lists)])
    return {"type": "places", "text": text, "title": title, "note": data.get("note") or "", "lists": lists}


# ------------------------------------------------------------ cevap

_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_LEAD_REFS = re.compile(r"^\s*(?:\[\d+\]\s*)+(?=$|(?:[*_(]{0,3})(?:Yapay zek|AI transl|Translation \(AI))")
_ONLY_REFS = re.compile(r"^\s*\[\d+\](?:\s*\[\d+\])*\s*$")


def blocks(markdown: str, refs: _Refs) -> list[dict]:
    lines = markdown.replace("\r", "").split("\n")
    out: list[dict] = []
    para: list[str] = []
    i = 0

    def flush() -> None:
        nonlocal para
        if not para:
            return
        rest, para = para, []
        quote = out[-1] if out and out[-1]["type"] == "quote" else None
        last = quote if quote and "translation" not in quote else None
        # alıntının numarası boş satırdan sonra ya da tercümenin başında kaldıysa alıntınındır
        if last and not last["refs"] and (m := _LEAD_REFS.match(rest[0])):
            last.update(_cited([int(n) for n in re.findall(r"\d+", m[0])], refs))
            rest = [rest[0][m.end():], *rest[1:]] if m.end() < len(rest[0].rstrip()) else rest[1:]
        if last and rest and (t := _translation(rest[0], refs)):
            last["translation"] = t
            rest = rest[1:]
        # aynı alıntının birden çok yerinin meali art arda satırlarla gelir: hepsi alıntınındır, satırları ayrı kalır
        while quote and rest and (have := quote.get("translation")) and (t := _translation(rest[0], refs)) \
                and (t["by"], t["label"], t.get("ref")) == (have["by"], have["label"], have.get("ref")):
            have["text"] += "\n" + t["text"]
            have["spans"] = [*have["spans"], {"t": "\n"}, *t["spans"]]
            rest = rest[1:]
        if rest:
            out.append(_paragraph("\n".join(rest), refs))

    def fenced() -> str:
        nonlocal i
        i += 1
        start = i
        while i < len(lines) and not re.match(r"^:::\s*$", lines[i]):
            i += 1
        i += 1
        return "\n".join(lines[start:i - 1])

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush()
            i += 1
        elif m := re.match(r"^(#{1,6})\s+(.*)$", line):
            flush()
            spans = _spans(m[2], refs)
            out.append({"type": "heading", "level": min(3, max(1, len(m[1]) - 1)), "text": _plain(spans), "spans": spans})
            i += 1
        elif re.match(r"^\s*(-{3,}|\*{3,})\s*$", line):
            flush()
            out.append({"type": "divider", "text": ""})
            i += 1
        elif re.match(r"^:::yerler\s*$", line):
            flush()
            if places := _places(fenced()):
                out.append(places)
        elif m := re.match(r"^:::ek\s+(.*)$", line):
            flush()
            title = _spans(m[1], refs)
            inner = blocks(fenced(), refs)
            out.append({"type": "fold", "title": _plain(title), "blocks": inner,
                        "text": "\n".join([_plain(title), *(b["text"] for b in inner)])})
        elif re.match(r"^\s*>", line):
            flush()
            quoted = []
            while i < len(lines) and re.match(r"^\s*>", lines[i]):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            if i < len(lines) and _ONLY_REFS.match(lines[i]):       # altındaki yalnız numaralı satır bloğa katılır
                quoted[-1] += " " + lines[i].strip()
                i += 1
            out.append(_quote(quoted, refs))
        elif _ITEM.match(line):
            flush()
            ordered, items = bool(re.match(r"^\s*\d", line)), []
            while i < len(lines) and _ITEM.match(lines[i]):
                item = _ITEM.sub("", lines[i], count=1)
                i += 1
                while i < len(lines) and re.match(r"^\s{2,}\S", lines[i]) and not _ITEM.match(lines[i]):
                    item += " " + lines[i].strip()
                    i += 1
                spans = _spans(item, refs)
                items.append({"text": _plain(spans), "spans": spans})
            out.append({"type": "list", "ordered": ordered, "items": items,
                        "text": "\n".join((f"{k}. " if ordered else "• ") + x["text"] for k, x in enumerate(items, 1))})
        else:
            para.append(line)
            i += 1
    flush()
    return out


def convert(markdown: str, sources: list[dict], lang: str = "tr") -> dict:
    """Denetlenmiş cevap → sözleşmenin `blocks` ve `sources`'u."""
    refs = _Refs(sources)
    credit = next((s["titles_credit"] for s in sources or [] if s.get("titles_credit")), None)
    return {"v": VERSION, "lang": lang, "blocks": blocks(markdown, refs), "sources": refs.listing,
            **({"credit": credit} if credit else {})}


def draft(text: str, provisional: dict[str, dict], verses: dict[str, str]) -> list[dict]:
    """Akıştaki taslağın blokları. `provisional`: işaret → geçici kaynak (`n` taşır), `verses`: âyet işareti → bloğu."""
    lines = text.split("\n")
    for k, line in enumerate(lines[:-1]):                       # S23.3: satırda tek başına duran âyet işareti
        if (m := re.match(r"^[\s>*_]*\[\[(kuran:[^\[\]\s]+)\]\][\s*_.]*$", line)) and m[1] in verses:
            lines[k] = f"\n{verses[m[1]]}\n"
    text = "\n".join(lines)
    text = re.sub(r"\[\[\s*([^\[\]\s]+?)\s*\]\]",
                  lambda m: f"[{provisional[m[1]]['n']}]" if m[1] in provisional else "", text)
    text = re.sub(r"\[(?:\[[^\[\]\n]*\]?)?$", "", text)         # yazımı süren işaret
    text = re.sub(r"(?:^|\n):{1,3}\w*[^\n]*$", "", text)
    sources = {s["n"]: s for s in provisional.values()}
    out = blocks(text, _Refs(list(sources.values())))
    for block in out:
        if block["type"] == "quote":                            # denetim daha yapılmadı
            block.pop("verified")
    return out


def plain(answer: dict) -> str:
    """Okuyucunun gördüğü cevap, düz metin (yalnız kendi isteğiyle ekibe gönderdiğinde ve bildirmede)."""
    def ref_text(spans: list[dict]) -> str:
        return "".join(f"[{s['ref']}]" if "ref" in s else s["t"] for s in spans)

    def one(b: dict) -> str:
        if b["type"] == "quote":
            text = f"> {ref_text(b['spans'])} " + " ".join(f"[{r['n']}]" for r in b["refs"])
            t = b.get("translation")
            return text.rstrip() + (f"\n{t['label']}: {ref_text(t['spans'])}" if t else "")
        if b["type"] == "list":
            return "\n".join(f"- {ref_text(x['spans'])}" for x in b["items"])
        if b["type"] == "fold":
            return "\n".join([b["title"], *map(one, b["blocks"])])
        return ref_text(b["spans"]) if "spans" in b else b["text"]
    lines = [one(b) for b in answer["blocks"]]
    if answer["sources"]:
        lines.append("\n".join([L("Kaynaklar", "Sources"), *(
            f"[{s['n']}] {s['header']} › {s['label']}" + (f" ({s['source_name']})" if s.get("source_name") else "")
            + ("" if s["verified"] else L(" ⚠ doğrulanamadı", " ⚠ not verified")) for s in answer["sources"])]))
    return "\n\n".join(lines)


# ------------------------------------------------------------ denetim

_WORD = re.compile(r"[^\W_]+")


def words(markdown: str) -> Counter:
    """Cevabın kelimeleri; `:::yerler` ayrı sayılmaz (JSON), kaynak numarası girmez."""
    text = re.sub(r"^:::yerler\s*\n.*?\n:::\s*$", "", markdown, flags=re.S | re.M)
    text = re.sub(r"^:::(?:ek)?", "", text, flags=re.M)
    text = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.M)
    text = re.sub(r"[*`]", "", re.sub(r"\[\d+\]", " ", text))      # "**ismî**dir" tek kelimedir
    return Counter(_WORD.findall(quran_text(text, True)))


def shown_words(items: list[dict]) -> Counter:
    out: Counter = Counter()
    for b in items:
        if b["type"] == "places":
            continue
        if b["type"] == "fold":
            out += Counter(_WORD.findall(b["title"])) + shown_words(b["blocks"])
            continue
        parts = [x["text"] for x in b["items"]] if b["type"] == "list" else [b["text"]]
        if t := b.get("translation"):
            parts += [t["label"]] * (t["text"].count("\n") + 1) + [t["text"], t.get("ref", "")]   # birleşen meallerin ortak etiketi
        for part in parts:
            out.update(_WORD.findall(quran_text(re.sub(r"[*`]", "", re.sub(r"\[\d+\]", " ", part)), True)))
    return out


def lost(markdown: str, items: list[dict]) -> Counter:
    """Cevapta olup bloklarda olmayan kelimeler (boş olmalı)."""
    return words(markdown) - shown_words(items)
