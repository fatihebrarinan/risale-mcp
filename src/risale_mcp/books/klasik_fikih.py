"""Klasik eserler, E9 ve E10 (siyer ve fıkıh, `docs/e9-e10-secim.md`): başlıklı Shamela sürümlerinin ayrıştırıcısı.

    uv run python -m risale_mcp.fetch klasik
    uv run python -m risale_mcp.build ibn-hisam reddul-muhtar …

Paragraf kurma 1. dilimdeki gibidir (`books/klasik_openiti.py`: kaynağın satırı baskının paragrafı, yalnız sayfa
sınırında birleşir; tek beyit kendi paragrafı; muhakkikin dipnot işaretleri ayrılır). Kurallar ham verinin
incelemesinden (2026-12-02):

**Parça ve sayfa sınırı (B16, 2026-12-02; tefsirin A6 kuralı).** Atıf birimi "parça"dır (`unit: "parca"`, kimlik
`…/p012`, "› 12. parça"); eski `c` kimlikleri `kimlik_esleme` ile çözülür (`books/kimlik_eslemesi/b16-20261202/`).
Yalnız sayfa işareti taşıyan satır sayfa olayıdır (önceden düşüyordu: sayfa sınırında cümle yarıda bölünüyordu,
Bidâye'de Mâlikî görüşü yanlış okundu). Noktalaması seyrek eserde (100 kelimede `SOURCE_PARAGRAPHS_BELOW`'dan az
. ؟ !; ölçü ham satırlardan) kaynağın paragrafı sayfa sınırında da korunur: birleştirmek Kayrevânî'de 1.675,
Desûkî'de 1.139 kelimelik bloklar yapıyordu (`data/interim/b16/tur-01/a6-deneme.md`). Sık olanlarda (siyer,
Fethu'l-Muîn, Bidâye) sayfa sınırında bitmemiş paragraf sonrakiyle birleşir.

**Nüsha.** Fıkıh eserlerinin JK sürümlerinde başlık satırı yoktur; metin aynı ya da muteber bir baskının başlıklı
Shamela sürümünden alınır (`Plan.raw`). er-Risâle'nin Shamela sürümünde müellifin mukaddimesi yoktur: aynı baskının
(Dâru'l-Fikr) JK sürümünden alınır, notta yazılıdır.

**Başlık ağacı** üç türlüdür (`Plan.mode`):
- `levels`: OpenITI'nin seviye işareti (`### |`, `### ||`…); İbn Hişâm ve İbn Sa'd.
- `kinds`: tek seviyeli başlıklar, seviye başlığın ilk kelimesinden (`Plan.kinds`: كتاب > باب > فصل…); tür kelimesi
  taşımayan başlık ("[أركان الوضوء]", "[فرع …]", "[مطلب …]") en içteki türlü bölümün çocuğudur, ardışık olanlar
  kardeştir. Fıkıh eserleri.
- `flat`: düz liste; Uyûnü'l-Eser, İbn Kesîr.
Köşeli parantezli başlık baskının ya da Şâmile'nin eklediğidir, alt başlıkta öyle işaretlidir. Köşesiz ve tür kelimesi
taşımayan bir başlık açık paragrafın cümlesi bitmeden gelirse ya da ardından gelen satır noktalamayla sürüyorsa
metindir (1. dilimin kuralı): metne geri katılır. Tür kelimesiyle başlayan başlık (كتاب, باب, فصل) her zaman bölüm açar:
er-Risâle'nin noktalamasız metninde cümle sonu bilinemiyor. Yalnız sayı olan başlık ("2 -": İbn Kesîr'de liste maddesi) sonraki satırın başına katılır.
Atılanlar (`Plan.skip` ve `_DROP`): Şâmile'nin sayfa katmanı işaretleri ("[رد المحتار]", "[حاشية الدسوقي]"), cilt
satırları ("المجلد الثاني"), sayfa etiketleri ("[ص: 22]").

**Metin katmanı (`matn`).** Reddü'l-Muhtâr, Hâşiyetü'd-Desûkî, Merâki'l-Felâh ve Fethu'l-Muîn'in Shamela sürümleri
baskının sayfa üstündeki metnini `<span class="matn">…</span><span class="matn-hr">` ile ayırır (Reddü'l-Muhtâr'da
Haskefî'nin ed-Dürrü'l-Muhtâr'ı, Desûkî'de Derdîr'in eş-Şerhu'l-Kebîr'i, öbür ikisinde müellifin kendi metni). Bir
bölümde metin varsa bölüm iki alt bölüm açar: "المتن" (`metin`, katman: `authority: metin`, `by`) ve şerh ya da hâşiye
(`serh`); bölümün metin parçaları birincisine, öbürleri ikincisine kitap sırasıyla girer. Böylece sayfa sınırında
bölünen paragraflar kendi katmanında birleşir; bedeli, aynı bölüm içinde metin ve şerh sayfa sayfa değil bölüm bölüm
okunur (başlıklar ve sıra kaynağındır). Metin parçası olmayan bölümün metni bölümün kendisindedir.

**Bâbın metni başlıktan önce** (B20 K2.1, kullanıcının kararı 2026-12-07). Baskıda yeni bâbın metni sayfanın üstünde
durur, Şâmile'nin başlığı ise şerhin başında, sonra gelir: metnin "فصل في أحكام صلاة السفر (سن) …" satırı önceki
bölümün metnine düşüyordu (Desûkî'de yolcu namazının metni "الاستخلاف"in altında). Başlık açılırken önceki bölümün
metin katmanının son `CARRY_LINES` satırından biri tür kelimesiyle (كتاب, باب, فصل) başlıyor ve yeni başlığın
kelimelerini ilk `CARRY_WORDS` kelimesinde taşıyorsa, o satır ve ardından gelen metin satırları yeni bölümün metnine
geçer (`_Book._carry`).
"""

