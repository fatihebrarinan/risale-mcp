"""Aşama 5: eser JSON'larından SQLite veritabanı.

Kullanım:
    uv run python -m risale_mcp.build_db [--profile genel]   # data/library -> data/dist/<profil>/risale.db

Veritabanı her seferinde sıfırdan, geçici bir dosyaya kurulur ve doğrulandıktan sonra eskisinin
yerine konur; açık bir sunucu kurulum sırasında eski dosyayı okumaya devam eder. Şema `db.py`'dedir.

Kurulumda:
- Katalogdaki bütün eserler `works` tablosuna girer; JSON'u olmayanlar `built = 0` ile.
- Mecmuada ana cilde eşlenmiş paragrafların cümlesi yoktur (ana ciltte durur); arama dizinine
  yalnızca mecmuaya özgü cümleler girer, aynı cümle iki kez bulunmaz.
- Arapça parçalar geçtikleri cümleye bağlanır. Âyet kaynakları ("Bakara Sûresi, 2:255",
  Hayrat baskısında "Sûre-i Bakara, 255") sûre ve âyet numarasına çözülür; sûre adlarının
  numaraları da numaralı kaynaklardan öğrenilir. Çözülemeyenler raporda listelenir, numarası boş kalır.
- Kur'ân katmanı varsa (`quran.py`) kaynağın âyetleri Kur'ân metniyle denetlenir (`arabic.ayah_check`): `exact`,
  `near`, `iktibas` (müellifin uyarlaması, kısaltması ya da tekrarı), `dizgi_suphesi` (potansiyel dizgi hatası),
  `empty`; rapor `data/interim/quran/ayah_check.md`. Kur'ân esastır, müellifin sözü değiştirilmez (kullanıcının
  kararı): yanlış numara ve eksik aralık `arabic_kinds.AYAH_FIXES`'te düzeltilir (metin değil adres), dizgi şüphesi
  metne uygulanmaz, araç `check` ile uyarır (`docs/ayet-duzeltmeleri.md`). Kısa ve birden çok sûrede geçen numaralı
  âyet ("الٓمٓ﴿١﴾") bölümde bulunan öbür âyetlerin en az `LOCATE_SURA_SHARE`'i aynı sûredense o sûrede aranır; âyet
  birden çok yerde geçiyorsa numara verilmez. Hizbü'l-Kur'ân'ın sûre sınırları metindeki Arapça başlıklardan gelir.
- Âyet alıntısı, âyet ilişkileri ve eski adlar (`links_kuran.py`) her kurulumda hesaplanır, `links` tablosuna yazılır;
  yerel profil dosyaya döker (`computed`, geri okunmaz). Dosyadaki bağlar (`data/links/`, hadis) yüklenir.
- Sonunda sayılar JSON'larla karşılaştırılır, mecmuaların işaret ettiği ana cilt kimlikleri
  aranır; tutmazsa veritabanı yazılmaz.
"""

import argparse
import bisect
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from risale_mcp.ayah_links import find_links
from risale_mcp.catalog import Collection, Site, WORKS, Work
from risale_mcp.catalog.editions import edition
from risale_mcp.catalog.permissions import PERMISSIONS
from risale_mcp.db import NORMALIZATION, SCHEMA, SCHEMA_VERSION
from risale_mcp.hadis import kept_grades, row_cited, support
from risale_mcp.hadis_kitaplar import BOOKS
from risale_mcp.hadis_kunye import parse as parse_citation
from risale_mcp.normalize import search_words
from risale_mcp.paths import HADIS_PATH, INTERIM_DIR, KUNYE_PATH, QURAN_PATH, RAW_DIR, ROOT, TURKCE_OKUMA_PATH
from risale_mcp.profiles import KISISEL, PROFILES, Profile
from risale_mcp.hadis_okumalar import READINGS_PATH
from risale_mcp import kimlik_esleme, tefsir_lemma
from risale_mcp.lugat import LUGAT_PATH
from risale_mcp.hadis_bolge import REGION_PATH
from risale_mcp.arabic_kinds import AYAH_FIXES, AYAH_SUSPECTS, Classifier, read_meal_evidence, write_report
from risale_mcp.quran import SURA_NAMES, Match, Quote, Quran, pieces, skeleton, sura_ref, verse_context

# "Bakara Sûresi, 2:255", "Âyet: Sûre-i Âl-i İmrân, 18", "Kalem Sûresi: 1", "Sûre-i Nasr, 1’den"
_SURA_NAME = re.compile(r"^(?:Âyet:\s*)?(?:Sûre-i\s+(?P<pre>[^,:\d]+?)|(?P<post>[^,:\d]+?)\s+S[ûu]resi)\s*[,:]?\s*(?=\d)")
_SURA_AYAH = re.compile(r"(?P<sura>\d+)\s*:\s*(?P<start>\d+)(?:\s*-\s*(?P<end>\d+))?")
_AYAH_ONLY = re.compile(r"(?P<start>\d+)(?:\s*-\s*(?P<end>\d+))?")
NO_SOURCE = "REF-YOK"
AYAH_REPORT = INTERIM_DIR / "quran" / "ayah_check.md"   # elle gözden geçirme için
WHOLE_PART = 0.9          # alıntı Arapça parçanın en az bu kadarını kaplıyorsa parçanın kendisi âyettir
LOCATE_SURA_SHARE = 0.8   # bölümün sûresi: bulunan âyetlerinin en az bu payı aynı sûredense


@dataclass(frozen=True)
class AyahRef:
    sura: int
    start: int
    end: int


@dataclass
class SuraNames:
    """Sûre adı -> numara; veride numarasıyla geçen yazılışlardan öğrenilir."""
    numbers: dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))
    spellings: dict[int, Counter] = field(default_factory=lambda: defaultdict(Counter))

    @staticmethod
    def key(name: str) -> str:
        return "".join(search_words(name))

    def learn(self, source: str) -> None:
        name, numbers = _split_source(source)
        if name and (m := _SURA_AYAH.match(numbers)):
            sura = int(m["sura"])
            self.numbers[self.key(name)][sura] += 1
            self.spellings[sura][name] += 1

    def number(self, name: str) -> int | None:
        counts = self.numbers.get(self.key(name))
        return counts.most_common(1)[0][0] if counts else None

    def rows(self) -> list[tuple[str, int, str]]:
        names = {sura: spellings.most_common(1)[0][0] for sura, spellings in self.spellings.items()}
        rows = [(key, counts.most_common(1)[0][0]) for key, counts in self.numbers.items()]
        return [(key, sura, names[sura]) for key, sura in sorted(rows, key=lambda r: (r[1], r[0]))]


def _split_source(source: str) -> tuple[str | None, str]:
    """'Bakara Sûresi, 2:255' -> ('Bakara', '2:255')."""
    source = source.strip()
    if not (m := _SURA_NAME.match(source)):
        return None, source
    return (m["pre"] or m["post"]).strip(), source[m.end():]


def parse_ayah_source(source: str, suras: SuraNames) -> AyahRef | None:
    """Âyet kaynağını sûre ve âyet numarasına çevirir; birden çok âyet sayılmışsa ilk aralık alınır."""
    name, numbers = _split_source(source)
    if m := _SURA_AYAH.search(numbers):
        sura = int(m["sura"])
    else:
        sura = suras.number(name) if name else None
        m = _AYAH_ONLY.match(numbers)
        if sura is None or m is None:
            return None
    start = int(m["start"])
    end = int(m["end"]) if m["end"] else start
    return AyahRef(sura, start, max(start, end))


