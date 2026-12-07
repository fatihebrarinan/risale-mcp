"""Aşama 2: ham kaynak verisinden eser JSON'ları.

Kullanım:
    uv run python -m risale_mcp.build sozler lemeat   # seçilen eserler
    uv run python -m risale_mcp.build --all           # ayrıştırıcısı olan bütün eserler (şimdilik erisale)

Çıktılar:
    data/library/<koleksiyon>/<eser>.json  eserin başlık ağacı, paragrafları, hâşiyeleri, cümleleri
    data/interim/outline/<eser>.txt   elle kontrol için girintili başlık ağacı
Sonunda `ESERLER.md` kontrol listesi yenilenir ve profillerin veritabanları (`data/dist/<profil>/risale.db`) bütün
JSON'lardan yeniden kurulur (`--no-db` ile atlanır). Metni değişen cümlelerin anlamsal arama
vektörü yoksa bildirilir; `python -m risale_mcp.embeddings build voyage-context-4` tamamlar.
"""

import argparse
import json
import re
import sys
from collections import Counter
from functools import cache

from risale_mcp import build_db, checklist, embeddings, kimlik_esleme, local_only, sentences
from risale_mcp.books import erisale as erisale_parser
from risale_mcp.books import kastamonur as kastamonur_parser
from risale_mcp.books import mesnevi_arabi as mesnevi_parser
from risale_mcp.books import rasaelalnour as rasaelalnour_parser
from risale_mcp.books import risale_online as risale_online_parser
from risale_mcp.books import risaleoku as risaleoku_parser
from risale_mcp.books import risaleoku_app as risaleoku_app_parser
from risale_mcp.books import nurpedia as nurpedia_parser
from risale_mcp.books import beyzavi, elmalili, klasik_openiti, printed, rumuzat, saykal, tefsir_openiti, telif
from risale_mcp.books import yeniasya as yeniasya_parser
from risale_mcp.books.mecmua import CanonicalIndex, MappingReport, map_to_canonical
from risale_mcp.books.model import Book
from risale_mcp.catalog import WORKS, Collection, Group, Site, Status, Work, get_work
from risale_mcp.db import connect
from risale_mcp.paths import DB_PATH, INTERIM_DIR, KULLIYAT_DIR, RAW_DIR, ROOT
from risale_mcp.profiles import PROFILES
from risale_mcp.sources import kesif as kesif_source
from risale_mcp.sources import kullanici as kullanici_source
from risale_mcp.sources import nurpedia as nurpedia_source
from risale_mcp.sources import qurancom as qurancom_source
from risale_mcp.sources import rasaelalnour as rasaelalnour_source
from risale_mcp.sources import erisale

OUTLINE_DIR = INTERIM_DIR / "outline"
# Aslı Arapça eserler: (dipnot sınıflayıcısı, `<…>` satırları manzum metin mi)
ARABIC_OUTLINES = {
    "isaratul-icaz-arabi": (),
    "el-mesnevi-el-arabi": (),
    "kizil-icaz-arabi": (lambda note: ("serh", note), True),
    "talikat-arabi": (saykal._talikat_note,),
    "hutbe-i-samiye-arabi": (),
}
HASIYE_ID = re.compile(r"/h\d+/")
PARSEABLE_SITES = set(Site)


@cache
def _canonical_index() -> CanonicalIndex:
    """Ana ciltlerin eşleme dizini; ana ciltler mecmualardan önce üretildiği için diskten okunur."""
    return CanonicalIndex.load(KULLIYAT_DIR)