import re
from dataclasses import dataclass, field

from risale_mcp import openiti
from risale_mcp.books import klasik_openiti as K
from risale_mcp.books.tefsir_openiti import SOURCE_PARAGRAPHS_BELOW
from risale_mcp.books.klasik_serh import _title, fold
from risale_mcp.books.model import Book, Node
from risale_mcp.books.openiti_writer import Writer
from risale_mcp.catalog import Work
from risale_mcp.paths import RAW_DIR

EDITION_HEADING = "Başlık baskının ya da Şâmile'nin eklediği (köşeli parantezli)"
_OPEN = re.compile(r'<span[^>]*class="matn">')
_CLOSE = re.compile(r'</span>\s*<span[^>]*class="matn-hr">\s*</span>')
CARRY_LINES = 5            # K2.1: önceki bölümün metninin son bu kadar satırına bakılır…
CARRY_WORDS = 12           # …başlığın kelimeleri satırın ilk bu kadar kelimesinde olmalı
CARRY_KINDS = frozenset(fold(w) for w in ("كتاب", "باب", "فصل"))
_DROP = re.compile(r"^(?:المجلد\s+\S+|\[?ص:\s*\d+\]?|PARATEXT\|?|EDITOR\|?|\d+\s*-?|[.\s]+)$")
_NUMBER = re.compile(r"^\d+\s*-$")
_EDITOR_MARK = re.compile(r"\s?\[\d+\]")        # Uyûnü'l-Eser: muhakkikin dipnot işareti "[2]"
_DIGITS = re.compile(r"^(?:[0\s]+|-?\s*المجلد\s+\S+)$")   # Fethu'l-Muîn'in "000…" satırı, cilt satırı
FIQH_KINDS = {"كتاب": 1, "باب": 2, "فصل": 3}
# Siyerde başlığın ilk kelimesi (katlanmış): bunlarla başlayan ve noktayla bitmeyen başlık bölüm açar
HEAD_WORDS = {"ذكر", "غزوه", "سريه", "باب", "فصل", "وفد", "سنه", "كتاب", "تتمه", "بقيه", "بعث", "قصه", "خبر", "حديث",
              "اسلام", "امر", "قدوم", "صفه", "مقدمه", "جماع", "وفاه", "هجره", "حجه", "عمره", "فتح", "يوم", "مولد", "نسب"}


@dataclass(frozen=True)
class Layer:
    by: str                          # metnin sahibi
    subtitle: str                    # "المتن" bölümünün alt başlığı
    body: str                        # şerh ya da hâşiye bölümünün başlığı ("الحاشية", "الشرح")
    body_subtitle: str


