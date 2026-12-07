"""Hadis sunucusunun veritabanı (MVP M5, `hadis` profili): kitaplar, bâb ağacı, hadisler, Kur'ân, Risale'den bağlar.

    uv run python -m risale_mcp.hadis_db          # data/dist/hadis/hadis.db (≈1 dk)

Şema (kullanıcı onayladı, 2026-11-06): atıf birimi hadistir. Kimlik `musned/14870` (baskının numarası) ya da
numarasız kitapta bizim sıramız `sifa/s00007`; kitap, bâb ve sahâbî müsnedi ağacı adrestir. Başkasının katmanı
(Zehebî, Şuayb el-Arnaût, muhakkik) `layers`'ta, kimin olduğu yazılı; birimin metnine girmez.

Kaynaklar: `data/library/hadis/kutub/*.json` (Kütüb-i Sitte ve Muvatta: `hadis_kutub.py`; MVP kitapları:
`hadis_openiti.py`). Kur'ân tabloları genel profilin veritabanından kopyalanır (Kur'ân her sunucudadır); şema ortak
şemadır (`db.SCHEMA`), Risale tabloları boş kalır. Risale'den bağlar (`data/links/hadis/`; corpus, cited_chapter,
reading; model okumaları değil) Risale'nin metnini değil kimliğini ve atfını (`display`) taşır.

Bağın hedefi (`links_hadis.target`): Hadith API kimliği `hadis-derlem:tirmidhi:2670` kitabın API numarasıyla
(`api`) birime, kütüphane kimliği `hadis-derlem:musned:7422` / `…:sifa:s00007` doğrudan birime çözülür.
"""

import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from risale_mcp import manifest
from risale_mcp.db import NORMALIZATION, SCHEMA, SCHEMA_VERSION
from risale_mcp.normalize import search_words
from risale_mcp.search import hadith_word
from risale_mcp.paths import DIST_DIR, KUNYE_PATH, LIBRARY_DIR, LINKS_DIR, PUBLIC_DB_PATH

KUTUB_DIR = LIBRARY_DIR / "hadis" / "kutub"
HADIS_DB = DIST_DIR / "hadis" / "hadis.db"
# Kitapların sırası: Kütüb-i Sitte ve Muvatta, sonra müellifin vefatına göre (hicrî)
ORDER = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik", "musned", "darimi", "semail", "mucem-sagir",
         "mustedrek", "delail", "sifa", "ihsan", "mecma", "kenz", "feyz", "kesfulhafa")
AUTHORS = {"bukhari": "Muhammed b. İsmâil el-Buhârî", "muslim": "Müslim b. Haccâc", "abudawud": "Ebû Dâvûd es-Sicistânî",
           "tirmidhi": "Ebû Îsâ et-Tirmizî", "nasai": "Ahmed b. Şuayb en-Nesâî", "ibnmajah": "İbn Mâce",
           "malik": "Mâlik b. Enes"}