@dataclass
class BuildReport:
    works: int = 0
    counts: Counter = field(default_factory=Counter)
    unresolved_ayah: Counter = field(default_factory=Counter)
    ayah_checks: Counter = field(default_factory=Counter)      # kaynağın âyet numarası Kur'ân metniyle
    ayah_problems: list = field(default_factory=list)          # (sonuç, paragraf, kaynak, metin)
    located: Counter = field(default_factory=Counter)          # işaretsiz Kur'ân metni
    unlocated: list = field(default_factory=list)              # (paragraf, numara): bulunamayan işaretsiz alıntı
    links: Counter = field(default_factory=Counter)            # âyet ilişkileri: "tür/güç" -> sayı
    id_changes: object = None                                  # manifest.Changes: kabul edilmiş manifestoya göre
    permission_warnings: list = field(default_factory=list)    # izin kaydı olmadan genel profildeki eserler

    def ayah_report(self) -> str:
        """Kaynağın âyet numarası Kur'ân metniyle tutmayan yerler ve bulunamayan işaretsiz alıntılar."""
        lines = ["# Âyet denetimi", "",
                 "`build_db` üretir. Kaynağın âyet diye işaretleyip numarasını verdiği Arapça, Tanzil'in Kur'ân",
                 "metniyle karşılaştırıldı. `near`: metin komşu âyette; `differs`: kelimesi kelimesine tutmuyor",
                 "(iktibas, kısaltma ya da yanlış numara). Veri değiştirilmedi; araç modele uyarı verir.", ""]
        for check in ("near", "differs"):
            rows = [r for r in self.ayah_problems if r[0] == check]
            lines += [f"## {check} ({len(rows)})", ""]
            lines += [f"- `{pid}` — {source} — {text}" for _, pid, source, text in rows] + [""]
        lines += [f"## Bulunamayan işaretsiz alıntılar ({len(self.unlocated)})", "",
                  "Hizb ve el-Mesnevî el-Arabî'de ﴿ ﴾ içinde ya da ﴿numara﴾ ile biten, Kur'ân metninde tek bir",
                  "yere bağlanamayan Arapça (birden çok âyette geçen kısa ifade, dua içinde iktibas, sayaç).", ""]
        lines += [f"- `{pid}`" + (f" ﴿{n}﴾" if n is not None else "") for pid, n in self.unlocated]
        return "\n".join(lines) + "\n"

    def lines(self) -> list[str]:
        c = self.counts
        lines = [
            f"{self.works} eser: {c['nodes']} düğüm, {c['paragraphs']} paragraf "
            f"({c['mapped']} tanesi ana cilde eşlenmiş), {c['sentences']} cümle",
            f"  Arapça parça : {c['arabic']} (âyet {c['ayah']}, numarası çözülen {c['ayah_resolved']})",
            f"  sûre adı     : {c['sura_names']} yazılış",
            f"  not / eksik  : {c['notes']} / {c['gaps']}",
        ]
        if c["quran_ayahs"]:
            checks = self.ayah_checks
            lines.append(f"  Kur'ân       : {c['quran_ayahs']} âyet; kaynağın numarası metinle: {checks['exact']} tutuyor,"
                         f" {checks['near']} komşu âyette, {checks['differs']} farklı, {checks['empty']} boş")
            lines.append(f"  işaretsiz âyet: {self.located['bulundu']} bulundu, {self.located['bulunamadı']} numarasız"
                         f" ve {self.located['numaralı, bulunamadı']} numaralı alıntı bulunamadı")
        if self.links:
            strong = sum(n for k, n in self.links.items() if k.endswith("/strong"))
            lines.append(f"  âyet ilişkisi: {sum(self.links.values())} ({strong} güçlü)")
        if c["hadith_reports"] or c["hadith_stale"]:
            lines.append(f"  hadis        : {c['hadith_reports']} rivayet; eşlemesi olmayan parça {c['hadith_stale']}"
                         + (" (`uv run python -m risale_mcp.hadis`, sonra yeniden kurun)" if c["hadith_stale"] else ""))
        if c["lugat"]:
            lines.append(f"  lügat        : {c['lugat']} madde (risaleoku.com)")
        if self.unresolved_ayah:
            lines.append(f"  çözülemeyen âyet kaynağı: {sum(self.unresolved_ayah.values())}")
            lines += [f"      {n}× {s}" for s, n in self.unresolved_ayah.most_common(10)]
        lines += [f"  UYARI izin   : {w}" for w in self.permission_warnings]
        if self.id_changes is not None:
            lines.append(f"  kimlikler    : {self.id_changes.summary()}")
        return lines


def _load_books(book_dirs: Iterable[Path]) -> dict[str, tuple[dict, str]]:
    books = {}
    for books_dir in book_dirs:
        for path in sorted(books_dir.glob("*.json")):
            raw = path.read_bytes()
            data = json.loads(raw)
            if data["work"] in books:
                raise ValueError(f"İki koleksiyonda aynı eser: {data['work']}")
            books[data["work"]] = (data, hashlib.sha1(raw).hexdigest())
    return books


def _subtree_ends(outline: list[dict]) -> list[int]:
    """Her düğümün alt ağacındaki son düğümün sırası (başlık ağacı kitap sırasındadır)."""
    index = {node["id"]: i for i, node in enumerate(outline)}
    last = list(range(len(outline)))
    for i in range(len(outline) - 1, 0, -1):
        parent = index[outline[i]["parent_id"]]
        last[parent] = max(last[parent], last[i])
    return last


def _depths(outline: list[dict]) -> list[int]:
    depth: dict[str, int] = {}
    for node in outline:
        depth[node["id"]] = depth[node["parent_id"]] + 1 if node["parent_id"] else 0
    return [depth[node["id"]] for node in outline]


def _insert_nodes(conn: sqlite3.Connection, work: str, outline: list[dict], original: Iterable[str] = ()) -> None:
    original = set(original)
    if missing := original - {node["id"] for node in outline}:
        raise SystemExit(f"{work}: original_sections eserde yok: {sorted(missing)}")
    for ord_, (node, last, depth) in enumerate(zip(outline, _subtree_ends(outline), _depths(outline))):
        cur = conn.execute(
            "INSERT INTO nodes (id, work, parent_id, ord, last_ord, depth, title, subtitle, toc_title,"
            " type, number, heading, ref, url, written, extra) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (node["id"], work, node["parent_id"], ord_, last, depth, node["title"], node.get("subtitle"),
             node.get("toc_title"), node.get("type"), node.get("number"), node.get("heading"),
             node["ref"], node.get("url"),
             json.dumps(node["written"], ensure_ascii=False) if "written" in node else None,
             json.dumps(extra, ensure_ascii=False) if (extra := {k: node[k] for k in NODE_EXTRA if k in node}
                                                          | ({"original": True} if node["id"] in original else {}))
             else None))
        headings = " ".join(filter(None, (node["title"], node.get("subtitle"), node.get("toc_title"))))
        conn.execute("INSERT INTO nodes_fts (rowid, words) VALUES (?, ?)",
                     (cur.lastrowid, " ".join(search_words(headings))))
        conn.executemany("INSERT INTO node_sources VALUES (?, ?, ?)",
                         [(node["id"], i, source) for i, source in enumerate(node.get("sources", []))])


def _insert_paragraphs(conn: sqlite3.Connection, work: str, paragraphs: list[dict]) -> None:
    for ord_, p in enumerate(paragraphs):
        conn.execute(
            "INSERT INTO paragraphs (id, work, node_id, ord, kind, text, parent_id, mark_offset, anchor,"
            " commentator, center, continued, verses, layer) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (p["id"], work, p["node_id"], ord_, p["kind"], p.get("text"), p.get("parent_id"),
             p.get("offset"), p.get("anchor"), p.get("commentator"), int(p.get("center", False)), int(p.get("continued", False)),
             p.get("verses"), json.dumps(p["layer"], ensure_ascii=False) if p.get("layer") else None))
        conn.executemany("INSERT INTO paragraph_sources VALUES (?, ?, ?)",
                         [(p["id"], i, source) for i, source in enumerate(p.get("source", []))])


WORK_BY_SLUG = {w.slug: w for w in WORKS}
NODE_EXTRA = ("verses", "printed", "authority", "by")      # başlık ağacının kaynağa özgü alanları (`Node.extra`)


def _insert_sentences(conn: sqlite3.Connection, work: str, sentences: list[dict], hasiye: set[str]) -> None:
    for s in sentences:
        cur = conn.execute(
            "INSERT INTO sentences (id, work, node_id, paragraph_id, n, hasiye, span_start, span_end, text,"
            " incipit, hash, ref, printed) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (s["id"], work, s["node_id"], s["paragraph_id"], s["n"], int(s["paragraph_id"] in hasiye),
             s["start"], s["end"], s["text"], s["incipit"], s["hash"], s["ref"],
             json.dumps(s["printed"]) if s.get("printed") else None))
        conn.execute("INSERT INTO sentences_fts (rowid, words) VALUES (?, ?)",
                     (cur.lastrowid, " ".join(search_words(s["text"]))))


