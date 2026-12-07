"""Rivayetin metni, senetten ayrılarak (E7.1, 2026-12-02): künyelerin (`rivayet_kunye.py`) eşleştirdiği lafız.

    uv run python -m risale_mcp.hadis_senet rapor     # data/interim/hadis/e7-senet.md

Kullanıcının ölçütü hatayı en aza çekmek: sınır tahmin edilmez. Her rivayetin ayrımının dayanağı `how`'dadır:

- `kaynak`: baskı senedi metinden ayırmış (Kütüb-i Sitte ve Muvatta, `hadis_kutub.py`). Metnin sonundaki müellif
  yorumu ("قال أبو عيسى", "قال أبو داود"…) kesilir: içindeki "وفي الباب عن فلان" adları sahte benzerlik üretir.
- `isaret`: baskının işareti ya da kitabın düzeni. «…» aralıkları (Müsned, Dârimî, İbn Hibbân, Mu'cem, Müstedrek,
  Şemâil, Delâil, Mecma, Şifâ); hüküm kalıbıyla açılan aralık ("هذا حديث صحيح…", Hâkim'in sözü) metin değildir. Kenz:
  sondaki tahric kısaltmalarından ("ص عن أبي هريرة") önceki söz. Feyz: şerhin arasındaki (…) parçaları ilk tahric
  ayracına kadar. Keşfü'l-Hafâ: ilk (…). Mecma'da «…» yoksa "وعن فلان قال" düzeni, "رواه" kuyruğu kesilir. Şifâ'nın
  «3» dipnot işaretleri önce atılır.
- `kural`: işaret yoksa senedin kalıp kelimeleri; yalnız kural Peygambere geçişte ("…عن النبي ﷺ قال", "قال رسول الله
  ﷺ") durursa. Yedi kitapta altın ayrımla ölçüldü (`scripts/e7/senet_deneme.py`): senetten 4+ kelime sızıntı %2,4;
  "son râviden sonra قال/أن" ve işaretsiz durumlar %35–51 sızdırır, kullanılmaz.
- `yok`: ayrılmadı. Metin bütün hâliyle durur; künyeye yalnız katılır, künye açmaz (`rivayet_kunye.py`).

Metin parçalar (`segments`) hâlindedir: iki «…» aralığı ayrı parçadır, 5'li diziler parça sınırını aşmaz. Sonuç
yalnız eşleşmeye girer; araçların gösterdiği `isnad` baskınınkidir, buradaki sınır gösterilmez.

**Kitap sahibinin sözü** (B19.2, kullanıcının kararı 2026-12-07; K25.1, K28.1): kaynak ayrımlı altı kitapta
(Muvatta hariç) matn'ın sonundaki derleyici sözü `collector_note` ile ayrılır, araçlar (`get_hadith`, `read_chapter`,
panel) onu metinden ayrı alanda verir, künye onu eşleştirmez. Veri dosyasındaki metin değişmez. Ayrılanlar:
kitabın sahibinin (Müslim'de kitabın râvisinin) künyesiyle açılan söz ("قال أبو عيسى", Buhârî'de "قال أبو عبد الله";
bitişik yazılmış "عليهقال أبو عيسى" de, "فقال …" değil), Tirmizî'nin "قال هذا حديث / قال وهذا حديث" hükmü ve "وفي
الباب عن …" sözü, sondaki
karşılaştırma notu "لم يقل فلان …" (fulân senetteki bir râvi, notun ardında en çok 15 kelime). Metnin ortasına örülmüş
notlar ("زاد فلان", "قال فلان …") ayrılmaz: kesmek Peygamber'in sözünü de keser.
"""

from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from risale_mcp.normalize import search_words
from risale_mcp.paths import INTERIM_DIR, LIBRARY_DIR

KUTUB_DIR = LIBRARY_DIR / "hadis" / "kutub"
SOURCE_SPLIT = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik")
HOWS = ("kaynak", "isaret", "kural", "yok")

