"""S43 (kullanıcının kararları, 2027-01-02): okuyucunun üzerinde çalıştığı metin sohbette modelin önünde durur. İki katman:
okunan yer (Risale'nin bir bölümü, `find`) ve masadaki metinler (bütün kütüphaneler, `cited`).

Sebep: konuşmanın geçmişine yalnız soru, cevap ve okuma notu girer, araç sonuçları girmez. Model her devam sorusunda
yerini yeniden arayıp aynı bölümü baştan okuyordu (kullanıcının Sonnet konuşmasında sekiz sorunun sekizinde), bölümün
ilerisini de bilmiyordu. Okuyucunun gördüğü iki şey: bekleme ve modelin metni unutmuş gibi davranması.

- **Yer** (`find`) konuşmanın kaydından çıkarılır, ayrıca saklanmaz ve modele sorulmaz: bir cevabın yeri, hem okunmuş hem
  en çok alıntılanmış Risale bölümüdür. Okuyucu sorusunda yerini söylediyse (`named`: okuduğunu söyler, bölümün adını
  ya da metninden bir parçayı yazar) hemen, söylemediyse iki cevap üst üste aynı bölüme dayanınca tutulur. Aynı eserde
  başka bölüme geçince değişir. Başka eserden tek alıntı değiştirmez. Öbür kütüphanelerin yeri tutulmaz (şimdilik).
- **Bölüm** (`container`): alıntılanan yeri içine alan, `WORDS` kelimeyi aşmayan en geniş bölüm (Bakara 7'nin tamamı
  2.720 kelime). Yerin kendisi daha uzunsa kaldığı yerin çevresi (`window`), ağırlığı ileride.
- **Metin** (`render`) sade biçimdedir: bölüm başlığı ve kimliği, altında cümle numaraları. Aracın sonucundaki gibi
  kimliği her cümlede tekrarlamaz (Bakara 7'nin ikinci mukaddimesi araçta 32 bin karakter, burada yarısından az).
- **Harita** (`outline_map`): bölümün alt bölümleri (uzunluğu, ilk cümlesinin başı), uzun alt bölümde paragraf başları ve
  bölümden sonra gelen yer.
- Not konuşmanın en başına konur (`prompt`): yer değişmedikçe istemin başı aynı kalır, sağlayıcının önbelleği tutar.
- Denetimde bu metin okunmuş sayılır (`Place.call`: `read_section` sonucu biçiminde), turun kaydına `page_text(…)`
  satırıyla girer (`Place.line`); yer bulunurken bu satır okuma sayılır.

**Masadaki metinler** (S43.4, `cited`): bölüm okumayan, tek bir hadisi, âyeti ya da parçayı derinleştiren okuyucu için. Son
`DESK_TURNS` cevabın kaynak gösterdiği metinler (okunan her şey değil), en yeni cevaptan başlayarak `DESK` karaktere
kadar. Burada yalnız hangi araçla alınacakları seçilir, metni `sohbet.Chat._desk` kütüphanelerin kendi okuma araçlarıyla
getirir (hadiste kaydın tamamı: sened, dereceler, şerh notları). İki cevap boyunca anılmayan düşer. Her soruda değiştiği
için sorunun önüne konur (baştaki bölüm metninin önbelleğini bozmaz). Okunan yerin içindeki kaynak ayrıca konmaz.
"""

import json
import re
from dataclasses import dataclass

from risale_mcp.normalize import search_words

WORDS = 3000                # verilen metnin üst sınırı
BEFORE = 600                # sığmayan bölümde kaldığı yerden önceki kelimeler
MARGIN = 500                # pencerenin sonuna bu kadar kelime kalınca pencere ilerler
MAP_LINES = 60              # haritanın en çok satırı
LONG_SECTION = 20           # bu kadar cümleyi aşan alt bölümde paragraf başları da yazılır
OPENING = 12                # haritadaki ilk cümlenin kelimesi
NEXT_LINES = 8              # bölümden sonra gelen yerin en çok satırı