def mapping_report(report: MappingReport) -> list[str]:
    total = report.mapped + report.unique
    return [
        f"  ikinci geçiş        : {report.filled} bulundu, {report.kept_unique} özgü kelimesi yüzünden metniyle kaldı",
        f"  ana cilde eşlenen   : {report.mapped}/{total} paragraf ({report.mapped / max(total, 1):.0%}) "
        f"{dict(report.sources.most_common(6))}",
        f"  mecmuaya özgü       : {report.unique} paragraf, {report.unique_hasiye} hâşiye",
        f"  birleşen eşleme     : {report.merged} paragraf (ana cilt paragrafı bölünmüş)",
        f"  kopuk kısa paragraf : {len(report.odd_moved)} bölümün ana cildine taşındı, {len(report.odd_short)} metniyle kaldı (K27.1)",
        *(f"      {s}" for s in report.unique_samples[:6]),
    ]


@cache
def _erisale_book(book_id: str) -> erisale.BookBlocks:
    return erisale.load_book(book_id, erisale.Archive(RAW_DIR / Site.ERISALE))


def outline_text(book: Book) -> str:
    counts = Counter(p["node_id"] for p in book.paragraphs if p["kind"] != "hasiye")
    lines = []

    def walk(node, depth: int) -> None:
        subtitle = f" — {node.subtitle}" if node.subtitle else ""
        lines.append(f"{'  ' * depth}{node.title}{subtitle}  [{node.id}] ¶{counts[node.id]}")
        for child in node.children:
            walk(child, depth + 1)
    walk(book.root, 0)
    return "\n".join(lines) + "\n"


def report(book: Book, sentence_list: list[dict]) -> list[str]:
    nodes = book.nodes()
    kinds = Counter(p["kind"] for p in book.paragraphs)
    arabic = sum(len(p.get("arabic", [])) for p in book.paragraphs)
    has_text = {p["node_id"] for p in book.paragraphs}
    empty = [n.id for n in nodes if not n.children and n.id not in has_text]
    return [
        f"{book.slug}: {len(nodes)} düğüm, {len(book.paragraphs) - kinds['hasiye']} paragraf, "
        f"{kinds['hasiye']} hâşiye, {arabic} Arapça parça",
        f"  paragraf türleri     : {dict(kinds.most_common())}",
        f"  cümle                : {len(sentence_list)} (hâşiyelerde {sum(bool(HASIYE_ID.search(s['id'])) for s in sentence_list)})",
        f"  metinsiz yaprak düğüm: {len(empty)} {empty[:5]}",
        f"  aynı adlı kardeş     : {len(book.renamed)} {book.renamed[:5]}",
    ]


def erisale_report(book: Book, parse: erisale_parser.ParseReport) -> list[str]:
    lines = [
        f"  satır içi düğüm      : {parse.inline_nodes}",
        f"  eşsiz BookOnly       : {len(parse.unmatched_book_only)} {parse.unmatched_book_only[:5]}",
        f"  başlıksız açıklama   : {parse.stray_descriptions}",
        f"  editör notu          : {len(book.notes)}",
        f"  kaynakta eksik       : {sum(g['missing_blocks'] for g in book.gaps)} blok {book.gaps[:3]}",
    ]
    if parse.restored_headings:
        lines.append(f"  yol bilgisinden başlık: {parse.restored_headings}")
    if parse.supplemented:
        lines.append(f"  Başka baskıdan tamamlanan: {parse.supplemented}")
    if parse.unknown_blocks:
        lines.append(f"  BİLİNMEYEN BLOK      : {dict(parse.unknown_blocks)}")
    return lines