# Müellifin metinden sonraki yorumu (kaynak ayrımlı kitaplarda metnin içinde durur)
AUTHOR_COMMENT = re.compile(r"(?:^|\s)(?:قال أبو عيسى|قال أبو داود|قال أبو عبد الرحمن|قال أبو عبد الله|قال أبو إسحاق)")
GUILLEMET = re.compile(r"«([^«»]*)»")
NOTE_MARK = re.compile(r"«\s*\d+\s*»")                 # Şifâ'nın dipnot işareti «3»
VERDICT = re.compile(r"^\s*(?:هذا حديث|هذا إسناد|هذا الحديث|صحيح على شرط|على شرط|حديث صحيح|إسناده)")
MECMA_TAIL = re.compile(r"\s(?:رواه|رواهما|رواها|وقال الطبراني)\s")
# Kuralla ya da düzenle ayrılan metnin sonundaki derleyici sözü (râvi adı taşır, sahte benzerlik üretir)
TAIL = re.compile(r"«?\s*(?:هذا حديث|هذا إسناد|لم يروه عن|لم يرو هذا|لا يروى عن|لا يروى هذا|تفرد به|قلت: في هذا الإسناد"
                  r"|قال أبو عيسى|قال الحاكم|قال الشيخ)")
QUOTED = re.compile(r'"([^"]*)"')
PAREN = re.compile(r"\(([^()]*)\)")
# Câmi'ü's-Sağîr ve Kenz'in tahric kısaltmaları (ayraç ya da tırnak içinde, kitapların sonunda)
CODES = {"ق", "خ", "م", "د", "ت", "ن", "ه", "حم", "عم", "ك", "حب", "خز", "عو", "ص", "ش", "عب", "ع", "طب", "طس", "طص",
         "قط", "فر", "حل", "هب", "هق", "عد", "عق", "خط", "كر", "بز", "ض", "طك", "تخ", "هعن", "حمعن", "خد", "ابن", "الحكيم",
         "الديلمي", "البارودي", "ابو", "أبو", "الحاكم", "البيهقي", "الطبراني", "مالك", "سمويه", "ابن عساكر"}


def _norm(word: str) -> str:
    words = search_words(word)
    return words[0] if words else ""


CHAIN = {_norm(w) for w in ("حدثنا", "أخبرنا", "ثنا", "نا", "أنا", "أنبأنا", "أنبأ", "حدثني", "أخبرني", "سمعت", "عن",
                            "وعن", "وحدثنا", "وأخبرنا", "وحدثني", "حدثه", "أخبره", "سمع", "حدثناه", "أخبرناه", "وثنا",
                            "ح", "عنه", "عنها", "عنهما")}
SAY = {_norm(w) for w in ("قال", "قالت", "يقول", "تقول", "قالا", "أنه", "أنها", "يحدث", "يخبر")}
SALLA = [_norm(w) for w in ("صلى", "الله", "عليه", "وسلم")]
STOP_NAME = {_norm("أن"), _norm("رسول"), _norm("النبي")}
TOKEN = re.compile(r"[؀-ۿ]+")


@dataclass
class Split:
    how: str                                   # kaynak | isaret | kural | yok
    segments: list[str] = field(default_factory=list)
    reason: str = ""                           # ayrıntı: hangi işaret ya da kural


def _rule(text: str) -> tuple[int | None, str]:
    """Senedin kalıp kelimeleriyle metnin başladığı karakter; yalnız Peygambere geçişte güvenilir (yoksa None)."""
    toks = [(m.start(), _norm(m.group())) for m in TOKEN.finditer(text)]
    toks = [(s, w) for s, w in toks if w]
    last = None
    for i, (_, w) in enumerate(toks):
        if w in CHAIN:
            if last is not None and i - last > 9:          # zincir koptu
                break
            last = i
    if last is None:
        return None, "zincir yok"
    j = k = last + 1
    while k < min(len(toks), j + 9) and toks[k][1] not in SAY and toks[k][1] not in STOP_NAME:
        k += 1                                           # son râvinin adı
    seg = [w for _, w in toks[k:k + 12]]
    for n in range(len(seg) - 3):
        if seg[n:n + 4] == SALLA:
            m = k + n + 4
            while m < len(toks) and (toks[m][1] in SAY or toks[m][1] == _norm("وهو")):
                m += 1
            return (toks[m][0] if m < len(toks) else len(text)), "Peygambere geçiş"
    return None, "Peygambere geçiş yok"


