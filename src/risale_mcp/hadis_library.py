"""Hadis sunucusunun veritabanı katmanı (MVP M5): `hadis_db.py`'nin kurduğu `data/dist/hadis/hadis.db`.

Atıf birimi hadistir (`musned/14870`; numarasız kitapta bizim sıramız `sifa/s00007`). Kur'ân araçları ortak
`Library`'den gelir (aynı şema). Hüküm verilmez: dereceler yalnız kaynağın verdiği (Hadith API'de âlimin adıyla,
Kütüb-i Sitte için) ve başkasının katmanı (`layers`: Zehebî, Şuayb el-Arnaût, muhakkik) kimin olduğuyla.
"""

import difflib
import json
import random
import re
from pathlib import Path

import numpy as np

from risale_mcp import cite_dili, osmanlica
from risale_mcp import search as fts
from risale_mcp.catalog.permissions import book_source_label
from risale_mcp.hadis_kunye import parse as parse_citation
from risale_mcp.library import PAGE_CHARS, PLACE_TRIES, PLACE_WORDS, Library, LibraryError
from risale_mcp.normalize import search_words

from risale_mcp.hadis_kitaplar import CITED_BOOK  # noqa: E402  künye kitap kimliği -> kütüphanedeki kitap
# İngilizce künye (2026-11-22; dizin hakemleri ve yabancı kullanıcılar "Bukhari, Adhan: 148" yazar): künye ayrıştırıcı
# Risale'nin Türkçe künyeleri içindir ve onlara dokunulmaz; sunucu girdiyi ayrıştırmadan önce kitap adını Türkçe
# yazılışa çevirir, tanınmayan bölüm adını da harf iskeletiyle (`_skeleton`) kitabın bölüm adlarında arar.
ENGLISH_BOOKS = (
    (r"(?:sahih\s+)?(?:al-?\s*)?bukhari", "Buhari"),
    (r"(?:sunan\s+)?abu\s*dawu?d", "Ebu Davud"),
    (r"(?:jami\S*\s+|sunan\s+)?(?:a[lt]-?\s*)?tirmidhi", "Tirmizi"),
    (r"(?:sunan\s+)?(?:a[ln]-?\s*)?nasa'?i", "Nesai"),
    (r"(?:sunan\s+)?ibn\s*majah?", "Ibn Mace"),
    (r"(?:al-?\s*)?muwatt?a'?(?:\s+(?:of\s+)?malik)?|malik'?s\s+muwatt?a'?", "Muvatta"),
    (r"(?:al-?\s*)?mustadrak", "Mustedrek"),
    (r"kanz\s+al-?\s*'?ummal", "Kenzul Ummal"),
    (r"musnad(?:\s+(?:of\s+)?ahmad(?:\s+ibn\s+hanbal)?)?|ahmad(?:\s+ibn\s+hanbal)?,?\s+musnad", "Musned"),
)
_ENGLISH = [(re.compile(rf"\b(?:{pat})\b", re.I), tr) for pat, tr in ENGLISH_BOOKS]
_DIGRAPHS = (("dh", "z"), ("th", "s"), ("kh", "h"), ("gh", "g"), ("sh", "s"), ("ch", "c"), ("j", "c"), ("w", "v"),
             ("q", "k"), ("x", "ks"))


def _english(citation: str) -> str:
    for pattern, turkish in _ENGLISH:
        citation = pattern.sub(turkish, citation)
    return citation


def _skeleton(name: str) -> str:
    """Bölüm adının ünsüz iskeleti: İngilizce ("adhan", "wudu", "ghusl") ve Türkçe ("ezan", "vudu", "gusul") aynı."""
    from risale_mcp.hadis_kitaplar import normalize_name
    s = re.sub(r"^(?:kitab\w*\s+|book\s+of\s+(?:the\s+)?)?(?:a[lnrst]-|e[lnrst]\s+)?", "", normalize_name(name).strip())
    for a, b in _DIGRAPHS:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z]|[aeiouy]", "", s)
    return re.sub(r"(.)\1+", r"\1", s)


def _chapter_skeletons() -> dict[str, dict[str, int]]:
    """Kitap -> {iskelet: bölüm}; iki bölümün aynı iskelete düştüğü ad tanınmaz (belirsiz)."""
    from risale_mcp.hadis_kitaplar import SECTIONS
    out: dict[str, dict[str, int]] = {}
    for book, rows in SECTIONS.items():
        seen: dict[str, set[int]] = {}
        for pattern, number in rows:
            names = pattern.pattern.rsplit("(?:", 1)[1].rstrip(")")
            for alt in names.split("|"):
                plain = re.sub(r"\[(.)[^\]]*\]", r"\1", alt.replace("\\w*", "").replace("\\w", "")).replace("?", "").replace("+", "")
                if plain:
                    seen.setdefault(_skeleton(plain), set()).add(number)
        out[book] = {k: next(iter(v)) for k, v in seen.items() if k and len(v) == 1}
    return out


_SKELETONS: dict[str, dict[str, int]] | None = None


def english_section(book: str, chapter: str) -> int | None:
    global _SKELETONS
    if _SKELETONS is None:
        _SKELETONS = _chapter_skeletons()
    return _SKELETONS.get(book, {}).get(_skeleton(chapter))


NO_BOOK_NOTE = ("This book is not recognised or not in the library (list_books gives the books). Write the reference "
                "as e.g. 'Bukhari, Adhan: 148', 'Muslim, Iman: 20', 'Musnad 14870' or 'Mustadrak, 4:123'.")
# B19.2 (K25.1, K28.1): kitap sahibinin metinden sonraki sözü (`hadis_senet.collector_note`) matn'dan ayrı alanda
COMPILER = {"bukhari": "al-Bukhari", "muslim": "Muslim", "abudawud": "Abu Dawud", "tirmidhi": "al-Tirmidhi",
            "nasai": "al-Nasa'i", "ibnmajah": "Ibn Majah"}
COLLECTOR_NOTE = ("The compiler's own words after the report (a grading, a remark on its chain or wording, the other "
                  "narrations of the chapter): not the Prophet's words and not part of the matn.")


