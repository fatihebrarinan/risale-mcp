"""Hadis katmanı: Risale'deki hadislerin rivayetlerle eşlenmesi ve dayanağı.

    uv run python -m risale_mcp.fetch hadis     # data/raw/{sanadset,hadith_api,nurpedia}
    uv run python -m risale_mcp.hadis           # veritabanındaki parçalar -> data/library/hadis/matches.json
    uv run python -m risale_mcp.build_db        # eşlemeler veritabanına (her profil)

Hüküm verilmez: bir parçanın hadis olup olmadığına kimse karar vermez, kanıtı gösterilir (kullanıcı hadis âlimi
değildir, örneklemi elle denetlemek yerine kanıtlar üst üste konur). Kaynağın işareti değişmez (`arabic_kinds`).
Dayanak (`arabic.hadith_support`), en güçlüden:

    found         Arapçası bir rivayette kelime sınırlarıyla tam geçiyor ve rivayeti ayırt edecek kadar uzun
    partly_found  bir rivayet parçanın yarısından çoğunu ya da aynı harfleri kelime sınırı tutmadan taşıyor:
                  kısaltılmış, değiştirilmiş ya da mânen nakil olabilir
    located_chapter  kısa parça, bu geçişin künyesindeki kitabın anılan bölümünde kelime sınırıyla geçiyor
    read_chapter  künyenin bölgesindeki (Kütüb-i Sitte, Muvatta; bâb ya da kitap içi sıra) bir rivayeti iki kör okuyucu
                  aynı söz dedi (`hadis_bolge.py`; kullanıcının kararıyla bulundu sayılır, 2026-11-03)
    cited         tam metni ayırt edilemedi, ama hadis kitabı künyesi var (kaynakça, risaleoku meali, nurpedia)
    phrase_found  sözler bir rivayette geçiyor, ama rivayeti ayırt etmeye kısa ve künyesi yok
    marked        yalnız kaynak hadis diye işaretlemiş
    unsupported   yalnız yanındaki söz ya da hiçbir şey

`MIN_MATCH` harften kısa parça derlemde aranmaz: kalıp sözler rastgele tutar. `MIN_IDENTIFY` kelimeden kısa eşleşme
rivayeti kanıtlamaz: müellifin hadis işaretsiz Arapçasından 4 ve daha az kelimelilerin %20'si derlemde tutuyor, 5 ve
üstü %0,6 (`hadis_eval`; harf sayısı ayırt etmiyor, iskelet kısadır). Künye kısa parçada anahtara yayılmaz: aynı kısa ifade başka yerde başka hadisin parçası olabilir.
Künyeli arama (`Corpus.locate`) geçiş başınadır ve yalnız kısa parçaya uygulanır. Karşı sınama (`hadis_eval`): künyeler
karıştırılınca kitap düzeyinde tutma gerçek künyeyle aynıdır (2–4 kelime, ayar kümesi: gerçek %31–35, karışık %27–36),
kitapta geçmek kanıt değildir ve saklanmaz. Bölüm düzeyinde gerçek %10–25, karışık %1–4: yalnız o kanıttır. "…" ve "الخ" ile atlanan parçanın her kesimi aynı rivayette aranır. "Bulunamadı" hadis olmadığı anlamına gelmez;
müellif hadisi çoğu yerde kendi ifadesiyle yazar (`docs/hadis-plani.md`). Sanadset'in kitapları arasında tefsir ve tabakât da var: eşleşme rivayettir, her zaman hadis kitabı değil.
Derece yalnız Hadith API'dendir, âlimin adıyla; Buhârî ve Müslim'de hadis başına derece yoktur, verilmez.

B19 (kullanıcının kararları, 2026-12-07): Feyz ve Keşf'te eşleşme yalnız maddenin lemmasına bakar, şerhte tahric
sözünün yanında anılan söz ayrı tutulur (`Mentions`, `mentioned`, K9.1 C); künyenin numarası kütüphanedeki rivayetin
numarasıysa ("Câmiu's-Sağîr, no: N" = `feyz/N`, Kenz) parça o rivayette aranır (`_by_number`, K14.4, K22.1).
Müslim'in kitap içi sırası tarik kayıtları sayılmadan hesaplanınca künye–bölge ölçüsü düştü (pencere 10'da 9 / 23'ten
6 / 23'e; nâşirlerin numarası ne kütüphanenin ne Hadith API'nin kitap içi sırasıdır, oran 0,68–0,85), değişmedi (K5.1).

Tam derlem ham veride durur; `matches.json` yalnız eşleşenleri taşır (ileride `hadis` profili bütününü kuracak).

Kullanıcının kararları (hüküm verilmez, kanıt gösterilir): Elbânî, Zübeyr Ali Zâî ve Salim el-Hilâlî'nin dereceleri
alınmaz (`EXCLUDED_GRADERS`, 2026-12-02); Buhârî ve Müslim'de araç `collection_note` der, model "sahih" diye hüküm
vermez. Mevzu ve zayıf rivayet derleyen kitaplar (`CAUTION_BOOKS`, adından) sonda sıralanır, `book_note` taşır: orada
bulunmak "sağlam" demek değildir ("اختلاف امتي رحمة" yalnız böyle kitaplarda). İhyâ hadis kitabı sayılmaz; hurûf-u
mukattaa hadis adayı olmaz. Türkçe mealler alınmaz (mütercimleri belli değil); risaleoku'nun Kütüb-i Sitte'si
kullanılmadı (Arapçası %0,9, Türkçe telif eseri gibi); Dorar kullanılmaz (`docs/izinler.md`). Risale'nin hadisleri
bugün yalnız hadis kütüphanesiyle eşlenir (HA2; Sanadset rivayet kaynağı değil).

Kaynakçanın hadis satırı (`Library.embedded`, `citations.embedded_lines`): metin künyedeki kitapta kelimesi kelimesine
bulunduysa ya da kısa parça künyenin bölümündeyse notsuz, `partly_found` künyedeki kitapta ise "lafız farkıyla
bulundu", künyenin bölgesinde iki kör okuyucu aynı söz dediyse "okumayla bulundu" (kullanıcının kararı, 2026-11-03),
öbürleri "doğrulanmadı". Künyenin ham metni `hadis_kunye.parse`'ta künyenin bittiği yerde kesilir. Model okumaları
(`hadis_okumalar.py`, `readings.json`) yalnız `kisisel` profilde yüklenir; hadisçi görmeden genel sunucuya çıkmaz.
"""