TOOL = "page_text"
_MARK = re.compile(r"\[\[\s*([^\[\]\s]+?)\s*\]\]")
_TAIL = re.compile(r"(?:/[cp]\d{3,}(?:/[hs]\d+(?:/c\d{3,})?)?|/[hs]\d+/c\d{3,})$")     # başlığın hâşiyesi de
_READ = re.compile(r"^(?:risale_)?(?:(?:read_section|page_text)\(section=|(?:get_passage|page_text)\(id=)([^,)\s]+)")
_FOREIGN = ("tefsir:", "hadis:", "klasik:", "kuran:", "quran:")
# okuyucu okuduğunu söylüyor ("okuma yardımcımsın", "şu yerindeyim", "devam edelim", "I'm reading")
_READING = re.compile(r"\b(oku(?:yor|ma|rken|duğum|dum|yalım)|kaldı[mğk]|\w+(?:deyim|dayım|deyiz|dayız|teyim|tayım)\b"
                      r"|devam\b|sıradaki|i'?m (?:at|reading|on)\b|(?:am|are|was) reading|continue|next (?:part|section))",
                      re.IGNORECASE)
_GENERIC = frozenset(search_words("ayetin tefsiri suresi sure bir ve ile the of eser bölüm kısım"))
_ORDINALS = ("", "birinci", "ikinci", "ucuncu", "dorduncu", "besinci", "altinci", "yedinci", "sekizinci", "dokuzuncu")
_TENS = ("", "on", "yirmi", "otuz", "kirk", "elli")
_ORDINAL_TENS = ("", "onuncu", "yirminci", "otuzuncu", "kirkinci", "ellinci")


@dataclass(frozen=True)
class Place:
    section: str            # bölümün kimliği
    ref: str
    cursor: str | None      # pencerenin ilk paragrafı; bölümün tamamı verildiyse None
    text: str               # modele giden metin ve harita
    result: str             # aynı metin `read_section` sonucu biçiminde (denetim için)
    whole: bool

    @property
    def call(self) -> tuple[str, dict, str, bool]:
        return "read_section", {"section": self.section}, self.result, False

    @property
    def line(self) -> str:
        return f"{TOOL}(section={self.section})"


# ------------------------------------------------------------------ yeri bulma

def _risale(ident: str) -> str | None:
    ident = ident.removeprefix("risale:")
    return None if ident.startswith(_FOREIGN) or "/" not in ident else ident.split("..")[0]


def inside(ident: str, section: str) -> bool:
    """Kaynağın kimliği (`risale:` önekiyle de, aralık da) bölümün içinde mi."""
    return bool(place := _risale(ident)) and _inside(place, section)


def _inside(place: str, section: str) -> bool:
    return place == section or place.startswith(section + "/")


class _Finder:
    def __init__(self, library) -> None:
        self.library = library
        self._containers: dict[str, str | None] = {}

    def words(self, node) -> int:
        row = self.library.conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN p.text IS NULL THEN 50 ELSE"            # mecmuada metin ana ciltte (`read_section`)
            " LENGTH(p.text) - LENGTH(REPLACE(p.text, ' ', '')) + 1 END), 0) AS n FROM paragraphs p"
            " JOIN nodes n ON n.id = p.node_id WHERE n.work = ? AND n.ord BETWEEN ? AND ?",
            (node["work"], node["ord"], node["last_ord"])).fetchone()
        return row["n"]

    def node(self, place: str):
        try:
            return self.library._node(_TAIL.sub("", place))
        except Exception:               # eski ya da yanlış kimlik: yer sayılmaz
            return None

    def container(self, place: str) -> str | None:
        """Yeri içine alan, `WORDS`'ü aşmayan en geniş bölüm; yerin kendisi aşıyorsa kendisi."""
        section = _TAIL.sub("", place)
        if section not in self._containers:
            node = best = self.node(section)
            while node is not None:
                if node["id"] != best["id"] and self.words(node) > WORDS:
                    break
                best = node
                node = self.node(node["parent_id"]) if node["parent_id"] else None
            self._containers[section] = best["id"] if best is not None else None
        return self._containers[section]

    def leading(self, turn: dict, current: str | None) -> tuple[str, str] | None:
        """Cevabın yeri: (bölüm, son alıntılanan yer). Hem okunmuş hem en çok alıntılanmış olan; eşitlikte bugünkü."""
        read = [_TAIL.sub("", m[1].removeprefix("risale:").split("..")[0]) for c in turn.get("r") or []
                if isinstance(c, str) and not c.endswith("-> error") and (m := _READ.match(c))]
        cited: dict[str, list[str]] = {}
        for ident in _MARK.findall(str(turn.get("a") or "")):
            if (place := _risale(ident)) and (section := self.container(place)):
                cited.setdefault(section, []).append(place)
        cited = {s: places for s, places in cited.items()
                 if s == current or any(_inside(r, s) or _inside(s, r) for r in read)}
        if not cited:
            return None
        best = max(cited, key=lambda s: (len(cited[s]), s == current))
        return best, cited[best][-1]


