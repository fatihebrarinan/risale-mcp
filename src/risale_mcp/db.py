"""SQLite veritabanının şeması ve bağlantısı.

Veritabanı `data/library/` altındaki eser JSON'larından `build_db` ile her seferinde sıfırdan kurulur;
asıl kaynak JSON'lardır, veritabanı elle düzenlenmez.

Kimlikler ve sıralar:
- `id` sütunları JSON'daki kalıcı kimliklerdir (`sozler/10/c032`); atıflar bunlarla yapılır.
- `seq` yalnızca bu veritabanında geçerli tamsayı anahtardır (FTS5 satır numarası). Eserler
  katalog sırasıyla, her eserin kayıtları kitap sırasıyla dizildiği için `seq` sırası okuma sırasıdır.
- `ord` eser içindeki sıradır. Düğümün alt ağacı `ord`..`last_ord` aralığındaki düğümlerdir.

Arama dizinleri metni `normalize.search_words` biçiminde tutar (işaretsiz, ı = i). Sorgular da
aynı biçime çevrilir (`search.py`); biçim değişirse `NORMALIZATION` artırılır ve veritabanı yeniden kurulur.

Anlamsal aramaya hazırlık: vektörler bu dosyaya değil, yeniden kurulumdan etkilenmeyen ayrı bir
dosyaya `(model, sentences.hash)` anahtarıyla yazılacak. Cümle metni değişmedikçe özeti de değişmez,
vektör geçerli kalır; aynı metin (ör. "﷽") tek vektör paylaşır. Sonuçlar `sentences.hash` üzerinden
birleştirilir ve kelime aramasıyla aynı `search.Hit` biçiminde döner.
"""

import sqlite3
from pathlib import Path

from risale_mcp.paths import DB_PATH

SCHEMA_VERSION = 21
NORMALIZATION = "search_words-1"