import csv
import html
import json
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from risale_mcp.arabic_kinds import HADITH_BOOKS
from risale_mcp.db import connect
from risale_mcp.hadis_kitaplar import BY_ID
from risale_mcp.hadis_kunye import Citation, parse as parse_citation
from risale_mcp.paths import DB_PATH, HADIS_PATH, RAW_DIR, ROOT
from risale_mcp.quran import pieces, skeleton
from risale_mcp.sources.hadis import COLLECTIONS

MIN_MATCH = 10          # derlemde aranan en kısa iskelet (harf)
MIN_IDENTIFY = 5        # rivayeti ayırt eden en az kelime
MIN_LOCATE = 2          # künyeli aramada en az kelime
MIN_WINDOW = 12         # kısmi eşlemede pencere
PARTIAL = 0.5           # kısmi eşleme için aynı rivayette geçmesi gereken pencere oranı
MAX_REPORTS = 8         # bir parça için saklanan en çok rivayet
MAX_HITS = 3000         # bir dizinin izlendiği en çok geçiş (kalıp sözler)

TITLES = {"bukhari": "Sahîh-i Buhârî", "muslim": "Sahîh-i Müslim", "abudawud": "Sünen-i Ebû Dâvûd",
          "tirmidhi": "Sünen-i Tirmizî", "nasai": "Sünen-i Nesâî", "ibnmajah": "Sünen-i İbn Mâce",
          "malik": "Muvatta", "nawawi": "Nevevî'nin Kırk Hadisi", "qudsi": "Kudsî Hadisler",
          "dehlawi": "Dihlevî'nin Kırk Hadisi"}