def collector(book: str, text: str, isnad: str | None = None) -> tuple[str, dict | None]:
    """(metin, collector_note): kitap sahibinin sözü ayrılır. `isnad` verilirse `text` baskının matn'ıdır, verilmezse
    birleşik (Risale sunucusunun harekeli) metin."""
    from risale_mcp.hadis_senet import collector_note, collector_note_text
    head, note = collector_note(book, text, isnad) if isnad else collector_note_text(book, text)
    if not note:
        return text, None
    by = COMPILER[book]
    if book == "muslim" and search_words(note[:20])[:3] == search_words("قال أبو إسحاق"):
        by = "Abu Ishaq Ibrahim b. Sufyan, the transmitter of Muslim's book"
    return head, {"by": by, "text": note, "note": COLLECTOR_NOTE}


# K7.1 (B18, 2026-12-06): not kütüphanenindir, kitabın değil; model onu Aclûnî'nin sözü sanıyordu.
CAUTION ={"kesfulhafa": "This library's note, not the book's: this book collects sayings current among people, many "
                          "weak or baseless: a match here means "
                          "the saying is discussed there, not that it is sound."}
# Dizgi şüphesi (C6, 2026-12-02; `docs/hadis-dizgi-suphesi.md`): metin değişmez, araç rivayetin yanında uyarır (âyetlerin
# `arabic_kinds.AYAH_SUSPECTS` düzeni). Karar okumayladır, başka baskıyla doğrulanmadı.
TEXT_SUSPECTS = {
    "kenz/25613": {
        "words": "والثلاثة ضعفاء غير أنهم متهمين بالوضع",
        "likely": "والثلاثة ضعفاء غير أنهم غير متهمين بالوضع",
        "note": ("Probable typesetting slip in this edition's note: a second غير seems dropped. As printed, the clause "
                 "is ungrammatical after أنّ (متهمين needs a governing غير) and the 'but' (غير أنّ) after 'weak' calls "
                 "for a softening ('but not accused of forgery'), not an aggravation. Not checked against another "
                 "edition or against al-Bayhaqi's Shu'ab: quote the text as printed and mention the doubt; do not say "
                 "the narrators are accused of forgery on the strength of this note alone."),
    },
}
MAX_UNITS = 20
PREVIEW = 300
_OPERATORS = re.compile(r'["*()]|(?:^|\s)-|\b(?:OR|AND|NOT|NEAR)\b')


def _plain_phrase(query: str) -> str | None:
    """İşleçsiz, tırnaksız, en az iki kelimelik sorgu: kelimeleri boşlukla birleşik ifade; değilse None."""
    if _OPERATORS.search(query):
        return None
    words = query.split()
    return " ".join(words) if len(words) >= 2 else None


MATCH_BEFORE, MATCH_AFTER = 60, 200     # `match`: eşleşmeden önce ve sonra gösterilen harf (yaklaşık)
MATCH_WINDOW = 12                       # kelimelerin birlikte sayıldığı pencere (kelime)


def _match_excerpt(text: str, query: str) -> str | None:
    """B16 Tur 24 (MA122): aramada eşleşen yer önizlemenin (`PREVIEW`) dışındaysa çevresi; içindeyse None.
    Muvatta'nın Tebük rivayetinde "يوشك يا معاذ" 300. harften sonraydı, sonuç yalnız namazların cem'ini gösteriyordu.
    Sorgunun olumlu kelimeleri (NOT/-'li olanlar sayılmaz) dizinin biçiminde, Arapça kelime önekli biçimleriyle
    (`arabic_forms`) aranır; en çok farklı kelimeyi bir pencerede toplayan ilk yer seçilir."""
    if len(text) <= PREVIEW:
        return None
    raw = re.sub(r"NEAR\(|,\s*\d+\s*\)|[()]", " ", query)
    terms: list[tuple[set[str], bool]] = []
    skip = False
    for tok in re.findall(r'"[^"]*"\*?|\S+', raw):
        if tok in ("OR", "AND"):
            continue
        if tok == "NOT":
            skip = True
            continue
        if skip or tok.startswith("-"):
            skip = False
            continue
        prefix = tok.endswith("*")
        for w in search_words(tok.rstrip("*").strip('"')):
            w = fts.hadith_word(w)
            terms.append((set(fts.arabic_forms(w)) | {w} if fts.has_arabic(w) else {w}, prefix))
    if not terms:
        return None
    spans = []
    for m in re.finditer(r"\S+", text):
        words = [fts.hadith_word(w) for w in search_words(m.group())]
        hit = {k for k, (forms, prefix) in enumerate(terms)
               if any(w in forms or (prefix and any(w.startswith(f) for f in forms)) for w in words)}
        spans.append((m.start(), hit))
    best, best_count = None, 0
    for i, (start, hit) in enumerate(spans):
        if not hit:
            continue
        count = len(set().union(*(h for _, h in spans[i:i + MATCH_WINDOW])))
        if count > best_count:
            best, best_count = start, count
    if best is None or best + MATCH_AFTER // 4 <= PREVIEW:
        return None
    start = text.rfind(" ", 0, max(best - MATCH_BEFORE, 0)) + 1 if best > MATCH_BEFORE else 0
    end = text.find(" ", best + MATCH_AFTER)
    end = len(text) if end < 0 else end
    return ("…" if start else "") + text[start:end].strip() + ("…" if end < len(text) else "")
UNIT_NOTE = ("A report is evidence, not a verdict: never rule on its soundness yourself. layers are other scholars' "
             "notes (by), not the book author's. Grades are given only as the source holds them. If you translate "
             "this report yourself, short or long, in one piece or part by part, begin your translation with "
             "\"Yapay zekâ tercümesi:\" (in Turkish; in English \"AI translation:\", otherwise the same label in the "
             "user's language). If you give the chain, "
             "give it as isnad holds it, with every route (ح) and its names in order; never shorten it into a chain "
             "it does not hold.")
PARALLELS_SHORT_NOTE = ("parallels: groups of reports that share this report's wording (found mechanically by words, not "
                        "a ruling that they are one hadith). get_parallels gives every report of a group.")
PARALLELS_NOTE = (
    "A group (kunye/N) gathers reports that share wording: each contains at least 60% of the core report's word sequences "
    "(shared: that share; core: the report the group is built on). It is found mechanically, by words, not read by a "
    "scholar: never say the reports are one hadith, the same narration or of equal standing because they are in a group, "
    "and never rule on any of them. A report whose wording differs much may be missing, so a group is not a complete list "
    "of a hadith's narrations; a report in no group may still have other narrations. book_link: the book itself sends "
    "this report to the one before it (\"بمثله\", \"نحوه\"). chain_not_separated: this edition does not separate the "
    "chain, the whole text was compared. shared_wording: where the shared words stand in this report. Read a report with "
    "get_hadith before quoting it.")