@dataclass(frozen=True)
class Plan:
    raw: str                                     # ham verinin anahtarı (`data/raw/openiti/<raw>.txt`)
    mode: str                                    # levels | kinds | flat
    start: K.Mark | None = None                  # bu satırdan önceki alınmaz (Şâmile künyesi)
    end: K.Mark | None = None                    # bu satırdan itibaren alınmaz (baskının kapanışı, fihrist)
    kinds: dict = field(default_factory=dict)
    skip: tuple[str, ...] = ()                   # atılan başlıklar (katlanmış, köşesiz)
    layer: Layer | None = None
    preface: str = "مقدمة"                       # ilk başlıktan önceki metnin bölüm adı
    intro: K.Mark | None = None                  # muhakkikin girişi: buradan `start`'a kadar
    notes: tuple[str, ...] = ()


@dataclass
class Report(K.Report):
    rejected: list[str] = field(default_factory=list)
    density: float = 0.0                         # 100 kelimede . ؟ ! (B16: seyrekse sayfada birleşmez)
    layers: int = 0
    carried: int = 0                             # K2.1: bâbın başlıktan önce gelen metni yeni bölüme geçti
    shamela_headings: int = 0
    split: int = 0                               # cümlesi bitmeden gelen köşeli başlıklar (paragraf bölündü)
    editor_marks: int = 0
    empty: int = 0                               # metni olmayan yaprak başlıklar (tekrar eden başlık): atıldı