HADIS_SCHEMA = """
CREATE TABLE lib_books (
    key     TEXT PRIMARY KEY,
    ord     INTEGER NOT NULL,
    title   TEXT NOT NULL,
    author  TEXT,
    source  TEXT NOT NULL,                       -- JSON: depo, commit, yol, lisans, baskı, not
    units   INTEGER NOT NULL
);
CREATE TABLE lib_nodes (
    seq       INTEGER PRIMARY KEY,
    id        TEXT NOT NULL UNIQUE,
    book      TEXT NOT NULL,
    parent_id TEXT,
    level     TEXT NOT NULL,                     -- book | kitab | bab
    number    INTEGER,
    title     TEXT NOT NULL,
    units     INTEGER NOT NULL DEFAULT 0          -- doğrudan altındaki birim
);
CREATE TABLE lib_units (
    seq      INTEGER PRIMARY KEY,                -- okuma sırası (bu veritabanında)
    id       TEXT NOT NULL UNIQUE,               -- musned/14870, sifa/s00007
    book     TEXT NOT NULL,
    node_id  TEXT NOT NULL,
    number   INTEGER,                            -- baskının numarası (numarasız kitapta NULL)
    api      INTEGER,                            -- Hadith API numarası (Kütüb-i Sitte)
    text     TEXT NOT NULL,
    isnad    TEXT,
    matn     TEXT,
    printed  TEXT,                               -- JSON {volume?, page}
    layers   TEXT                                -- JSON [{by, text}]: başkasının katmanı
);
CREATE INDEX lib_units_node ON lib_units(node_id);
CREATE INDEX lib_units_api ON lib_units(book, api);
CREATE VIRTUAL TABLE lib_fts USING fts5(words, tokenize = "unicode61 remove_diacritics 0");
-- râvi araması: baskı senedi ayırdıysa senet, ayırmadıysa bütün metin (senet orada metnin içindedir)
CREATE VIRTUAL TABLE lib_isnad_fts USING fts5(words, tokenize = "unicode61 remove_diacritics 0");
CREATE TABLE lib_risale (                     -- Risale'den bağlar: Risale'nin metni değil, kimliği ve atfı
    unit_id   TEXT NOT NULL,
    sentence  TEXT NOT NULL,
    display   TEXT,
    method    TEXT NOT NULL,
    relation  TEXT,
    strength  TEXT
);
CREATE INDEX lib_risale_unit ON lib_risale(unit_id);
-- Rivayet künyeleri (E7, `rivayet_kunye.py`): lafzı ortak rivayetler, mekanik; "aynı hadis" hükmü değildir.
CREATE TABLE lib_kunye (
    id      TEXT PRIMARY KEY,                    -- kunye/12 (kalıcı: books/kunye_kayit.json.gz)
    core    TEXT NOT NULL,                       -- çekirdek rivayet: üyeler onun lafzını taşır
    size    INTEGER NOT NULL,
    books   INTEGER NOT NULL,
    title   TEXT NOT NULL                        -- çekirdeğin ortak lafzının başı
);
CREATE TABLE lib_kunye_members (
    kunye_id  TEXT NOT NULL,
    unit_id   TEXT NOT NULL,
    ord       INTEGER NOT NULL,                  -- kitap sırası
    score     REAL,                              -- çekirdeğin dizilerinden üyede bulunan pay (kitap bağında NULL)
    how       TEXT NOT NULL,                     -- senedin ayrımı: kaynak, isaret, kural, yok (`hadis_senet.py`)
    method    TEXT NOT NULL,                     -- lafiz | kitap ("بمثله / نحوه": kitabın kendi bağı)
    refers_to TEXT,                              -- kitap bağında gönderilen rivayet
    excerpt   TEXT                               -- üyenin metninde ortak lafzın yeri
);
CREATE INDEX lib_kunye_members_unit ON lib_kunye_members(unit_id);
CREATE INDEX lib_kunye_members_kunye ON lib_kunye_members(kunye_id);
CREATE TABLE lib_kunye_alias (                -- birleşen (alias), bölünen (split_from), dağılan (retired) künye
    id      TEXT PRIMARY KEY,
    kind    TEXT NOT NULL,
    target  TEXT,                                -- alias: yaşayan künye; split_from: ayrıldığı künye
    members TEXT                                 -- retired: son üyeleri (JSON)
);
CREATE TABLE lib_fil_bab (                    -- Tirmizî'nin "وفي الباب عن …" sözü (onun sözü; eşlenmez)
    unit_id TEXT PRIMARY KEY,
    text    TEXT NOT NULL
);
"""

COPIED = ("quran_suras", "quran_ayahs", "quran_translators", "quran_translations", "sura_names")


def _words(text: str) -> str:
    """Dizinin kelimeleri: aramanın biçimi, "ابن" -> "بن" (`search.hadith_word`)."""
    return " ".join(hadith_word(w) for w in search_words(text))


def _books() -> list[dict]:
    out = []
    for key in ORDER:
        path = KUTUB_DIR / f"{key}.json"
        if path.exists():
            out.append(json.loads(path.read_text(encoding="utf-8")))
    return out