def parse(work: Work) -> tuple[Book, list[str]]:
    """Eserin kaynağına göre ayrıştırıcıyı seçer: (eser, ayrıştırıcıya özgü rapor satırları)."""
    if work.source.site is Site.ERISALE:
        supplements = {s: risaleoku_app_parser.passage(s.book, RAW_DIR / Site.RISALEOKU_APP, s.first, s.stop)
                       for s in erisale_parser.SUPPLEMENTS.get(work.slug, ())}
        book, parse_report = erisale_parser.parse_work(work, _erisale_book(work.source.book), supplements)
        return book, erisale_report(book, parse_report)
    if work.source.site is Site.RISALE_ONLINE:
        return risale_online_parser.parse_work(work, RAW_DIR / Site.RISALE_ONLINE), []
    if work.source.site is Site.RISALEOKU:
        return risaleoku_parser.parse_work(work, RAW_DIR / Site.RISALEOKU), []
    if work.source.site is Site.RISALEOKU_APP:
        root = RAW_DIR / Site.RISALEOKU_APP
        if work.slug in ARABIC_OUTLINES:
            return risaleoku_app_parser.parse_with_outline(work, root, *ARABIC_OUTLINES[work.slug])
        return risaleoku_app_parser.parse_work(work, root), []
    if work.source.site is Site.YENIASYA:
        return yeniasya_parser.parse_work(work, RAW_DIR / Site.YENIASYA), []
    if work.source.site is Site.KASTAMONUR:
        return kastamonur_parser.parse_work(work, RAW_DIR / Site.KASTAMONUR), []
    if work.source.site is Site.RASAELALNOUR:
        (name,) = work.source.sections                     # arşivdeki Word dosyası
        docx = rasaelalnour_source.docx(RAW_DIR / Site.RASAELALNOUR, work.source.book, name)
        if work.slug == "el-mesnevi-el-arabi-harekeli":
            qurancom_source.fetch_pages(mesnevi_parser.qcf_pages(docx), RAW_DIR / "qurancom")
            nokta = rasaelalnour_source.docx(RAW_DIR / Site.RASAELALNOUR, work.source.book, "نقطة من نور معرفة الله.doc")
            book, report = mesnevi_parser.parse(work, docx, RAW_DIR / "qurancom", nokta)
            return book, [f"  QCF âyet               : {report.verses}, tanınmayan glif {report.unknown_glyphs}",
                          f"  dipnot               : {report.footnotes}, müellifin hâşiyesi {report.hasiye}"]
        if work.source.book == "saykulislam":
            book, report = saykal.parse(work, docx, KULLIYAT_DIR / "hutbe-i-samiye.json")
            return book, _flat_report(report)
        book, report = rasaelalnour_parser.parse_work(work, docx, KULLIYAT_DIR / "isaratul-icaz.json")
        return book, [f"  sayfa                : {report.pages}, birleşen paragraf {report.joined}",
                      f"  dipnot               : {report.footnotes}, işareti bulunamayan {len(report.unanchored)}"
                      f" {report.unanchored[:3]}"]
    if work.source.site is Site.KESIF:
        book, report = saykal.parse(work, kesif_source.docx_path(RAW_DIR / Site.KESIF, work.source.book))
        return book, [f"  dipnot               : {report.footnotes}, birleşen paragraf {report.joined}"]
    if work.source.site is Site.NURPEDIA:
        root = nurpedia_source.text_dir(RAW_DIR / "nurpedia", work.source.book)
        # Resim olan tablolar kullanıcının PDF'inden (eski kaynak): yerleri onun paragraflarıyla bulunur
        pdf, _ = rumuzat.parse(work, kullanici_source.pdf_path(RAW_DIR / Site.KULLANICI, work.source.book))
        book, report = nurpedia_parser.parse(work, root, pdf.to_json())
        return book, [f"  sayfa                : " + ", ".join(f"{t.split(':', 1)[1]} (sürüm {r})" for t, r in report.pages),
                      f"  hâşiye               : {report.hasiye}, metni bulunamayan {report.unmatched_notes[:3]}",
                      f"  PDF'ten tablo        : {report.tables}", *(f"      {r}" for r in report.table_runs),
                      f"  şablon artığı        : {report.templates}",
                      f"  takma ad (yeri değişen eski bölüm): {len(book.meta.get('aliases', []))}"]
    if work.source.site is Site.KULLANICI:
        book, report = rumuzat.parse(work, kullanici_source.pdf_path(RAW_DIR / Site.KULLANICI, work.source.book))
        return book, [f"  tablo                : {report.tables}",
                      f"  hâşiye               : {report.hasiye}, metni bulunamayan işaret {report.unmatched_marks[:3]},"
                      f" işareti bulunamayan metin {report.unmatched_texts[:3]}",
                      f"  Arapça               : harfe çevrilemeyen {len(report.pdf.unresolved)}"
                      f" {report.pdf.unresolved[:5]}, bağlanamayan hareke {report.pdf.stray_marks}"]
    if work.collection is Collection.KLASIK:
        book, report = klasik_openiti.parse(work)
        return book, ([f"  bölüm                : {report.sections}, fıkra {report.fikra}, madde {report.entries}",
                      f"  satır → paragraf     : {report.lines} → {report.paragraphs}; sayfası bilinmeyen {report.unknown_pages}",
                      f"  metne katılan başlık : {len(report.inline)} {report.inline[:6]}",
                      f"  atılan başlık satırı : {report.dropped}; beyit {report.verses}"]
                     + ([f"  metin katmanı        : {report.layers}; başlıktan önce gelen bâb metni {getattr(report, 'carried', 0)} (K2.1); cümlesi bitmeden gelen başlık {report.split}"]
                        if hasattr(report, "split") else [])
                     + ([f"  yapışık etiket (K6.1): metin sayılan {report.glued_matn}, metin bölümünde şerh "
                         f"{report.glued_serh} paragraf"] if getattr(report, "glued_matn", 0) or
                        getattr(report, "glued_serh", 0) else []))
    if work.source.site is Site.ARCHIVE_ORG and work.slug == "elmalili":
        book, report = elmalili.build(work)
        return book, [f"  sûre, birim, paragraf: {report.suras}, {report.units}, {report.paragraphs}; eksik sûre {report.missing}",
                      f"  Arapça parça         : {report.arabic}; Kur'ân'da yeri bulunan {report.found_own}, "
                      f"çözülemeyen {report.unreadable}, süs {report.ornaments}",
                      f"  bozuk kodlu Türkçe harf: {report.fixed}"]
    if work.source.site is Site.OPENITI and work.source.book != "beyzavi-shamela":
        book, report = tefsir_openiti.parse(work)
        a = report.alignment
        return book, [f"  âyet birimi          : altafsir {a.units}, çapalanan {a.anchored}, öncekine katılan {len(a.merged)}"
                      f" {a.merged[:8]}",
                      f"  satır → paragraf     : {report.lines} → {report.paragraphs - report.ayah_lines} (+{report.ayah_lines} âyet)",
                      f"  sayfası bilinmeyen paragraf: {report.unknown_pages}; aynı satırda birleşen birim "
                      f"{getattr(report, 'joined_units', 0)}; kaynağın paragrafları korundu: "
                      f"{getattr(report, 'keep_source_paragraphs', False)}",
                      f"  alınmayan            : ilk birimden önceki ön metin {report.front_words} kelime, baskının birim"
                      f" başlıkları {report.heading_words} kelime (düğümde); kaydırılan birim {getattr(report, 'moved_units', 0)}"]
    if work.source.site is Site.OPENITI:
        book, report = beyzavi.parse(work)
        return book, [f"  âyet birimi          : {report.units}, âyet satırı {report.ayah_lines}",
                      f"  satır → paragraf     : {report.lines} → {report.paragraphs - report.ayah_lines} (+{report.ayah_lines} âyet)",
                      f"  basılı sayfa         : {'–'.join(report.pages)}, sayfası bilinmeyen paragraf {report.unknown_pages}"]
    raise ValueError(f"{work.source.site} için ayrıştırıcı yok")