SHAMELA_SOURCE = "Metin Şâmile sürümünden ({}): JK sürümünde başlık satırı yok."
PLANS: dict[str, Plan] = {
    # ---------------------------------------------------------------- siyer (E9)
    "ibn-hisam": Plan(
        "ibn-hisam", "levels", end=K.Mark("انتهى الجزء الرابع من سيرة"),
        notes=("Başlıklar baskının (Sakkâ, Ebyârî, Şelebî); parantezli alt başlıklar muhakkiklerin eklediğidir.",
               "Baskının cilt sonu satırları metinde kaldı; son satır (\"انتهى الجزء الرابع…\") alınmadı.")),
    "tabakat": Plan(
        "tabakat", "levels", end=K.Mark("=PARATEXT|", 9),
        notes=("Başlıklar sürümün (OpenITI'nin mARkdown'u, baskının bölümleriyle); rivayetlerin başındaki numaralar "
               "baskının (Ali Muhammed Ömer).", "Cilt sonlarındaki kapanış satırları (\"آخر الطبقة…\") metinde "
               "kaldı; kitabın sonundaki kapanış (son \"PARATEXT\" işaretinden sonrası) ve cilt satırları "
               "(\"المجلد الخامس\") alınmadı.")),
    "uyunul-eser": Plan(
        "uyunul-eser", "flat",
        notes=("Başlıklar baskının (Dâru'l-Kalem); cilt satırları (\"المجلد الثاني\") alınmadı.",)),
    "sire-ibn-kesir": Plan(
        "sire-ibn-kesir", "flat", intro=K.Mark("=تقديم"), start=K.Mark("=ذكر أخبار العرب"),
        notes=("İbn Kesîr'in el-Bidâye ve'n-Nihâye'sinin siyer kısmı, Mustafa Abdülvâhid'in ayrı baskısı (Dâru'l-"
               "Ma'rife); muhakkikin takdimi ayrı katmandır.", "Başlıklar baskının; \"2 -\" gibi sayı satırları "
               "liste maddesidir, metne katıldı.")),
    # ---------------------------------------------------------------- fıkıh (E10)
    "reddul-muhtar": Plan(
        "reddul-muhtar-shamela", "kinds", kinds=FIQH_KINDS, skip=("رد المحتار",),
        layer=Layer("Alâüddîn el-Haskefî",
                    "Metin: Haskefî'nin ed-Dürrü'l-Muhtâr'ı (içinde Timurtâşî'nin Tenvîrü'l-Ebsâr'ı); İbn Âbidîn'in "
                    "sözü değil", "الحاشية", "İbn Âbidîn'in hâşiyesi (Reddü'l-Muhtâr)"),
        notes=(SHAMELA_SOURCE.format("Shamela0021613, Dâru'l-Fikr"),
               "Baskı sayfanın üstünde Haskefî'nin ed-Dürrü'l-Muhtâr'ını, altında İbn Âbidîn'in hâşiyesini verir; "
               "Şâmile bunu ayırmıştır: her bölümde \"المتن\" ve \"الحاشية\" alt bölümleri.")),
    "mecmaul-enhur": Plan(
        "mecmaul-enhur-shamela", "kinds", kinds=FIQH_KINDS, end=K.Mark("قد تم طبع هذين الشرحين"),
        notes=(SHAMELA_SOURCE.format("Shamela0021644, Dâru İhyâi't-Türâsi'l-Arabî"),
               "Halebî'nin Mülteka'l-Ebhur'u şerhin içinde ayraçla \"( … )\" geçer; ayrı katman değildir.",
               "Baskının kapanış satırı (\"قد تم طبع هذين الشرحين…\") alınmadı.")),
    "merakil-felah": Plan(
        "merakil-felah", "kinds", kinds=FIQH_KINDS,
        layer=Layer("Hasan eş-Şürünbülâlî",
                    "Metin: Şürünbülâlî'nin Nûru'l-Îzâh'ı (müellifin kendi metni; şerhte tırnakla da geçer)",
                    "الشرح", "Merâki'l-Felâh (Nûru'l-Îzâh'ın şerhi)"),
        notes=("Baskı (el-Mektebetü'l-Asriyye) sayfanın üstünde Nûru'l-Îzâh'ı, altında şerhi verir; her bölümde "
               "\"المتن\" ve \"الشرح\" alt bölümleri.",)),
    "mugnil-muhtac": Plan(
        "mugnil-muhtac-shamela", "kinds", kinds=FIQH_KINDS, skip=("مغني المحتاج",),
        notes=(SHAMELA_SOURCE.format("Shamela0011444BK2, Dâru'l-Kütübi'l-İlmiyye"),
               "Nevevî'nin Minhâcü't-Tâlibîn'i şerhin içinde ayraçla \"( … )\" geçer; ayrı katman değildir.")),
    "fethul-muin": Plan(
        "fethul-muin-shamela", "kinds", kinds=FIQH_KINDS,
        layer=Layer("Zeynüddîn el-Melîbârî",
                    "Metin: Melîbârî'nin Kurretü'l-Ayn'ı (müellifin kendi metni; şerhte de geçer)",
                    "الشرح", "Fethu'l-Muîn (Kurretü'l-Ayn'ın şerhi)"),
        notes=(SHAMELA_SOURCE.format("Shamela0011327, Dâru İbn Hazm"),
               "Baskı sayfanın üstünde Kurretü'l-Ayn'ı, altında şerhi verir; her bölümde \"المتن\" ve \"الشرح\".")),
    "hasiyetud-desuki": Plan(
        "hasiyetud-desuki-shamela", "kinds", kinds=FIQH_KINDS, skip=("حاشية الدسوقي",),
        layer=Layer("Ahmed ed-Derdîr",
                    "Metin: Derdîr'in eş-Şerhu'l-Kebîr'i (içinde Halîl'in Muhtasar'ı ayraçla); Desûkî'nin sözü değil",
                    "الحاشية", "Desûkî'nin hâşiyesi"),
        notes=(SHAMELA_SOURCE.format("Shamela0021604, Dâru'l-Fikr"),
               "Baskı sayfanın üstünde Derdîr'in eş-Şerhu'l-Kebîr'ini, altında Desûkî'nin hâşiyesini verir; her "
               "bölümde \"المتن\" ve \"الحاشية\" alt bölümleri.")),
    "risale-kayrevani": Plan(
        "risale-kayrevani-shamela", "kinds", kinds=FIQH_KINDS,
        notes=(SHAMELA_SOURCE.format("Shamela0011373, Dâru'l-Fikr"),
               "Müellifin mukaddimesi Şâmile sürümünde yok: aynı baskının JK sürümünden (JK000171) alındı.")),
    "kessaful-kina": Plan(
        "kessaful-kina-shamela", "kinds", kinds=FIQH_KINDS,
        notes=(SHAMELA_SOURCE.format("Shamela0021642, Dâru'l-Kütübi'l-İlmiyye"),
               "Haccâvî'nin el-İknâ'ı şerhin içinde ayraçla \"( … )\" geçer; ayrı katman değildir.")),
    "ravzul-murbi": Plan(
        "ravzul-murbi-shamela", "kinds", kinds=FIQH_KINDS,
        notes=(SHAMELA_SOURCE.format("Shamela0001679, Dâru'l-Müeyyed ve Müessesetü'r-Risâle"),
               "Haccâvî'nin Zâdü'l-Müstakni'i şerhin içinde ayraçla \"( … )\" geçer; ayrı katman değildir.")),
    "bidayetul-muctehid": Plan(
        "bidayetul-muctehid-shamela", "kinds",
        kinds={"كتاب": 1, "الجمله": 2, "الباب": 3, "باب": 3, "الفصل": 4, "فصل": 4, "القسم": 5},
        notes=(SHAMELA_SOURCE.format("Shamela0021739, Dâru'l-Hadîs 2004"),)),
}


