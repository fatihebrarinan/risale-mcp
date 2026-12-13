"""Atıf denetimi: metindeki "Eser › Bölüm › “ilk kelimeler…”" atıflarını veritabanında bulur.

İki iş vardır:
- `CitationChecker.sources`: `cite` aracı. Model cevabı yazmadan önce dayandığı cümlelerin kimliklerini
  ve alıntıladığı sözleri verir; her biri için kullanıcıya gösterilecek tam atıf (`cite_as`) ve
  kaynakça satırı döner, alıntı o cümlelerde yoksa asıl yeri gösterilir. Önceden model cevabın
  tamamını `verify_citations`'a gönderiyordu: cevabı taslak olarak ve sonra yeniden yazmak (2026-10-28
  kullanım kaydında çoğu kez üç denetimle) asıl gecikmeydi. Alıntısız, yalnız kimlikli bir sürüm
  (2026-10-29) claude.ai'de beklenen hızı getirmedi; kullanıcı alıntı denetimini geri istedi.
- `CitationChecker.check`: yazılmış bir cevaptaki atıfları bulur ve denetler (altın soru raporu,
  `golden.py`). Aşağıdaki kurallar bunundur.

Cevaplar kaynakçalı yazılabilir: alıntı bloğunun sonundaki "[1]" işareti, cevabın sonundaki
"[1] Eser › … › “ilk kelimeler”" satırına bağlanır.

Bir satırda birden çok atıf, atıflardan önce ve sonra düz yazı olabilir. Satır `›` işaretlerinden
parçalara bölünür ve soldan sağa yürünür:
- Atfın başı bir parçanın son kelimeleridir ("Bu temsil Sözler" → "Sözler"); en uzun uyan son
  kelimeler alınır. Eser adı yazılmamış olabilir ("Onuncu Söz › …"). "…" ya da "aynı yer" bir
  önceki atfın bölümüdür.
- Sonraki her parça bir alt bölümdür. Parça başlıktan sonra düz yazıyla sürebilir
  ("Dördüncü Söz'de geçer."); atıf o başlıkta biter, sonraki atıf aynı parçanın sonunda başlayabilir.
- Atıf bir alıntıyla (“…”, "…") ya da cümle numarasıyla ("32. cümle", ardından "› Hâşiye › 2. cümle")
  biter. Tırnak içinde bir başlık ya da alt başlık yazılmışsa atıf o bölümdür.
- Ardışık cümleler tek atıfla verilebilir: “ilk kelimeler…” ile başlayan 4 cümle (ya da "› 4.–7. cümle").
  Aralık en çok `MAX_CITED` cümledir ve bölümün içinde kalır.

Atfın hemen önünde ya da ardında (aradaki boş satırlar sayılmaz) bir alıntı bloğu (`> "…"`) varsa,
bloğun atfın kapsadığı cümlelerde geçtiği de denetlenir; "…" ile atlanan yerler serbesttir. Blok
"[n]" işaretiyle bitiyorsa komşu atfa değil, kaynakçadaki n numaralı atfa bağlanır.

Başlıklar basılı adla, içindekiler adıyla ya da tür ve numarayla eşleşir ("İkinci Makam" =
"Yirminci Söz’ün İkinci Makamı"); ekli yazılış da olur ("Dördüncü Söz'de"). Ara başlıklar atlanmış
olabilir ("Onuncu Söz › Dokuzuncu Hakikat"). Böyle bulunan atıf geçerlidir ama tam yolu yazılmamıştır
(`exact` yanlış); araç modele tam yolu verir.

Aynı yol birden çok bölüme uyabilir ("Birinci Mebhas"). Alıntı varsa geçtiği bölüm seçilir. Yoksa
sırasıyla bir önceki atfa yakın olan, ana ciltteki ve başlık ağacında daha üstteki bölüm; yine
ayrılamazsa atıf belirsizdir.
"""

import re
import sqlite3
import threading
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field

from risale_mcp import cite_dili
from risale_mcp.catalog import Group
from risale_mcp.headings import parse_heading
from risale_mcp.library import INDEX_NOTE, MAX_CITED, REF_SEP, Library, LibraryError, cite, opening, unit_word
from risale_mcp.normalize import parse_ordinal, search_words

MAX_TITLE_WORDS = 12        # bir başlık en çok bu kadar kelime sayılır
MAX_HEADING_WORDS = 7       # bulunamayan bölüm adı sayılacak parçanın üst sınırı
NUMBERED_WORDS = 5          # tür ve numarayla eşleşen başlığın üst sınırı ("Otuzuncu Lem'anın Beşinci Nüktesi")
SKIPPED_LEVELS = 3          # yolda atlanabilecek ara başlık sayısı
PHRASE_WORDS = 6            # alıntının aramada kullanılan ilk kelimeleri
ELSEWHERE = 3               # bölümde bulunamayan alıntının başka yerde gösterilen en çok geçişi
GROUP_RANK = {Group.ANA_CILT: 0, Group.ESKI_SAID: 1, Group.MECMUA: 2, Group.HIZB: 3, Group.OSMANLICA: 4}

_QUOTED = (re.compile(r'^"\s*(.+?)\s*(?:…|\.\.\.)?\s*"'), re.compile(r"^[“«]\s*(.+?)\s*(?:…|\.\.\.)?\s*[”»]"))
_SENTENCE_NO = re.compile(r"^(\d+)\.(?:\s*[–-]\s*(\d+)\.)?\s*cümle\b", re.IGNORECASE)   # "32. cümle", "4.–7. cümle"
_RANGE = re.compile(r"^[\s…]*ile\s+başlayan\s+(\d+)\s+cümle", re.IGNORECASE)
# İç içe tırnaklı ilk kelimeler (“İşte, “kadere ve kazâya…” ile başlayan 2 cümle): alıntı aralığın önündeki tırnakta biter.
_LATER_CLOSE = re.compile(r"\s*(?:…|\.\.\.)?\s*[”\"»](?=[\s…]*ile\s+başlayan\s+\d+\s+cümle)", re.IGNORECASE)
_HASIYE = re.compile(r"^(?:Hâşiye|Şerh)(?:\s+(\d+))?$", re.IGNORECASE)
_SUFFIX = re.compile(r"['’][^\W\d_]+$")                 # "Söz'de" -> "Söz"
_MARKUP = re.compile(r"[*_`#>]+")
_EDGE = " \t-–—:;,.…()[]"
_ELLIPSIS = ("…", "...")
_SAME_PLACE = ("aynı yer", "aynı bölüm")                # ve boş baş ("(› …", "… › …"): bir önceki atfın bölümü
_PARENTHETICAL = re.compile(r"\s*\([^)]*\)$")            # "Mu'cizât‑ı Ahmediye (asm)"
_ENTRY = re.compile(r"^\s*(?:[-*]\s*)?\[(\d+)\]")          # kaynakça satırı: "[1] Sözler › …"
_MARKERS = re.compile(r"((?:\s*\[\d+(?:\s*[,–-]\s*\d+)*\])+)\s*$")   # bloğun sonundaki "[1]", "[1][2]", "[1, 2]"


