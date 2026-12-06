"""erisale blokları -> eser modeli (Aşama 2).

Kurallar:
- Her H1–H6 başlığı bir düğümdür; ağaç başlık seviyelerinden kurulur.
- `TocOnly` başlık yalnızca sitenin içindekiler listesinde görünür ama yine düğümdür:
  "On iki Hakikat" gibi grup başlıkları kendi giriş metnini taşıyabilir.
- `BookOnly` başlık yeni düğüm açmaz; aynı seviyedeki açık `TocOnly` düğümün basılı
  başlığıdır. İçindekilerdeki ad `toc_title` alanına geçer. Eşi olmayan `BookOnly` başlık
  eserin künye sayfasındaysa (henüz bölüm açılmamışken) kitabın adının bir satırıdır
  ("… Reçetesi / Veyâhut / Bediüzzaman’ın MÜNÂZARÂTI"): ortalı satır olarak metinde kalır.
- Başlığın içindeki satır içi başlık ("Onuncu Söz" + "Haşir Bahsi") ve başlıktan hemen
  sonraki `HeadingDescription` blokları alt başlıktır.
- Paragraf başındaki biçimli numaralı etiket ("Birinci Esas:", "Birinci Kâr:") düğüm
  açar; düğüm aynı türden bir sonraki etikete ya da bir sonraki blok başlığına kadar
  sürer. Diğer etiketler ("Birincisi:", "Onuncu Söz'den") metinde kalır, başka esere gönderme olan etiket de
  ("Yirmisekizinci Söz’ün İkinci Suâli…", "“Onbirinci Söz”de", "Beşinci Şuâ, –"; K25.2: ardından ek, ya da risale adında
  virgül). Etiket metinde
  de kalır, çünkü basılı metnin parçasıdır. Bölümün kendi başlığını tekrarlayan etiket
  ("Birinci Kelime: “El‑Emel”" başlığının altında "Birinci Kelime:") yeni düğüm açmaz.
- Seçilen bölümlerde tek bir en üst başlık varsa (ör. İlk Dönem Eserleri içindeki
  "Münâzarât") o başlık eserin kendisidir, ayrı düğüm açmaz.
- Paragraf türleri: paragraph, arabic, poem, quote, signature, table, hasiye. Art arda gelen
  şiir satırları `PoemBreak`'e kadar tek paragraftır. `ContinuedParagraph` araya giren
  bir bloktan sonra süren paragraftır (`continued: true`).
- Editör notları (`Comment`) metne girmez, `notes` alanına yazılır. Bölüm ayıraçları
  (`ThematicBreak`, `GroupStart`, `GroupEnd`) atılır.
- Kaynakta bulunmayan bloklar `gaps` alanında işaretlenir; metin uydurulmaz. İki istisna, ikisi
  de aynı adı taşıyan iki bölümün sitede aynı adresi paylaşmasından (yalnızca ilki indirilebilir):
  - Eksikten sonraki sayfanın yol bilgisi (breadcrumb) açık başlıklarda olmayan bir üst başlık
    adlandırıyorsa eksik o başlıktır: düğüm yol bilgisinden açılır, metin kaybı yoktur
    (Sikke-i Tasdik-i Gaybî'de ikinci "Risale-i Nur'dan Parlak Fıkralar…").
  - `SUPPLEMENTS`'teki eksik bölüm başka baskıdan tamamlanır; düğümün alt başlığı bunu söyler
    (Sikke'de ikinci "Husrev'in Bir Fıkrasıdır", risaleoku.com'daki Sözler Neşriyat baskısından).

Kaynağın biçimi (indirme `sources/erisale.py`): metin sayfaya gömülü RSC verisinde yapısal ağaçtır: blok türleri
(`H2`, `H3`, `Paragraph`, `CenteredParagraph`, `HeadingDescription`…), satır içi başlıklar (`Heading`), Arapça (`RTL`,
türü âyet/hadis/Arapça, meali `rtl.txn`; meali ve türü olmayan `RTL` de Arapça parçadır, türü `arabi`; art arda iki
Arapça parça boşluksuz gelir, araya boşluk konur; Arapça harf taşımayan "Arapça" parça işaretsiz kalır), hâşiye tam
geçtiği yerde (`FootnoteRef` → `Footnote`). Arapça metindeki köşeli numaralar ("[4]فَهَذَا…") Arapça asıl ile
hâşiyedeki tercümesini eşleştirir; metinde kalır.
"""