@dataclass
class _Section:
    node: Node
    matn: list = field(default_factory=list)     # ("line" | "page", openiti.Paragraph)
    body: list = field(default_factory=list)


class _Book:
    """Başlık ağacı ve bölüm bölüm yazım (metin katmanı bölüm kapanınca yazılır: modülün açıklaması)."""

    join_pages = True                                 # B16: noktalaması seyrek eserde kapalı (`parse`)

    def __init__(self, book: Book, work: Work, plan: Plan, report: Report) -> None:
        self.book, self.work, self.plan, self.report = book, work, plan, report
        self.w = Writer(book, report)
        self.stack: list[tuple[int, Node]] = [(0, book.root)]
        self.counts: dict[str, int] = {}
        self.section: _Section | None = None

    def add_node(self, parent: Node, title: str, subtitle: str | None) -> Node:
        self.counts[parent.id] = k = self.counts.get(parent.id, 0) + 1
        node = self.book.add_node(parent, str(k), title, **({"subtitle": subtitle} if subtitle else {}))
        self.report.sections += 1
        return node

    def open(self, node: Node) -> None:
        self.close()
        self.section = _Section(node)

    def _carry(self, title: str) -> list:
        """Önceki bölümün metin katmanının sonundaki, yeni başlığın bâbını açan satır ve ardındakiler (K2.1)."""
        s = self.section
        if s is None or not self.plan.layer:
            return []
        want = [w for w in fold(re.sub(r"[()\[\]]", " ", title)).split() if w not in CARRY_KINDS]
        if not want:
            return []
        lines = [k for k, (kind, _) in enumerate(s.matn) if kind == "line"]
        for k in lines[-CARRY_LINES:]:
            words = fold(re.sub(r"[()\[\]]", " ", s.matn[k][1].text)).split()
            if words and words[0] in CARRY_KINDS and all(w in words[1:CARRY_WORDS] for w in want):
                moved, s.matn[k:] = s.matn[k:], []
                self.report.carried += 1
                return moved
        return []

    def place(self, title: str, level: int, subtitle: str | None) -> Node:
        carried = self._carry(title)
        self.close()
        while len(self.stack) > 1 and self.stack[-1][0] >= level:
            self.stack.pop()
        node = self.add_node(self.stack[-1][1], title, subtitle)
        self.stack.append((level, node))
        self.section = _Section(node, matn=carried)
        return node

    def last_body(self) -> openiti.Paragraph | None:
        if self.section is None:
            return None
        return next((p for kind, p in reversed(self.section.body) if kind == "line"), None)

    def _write(self, node: Node, events: list) -> None:
        self.w.start(node)
        asm = K.Assembler(self.w, self.report, join_pages=self.join_pages)
        for kind, p in events:
            if kind == "page":
                asm.page(p)
            else:
                asm.add(p)
        self.w.flush()

    def close(self) -> None:
        s, self.section = self.section, None
        if s is None:
            return
        has_matn = any(kind == "line" for kind, _ in s.matn)
        if not has_matn:
            if any(kind == "line" for kind, _ in s.body):
                self._write(s.node, s.body)
            return
        layer = self.plan.layer
        m = self.book.add_node(s.node, "metin", "المتن", subtitle=layer.subtitle)
        m.extra.update({"authority": "metin", "by": layer.by})
        self.report.layers += 1
        self._write(m, s.matn)
        if any(kind == "line" for kind, _ in s.body):
            self._write(self.book.add_node(s.node, "serh", layer.body, subtitle=layer.body_subtitle), s.body)