def build(out: Path = HADIS_DB, source_db: Path = PUBLIC_DB_PATH, manifest_check: bool = True,
          accept_id_changes: bool = False) -> Counter:
    counts: Counter = Counter()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    conn = sqlite3.connect(tmp)
    conn.executescript("PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF; PRAGMA temp_store = MEMORY;"
                       " PRAGMA cache_size = -200000;")             # geçici dosya: yarıda kalırsa silinir
    conn.executescript(SCHEMA)
    conn.executescript(HADIS_SCHEMA)
    conn.execute("ATTACH DATABASE ? AS src", (str(source_db),))
    for table in COPIED:
        conn.execute(f"INSERT INTO {table} SELECT * FROM src.{table}")
        counts[table] = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    conn.commit()
    conn.execute("DETACH DATABASE src")
    api_index: dict[tuple[str, int], str] = {}
    for ord_, book in enumerate(_books()):
        key = book["book"]
        source = dict(book.get("source") or {})
        author = source.get("author") or AUTHORS.get(key)
        node_units: Counter = Counter()
        for h in book["hadiths"]:
            node_units[h["node_id"]] += 1
        # Kütüb-i Sitte ve Muvatta'nın ağacında kitabın kendi düğümü yok: kök eklenir, en üst düğümler ona bağlanır
        # (`get_outline("bukhari")` kitap kimliğiyle çalışsın).
        rooted = any(n["id"] == key for n in book["outline"])
        if not rooted:
            conn.execute("INSERT INTO lib_nodes (id, book, parent_id, level, number, title, units) VALUES (?, ?, NULL, 'book', NULL, ?, 0)",
                         (key, key, book["title"]))
        for n in book["outline"]:
            parent = n.get("parent_id") or (None if rooted else key)
            conn.execute("INSERT INTO lib_nodes (id, book, parent_id, level, number, title, units) VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (n["id"], key, parent, n.get("level") or "bab", n.get("number"), n["title"],
                          node_units.get(n["id"], 0)))
        for h in book["hadiths"]:
            if not (h.get("text") or "").strip():
                continue
            cur = conn.execute(
                "INSERT INTO lib_units (id, book, node_id, number, api, text, isnad, matn, printed, layers)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (h["id"], key, h["node_id"], h.get("number"), h.get("api"), h["text"], h.get("isnad"), h.get("matn"),
                 json.dumps(h["printed"]) if h.get("printed") else None,
                 json.dumps(h["layers"], ensure_ascii=False) if h.get("layers") else None))
            conn.execute("INSERT INTO lib_fts (rowid, words) VALUES (?, ?)", (cur.lastrowid, _words(h.get("matn") or h["text"])))
            separated = bool(h.get("isnad") and h.get("matn"))
            conn.execute("INSERT INTO lib_isnad_fts (rowid, words) VALUES (?, ?)",
                         (cur.lastrowid, _words(h["isnad"] if separated else h["text"])))
            if h.get("api") is not None:
                api_index[(key, int(h["api"]))] = h["id"]
            counts["units"] += 1
        conn.execute("INSERT INTO lib_books VALUES (?, ?, ?, ?, ?, ?)",
                     (key, ord_, book["title"], author, json.dumps(source, ensure_ascii=False), len(book["hadiths"])))
        counts["books"] += 1
    seen: set[tuple[str, str]] = set()     # aynı yer iki yoldan (Hadith API numarası, kütüphane kimliği) gelebilir
    by_text = TextResolver(conn)
    for name in ("corpus", "cited_chapter", "reading", "mentioned"):
        path = LINKS_DIR / "hadis" / f"{name}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if "meta" in rec:
                continue
            unit = resolve_target(rec["target"], api_index)
            if unit is None and (unit := by_text(rec["target"])):
                counts["risale_by_text"] += 1
            if unit is None:
                counts["risale_unresolved"] += 1
                continue
            if (unit, rec["source"]) in seen:
                counts["risale_duplicate"] += 1
                continue
            seen.add((unit, rec["source"]))
            conn.execute("INSERT INTO lib_risale VALUES (?, ?, ?, ?, ?, ?)",
                         (unit, rec["source"], rec.get("display"), rec["method"], rec.get("relation"), rec.get("strength")))
            counts["risale_links"] += 1
    counts.update(load_kunye(conn))
    conn.executemany("INSERT INTO meta VALUES (?, ?)", [
        ("schema_version", str(SCHEMA_VERSION)), ("normalization", NORMALIZATION),
        ("built_at", datetime.now(timezone.utc).isoformat(timespec="seconds")), ("profile", "hadis")])
    conn.commit()
    if manifest_check:                  # H1: hadis kimlikleri de kabul edilmiş manifestoyla karşılaştırılır
        try:
            changes = manifest.check_build(conn, "hadis", accept_id_changes)
        except manifest.IdChangesError:
            conn.close()
            tmp.unlink(missing_ok=True)
            raise
        counts["id_changes"] = 0 if changes.empty else 1
        conn.commit()
    conn.close()
    tmp.replace(out)
    return counts


def load_kunye(conn: sqlite3.Connection, path: Path = KUNYE_PATH) -> Counter:
    """Künyeler (`rivayet_kunye.py` çıktısı): yalnız veritabanında bulunan rivayetler; dosya yoksa tablolar boş."""
    counts: Counter = Counter()
    if not path.exists():
        return counts
    data = json.loads(path.read_text(encoding="utf-8"))
    units = {r[0]: r[1] for r in conn.execute("SELECT id, seq FROM lib_units")}
    for k in data["kunye"]:
        members = [m for m in k["members"] if m["id"] in units]
        if len(members) < 2 or k["core"] not in units:
            counts["kunye_skipped"] += 1
            continue
        core = next(m for m in members if m["id"] == k["core"])
        title = " ".join((core.get("excerpt") or "").split()[:10])
        conn.execute("INSERT INTO lib_kunye VALUES (?, ?, ?, ?, ?)",
                     (k["id"], k["core"], len(members), len({m["id"].split("/")[0] for m in members}), title))
        conn.executemany("INSERT INTO lib_kunye_members VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         [(k["id"], m["id"], units[m["id"]], m.get("score"), m["how"], m["method"], m.get("refers_to"),
                           m.get("excerpt")) for m in members])
        counts["kunye"] += 1
        counts["kunye_members"] += len(members)
    for kind in ("aliases", "split_from"):
        for old, new in (data.get(kind) or {}).items():
            conn.execute("INSERT OR REPLACE INTO lib_kunye_alias VALUES (?, ?, ?, NULL)",
                         (old, "alias" if kind == "aliases" else "split_from", new))
    for old, members in (data.get("retired") or {}).items():
        conn.execute("INSERT OR REPLACE INTO lib_kunye_alias VALUES (?, 'retired', NULL, ?)", (old, json.dumps(members)))
    for uid, text in (data.get("fil_bab") or {}).items():
        if uid in units:
            conn.execute("INSERT INTO lib_fil_bab VALUES (?, ?)", (uid, text))
            counts["fil_bab"] += 1
    return counts