def _flat_report(report) -> list[str]:
    return [f"  sayfa                : {report.pages}, birleşen paragraf {report.joined}",
            f"  dipnot               : {report.footnotes}, işareti bulunamayan {len(report.unanchored)}"
            f" {report.unanchored[:3]}"]


def needs_mapping(work: Work) -> bool:
    """Mecmualar ve son çare kaynaktaki eserler: metni ana ciltlerde olan paragraflar oraya işaret eder."""
    return work.group is Group.MECMUA or work.is_secondary


def build_work(work: Work) -> None:
    book, extra = parse(work)
    work.book_path.parent.mkdir(parents=True, exist_ok=True)
    OUTLINE_DIR.mkdir(parents=True, exist_ok=True)
    data = book.to_json()
    if needs_mapping(work):
        kinds = rumuzat.MAPPED_KINDS if work.source.site in (Site.KULLANICI, Site.NURPEDIA) else None
        extra += mapping_report(map_to_canonical(data, _canonical_index(), kinds,
                                                 keep_unique=work.source.site is not Site.ERISALE,
                                                 fill=not work.private))     # sonradan derlemelerde dizin ve başlık çok
    data["sentences"] = sentences.segment(data)
    # Kaybolan bölüm kimlikleri takma adla çözülür (kullanıcının kararı, 2026-12-03): eşleme klasörlerindeki
    # `<eser>.dugumler.json` (`kimlik_esleme kur --dugum`) her eserde okunur (B18.2; önce yalnız İhyâ okuyordu).
    known = {a["old"] for a in data.get("aliases", [])}
    if more := [a for a in kimlik_esleme.node_aliases_for(work.slug) if a["old"] not in known]:
        data["aliases"] = data.get("aliases", []) + more
    if count := printed.apply(data):                          # yalnız sayfa veren klasik eserler
        extra.append(f"  basılı sayfalı cümle : {count}")
    extra.append(f"  telif bilgisi        : {telif.apply(data)} bölüm")
    out = work.book_path
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUTLINE_DIR / f"{work.slug}.txt").write_text(outline_text(book), encoding="utf-8")
    print("\n" + "\n".join(report(book, data["sentences"]) + extra))
    print(f"  yazıldı: {out.relative_to(ROOT)}", flush=True)