def _pieces(p: openiti.Paragraph, in_matn: bool) -> tuple[list[tuple[bool, openiti.Paragraph]], bool]:
    """Satırı metin işaretlerinden böler: (katman mı, parça) listesi ve satır sonundaki durum."""
    out, at, text = [], 0, p.text
    if not text and p.breaks:                             # yalnız sayfa işareti: sayfa olayı olarak kalır (B16)
        return [(in_matn, p)], in_matn
    marks = sorted([(m.start(), m.end(), True) for m in _OPEN.finditer(text)]
                   + [(m.start(), m.end(), False) for m in _CLOSE.finditer(text)])
    for start, end, opens in marks + [(len(text), len(text), None)]:
        if start > at:
            piece = text[at:start]
            breaks = [(a - at, pg) for a, pg in p.breaks if at <= a <= start]
            out.append((in_matn, openiti.Paragraph(p.raw, piece, None, [], breaks, p.page, p.end_page)))
        at = end
        if opens is not None:
            in_matn = opens
    return out, in_matn


def _heading_title(p: openiti.Paragraph) -> tuple[str, bool]:
    """Başlığın metni ve köşeli parantezli (baskının/Şâmile'nin eklediği) olup olmadığı."""
    raw = _title(p)
    raw = re.sub(r"^[-:]\s*", "", raw).strip()
    bracketed = raw.startswith("[")
    title = raw.strip("[] ").rstrip(" :").lstrip(": ").strip()
    if title.startswith("(") and title.endswith(")"):
        title = title[1:-1].strip()
    return " ".join(title.split()), bracketed


def _level(plan: Plan, p: openiti.Paragraph, title: str) -> int:
    if plan.mode == "levels":
        return p.level or 1
    if plan.mode == "flat":
        return 1
    words = fold(title).split()
    return plan.kinds.get(words[0], 9) if words else 9


def _prune(node: Node) -> int:
    """Metni ve alt bölümü olmayan başlıklar atılır (Şâmile'nin tekrar eden başlıkları: "الباب الثاني" iki kez)."""
    n = 0
    for child in list(node.children):
        n += _prune(child)
        if not child.children and not child.paragraph_count:
            node.children.remove(child)
            n += 1
    return n


def _risale_preface(raw_root) -> list[openiti.Paragraph]:
    """er-Risâle'nin mukaddimesi: JK sürümünde besmeleden ilk bâba kadar; JK'nın satır işareti " | " atılır."""
    P = openiti.load("risale-kayrevani", raw_root).paragraphs
    out = []
    for p in P:
        text = p.text.replace(" | ", " ").replace("|", " ")
        text = " ".join(text.split())
        if text.startswith("باب ما تنطق به الألسنة"):
            break
        if not out and not text.startswith("بسم الله"):
            continue
        cut = len(text)
        out.append(openiti.Paragraph(p.raw, text, None, [], [(min(a, cut), pg) for a, pg in p.breaks],
                                     p.page, p.end_page))
    return out


def density(P: list[openiti.Paragraph]) -> float:
    """100 kelimede . ؟ ! sayısı (başlıklar hariç); tefsirin A6 ölçüsü."""
    words = marks = 0
    for p in P:
        if p.level:
            continue
        words += len(p.text.split())
        marks += sum(p.text.count(c) for c in ".؟!")
    return 100 * marks / max(words, 1)