def _insert_arabic(conn: sqlite3.Connection, book: dict, suras: SuraNames, quran: Quran | None,
                   report: BuildReport, kinds: Classifier | None = None) -> None:
    # Paragraf -> (cümle başları, cümle kimlikleri); parça, başladığı cümleye bağlanır.
    starts: dict[str, tuple[list[int], list[str]]] = defaultdict(lambda: ([], []))
    for s in book["sentences"]:
        offsets, ids = starts[s["paragraph_id"]]
        offsets.append(s["start"])
        ids.append(s["id"])

    def sentence_at(paragraph_id: str, offset: int) -> str | None:
        offsets, ids = starts.get(paragraph_id, ([], []))
        k = bisect.bisect_right(offsets, offset) - 1
        return ids[k] if k >= 0 else None

    located = []   # (paragraf, düğüm, parça sırası, parçanın başı, alıntı): işaretsiz Kur'ân metni
    node_suras: dict[str, Counter] = defaultdict(Counter)   # bölümde bilinen âyetlerin sûreleri
    for p in book["paragraphs"]:
        for i, part in enumerate(p.get("arabic", [])):
            source = part.get("source") if part.get("source") != NO_SOURCE else None
            text = p["text"][part["start"]:part["end"]] if p.get("text") else ""
            kind, kind_source = part["kind"], "kaynak"
            if kinds and text:
                before, after = p["text"][max(0, part["start"] - 90):part["start"]], p["text"][part["end"]:part["end"] + 70]
                decision = kinds.decide(part, text, before, after, book.get("language", "tr"))
                kinds.note(book["work"], p["id"], part, text, before, after, decision)
                kind, kind_source = decision.kind, decision.kind_source
                if decision.source != part.get("source"):
                    source = decision.source
            if (fix := AYAH_FIXES.get((p["id"], i))) and kind == "ayet":
                source = sura_ref(*fix)
            ayah = check = None
            if kind == "ayet" and source:
                report.counts["ayah"] += 1
                ayah = parse_ayah_source(source, suras)
                if ayah:
                    report.counts["ayah_resolved"] += 1
                    node_suras[p["node_id"]][ayah.sura] += 1
                    if quran:
                        check = quran.check(text, ayah.sura, ayah.start, ayah.end)
                        report.ayah_checks[check] += 1
                        if check in ("near", "differs"):
                            report.ayah_problems.append((check, p["id"], source, text))
                        if check == "differs":          # numara doğru; metni müellifin uyarlaması, metne dokunulmaz
                            check = "dizgi_suphesi" if (p["id"], i) in AYAH_SUSPECTS else "iktibas"
                else:
                    report.unresolved_ayah[source] += 1
            elif quran and kind != "ayet" and "﴿" in text:
                located += [(p["id"], p["node_id"], i, part["start"], q) for q in quran.locate(text)]
            conn.execute(
                "INSERT INTO arabic VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (p["id"], i, sentence_at(p["id"], part["start"]), part["start"], part["end"], kind, kind_source,
                 part.get("meal"), source, ayah and ayah.sura, ayah and ayah.start, ayah and ayah.end, check,
                 skeleton(text) if kind == "hadis" else None, None))
            report.counts["arabic"] += 1
        # K10.3: aslı Arapça eserde Türkçenin paralel yerinde nâşirin hadis dediği söz yeni parça olur
        for k, (start, end, source) in enumerate(kinds.twins.find(p) if kinds else ()):
            conn.execute("INSERT INTO arabic VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (p["id"], len(p.get("arabic", [])) + k, sentence_at(p["id"], start), start, end, "hadis",
                          "paralel", None, source, None, None, None, None, skeleton(p["text"][start:end]), None))
            report.counts["arabic"] += 1
            report.counts["arabic_twin_hadith"] += 1
    if quran and book.get("language") == "ar":  # bölümün âyetlerinde (İşaratü'l-İ'caz) ya da Kur'ân'da tek yerde
        located += _parenthesized(book, verse_context(book["outline"]), quran)
        for p in book["paragraphs"]:            # aslı Arapça eserlerde "﴿ … ﴾" metnin içindedir, ayrı parça değildir
            if p.get("text") and "﴿" in p["text"] and not p.get("arabic"):
                located += [(p["id"], p["node_id"], -1, 0, q) for q in quran.locate(p["text"])]
        located += _addressed(book, quran, located)
    if quran and book.get("stops") == "*":    # Badıllı'nın Mesnevî baskısı âyeti "{…}" içine yazar
        located += _parenthesized(book, {}, quran, _BRACED)
    if located:
        _insert_located(conn, located, quran, sentence_at, report, node_suras)


_PARENTHESIZED = re.compile(r"\(([^()]{2,200})\)")
_BRACED = re.compile(r"\{([^{}]{2,300})\}")


def _parenthesized(book: dict, context: dict, quran: Quran, pattern: re.Pattern = _PARENTHESIZED) -> list:
    """Arapça eserlerde işaretsiz parantezli alıntılar: kaynağın âyet diye işaretlediği parçaların dışında
    kalanlar, bulunduğu bölümün âyetlerinde (âyet âyet ilerleyen İşaratü'l-İ'caz) ya da Kur'ân'da tek yerde."""
    out = []
    for p in book["paragraphs"]:
        if not p.get("text"):
            continue
        marked = [(a["start"], a["end"]) for a in p.get("arabic", [])]
        for m in pattern.finditer(p["text"]):
            if any(s < m.end() and m.start() < e for s, e in marked):
                continue
            if match := quran.locate_quote(m[1], context.get(p["node_id"])):
                out.append((p["id"], p["node_id"], -1, 0, Quote(m.start(1), m.end(1), pieces(m[1]), None, match)))
    return out


def _addressed(book: dict, quran: Quran, located: list) -> list:
    """B16 Tur 28 (IS145): baskının ayraçsız yazıp adresini ardına koyduğu âyetler (İbn Hişâm "… 34: 15", Kurtubî);
    kaynağın işaretlediği ya da başka yoldan bulunan alıntıyla çakışan alınmaz."""
    taken: dict[str, list[tuple[int, int]]] = {}
    for paragraph, _, ord_, offset, q in located:
        if ord_ < 0:
            taken.setdefault(paragraph, []).append((offset + q.start, offset + q.end))
    out = []
    for p in book["paragraphs"]:
        if not p.get("text") or not any(ch.isdigit() for ch in p["text"]):
            continue
        busy = [(a["start"], a["end"]) for a in p.get("arabic", [])] + taken.get(p["id"], [])
        out += [(p["id"], p["node_id"], -1, 0, q) for q in quran.locate_addressed(p["text"])
                if not any(s < q.end and q.start < e for s, e in busy)]
    return out


def _insert_located(conn: sqlite3.Connection, located: list, quran: Quran, sentence_at, report: BuildReport,
                    node_suras: dict[str, Counter]) -> None:
    """Kaynağın işaretlemediği âyetler. Numaralı ama birden çok sûrede geçen kısa âyet ("الٓمٓ﴿١﴾"),
    bölümün öbür âyetlerinin hemen hepsi tek bir sûredense o sûrede aranır."""
    for _, node, _, _, q in located:
        if q.match:
            node_suras[node][q.match.sura] += 1
    n_in_part: Counter = Counter()
    for paragraph, node, ord_, offset, q in located:
        match = q.match
        if match is None and node_suras[node]:
            sura, count = node_suras[node].most_common(1)[0]
            if count >= LOCATE_SURA_SHARE * sum(node_suras[node].values()):
                match = quran.in_sura(q, sura)
        if match is None:
            report.located["bulunamadı" if q.number is None else "numaralı, bulunamadı"] += 1
            report.unlocated.append((paragraph, q.number))
            continue
        report.located["bulundu"] += 1
        if _as_arabic_part(conn, paragraph, ord_, offset, q, match, sentence_at):
            report.counts["arabic"] += ord_ < 0
            continue
        n = n_in_part[(paragraph, ord_)]
        n_in_part[(paragraph, ord_)] += 1
        conn.execute("INSERT INTO ayah_quotes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     (paragraph, ord_, n, sentence_at(paragraph, offset + q.start), offset + q.start, offset + q.end,
                      match.sura, match.start, match.end))


def _as_arabic_part(conn: sqlite3.Connection, paragraph: str, ord_: int, offset: int, q: Quote, match: Match,
                    sentence_at) -> bool:
    """Alıntı parçanın tamamıysa parça âyet olur; metnin içindeki ayrı parça yoksa (aslı Arapça eser) parça açılır.
    Bir dua içinde geçen âyet `ayah_quotes`'ta kalır."""
    source = sura_ref(match.sura, match.start, match.end)
    if ord_ >= 0:
        start, end = conn.execute("SELECT span_start, span_end FROM arabic WHERE paragraph_id = ? AND ord = ?",
                                  (paragraph, ord_)).fetchone()
        if q.end - q.start < WHOLE_PART * (end - start):
            return False
        conn.execute("UPDATE arabic SET kind = 'ayet', kind_source = 'kuran', source = ?, sura = ?, ayah_start = ?,"
                     " ayah_end = ?, ayah_check = 'exact' WHERE paragraph_id = ? AND ord = ?",
                     (source, match.sura, match.start, match.end, paragraph, ord_))
        return True
    next_ord = conn.execute("SELECT COALESCE(MAX(ord), -1) + 1 FROM arabic WHERE paragraph_id = ?", (paragraph,)).fetchone()[0]
    conn.execute("INSERT INTO arabic VALUES (?, ?, ?, ?, ?, 'ayet', 'kuran', NULL, ?, ?, ?, ?, 'exact', NULL, NULL)",
                 (paragraph, next_ord, sentence_at(paragraph, q.start), q.start, q.end, source,
                  match.sura, match.start, match.end))
    return True


def _in_profile(link, sentences: set[str], nodes: set[str]) -> bool:
    """Bağın kaynağı bu veritabanında mı: cümle, aralığın ilk cümlesi ya da bölüm (önek atılır, H4)."""
    from risale_mcp.links import local_id
    first = local_id(link.source).partition("..")[0]
    return first in (nodes if link.scope == "section" else sentences)


def _link_row(link, name: str) -> tuple:
    """`links` tablosunun satırı; kaynak yerel kimlikle (önek yalnız dosyada), hedef ad alanıyla."""
    from risale_mcp.links import local_id
    return (local_id(link.source), link.part, link.target, link.type, link.relation, link.method, link.strength,
            link.scope, json.dumps(link.evidence, ensure_ascii=False) if link.evidence else None, name,
            link.display, link.target_display)