OWN_COMMENT = {"bukhari": "أبو عبد الله", "muslim": "أبو إسحاق", "abudawud": "أبو داود", "tirmidhi": "أبو عيسى",
               "nasai": "أبو عبد الرحمن", "ibnmajah": "أبو عبد الله"}
_OWN = {b: re.compile(r"(?<!ف)قال " + k) for b, k in OWN_COMMENT.items()}
TIRMIDHI_VERDICT = re.compile(r"(?:^|\s)(?:قال و?هذا حديث|وفي الباب عن)")
NOT_SAID = re.compile(r"(?:^|\s)و?لم يقل\s+(\S+)")
NOTE_TAIL_MAX = 15


def _names(text: str) -> set[str]:
    out = set()
    for w in TOKEN.findall(text):
        out.add(w)
        if w.startswith("و"):
            out.add(w[1:])
    return out


def _note_cut(book: str, matn: str, isnad: str) -> int | None:
    """Matn'da kitap sahibinin sözünün başladığı yer (yoksa None). `isnad` notun râvi adlarının arandığı senet."""
    if book not in _OWN or not matn:
        return None
    cuts = [m.start() for m in _OWN[book].finditer(matn) if m.start() > 0][:1]
    if book == "tirmidhi" and (m := TIRMIDHI_VERDICT.search(matn)) and m.start() > 0:
        cuts.append(m.start())
    names = _names(isnad)
    for m in NOT_SAID.finditer(matn):
        if m.start() > 0 and len(m.group(1)) > 2 and len(matn[m.end():].split()) <= NOTE_TAIL_MAX \
                and m.group(1) in names:
            cuts.append(m.start())
            break
    cut = min(cuts) if cuts else None
    return cut if cut is not None and matn[:cut].strip() and matn[cut:].strip() else None


def collector_note(book: str, matn: str, isnad: str = "") -> tuple[str, str | None]:
    """(metin, kitap sahibinin sözü ya da None): baskının ayırdığı matn ve senedi."""
    cut = _note_cut(book, matn, isnad)
    return (matn, None) if cut is None else (matn[:cut].strip(), matn[cut:].strip())


HARAKA = re.compile(r"[ـً-ٰٟۖ-ۭ]")


def collector_note_text(book: str, text: str) -> tuple[str, str | None]:
    """Birleşik (senetli, harekeli olabilir) metinde aynı ayrım: Risale sunucusunun rivayet metni. Not yalnız senedin
    Peygamber'e geçtiği yerden (`_rule`) sonra aranır; geçiş bulunamazsa ayrılmaz (senet bölünmesin)."""
    if book not in _OWN or not text:
        return text, None
    keep = [i for i, ch in enumerate(text) if not HARAKA.match(ch)]
    plain = "".join(text[i] for i in keep)
    start, _ = _rule(plain)
    if start is None or start >= len(plain):
        return text, None
    cut = _note_cut(book, plain[start:], plain[:start])
    if cut is None:
        return text, None
    at = keep[start + cut]
    return text[:at].strip(), text[at:].strip()


def _guillemets(text: str) -> list[str]:
    return [s.strip() for s in GUILLEMET.findall(text) if s.strip() and not VERDICT.match(s)]


def _is_codes(span: str) -> bool:
    """Tahric kısaltması mı: "حم ق عن أنس", "هب عن قتادة", "د", "الديلمي عن أبي الدرداء"."""
    words = re.sub(r"[،,\-–.]", " ", span).split()
    if not words or len(words) > 14:
        return False
    head = words[:words.index("عن")] if "عن" in words else words
    return bool(head) and all(w in CODES or len(w) <= 2 for w in head) or (words[0] == "عن" and len(words) <= 6)