# Hadith API'de bulunanlar Sanadset'ten alınmaz: aynı rivayet iki kez çıkmasın, dereceli olan kalsın.
IN_HADITH_API = {"صحيح البخاري", "صحيح مسلم", "سنن أبي داود", "جامع الترمذي", "سنن النسائى الصغرى",
                 "سنن ابن ماجه", "موطأ مالك رواية يحيى الليثي"}
# Önce gelen büyük hadis kitapları; adı zayıf ya da mevzu rivayet derlediğini söyleyenler en sonda (`CAUTION_BOOKS`).
MAIN_BOOKS = ("مسند أحمد بن حنبل", "صحيح ابن حبان", "المستدرك على الصحيحين", "صحيح ابن خزيمة", "السنن الكبرى للبيهقي",
              "السنن الكبرى للنسائي", "المعجم الكبير للطبراني", "المعجم الأوسط للطبراني", "مصنف ابن أبي شيبة",
              "مصنف عبد الرزاق", "شعب الإيمان للبيهقي", "مسند أبي يعلى الموصلي",
              # kütüphanenin kitapları (HA2): Türkçe başlıklarıyla
              "Müsned", "el-Müstedrek ale's-Sahîhayn", "el-İhsân fî Takrîbi Sahîhi İbn Hibbân", "Sünen-i Dârimî",
              "el-Mu'cemü's-Sağîr")
CAUTION_BOOKS = re.compile(r"موضوع|الضعفاء|الضعيف|المجروحين|الأباطيل|تنزيه الشريعة|اللآلئ|Keşfü'l-Hafâ")
_ETC = skeleton("الخ")
ATTRIBUTION = {"hadith_api": "Hadith API (github.com/fawazahmed0/hadith-api), Unlicense",
               "openiti": "OpenITI (KITAB project), JK editions, CC BY-NC-SA 4.0",
               "sanadset": "Sanadset 650K (Mghari, Bouras, El Hibaoui, Data in Brief 2022), CC BY 4.0",
               "kutuphane": "OpenITI (KITAB project), CC BY-NC-SA 4.0; the edition is in the book's record"}
# HA2 (kullanıcının kararı, 2026-11-06): eşleşme yalnız kütüphanedeki kitaplardan. Kütüb-i Sitte ve Muvatta Hadith
# API'den gelir (kimlikleri ve âlimlerin dereceleri onda; okuma bağları bu kimliklere bağlı), öbür kitaplar
# `data/library/hadis/kutub/`'tan (`hadis_openiti.py`). Sanadset rivayet kaynağı değildir (`--sanadset` eskisini kurar).
LIBRARY_COLLECTIONS = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik")
# B15.5 (kullanıcının kararı, 2026-12-02; bir kullanıcının geri bildirimi): Hadith API'nin derece listesinden Ehl-i
# Hadis çizgisindeki âlimlerin dereceleri alınmaz (Salim el-Hilâlî Elbânî'nin talebesi, aynı gün eklendi). Öbürleri kalır.
EXCLUDED_GRADERS = frozenset({"Al-Albani", "Zubair Ali Zai", "Salim al-Hilali"})


def kept_grades(grades) -> tuple[tuple[str, str], ...]:
    """Derece listesi ([âlim, derece] ya da {"name", "grade"}), alınmayan âlimler çıkmış."""
    out = []
    for g in grades or ():
        name, grade = (g["name"], g["grade"]) if isinstance(g, dict) else (g[0], g[1])
        if name not in EXCLUDED_GRADERS:
            out.append((name, grade))
    return tuple(out)