def _target_allowed(link, profile: Profile, nodes: set[str], sentences: set[str]) -> str | None:
    """Metin hedefli bağın bu profile girip giremeyeceği: None girer, değilse düşme sebebi. Hedef bu veritabanındaysa
    girer. Değilse hedefin eseri katalogda olmalı, yalnız yerelde duran (`private`) bir eser olmamalı (o eseri taşımayan
    profile bağı da sızmaz) ve hedefin atfı (`target_display`) kayıtlı olmalı: metni olmayan sunucu onu gösterir."""
    from risale_mcp.catalog import get_work
    from risale_mcp.links import local_id, text_endpoint
    if not text_endpoint(link.target):
        return None
    target = local_id(link.target).partition("..")[0]
    if target in nodes or target in sentences:
        return None
    try:
        work = get_work(target.split("/", 1)[0])
    except KeyError:
        return "target_unknown"
    if work.private and not (profile.private and profile.includes(work)):
        return "target_private"
    return None if link.target_display else "target_no_display"


def _load_links(conn: sqlite3.Connection, profile: Profile, report: BuildReport, root: Path | None = None) -> None:
    """Bağ dosyaları (`links.py`): kaynağı bu veritabanında olanlar; `private` dosyalar yalnız yerel profilde."""
    from risale_mcp.links import LINKS_DIR, files, read, read_meta
    LINKS = root or LINKS_DIR
    sentences = {r[0] for r in conn.execute("SELECT id FROM sentences")}
    nodes = {r[0] for r in conn.execute("SELECT id FROM nodes")}
    rows, dropped = [], 0
    for path in files(LINKS, private=profile.private):
        if read_meta(path).get("computed"):              # âyet bağları ve eski adlar: her kurulumda hesaplanır
            continue
        name = str(path.relative_to(LINKS))
        for l in read(path)[1]:
            if not _in_profile(l, sentences, nodes):
                dropped += 1
            elif reason := _target_allowed(l, profile, nodes, sentences):
                report.counts[f"links_{reason}"] += 1
            else:
                rows.append(_link_row(l, name))
    conn.executemany("INSERT INTO links VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    report.counts["links"] = len(rows)
    report.counts["links_dropped"] = dropped


def _computed_links(conn: sqlite3.Connection, profile: Profile, report: BuildReport, root: Path | None = None,
                    dump: bool = True) -> None:
    """Âyet alıntısı, âyet ilişkileri ve eski adlar (`links_kuran.py`): bu profilde hesaplanır, `links` tablosuna
    yazılır; yerel profil (hepsini kapsar) dosyaya da döker (`dump`: profilin kendi kurulumu ya da testin klasörü;
    küçük test kurulumları gerçek dosyaları ezmesin). Kaynağı bu veritabanında olmayan bağ girmez."""
    from risale_mcp.links import LINKS_DIR, write
    from risale_mcp.links_kuran import COMPUTED, computed
    sentences = {r[0] for r in conn.execute("SELECT id FROM sentences")}
    nodes = {r[0] for r in conn.execute("SELECT id FROM nodes")}
    for name, links in computed(conn).items():
        kept = list({json.dumps(l.to_json(), ensure_ascii=False, sort_keys=True): l for l in links
                     if _in_profile(l, sentences, nodes)}.values())   # dosya gibi tekil
        conn.executemany("INSERT INTO links VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [_link_row(l, name) for l in kept])
        report.counts[f"links {name}"] = len(kept)
        if profile.private and dump:
            write((root or LINKS_DIR) / name, kept, computed=COMPUTED, producer="build_db")


def _risale_refs(conn: sqlite3.Connection) -> int:
    """Tefsir profili (MVP): Risale'nin âyet ilişkileri genel profilin veritabanından, kimlik ve atıfla (metin yok).
    Tablo ortak şemada değildir (yalnız bu profilde); genel veritabanı yoksa boş kalır."""
    from risale_mcp.links import cite_as
    from risale_mcp.paths import PUBLIC_DB_PATH
    conn.execute("CREATE TABLE risale_refs (sura INTEGER, ayah_start INTEGER, ayah_end INTEGER, kind TEXT,"
                 " strength TEXT, scope TEXT, id TEXT, cite_as TEXT)")
    conn.execute("CREATE INDEX risale_refs_ayah ON risale_refs(sura, ayah_start)")
    if not PUBLIC_DB_PATH.exists():
        return 0
    src = sqlite3.connect(f"{PUBLIC_DB_PATH.resolve().as_uri()}?mode=ro", uri=True)
    rows = []
    for sura, a, b, kind, strength, node, scope, evidence in src.execute(
            "SELECT sura, ayah_start, ayah_end, kind, strength, node_id, scope, evidence_id FROM ayah_links ORDER BY rowid"):
        target = node if scope == "section" else evidence
        rows.append((sura, a, b, kind, strength, scope, target, cite_as(src, target, "section" if scope == "section" else None)))
    src.close()
    conn.executemany("INSERT INTO risale_refs VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    return len(rows)


def _work_refs(conn: sqlite3.Connection) -> int:
    """Klasik profil (E5): Risale'nin bu eserleri andığı yerler (`catalog.klasik.RISALE_REFS`), kimlik ve atıfla;
    atıf genel profilin veritabanından (metin yok). Genel veritabanında olmayan kimlik kurulumu durdurur."""
    from risale_mcp.catalog.klasik import RISALE_REFS, RISALE_UNNAMED
    from risale_mcp.links import cite_as
    from risale_mcp.paths import PUBLIC_DB_PATH
    conn.execute("CREATE TABLE work_refs (work TEXT, ord INTEGER, id TEXT, kind TEXT, target TEXT, note TEXT,"
                 " cite_as TEXT)")
    if not PUBLIC_DB_PATH.exists():
        return 0
    src = sqlite3.connect(f"{PUBLIC_DB_PATH.resolve().as_uri()}?mode=ro", uri=True)
    rows = []
    for work, refs in RISALE_REFS.items():
        for k, ref in enumerate(refs):
            if not src.execute("SELECT 1 FROM sentences WHERE id = ?", (ref["id"],)).fetchone():
                raise ValueError(f"risale_refs: genel veritabanında cümle yok: {ref['id']}")
            if ref.get("target") and not conn.execute("SELECT 1 FROM nodes WHERE id = ?", (ref["target"],)).fetchone():
                raise ValueError(f"risale_refs: hedef bölüm yok: {ref['target']}")
            rows.append((work, k, ref["id"], ref["kind"], ref.get("target"), ref["note"], cite_as(src, ref["id"], None)))
    for work, note in RISALE_UNNAMED.items():
        rows.append((work, 0, None, "unnamed", None, note, None))
    src.close()
    conn.executemany("INSERT INTO work_refs VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
    return len(rows)


def _risale_quotes(conn: sqlite3.Connection) -> int:
    """Klasik profil (E5.4, kullanıcının kararı 2026-11-24): Risale'nin künyesi İhyâ'yı gösteren hadis parçaları
    İhyâ'daki yerine mekanik lafız bağıyla bağlanır. Parçanın ilk on kelimesi (bulunmazsa, parça altı kelimeden
    uzunsa ilk altısı) İhyâ'nın bir cümlesinde (Gazâlî'nin sözü ya da Irâkî'nin şerhi) art arda geçiyorsa bağ kurulur;
    dört kelimeden kısa parça bağlanmaz. Lafız farkı (müellifin kendi ifadesi) bağ kurmaz: "bulunamadı" "İhyâ'da
    yok" demek değildir. Her kurulumda genel veritabanından hesaplanır (dosya yok); Risale'nin metni kopyalanmaz."""
    from risale_mcp.links import cite_as
    from risale_mcp.normalize import search_words
    from risale_mcp.paths import PUBLIC_DB_PATH
    conn.execute("CREATE TABLE risale_quotes (sentence_id TEXT, risale_id TEXT, cite_as TEXT, method TEXT)")
    conn.execute("CREATE INDEX risale_quotes_sentence ON risale_quotes(sentence_id)")
    if not PUBLIC_DB_PATH.exists() or not conn.execute("SELECT 1 FROM works WHERE slug = 'ihya' AND built = 1").fetchone():
        return 0
    src = sqlite3.connect(f"{PUBLIC_DB_PATH.resolve().as_uri()}?mode=ro", uri=True)
    parts = src.execute(
        "SELECT a.sentence_id, substr(p.text, a.span_start + 1, a.span_end - a.span_start) FROM arabic a"
        " JOIN paragraphs p ON p.id = a.paragraph_id JOIN works w ON w.slug = p.work"
        " WHERE w.group_name != 'osmanlica' AND (a.source LIKE '%hya%' OR a.source LIKE '%İhyâ%'"
        " OR a.source LIKE '%إحياء%') ORDER BY a.sentence_id").fetchall()   # Osmanlıca ciltler Türkçenin kopyası
    ihya = [(sid, f" {' '.join(search_words(text))} ") for sid, text in
            conn.execute("SELECT id, text FROM sentences WHERE work = 'ihya'")]
    rows = []
    for risale_id, text in parts:
        words = search_words(text)
        if len(words) < 4:
            continue
        for probe in [words[:10]] + ([words[:6]] if len(words) > 6 else []):
            needle = f" {' '.join(probe)} "
            hits = [sid for sid, t in ihya if needle in t]
            if hits:
                display = cite_as(src, risale_id, None)
                rows += [(sid, risale_id, display, f"lafız, ilk {len(probe)} kelime") for sid in hits[:5]]
                break
    src.close()
    conn.executemany("INSERT INTO risale_quotes VALUES (?, ?, ?, ?)", rows)
    return len(rows)


def _load_reviews(conn: sqlite3.Connection, report: BuildReport, root: Path | None = None) -> None:
    """Denetim kararları (`link_reviews.py`): geçerli olanlar, bağı bu veritabanında bulunanlar. Geçersiz kayıt
    (listede olmayan denetçi, eksik gerekçe…) kurulumu durdurur."""
    from risale_mcp import link_reviews
    from risale_mcp.links import resolve
    folder = (root / "reviews") if root else link_reviews.REVIEWS_DIR
    people, reviews = link_reviews.reviewers(folder), link_reviews.read(folder)
    if bad := link_reviews.validate(reviews, people):
        raise ValueError(f"geçersiz denetim kararı ({bad[0][0].file}): {bad[0][1]}")
    links = {tuple(r) for r in conn.execute("SELECT source, target, type, COALESCE(part, '') FROM links")}
    rows, unmatched = [], 0
    for r in link_reviews.current(reviews):
        if r.key is None:                                # eski biçim: yalnız test
            continue
        if r.key not in links:
            unmatched += 1
            continue
        source, target, type_, _ = r.key
        resolved = resolve(conn, source)
        needs = link_reviews.needed_fields(type_, link_reviews.end_field(source, resolved and resolved["namespace"]),
                                           link_reviews.end_field(target))
        has = link_reviews.competence(r, people[r.reviewer], needs)
        rows.append((*r.key, r.status, r.strength, people[r.reviewer]["number"], ",".join(needs), ",".join(has),
                     r.date, r.reason, r.file))
    conn.executemany("INSERT INTO link_reviews (source, target, type, part, status, strength, reviewer, needs, fields,"
                     " date, reason, file) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    report.counts["link_reviews"] = len(rows)
    report.counts["reviews_unmatched"] = unmatched


def _report_store(*paths: Path) -> dict[str, dict]:
    """Rivayet metinleri: üreten işlerin dosyalarındaki `reports` (bağlar yalnız kimlik taşır)."""
    store: dict[str, dict] = {}
    for path in paths:
        if path.exists():
            for rid, r in json.loads(path.read_text(encoding="utf-8"))["reports"].items():
                store.setdefault(rid, r)
    return store


def _hadith_links(conn: sqlite3.Connection, method: str, file: str | None = None) -> list[tuple]:
    """(paragraf, sıra, rivayet kimliği, bağ) : bağın cümlesindeki aynı anahtarlı geçişler."""
    from risale_mcp.links_hadis import report_id
    query = ("SELECT a.paragraph_id, a.ord, l.target, l.relation, l.evidence FROM links l"
             " JOIN arabic a ON a.sentence_id = l.source AND a.hadith_key = l.part WHERE l.method = ?")
    args = [method] + ([file] if file else [])
    rows = conn.execute(query + (" AND l.file = ?" if file else ""), args).fetchall()
    return [(p, o, report_id(t), rel, json.loads(ev) if ev else {}) for p, o, t, rel, ev in rows]


def _insert_hadith(conn: sqlite3.Connection, path: Path, report: BuildReport) -> None:
    """Hadis parçalarının künyeleri, dayanağı ve rivayetleri. Parçanın derlem sonucu (`match`, `cited`) `matches.json`'dan,
    rivayet bağları `links` tablosundan; profilde geçmeyen parçaların rivayetleri girmez."""
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data["parts"]
    keys = set()
    conn.executemany("INSERT INTO hadith_books VALUES (?, ?, ?, ?, ?)",
                     [(b.id, b.title, b.ar or None, b.kind, b.api or None) for b in BOOKS])

    def add_citations(key: str, paragraph: str | None, ord_: int | None, origin: str, raw: str) -> None:
        for c in parse_citation(raw).citations:
            row = conn.execute("INSERT INTO hadith_citations (hadith_key, paragraph_id, ord, origin, book, qualifier, raw, leftover)"
                               " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                               (key, paragraph, ord_, origin, c.book, c.qualifier, c.raw, c.leftover or None))
            conn.executemany("INSERT INTO hadith_locators VALUES (?, ?, ?, ?, ?, ?, ?)",
                             [(row.lastrowid, l.kind, l.chapter, l.section, l.volume, l.page, l.number) for l in c.locators])

    located = sorted((p, o, ev["rank"], rid) for p, o, rid, _, ev in _hadith_links(conn, "cited_chapter"))
    located_at = {(p, o) for p, o, *_ in located}
    for key, kind_source, source, meal, rowid, paragraph, ord_ in conn.execute(
            "SELECT hadith_key, kind_source, source, meal, rowid, paragraph_id, ord FROM arabic"
            " WHERE hadith_key IS NOT NULL").fetchall():
        keys.add(key)
        if source and source != "REF-TODO":
            add_citations(key, paragraph, ord_, "source", source)
        # Kısa ifadede künye anahtara yayılmaz: başka yerde başka hadisin parçası olabilir.
        cited = row_cited(source, meal) if key in entries and not entries[key].get("identifies", True) else None
        entry = {**entries[key], "located": {}} if key in entries else None
        value = "located_chapter" if entry and (paragraph, ord_) in located_at else support(entry, kind_source, cited, source)
        conn.execute("UPDATE arabic SET hadith_support = ? WHERE rowid = ?", (value, rowid))
    for key in keys & set(entries):
        for raw in entries[key].get("nurpedia", ()):
            add_citations(key, None, None, "nurpedia", raw)
    report.counts["hadith_stale"] = len(keys - set(entries))
    from risale_mcp.links_hadis import report_id
    matches = sorted({(part, json.loads(ev)["rank"], report_id(t)) for part, t, ev in conn.execute(
        "SELECT part, target, evidence FROM links WHERE method = 'corpus' AND part IS NOT NULL"
        " AND relation IS NOT 'mentioned'")})
    # K9.1 C: Feyz ya da Keşf maddesinin şerhinde anılan söz rivayet değildir, eşleşme sayılmaz; metni gösterilir
    mentioned = {report_id(t) for (t,) in conn.execute(
        "SELECT target FROM links WHERE method = 'corpus' AND relation = 'mentioned'")}
    used = {rid for _, _, rid in matches} | {rid for *_, rid in located} | mentioned
    _insert_reports(conn, used, _report_store(path))
    conn.executemany("INSERT INTO hadith_matches VALUES (?, ?, ?)", matches)
    conn.executemany("INSERT INTO hadith_located VALUES (?, ?, ?, ?)", located)
    conn.executemany("INSERT INTO hadith_parts VALUES (?, ?, ?)",
                     [(key, entries[key]["match"], entries[key].get("total", 0)) for key in keys & set(entries)])
    report.counts["hadith_reports"] = len(used)


def _insert_reports(conn: sqlite3.Connection, wanted: set[str], store: dict[str, dict]) -> None:
    have = {r[0] for r in conn.execute("SELECT id FROM hadith_reports")}
    missing = wanted - have - set(store)
    if missing:
        raise ValueError(f"metni olmayan rivayet: {sorted(missing)[:5]}")
    conn.executemany("INSERT INTO hadith_reports VALUES (?, ?, ?, ?, ?, ?)",
                     [(rid, store[rid]["title"], store[rid]["number"], store[rid]["text"], store[rid]["source"],
                       json.dumps(grades, ensure_ascii=False) if (grades := kept_grades(store[rid]["grades"])) else None)
                      for rid in sorted(wanted - have)])


READ_FROM = ("cited", "phrase_found", "marked", "unsupported")   # okumayla bulunan bu dayanakları `read_chapter` yapar


def _insert_region(conn: sqlite3.Connection, report: BuildReport) -> None:
    """Künyenin bölgesinde okumayla bulunan rivayetler (`hadis/reading.jsonl`), geçiş başına. Künyesi yalnız anılmış
    geçişin dayanağı `read_chapter` olur; metni derlemde bulunmuş geçişte yalnız kaynakçanın notu değişir."""
    rows = list(dict.fromkeys((p, o, rid, rel) for p, o, rid, rel, _ in _hadith_links(conn, "reading", "hadis/reading.jsonl")))
    _insert_reports(conn, {rid for _, _, rid, _ in rows}, _report_store(REGION_PATH))
    conn.executemany("INSERT INTO hadith_region VALUES (?, ?, ?, ?)", rows)
    places = {(p, o) for p, o, *_ in rows}
    conn.executemany(f"UPDATE arabic SET hadith_support = 'read_chapter' WHERE paragraph_id = ? AND ord = ?"
                     f" AND hadith_support IN ({','.join('?' * len(READ_FROM))})", [(p, o, *READ_FROM) for p, o in places])
    report.counts["hadith_region"] = len(places)


def _insert_readings(conn: sqlite3.Connection, path: Path, report: BuildReport) -> None:
    """Model okumaları (`hadis/reading_lead.jsonl`, yalnız yerel) ve rivayet denetiminin uyarıları (`readings.json`)."""
    from risale_mcp.links_hadis import report_id
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = sorted({(part, report_id(t), ev["kind"], ev.get("tier"), ev.get("in_cited_chapter"), *ev["readers"],
                    *ev["speaker"], ev["denied"], ev["same"])
                   for part, t, ev in ((part, t, json.loads(ev)) for part, t, ev in conn.execute(
                       "SELECT part, target, evidence FROM links WHERE file = 'hadis/reading_lead.jsonl'"))},
                  key=lambda r: tuple("" if x is None else str(x) for x in r))
    keys = {r[0] for r in rows}
    flags, verdicts = [], []
    for key, part in data["parts"].items():
        if key in keys or conn.execute("SELECT 1 FROM arabic WHERE hadith_key = ? LIMIT 1", (key,)).fetchone():
            flags += [(key, f) for f in part["flags"]]
            verdicts += [(key, v["report"], v["verdict"], v["text"]) for v in part["verdicts"]]
    _insert_reports(conn, {r[1] for r in rows} | {v[1] for v in verdicts}, _report_store(path))
    conn.executemany("INSERT INTO hadith_readings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    conn.executemany("INSERT INTO hadith_flags VALUES (?, ?)", flags)
    conn.executemany("INSERT INTO hadith_verdicts VALUES (?, ?, ?, ?)", verdicts)
    report.counts["hadith_readings"] = len(rows)


TURKISH_READINGS_SCHEMA = """
-- Yalnız Türkçe aktarılan hadislerin model okuması (E7.5, `hadis_turkce_okuma.py`): yalnız `kisisel` profilde kurulur,
-- genel veritabanında tablo yoktur (şema sürümü artmadı). Hüküm değildir; Türkçe söz müellifin aktarmasıdır.
CREATE TABLE hadith_turkish_readings (
    sentence_id TEXT NOT NULL,           -- Risale cümlesi
    quote       TEXT NOT NULL,           -- okuyucuya gösterilen Türkçe söz
    words       TEXT NOT NULL,           -- sözün arama biçimi (`search_words`), boşlukla
    report_id   TEXT NOT NULL,           -- hadis kütüphanesindeki kimlik (abudawud/3661)
    book        TEXT NOT NULL,
    number      TEXT NOT NULL,
    excerpt     TEXT NOT NULL,           -- rivayetin metninin başı
    relation    TEXT NOT NULL,           -- JSON: iki okuyucunun cevabı (same, part)
    speaker     TEXT NOT NULL,           -- prophet, other, unclear
    notes       TEXT NOT NULL,           -- JSON: okuyucuların gerekçeleri
    layers      TEXT,                    -- JSON: başkalarının katmanları, adıyla (Şuayb, Zehebî, Esed)
    book_notes  TEXT,                    -- JSON: kitabın kendi hüküm ifadeleri (Heysemî, Münâvî, Tirmizî)
    kunye       TEXT,                    -- JSON: rivayetin künyeleri
    similarity  REAL,
    human       TEXT                     -- JSON: kullanıcının okuması, söz başına (sabit okuyucu numarası, karar, not)
);
CREATE INDEX hadith_turkish_readings_sentence ON hadith_turkish_readings(sentence_id);
"""


def _insert_turkish_readings(conn: sqlite3.Connection, path: Path, report: BuildReport) -> None:
    """E7.5'in okumaları: profilde bulunan cümlelerin, bulunan rivayetleriyle (rivayetin kaydı dosyadadır)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    store = data.get("reports")
    if store is None:
        raise ValueError(f"{path}: rivayet kayıtları yok; `uv run python -m risale_mcp.hadis_turkce_okuma sonuc` ile yenileyin")

    def dumps(x):
        return json.dumps(x, ensure_ascii=False) if x else None

    rows = []
    for f in data["found"]:
        if not conn.execute("SELECT 1 FROM sentences WHERE id = ?", (f["sentence"],)).fetchone():
            continue
        for r in f["reports"]:
            rec = store[r["id"]]
            rows.append((f["sentence"], f["quote"], " ".join(search_words(f["quote"])), r["id"], rec["book"],
                         rec["number"], rec["excerpt"], json.dumps(r["relation"]), r["speaker"],
                         json.dumps([n for n in r["notes"] if n], ensure_ascii=False), dumps(rec["layers"]),
                         dumps(rec["book_notes"]), dumps([k["id"] for k in r["kunye"]]), r["sim"],
                         dumps(f.get("human"))))
    conn.executescript(TURKISH_READINGS_SCHEMA)
    conn.executemany(f"INSERT INTO hadith_turkish_readings VALUES ({', '.join('?' * 15)})", rows)
    report.counts["hadith_turkish_readings"] = len(rows)


def _insert_links(conn: sqlite3.Connection, report: BuildReport) -> None:
    """Âyet ilişkileri: bütün eserler ve âyet eşlemesi yazıldıktan sonra veritabanından çıkarılır."""
    conn.row_factory = sqlite3.Row
    links = find_links(conn)
    conn.row_factory = None
    conn.executemany("INSERT INTO ayah_links VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                     [(l.sura, l.ayah_start, l.ayah_end, l.kind, l.strength, l.node_id, l.scope, l.evidence_id)
                      for l in links])
    report.links.update(f"{l.kind}/{l.strength}" for l in links)


def _insert_quran(conn: sqlite3.Connection, quran: Quran, report: BuildReport) -> None:
    data = quran.data
    conn.executemany("INSERT INTO quran_translators VALUES (?, ?, ?)",
                     [(t["id"], i, t["name"]) for i, t in enumerate(data["translations"])])
    for sura in data["suras"]:
        conn.execute("INSERT INTO quran_suras VALUES (?, ?, ?, ?)",
                     (sura["number"], sura["name"], sura["name_ar"], len(sura["ayahs"])))
        conn.executemany("INSERT INTO quran_ayahs VALUES (?, ?, ?, ?)",
                         [(sura["number"], a["ayah"], a["text"], a["text_simple"]) for a in sura["ayahs"]])
        conn.executemany("INSERT INTO quran_translations VALUES (?, ?, ?, ?, ?, ?)",
                         [(key, sura["number"], a["ayah"], text, *a.get("spans", {}).get(key, (a["ayah"], a["ayah"])))
                          for a in sura["ayahs"] for key, text in a["translations"].items()])
        report.counts["quran_ayahs"] += len(sura["ayahs"])


def _insert_sentence_aliases(conn: sqlite3.Connection, report: BuildReport) -> None:
    """Yeniden numaralanan cümlelerin eski kimlikleri (A6; `kimlik_esleme.py`): yalnız profildeki eserlerinki, ve
    yalnız hedefi bu veritabanında olanlar."""
    works = {r[0] for r in conn.execute("SELECT slug FROM works WHERE built = 1")}
    rows = []
    for old, new, work, name in kimlik_esleme.load_all(works):
        first, _, last = new.partition("..")
        if last and "/" not in last:
            last = first.rsplit("/", 1)[0] + "/" + last
        rows.append((old, first, last or first, work, name))           # note: eşlemenin adı (`library.RENUMBERED`)
    present = {r[0] for r in conn.execute("SELECT id FROM sentences")} if rows else set()
    rows = [r for r in rows if r[1] in present and r[2] in present and r[0] not in present]
    conn.executemany("INSERT INTO sentence_aliases VALUES (?, ?, ?, ?, ?)", rows)
    report.counts["sentence_aliases"] = len(rows)


KUNYE_SCHEMA = """
-- Rivayet künyeleri (E7): Risale'deki rivayetin hadis kütüphanesinde girdiği künyeler. Şema sürümü artmadı: tablo
-- yoksa alan yoktur. Künyenin üyeleri hadis sunucusundadır (`get_parallels`), burada yalnız kimliği ve boyutu.
CREATE TABLE hadith_kunye (
    report_id  TEXT NOT NULL,            -- hadith_reports.id
    kunye_id   TEXT NOT NULL,            -- kunye/12
    library_id TEXT NOT NULL,            -- rivayetin hadis kütüphanesindeki kimliği (bukhari/6094)
    size       INTEGER NOT NULL,
    books      INTEGER NOT NULL,
    wording    TEXT NOT NULL
);
CREATE INDEX hadith_kunye_report ON hadith_kunye(report_id);
"""


def _insert_kunye(conn: sqlite3.Connection, path: Path, report: BuildReport,
                  library_ids: dict[str, str] | None = None) -> None:
    """Risale'nin rivayetleri künyelere (`rivayet_kunye.py`): Kütüb-i Sitte'de Hadith API numarasıyla (`bukhari:6094`),
    öbür kitaplarda baskının numarasıyla (`musned:14870` -> `musned/14870`); `hadis_db.resolve_target` ile aynı kural.
    Kimlik `_library_ids`'ten (kitapların api alanı). B16 Tur 5: önceden API numarası yalnız künye üyelerinden
    biliniyordu, bilinmeyende Kütüb-i Sitte'de de numara kimlik sayılıyordu (`muslim:196` -> `muslim/196`, oysa
    `muslim/55`): rivayete başka hadisin künyesi bağlanıyordu. Kütüb-i Sitte'de numara kimlik sayılmaz."""
    from risale_mcp.hadis_db import AUTHORS
    data = json.loads(path.read_text(encoding="utf-8"))
    by_api, by_id = {}, defaultdict(list)
    for k in data["kunye"]:
        core = next((m for m in k["members"] if m["id"] == k["core"]), k["members"][0])
        row = (k["id"], len(k["members"]), len({m["id"].split("/")[0] for m in k["members"]}),
               " ".join((core.get("excerpt") or "").split()[:10]) + "…")
        for m in k["members"]:
            by_id[m["id"]].append(row)
            if m.get("api") is not None:
                by_api[(m["id"].split("/")[0], m["api"])] = m["id"]
    conn.executescript(KUNYE_SCHEMA)
    rows = []
    for (rid,) in conn.execute("SELECT id FROM hadith_reports").fetchall():
        book, _, number = rid.partition(":")
        lib = (library_ids or {}).get(rid)
        if lib is None:
            lib = by_api.get((book, int(number))) if number.isdigit() else None
            lib = lib or (None if book in AUTHORS else f"{book}/{number}")
        rows += [(rid, kid, lib, size, books, wording) for kid, size, books, wording in by_id.get(lib, ())]
    conn.executemany("INSERT INTO hadith_kunye VALUES (?, ?, ?, ?, ?, ?)", rows)
    report.counts["hadith_kunye"] = len({r[0] for r in rows})


LIBRARY_IDS_SCHEMA = """
-- B16 Tur 5 (HD05): Risale'nin rivayetinin hadis kütüphanesindeki kimliği. Kütüb-i Sitte'de rivayetin kimliği Hadith
-- API numarasıdır (`bukhari:1`), kütüphanenin kimliği baskının numarası (`bukhari/1` başka hadistir): model kimliği
-- kendisi kurmasın. Şema sürümü artmadı: tablo yoksa alan yoktur.
CREATE TABLE hadith_library_ids (
    report_id  TEXT PRIMARY KEY,         -- hadith_reports.id
    library_id TEXT NOT NULL             -- bukhari/1 (el-Buğa), muslim/1907, musned/14870
);
"""


def _library_ids(conn: sqlite3.Connection) -> dict[str, str]:
    """Rivayetin hadis kütüphanesindeki kimliği, `hadis_db.resolve_target` ile aynı kural: Kütüb-i Sitte'de kitabın
    `api` alanı, öbür kitaplarda baskının numarası (kitabın JSON'u varsa). Bir API numarası baskıda birden çok hadise
    verilmişse (Buhârî'de 4719 hem 4442 hem 6035) metni en çok kelime paylaşan seçilir; metin yoksa kimlik verilmez.
    Kitaplar yoksa (sunucu) boş."""
    from risale_mcp.hadis_db import AUTHORS, KUTUB_DIR
    from risale_mcp.hadis_kutub import load_index_books
    books = load_index_books()
    if not books:
        return {}
    by_api: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for b, d in books.items():
        for h in d["hadiths"]:
            if h.get("api") is not None:
                by_api[(b, int(h["api"]))].append(h)
    out = {}
    for rid, text in conn.execute("SELECT id, text FROM hadith_reports").fetchall():
        book, _, number = rid.partition(":")
        if book in AUTHORS:
            found = by_api.get((book, int(number)), []) if number.isdigit() else []
            if len(found) > 1:
                words = set(search_words(text or ""))
                scored = sorted(((len(words & set(search_words(h.get("text") or ""))), h["id"]) for h in found),
                                reverse=True)
                found = [h for h in found if h["id"] == scored[0][1]] if scored[0][0] > scored[1][0] else []
            if found:
                out[rid] = found[0]["id"]
        elif (KUTUB_DIR / f"{book}.json").exists():
            out[rid] = f"{book}/{number}"
    return out


def _insert_library_ids(conn: sqlite3.Connection, report: BuildReport, ids: dict[str, str]) -> None:
    if not ids:
        return
    conn.executescript(LIBRARY_IDS_SCHEMA)
    conn.executemany("INSERT INTO hadith_library_ids VALUES (?, ?)", sorted(ids.items()))
    report.counts["hadith_library_ids"] = len(ids)

def _insert_lugat(conn: sqlite3.Connection, path: Path, report: BuildReport) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO lugat VALUES (?, ?, ?, ?, ?)", [
        (e["id"], e["word"], e["meaning"], json.dumps(e["variants"], ensure_ascii=False) if e.get("variants") else None,
         int(bool(e.get("exact")))) for e in data["entries"]])
    conn.execute("INSERT INTO meta VALUES ('lugat_source', ?)", (json.dumps(data["source"], ensure_ascii=False),))
    report.counts["lugat"] = len(data["entries"])


def _insert_book(conn: sqlite3.Connection, book: dict, suras: SuraNames, quran: Quran | None,
                 report: BuildReport, kinds: Classifier | None = None) -> None:
    work = book["work"]
    _insert_nodes(conn, work, book["outline"], WORK_BY_SLUG[work].original_sections if work in WORK_BY_SLUG else ())
    _insert_paragraphs(conn, work, book["paragraphs"])
    hasiye = {p["id"] for p in book["paragraphs"] if p["kind"] == "hasiye"}
    _insert_sentences(conn, work, book["sentences"], hasiye)
    _insert_arabic(conn, book, suras, quran, report, kinds)
    conn.executemany("INSERT INTO notes VALUES (?, ?, ?, ?)",
                     [(work, n["node_id"], n.get("after"), n["text"]) for n in book.get("notes", [])])
    conn.executemany("INSERT INTO gaps VALUES (?, ?, ?, ?, ?)",
                     [(work, g["node_id"], g.get("after"), g["missing_blocks"], g.get("note"))
                      for g in book.get("gaps", [])])
    conn.executemany("INSERT INTO node_aliases VALUES (?, ?, ?, ?)",
                     [(a["old"], a["new"], work, a.get("note")) for a in book.get("aliases", [])])
    if quran is not None and WORK_BY_SLUG.get(work) and WORK_BY_SLUG[work].collection == Collection.TEFSIR:
        rows = tefsir_lemma.book_lemmas(book, quran)            # A6.3: lemma katmanı, her kurulumda
        conn.executemany("INSERT INTO tefsir_lemmas VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [
            (work, g["node_id"], g["first"], g["last"], g["sura"], g.get("ayah_start"), g.get("word_start"),
             g.get("ayah_end"), g.get("word_end"), g.get("text"), g.get("guven"), g.get("yontem"), int(bool(g.get("genel"))))
            for g in rows])
        report.counts["tefsir_lemmas"] += sum(not g.get("genel") for g in rows)
    c = report.counts
    c["nodes"] += len(book["outline"])
    c["paragraphs"] += len(book["paragraphs"])
    c["mapped"] += sum("text" not in p for p in book["paragraphs"])
    c["sentences"] += len(book["sentences"])
    c["notes"] += len(book.get("notes", []))
    c["gaps"] += len(book.get("gaps", []))


def _verify(conn: sqlite3.Connection, report: BuildReport) -> None:
    """Tablolardaki sayılar JSON'lardan sayılanlarla aynı olmalı."""
    c = report.counts
    expected = {
        "nodes": c["nodes"], "nodes_fts": c["nodes"], "paragraphs": c["paragraphs"],
        "sentences": c["sentences"], "sentences_fts": c["sentences"], "arabic": c["arabic"],
        "notes": c["notes"], "gaps": c["gaps"], "works WHERE built = 1": report.works,
    }
    wrong = []
    for table, n in expected.items():
        found = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        if found != n:
            wrong.append(f"{table}: {found} (beklenen {n})")
    orphans = conn.execute(
        "SELECT count(*) FROM sentences s LEFT JOIN paragraphs p ON p.id = s.paragraph_id"
        " LEFT JOIN nodes n ON n.id = s.node_id WHERE p.id IS NULL OR n.id IS NULL").fetchone()[0]
    if orphans:
        wrong.append(f"paragrafı ya da düğümü olmayan cümle: {orphans}")
    # Mecmua ana cildin kimliklerine işaret eder; ana cilt yeniden üretilip kimlikleri değiştiyse
    # mecmua da yeniden eşlenmelidir (`build --all`).
    for table, column, target in (("paragraph_sources", "source_paragraph_id", "paragraphs"),
                                  ("node_sources", "source_node_id", "nodes"), ("gaps", "after", "paragraphs")):
        dangling = conn.execute(f"SELECT {column} FROM {table} WHERE {column} NOT IN (SELECT id FROM {target})"
                                " LIMIT 3").fetchall()
        if dangling:
            wrong.append(f"{table}: ana ciltte bulunmayan kimlik, ör. {[r[0] for r in dangling]};"
                         " mecmuaları yeniden eşleyin")
    if wrong:
        raise RuntimeError("Veritabanı JSON'larla tutmuyor:\n  " + "\n  ".join(wrong))


def check_permissions(catalog: list[Work], built: set[str], profile: Profile) -> list[str]:
    """H3: sunucuya giden (`private` olmayan) profil yalnız izni kayıtlı eserleri kurar. İzin kaydı olmayan ya da
    reddedilen kaynaktan gelen eser kurulumu durdurur, sessizce düşmez. Kullanıcının kararını bekleyen istisnalar
    (`Work.public_without_record`) uyarı olarak döner."""
    if profile.private:
        return []
    wrong, warnings = [], []
    for work in catalog:
        if work.slug not in built:
            continue
        key = work.permission_key
        permission = PERMISSIONS.get(key) if key else None
        if permission is None:
            wrong.append(f"{work.slug}: izin kaydı yok ({key!r})")
        elif not permission.public:
            if work.public_without_record:
                warnings.append(f"{work.slug}: {permission.source} ({permission.kind}); {work.public_without_record}")
            else:
                wrong.append(f"{work.slug}: {permission.source} ({permission.kind})")
    if wrong:
        raise RuntimeError(f"{profile.name} profili izni kayıtlı olmayan eser kuruyor (docs/izinler.md, "
                           "catalog/permissions.py; ya izin yazılır ya eser private olur):\n  " + "\n  ".join(wrong))
    return warnings


def build_profile(profile: Profile, accept_id_changes: bool = False) -> BuildReport:
    """Profilin veritabanını kaynak klasörlerinden kurar. Var olan cümle ya da bölüm kimliği değişirse kurulum durur
    (`manifest.py`); kasıtlıysa `accept_id_changes`."""
    profile.db.parent.mkdir(parents=True, exist_ok=True)
    return build(profile.book_dirs, profile.db, QURAN_PATH, profile, RAW_DIR / Site.RISALEOKU_APP, HADIS_PATH,
                 manifest_check=True, accept_id_changes=accept_id_changes,
                 lugat_path=LUGAT_PATH if Collection.KULLIYAT in profile.collections else None)


def build(books_dir: Path | Iterable[Path], out: Path, quran_path: Path | None = None,
          profile: Profile = KISISEL, meals_from: Path | None = None, hadis_path: Path | None = None,
          links_dir: Path | None = None, manifest_check: bool = False, accept_id_changes: bool = False,
          lugat_path: Path | None = None) -> BuildReport:
    """`quran_path` verilirse (ve dosya varsa) Kur'ân katmanı kurulur, Risale'deki âyetler onunla eşlenir.
    `links_dir`: bağ dosyaları (varsayılan `data/links`; testler kendi klasörünü verir).
    `profile`: hangi eserlerin gireceği; profil dışındaki JSON'lar atlanır. `meals_from`: risaleoku ham verisi;
    Arapça parçaların türünde aynı metnin meal kaydı da kanıt olur (bkz. `arabic_kinds`). `manifest_check`: kimlik
    manifestosuyla denetim (`manifest.py`; yalnız profil kurulumu, testler kapalı)."""
    books = _load_books([books_dir] if isinstance(books_dir, Path) else books_dir)
    catalog = [w for w in WORKS if profile.includes(w)]
    known = {w.slug for w in WORKS}
    if unknown := set(books) - known:
        raise ValueError(f"Katalogda olmayan eser JSON'u: {sorted(unknown)}")
    books = {slug: book for slug, book in books.items() if slug in {w.slug for w in catalog}}
    quran = Quran.load(quran_path) if quran_path else None

    kinds = None
    if quran:
        evidence = read_meal_evidence(meals_from) if meals_from and meals_from.exists() else {}
        kinds = Classifier(quran, evidence, {slug: data for slug, (data, _) in books.items()})
    suras = SuraNames()
    for data, _ in books.values():
        for p in data["paragraphs"]:
            for part in p.get("arabic", []):
                if part["kind"] == "ayet" and part.get("source"):
                    suras.learn(part["source"])

    tmp = out.with_name(out.name + ".tmp")
    tmp.unlink(missing_ok=True)
    report = BuildReport()
    conn = sqlite3.connect(tmp)
    try:
        conn.execute("PRAGMA journal_mode = OFF")
        conn.execute("PRAGMA synchronous = OFF")
        conn.executescript(SCHEMA)
        with conn:
            report.permission_warnings = check_permissions(catalog, set(books), profile)
            for ord_, work in enumerate(catalog):
                data, sha1 = books.get(work.slug, (None, None))
                language = data.get("language", work.language) if data else work.language
                source = work.source
                record = edition(work) if data else None
                conn.execute(
                    "INSERT INTO works VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (work.slug, ord_, work.title, work.group, work.collection, work.authority, int(work.translation), language,
                     work.status, work.note or None, source and source.site, source and source.book, int(data is not None), sha1,
                     work.author, work.translator, work.editor, work.compiler, work.permission_key,
                     json.dumps(record, ensure_ascii=False) if record else None))
                if data:
                    _insert_book(conn, data, suras, quran, report, kinds)
                    report.works += 1
            if quran:
                _insert_quran(conn, quran, report)
                _insert_links(conn, report)
            _load_links(conn, profile, report, links_dir)
            _computed_links(conn, profile, report, links_dir,
                            dump=links_dir is not None or out.resolve() == profile.db.resolve())
            _load_reviews(conn, report, links_dir)
            if hadis_path and hadis_path.exists():
                _insert_hadith(conn, hadis_path, report)
                _insert_region(conn, report)                          # okumayla bulunan: iki profilde de
                if profile.private and READINGS_PATH.exists():      # hadisçi görmeden genel sunucuya çıkmaz
                    _insert_readings(conn, READINGS_PATH, report)
                if profile.private and TURKCE_OKUMA_PATH.exists():  # E7.5: aynı kural
                    _insert_turkish_readings(conn, TURKCE_OKUMA_PATH, report)
                library_ids = _library_ids(conn)
                if KUNYE_PATH.exists():
                    _insert_kunye(conn, KUNYE_PATH, report, library_ids)
                _insert_library_ids(conn, report, library_ids)
            if lugat_path and lugat_path.exists():
                _insert_lugat(conn, lugat_path, report)
            _insert_sentence_aliases(conn, report)
            sura_rows = suras.rows()
            # Veride hiç numarasıyla geçmeyen sûreler de adıyla aranabilsin (Kur'ân katmanının Türkçe adları).
            learned = {key for key, _, _ in sura_rows}
            sura_rows += [(key, n, name) for n, name in enumerate(SURA_NAMES, 1)
                          if (key := SuraNames.key(name)) not in learned]
            conn.executemany("INSERT INTO sura_names VALUES (?, ?, ?)", sura_rows)
            report.counts["sura_names"] = len(sura_rows)
            conn.executemany("INSERT INTO meta VALUES (?, ?)", [
                ("schema_version", str(SCHEMA_VERSION)),
                ("normalization", NORMALIZATION),
                ("built_at", datetime.now(timezone.utc).isoformat(timespec="seconds")),
            ])
        _verify(conn, report)
        if profile.name == "tefsir":
            report.counts["risale_refs"] = _risale_refs(conn)
        if profile.name == "klasik":
            report.counts["work_refs"] = _work_refs(conn)
            report.counts["risale_quotes"] = _risale_quotes(conn)
        if manifest_check:
            from risale_mcp import manifest
            report.id_changes = manifest.check_build(conn, profile.name, accept_id_changes)
        for table in ("sentences_fts", "nodes_fts"):
            conn.execute(f"INSERT INTO {table} ({table}) VALUES ('optimize')")
        conn.execute("ANALYZE")
        conn.commit()
    except BaseException:
        conn.close()
        tmp.unlink(missing_ok=True)
        raise
    conn.close()
    tmp.replace(out)
    if kinds and meals_from and profile is KISISEL:
        write_report(kinds.report, INTERIM_DIR / "arabic_kinds")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", choices=PROFILES, default=KISISEL.name, help="kurulacak profil")
    parser.add_argument("--accept-id-changes", action="store_true",
                        help="var olan kimliklerin değişmesini kabul et (kasıtlı ayrıştırma değişikliği; bkz. manifest.py)")
    args = parser.parse_args()
    if args.profile == "hadis":
        sys.exit("hadis profili `uv run python -m risale_mcp.hadis_db` ile kurulur (birimi hadistir, eser modeli değil).")
    profile = PROFILES[args.profile]
    if not any(path for books_dir in profile.book_dirs for path in books_dir.glob("*.json")):
        sys.exit("Eser JSON'u yok; önce `uv run python -m risale_mcp.build --all`.")
    report = build_profile(profile, args.accept_id_changes)
    print("\n".join(report.lines()))
    if report.counts["quran_ayahs"] and Collection.KULLIYAT in profile.collections:   # Risale'nin âyet denetimi
        AYAH_REPORT.parent.mkdir(parents=True, exist_ok=True)
        AYAH_REPORT.write_text(report.ayah_report(), encoding="utf-8")
        print(f"  âyet denetimi: {AYAH_REPORT.relative_to(ROOT)}")
    out = profile.db
    shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    print(f"  yazıldı: {shown} ({out.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