PAGE_NOTE = ("The citation's volume:page belongs to the edition the citing author used; this library's edition may "
             "differ, so these are the reports printed on that page of this edition, not necessarily the cited one.")
GROUPS_CUT_NOTE = ("Too many groups to list every member in one result: groups without members are listed by id, "
                   "wording and size only; get_parallels with a group id (kunye/N) gives its members.")


def _json_size_probe(payload: object) -> str:
    """Araç sonucunun sıkıştırılmış JSON'u (server._json ile aynı biçim), boy ölçmek için."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _fit_groups(out: dict) -> None:
    """B16 Tur 26: bir rivayetin bütün künyeleri üyeleriyle 40 bini aşabiliyordu (ibnmajah/1892). Sonuç `PAGE_CHARS`'ı
    aşarsa sondaki künyelerin üyeleri atılır (künye kimliği, lafzı, rivayet ve kitap sayısı kalır) ve not düşülür."""
    groups = out.get("groups") or []
    for g in reversed(groups):
        if len(_json_size_probe(out)) <= PAGE_CHARS:
            return
        g.pop("members", None)
        out["groups_note"] = GROUPS_CUT_NOTE


class HadisLibrary(Library):
    """Hadis kitapları üzerine okuma araçları; Kur'ân için `Library`'nin araçları aynen."""

    def books(self) -> dict:
        rows = self.conn.execute("SELECT key, title, author, units, source FROM lib_books ORDER BY ord").fetchall()
        return {"books": [{"id": r["key"], "title": r["title"], "author": r["author"], "reports": r["units"],
                           "edition": _edition(json.loads(r["source"]))} for r in rows],
                "note": "Ids of reports are the edition's numbers (musned/14870) or, in books without numbers, this "
                        "library's sequence (sifa/s00007)."}

    def tree(self, node: str, depth: int = 2) -> dict:
        row = self._lib_node(node)
        return self._tree(row, depth)

    def _tree(self, row, depth: int) -> dict:
        out = {"id": row["id"], "title": row["title"], "level": row["level"], "reports": row["units"]}
        children = self.conn.execute("SELECT * FROM lib_nodes WHERE parent_id = ? ORDER BY seq", (row["id"],)).fetchall()
        if children and depth > 0:
            out["children"] = [self._tree(c, depth - 1) for c in children]
        elif children:
            out["subsections"] = len(children)
        return out

    def chapter(self, node: str, cursor: int = 0, limit: int = MAX_UNITS) -> dict:
        """Bâbın rivayetleri, `limit`'er. B16 Tur 26: uzun rivayetli bâbda (Feyzü'l-Kadîr) 20 rivayet 90 bin karakteri
        buluyordu; sayfa `PAGE_CHARS`'ı aşacaksa daha az rivayetle biter (en az bir), `next_cursor` oradan sürer."""
        row = self._lib_node(node)
        units = self.conn.execute("SELECT * FROM lib_units WHERE node_id = ? ORDER BY seq LIMIT ? OFFSET ?",
                                  (row["id"], limit + 1, max(cursor, 0))).fetchall()
        out = {"id": row["id"], "title": row["title"], "book": row["book"], "reports": []}
        used = len(_json_size_probe(out)) + 40                    # next_cursor ve ayraçlar için pay
        for u in units[:limit]:
            rec = self._unit(u, full=True)
            n = len(_json_size_probe(rec)) + 1
            if out["reports"] and used + n > PAGE_CHARS:
                break
            out["reports"].append(rec)
            used += n
        shown = len(out["reports"])
        if len(units) > shown:
            out["next_cursor"] = cursor + shown
        if not units:
            out["subsections"] = [{"id": c["id"], "title": c["title"], "reports": c["units"]} for c in
                                  self.conn.execute("SELECT * FROM lib_nodes WHERE parent_id = ? ORDER BY seq",
                                                    (row["id"],)).fetchall()]
        return out

    def report(self, unit_id: str) -> dict:
        row = self.conn.execute("SELECT * FROM lib_units WHERE id = ?", (unit_id,)).fetchone()
        if row is None:
            raise LibraryError(f"No report with id {unit_id!r}; use list_books, read_chapter or search_hadith.")
        out = self._unit(row, full=True)
        # B16 Tur 26 (RH132): rivayetin kitabı ve bâbı; yoktu, model bâbı bulmak için beş çağrı yapıyordu
        if chapter := self._chapter_path(row["node_id"]):
            out["chapter"] = chapter
        places = self.conn.execute("SELECT sentence, display, method, relation FROM lib_risale WHERE unit_id = ?",
                                   (unit_id,)).fetchall()
        # B16 Tur 16 (K15.4, DR79): Osmanlıca ciltler Türkçe metnin tekrarıdır (Risale'nin find_hadith'i gibi,
        # Tur 10); yer sayılmaz, yalnız kaç kez tekrarlandığı söylenir. Bağ verisi değişmez.
        # Yalnız Osmanlıca cümleden bağlı rivayette (15 rivayet, okumayla: tirmidhi/2670) yerler kalır: tekrar
        # ettiği Türkçe bağ yoktur, "tekrar" demek yanlış olurdu.
        places, ottoman, only_ottoman = osmanlica.split(places, key=lambda p: p["sentence"])
        if places:
            out["in_risale"] = [{"id": p["sentence"], "cite_as": p["display"], "method": p["method"],
                                 "relation": p["relation"]} for p in places]
            out["in_risale_note"] = ("Places in the Risale-i Nur linked to this report (id and citation only; the text "
                                     "is on the Risale-i Nur server). method: corpus = the words occur in the report, "
                                     "cited_chapter = a short part in the cited chapter, reading = two blind readers.")
            if any(p["relation"] == "mentioned" for p in places):
                out["in_risale_note"] += (" relation mentioned: the saying is only quoted inside this entry's "
                                          "commentary, next to a source reference; this entry is not a report of it.")
        if only_ottoman:
            out["in_risale_note"] += (" These places are only in the Ottoman-script volumes: the same passage in the "
                                      "Turkish volumes is not linked to this report.")
        if ottoman:
            out["ottoman_repeats"] = ottoman
            out["in_risale_note"] = (out.get("in_risale_note", "") + " ottoman_repeats: the same sentences again in "
                                     "the Ottoman-script volumes; they are not further places in the works.").strip()
        if self._has_kunye():
            if fams := self._families(unit_id):
                out["parallels"] = fams
                out["parallels_note"] = PARALLELS_SHORT_NOTE
            if fb := self.conn.execute("SELECT text FROM lib_fil_bab WHERE unit_id = ?", (unit_id,)).fetchone():
                out["in_the_chapter"] = {"by": "al-Tirmidhi", "text": fb["text"],
                                         "note": "al-Tirmidhi's own words: other Companions who narrate on this "
                                                 "chapter's subject. Not matched to reports here."}
        out["note"] = UNIT_NOTE
        return out

    # ------------------------------------------------------------ sohbetin Kaynaklar paneli (E7.6)

    def read_on(self, ident: str, direction: str = "") -> dict:
        """Panelin hadis metni (S13.19.3 biçimi): ilk görünümde rivayet (senet ve metin ayrı paragraf), `direction`
        (after, before) ile aynı bâbın sonraki ya da önceki rivayeti, kendi künyesiyle başlıkta. Bâb sınırında durur."""
        if direction not in ("", "after", "before"):
            raise LibraryError("direction is after, before or empty.")
        uid = ident.split("#", 1)[0].strip()
        row = self._panel_row("u.id = ?", (uid,))
        if row is None:
            raise LibraryError(f"No report with id {uid!r}.")
        if not direction:
            return {"section_ref": _cite(row), "sentences": self._panel_parts(row, target=True),
                    "more_before": self._neighbour(row, "before") is not None,
                    "more_after": self._neighbour(row, "after") is not None}
        nxt = self._neighbour(row, direction)
        if nxt is None:
            raise LibraryError("No other report in this chapter in that direction.")
        out = {"sentences": self._panel_parts(nxt, target=False, heading=True),
               f"more_{direction}": self._neighbour(nxt, direction) is not None}
        if direction == "before":
            out["anchor_heading"] = [_cite(row)]
        return out

    def random_place(self, skip=(), rng=random) -> dict:
        """S38 (`rastgele.py`): rastgele bir rivayet, önce kitap sonra rivayet çekilerek: {id, ref, source_name, text}.
        Senet ve metin ayrı duruyorsa ayrı satırlarda."""
        books = [b for b in self.conn.execute("SELECT key, source FROM lib_books WHERE units > 0") if b["key"] not in set(skip)]
        for _ in range(PLACE_TRIES if books else 0):
            book = rng.choice(books)
            low, high = self.conn.execute("SELECT MIN(seq), MAX(seq) FROM lib_units WHERE book = ?", (book["key"],)).fetchone()
            row = self._panel_row("u.book = ? AND u.seq >= ? ORDER BY u.seq LIMIT 1", (book["key"], rng.randint(low, high)))
            text = "\n".join(p["text"].strip() for p in self._panel_parts(row, target=True) if p["text"].strip())
            if len(text.split()) >= PLACE_WORDS[0]:
                return {"id": row["id"], "ref": _cite(row), "source_name": book_source_label(json.loads(book["source"])),
                        "text": text}
        raise LibraryError("No place was found.")

    def _panel_row(self, where: str, args: tuple):
        return self.conn.execute(
            "SELECT u.*, b.title AS book_title, b.author FROM lib_units u JOIN lib_books b ON b.key = u.book"
            f" WHERE {where}", args).fetchone()

    def _neighbour(self, row, direction: str):
        op, order = (">", "ASC") if direction == "after" else ("<", "DESC")
        return self._panel_row(f"u.book = ? AND u.node_id = ? AND u.seq {op} ? ORDER BY u.seq {order} LIMIT 1",
                               (row["book"], row["node_id"], row["seq"]))

    @staticmethod
    def _panel_parts(row, target: bool, heading: bool = False) -> list[dict]:
        if row["isnad"] and row["matn"]:
            matn, note = collector(row["book"], row["matn"], row["isnad"])
            parts = [{"id": row["id"] + "#isnad", "p": row["id"] + "#isnad", "text": row["isnad"], "target": False},
                     {"id": row["id"], "p": row["id"], "text": matn, "target": target}]
            if note:
                parts.append({"id": row["id"] + "#note", "p": row["id"] + "#note", "text": note["text"],
                              "target": False})
        else:
            parts = [{"id": row["id"], "p": row["id"], "text": row["text"], "target": target}]
        if heading:
            parts[0]["heading"] = [_cite(row)]
        return parts

    # ------------------------------------------------------------ künyeler (E7)

    def _chapter_path(self, node_id: str) -> list[dict]:
        """Rivayetin düğümünden kitabın köküne kadar başlıklar, üstten alta (kitap > bâb); kök düğümdeyse boş."""
        path = []
        while node_id and (node := self.conn.execute("SELECT id, parent_id, level, title FROM lib_nodes WHERE id = ?",
                                                     (node_id,)).fetchone()) and node["level"] != "book":
            path.append({"id": node["id"], "title": node["title"]})
            node_id = node["parent_id"]
        return path[::-1]

    def _has_kunye(self) -> bool:
        if not hasattr(self, "_kunye_tables"):
            self._kunye_tables = self.conn.execute(
                "SELECT 1 FROM sqlite_master WHERE name = 'lib_kunye'").fetchone() is not None
        return self._kunye_tables

    def _families(self, unit_id: str, others: int = 10) -> list[dict]:
        """Rivayetin girdiği künyeler, her birinde en çok `others` öbür rivayet (kitap sırasıyla)."""
        out = []
        for k in self.conn.execute("SELECT k.* FROM lib_kunye_members m JOIN lib_kunye k ON k.id = m.kunye_id"
                                   " WHERE m.unit_id = ? ORDER BY k.size DESC", (unit_id,)):
            rows = self.conn.execute(
                "SELECT m.unit_id, m.score, m.how, m.method FROM lib_kunye_members m WHERE m.kunye_id = ?"
                " AND m.unit_id != ? ORDER BY m.ord LIMIT ?", (k["id"], unit_id, others)).fetchall()
            out.append({"id": k["id"], "wording": k["title"] + "…", "reports": k["size"], "books": k["books"],
                        "others": [self._member_brief(r) for r in rows],
                        **({"more": k["size"] - 1 - len(rows)} if k["size"] - 1 > len(rows) else {})})
        return out

    def _member_brief(self, r) -> dict:
        out = {"id": r["unit_id"]}
        if r["method"] == "kitap":
            out["book_link"] = True
        elif r["score"] is not None:
            out["shared"] = r["score"]
        if r["how"] == "yok":
            out["chain_not_separated"] = True
        return out

    def resolve_kunye(self, kunye_id: str) -> tuple[str | None, str | None]:
        """Kimlik -> (yaşayan künye, not). Birleşen künye takma addır; dağılan künyenin son üyeleri nottadır."""
        if self.conn.execute("SELECT 1 FROM lib_kunye WHERE id = ?", (kunye_id,)).fetchone():
            return kunye_id, None
        row = self.conn.execute("SELECT * FROM lib_kunye_alias WHERE id = ?", (kunye_id,)).fetchone()
        if row is None:
            return None, None
        if row["kind"] == "alias":
            return row["target"], f"{kunye_id} was merged into {row['target']} when the parallels were rebuilt."
        if row["kind"] == "retired":
            return None, (f"{kunye_id} no longer exists (its reports no longer share enough wording); its last reports: "
                          + ", ".join(json.loads(row["members"])[:20]))
        return None, None

    def parallels(self, ident: str) -> dict:
        """Bir künye (kunye/12) ya da bir rivayetin künyeleri, bütün üyeleriyle."""
        if not self._has_kunye():
            raise LibraryError("Parallels are not built in this database.")
        ident = ident.strip()
        if ident.startswith("kunye/"):
            kid, note = self.resolve_kunye(ident)
            if kid is None:
                raise LibraryError(note or f"No parallels group {ident!r}; get_hadith gives a report's groups.")
            out = {"groups": [self._family_full(kid)]}
            if note:
                out["id_note"] = note
        else:
            if self.conn.execute("SELECT 1 FROM lib_units WHERE id = ?", (ident,)).fetchone() is None:
                raise LibraryError(f"No report with id {ident!r}; use the ids the tools return.")
            ids = [r[0] for r in self.conn.execute("SELECT kunye_id FROM lib_kunye_members WHERE unit_id = ?", (ident,))]
            out = {"report": ident, "groups": [self._family_full(k) for k in ids]}
            if not ids:
                out["groups_note"] = ("This report is in no group: no other report in these books shares enough of its "
                                      "wording. That is not evidence that it has no other narrations.")
        out["note"] = PARALLELS_NOTE
        _fit_groups(out)
        return out

    def _family_full(self, kid: str) -> dict:
        k = self.conn.execute("SELECT * FROM lib_kunye WHERE id = ?", (kid,)).fetchone()
        members = []
        for r in self.conn.execute(
                "SELECT m.*, u.id AS id, u.number, u.printed, b.title AS book_title, b.author, b.source, u.book"
                " FROM lib_kunye_members m"
                " JOIN lib_units u ON u.id = m.unit_id JOIN lib_books b ON b.key = u.book"
                " WHERE m.kunye_id = ? ORDER BY m.ord", (kid,)):
            rec = {"id": r["unit_id"], "cite_as": _cite(r)}
            if r["unit_id"] == k["core"]:
                rec["core"] = True
            rec.update({key: v for key, v in self._member_brief(r).items() if key != "id"})
            if r["method"] == "kitap":
                rec["refers_to"] = r["refers_to"]
            if r["excerpt"]:
                rec["shared_wording"] = r["excerpt"]
            if r["book"] in CAUTION:
                rec["book_note"] = CAUTION[r["book"]]
            members.append(rec)
        return {"id": kid, "wording": k["title"] + "…", "reports": k["size"], "books": k["books"], "members": members}

    def search_reports(self, query: str | None = None, book: str | None = None, limit: int = 20, offset: int = 0,
                       narrator: str | None = None) -> dict:
        """Metinde (`query`) ve senette (`narrator`) kelime araması; ikisi birlikte verilirse ikisi de tutmalı.
        "ابن" ile "بن" aynı sayılır (`search.hadith_word`). Senedi ayrılmamış baskıda râvi bütün metinde aranır."""
        query, narrator = (query or "").strip(), (narrator or "").strip()
        if not query and not narrator:
            raise LibraryError("Give Arabic words of the report (query), a narrator's name (narrator), or both.")
        try:
            text_expr = fts.to_fts(query, canon=fts.hadith_word) if query else None
            chain_expr = fts.to_fts(narrator, canon=fts.hadith_word) if narrator else None
        except fts.QueryError as error:
            raise LibraryError(str(error)) from None
        table = "lib_fts" if text_expr else "lib_isnad_fts"
        where, params = f" WHERE {table} MATCH ?", [text_expr or chain_expr]
        if text_expr and chain_expr:
            where += " AND u.seq IN (SELECT rowid FROM lib_isnad_fts WHERE lib_isnad_fts MATCH ?)"
            params.append(chain_expr)
        if book:
            where += " AND u.book = ?"
            params.append(self._book(book))
        base = f"FROM {table} JOIN lib_units u ON u.seq = {table}.rowid{where}"
        total = self.conn.execute(f"SELECT count(*) {base}", params).fetchone()[0]
        # Yalnız râviyle aramada BM25 kısa kayıtları (Kenz) öne çıkarıyordu (`muslim/2937` 72'de 20.): kitap sırası
        # (Kütüb-i Sitte ve Muvatta önce), kitap içinde okuma sırası.
        order = f"bm25({table})" if text_expr else "(SELECT ord FROM lib_books WHERE key = u.book), u.seq"
        order_params = []
        # B16 Tur 23 (DA117): tırnaksız birkaç kelimede BM25 kelimeleri dağınık geçen şerh kayıtlarını (Feyzü'l-Kadîr)
        # öne alıyordu; "الدعاء هو العبادة" Müstedrek'in kaydı (Hâkim'in "صحيح الإسناد" dediği) 33. sıradaydı. Kelimeler
        # yazıldığı sırayla bitişik geçen kayıtlar önce, sonra BM25.
        if text_expr and (phrase := _plain_phrase(query)):
            order = f"(u.seq IN (SELECT rowid FROM lib_fts WHERE lib_fts MATCH ?)) DESC, {order}"
            order_params.append(fts.to_fts(f'"{phrase}"', canon=fts.hadith_word))
        rows = self.conn.execute(f"SELECT u.* {base} ORDER BY {order} LIMIT ? OFFSET ?",
                                 [*params, *order_params, min(max(limit, 1), 50), max(offset, 0)]).fetchall()
        note = ("Matches the report's text (the matn where the edition separates it)" if text_expr else
                "Matches the narrator in the chain (in books whose edition does not separate the chain, anywhere in "
                "the report)")
        if text_expr and chain_expr:
            note += " and the narrator in the chain (anywhere in the report where the chain is not separated)"
        note += ". Read a report with get_hadith before relying on it."
        if not total and text_expr:
            note += (" No match: a report is often worded differently from how it is remembered (كذلك / على ذلك); "
                     "search fewer, more distinctive words, add narrator, or use semantic_search.")
        results = []
        for r in rows:
            unit = self._unit(r, full=False)
            if text_expr and (excerpt := _match_excerpt(r["text"], query)):
                unit["match"] = excerpt
            results.append(unit)
        if any("match" in u for u in results):
            note += (" match: the words around the query in a report whose text above stops before them.")
        return {"total": total, "results": results, "note": note}

    def count_places(self, query: str, limit: int = 300) -> dict:
        """A5.1: kelimelerin geçtiği rivayetler tek sorguda (sohbetin konu taraması; yalnız iç erişim): toplam, kitap
        başına sayı (kitap sırasıyla) ve rivayetler kitap sırasıyla, kitap içinde okuma sırasıyla, `limit`'e kadar.
        Arama `search_reports`'unkiyle aynıdır (metinde, ابن = بن)."""
        try:
            expr = fts.to_fts((query or "").strip(), canon=fts.hadith_word)
        except fts.QueryError as error:
            raise LibraryError(str(error)) from None
        base = "FROM lib_fts JOIN lib_units u ON u.seq = lib_fts.rowid JOIN lib_books b ON b.key = u.book " \
               "WHERE lib_fts MATCH ?"
        by_book = dict(self.conn.execute(f"SELECT u.book, count(*) {base} GROUP BY u.book ORDER BY min(b.ord)",
                                         (expr,)).fetchall())
        rows = self.conn.execute(
            f"SELECT u.id, u.book, u.number, b.title AS book_title, b.author, b.source, u.printed {base}"
            " ORDER BY b.ord, u.seq LIMIT ?", (expr, min(max(int(limit), 1), 300))).fetchall()
        places = [{"id": r["id"], "book": r["book"], "cite_as": _cite(r)} for r in rows]
        titles = dict(self.conn.execute("SELECT key, title FROM lib_books WHERE key IN (%s)" % ",".join("?" * len(by_book)),
                                        list(by_book)).fetchall()) if by_book else {}
        return {"total": sum(by_book.values()), "by_book": by_book, "book_titles": titles,
                "places_total": sum(by_book.values()), "places": places}

    def semantic(self, query: str, book: str | None = None, limit: int = 10, offset: int = 0) -> dict:
        """Anlamca en yakın hadisler (`hadis_vectors.py`: hadis başına, yalnız metin)."""
        from risale_mcp import semantic
        from risale_mcp.embeddings import SEARCH_MODEL, EmbeddingError
        from risale_mcp.hadis_vectors import store
        if not query.strip():
            raise LibraryError("Give a question or a concept to search for.")
        if book:
            self._book(book)
        if not hasattr(self, "_vectors"):
            self._vectors = store(lookup=False)
        vectors = self._vectors
        if not vectors.keys:
            raise LibraryError("Semantic search is not available on this server yet (no vectors); use search_hadith.")
        try:
            q = semantic._query_vector(SEARCH_MODEL, query.strip())
        except EmbeddingError as error:
            raise LibraryError(f"Semantic search failed ({error}); use search_hadith with Arabic words.") from None
        scores = vectors.scores(q)
        order = np.argsort(-scores)
        out, skipped = [], 0
        for i in order:
            unit_id = vectors.keys[i].split("|", 1)[0]
            if book and not unit_id.startswith(book + "/"):
                continue
            if skipped < offset:
                skipped += 1
                continue
            row = self.conn.execute("SELECT * FROM lib_units WHERE id = ?", (unit_id,)).fetchone()
            if row is None:
                continue
            out.append({**self._unit(row, full=False), "similarity": round(float(scores[i]), 3)})
            if len(out) >= min(max(limit, 1), 30):
                break
        return {"results": out, "unindexed": max(0, self.conn.execute("SELECT count(*) FROM lib_units").fetchone()[0]
                                                    - len(vectors.keys)),
                "note": "Nearest reports by meaning (the text of each report, not its chain). Candidates: read with "
                        "get_hadith before relying on one."}

    def by_citation(self, citation: str, limit: int = 20) -> dict:
        """Künyeden ("Buharî, Ezân: 148", "Müsned 14870", "Müstedrek, 4:123") kütüphanedeki yer."""
        from risale_mcp.hadis_kutub import Index, load_index_books as load
        parsed = parse_citation(_english(citation)).citations
        out = []
        for c in parsed:
            key = CITED_BOOK.get(c.book or "")
            if key is None:
                out.append({"citation": c.raw, "found": False, "note": NO_BOOK_NOTE})
                continue
            for loc in c.locators or []:
                found, note = [], None
                if loc.kind == "chapter" and key in ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik"):
                    if loc.section is None:
                        loc.section = english_section(key, loc.chapter or "")
                    if loc.section is None:
                        out.append({"citation": c.raw, "book": key, "found": False, "reports": [],
                                    "note": f"The chapter (kitab) name '{loc.chapter}' was not recognised in this book. "
                                            "Give the book's chapter name, e.g. 'Bukhari, Adhan: 148' or 'Buharî, Ezân: "
                                            "148', or browse with get_outline."})
                        continue
                    index = self._kutub_index(Index, load)
                    found = [self.conn.execute("SELECT * FROM lib_units WHERE id = ?", (h["id"],)).fetchone()
                             for h in _region(index, key, loc.section, loc.number)]
                    note = "The reports in the cited chapter's region (book, chapter number ± a small window)."
                elif loc.kind in ("no", "number", "bare") and (loc.number or "").isdigit():
                    found = self.conn.execute("SELECT * FROM lib_units WHERE book = ? AND number = ? ORDER BY seq",
                                              (key, int(loc.number))).fetchall()
                elif loc.kind in ("volume", "page") and loc.page and str(loc.page).isdigit():
                    found = [r for r in self.conn.execute("SELECT * FROM lib_units WHERE book = ? ORDER BY seq", (key,))
                             if (p := json.loads(r["printed"] or "null")) and p.get("page") == int(loc.page)
                             and (loc.volume is None or p.get("volume") in (None, loc.volume))]
                    note = PAGE_NOTE
                    if loc.volume is not None and any(json.loads(r["printed"]).get("volume") is None for r in found):
                        note += (" This edition's source gives pages without volumes: the reports listed are on that "
                                 "page number in any volume.")
                out.append({"citation": c.raw, "book": key, "found": bool(found), **({"note": note} if note else {}),
                            "reports": [self._unit(r, full=False) for r in found[:limit] if r is not None]})
        if not out:
            raise LibraryError("No book recognised in the citation; give it as e.g. 'Buharî, Ezân: 148' or 'Müsned 14870'.")
        return {"citations": out}

    def cite_reports(self, sources: list[dict], first: int = 1, legacy: bool = False, language: str | None = None) -> dict:
        """Kaynakça satırları ve alıntı denetimi (2026-11-09; Risale'nin `cite`'ı gibi): her alıntı o rivayetin
        metninde aranır. Hareke, "ابن"/"بن" ve baskının dipnot işaretleri yok sayılır, "…" atlanan yerdir. Söz yalnız
        başkasının katmanındaysa (Zehebî, Şuayb el-Arnaût) ya da başka rivayetteyse problem o yeri söyler."""
        lines, issues, out, seen = [], [], [], {}
        lang = cite_dili.language(language)              # K12.1
        n = first - 1
        for source in sources:
            source = {"id": source} if isinstance(source, str) else source
            unit_id, quote = (source.get("id") or "").strip(), (source.get("quote") or "").strip()
            again = seen.get(unit_id)              # B16 Tur 2: aynı rivayet ilk numarasını alır, satırı bir kez
            if again is None:
                n += 1
            if unit_id.startswith("kunye/") and self._has_kunye():      # E7: künye kimliği, aynı numaralamayla
                record = self._cite_kunye(again or n, unit_id, quote, lang)
                if record.get("status") == "problem":
                    issues.append(record)
                elif again is None:
                    seen[unit_id] = n
                    lines.append(f"[{n}] {record['cite_as']}")
                else:
                    record.update(same_as=again, note=SAME_SOURCE_NOTE.format(n=again))
                out.append(record)
                continue
            row = self.conn.execute("SELECT u.*, b.title AS book_title, b.author, b.source FROM lib_units u"
                                    " JOIN lib_books b ON b.key = u.book WHERE u.id = ?", (unit_id,)).fetchone()
            record = {"n": again or n, "id": unit_id}
            if row is None:
                record.update(status="problem", problem="Unknown report id; use the ids the tools return.")
                issues.append(record)
                out.append(record)
                continue
            record["cite_as"] = _cite(row, lang)
            if label := book_source_label(json.loads(row["source"] or "{}")):    # B11: kaynak gösterilir
                record["source_name"] = label
            if again is None:
                seen[unit_id] = n
                lines.append(f"[{n}] {record['cite_as']}" + (f" ({label})" if label else ""))
            else:
                record.update(same_as=again, note=SAME_SOURCE_NOTE.format(n=again))
            if quote and (parts := _quote_parts(quote)) and not all(p in _quote_key(row["text"]) for p in parts):
                layers = [layer for layer in json.loads(row["layers"] or "[]")
                          if all(p in _quote_key(layer.get("text") or "") for p in parts)]
                if layers:
                    problem = (f"The quoted words are {layers[0].get('by') or 'another scholar'}'s note on this report, "
                               "not the report: say whose they are, or quote the report itself.")
                else:
                    problem = ("The quoted words are not in this report; quote them exactly as get_hadith returns them "
                               "(no words from memory)")
                    if where := self._quote_elsewhere(parts, unit_id):
                        problem += ". They occur in: " + ", ".join(where)
                    problem += "."
                record.update(status="problem", problem=problem)
                issues.append(record)
            else:
                record["status"] = "ok"
            out.append(record)
        result = {"problems": len(issues), **({"heading": cite_dili.heading(lang)} if language else {}), "sources": out, "bibliography": "\n".join(lines), "note": CITE_NOTE}
        if legacy:
            result["note"] += LEGACY_NOTE
        elif unquoted := [r["id"] for r, src in zip(out, sources) if r.get("status") == "ok"
                          and not (isinstance(src, dict) and src.get("quote"))]:
            result["note"] += (" Sent without a quotation: " + ", ".join(unquoted) + ". If the answer shows any words "
                               "of these reports, call cite again with them (sources: [{id, quote}]).")
        return result

    def _cite_kunye(self, n: int, ident: str, quote: str, lang: str = "tr") -> dict:
        """Künyenin kaynakça satırı; alıntı künyenin rivayetlerinden birinde aranır."""
        kid, id_note = self.resolve_kunye(ident)
        record = {"n": n, "id": ident}
        if kid is None:
            record.update(status="problem", problem=id_note or "Unknown group id; use the ids get_hadith or "
                                                                "get_parallels return.")
            return record
        k = self.conn.execute("SELECT * FROM lib_kunye WHERE id = ?", (kid,)).fetchone()
        record["cite_as"] = cite_dili.kunye(kid, k['title'], k['size'], k['books'], lang)
        if id_note:
            record["id_note"] = id_note
        if quote and (parts := _quote_parts(quote)):
            texts = [r[0] for r in self.conn.execute("SELECT u.text FROM lib_kunye_members m JOIN lib_units u"
                                                     " ON u.id = m.unit_id WHERE m.kunye_id = ?", (kid,))]
            if not any(all(p in _quote_key(t) for p in parts) for t in texts):
                record.update(status="problem", problem="The quoted words are in no report of this group; quote a "
                                                        "report itself with its own id.")
                return record
        record["status"] = "ok"
        return record

    def _quote_elsewhere(self, parts: list[str], skip: str, limit: int = 3) -> list[str]:
        """Alıntının en uzun parçasının geçtiği başka rivayetler (metin dizininde tam ifade)."""
        longest = max(parts, key=len)
        if len(longest.split()) < 3:
            return []
        rows = self.conn.execute("SELECT u.id, u.text FROM lib_fts JOIN lib_units u ON u.seq = lib_fts.rowid"
                                 " WHERE lib_fts MATCH ? LIMIT 20", (f'"{longest}"',)).fetchall()
        return [r["id"] for r in rows if r["id"] != skip and all(p in _quote_key(r["text"]) for p in parts)][:limit]

    # ------------------------------------------------------------ yardımcılar

    def _book(self, book: str) -> str:
        """`book` süzgecinin kitabı. B16 Tur 25 (IM130): yanlış kimlik ("ibnmace") sessizce 0 sonuç veriyordu; model
        kitapta rivayet yok sanabilir. Bilinmeyen kitap yakın kimliği ve listeyi söyleyen hata alır."""
        keys = [r[0] for r in self.conn.execute("SELECT key FROM lib_books ORDER BY ord")]
        if book in keys:
            return book
        close = difflib.get_close_matches(book, keys, n=1, cutoff=0.6)
        hint = f"did you mean {close[0]!r}? " if close else ""
        raise LibraryError(f"No book {book!r}; {hint}the book ids are: {', '.join(keys)}.")

    def _lib_node(self, node: str):
        row = self.conn.execute("SELECT * FROM lib_nodes WHERE id = ?", (node,)).fetchone()
        if row is None:
            raise LibraryError(f"No book or chapter {node!r}; list_books gives the ids.")
        return row

    def _kutub_index(self, Index, load):
        if not hasattr(self, "_index"):
            self._index = Index(load())
        return self._index

    def _unit(self, row, full: bool) -> dict:
        text = row["text"] if full else (row["text"][:PREVIEW] + ("…" if len(row["text"]) > PREVIEW else ""))
        out = {"id": row["id"], "book": row["book"], "number": row["number"], "text": text}
        if full and row["isnad"] and row["matn"]:
            out["isnad"], (out["matn"], note) = row["isnad"], collector(row["book"], row["matn"], row["isnad"])
            if note:
                out["collector_note"] = note
        if row["printed"]:
            out["printed"] = json.loads(row["printed"])
        if full and row["layers"]:
            out["layers"] = json.loads(row["layers"])
        if row["book"] in CAUTION:
            out["book_note"] = CAUTION[row["book"]]
        if suspect := TEXT_SUSPECTS.get(row["id"]):
            out["typo_suspect"] = suspect
        out["cite_as"] = _cite(self.conn.execute("SELECT u.*, b.title AS book_title, b.author, b.source FROM lib_units u"
                                                 " JOIN lib_books b ON b.key = u.book WHERE u.id = ?", (row["id"],)).fetchone())
        return out