@dataclass(frozen=True)
class Report:
    id: str
    title: str
    number: str
    text: str
    source: str
    grades: tuple[tuple[str, str], ...] = ()
    section: int | None = None      # Hadith API bölümü
    key_text: str | None = None     # eşleşmenin arandığı metin, `text`'ten başkaysa (Feyz ve Keşf'te lemma)


# K9.1 (B19, kullanıcının kararı C, 2026-12-07): Feyzü'l-Kadîr ve Keşfü'l-Hafâ'nın birimi bir maddedir: lemması
# (Feyz'de ayraç içindeki hadis, Keşf'te başlıktaki söz) ve onun şerhi. Eşleşme yalnız lemmaya bakar: şerhte geçerken
# anılan söz (Râgıb'ın kelime izahındaki örnek) o sözün rivayeti değildir. Şerhte kelimesi kelimesine geçen söz,
# yakınında tahric sözü (رواه، أخرجه، ذكره، عزاه …) varsa ayrı gönderme olur (`mentioned`, `links_hadis`
# `mentioned.jsonl`): "bu maddenin içinde anılır", rivayet değil, dayanağı değiştirmez.
ENTRY_BOOKS = ("feyz", "kesfulhafa")
TAHRIC = re.compile(r"^(?:و|ف)?(?:رواه|رواها|رواهما|أخرجه|اخرجه|خرجه|ذكره|أورده|عزاه|أسنده)$")
MENTION_WINDOW = 15     # tahric sözünün aranacağı kelime, geçişin önünde ve ardında
MIN_MENTION = 3         # anılan sözün en az kelimesi


def library_reports() -> Iterator[Report]:
    """Kütüphanenin Hadith API dışındaki kitapları (`hadis_openiti.SPECS`): kimlik `musned:14870`, numarasızda
    `sifa:s00007`; metin senet ve metin birlikte, başkasının katmanları (`layers`) hariç."""
    from risale_mcp.hadis_openiti import KUTUB_DIR, SPECS
    from risale_mcp.hadis_senet import split_unit
    for key in SPECS:
        path = KUTUB_DIR / f"{key}.json"
        if not path.exists():
            continue
        book = json.loads(path.read_text(encoding="utf-8"))
        for h in book["hadiths"]:
            if text := (h.get("text") or "").strip():
                local = h["id"].split("/", 1)[1]             # baskının numarası ("-2": kaynakta tekrar) ya da sıra
                number = str(h["number"]) if h.get("number") is not None else local
                lemma = None
                if key in ENTRY_BOOKS and (s := split_unit(key, h)).how != "yok":
                    lemma = " ".join(s.segments)
                yield Report(f"{key}:{local}", book["title"], number, text, "kutuphane", key_text=lemma)