def _forms(title: str) -> list[set[str]]:
    """Başlığın ayırt edici kelimeleri, her biri sorudaki yazılışlarıyla ("7. Âyetin Tefsiri" -> {7, yedinci})."""
    out = []
    words = search_words(title)
    i = 0
    while i < len(words):
        word = words[i]
        unit = next((n for n, o in enumerate(_ORDINALS) if o and word.startswith(o)), 0)
        number = (int(word) if word.isdigit() else unit if unit
                  else next((10 * n for n, o in enumerate(_ORDINAL_TENS) if o and word.startswith(o)), 0))
        if word in _TENS and i + 1 < len(words) and (
                unit := next((n for n, o in enumerate(_ORDINALS) if o and words[i + 1].startswith(o)), 0)):
            number, i = 10 * _TENS.index(word) + unit, i + 1        # "on birinci", "yirmi üçüncü"
        if number:
            tens, unit = divmod(number, 10)
            spelled = (_ORDINAL_TENS[tens] if tens < len(_ORDINAL_TENS) and not unit
                       else (_TENS[tens] + " " if 0 < tens < len(_TENS) else "") + _ORDINALS[unit])
            out.append({str(number), spelled.strip()})
        elif word not in _GENERIC:
            out.append({word})
        i += 1
    return out


def named(question: str, library, section: str, place: str) -> bool:
    """Okuyucu yerini söyledi mi: okuduğunu söyler, bölümün adını ya da metninden art arda beş kelime yazar."""
    if _READING.search(question or ""):
        return True
    asked = f" {' '.join(search_words(question or ''))} "

    def has(forms: set[str]) -> bool:
        return any(f" {f}" in asked if not f.isdigit() else f" {f} " in asked for f in forms)

    try:
        titles = library._node(_TAIL.sub("", place))["ref"].split(" › ")[1:]      # eserin adı yetmez
    except Exception:
        return False
    for title in titles:
        forms = _forms(title)
        if forms and all(has(f) for f in forms) and (len(forms) > 1 or len(titles) == 1 or len(search_words(title)) > 1):
            return True
    words = asked.split()
    if len(words) < 5:
        return False
    node = library._node(section)
    text = " ".join(" ".join(search_words(r["text"])) for r in library.conn.execute(
        "SELECT p.text FROM paragraphs p JOIN nodes n ON n.id = p.node_id WHERE n.work = ? AND n.ord BETWEEN ? AND ?"
        " AND p.text IS NOT NULL ORDER BY p.ord", (node["work"], node["ord"], node["last_ord"])))
    return any(f" {' '.join(words[i:i + 5])} " in f" {text} " for i in range(len(words) - 4))