def _region(index, book: str, section: int | None, numbers: str | None) -> list[dict]:
    """Künyenin bölgesi. Baskı künyenin kitabını birden çok kitaba bölmüşse (JK'da Buhârî'nin Ezân'ı üç kitap, bâb
    numarası her birinde yeniden başlar) bâblar kitap sırasıyla kesintisiz numaralanır: künyedeki numara (Ezân: 148)
    o kesintisiz sayıdır. Tek kitapta `Index.cited` aynen."""
    from risale_mcp.hadis_kutub import BAB_WINDOW, numbers_of
    kitabs = sorted(index.kitabs.get((book, section), ()), key=lambda k: int(k.rsplit("k", 1)[1]) if k.rsplit("k", 1)[1].isdigit() else 0)
    if len(kitabs) < 2 or book not in BAB_WINDOW or not (wanted := numbers_of(numbers)):
        return index.cited(book, section, numbers)
    out, offset = [], 0
    for kitab in kitabs:
        top = 0
        for h in index.in_kitab.get(kitab, ()):
            bab = index.place[h["id"]][1]
            if bab is None:
                continue
            top = max(top, bab)
            if any(abs(offset + bab - n) <= BAB_WINDOW[book] for n in wanted):
                out.append(h)
        offset += top
    return out


def _edition(source: dict) -> str | None:
    ed = source.get("edition") or {}
    parts = [ed.get(k) for k in ("editor", "publisher", "edition") if ed.get(k)]
    return ", ".join(parts) or None