def parse(work: Work, raw_root=RAW_DIR / "openiti") -> tuple[Book, Report]:
    plan = PLANS[work.slug]
    K.MARKS["removed"] = 0
    P = openiti.load(plan.raw, raw_root).paragraphs
    report, book = Report(), K._book(work)
    book.meta["source"]["version"] = plan.raw
    book.meta["unit"] = "parca"                          # B16: kimlik `…/p012` (eski `c` kimlikleri eşlemede)
    b = _Book(book, work, plan, report)
    start = plan.start.find(P) if plan.start else 0
    end = plan.end.find(P, start) if plan.end else len(P)
    report.density = density(P[start:end])
    b.join_pages = report.density >= SOURCE_PARAGRAPHS_BELOW

    if plan.intro:                                       # muhakkikin girişi: ayrı katman
        node = b.add_node(book.root, "تقديم", f"Muhakkikin girişi ({work.editor}): müellifin metni değil")
        node.extra.update({"authority": "muhakkik", "by": work.editor})
        b.open(node)
        prefix = ""
        for p in P[plan.intro.find(P) + 1:start]:
            if p.level:
                prefix = f"{_heading_title(p)[0]} "          # liste maddesinin numarası
                continue
            text = K._clean(p.text)
            if not text or K._JUNK.match(text):
                if p.breaks:
                    b.section.body.append(("page", p))
                continue
            b.section.body.append(("line", K._line(p, prefix + text)))
            prefix = ""
        b.close()

    pre = b.add_node(book.root, plan.preface, K.NO_TITLE)
    b.open(pre)
    if work.slug == "risale-kayrevani":
        for p in _risale_preface(raw_root):
            b.section.body.append(("line", K._line(p, K._clean(p.text))))
    in_matn = False
    prefix = ""                                          # sayı başlığı: sonraki satırın başına
    for i in range(start, end):
        p = P[i]
        if p.level:
            title, bracketed = _heading_title(p)
            if re.fullmatch(r"\d+\s*-?", title):
                if plan.mode == "flat":
                    prefix = f"{title} "                  # liste maddesinin numarası: sonraki satırın başına
                report.dropped += 1
                continue
            if not title or _DROP.match(title) or not re.search(r"[ء-ي]", title) \
                    or fold(title) in {fold(s) for s in plan.skip}:
                report.dropped += 1
                continue
            report.shamela_headings += 1
            last = b.last_body()
            nxt = next((c for x in P[i + 1:i + 5] if not x.level
                        for c in [_OPEN.sub("", _CLOSE.sub("", K._clean(x.text))).strip()]
                        if c and not K._JUNK.match(c) and not c.startswith("...")), "")
            mid = last is not None and not K._ends(K.Para(last)) and not in_matn
            words = fold(title).split()
            kind = (plan.mode == "kinds" and _level(plan, p, title) < 9) or \
                (plan.mode == "flat" and words[0] in HEAD_WORDS and not title.endswith("."))
            if not bracketed and not kind and plan.mode != "levels" and (mid or nxt.startswith(K.CONTINUES)):
                report.inline.append(title)               # metnin içine düşmüş başlık: metne geri
                target = b.section.matn if in_matn else b.section.body
                target.append(("line", K._line(p, title)))
                continue
            if bracketed and mid:
                report.split += 1
            b.place(title, _level(plan, p, title), EDITION_HEADING if bracketed else K.EDITION_HEADING)
            continue
        pieces, after = _pieces(p, in_matn)
        for matn, piece in pieces:
            text = K._clean(piece.text)
            if work.slug == "uyunul-eser":
                n = len(_EDITOR_MARK.findall(text))
                if n:
                    report.editor_marks += n
                    text = _EDITOR_MARK.sub("", text)
            target = b.section.matn if matn and plan.layer else b.section.body
            if not text or K._JUNK.match(text) or _DIGITS.match(text):
                if piece.breaks:
                    target.append(("page", piece))
                continue
            line = K._line(piece, f"{prefix}{text}" if prefix else text)
            prefix = ""
            target.append(("line", line))
        in_matn = after
    b.close()
    if not pre.paragraph_count and not pre.children:
        book.root.children.remove(pre)
    report.empty = _prune(book.root)
    notes = plan.notes
    if report.editor_marks:
        notes += (f"Muhakkikin dipnot işaretleri (\"[2]\", {report.editor_marks}) metinden ayrıldı; dipnotların "
                  "kendisi kaynakta yok (OpenITI).",)
    for note in notes:
        book.notes.append({"node_id": book.root.id, "after": None, "text": note})
    if K.MARKS["removed"]:
        book.notes.append({"node_id": book.root.id, "after": None,
                           "text": f"Muhakkikin dipnot işaretleri ({K.MARKS['removed']}) metinden ayrıldı; "
                                   "dipnotların kendisi kaynakta yok (OpenITI)."})
    K._printed_on_nodes(book)
    return book, report