# Baskının dipnot işaretleri ("المنارة (9) الشرقية", "بباب لد «2»", "[44]كذا"): karşılaştırmada iki tarafta da yok
# sayılır; model alıntıda onları atlayınca alıntı bulunamıyordu (İbn Kesîr, 2026-11-07). Metin değişmez.
_NOTE_MARK = re.compile(r"[(«\[]\s*[0-9٠-٩]{1,3}\s*[)»\]]")


# B20 Tur 1: baskının Arapçayı Latin harfli kelimeye bitişik yazdığı yer ("اللّٰهِkılıncı") iki kelime sayılır
_SCRIPT_SEAM = re.compile(r"(?<=[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff])(?=[^\W\d_\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff])"
                          r"|(?<=[^\W\d_\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff])(?=[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff])")


def _key(text: str) -> str:
    return " ".join(search_words(_SCRIPT_SEAM.sub(" ", _NOTE_MARK.sub(" ", text))))


def _clean(text: str) -> str:
    return _MARKUP.sub("", text).strip(_EDGE)


def _opening(sentence: sqlite3.Row) -> str:
    return opening(sentence["incipit"], sentence["text"])


def _quote(segment: str) -> tuple[str, str] | None:
    """Parçanın başındaki alıntı ve ardından gelen metin."""
    text = _MARKUP.sub("", segment).strip(" :–—(")
    for pattern in _QUOTED:
        if m := pattern.match(text):
            rest = text[m.end():]
            if not _RANGE.match(rest) and (later := _LATER_CLOSE.search(rest)):
                return text[1:m.end() + later.start()].strip(), rest[later.end():]
            return m[1], rest
    return None


def _quote_text(segment: str) -> str | None:
    return found[0] if (found := _quote(segment)) else None


@dataclass(frozen=True)
class _Title:
    """Yazılmış bir başlık: karşılaştırma anahtarları, (sıra sayısıyla başlıyorsa) tür ve numarası,
    "…" ile kısaltılmışsa başlığın başı olduğu."""
    keys: frozenset[str]
    heading: tuple[str, int] | None
    truncated: bool = False

    @classmethod
    def of(cls, text: str, truncated: bool = False) -> "_Title":
        text = _clean(text)
        bare = _SUFFIX.sub("", text)
        keys = frozenset(k for k in (_key(text), _key(bare)) if k)
        words = bare.split()
        heading = None
        if words and len(words) <= NUMBERED_WORDS and not re.search(r"[.!?;]", bare) and (
                parse_ordinal(words[0]) is not None or len(words) > 1 and parse_ordinal(words[0] + words[1]) is not None):
            info = parse_heading(bare)
            if info.type and info.number is not None:
                heading = (info.type, info.number)
        return cls(keys, heading, truncated and any(len(k.split()) > 1 for k in keys))


@dataclass(frozen=True)
class _Node:
    id: str
    work: str
    parent: str | None
    ord: int
    last_ord: int
    depth: int
    ref: str
    keys: frozenset[str]            # basılı başlık ve içindekiler adı
    subtitle: str | None
    heading: tuple[str, int] | None
    rank: int                       # eserin grubu: ana ciltler önce

    def matches(self, title: _Title) -> bool:
        if title.truncated:
            return any(k.startswith(t) for k in self.keys for t in title.keys)
        return bool(self.keys & title.keys) or title.heading is not None and title.heading == self.heading


@dataclass
class Citation:
    """Bir atfın sonucu. `status`:
    - ok: cümle bulundu (alıntı cümlenin başı ya da numarası doğru)
    - section: bölüm var, denetlenecek alıntı yok
    - mid_sentence: alıntı bölümde var ama bir cümlenin başı değil
    - quote_not_found: bölüm var, alıntı yok (`elsewhere`: alıntının geçtiği yerler)
    - no_such_sentence: bölümde o numarada cümle yok
    - unknown_section: yola uyan bölüm yok (`missing`; `node` varsa ondan sonrası bulunamadı)
    - ambiguous: yol birden çok bölüme uyuyor (`candidates`)
    - range_too_long: ardışık cümle atfı `MAX_CITED`'den uzun
    - range_past_section: aralık bölümün sonunu aşıyor (`covered`: bölümde kalan cümleler)
    Yanındaki alıntı bloğu atfın cümlelerinde yoksa `block_ok` yanlıştır."""
    written: str                         # atfın metindeki hâli
    status: str
    node: str | None = None
    ref: str | None = None               # bölümün tam yolu
    exact: bool = True                   # yol tam olarak yazılmış mı
    quote: str | None = None
    number: int | None = None
    sentence: str | None = None          # bulunan cümle
    opening: str | None = None           # cümlenin ilk kelimeleri ("…" ile)
    elsewhere: list[dict] = field(default_factory=list)   # bölümde olmayan alıntının bulunduğu cümleler
    candidates: list[str] = field(default_factory=list)   # belirsiz yolun uyduğu bölümler
    missing: str | None = None           # bulunamayan bölüm adı
    count: int = 1                       # atfın kapsadığı ardışık cümle sayısı
    covered: list[str] = field(default_factory=list)      # atfın kapsadığı cümleler
    block_ok: bool | None = None         # yanındaki alıntı bloğu bu cümlelerde geçiyor mu
    alternatives: list[str] = field(default_factory=list) # bölümde aynı kelimelerle başlayan öbür cümleler

    @property
    def cite_as(self) -> str | None:
        """Kullanıcıya gösterilecek tam atıf: yol ve cümlenin ilk kelimeleri (aralıkta cümle sayısı)."""
        if self.sentence and self.opening:
            return cite(self.ref, self.opening, min(self.count, len(self.covered) or 1, MAX_CITED))
        return self.ref

    @property
    def verified(self) -> bool:
        """Adresi doğru ve yanındaki alıntı (varsa) atfın cümlelerinde."""
        return self.status in ("ok", "mid_sentence", "section") and self.block_ok is not False

    def problem(self) -> str | None:
        """Modelin düzeltmesi gereken şey (İngilizce); sorun yoksa None."""
        issues = [self._status_problem()]
        if self.block_ok is False:
            issues.append("The quotation next to this reference is not in the sentence(s) it cites; "
                          "quote them exactly as the tools return them.")
        return " ".join(i for i in issues if i) or None

    def _status_problem(self) -> str | None:
        if self.status in ("ok", "section"):
            return None if self.exact else f"Valid, but write the full path: {self.cite_as}"
        if self.status == "range_too_long":
            return (f"A reference covers at most {MAX_CITED} consecutive sentences (this one {self.count}); "
                    "cite the key sentences or split the passage.")
        if self.status == "range_past_section":
            return (f"{self.ref} has only {len(self.covered)} sentence(s) from “{self.opening}” on; a reference "
                    "cannot run past its section, cite the rest separately.")
        if self.status == "mid_sentence":
            begins = f"; the sentence begins “{self.opening}”, cite it as {self.cite_as}" if self.opening else ""
            return f"The quoted words are in {self.ref} but do not start a sentence{begins}."
        if self.status == "no_such_sentence":
            return f"{self.ref} has no sentence {self.number}."
        if self.status == "ambiguous":
            return "The path matches several sections: " + "; ".join(self.candidates) + ". Write the full path."
        where = f"These words are not in {self.ref}." if self.status == "quote_not_found" else (
            f"No section “{self.missing}” under {self.ref}; check it with get_outline('{self.node}')."
            if self.node else f"No section matches “{self.missing or self.written}”; check the path with get_outline.")
        if self.elsewhere:
            return where + " The quoted words occur at: " + "; ".join(f"{e['cite_as']} ({e['id']})" for e in self.elsewhere)
        return where + (" Quote only text returned by the tools." if self.quote else "")

    def to_dict(self) -> dict:
        record = {"citation": self.written if len(self.written) <= 200 else self.written[:200] + "…",
                  "status": self.status}
        if self.sentence:
            record["sentence"] = self.sentence
        elif self.node:
            record["section"] = self.node
        if problem := self.problem():
            record["problem"] = problem
        return record