def locate(history: list[dict] | None, library) -> tuple[str, str | None] | None:
    """(bölüm, pencerenin ilk paragrafı) ya da None. Kayıt baştan oynatılır: aynı geçmiş hep aynı yeri verir."""
    finder = _Finder(library)
    current, waiting, cursor = None, None, None
    for turn in history or []:
        if not isinstance(turn, dict) or not (found := finder.leading(turn, current)):
            continue
        section, place = found
        if section != current:
            same_work = current is not None and current.split("/")[0] == section.split("/")[0]
            if not (same_work or waiting == section or turn.get("place")
                    or named(str(turn.get("q") or ""), library, section, place)):
                waiting = section
                continue
            current, cursor = section, None
        waiting = None
        cursor = window(finder, current, place, cursor)
    return (current, cursor) if current else None


def window(finder: _Finder, section: str, place: str, cursor: str | None) -> str | None:
    """Sığmayan bölümde verilecek ilk paragraf. Yer pencerenin içindeyse ve sonuna yakın değilse pencere oynamaz."""
    node = finder.node(section)
    if finder.words(node) <= WORDS:
        return None
    rows = finder.library.conn.execute(
        "SELECT p.id, p.node_id, p.text FROM paragraphs p JOIN nodes n ON n.id = p.node_id WHERE n.work = ?"
        " AND n.ord BETWEEN ? AND ? ORDER BY p.ord", (node["work"], node["ord"], node["last_ord"])).fetchall()
    sizes = [len((r["text"] or "").split()) or 50 for r in rows]
    found = finder.library.conn.execute("SELECT paragraph_id FROM sentences WHERE id = ?", (place,)).fetchone()
    at = next((i for i, r in enumerate(rows) if found and r["id"] == found["paragraph_id"]), None)
    if at is None:
        at = next((i for i, r in enumerate(rows) if _inside(r["node_id"], _TAIL.sub("", place))), 0)
    if cursor is not None:
        first = next((i for i, r in enumerate(rows) if r["id"] == cursor), None)
        if first is not None and first <= at and sum(sizes[first:at + 1]) <= WORDS - MARGIN:
            return cursor
    start, before = at, 0
    while start > 0 and before + sizes[start - 1] <= BEFORE:
        start -= 1
        before += sizes[start]
    return rows[start]["id"]


# ------------------------------------------------------------------ metin ve harita

def _details(part: dict, several: bool) -> str:
    """Arapça parçanın kaynağı ve nâşirin meali; birden çok parçada hangisi olduğu ilk kelimeleriyle."""
    info = {k: v for k, v in part.items() if k not in ("text", "start", "end")}
    if several:
        info = {"begins": " ".join(str(part.get("text") or "").split()[:4]), **info}
    return json.dumps(info, ensure_ascii=False, separators=(", ", ": "))


def render(items: list[dict]) -> str:
    """`read_section`'ın öğeleri sade metin olarak: başlıkta tam kimlik, cümlede yalnız numarası."""
    lines, section = [], ""
    for item in items:
        if "title" in item:
            section = item["section"]
            lines += ["", f"## {item['title']}" + (f" ({item['subtitle']})" if item.get("subtitle") else "")
                      + f" <{section}>"]
            continue
        if "gap" in item:
            lines.append(f"(gap: {item['gap']})")
            continue
        sentences = item.get("sentences") or []
        if sentences and not sentences[0]["id"].startswith(section + "/"):        # mecmuada metin ana ciltte
            section = _TAIL.sub("", sentences[0]["id"])
            lines.append(f"<{section}>")
        if item.get("commentary_by"):
            lines.append(f"(commentary by {item['commentary_by']})")
        lines += [f"{s['id'].removeprefix(section + '/')}: {s['text']}" for s in sentences]
        arabic = item.get("arabic") or []
        lines += [f"  (Arabic: {_details(a, len(arabic) > 1)})" for a in arabic
                  if set(a) - {"text", "start", "end", "kind"}]
    return "\n".join(lines).strip()


def _opening(text: str) -> str:
    words = text.split()
    return " ".join(words[:OPENING]) + ("…" if len(words) > OPENING else "")