# K27.2 (B19, kullanıcının kararı 2026-12-07): Hadith API numarasının kütüphanede `api` karşılığı yoksa (API bir
# hadisi ikiye bölmüş ya da baskı birleştirmiş) metin eşleştirilir: API metninin kelimeleriyle aynı kitabın
# birimleri; en iyi aday en az `TEXT_MATCH_MIN` benzer (Jaccard) ve ikinciden en az `TEXT_MATCH_MARGIN` öndeyse
# bağ o birime gider. Tek ve açık aday yoksa bağ yok (sayısı `risale_unresolved`).
TEXT_MATCH_MIN = 0.7
TEXT_MATCH_MARGIN = 0.25


class TextResolver:
    def __init__(self, conn: sqlite3.Connection, raw: Path | None = None) -> None:
        from risale_mcp.hadis import RAW_DIR
        self.conn, self.raw = conn, raw or RAW_DIR / "hadith_api"
        self.units: dict[str, list[tuple[str, set[str]]]] = {}
        self.api: dict[str, dict[str, str]] = {}
        self.cache: dict[str, str | None] = {}

    def __call__(self, target: str) -> str | None:
        if target not in self.cache:
            self.cache[target] = self._resolve(target)
        return self.cache[target]

    def _resolve(self, target: str) -> str | None:
        from risale_mcp.hadis import words
        book, _, number = target.removeprefix("hadis-derlem:").partition(":")
        if not target.startswith("hadis-derlem:") or book not in AUTHORS:
            return None
        if book not in self.api:
            path = self.raw / f"ara-{book}.json"
            self.api[book] = ({str(h["hadithnumber"]): h["text"] for h in json.loads(path.read_text("utf-8"))["hadiths"]}
                              if path.exists() else {})
            self.units[book] = [(i, set(words(t))) for i, t in
                                self.conn.execute("SELECT id, text FROM lib_units WHERE book = ?", (book,))]
        if not (text := self.api[book].get(number)):
            return None
        a = set(words(text))
        scored = sorted(((len(a & b) / len(a | b), i) for i, b in self.units[book] if a | b), reverse=True)[:2]
        if not scored or scored[0][0] < TEXT_MATCH_MIN:
            return None
        if len(scored) > 1 and scored[0][0] - scored[1][0] < TEXT_MATCH_MARGIN:
            return None
        return scored[0][1]


def resolve_target(target: str, api_index: dict[tuple[str, int], str]) -> str | None:
    """Bağın hedefinden birim kimliği: Hadith API numarası kitabın `api` alanıyla, kütüphane kimliği doğrudan.
    B16 Tur 27 (NS140): kütüphanenin kendi kimliğiyle okunan bağ `hadis:nasai/1824` diye yazılır
    (`links_hadis.target`); bu biçim çözülmüyordu, altı bağ hadis sunucusunda yoktu (nasai/1824'te in_risale boştu)."""
    if target.startswith("hadis:"):
        unit = target.removeprefix("hadis:")
        book = unit.partition("/")[0]
        return unit if "/" in unit and (KUTUB_DIR / f"{book}.json").exists() else None
    if not target.startswith("hadis-derlem:"):
        return None
    book, _, number = target.removeprefix("hadis-derlem:").partition(":")
    if number.isdigit() and (book, int(number)) in api_index:
        return api_index[(book, int(number))]
    if (KUTUB_DIR / f"{book}.json").exists() and book not in AUTHORS:
        return f"{book}/{number}"
    return None


def main() -> None:
    counts = build(accept_id_changes="--accept-id-changes" in sys.argv)
    print(dict(counts), HADIS_DB, f"{HADIS_DB.stat().st_size // 1_000_000} MB", file=sys.stdout)


if __name__ == "__main__":
    main()