# `cite` sonucu kaynakçanın nasıl kullanılacağını da söyler: ChatGPT talimattaki kuralı izlemeyip satırları kendisi
# yazıyordu ("Sözler, Yirmi Altıncı Söz, İkinci Mebhas — …"), cümlenin ilk kelimeleri kayboluyordu (2026-10-29).
# Web kaynakları serbesttir ama ayrı listede durur (kullanıcının kararı).
SAME_SOURCE_NOTE = "Same source as [{n}]: give this quotation the number [{n}] too; the Kaynaklar list has it once."


def number_sources(records: list[dict], first: int = 1) -> list[dict]:
    """Kaynakça numaraları (B16 Tur 2): aynı kimlik ikinci kez gelirse ilk numarasını alır, Kaynaklar'da bir kez durur
    (`same_as`); öbürleri sırayla numaralanır. Kimliği bulunamayan kayıt da numara alır (eskisi gibi)."""
    seen: dict[str, int] = {}
    n, out = first, []
    for record in records:
        key = record.get("id") if "cite_as" in record else None
        if key is not None and key in seen:
            out.append({"n": seen[key], **record, "same_as": seen[key], "note": SAME_SOURCE_NOTE.format(n=seen[key])}
                       if "note" not in record else
                       {"n": seen[key], **record, "same_as": seen[key],
                        "note": record["note"] + " " + SAME_SOURCE_NOTE.format(n=seen[key])})
            continue
        if key is not None:
            seen[key] = n
        out.append({"n": n, **record})
        n += 1
    return out


CITE_NOTE = ("Finish the answer with a Kaynaklar list made of these bibliography lines, copied unchanged and in this "
             "order: do not reword, shorten or renumber them, their opening words are each sentence's address. The "
             "indented lines under a source (Âyet: …, Hadis: …) give the verses and hadiths inside the quoted words "
             "with the publisher's references; copy them too, unchanged, with their notes such as (doğrulanmadı). End "
             "every quotation with its source's number, e.g. [1]. List only sources the answer uses. Sources outside the works (web pages, other books) "
             "go in a separate list after Kaynaklar, never in it. Quote only words checked here: a quotation from a "
             "sentence outside these sources, or one you add after this call, needs cite again. If a source has a "
             "problem, fix it and call cite again. "
             # K16.1 (B18, 2026-12-06): not "renumber etme" deyip ikinci bağdaştırıcıyı anmıyordu; model numaraları
             # ya çakıştırıyor ya kendi başına değiştiriyordu (NS84, MF85, KZ113, MT114). Hadis sunucusunda aynısı.
             "If the answer also has sources from another connector's cite, do not renumber: call this cite again "
             "with first set to the number after the last one used, so the answer keeps one Kaynaklar list.")