def _map_lines(library, node, paragraphs: bool) -> list[str]:
    nodes = library.conn.execute("SELECT * FROM nodes WHERE work = ? AND ord BETWEEN ? AND ? ORDER BY ord",
                                 (node["work"], node["ord"], node["last_ord"])).fetchall()
    out = []
    for n in nodes:
        rows = library.conn.execute("SELECT id, paragraph_id, text FROM sentences WHERE node_id = ? AND hasiye = 0"
                                    " ORDER BY seq", (n["id"],)).fetchall()
        depth = "  " * (n["depth"] - node["depth"])
        out.append(f"{depth}- {n['title']} <{n['id']}>" + (f", {len(rows)} sentences: {_opening(rows[0]['text'])}"
                                                           if rows else ""))
        if paragraphs and len(rows) > LONG_SECTION:
            heads, last = [], None
            for r in rows:
                if r["paragraph_id"] != last:
                    heads.append(r)
                    last = r["paragraph_id"]
            step = -(-len(heads) // 20)
            out += [f"{depth}  - {r['id'].rsplit('/', 1)[1]}: {_opening(r['text'])}" for r in heads[1::step]]
    return out


def outline_map(library, section: str) -> str:
    """Bölümün haritası ve ardından gelen bölümün başı."""
    node = library._node(section)
    lines = _map_lines(library, node, True)
    if len(lines) > MAP_LINES:                  # önce paragraf başları, sonra derin başlıklar düşer
        lines = _map_lines(library, node, False)
    if len(lines) > MAP_LINES:
        lines = lines[:MAP_LINES] + [f"  (… {len(lines) - MAP_LINES} more subsections; get the outline if needed)"]
    after = library.conn.execute("SELECT * FROM nodes WHERE work = ? AND ord = ?",
                                 (node["work"], node["last_ord"] + 1)).fetchone()
    if after:
        following = _map_lines(library, after, False)
        lines += ["What comes after it:"] + following[:NEXT_LINES]
    return "\n".join(lines)


NOTE = ("[Page note, not the reader's words: the place the reader is studying. The page put its text here, so you have "
        "it in front of you through the whole conversation: {ref}{part}. A sentence's id is its section's id (in <>), a "
        "slash and its number: <{section}> and c001 make [[{section}/c001]].\n\n{text}\n\nMap of the place:\n{map}\n]")
REMINDER = ("the text of the place the reader is studying, {ref}{part}, is at the top of this conversation and counts as "
            "read: do not search for it or read it again. To connect it with other places and works, keep searching "
            "and reading as usual.")


def find(history: list[dict] | None, library) -> Place | None:
    """Konuşmanın okunan yeri, modele verilecek metniyle; yoksa None (ilk soru, genel soru, öbür kütüphaneler)."""
    if not (found := locate(history, library)):
        return None
    section, cursor = found
    data = library.read_section(section, cursor, WORDS, None)
    coverage = data.get("coverage")
    whole = coverage is None and not data.get("next_cursor") and cursor is None
    part = "" if whole else f" (sentences {coverage['sentences']} of {coverage['of']})" if coverage else " (a part of it)"
    text = NOTE.format(ref=data["ref"], part=part, section=section, text=render(data["items"]),
                       map=outline_map(library, section))
    return Place(section, data["ref"] + part, cursor, text, json.dumps(data, ensure_ascii=False), whole)


def reminder(place: Place) -> str:
    return REMINDER.format(ref=place.ref, part="")


# ------------------------------------------------------------------ masadaki metinler (S43.4)

DESK = 8000                 # karakter, modele giden biçimiyle
DESK_TURNS = 2              # son kaç cevabın kaynakları
DESK_TRIES = 8              # en çok bu kadar metin istenir (sığmayan atlanır)
_VERSE = re.compile(r"^kuran:(\d{1,3}):(\d{1,3})(?:[-–](\d{1,3}))?$")
_UNIT = re.compile(r"^(.+/)([cp])(\d{3,})(?:\.\.(?:.*/)?[cp](\d{3,}))?$")
# her kayıtta aynı olan açıklamalar ve sened ile metnin birleşiği: masada yer tutmasın
_DESK_DROPPED = ("note", "parallels_note", "in_risale_note")

DESK_NOTE = ("[Page note, not the reader's words: the texts your last answers cited, as the tools return them. They count "
             "as read: do not read them again when the question is about them. For anything they do not hold (other reports, "
             "commentaries, other works) keep searching and reading as usual.\n{texts}\n]")


@dataclass(frozen=True)
class Cited:
    tool: str               # iç araç adı ("hadis_get_hadith", "get_passage")
    args: dict
    ident: str              # işaretteki gibi, kütüphane önekiyle

    @property
    def line(self) -> str:
        return f"{TOOL}(id={self.ident})"


def cited(history: list[dict] | None, section: str | None = None) -> list[Cited]:
    """Masaya konacak metinler, öncelik sırasıyla. `section`: okunan yer (içindekiler zaten modelin önünde)."""
    order: list[str] = []               # bölüm + birim ("klasik:ihya/k21/1/|p") ya da kimliğin kendisi
    spans: dict[str, list[list[int]]] = {}
    for turn in reversed([t for t in history or [] if isinstance(t, dict)][-DESK_TURNS:]):
        for ident in _MARK.findall(str(turn.get("a") or "")):
            ident = ident.removeprefix("risale:")
            if section and inside(ident, section):
                continue
            if ident.startswith("hadis:") or _VERSE.match(ident):
                key = ident
            elif m := _UNIT.match(ident):
                key = f"{m[1]}|{m[2]}"
                first = int(m[3])
                spans.setdefault(key, []).append([first, max(first, int(m[4] or first))])
            else:                       # bölümün kendisine verilen işaret: hangi cümle olduğu belli değil
                continue
            if key not in order:
                order.append(key)
    out = []
    for key in order:
        if verse := _VERSE.match(key):
            args = {"sura": verse[1], "ayah": int(verse[2]), **({"end": int(verse[3])} if verse[3] else {})}
            out.append(Cited("get_ayah", args, key))
            continue
        if key.startswith("hadis:"):
            out.append(Cited("hadis_get_hadith", {"id": key.removeprefix("hadis:")}, key))
            continue
        base, unit = key.split("|")
        library, _, _ = base.partition(":") if base.startswith(_FOREIGN) else ("", "", "")
        merged: list[list[int]] = []
        for a, b in sorted(spans[key]):
            if merged and a <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        for a, b in merged:
            ident = f"{base}{unit}{a:03d}" + (f"..{unit}{b:03d}" if b > a else "")
            out.append(Cited(f"{library}_get_passage" if library else "get_passage",
                             {"id": ident.removeprefix(f"{library}:") if library else ident, "context": 0}, ident))
    return out[:DESK_TRIES]


def covers(item: Cited, ident: str) -> bool:
    """Cevabın kaynağı (`risale:` öneki ve aralık olabilir) masadaki bu metinde mi."""
    ident = ident.removeprefix("risale:")
    if ident == item.ident:
        return True
    a, b = _UNIT.match(item.ident), _UNIT.match(ident)
    return bool(a and b and a[1] == b[1] and a[2] == b[2]
                and int(a[3]) <= int(b[3]) <= int(a[4] or a[3]))


def slim(result: str) -> str:
    """Masaya konacak sonuç: her kayıtta tekrarlanan açıklamalar ve ikinci kez yazılan metin olmadan."""
    try:
        data = json.loads(result)
    except ValueError:
        return result
    if not isinstance(data, dict):
        return result
    dropped = _DESK_DROPPED + (("text",) if data.get("isnad") and data.get("matn") else ())
    return json.dumps({k: v for k, v in data.items() if k not in dropped}, ensure_ascii=False, separators=(",", ":"))


def fit(texts: list[tuple[Cited, str]]) -> list[tuple[Cited, str]]:
    """Bütçeye sığanlar, sırayla; sığmayan atlanır, sonraki daha kısaysa girer."""
    out, size = [], 0
    for item, text in texts:
        if size + len(text) <= DESK:
            out.append((item, text))
            size += len(text)
    return out