import re
from collections import Counter
from dataclasses import dataclass, field

from risale_mcp.books.model import ArabicSpan, Book, Node, Text, TextBuilder
from risale_mcp.books.risale_online import Converted, add_converted
from risale_mcp.catalog import Group, Work
from risale_mcp.headings import HeadingInfo, clean_label, local_id, MAIN_UNITS, parse_heading, parse_inline_label
from risale_mcp.normalize import fold, match_words, slugify
from risale_mcp.sources.erisale import BookBlocks

_HEADING = re.compile(r"H([1-6])")
# Başlığın başındaki numara çoğunlukla erisale'nin sıra numarasıdır ("1. Kur'ân hakikatlerini…" Lâhika
# mektupları; numarası kimlikte durur) ve atılır. Ardından "Âyetin/Âyetlerin" geliyorsa numara başlığın
# kendisidir ("6. Âyetin Tefsiri": altıncı âyetin tefsiri, İşaratü'l-İ'caz) ve kalır.
_LEADING_NUMBER = re.compile(r"^\d+\.\s+(?![ÂA]yet(?:in|lerin)\b)")
_SEGMENT_NUMBER = re.compile(r"\[\d+\]\s*")   # erisale'nin Arapça metindeki bölüm numarası: "[1]"
PARAGRAPH_KINDS = {
    "Paragraph": "paragraph",
    "CenteredParagraph": "paragraph",
    "ContinuedParagraph": "paragraph",
    "Blockquote": "quote",
    "Signature": "signature",
    "PrefatoryNote": "paragraph",   # mektubun başındaki tarih: "(5 Şubat 1934)"
}
SKIPPED = {"ThematicBreak", "GroupStart", "GroupEnd"}
# Paragraf başındaki numaralı etiket bunlardan biriyle işaretlenir: "Birinci Esas:" (Heading),
# "Birinci Kâr:" (Mark), "İkinci temsîl:" (Bold), "Birinci Kelime:" (BoldItalic).
LABEL_TYPES = {"Heading", "Mark", "Bold", "BoldItalic"}


@dataclass(frozen=True)
class Supplement:
    """erisale'de indirilemeyen bir bölüm, risaleoku'daki bir baskının karşılığından."""
    after: int      # eksikten önceki son erisale bloğu
    level: int      # bölüm başlığının seviyesi
    title: str      # erisale'nin içindekilerindeki adı
    book: str       # risaleoku kitabı; metin `stop` başlığından önceki son `first` başlığından sonra başlar
    first: str
    stop: str


SUPPLEMENTS = {
    # İçindekilerde #338; ilk "Husrev'in Bir Fıkrasıdır" (#319) ile aynı adres.
    "sikke-i-tasdik-i-gaybi": (
        Supplement(337, 2, "Husrev’in Bir Fıkrasıdır", "soz_stg",
                   "HUSREV'İN BİR FIKRASIDIR", "RİSALE-İ NURUN BEŞ TALEBESİNİN BİR FIKRASIDIR"),
    ),
}
SUPPLEMENT_NOTE = ("Bu bölüm erisale'de indirilemediği için (aynı başlıklı başka bir bölümle aynı adresi "
                   "paylaşıyor) Sözler Neşriyat baskısından (risaleoku.com) alınmıştır.")


# ---------------------------------------------------------------- satır içi metin

def _render(node: dict, builder: TextBuilder, skip_headings: bool, rtl_parent: dict | None = None) -> None:
    """`rtl_parent`: içinde bulunulan `RTL` düğümü. Meali ve türü verilmemiş Arapça da
    (`rtl` bilgisi olmayan RTL metni) Arapça parçadır; türü bilinmediği için "arabi" sayılır."""
    kind = node.get("type")
    if kind == "Meta" or (kind == "Heading" and skip_headings):
        return
    if kind == "FootnoteRef":                     # "Hâşiye" etiketi metne girmez
        if "footnote" in node:
            builder.mark_footnote(node["footnote"]["blocks"])
        return
    if "value" in node:
        rtl = node.get("rtl")
        if rtl:
            span = ArabicSpan(0, 0, rtl.get("type") or "arabi", rtl.get("txn") or None, rtl.get("ref") or None)
            builder.add(node["value"], span, key=rtl.get("id"))
        elif rtl_parent is not None:
            builder.add(node["value"], ArabicSpan(0, 0, "arabi"), key=id(rtl_parent))
        else:
            builder.add(node["value"])
        return
    _render_children(node, builder, skip_headings, node if kind == "RTL" else rtl_parent)