SCHEMA = """
CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Katalogdaki bütün eserler; JSON'u olmayanlar (bulunamayan, ertelenen) `built = 0`.
CREATE TABLE works (
    slug        TEXT PRIMARY KEY,
    ord         INTEGER NOT NULL,
    title       TEXT NOT NULL,
    group_name  TEXT NOT NULL,
    collection  TEXT NOT NULL,      -- `catalog.Collection`
    authority   TEXT NOT NULL,      -- `catalog.Authority`: metin kime ait
    translation INTEGER NOT NULL,   -- eser tercüme mi
    language    TEXT NOT NULL,
    status      TEXT NOT NULL,
    note        TEXT,
    site        TEXT,
    source_book TEXT,
    built       INTEGER NOT NULL,
    json_sha1   TEXT,
    author      TEXT,               -- eserin yazarı (`Work.author`); bilinmiyorsa NULL
    translator  TEXT,
    editor      TEXT,               -- muhakkik
    compiler    TEXT,               -- derleyen
    permission  TEXT,               -- izin kaydı (`catalog/permissions.py`)
    edition     TEXT                -- baskı kaydı, JSON (`catalog/editions.py`)
);

CREATE TABLE nodes (
    seq       INTEGER PRIMARY KEY,
    id        TEXT NOT NULL UNIQUE,
    work      TEXT NOT NULL REFERENCES works(slug),
    parent_id TEXT REFERENCES nodes(id),
    ord       INTEGER NOT NULL,
    last_ord  INTEGER NOT NULL,
    depth     INTEGER NOT NULL,
    title     TEXT NOT NULL,
    subtitle  TEXT,
    toc_title TEXT,
    type      TEXT,
    number    INTEGER,
    heading   TEXT,
    ref       TEXT NOT NULL,
    url       TEXT,
    written   TEXT,
    extra     TEXT                   -- JSON, kaynağa özgü (T6): müfessirin âyet birimi `verses`, basılı sayfa `printed`,
                                     -- eser içi katman `authority` ve `by` (muhakkikin girişi); Risale'de boş
);
CREATE INDEX nodes_work_ord ON nodes(work, ord);
CREATE INDEX nodes_parent ON nodes(parent_id);

-- Mecmua düğümünün ana ciltteki karşılıkları.
CREATE TABLE node_sources (
    node_id        TEXT NOT NULL REFERENCES nodes(id),
    ord            INTEGER NOT NULL,
    source_node_id TEXT NOT NULL,
    PRIMARY KEY (node_id, ord)
);
CREATE INDEX node_sources_source ON node_sources(source_node_id);

-- `text` NULL ise paragraf mecmuada ana cilde eşlenmiştir (`paragraph_sources`).
-- Hâşiyede `parent_id` bağlı olduğu paragraf (ya da başlıktaysa düğüm), `anchor` bağlı olduğu cümle;
-- `commentator` doluysa kayıt müellifin hâşiyesi değil, o kişinin şerhidir (Kızıl İcaz'da Abdülmecid Nursî).
CREATE TABLE paragraphs (
    id          TEXT PRIMARY KEY,
    work        TEXT NOT NULL REFERENCES works(slug),
    node_id     TEXT NOT NULL REFERENCES nodes(id),
    ord         INTEGER NOT NULL,
    kind        TEXT NOT NULL,
    text        TEXT,
    parent_id   TEXT,
    mark_offset INTEGER,
    anchor      TEXT,
    commentator TEXT,
    center      INTEGER NOT NULL DEFAULT 0,
    continued   INTEGER NOT NULL DEFAULT 0,
    verses      TEXT,                  -- müfessirin âyet satırı (`kind: ayah`): "quran:2:6" (T6)
    layer       TEXT                   -- paragrafın eser içi katmanı, bölümününkinden farklıysa (JSON; K6.1)
);
CREATE INDEX paragraphs_node ON paragraphs(node_id, ord);
CREATE INDEX paragraphs_parent ON paragraphs(parent_id);

CREATE TABLE paragraph_sources (
    paragraph_id        TEXT NOT NULL REFERENCES paragraphs(id),
    ord                 INTEGER NOT NULL,
    source_paragraph_id TEXT NOT NULL,
    PRIMARY KEY (paragraph_id, ord)
);
CREATE INDEX paragraph_sources_source ON paragraph_sources(source_paragraph_id);

-- Atıf birimi. `span_start`/`span_end` paragraf metnindeki konumdur; `hash` metnin SHA-1 özeti.
CREATE TABLE sentences (
    seq          INTEGER PRIMARY KEY,
    id           TEXT NOT NULL UNIQUE,
    work         TEXT NOT NULL REFERENCES works(slug),
    node_id      TEXT NOT NULL REFERENCES nodes(id),
    paragraph_id TEXT NOT NULL REFERENCES paragraphs(id),
    n            INTEGER NOT NULL,
    hasiye       INTEGER NOT NULL,
    span_start   INTEGER NOT NULL,
    span_end     INTEGER NOT NULL,
    text         TEXT NOT NULL,
    incipit      TEXT NOT NULL,
    hash         TEXT NOT NULL,
    ref          TEXT NOT NULL,
    printed      TEXT                   -- JSON: basılı cilt ve sayfa (yalnız sayfa veren klasik eserler; Risale'de boş)
);
CREATE INDEX sentences_node ON sentences(node_id, seq);
CREATE INDEX sentences_paragraph ON sentences(paragraph_id, seq);
CREATE INDEX sentences_hash ON sentences(hash);

-- Metindeki Arapça (ve Farsça…) parçalar. Âyette kaynak çözülebildiyse sûre ve âyet numaraları dolu.
-- `meal` nâşirin tercümesidir, müellifin değil. `ayah_check`: kaynağın verdiği numara Kur'ân metniyle
-- (Tanzil) denetlendi: exact, near (metin komşu âyetlerde), differs (iktibas, kısaltma ya da yanlış numara), empty.
CREATE TABLE arabic (
    paragraph_id TEXT NOT NULL REFERENCES paragraphs(id),
    ord          INTEGER NOT NULL,
    sentence_id  TEXT REFERENCES sentences(id),
    span_start   INTEGER NOT NULL,
    span_end     INTEGER NOT NULL,
    kind         TEXT NOT NULL,
    kind_source  TEXT NOT NULL DEFAULT 'kaynak',   -- türün dayanağı: kaynak, kuran, meal, erisale, baglam (arabic_kinds.py)
    meal         TEXT,
    source       TEXT,
    sura         INTEGER,
    ayah_start   INTEGER,
    ayah_end     INTEGER,
    ayah_check   TEXT,
    hadith_key     TEXT,                           -- harf iskeleti (`hadis.py`)
    hadith_support TEXT,                           -- dayanak: `hadis.py`; geçiş başına
    PRIMARY KEY (paragraph_id, ord)
);
CREATE INDEX arabic_ayah ON arabic(sura, ayah_start);
CREATE INDEX arabic_sentence ON arabic(sentence_id);
CREATE INDEX arabic_hadith ON arabic(hadith_key);

-- Hadis katmanı: eşleşen rivayetler (tam derlem ham veridedir). `grades`: [[âlim, derece], …], yalnız Hadith API'de.
CREATE TABLE hadith_reports (
    id     TEXT PRIMARY KEY,
    title  TEXT NOT NULL,
    number TEXT,
    text   TEXT NOT NULL,
    source TEXT NOT NULL,
    grades TEXT
);
-- Künyeler (`hadis_kunye.py`): ham metin her zaman durur. Geçişin künyesi `paragraph_id`, `ord` ile; nurpedia'nın
-- künyesi parçaya bağlıdır (`hadith_key`). `book` kayıtta olmayan kitapta boştur. Sayılar türüyle saklanır, yorumlanmaz.
CREATE TABLE hadith_books (
    id    TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    ar    TEXT,
    kind  TEXT NOT NULL,                           -- hadis, serh, tefsir, ikincil, diger
    api   TEXT                                     -- Hadith API derlemi
);
CREATE TABLE hadith_citations (
    id           INTEGER PRIMARY KEY,
    hadith_key   TEXT NOT NULL,
    paragraph_id TEXT,
    ord          INTEGER,
    origin       TEXT NOT NULL,                    -- source (kaynağın künyesi), nurpedia
    book         TEXT REFERENCES hadith_books(id),
    qualifier    TEXT,                             -- see, iktibas, by_meaning
    raw          TEXT NOT NULL,
    leftover     TEXT
);
CREATE INDEX hadith_citations_key ON hadith_citations(hadith_key);
CREATE INDEX hadith_citations_book ON hadith_citations(book);
CREATE TABLE hadith_locators (
    citation_id INTEGER NOT NULL REFERENCES hadith_citations(id),
    kind        TEXT NOT NULL,                     -- chapter, no, volume, page, number, bare
    chapter     TEXT,
    section     INTEGER,                           -- Hadith API bölümü
    volume      INTEGER,
    page        TEXT,
    number      TEXT
);
CREATE INDEX hadith_locators_citation ON hadith_locators(citation_id);
-- Künyeli aramada bulunan rivayetler: geçiş başına, künyesi başkasını göstermez (`hadis.py`).
CREATE TABLE hadith_located (
    paragraph_id TEXT NOT NULL,
    ord          INTEGER NOT NULL,
    rank         INTEGER NOT NULL,
    report_id    TEXT NOT NULL REFERENCES hadith_reports(id),
    PRIMARY KEY (paragraph_id, ord, rank)
);
CREATE TABLE hadith_parts (
    hadith_key TEXT PRIMARY KEY,
    match      TEXT NOT NULL,                      -- derlem sonucu: found, partly_found, phrase_found, none, short
    total      INTEGER NOT NULL                    -- bulunan rivayet sayısı (`hadith_matches` seçkidir)
);
CREATE TABLE hadith_matches (
    hadith_key TEXT NOT NULL,
    rank       INTEGER NOT NULL,
    report_id  TEXT NOT NULL REFERENCES hadith_reports(id),
    PRIMARY KEY (hadith_key, rank)
);
-- Bağlar (`links.py`, `data/links/**/*.jsonl`): Risale'nin âyet, hadis ve kendi içiyle bağlarının ortak kaydı. Profilde
-- bulunmayan kaynağa giden bağ yüklenmez; `private` dosyalar yalnız yerel profilde. Hadis tabloları bundan türetilir.
CREATE TABLE links (
    source   TEXT NOT NULL,                        -- cümle kimliği; scope section ise düğüm
    part     TEXT,                                 -- cümlede hangi Arapça parça (iskelet anahtarı)
    target   TEXT NOT NULL,                        -- quran:2:255, hadis:bukhari/52, hadis-derlem:tirmidhi:3839, risale:…
    type     TEXT NOT NULL,                        -- quote, relation, reference
    relation TEXT,
    method   TEXT NOT NULL,                        -- source_mark, quran_text, corpus, cited_chapter, reading, rule, curated
    strength TEXT NOT NULL,
    scope    TEXT NOT NULL,
    evidence TEXT,                                 -- JSON
    file     TEXT NOT NULL,                        -- bağ dosyası (alan/yöntem.jsonl)
    display  TEXT,                                 -- kaynağın kayıtlı atfı
    target_display TEXT                            -- metin hedefinin kayıtlı atfı: hedef bu profilde yoksa gösterilen (T4)
);
CREATE INDEX links_source ON links(source, part);
CREATE INDEX links_target ON links(target);
-- Denetim kararları (`link_reviews.py`, `data/links/reviews/`, H5): isimli denetçinin bir bağ üzerine geçerli kararı
-- (denetçi ve bağ başına son satır, geri çekilenler yok). Bağa anahtarıyla (kaynak, hedef, tür, parça) bağlanır; bağı
-- bu profilde olmayan karar yüklenmez. Eski biçimli kararlar (bölüm öneki ve âyet) yalnız testtedir.
CREATE TABLE link_reviews (
    source   TEXT NOT NULL,
    target   TEXT NOT NULL,
    type     TEXT NOT NULL,
    part     TEXT NOT NULL,                        -- parçasız bağda ''
    status   TEXT NOT NULL,                        -- reviewed, disputed
    strength TEXT,                                 -- denetçinin hükmü
    reviewer INTEGER NOT NULL,                     -- denetçinin sabit numarası (reviewers.json); ad ve kimlik girmez
    needs    TEXT NOT NULL,                        -- bağın gerektirdiği alanlar, virgülle (link_reviews.needed_fields)
    fields   TEXT NOT NULL,                        -- kararın karşıladığı alanlar ('' ise competent: false)
    date     TEXT NOT NULL,
    reason   TEXT,
    file     TEXT NOT NULL                         -- karar dosyası (alan/yöntem.jsonl)
);
CREATE INDEX link_reviews_key ON link_reviews(source, target, type, part);
-- Künyenin bölgesinde okumayla bulunan rivayet (`hadis_bolge.py`, `region.json`): iki profilde de. Geçiş başına; künyesi
-- yalnız anılmış geçişin dayanağı `read_chapter` olur, kaynakçanın notu "okumayla bulundu"dur (kullanıcının kararı).
CREATE TABLE hadith_region (
    paragraph_id TEXT NOT NULL,
    ord          INTEGER NOT NULL,
    report_id    TEXT NOT NULL REFERENCES hadith_reports(id),
    relation     TEXT NOT NULL                     -- iki okuyucunun cevabı: verbatim, abridged, by_meaning
);
CREATE INDEX hadith_region_place ON hadith_region(paragraph_id, ord);
-- Model okuması ve rivayet denetimi (`hadis_okumalar.py`): yalnız `kisisel` profilde dolu, genelde boş. Hüküm değildir.
-- kind: candidate (derlemde lafzı tutmayan parçanın okunan adayı), match (bulunan eşleşmenin okunan rivayeti).
CREATE TABLE hadith_readings (
    hadith_key       TEXT NOT NULL,
    report_id        TEXT NOT NULL REFERENCES hadith_reports(id),
    kind             TEXT NOT NULL,
    tier             TEXT,                         -- adayda: chapter (künyenin bölümünde), close (benzerlik)
    in_cited_chapter INTEGER,
    relation_a       TEXT NOT NULL,                -- iki okuyucunun cevabı: verbatim, abridged, by_meaning, related, different
    relation_b       TEXT NOT NULL,
    speaker_a        TEXT,
    speaker_b        TEXT,
    denied           INTEGER NOT NULL,             -- iki okuyucu da rivayette reddeden ifade gördü
    same             INTEGER NOT NULL              -- iki okuyucu da aynı söz dedi
);
CREATE INDEX hadith_readings_key ON hadith_readings(hadith_key);
CREATE TABLE hadith_flags (
    hadith_key TEXT NOT NULL,
    flag       TEXT NOT NULL                       -- `hadis_rivayet.QUEUES` anahtarları
);
CREATE INDEX hadith_flags_key ON hadith_flags(hadith_key);
CREATE TABLE hadith_verdicts (
    hadith_key TEXT NOT NULL,
    report_id  TEXT NOT NULL REFERENCES hadith_reports(id),
    verdict    TEXT NOT NULL,                      -- denied, weakened, other_saying
    text       TEXT NOT NULL                       -- rivayetin ardındaki ifade, kitabın kendi sözü
);

-- Sûre adları veriden çıkarılır ("Bakara Sûresi, 2:255"). `key` adın arama biçimi, `name` en sık yazılışı.
CREATE TABLE sura_names (
    key    TEXT PRIMARY KEY,
    number INTEGER NOT NULL,
    name   TEXT NOT NULL
);

-- Kur'ân katmanı (data/library/kuran/quran.json, Tanzil): atıf birimi âyettir. `text` Medine Mushafı hattı, harekeli
-- (kullanıcıya gösterilen); `text_simple` imlâî yazım, harekeli. Mealler mütercimleriyle ayrı tabloda.
-- Kaynağın âyet olarak işaretlemediği Kur'ân alıntıları (Hizbler, el-Mesnevî el-Arabî); Arapça parçanın
-- içinde Tanzil metniyle bulundu. `n` parçadaki sırası; `span_*` paragraf metnindeki konumu.
CREATE TABLE ayah_quotes (
    paragraph_id TEXT NOT NULL REFERENCES paragraphs(id),
    ord          INTEGER NOT NULL,
    n            INTEGER NOT NULL,
    sentence_id  TEXT REFERENCES sentences(id),
    span_start   INTEGER NOT NULL,
    span_end     INTEGER NOT NULL,
    sura         INTEGER NOT NULL,
    ayah_start   INTEGER NOT NULL,
    ayah_end     INTEGER NOT NULL,
    PRIMARY KEY (paragraph_id, ord, n)
);
CREATE INDEX ayah_quotes_ayah ON ayah_quotes(sura, ayah_start);

-- Âyet ilişkileri (Aşama 10, `ayah_links.py`): Risale'nin bir yerinin bir âyetle kurduğu bağ, kanıt cümlesiyle.
-- "Tefsir" diye anılmaz. `kind`: isaret, acilis, izah, dayanak, risale. `scope`: section (bölümün tamamı)
-- ya da sentence (yalnız kanıt cümlesi). `strength`: strong (bölüm kapsamlı ve izah) ya da weak.
CREATE TABLE ayah_links (
    sura        INTEGER NOT NULL,
    ayah_start  INTEGER NOT NULL,
    ayah_end    INTEGER NOT NULL,
    kind        TEXT NOT NULL,
    strength    TEXT NOT NULL,
    node_id     TEXT NOT NULL REFERENCES nodes(id),
    scope       TEXT NOT NULL,
    evidence_id TEXT NOT NULL REFERENCES sentences(id)
);
CREATE INDEX ayah_links_ayah ON ayah_links(sura, ayah_start);
CREATE INDEX ayah_links_node ON ayah_links(node_id);

CREATE TABLE quran_suras (
    number  INTEGER PRIMARY KEY,
    name    TEXT NOT NULL,
    name_ar TEXT NOT NULL,
    ayahs   INTEGER NOT NULL
);

CREATE TABLE quran_ayahs (
    sura        INTEGER NOT NULL REFERENCES quran_suras(number),
    ayah        INTEGER NOT NULL,
    text        TEXT NOT NULL,
    text_simple TEXT NOT NULL,
    PRIMARY KEY (sura, ayah)
);

CREATE TABLE quran_translators (
    id   TEXT PRIMARY KEY,
    ord  INTEGER NOT NULL,
    name TEXT NOT NULL
);

-- Bir meal art arda birkaç âyeti birlikte tercüme edebilir: `first_ayah`..`last_ayah` (tek âyette ikisi de `ayah`).
CREATE TABLE quran_translations (
    translator TEXT NOT NULL REFERENCES quran_translators(id),
    sura       INTEGER NOT NULL,
    ayah       INTEGER NOT NULL,
    text       TEXT NOT NULL,
    first_ayah INTEGER NOT NULL,
    last_ayah  INTEGER NOT NULL,
    PRIMARY KEY (sura, ayah, translator)
);

CREATE TABLE notes (
    work    TEXT NOT NULL REFERENCES works(slug),
    node_id TEXT NOT NULL,
    after   TEXT,
    text    TEXT NOT NULL
);

-- Kaynakta bulunamayan bloklar; metin uydurulmaz. `after` NULL ise düğümün başındadır.
-- `note`: eksiğin açıklaması (ör. başka bir baskıda olup bu baskıda olmayan makale).
-- Yeni kaynakta yeri değişen eski bölümler: eski kimlik yenisine çözülür (Rumuzat'ın nurpedia'ya geçişi).
CREATE TABLE node_aliases (
    old_id  TEXT PRIMARY KEY,
    new_id  TEXT NOT NULL REFERENCES nodes(id),
    work    TEXT NOT NULL REFERENCES works(slug),
    note    TEXT
);

-- Yeniden numaralanan cümlelerin eski kimlikleri (A6; `kimlik_esleme.py`): eski kimlik metnin aynı yerini kaplayan
-- yeni cümleye ya da aralığa (`new_first`..`new_last`) çözülür. Eşleme silinmez. Tablo A6'dan önceki veritabanlarında
-- yoktur (şema sürümü artmadı): kütüphane varsa kullanır.
CREATE TABLE sentence_aliases (
    old_id    TEXT PRIMARY KEY,
    new_first TEXT NOT NULL,
    new_last  TEXT NOT NULL,
    work      TEXT NOT NULL,
    note      TEXT
);

-- Tefsirin lemma katmanı (A6.3; `tefsir_lemma.py`, her kurulumda hesaplanır): birimin `first_id`..`last_id`
-- parçaları âyetin `ayah_start`:`word_start` .. `ayah_end`:`word_end` sözünü şerh eder (`text`); `genel` 1 ise
-- birimin ilk lemmasından önceki kısım (âyetin geneli). Kelime adresi Tanzil'in harekesiz metninin boşluklarından.
CREATE TABLE tefsir_lemmas (
    work        TEXT NOT NULL,
    node_id     TEXT NOT NULL,
    first_id    TEXT NOT NULL,
    last_id     TEXT NOT NULL,
    sura        INTEGER NOT NULL,
    ayah_start  INTEGER,
    word_start  INTEGER,
    ayah_end    INTEGER,
    word_end    INTEGER,
    text        TEXT,
    confidence  TEXT,
    method      TEXT,
    genel       INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX tefsir_lemmas_verse ON tefsir_lemmas (sura, ayah_start);
CREATE INDEX tefsir_lemmas_node ON tefsir_lemmas (node_id);

CREATE TABLE gaps (
    work           TEXT NOT NULL REFERENCES works(slug),
    node_id        TEXT NOT NULL,
    after          TEXT,
    missing_blocks INTEGER NOT NULL,
    note           TEXT
);

-- Lügat (A4, `lugat.py`): risaleoku.com'un Osmanlıca–Türkçe lügatı; nâşirindir, müellifin sözü değildir. Yalnız
-- Risale profillerinde; kaynağı ve sürümü `meta.lugat_source`. Şema sürümü artmadı: tablo yoksa araç yoktur.
CREATE TABLE lugat (
    id       INTEGER PRIMARY KEY,
    word     TEXT NOT NULL,          -- madde, lügatta yazıldığı gibi
    meaning  TEXT NOT NULL,
    variants TEXT,                   -- JSON: başka yazılışlar
    exact    INTEGER NOT NULL        -- 1: ek atılarak eşlenmez, yalnız kelimenin kendisi
);

-- Arama dizinleri: satır numarası `sentences.seq` / `nodes.seq`. Metin önceden normalleştirilir;
-- `remove_diacritics 0` ile FTS5 onu yalnızca kelimelere böler, harflere dokunmaz.
CREATE VIRTUAL TABLE sentences_fts USING fts5(words, tokenize = "unicode61 remove_diacritics 0");
CREATE VIRTUAL TABLE nodes_fts USING fts5(words, tokenize = "unicode61 remove_diacritics 0");
"""


class DatabaseError(RuntimeError):
    pass


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    """Salt okunur bağlantı; veritabanı yoksa ya da şeması eskiyse açıklayıcı hata verir."""
    if not path.exists():
        raise DatabaseError(f"{path} yok; önce `uv run python -m risale_mcp.build_db` çalıştırın.")
    conn = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    version = conn.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
    if version is None or int(version["value"]) != SCHEMA_VERSION:
        conn.close()
        raise DatabaseError(f"{path} eski şemada; `uv run python -m risale_mcp.build_db` ile yeniden kurun.")
    return conn