def _kenz(text: str) -> Split:
    """Kenz: söz, sonra tırnak içinde tahric ("حم ق عن أنس", "ابن جرير وأبو الحسين…"). Sondaki tırnak tahrictir; tek
    tırnak metnin başındaysa ve kısaltma değilse sözün kendisidir."""
    spans = list(QUOTED.finditer(text))
    cut = len(text)
    if len(spans) >= 2 or (spans and (spans[0].start() > 2 or _is_codes(spans[0].group(1)))):
        i = len(spans) - 1
        while i > 0 and _is_codes(spans[i - 1].group(1)):
            i -= 1
        cut = spans[i].start()
    body = text[:cut].strip()
    if not body:
        return Split("yok", [text], "tahric dışında söz yok")
    inner = [m.group(1) for m in QUOTED.finditer(body)]
    if inner and len(" ".join(inner).split()) >= 0.5 * len(body.split()):
        return Split("isaret", inner, "tırnak içi söz")      # "عن أبي قلابة قال: "…"" gibi
    return Split("isaret", [body.strip('"')], "tahricten önceki söz")


def _feyz(text: str) -> Split:
    lemma = []
    for m in PAREN.finditer(text):
        span = m.group(1).strip()
        if _is_codes(span):
            break
        lemma.append(span)
    if not lemma:
        return Split("yok", [text], "ayraç yok")
    return Split("isaret", [" ".join(lemma)], "şerhin ayraçları")


def _kesf(text: str) -> Split:
    m = PAREN.search(text)
    if not m or m.start() > 3:
        return Split("yok", [text], "ilk ayraç yok")
    return Split("isaret", [m.group(1).strip()], "ilk ayraç")


def _mecma_plain(text: str) -> Split | None:
    """«…» yoksa Mecma'nın düzeni: "وعن فلان قال: …. رواه …"."""
    m = re.match(r"\s*وعن\s+(.{1,80}?)\s(?:قال|قالت|أنه|أنها|أن)\b[:\s]", text)
    if not m:
        return None
    body = text[m.end():]
    tail = MECMA_TAIL.search(body)
    body = body[:tail.start()] if tail else body
    return Split("isaret", [body.strip()], "Mecma düzeni") if body.strip() else None


def _cut_tail(text: str) -> str:
    m = TAIL.search(text)
    return text[:m.start()].strip() if m and m.start() > 0 else text.strip()


def split_unit(book: str, h: dict) -> Split:
    s = _split(book, h)
    if s.how in ("kural", "isaret") and book not in ("kenz", "feyz", "kesfulhafa"):
        s.segments = [t for t in (_cut_tail(x) for x in s.segments) if t]
        if not s.segments:
            return Split("yok", [h.get("text") or ""], "kuyruktan başka söz yok")
    return s


def _split(book: str, h: dict) -> Split:
    text = h.get("text") or ""
    if book in SOURCE_SPLIT:
        matn = (h.get("matn") or "").strip()
        if h.get("isnad") and matn:
            matn, _ = collector_note(book, matn, h["isnad"])
            c = AUTHOR_COMMENT.search(matn)
            if c and c.start() > 0:
                matn = matn[:c.start()].strip()
            if matn.startswith("الله عليه وسلم"):         # baskı sınırı "صلى * الله عليه وسلم" arasına koymuş
                matn = matn[len("الله عليه وسلم"):].strip()
            return Split("kaynak", [matn], "baskı")
        return Split("yok", [text], "baskı ayırmamış")
    if book == "kenz":
        return _kenz(text)
    if book == "feyz":
        return _feyz(text)
    if book == "kesfulhafa":
        return _kesf(text)
    if book == "sifa":
        text = NOTE_MARK.sub(" ", text)
    spans = _guillemets(text)
    if spans:
        return Split("isaret", spans, "«…»")
    if book == "mecma" and (s := _mecma_plain(text)):
        return s
    start, why = _rule(text)
    if start is not None and text[start:].strip():
        body = text[start:]
        if book == "mecma" and (tail := MECMA_TAIL.search(body)):
            body = body[:tail.start()]
        return Split("kural", [body.strip()], why)
    return Split("yok", [text], why)