def _render_children(node: dict, builder: TextBuilder, skip_headings: bool, rtl_parent: dict | None = None) -> None:
    previous = None
    for child in node.get("children", []):
        if previous is not None and previous.get("type") == child.get("type") == "RTL":
            builder.add(" ")                      # erisale art arda iki Arapça parçayı boşluksuz verir
        _render(child, builder, skip_headings, rtl_parent)
        previous = child


def inline_text(content: dict, skip_headings: bool = False) -> Text:
    builder = TextBuilder()
    _render_children(content, builder, skip_headings)
    return Text.from_builder(builder)


def metas(content: dict) -> list[str]:
    """Bloğun yönergeleri: 'Section=', 'TocOnly=', 'TocTitle=Onuncu Söz (Haşir Bahsi)'…"""
    return [inline_text(c).text for c in content.get("children", []) if c.get("type") == "Meta"]


def _directive(content: dict, name: str) -> str | None:
    for meta in metas(content):
        if meta == name or meta.startswith(name + "="):
            return meta[len(name) + 1:]
    return None


def _subtitle(content: dict) -> str:
    return " ".join(inline_text(c).text for c in content.get("children", []) if c.get("type") == "Heading")


def _table(content: dict) -> Text:
    """Tablo: her satır bir satıra, hücreler " | " ile ayrılır."""
    rows = [Text.join([inline_text(cell) for cell in row.get("children", [])], " | ")
            for row in content.get("children", [])]
    return Text.join(rows, "\n")


def _inline_label(content: dict) -> str | None:
    """Paragrafın biçimli ilk parçası (satır içi başlık ya da vurgulu etiket). Başka esere gönderme olan etiket
    (K25.2, B18.2): ardından metin ekle sürüyorsa ("Yirmisekizinci Söz’" + "ün İkinci Suâli…", "“Onbirinci Söz”" +
    "de beyân edildiği gibi") ya da etiket virgülle bitiyorsa ("Beşinci Şuâ, – yirmi beş sene evvel…") etiket
    değildir, cümlenin başıdır."""
    children = content.get("children", [])
    if not children or children[0].get("type") not in LABEL_TYPES:
        return None
    label = inline_text({"children": children[:1]}).text
    rest = inline_text({"children": children[1:2]}).text if len(children) > 1 else ""
    suffix = label.rstrip().endswith(("’", "'", "”", '"')) and rest[:1].isalpha() and rest[:1].islower()
    # Virgül yalnız bir risalenin adında gönderme sayılır ("Beşinci Şuâ, –"); "Üçüncü Nokta, şimdilik te'hir edildi",
    # fihristin "Üçüncü Dal, …"ı ve "Üçüncü suâliniz ki," etikettir.
    comma = label.rstrip().endswith(",") or rest[:1] == ","            # `inline_text` baştaki boşluğu atar
    named = (info := parse_inline_label(label.rstrip().rstrip(","))) is not None and info.type is not None \
        and fold(info.type) in MAIN_UNITS
    if suffix or (comma and named):
        return None
    return label


# ---------------------------------------------------------------- ayrıştırıcı

@dataclass
class ParseReport:
    unknown_blocks: Counter = field(default_factory=Counter)
    unmatched_book_only: list[str] = field(default_factory=list)   # eşi bulunmayan BookOnly başlıklar
    stray_descriptions: int = 0                                    # başlıktan uzak HeadingDescription
    inline_nodes: int = 0
    restored_headings: list[str] = field(default_factory=list)     # yol bilgisinden açılan başlıklar
    supplemented: list[str] = field(default_factory=list)          # başka baskıdan tamamlanan bölümler