class CitationChecker:
    """Başlık ağacının dizini; veritabanı yeniden kurulunca (yeni bağlantı) dizin de yenilenir."""

    def __init__(self, library: Library) -> None:
        self.library = library
        self._conn: sqlite3.Connection | None = None
        self._lock = threading.Lock()

    @property
    def conn(self) -> sqlite3.Connection:
        return self.refresh()

    def refresh(self) -> sqlite3.Connection:
        """Güncel bağlantı; veritabanı yeniden kurulduysa önce dizin yenilenir."""
        conn = self.library.conn
        if conn is not self._conn:
            # S14.8: sohbet aynı denetçiyi eşzamanlı turlarda kullanır (`asyncio.to_thread`). Dizin kilitle ve
            # yerelde kurulup tek seferde yerine konur, bağlantı en son işaretlenir: öbür iş parçacığı yarım dizin
            # görmez (G5'in `KeyError`'ı).
            with self._lock:
                if conn is not self._conn:
                    self._index(conn)
                    self._conn = conn
        return conn

    def _index(self, conn: sqlite3.Connection) -> None:
        ranks = {w: GROUP_RANK.get(g, len(GROUP_RANK)) for w, g in conn.execute("SELECT slug, group_name FROM works")}
        from risale_mcp.catalog.permissions import source_label
        labels = {w: source_label(p) for w, p in conn.execute("SELECT slug, permission FROM works")}
        # K9.3 (B18.2): aynı adı taşıyan eserler (İbn Hişâm'ın ve İbn Kesîr'in "es-Sîretü'n-Nebeviyye"si) kaynakçada
        # yazarıyla ayrılır; yazılmış "Ad (Yazar)" da yalnız o eserin köküne çıkar.
        named: dict[str, list[tuple[str, str]]] = {}
        for slug, title, author in conn.execute("SELECT slug, title, author FROM works WHERE built = 1"):
            named.setdefault(title, []).append((slug, author))
        distinct = {slug: (title, f"{title} ({author})") for title, group in named.items() if len(group) > 1
                    for slug, author in group if author}
        nodes: dict[str, _Node] = {}
        by_key: dict[str, list[_Node]] = {}
        by_heading: dict[tuple[str, int], list[_Node]] = {}
        children: dict[str, list[_Node]] = {}
        in_order: dict[str, list[_Node]] = {}         # eser -> düğümler kitap sırasıyla
        for row in conn.execute("SELECT id, work, parent_id, ord, last_ord, depth, title, toc_title, subtitle, type,"
                                " number, ref FROM nodes ORDER BY work, ord"):
            heading = (row["type"], row["number"]) if row["type"] and row["number"] is not None else None
            titles = [t for t in (row["title"], row["toc_title"]) if t]
            keys = frozenset(_key(v) for t in titles for v in (t, _PARENTHETICAL.sub("", t)))
            if row["parent_id"] is None and row["work"] in distinct:
                keys |= {_key(distinct[row["work"]][1])}
            ref = row["ref"]
            if (names := distinct.get(row["work"])) and ref.startswith(names[0]):
                ref = names[1] + ref[len(names[0]):]                 # K9.3: denetimin önerdiği yol da yazarıyla
            node = _Node(row["id"], row["work"], row["parent_id"], row["ord"], row["last_ord"], row["depth"],
                         ref, keys, row["subtitle"], heading, ranks.get(row["work"], len(GROUP_RANK)))
            nodes[node.id] = node
            for k in keys:
                by_key.setdefault(k, []).append(node)
            if heading:
                by_heading.setdefault(heading, []).append(node)
            if node.parent:
                children.setdefault(node.parent, []).append(node)
            in_order.setdefault(node.work, []).append(node)
        ords = {work: [n.ord for n in group] for work, group in in_order.items()}
        (self.labels, self.nodes, self.by_key, self.by_heading, self.children, self.in_order,
         self.ords, self.distinct) = labels, nodes, by_key, by_heading, children, in_order, ords, distinct

    # ------------------------------------------------------------ metindeki atıflar

    def check(self, text: str) -> list[Citation]:
        """Metindeki atıflar, yazıldıkları sırayla."""
        self.refresh()
        lines = text.splitlines()
        by_line: list[list[Citation]] = []
        numbered: dict[int, Citation] = {}
        context: _Node | None = None
        for line in lines:
            entry = _ENTRY.match(line)                   # "[1] Lem'alar": numara başlığın parçası değil
            found, segments, i = [], line[entry.end() if entry else 0:].split("›"), 0
            while i < len(segments) - 1:
                citation, i = self._chain(segments, i, context)
                if citation:
                    found.append(citation)
                    context = self.nodes.get(citation.node) if citation.node else context
            if found and entry:
                numbered[int(entry[1])] = found[0]
            by_line.append(found)
        self._check_blocks(lines, by_line, numbered)
        return [c for found in by_line for c in found]

    def _check_blocks(self, lines: list[str], by_line: list[list[Citation]], numbered: dict[int, Citation]) -> None:
        """Alıntı bloğunu (atıf içermeyen `>` satırları) önündeki ya da ardındaki atıfla karşılaştırır.
        İki atıf arasındaki blok uyduğu atfa bağlanır; hiçbirine uymazsa henüz bloğu olmayanlar işaretlenir
        (sonraki blok uyarsa düzelir). "[n]" ile biten blok kaynakçadaki n numaralı atıflarla karşılaştırılır."""
        def is_block(i: int) -> bool:
            return lines[i].lstrip().startswith(">") and not by_line[i]

        def neighbour(i: int, step: int) -> list[Citation]:
            while 0 <= i < len(lines) and not lines[i].strip():
                i += step
            return by_line[i] if 0 <= i < len(lines) else []

        i = 0
        while i < len(lines):
            if not is_block(i):
                i += 1
                continue
            start = i
            while i < len(lines) and is_block(i):
                i += 1
            block = " ".join(lines[k].lstrip().lstrip(">").strip() for k in range(start, i))
            if markers := _MARKERS.search(block):
                block = block[:markers.start()]
                candidates = [numbered[n] for n in _marker_numbers(markers[1]) if n in numbered]
            else:
                candidates = neighbour(start - 1, -1)[-1:] + neighbour(i, 1)[:1]
            candidates = [c for c in candidates if c.covered]
            if not candidates or not (parts := _block_parts(block)):
                continue
            matching = next((c for c in candidates if all(p in self._covered_text(c) for p in parts)), None)
            # Bölümde aynı kelimelerle başlayan birden çok cümle varsa ("Şimdi, hiç mümkün müdür" ve
            # "Şimdi hiç mümkün müdür") blok hangisindeyse atıf odur.
            matching = matching or next((c for c in candidates if self._retarget(c, parts)), None)
            if matching:
                matching.block_ok = True if matching.block_ok is None or not markers else matching.block_ok
            else:
                for c in candidates:                # işaretli blok atfını kesin gösterir
                    c.block_ok = False if c.block_ok is None or markers else c.block_ok

    def _retarget(self, citation: Citation, parts: list[str]) -> bool:
        """Atfı, bloğu kapsayan öbür cümleye (`alternatives`) taşır; bulunamazsa atıf değişmez."""
        saved = citation.sentence, citation.opening, citation.covered, citation.status
        for alternative in citation.alternatives:
            row = self.conn.execute("SELECT * FROM sentences WHERE id = ?", (alternative,)).fetchone()
            citation.sentence, citation.opening, citation.covered = row["id"], _opening(row), [row["id"]]
            if citation.count > 1:
                self._cover_range(citation, citation.count)
            if citation.status == saved[3] and all(p in self._covered_text(citation) for p in parts):
                return True
            citation.sentence, citation.opening, citation.covered, citation.status = saved
        return False

    def _covered_text(self, citation: Citation) -> str:
        rows = self.conn.execute(f"SELECT text FROM sentences WHERE id IN ({','.join('?' * len(citation.covered))})"
                                 " ORDER BY seq", citation.covered)
        return _key(" ".join(r[0] for r in rows))

    def _chain(self, segments: list[str], i: int, context: _Node | None) -> tuple[Citation | None, int]:
        """`segments[i]`in sonunda başlayan atıf ve sonraki atfın aranacağı parça."""
        starts, head = self._start(segments[i], context)
        if not starts:
            return self._unknown_head(segments, i)
        path, j = [head], i + 1
        quote = number = None
        hasiye_of = ""
        count = 1
        while j < len(segments):
            segment = segments[j]
            if found_quote := _quote(segment):
                quote, rest = found_quote
                if m := _RANGE.match(rest):
                    count = int(m[1])
                break
            if (m := _SENTENCE_NO.match(_clean(segment))) and j + 2 < len(segments) \
                    and _HASIYE.match(_clean(segments[j + 1])) and (hasiye := _quote(segments[j + 2])):
                # "› 1. cümle › Hâşiye › “ilk kelimeler”": alıntı o bölümün hâşiyesinde aranır
                hasiye_of = f"{m[0]} › {_clean(segments[j + 1])} › "
                quote, rest = hasiye
                if r := _RANGE.match(rest):
                    count = int(r[1])
                j += 2
                break
            if m := _SENTENCE_NO.match(_clean(segment)):
                number = int(m[1])
                count = max(int(m[2]) - number + 1, 1) if m[2] else 1
                while j + 1 < len(segments) and (_HASIYE.match(_clean(segments[j + 1]))
                                                 or _SENTENCE_NO.match(_clean(segments[j + 1]))):
                    j += 1                               # "› Hâşiye › 2. cümle": ana cümlenin atfıdır
                break
            if _HASIYE.match(_clean(segment)):
                path.append(_clean(segment))             # "› Hâşiye ›": alıntı bölümün hâşiyesindedir
                j += 1
                continue
            found = self._step(starts, segment)
            if found is None:
                if self._looks_like_heading(segment):
                    return self._unknown_step(segments, j, starts, context), j + 1
                break
            starts, title, rest = found
            path.append(title)
            if rest:
                break
            j += 1
        ending = []
        if quote:
            ending.append(f"{hasiye_of}“{quote}”" + (f" ile başlayan {count} cümle" if count > 1 else ""))
        elif number:
            ending.append(f"{number}.–{number + count - 1}. cümle" if count > 1 else f"{number}. cümle")
        citation = self._resolve(" › ".join(path + ending), path, starts, context, quote, number)
        if count > 1:
            self._cover_range(citation, count)
        return citation, j

    def _start(self, segment: str, context: _Node | None) -> tuple[list[_Node], str]:
        """Parçanın en uzun uyan son kelimeleri ve uydukları düğümler. Boş baş ("… ›", "(› …") bir önceki
        atfın bölümü ve onun üst bölümleridir; ardından gelen başlık bunların herhangi birinde olabilir."""
        text = _clean(segment)
        if context and (not text or segment.rstrip().endswith("(") or text in _SAME_PLACE
                        or text.endswith(tuple(f" {p}" for p in _SAME_PLACE))):
            return self._ancestors(context), "…"
        words = text.split()
        for k in range(min(len(words), MAX_TITLE_WORDS), 0, -1):
            title = _clean(" ".join(words[-k:]))
            if nodes := self._lookup(_Title.of(title)):
                return nodes, title
        return [], ""

    def _ancestors(self, node: _Node) -> list[_Node]:
        """Düğüm ve üst bölümleri, en yakını önce."""
        out = [node]
        while out[-1].parent:
            out.append(self.nodes[out[-1].parent])
        return out

    def section_ref(self, node_id: str, lang: str = "tr") -> tuple[str, bool]:
        """Bölümün yolu okuyucunun dilinde ve yayımlanmış tercümenin adı kullanıldı mı (S13.20). İngilizcede her
        basamak karşılığıyla (Risale: Şükran Vahide'nin tercümesi; klasik eser ve tefsir: eserin İngilizce adı),
        karşılığı yoksa aslıyla; öbür dillerde yol aynen."""
        node = self.nodes[node_id]
        if lang != "en":
            return node.ref, False
        parts, credit, above = [], False, None
        for n in reversed(self._ancestors(node)):
            own = n.ref[len(above.ref) + len(REF_SEP):] if above and n.ref.startswith(above.ref + REF_SEP) \
                else n.ref if above is None else n.ref.rsplit(REF_SEP, 1)[-1]
            if (name := cite_dili.section_name(n.work, n.id, lang)) is not None:
                own, credit = name, True
            elif above is None and (work := cite_dili.work_name(n.work, lang)):
                own = f"{work[0]} ({work[1]})" if n.work in self.distinct else work[0]
            elif above is not None and above.parent is None and own.endswith(" Sûresi") \
                    and (number := n.id.rsplit("/", 1)[-1]).isdigit() and 1 <= int(number) <= 114:
                from risale_mcp.quran import sura_name                       # tefsirin sûre bölümü
                own = sura_name(int(number), lang)
            parts.append(own)
            above = n
        return REF_SEP.join(parts), credit

    def localize(self, ref: str, node_id: str, lang: str) -> str:
        """Bölümün ya da onun altındaki bir yerin yolu (`… › 32. cümle › Hâşiye`) okuyucunun dilinde."""
        node = self.nodes[node_id]
        if lang != "en" or not ref.startswith(node.ref):
            return ref
        return self.section_ref(node_id, lang)[0] + ref[len(node.ref):]

    def _lookup(self, title: _Title) -> list[_Node]:
        found = {n.id: n for k in title.keys for n in self.by_key.get(k, ())}
        if title.heading:
            found |= {n.id: n for n in self.by_heading.get(title.heading, ())}
        return list(found.values())

    def _step(self, parents: list[_Node], segment: str, whole: bool = False) -> tuple | None:
        """Parçanın en uzun uyan ilk kelimeleri (`whole` ise bütünü): (alt düğümler, başlık, kalan metin
        var mı). Önce doğrudan alt bölümlerde, yoksa birkaç seviye aşağıda, en son bölümün kendisinde
        aranır ("… › Dördüncü Remiz": bir önceki atfın bölümü yeniden yazılmış)."""
        words = _clean(segment).split()
        truncated = _MARKUP.sub("", segment).rstrip(" :").endswith(_ELLIPSIS)
        lengths = [len(words)] if whole else range(min(len(words), MAX_TITLE_WORDS), 0, -1)
        for k in lengths:
            title_text = _clean(" ".join(words[:k]))
            title = _Title.of(title_text, truncated=truncated and k == len(words))
            if not title.keys:
                continue
            found = [c for p in parents for c in self.children.get(p.id, ()) if c.matches(title)]
            if not found:
                found = [d for p in parents for d in self._descendants(p) if d.matches(title)]
            if not found:
                found = [p for p in parents if p.matches(title)]
            if found:
                return found, title_text, k < len(words)
        return None

    def _descendants(self, node: _Node) -> list[_Node]:
        ords = self.ords[node.work]
        nodes = self.in_order[node.work][bisect_right(ords, node.ord):bisect_left(ords, node.last_ord + 1)]
        return [n for n in nodes if n.depth <= node.depth + SKIPPED_LEVELS + 1]

    @staticmethod
    def _looks_like_heading(segment: str) -> bool:
        text = _clean(segment)
        return (bool(text) and len(text.split()) <= MAX_HEADING_WORDS and (text[0].isupper() or text[0].isdigit())
                and not re.search(r"[.!?;\"“”]", text))

    # ------------------------------------------------------------ çözüm

    def _resolve(self, written: str, path: list[str], nodes: list[_Node], context: _Node | None,
                 quote: str | None, number: int | None) -> Citation:
        nodes = sorted(nodes, key=lambda n: self._preference(n, context))
        if quote is not None:
            inside = None                                # cümlenin başı olmayan ilk geçiş
            for node in nodes:
                status, sentence = self._find_quote(quote, node)
                if status == "ok":
                    citation = self._citation(written, path, node, status, quote=quote, sentence=sentence)
                    first = next((p for p in re.split(r"…|\.\.\.", quote) if _key(p)), quote)
                    citation.alternatives = [r["id"] for st, r in self._quote_sentences(first, node, limit=5)
                                             if st == "ok" and r["id"] != sentence["id"]]
                    return citation
                if status == "mid_sentence" and inside is None:
                    inside = node, sentence
            if inside:
                return self._citation(written, path, inside[0], "mid_sentence", quote=quote, sentence=inside[1])
            if titled := self._quoted_title(nodes, quote, path):
                return self._resolve(written, *titled, context, None, None)
        elif number is not None:
            for node in nodes:
                if row := self.conn.execute("SELECT * FROM sentences WHERE node_id = ? AND n = ? AND hasiye = 0",
                                            (node.id, number)).fetchone():
                    return self._citation(written, path, node, "ok", number=number, sentence=row)
        if len(nodes) > 1 and self._preference(nodes[0], context) == self._preference(nodes[1], context):
            return Citation(written, "ambiguous", quote=quote, number=number,
                            candidates=[n.ref for n in nodes[:5]],
                            elsewhere=self._elsewhere(quote) if quote else [])
        node = nodes[0]
        if quote is not None:
            return self._citation(written, path, node, "quote_not_found", quote=quote, elsewhere=self._elsewhere(quote))
        if number is not None:
            return self._citation(written, path, node, "no_such_sentence", number=number)
        return self._citation(written, path, node, "section")

    def _cover_range(self, citation: Citation, count: int) -> None:
        """Aralık atfının cümleleri: bulunan cümle ve aynı bölümde (hâşiyede aynı hâşiyede) ardından gelenler."""
        citation.count = count
        if not citation.covered:
            return
        first = self.conn.execute("SELECT * FROM sentences WHERE id = ?", (citation.covered[0],)).fetchone()
        scope = ("paragraph_id = ?", first["paragraph_id"]) if first["hasiye"] else ("node_id = ? AND hasiye = 0", first["node_id"])
        rows = self.conn.execute(f"SELECT id FROM sentences WHERE {scope[0]} AND n >= ? ORDER BY n LIMIT ?",
                                 (scope[1], first["n"], min(count, MAX_CITED)))
        citation.covered = [r[0] for r in rows]
        if count > MAX_CITED:
            citation.status = "range_too_long"
        elif len(citation.covered) < count:
            citation.status = "range_past_section"

    def _quoted_title(self, nodes: list[_Node], quote: str, path: list[str]) -> tuple | None:
        """Metinde bulunmayan alıntı bir başlık ya da alt başlıksa atıf o bölümdür: (yol, düğümler)."""
        if found := self._step(nodes, quote, whole=True):
            sections, title, _ = found
            return ([*path, title] if not set(sections) <= set(nodes) else path), sections
        if subtitled := [n for n in nodes if n.subtitle and _key(n.subtitle) == _key(quote)]:
            return path, subtitled
        return None

    @staticmethod
    def _preference(node: _Node, context: _Node | None) -> tuple:
        """Küçük olan önce: bir önceki atfa yakınlık, eserin grubu, başlık ağacındaki derinlik."""
        closeness = 0
        if context and context.work == node.work:
            a, b = context.id.split("/"), node.id.split("/")
            closeness = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))) + 1
        return -closeness, node.rank, node.depth

    def _citation(self, written: str, path: list[str], node: _Node, status: str,
                  sentence: sqlite3.Row | None = None, **fields) -> Citation:
        typed = [_Title.of(p).keys for p in path if not _HASIYE.match(p)]       # ekli yazılış da tamdır
        printed = [_key(p) for p in node.ref.split("›")]
        exact = len(typed) == len(printed) and all(k in keys for k, keys in zip(printed, typed))
        citation = Citation(written, status, node.id, node.ref, exact, **fields)
        if sentence is not None:
            citation.sentence, citation.opening = sentence["id"], _opening(sentence)
            citation.covered = [sentence["id"]]
            # Alt bölümdeki cümlenin atfı kendi bölümünün yoludur.
            if sentence["node_id"] != node.id:
                citation.ref = self.nodes[sentence["node_id"]].ref
                citation.exact = False
        return citation

    def _unknown_head(self, segments: list[str], i: int) -> tuple[Citation | None, int]:
        """Başı hiçbir bölüme uymayan atıf. Başlığın düz yazının neresinde başladığı bilinemez; son
        kelimeler ve ardından gelen başlığa benzer parçalar bulunamayan yol sayılır. Ardından başlık
        ya da alıntı gelmiyorsa `›` düz yazıdadır, atlanır."""
        head = " ".join(_clean(segments[i]).split()[-3:])
        following = segments[i + 1]
        if not (self._looks_like_heading(head) and (self._looks_like_heading(following) or _quote(following))):
            return None, i + 1
        j = i + 1
        while j < len(segments) and self._looks_like_heading(segments[j]):
            j += 1
        missing = " › ".join([head, *(_clean(s) for s in segments[i + 1:j])])
        quote = _quote_text(segments[j]) if j < len(segments) else None
        written = missing + (f" › “{quote}”" if quote else "")
        return Citation(written, "unknown_section", quote=quote, missing=missing,
                        elsewhere=self._elsewhere(quote) if quote else []), j

    def _unknown_step(self, segments: list[str], j: int, parents: list[_Node], context: _Node | None) -> Citation:
        """Yolun `segments[j]` parçası bulunamadı; atıf bulunan son bölümle birlikte bildirilir."""
        parent = min(parents, key=lambda n: self._preference(n, context))
        quote = _quote_text(segments[j + 1]) if j + 1 < len(segments) else None
        missing = _clean(segments[j])
        written = " › ".join([parent.ref, missing, *([f"“{quote}”"] if quote else [])])
        return Citation(written, "unknown_section", parent.id, parent.ref, quote=quote, missing=missing,
                        elsewhere=self._elsewhere(quote) if quote else [])

    # ------------------------------------------------------------ cite aracı

    def sources(self, items: list[dict], first: int = 1, language: str | None = None) -> dict:
        """`cite` aracı: her kaynak (`id`: cümle ya da "ilk..son" aralığı, isteğe bağlı `quote`) için
        kullanıcıya gösterilecek atıf ve kaynakça. Kaynakların sırası kaynakça numaralarıdır; `first` ilk numaradır
        (cevap başka bağdaştırıcının kaynaklarını da veriyorsa numara tek listede sürer)."""
        self.refresh()
        lang = cite_dili.language(language)              # K12.1: kalıp sözler okuyucunun dilinde
        out = number_sources([self._source(item.get("id", ""), item.get("quote"), lang) for item in items], first)
        for o in out:                  # B11: izinlerin şartı, kaynak gösterilir ("e-Risale", "risaleoku.com", "OpenITI")
            if "cite_as" in o and (label := self.labels.get(o["id"].split("/")[0])):
                o["source_name"] = label
        return {"problems": sum("problem" in o for o in out),
                **({"heading": cite_dili.heading(lang)} if language else {}),
                "sources": out,
                "bibliography": "\n".join([f"[{o['n']}] {o['cite_as']}" + (f" ({o['source_name']})" if o.get("source_name") else "")
                                           + "".join(f"\n  - {e['line']}" for e in o.get("embedded", ()))
                                           for o in out if "cite_as" in o and not o.get("same_as")]
                                          + ([cite_dili.TITLES_CREDIT] if any(o.get("titles_credit") for o in out) else [])),
                "note": CITE_NOTE}

    def _source(self, source_id: str, quote: str | None, lang: str = "tr") -> dict:
        asked = source_id
        source_id, renumbered = self.library.resolve_old(source_id)          # A6: eski kimlik yenisine
        first_id, _, last_id = source_id.strip().partition("..")
        try:
            first = self.library._sentence(first_id.strip())
            last, _ = self.library._range_end(_full_id(first["id"], last_id.strip())) if last_id else (first, None)
        except LibraryError as error:
            record = {"id": source_id, "status": "unknown_id", "problem": str(error)}
            # B16 Tur 24: kimlik başka kütüphanenin eseriyse alıntı bu kütüphanede aranmaz (Kurtubî'nin kısa sözü
            # klasik sunucusunda Muğni'l-Muhtâc'ı "asıl yer" diye gösteriyordu)
            if quote and not self.library._other_library(first_id.strip()) and (where := self._elsewhere(quote)):
                record["problem"] += " The quoted words occur at: " + "; ".join(f"{e['cite_as']} ({e['id']})" for e in where)
            return record
        # Aralık aynı bölümün ana metninde (hâşiyede aynı hâşiyede) kalır.
        scope = ("paragraph_id = ?", first["paragraph_id"]) if first["hasiye"] else ("node_id = ? AND hasiye = 0", first["node_id"])
        rows = self.conn.execute(f"SELECT * FROM sentences WHERE {scope[0]} AND seq BETWEEN ? AND ? ORDER BY seq",
                                 (scope[1], first["seq"], max(first["seq"], last["seq"]))).fetchall()
        record: dict = {"id": source_id, **({"asked_id": asked, "note": renumbered} if renumbered else {})}
        problems = []
        if last["seq"] < first["seq"]:
            problems.append("A range runs forward: first..last.")
        elif rows[-1]["id"] != last["id"]:
            problems.append(f"A reference stays inside one section (hâşiyes apart); the section's part of this range ends "
                            f"at {rows[-1]['id']}. Cite the rest as a separate source.")
        whole = rows                 # B20 Tur 1: alıntı aralığın bütününde aranır, kesilen pay "metinde yok" sayılmaz
        if len(rows) > MAX_CITED:
            problems.append(f"A reference covers at most {MAX_CITED} consecutive sentences (this one {len(rows)}); "
                            "cite the key sentences or split the passage.")
            rows = rows[:MAX_CITED]
        node = self.nodes[first["node_id"]]
        section = first["ref"].rsplit(REF_SEP, 1)[0] if first["hasiye"] else node.ref
        if ((names := self.distinct.get(first["work"])) and section.startswith(names[0])   # K9.3 (hâşiye yolu)
                and not section.startswith(names[1])):
            section = names[1] + section[len(names[0]):]
        if lang == "en":                                 # S13.20: eser ve bölüm adları İngilizce, karşılığı varsa
            section = self.localize(section, node.id, lang)
            if self.section_ref(node.id, lang)[1]:
                record["titles_credit"] = cite_dili.TITLES_CREDIT
        record["cite_as"] = cite(section, _opening(rows[0]), len(rows), unit_word(rows[0]["id"]), lang)
        if quote and (parts := _block_parts(quote)):
            covered = _key(" ".join(r["text"] for r in whole))
            if not all(p in covered for p in parts):
                where = self._elsewhere(quote)
                problems.append("The quoted words are not in these sentences; quote them exactly as the tools return "
                                "them" + (". They occur at: " + "; ".join(f"{e['cite_as']} ({e['id']})" for e in where)
                                         if where else ", or quote only text the tools returned."))
        # Alıntıdaki âyet ve hadis: kaynakçada atfın alt satırları (`docs/kaynakca-plani.md`). Meal girmez.
        if embedded := embedded_lines(self.library.embedded([r["id"] for r in rows]), quote):
            record["embedded"] = [{k: (cite_dili.embedded_line(e[k], lang) if k == "line" else e[k])
                                   for k in ("kind", "line", "hadith_support") if e.get(k)} for e in embedded]
        # B18.4: fihristin özet satırı asıl bölümün metni değildir; atıf durmaz (fihristin kendisi sorulmuş olabilir)
        if index_of := self.library._index_of(first["id"]).get("index_of"):
            record["index_of"] = index_of
            record["note"] = " ".join(filter(None, (record.get("note"), INDEX_NOTE)))
        record["status"] = "ok" if not problems else "problem"
        if problems:
            record["problem"] = " ".join(problems)
        return record

    # ------------------------------------------------------------ alıntılar

    def _find_quote(self, quote: str, node: _Node) -> tuple[str, sqlite3.Row | None]:
        """Alıntının bölümde geçtiği ilk cümle: ("ok" | "mid_sentence" | "quote_not_found", cümle).
        Son kelime eksik yazılmış olabilir; alıntı sonraki cümleye taşabilir. Alıntının içinde "…" ile
        atlanan yer varsa cümle ilk parçadan bulunur, diğer parçalar bölümün metninde aranır."""
        first, *rest = [part for part in re.split(r"…|\.\.\.", quote) if _key(part)] or [quote]
        found = self._quote_sentences(first, node, limit=1)
        if found and not rest:
            return found[0]
        texts = [_key(p[0]) for p in self.conn.execute(
            "SELECT p.text FROM paragraphs p JOIN nodes n ON n.id = p.node_id"
            " WHERE n.work = ? AND n.ord BETWEEN ? AND ? AND p.text IS NOT NULL", (node.work, node.ord, node.last_ord))]
        if not all(any(_key(part) in t for t in texts) for part in rest):
            return "quote_not_found", None
        if found:
            return found[0]
        if any(_key(first) in t for t in texts):
            return "mid_sentence", None            # cümle sınırını aşan parça
        return "quote_not_found", None

    def _quote_sentences(self, quote: str, node: _Node | None, limit: int) -> list[tuple[str, sqlite3.Row]]:
        words = search_words(quote)
        if not words:
            return []
        phrase = words[:PHRASE_WORDS]
        match = '"' + " ".join(phrase) + '"' + ("*" if len(phrase) == len(words) else "")
        sql = ("SELECT s.* FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
               " WHERE sentences_fts MATCH ?")
        params: list = [match]
        if node:
            sql += " AND s.work = ? AND s.node_id IN (SELECT id FROM nodes WHERE work = ? AND ord BETWEEN ? AND ?)"
            params += [node.work, node.work, node.ord, node.last_ord]
        found = []
        for row in self.conn.execute(sql + " ORDER BY s.seq", params):
            if (at := self._quote_at(words, row)) is not None:
                found.append(("ok" if at == 0 else "mid_sentence", row))
                if len(found) >= limit:
                    break
        return found

    def _quote_at(self, words: list[str], row: sqlite3.Row) -> int | None:
        """Alıntının cümlede başladığı kelime. Alıntı paragrafın sonraki cümlelerine taşabilir; son
        kelimesi eksik yazılmış olabilir."""
        stream = search_words(row["text"])
        starts = [at for at, word in enumerate(stream) if word == words[0] or len(words) == 1 and word.startswith(words[0])]
        if starts and len(stream) - starts[-1] < len(words):
            stream = stream + [w for (text,) in self.conn.execute(
                "SELECT text FROM sentences WHERE paragraph_id = ? AND seq > ? ORDER BY seq",
                (row["paragraph_id"], row["seq"])) for w in search_words(text)]
        for at in starts:
            found = stream[at:at + len(words)]
            if len(found) == len(words) and found[:-1] == words[:-1] and found[-1].startswith(words[-1]):
                return at
        return None

    def _elsewhere(self, quote: str) -> list[dict]:
        out = []
        for _, row in self._quote_sentences(quote, None, ELSEWHERE):
            ref = self.nodes[row["node_id"]].ref
            out.append({"id": row["id"], "cite_as": f"{ref} › “{_opening(row)}”"})
        return out