def read_reports(raw: Path = RAW_DIR, library: bool = True) -> Iterator[Report]:
    """Önce dereceli derlemler; eşleşmeler bu sırayla seçilir. `library`: yalnız kütüphanedeki kitaplar (HA2)."""
    for name in (LIBRARY_COLLECTIONS if library else COLLECTIONS):
        for h in json.loads((raw / "hadith_api" / f"ara-{name}.json").read_text(encoding="utf-8"))["hadiths"]:
            if (text := (h.get("text") or "").strip()):
                yield Report(f"{name}:{h['hadithnumber']}", TITLES[name], str(h["hadithnumber"]), text, "hadith_api",
                             kept_grades(h.get("grades")),
                             (h.get("reference") or {}).get("book"))
    if library:
        yield from library_reports()
        return
    csv.field_size_limit(10 ** 9)
    with open(raw / "sanadset" / "sanadset.csv", encoding="utf-8", errors="replace", newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if row["Book"] not in IN_HADITH_API and (text := (row["Matn"] or "").strip()):
                yield Report(f"sanadset:{i}", row["Book"], row["Num_hadith"], text, "sanadset")


def rank(report: Report) -> int:
    if report.source == "hadith_api":
        return 0
    if CAUTION_BOOKS.search(report.title):
        return 3
    return 1 if report.title in MAIN_BOOKS else 2


class Corpus:
    """Rivayetlerin iskeletleri tek metinde; aranan dizinin geçtiği rivayetler konumdan bulunur."""

    def __init__(self, reports: list[Report]) -> None:
        reports = sorted(reports, key=rank)         # sıralama kararlıdır: seçim bu sırayla yapılır
        self.reports = reports
        keys = [skeleton(r.key_text or r.text) for r in reports]
        self.text = "\n".join(keys)
        self.spaced_text: dict[int, str] = {}
        self.books: dict[str, list[int]] = defaultdict(list)
        self.by_id = {r.id: i for i, r in enumerate(reports)}
        for i, r in enumerate(reports):
            self.books[r.title].append(i)
        self.starts, at = [], 0
        for key in keys:
            self.starts.append(at)
            at += len(key) + 1

    def containing(self, key: str) -> set[int]:
        found, at = set(), self.text.find(key)
        for _ in range(MAX_HITS):
            if at < 0:
                break
            found.add(bisect_right(self.starts, at) - 1)
            at = self.text.find(key, at + 1)
        return found

    def locate(self, text: str, citations: list[Citation]) -> tuple[str | None, list[int]]:
        """Parçayı yalnız künyedeki kitaplarda arar: (chapter | book | boş, o düzeyin rivayetleri)."""
        needle = f" {' '.join(words(text))} "
        chapter, book = [], []
        for c in citations:
            known = BY_ID.get(c.book)
            for title in ([TITLES[known.api]] if known.api else known.sanadset) if known else ():
                sections = {l.section for l in c.locators if l.section is not None}
                for r in self.books[title]:
                    if needle in self._spaced(r):
                        (chapter if self.reports[r].section in sections else book).append(r)
        if chapter:
            return "chapter", self.select(dict.fromkeys(chapter))
        return ("book", self.select(dict.fromkeys(book))) if book else (None, [])

    def _spaced(self, report: int) -> str:
        if report not in self.spaced_text:
            r = self.reports[report]
            self.spaced_text[report] = f" {' '.join(words(r.key_text or r.text))} "
        return self.spaced_text[report]

    def match(self, text: str, prefer: Iterable[str] = (), limit: int | None = MAX_REPORTS) -> tuple[str, list[int], int]:
        """(found | partly_found | phrase_found | none | short, seçilen rivayetler, bulunan rivayet sayısı)."""
        key = skeleton(text)
        if len(key) < MIN_MATCH:
            return "short", [], 0
        cuts = [p for p in pieces(text) if len(p) >= MIN_MATCH] or [key]    # kesimlerin hepsi kısaysa bütünü aranır
        hits = set.intersection(*(self.containing(c) for c in cuts))
        if hits:
            exact = {r for r in hits if self._has_words(text, r)} if cuts == [key] else hits
            if not exact:
                return "partly_found", self.select(hits, prefer, limit), len(hits)
            return ("found" if identifies(text) else "phrase_found"), self.select(exact, prefer, limit), len(exact)
        windows = [c[i:i + size] for c in cuts for size in [min(len(c), max(MIN_WINDOW, len(c) // 3))]
                   for i in range(0, len(c) - size + 1, max(1, size // 2))]
        counts = Counter(r for w in windows for r in self.containing(w))
        best = [r for r, n in counts.items() if n >= max(2, len(windows) * PARTIAL)]
        best.sort(key=lambda r: (-counts[r], r))
        return ("partly_found", self.select(best, prefer, limit), len(best)) if best else ("none", [], 0)

    def _has_words(self, text: str, report: int) -> bool:
        return f" {' '.join(words(text))} " in self._spaced(report)

    def select(self, found: Iterable[int], prefer: Iterable[str] = (), limit: int | None = MAX_REPORTS) -> list[int]:
        """Saklanacak rivayetler: künyedeki kitaplar, sonra her kitaptan biri, sonra sırayla. Küme sıraya dizilir."""
        ordered = sorted(found) if isinstance(found, (set, frozenset)) else list(found)
        wanted, seen, cited, first, rest = set(prefer), set(), [], [], []
        for r in ordered:
            title = self.reports[r].title
            (rest if title in seen else cited if title in wanted else first).append(r)
            seen.add(title)
        return (cited + first + rest)[:limit]


class Mentions:
    """Feyz ve Keşf'in şerhinde anılan söz (K9.1, C): maddenin bütün metninde kelimesi kelimesine geçer, lemmada
    değildir ve geçişin `MENTION_WINDOW` kelime önünde ya da ardında tahric sözü vardır."""

    def __init__(self, reports: list[Report]) -> None:
        from dataclasses import replace
        entry = [r for r in reports if r.id.split(":", 1)[0] in ENTRY_BOOKS]
        self.lemma = {r.id: f" {' '.join(words(r.key_text))} " for r in entry if r.key_text}
        self.corpus = Corpus([replace(r, key_text=None) for r in entry])

    def find(self, text: str, exclude: set[str]) -> list[dict]:
        needle = words(text)
        if len(needle) < MIN_MENTION or len(key := skeleton(text)) < MIN_MATCH:
            return []
        spaced = f" {' '.join(needle)} "
        out = []
        for i in sorted(self.corpus.containing(key)):
            r = self.corpus.reports[i]
            if r.id in exclude or spaced in self.lemma.get(r.id, "") or not self.corpus._has_words(text, i):
                continue
            if (near := _tahric_near(r.text, needle)) is not None:
                out.append({"report": r.id, "near": near})
        return out[:MAX_REPORTS]


def _tahric_near(text: str, needle: list[str]) -> str | None:
    """Sözün maddedeki ilk geçişinin yakınındaki tahric sözü (yoksa None)."""
    tokens = text.split()
    sk = [skeleton(t) for t in tokens]
    keep = [i for i, s in enumerate(sk) if s]
    seq = [sk[i] for i in keep]
    n = len(needle)
    for p in range(len(seq) - n + 1):
        if seq[p:p + n] == needle:
            first, last = keep[p], keep[p + n - 1]
            around = tokens[max(0, first - MENTION_WINDOW):first] + tokens[last + 1:last + 1 + MENTION_WINDOW]
            for t in around:
                if TAHRIC.match(re.sub(r"[ـً-ٰٟ]", "", re.sub(r"[^؀-ۿ]", "", t))):
                    return t
            return None
    return None


def words(text: str) -> list[str]:
    """Kelimelerin iskeleti; iskeleti boş kalan kelime ("يا", "و") atılır."""
    return [w for w in map(skeleton, text.split()) if w]


def identifies(text: str) -> bool:
    return len([w for w in words(text) if w != _ETC]) >= MIN_IDENTIFY


def nurpedia_citations(root: Path) -> dict[str, set[str]]:
    """nurpedia meal sayfalarında hadis kitabı künyesi taşıyan Arapça satırlar: iskelet -> künyeler."""
    found: dict[str, set[str]] = {}
    for path in root.glob("*.html"):
        page = path.read_text(encoding="utf-8")
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page[page.find("mw-parser-output"):])))
        for m in re.finditer(r"[؀-ۿ][؀-ۿ\s،؛:]{6,}", text):
            after = text[m.end():m.end() + 420]
            if (next_arabic := re.search(r"[؀-ۿ]{3}", after)):
                after = after[:next_arabic.start()]
            refs = {ref.strip() for ref in re.findall(r"\(([^()]{4,240})\)", after) if HADITH_BOOKS.search(ref)}
            if refs:
                found.setdefault(skeleton(m.group()), set()).update(refs)
    return {k: v for k, v in found.items() if len(k) >= 6}


def _refs_for(key: str, citations: dict[str, set[str]]) -> list[str]:
    refs = set(citations.get(key, ()))
    if len(key) >= MIN_MATCH:
        refs.update(r for c, v in citations.items() if len(c) >= MIN_MATCH and (key in c or c in key) for r in v)
    return sorted(refs)


def row_cited(source: str | None, meal: str | None) -> bool:
    return bool(HADITH_BOOKS.search(f"{source or ''} {meal or ''}"))


def book_titles(citations: Iterable[Citation]) -> set[str]:
    """Künyelerin derlemdeki kitap adları."""
    known = (BY_ID[c.book] for c in citations if c.book)
    return {t for b in known for t in ([TITLES[b.api]] if b.api else b.sanadset)}


def build(db: Path = DB_PATH, raw: Path = RAW_DIR, out: Path = HADIS_PATH, library: bool = True) -> Counter:
    """Veritabanındaki hadis parçalarını rivayetlerle eşler; anahtar parçanın harf iskeletidir."""
    conn = connect(db)
    parts: dict[str, list] = {}
    sources: dict[str, set[str]] = defaultdict(set)
    for row in conn.execute("SELECT a.source, a.meal, substr(p.text, a.span_start + 1, a.span_end - a.span_start) AS text"
                            " FROM arabic a JOIN paragraphs p ON p.id = a.paragraph_id"
                            " WHERE a.kind = 'hadis' AND p.text IS NOT NULL"):
        part = parts.setdefault(skeleton(row["text"]), [row["text"], False])
        part[1] = part[1] or row_cited(row["source"], row["meal"])
        if row["source"] and row["source"] != "REF-TODO":
            sources[skeleton(row["text"])].add(row["source"])
    corpus = Corpus(list(read_reports(raw, library)))
    reports = corpus.reports
    mentions = Mentions(reports) if library else None
    by_id = {r.id: r for r in reports}
    citations = nurpedia_citations(raw / "nurpedia")
    entries, used, counts = {}, {}, Counter()
    for key, (text, cited) in parts.items():
        parsed = {raw: parse_citation(raw).citations for raw in sources[key]}
        match, found, total = corpus.match(text, book_titles(c for cs in parsed.values() for c in cs))
        refs = _refs_for(key, citations)
        located = _located(corpus, text, match, parsed)
        if match not in ("found", "partly_found") and (numbered := _by_number(corpus, text, parsed)):
            how, i, cite_raw = numbered
            if how == "located":
                located.setdefault(cite_raw, {"level": "chapter", "found": [i], "reports": [reports[i].id]})
            else:
                match, found, total = "partly_found", [i], 1
            counts[f"by_number_{how}"] += 1
        entries[key] = {"match": match, "cited": cited or bool(refs), "total": total, "identifies": identifies(text),
                        "nurpedia": refs, "located": located,
                        "reports": [reports[i].id for i in found]}
        if mentions and (mentioned := mentions.find(text, set(entries[key]["reports"]))):
            entries[key]["mentioned"] = mentioned
            used.update((m["report"], by_id[m["report"]]) for m in mentioned)
            counts["mentioned"] += len(mentioned)
        counts[match] += 1
        used.update((reports[i].id, reports[i]) for i in found)
        used.update((reports[i].id, reports[i]) for place in located.values() for i in place.pop("found"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"parts": entries, "reports": {
        r.id: {"title": r.title, "number": r.number, "text": r.text, "source": r.source, "grades": r.grades}
        for r in used.values()}}, ensure_ascii=False), encoding="utf-8")
    counts["reports"] = len(used)
    return counts


SUPPORT_ORDER = ("found", "partly_found", "located_chapter", "read_chapter", "cited", "phrase_found", "marked", "unsupported")


def support(entry: dict | None, kind_source: str, cited: bool | None = None, source: str | None = None) -> str | None:
    """Parçanın bu geçişteki dayanağı (`arabic.hadith_support`); eşlemesi yoksa boş. `cited` verilmezse parçanınkidir,
    `source` geçişin künye metnidir."""
    if entry is None:
        return None
    if place := entry.get("located", {}).get(source):
        return f"located_{place['level']}"
    cited = entry["cited"] if cited is None else cited
    if entry["match"] in ("found", "partly_found"):
        return entry["match"]
    if cited:
        return "cited"
    if entry["match"] == "phrase_found":
        return "phrase_found"
    return "marked" if kind_source in ("kaynak", "erisale", "paralel") else "unsupported"


def _located(corpus: Corpus, text: str, match: str, parsed: dict[str, list[Citation]]) -> dict[str, dict]:
    """Kısa parçanın künyeli araması, künye metni başına: geçişler aynı künyeyi taşıyorsa aynı sonucu alır."""
    if match not in ("short", "phrase_found") or len(words(text)) < MIN_LOCATE:
        return {}
    places = {}
    for raw, citations in parsed.items():
        level, found = corpus.locate(text, citations)
        if level == "chapter":
            places[raw] = {"level": level, "found": found, "reports": [corpus.reports[i].id for i in found]}
    return places


# K14.4, K22.1 (B19, kullanıcının kararı 2026-12-07): künyenin numarası kütüphanedeki rivayetin numarasıysa
# ("Câmiu's-Sağîr, no: 10026" = `feyz/10026`, Feyzü'l-Kadîr Câmiu's-Sağîr'in numarasıyla; "Kenzü'l-ummal, no: 5058")
# parça o rivayette aranır. Yalnız numarası baskının numarası olduğu bilinen kitaplar; Elbânî'nin "Sahîhu'l-Câmi"i
# başka numaralıdır (3336 = başka hadis), alınmaz. Parça rivayette kelimesi kelimesine geçiyorsa yeri bulunmuştur
# (`located`); kelimelerin en az `NUMBER_SHARE`'i (ve en az `NUMBER_MIN` kelime) ortaksa ya da künye "baş tarafı"
# diyor ve baştan en az `NUMBER_MIN` kelime aynen geçiyorsa `partly_found`.
NUMBERED_BOOKS = {"camius-sagir": "feyz", "feyzul-kadir": "feyz", "kenzul-ummal": "kenz"}
NOT_SAME_NUMBERING = re.compile(r"sah[iî]h|elb[aâ]n[iî]|da.[iî]f|za[iî]f", re.I)
HEAD_ONLY = re.compile(r"ba[şs] taraf|ilk k[ıi]sm", re.I)
NUMBER_SHARE = 0.6
NUMBER_MIN = 3


def _by_number(corpus: Corpus, text: str, parsed: dict[str, list[Citation]]) -> tuple[str, int, str] | None:
    """(located | partly_found, rivayet, künye) ya da None."""
    needle = words(text)
    if len(needle) < MIN_LOCATE:
        return None
    best = None
    for raw, citations in parsed.items():
        for c in citations:
            book = NUMBERED_BOOKS.get(c.book or "")
            if book is None or NOT_SAME_NUMBERING.search(c.raw or ""):
                continue
            for loc in c.locators:
                if loc.kind != "no" or not (loc.number or "").isdigit():
                    continue
                i = corpus.by_id.get(f"{book}:{loc.number}")
                if i is None:
                    continue
                spaced = corpus._spaced(i)
                if f" {' '.join(needle)} " in spaced:
                    return "located", i, raw
                have, unique = set(spaced.split()), set(needle)
                share = len(unique & have)
                head = 0
                if HEAD_ONLY.search(raw):
                    head = max((n for n in range(len(needle), NUMBER_MIN - 1, -1)
                                if f" {' '.join(needle[:n])} " in spaced), default=0)
                if head >= NUMBER_MIN or (share >= NUMBER_MIN and share >= NUMBER_SHARE * len(unique)):
                    best = best or ("partly_found", i, raw)
    return best


def main() -> None:
    import sys
    counts = build(library="--sanadset" not in sys.argv)
    print(dict(counts))
    from risale_mcp.links_hadis import export
    print(f"yazıldı: {HADIS_PATH.relative_to(ROOT)}; bağlar {export()}; şimdi `uv run python -m risale_mcp.build_db`")


if __name__ == "__main__":
    main()