# citations.SAME_SOURCE_NOTE ile aynı (hadis sunucusu Risale'nin modüllerini yüklemesin)
SAME_SOURCE_NOTE = "Same source as [{n}]: give this quotation the number [{n}] too; the Kaynaklar list has it once."
CITE_NOTE = ("Finish the answer with a Kaynaklar list made of these bibliography lines, copied unchanged and in this "
             "order. End every quotation, and every claim drawn from a report, with that report's number, e.g. [1]: a "
             "grade or a note belongs to the report it comes from. List only reports you use in the answer. Quote "
             "only words checked here, exactly as get_hadith returned them (no vowel marks you add): a quotation added "
             "after this call needs cite again. If a source has a problem, fix it and call cite again. "
             + "If the answer also has sources from another connector's cite, do not renumber: call this cite again "
             "with first set to the number after the last one used, so the answer keeps one Kaynaklar list.")
# K16.1 (B18, 2026-12-06): son cümle `citations.CITE_NOTE`'unkiyle aynı; model ikinci bağdaştırıcının numaralarını
# ya çakıştırıyor ya kendi başına değiştiriyordu (NS84, MF85, KZ113, MT114)


# Eski biçim (`ids`): ChatGPT araç tanımlarını bağdaştırıcı eklendiğinde önbelleğe alıyor, yenilenmedikçe yeni şemayı ve
# talimatı görmüyor (2026-11-09 kaydı); sonuçtaki not her istemciye ulaşır.
LEGACY_NOTE = (" These ids came in the older form, so no quotation was checked. This connector has been updated "
               "(cite now takes sources: [{id, quote}] and checks each quotation). If your tool list has no sources "
               "parameter, check every quotation against get_hadith yourself, and tell the user once that refreshing "
               "the connector in their settings brings the current version.")


def _quote_key(text: str) -> str:
    """Alıntı karşılaştırmasının biçimi: aramanın kelimeleri, "ابن" -> "بن", baskının dipnot işaretleri yok."""
    from risale_mcp.citations import _NOTE_MARK
    return " ".join(fts.hadith_word(w) for w in search_words(_NOTE_MARK.sub(" ", text)))


def _quote_parts(quote: str) -> list[str]:
    text = quote.strip().strip('"“”«»').strip()
    return [k for part in re.split(r"…|\.\.\.", text) if (k := _quote_key(part))]


def _cite(row, lang: str = "tr") -> str:
    number = (f"no. {row['number']}" if row["number"] is not None
              else cite_dili.hadith_number(row['id'].split('/', 1)[1], lang))
    printed = json.loads(row["printed"] or "null")
    page = (f", {printed['volume']}/{printed['page']}" if printed and printed.get("volume")
            else cite_dili.hadith_page(printed['page'], lang) if printed else "")   # kaynak yalnız [ص: n] veriyor
    title, author = cite_dili.hadith_book(row["id"].split("/", 1)[0], lang) or (row["book_title"], row["author"])
    return f"{title} ({author}), {number}{page}"      # S13.20: İngilizcede kitabın ve yazarın İngilizce adı