def _full_id(first_id: str, last_id: str) -> str:
    """Aralığın kısa yazılmış son kimliği ("c015") ilk cümlenin bölümündedir."""
    return last_id if "/" in last_id else f"{first_id.rsplit('/', 1)[0]}/{last_id}"


def _marker_numbers(markers: str) -> list[int]:
    """"[1][3]", "[1, 2]", "[2–4]" -> [1, 3], [1, 2], [2, 3, 4]."""
    numbers = []
    for group in re.findall(r"\[([^\]]+)\]", markers):
        for part in group.split(","):
            if m := re.fullmatch(r"\s*(\d+)\s*(?:[–-]\s*(\d+))?\s*", part):
                numbers += range(int(m[1]), int(m[2] or m[1]) + 1)
    return numbers


WINDOW = 3                  # alıntıda aranan Arapça parçanın en kısa kelime dizisi
_ARABIC_WORD = re.compile(r"[\u0600-\u06FF]")


def _contains(words: list[str], run: list[str]) -> bool:
    return any(words[i:i + len(run)] == run for i in range(len(words) - len(run) + 1))


def _in_quote(part: str, pieces: list[str]) -> bool:
    """Arapça parçanın bir kısmı alıntıda mı: parçanın ardışık `WINDOW` kelimesi alıntıda, ya da alıntının ardışık
    Arapça kelimeleri (en az iki, kısa parçada parçanın tamamı) parçada. "…" ile atlanan yer alıntı sayılmaz."""
    words = _key(part).split()
    if not words:
        return False
    need = min(WINDOW, len(words))
    for piece in map(str.split, pieces):
        if any(_contains(piece, words[i:i + need]) for i in range(len(words) - need + 1)):
            return True
        run: list[str] = []
        for word in piece + [""]:                       # alıntıdaki Arapça kelime dizileri
            if word and _ARABIC_WORD.search(word):
                run.append(word)
                continue
            if len(run) >= min(2, len(words)) and _contains(words, run):
                return True
            run = []
    return False


def embedded_lines(parts: list[dict], quote: str | None) -> list[dict]:
    """Kaynakçanın alt satırlarına giren parçalar: alıntı verilmişse içine düşenler, verilmemişse hepsi; aynı satır bir kez."""
    pieces = _block_parts(quote) if quote else None
    seen, out = set(), []
    for part in parts:
        if pieces is not None and not _in_quote(part["text"], pieces):
            continue
        if part["line"] not in seen:
            seen.add(part["line"])
            out.append(part)
    return out


def _block_parts(block: str) -> list[str]:
    """Alıntı bloğunun "…" ile ayrılan parçaları, karşılaştırma biçiminde."""
    text = block.strip().strip('"“”«»').strip()
    return [k for part in re.split(r"…|\.\.\.", text) if (k := _key(part))]


def summary(citations: list[Citation]) -> dict:
    """Aracın sonucu: atıflar ve sorunlu olanların sayısı."""
    return {"checked": len(citations),
            "problems": sum(c.problem() is not None for c in citations),
            "citations": [c.to_dict() for c in citations]}