def books() -> list[tuple[str, list[dict]]]:
    from risale_mcp.hadis_db import ORDER
    out = []
    for key in ORDER:
        path = KUTUB_DIR / f"{key}.json"
        if path.exists():
            out.append((key, json.loads(path.read_text(encoding="utf-8"))["hadiths"]))
    return out


# ------------------------------------------------------------------ rapor

def _gold_check() -> dict:
    """Kural, kaynak ayrımlı yedi kitapta: baskının ayrımını gizleyip kuralı uygula, sınırı karşılaştır."""
    out = Counter()
    for key, hadiths in books():
        if key not in SOURCE_SPLIT:
            continue
        for h in hadiths:
            if not h.get("isnad") or not h.get("matn"):
                continue
            text = f"{h['isnad']} {h['matn']}"
            start, _ = _rule(text)
            out["n"] += 1
            if start is None:
                out["yok"] += 1
                continue
            gold = len(TOKEN.findall(h["isnad"]))
            got = len(TOKEN.findall(text[:start]))
            out["kural"] += 1
            out["leak4"] += got - gold <= -4
            out["near3"] += abs(got - gold) <= 3
    return dict(out)


def report() -> str:
    random.seed(7)
    lines = ["# E7.1 Senet ayırma raporu", "",
             "Üretildi: `uv run python -m risale_mcp.hadis_senet rapor`. Dayanaklar `hadis_senet.py` başında. Sınır yalnız "
             "eşleşmeye girer, araçların gösterdiği `isnad`/`matn` baskınındır.", "",
             "| Kitap | Rivayet | kaynak | isaret | kural | yok | yok payı |", "|---|---:|---:|---:|---:|---:|---:|"]
    samples = defaultdict(list)
    total = Counter()
    for key, hadiths in books():
        c = Counter()
        for h in hadiths:
            s = split_unit(key, h)
            c[s.how] += 1
            samples[(key, s.how)].append((h["id"], s))
        n = sum(c.values())
        total.update(c)
        lines.append(f"| {key} | {n} | {c['kaynak']} | {c['isaret']} | {c['kural']} | {c['yok']} | "
                     f"%{100 * c['yok'] / max(n, 1):.1f} |")
    n = sum(total.values())
    lines.append(f"| **toplam** | {n} | {total['kaynak']} | {total['isaret']} | {total['kural']} | {total['yok']} | "
                 f"%{100 * total['yok'] / n:.1f} |")
    g = _gold_check()
    lines += ["", "## Kuralın ölçümü (yedi kitap, baskının ayrımı gizlenerek)", "",
              f"{g['n']} rivayet; kural {g['kural']}'inde (%{100 * g['kural'] / g['n']:.1f}) Peygambere geçişte durdu, "
              f"öbürleri `yok` olurdu. Durduğu yerlerde senetten 4+ kelime sızıntı {g['leak4']} "
              f"(%{100 * g['leak4'] / max(g['kural'], 1):.1f}), sınır ±3 kelimede {g['near3']} "
              f"(%{100 * g['near3'] / max(g['kural'], 1):.1f}). Kayıpların çoğu alışkanlık farkıdır: baskı \"أن النبي ﷺ "
              "كان…\" kısmını metne, kural senede sayar; eşleşmeyi etkilemez.", "",
              "## Örnekler (kitap ve dayanak başına en çok 3, rastgele)", ""]
    for (key, how), items in samples.items():
        if how == "kaynak":
            continue
        lines.append(f"### {key} · {how} ({len(items)})")
        for uid, s in random.sample(items, min(3, len(items))):
            seg = " ‖ ".join(s.segments)
            lines.append(f"- `{uid}` ({s.reason}): {seg[:220]}{'…' if len(seg) > 220 else ''}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    if sys.argv[1:2] == ["rapor"]:
        path = INTERIM_DIR / "hadis" / "e7-senet.md"
        path.write_text(report() + "\n", encoding="utf-8")
        print(path)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