class _Parser:
    def __init__(self, work: Work, source: BookBlocks, supplements: dict[Supplement, list[Converted]]):
        self.book = Book(work.slug, work.title, {
            "group": str(work.group),
            "source": {"site": str(work.source.site), "book": work.source.book,
                       "sections": list(work.source.sections), "exclude": list(work.source.exclude)},
        })
        self.report = ParseReport()
        # Mecmuada Söz ile Mektub yan yana durabilir: kimlik numarayla değil türle başlar (soz-10).
        self.is_mecmua = work.group is Group.MECMUA
        self.urls = {p.slug: p.url for p in source.pages}
        self.breadcrumbs = {p.slug: p.breadcrumb for p in source.pages}
        self.supplements = supplements
        self.missing = set(source.missing)
        self.blocks = [b for b in source.blocks if work.source.includes(b["page"])]
        self.stack: list[tuple[int, Node]] = [(0, self.book.root)]   # (başlık seviyesi, düğüm)
        self.inline: list[Node] = []                                 # açık satır içi düğümler
        self.toc_only: dict[int, Node] = {}                          # basılı başlığını bekleyenler
        self.subtitle_target: Node | None = None
        self.poem: list[Text] = []
        self.last_paragraph: dict | None = None
        self.position = 0                                            # işlenen bloğun sırası
        self.labels = self._inline_labels()                          # sıra -> numaralı etiket

    @property
    def current(self) -> Node:
        return self.inline[-1] if self.inline else self.stack[-1][1]

    def run(self) -> Book:
        root_block = self._root_heading_block()
        previous = None
        for self.position, block in enumerate(self.blocks):
            if previous is not None:
                self._fill_gap(previous, block)
            previous = block["index"]
            content = block["content"]
            kind = content["type"]
            if kind != "Poem":
                self._flush_poem()
            if kind != "HeadingDescription" and not _HEADING.fullmatch(kind):
                self.subtitle_target = None

            if heading := _HEADING.fullmatch(kind):
                self._heading(block, int(heading[1]), is_root=block is root_block)
            elif kind == "HeadingDescription":
                self._description(content)
            elif kind == "Poem":
                self.poem.append(inline_text(content))
            elif kind in PARAGRAPH_KINDS:
                self._paragraph(content)
            elif kind == "Table":
                self._add("table", _table(content), {})
            elif kind == "Comment":
                self.book.notes.append({"node_id": self.current.id, "text": inline_text(content).text,
                                        "after": self.last_paragraph["id"] if self.last_paragraph else None})
            elif kind not in SKIPPED and kind != "PoemBreak":
                self.report.unknown_blocks[kind] += 1
                self._paragraph(content)          # bilinmeyen türün metni kaybolmasın
        self._flush_poem()
        return self.book

    # --- yapı

    def _root_heading_block(self) -> dict | None:
        """Seçilen bölümler tek bir en üst başlıkla açılıyorsa o başlık eserin kendisidir."""
        levels = [(b, int(m[1])) for b in self.blocks
                  if (m := _HEADING.fullmatch(b["content"]["type"])) and _directive(b["content"], "BookOnly") is None]
        if not levels:
            return None
        top = min(level for _, level in levels)
        tops = [b for b, level in levels if level == top]
        return tops[0] if len(tops) == 1 and tops[0] is self.blocks[0] else None

    def _heading(self, block: dict, level: int, is_root: bool) -> None:
        content = block["content"]
        title_text = inline_text(content, skip_headings=True)
        raw_title, subtitle = title_text.text, _SEGMENT_NUMBER.sub("", _subtitle(content))
        if not raw_title:                     # başlığın tamamı satır içi başlık: "Tenbih"
            raw_title, subtitle = subtitle, ""
        title = _LEADING_NUMBER.sub("", _SEGMENT_NUMBER.sub("", raw_title)).strip()
        self.inline.clear()

        if is_root:
            node = self.book.root
            self.stack = [(level, node)]
            node.subtitle, node.toc_title = subtitle, title if title != node.title else None
            node.url = self.urls.get(block["page"])
            if _directive(content, "TocOnly") is not None:
                self.toc_only[level] = node
        elif _directive(content, "BookOnly") is not None:
            node = self.toc_only.pop(level, None) or self._printed_heading_of(level, title)
            if node is None and not self.book.root.children:      # künye sayfası: kitabın adının bir satırı
                self._paragraph({"type": "CenteredParagraph",
                                 "children": [c for c in content.get("children", []) if c.get("type") != "Meta"]})
                return
            if node is None:
                self.report.unmatched_book_only.append(f"{block['index']}: {title}")
                node = self._open_node(level, raw_title, title, subtitle, page=block["page"])
            else:
                if node.title != title and node is not self.book.root:   # kök, katalogdaki adıyla anılır
                    node.toc_title = node.toc_title or node.title
                    node.title = title
                node.subtitle = " ".join(filter(None, [node.subtitle, subtitle]))
        else:
            node = self._open_node(level, raw_title, title, subtitle,
                                   toc_title=_directive(content, "TocTitle") or None, page=block["page"])
            if _directive(content, "TocOnly") is not None:
                self.toc_only[level] = node

        self.subtitle_target = node
        self._hasiyeler(node.id, node, title_text)

    def _printed_heading_of(self, level: int, title: str) -> Node | None:
        """`TocOnly` eşi olmayan BookOnly başlık şu düğümlerin basılı başlığı olabilir:
        aynı seviyedeki açık düğüm, içindekiler adı bu başlığı içeriyorsa
        ("İkinci Makale (Unsuru'l-Belâğat)" -> "İkinci Makale"); ya da eserin kendisi."""
        if level == self.stack[0][0]:
            return self.book.root
        open_node = next((n for lvl, n in self.stack if lvl == level), None)
        if open_node and open_node.toc_title and fold(title) in fold(open_node.toc_title):
            return open_node
        return None

    def _open_node(self, level: int, raw_title: str, title: str, subtitle: str, *,
                   toc_title: str | None = None, page: str | None = None) -> Node:
        while len(self.stack) > 1 and self.stack[-1][0] >= level:
            self.stack.pop()
        for pending_level in [lvl for lvl in self.toc_only if lvl >= level]:
            del self.toc_only[pending_level]
        parent = self.stack[-1][1]
        info = parse_heading(raw_title)
        if info == HeadingInfo() and toc_title:      # Arapça başlık: "Birinci Bâb (اَلْبَابُ الْأَوَّلُ)"
            info = parse_heading(toc_title)
        slug_source = title if re.search(r"[a-z]", slugify(title)) else (toc_title or title)
        node = self.book.add_node(
            parent, local_id(info, slug_source, top_level=parent is self.book.root and not self.is_mecmua), title,
            type=info.type, number=info.number, heading=f"H{level}", subtitle=subtitle,
            toc_title=toc_title, url=self.urls.get(page))
        self.stack.append((level, node))
        return node

    def _inline_labels(self) -> dict[int, HeadingInfo]:
        labels = {}
        for position, block in enumerate(self.blocks):
            content = block["content"]
            if content["type"] in PARAGRAPH_KINDS and (label := _inline_label(content)):
                if info := parse_inline_label(label):
                    labels[position] = info
        return labels

    def _series_continues(self, node: Node) -> bool:
        """Açık satır içi serinin bir sonraki halkası, bir sonraki blok başlığından önce geliyor mu?"""
        for position in range(self.position + 1, len(self.blocks)):
            if _HEADING.fullmatch(self.blocks[position]["content"]["type"]):
                return False
            info = self.labels.get(position)
            if info and info.type == node.type and info.number and node.number and info.number > node.number:
                return True
        return False

    def _open_inline_node(self, label: str) -> None:
        info = parse_inline_label(label)
        if info is None or (self.current.type, self.current.number) == (info.type, info.number):
            return                                    # etiket yok ya da bölümün kendi başlığını tekrarlıyor
        same = next((i for i in range(len(self.inline) - 1, -1, -1) if self.inline[i].type == info.type), None)
        if same is not None:
            del self.inline[same:]                    # aynı serinin sonraki halkası: kardeş
        else:
            # Yeni seri: açık seri sonra sürüyorsa onun içindedir ("Birinci Hakikat"in "Esas"ları),
            # sürmüyorsa onun kardeşidir (beş "Kâr"dan sonra beş "Hasaret").
            while self.inline and not self._series_continues(self.inline[-1]):
                self.inline.pop()
        title = clean_label(label)
        self.inline.append(self.book.add_node(
            self.current, local_id(info, title, top_level=False), title,
            type=info.type, number=info.number, heading="inline"))
        self.report.inline_nodes += 1

    # --- metin

    def _description(self, content: dict) -> None:
        if self.subtitle_target is None:
            self.report.stray_descriptions += 1
            self._paragraph(content)
            return
        node = self.subtitle_target
        node.subtitle = " ".join(filter(None, [node.subtitle, inline_text(content).text]))

    def _paragraph(self, content: dict) -> None:
        label = _inline_label(content)
        if label:
            self._open_inline_node(label)
        if content["type"] == "Signature":             # her parça ayrı satır: "… nâmına" / "Said Nursî"
            text = Text.join([inline_text({"children": [c]}) for c in content.get("children", [])], "\n")
        else:
            text = inline_text(content)
        if not text.text and not text.footnotes:
            return
        kind = PARAGRAPH_KINDS.get(content["type"], "paragraph")
        extra = {}
        if text.is_arabic():
            kind = "arabic"
        elif content["type"] == "CenteredParagraph":
            extra["center"] = True
        if content["type"] == "ContinuedParagraph":
            extra["continued"] = True
        self._add(kind, text, extra)

    def _flush_poem(self) -> None:
        if self.poem:
            self._add("poem", Text.join(self.poem, "\n"), {})
            self.poem = []

    def _add(self, kind: str, text: Text, extra: dict) -> None:
        node = self.current
        record = self.book.add_paragraph(node, kind, text, **extra)
        self.last_paragraph = record
        self._hasiyeler(record["id"], node, text)

    def _hasiyeler(self, parent_id: str, node: Node, text: Text) -> None:
        for mark in text.footnotes:
            body = Text.join([inline_text(block) for block in mark.content], "\n")
            record = self.book.add_hasiye(parent_id, node, mark.offset, body)
            self._hasiyeler(record["id"], node, body)    # hâşiyenin hâşiyesi

    def _fill_gap(self, previous: int, block: dict) -> None:
        lost = self.missing.intersection(range(previous + 1, block["index"]))
        if not lost:
            return
        supplement = next((s for s in self.supplements if previous <= s.after < block["index"]), None)
        if supplement is not None:
            self._supplement(supplement)
        elif not self._restore_headings(block):
            self.book.gaps.append({
                "node_id": self.current.id, "missing_blocks": len(lost),
                "after": self.last_paragraph["id"] if self.last_paragraph else None,
            })

    def _restore_headings(self, block: dict) -> bool:
        """Eksikten sonraki sayfanın yol bilgisindeki, açık olmayan üst başlıkları açar."""
        if self.stack[0][0] != 0:            # kök bir başlıksa yol bilgisinin seviyeleri kaymıştır
            return False
        restored = False
        for level, crumb in enumerate(self.breadcrumbs.get(block["page"], [])[:-1], 1):
            open_node = next((n for lvl, n in self.stack if lvl == level), None)
            if open_node is not None and match_words(open_node.title) == match_words(crumb):
                continue
            # Aynı adlı önceki bölümün basılı yazılışı yol bilgisindekinden (düz tire) daha doğrudur.
            title = next((n.title for n in self.book.nodes() if match_words(n.title) == match_words(crumb)), crumb)
            self.inline.clear()
            self._open_node(level, title, title, "")
            self.report.restored_headings.append(f"{block['index']}: {title}")
            restored = True
        return restored

    def _supplement(self, supplement: Supplement) -> None:
        self.inline.clear()
        node = self._open_node(supplement.level, supplement.title, supplement.title, SUPPLEMENT_NOTE)
        for converted in self.supplements[supplement]:
            self.last_paragraph = add_converted(self.book, node, converted)
        self.report.supplemented.append(f"{supplement.after + 1}: {supplement.title}")


def parse_work(work: Work, source: BookBlocks,
               supplements: dict[Supplement, list[Converted]] | None = None) -> tuple[Book, ParseReport]:
    """`supplements`: eserin `SUPPLEMENTS` kayıtları ve başka baskıdaki paragrafları."""
    parser = _Parser(work, source, supplements or {})
    return parser.run(), parser.report