def _parseable(work: Work) -> bool:
    return work.source is not None and work.status is not Status.DEFERRED and work.source.site in PARSEABLE_SITES


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("works", nargs="*", help="katalogdaki eser slug'ları")
    parser.add_argument("--all", action="store_true", help="ayrıştırıcısı olan bütün eserler")
    parser.add_argument("--no-db", action="store_true", help="veritabanını yeniden kurma")
    parser.add_argument("--accept-id-changes", action="store_true",
                        help="var olan kimliklerin değişmesini kabul et (kasıtlı ayrıştırma değişikliği; bkz. manifest.py)")
    args = parser.parse_args()
    if not (args.all or args.works):
        sys.exit("Eser slug'ı ya da --all verin.")

    works = [w for w in WORKS if _parseable(w)] if args.all else [get_work(s) for s in args.works]
    # Eşleme dizini ana ciltlerden kurulur: onlar önce üretilmeli.
    works = [w for w in works if not needs_mapping(w)] + [w for w in works if needs_mapping(w)]
    for work in works:
        if not _parseable(work):
            reason = "ertelendi" if work.status is Status.DEFERRED else "bu kaynağın ayrıştırıcısı Aşama 4'te yazılacak"
            print(f"atlandı: {work.title} — {reason}.")
            continue
        build_work(work)
    checklist.main()
    if not args.no_db:
        for profile in PROFILES.values():
            if not profile.book_dirs:       # hadis profili `hadis_db` ile kurulur (birimi hadistir)
                continue
            lines = build_db.build_profile(profile, args.accept_id_changes).lines()
            print(f"\nveritabanı ({profile.name}):\n" + "\n".join(lines))
        local_only.main()
        if count := embeddings.missing(connect(DB_PATH)):
            print(f"\nanlamsal arama: {count} cümlenin vektörü yok; tamamlamak için "
                  f"`uv run python -m risale_mcp.embeddings build {embeddings.SEARCH_MODEL}`")


if __name__ == "__main__":
    main()
