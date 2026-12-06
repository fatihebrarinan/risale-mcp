"""Cümle ve başlık araması (FTS5, BM25 sıralaması).

Sorgu dili (kullanıcının ya da modelin yazdığı):
    haşir kıyamet          iki kelime de geçmeli
    "haşr-i cismanî"       tam ifade
    "hiç bir şey"          tam ifade; ayrı kelimelerin bitişik yazılışı da: "hiçbir şey", "hiçbirşey"… (B7)
    haşr*                  kelime başı: haşr, haşre, haşrin…
    الكتاب                 Arapça kelime önekli biçimleriyle de: والكتاب، بالكتاب، للكتاب، كتاب…
    haşir OR kıyamet       ikisinden biri
    haşir -kıyamet         kıyamet geçmeyenler
    NEAR(haşir mizan, 5)   en çok 5 kelime arayla

Kelimeler dizindeki biçime (`normalize.search_words`) çevrilir: şapka, çengel, Arapça hareke ve
kesme yok sayılır, ı = i. "hasir" yazmak "Haşr’i"yi de bulur. Bir kelime birden çok parçaya
bölünürse ("Risâle-i") tam ifade olarak aranır.

Yazım çeşitleri (B18, 2026-12-06): tırnaksız kelime öbür yazımlarıyla da aranabilir (`to_fts(variants=…)`);
hangisi `Library` karar verir: bugünkü yazım "iktisat" metnin "iktisad"ıyla (metnin yazımı en az 5 kat sıksa,
`Library.spelling_variants`), sonuçsuz aramada Arapça kelime ذ / د değişimiyle (`Library.arabic_variants`). Dizin
ve `NORMALIZATION` değişmez; sonuç `spelling_variant` taşır.

Sonuçlar `Hit` biçimindedir; ileride anlamsal arama da aynı biçimde sonuç verecek, puanlar
yalnızca kendi aramaları içinde karşılaştırılabilir (büyük = daha iyi).
"""

import re
import sqlite3
from dataclasses import dataclass

from risale_mcp.normalize import search_words

_TOKEN = re.compile(r'"[^"]*"?\*?|NEAR\(|[(),]|[^\s"(),]+')
DEFAULT_NEAR = 10


class QueryError(ValueError):
    pass


@dataclass(frozen=True)
class Hit:
    sentence_id: str
    work: str
    node_id: str
    ref: str
    incipit: str
    text: str
    score: float


@dataclass(frozen=True)
class NodeHit:
    node_id: str
    work: str
    ref: str
    title: str
    subtitle: str | None
    score: float


_ARABIC = re.compile(r"[\u0600-\u06FF]")


def has_arabic(text: str) -> bool:
    return bool(_ARABIC.search(text))
# Arapça kelimenin başına bitişen bağlaç ve harf-i cerler (و ف ب ل ك ve birleşimleri) ve harf-i tarif: dizinde
# "والكتاب" tek kelimedir; "الكتاب" ya da "كتاب" arayan onu da bulmalı (MVP M4). Sorgu tarafında açılır, dizin değişmez.
_PROCLITICS = ("", "و", "ف", "ب", "ل", "ك", "وب", "ول", "فب", "فل", "وك", "فك")


def arabic_forms(word: str) -> list[str]:
    """Arapça kelimenin önekli biçimleri: harf-i tarifli ve tarifsiz, bağlaç ve harf-i cerli ("لل…" dahil)."""
    core = word[2:] if word.startswith("ال") and len(word) > 3 else word
    forms = {p + core for p in _PROCLITICS} | {p + "ال" + core for p in _PROCLITICS}
    forms |= {"لل" + core, "ولل" + core, "فلل" + core}
    forms.discard("")
    return sorted(forms, key=lambda f: (f != word, len(f), f))


# Hadis metinlerinde "ابن" ile "بن" aynı yerde ikisi de yazılır ("المسيح بن مريم" / "ابن مريم"): hadis dizini ve
# sorgusu ikisini "بن"e indirir (2026-11-09; Risale'nin dizini değişmez). Yalnız yalın ve و/ف'li biçim: "لابن",
# "بابن" "لبن" (süt) gibi başka kelimelere düşmesin diye olduğu gibi kalır.
_IBN = re.compile(r"([وف]?)ابن")
_BIN_FORMS = ("بن", "وبن", "فبن", "لابن", "بابن", "كابن", "ولابن", "وبابن")


def hadith_word(word: str) -> str:
    """Hadis dizininin kelimesi: "ابن"/"وابن"/"فابن" -> "بن"/"وبن"/"فبن"."""
    m = _IBN.fullmatch(word)
    return m[1] + "بن" if m else word


JOIN_MAX = 4       # bitişik yazılış denenecek en uzun ifade (kelime): 2^(n-1) biçim


def joined_forms(raw: str) -> list[str]:
    """Tırnaklı ifadenin ayrı yazılmış kelimelerinin bitişik yazılışları (ilki ifadenin kendisi).
    Risale bileşikleri çoğunlukla bitişik yazar: "hiç bir" 20, "hiçbir" 1.625; "âhir zaman" 1, "Âhirzaman" 31 cümle
    (B7, 2026-11-21). Yalnız boşlukla ayrılmış tek kelimeler birleşir ("ehl-i iman" kendi biçimiyle kalır); Arapça
    ifade birleştirilmez. Var olmayan biçim yalnız sonuçsuz bir OR dalıdır."""
    chunks = [search_words(c) for c in raw.split()]
    chunks = [c for c in chunks if c]
    words = [w for c in chunks for w in c]
    if len(chunks) < 2 or len(words) > JOIN_MAX or _ARABIC.search(" ".join(words)):
        return [" ".join(words)]
    joinable = [len(chunks[k]) == 1 and len(chunks[k + 1]) == 1 for k in range(len(chunks) - 1)]
    forms = [chunks[0][:]]
    for k, can in enumerate(joinable):
        nxt = chunks[k + 1]
        forms = [f + nxt for f in forms] + ([f[:-1] + [f[-1] + nxt[0]] + nxt[1:] for f in forms] if can else [])
    return list(dict.fromkeys(" ".join(f) for f in forms))


def plain_words(query: str) -> list[str]:
    """Sorgunun tırnaksız, işleçsiz tek kelimeleri, dizinin biçiminde (yazım çeşitleri yalnız bunlara uygulanır)."""
    out = []
    near = False
    for token in _TOKEN.findall(query):
        if token == "NEAR(":
            near = True
        if near:                        # NEAR içinde biçimler açılmaz (`_term`)
            near = token != ")"
            continue
        if token in ("OR", "AND", "NOT", "(", ")", ",", "-") or token.startswith(('"', "-")):
            continue
        words = search_words(token.rstrip("*"))
        if len(words) == 1:
            out.append(words[0])
    return list(dict.fromkeys(out))


# B18 (2026-12-06): okuyucunun yazımıyla metnin yazımı ayrıldığında kelime öbür yazımlarıyla da aranır; hangi
# kelimenin hangi yazımla aranacağına `Library` karar verir (K13.1 "iktisat" -> "iktisad", K27.3 "هاذم" -> "هادم").
# `variants`: dizin biçimindeki kelime -> öbür yazımlar. Tırnaklı ifadede ve NEAR içinde uygulanmaz.
def _term(raw: str, prefix_all: bool = False, canon=None, near: bool = False,
          variants: dict[str, list[str]] | None = None) -> str | None:
    """Bir kelime ya da tırnaklı ifade -> FTS5 ifadesi; aranacak harf yoksa None. Tırnaksız tek Arapça kelime
    önekli biçimleriyle aranır; `prefix_all`: tırnaksız tek kelime kelime başı olarak aranır (Türkçe ek). `canon`:
    dizinin kelime biçimi (hadis dizini: `hadith_word`). `near`: NEAR(…) içinde FTS5 yalnız düz ifade kabul eder
    (OR grubu sözdizimi hatasıydı, Arapça kelimede de; 2026-11-21): biçimler açılmaz. `variants`: yukarıda."""
    prefix = raw.endswith("*")
    quoted = raw.startswith('"')
    words = search_words(raw.rstrip("*").strip('"'))
    if canon:
        words = [canon(w) for w in words]
    if not words:
        return None
    if near:
        return f'"{" ".join(words)}"' + ("*" if prefix else "")
    others = (variants or {}).get(words[0], []) if len(words) == 1 and not quoted else []
    if len(words) == 1 and not quoted and _ARABIC.search(words[0]):
        forms = _BIN_FORMS if canon and words[0] in _BIN_FORMS[:3] else arabic_forms(words[0])
        forms = list(dict.fromkeys([*forms, *(f for other in others for f in arabic_forms(other))]))
        return "(" + " OR ".join(f'"{f}"' + ("*" if prefix else "") for f in forms) + ")"
    if prefix_all and len(words) == 1 and not quoted:
        prefix = True
    if others:
        return "(" + " OR ".join(f'"{f}"' + ("*" if prefix else "") for f in [words[0], *others]) + ")"
    if quoted and not canon and len(words) > 1:
        forms = joined_forms(raw.rstrip("*").strip('"'))
        if len(forms) > 1:
            return "(" + " OR ".join(f'"{f}"' + ("*" if prefix else "") for f in forms) + ")"
    return f'"{" ".join(words)}"' + ("*" if prefix else "")


def _near(tokens: list[str], i: int, canon=None) -> tuple[str | None, int]:
    """`NEAR(` sonrasını okur: (ifade, kapanıştan sonraki konum)."""
    terms, distance = [], DEFAULT_NEAR
    while i < len(tokens) and tokens[i] != ")":
        token = tokens[i]
        if token == ",":
            if i + 1 >= len(tokens) or not tokens[i + 1].isdigit():
                raise QueryError("In NEAR(…, n) a number must follow the comma.")
            distance = int(tokens[i + 1])
            i += 2
            continue
        if term := _term(token, canon=canon, near=True):
            forms = joined_forms(token.rstrip("*").strip('"')) if token.startswith('"') and not canon else []
            star = "*" if token.endswith("*") else ""
            terms.append([f'"{f}"{star}' for f in forms] if len(forms) > 1 else [term])
        i += 1
    if i >= len(tokens):
        raise QueryError("NEAR( is not closed: write NEAR(word1 word2, 5).")
    if len(terms) < 2:
        return (terms[0][0] if terms else None), i + 1
    # bitişik yazılışlar: her birleşimi için ayrı NEAR, OR ile (FTS5 NEAR içinde OR kabul etmez); en çok 8
    combos = [[]]
    for alternatives in terms:
        combos = [c + [a] for c in combos for a in alternatives][:8]
    nears = [f"NEAR({' '.join(c)}, {distance})" for c in combos]
    return (nears[0] if len(nears) == 1 else "(" + " OR ".join(nears) + ")"), i + 1


def to_fts(query: str, prefix_all: bool = False, canon=None, variants: dict[str, list[str]] | None = None) -> str:
    """Sorgu dilini FTS5 MATCH ifadesine çevirir. Geçersiz ya da boş sorguda `QueryError`. `prefix_all`: dışlanmayan
    tırnaksız kelimeler kelime başı olarak aranır (sonuçsuz sorguda Türkçe ek için ikinci deneme). `canon`: dizinin
    kelime biçimi, `variants`: kelimenin öbür yazımları (`_term`); dışlanan kelimeye uygulanmaz."""
    tokens = _TOKEN.findall(query)
    clauses: list[list[str]] = [[]]
    excluded: list[str] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        i += 1
        if token == "OR":
            clauses.append([])
            continue
        if token in ("AND", "(", ")", ","):
            continue
        if token == "NEAR(":
            term, i = _near(tokens, i, canon)
        elif token == "NOT" or token == "-":
            if i < len(tokens) and (term := _term(tokens[i], canon=canon)):
                excluded.append(term)
            i += 1
            continue
        elif token.startswith("-") and len(token) > 1:
            if term := _term(token[1:], canon=canon):
                excluded.append(term)
            continue
        else:
            term = _term(token, prefix_all, canon, variants=variants)
        if term:
            clauses[-1].append(term)

    clauses = [c for c in clauses if c]
    if not clauses:
        raise QueryError("The query has no word to search for." if not excluded else
                         "The query only excludes words; add a word to search for.")
    expr = " OR ".join(f"({' AND '.join(c)})" for c in clauses)
    if excluded:
        expr = f"({expr})" + "".join(f" NOT {term}" for term in excluded)
    return expr


def _filters(work: str | None, group: str | None, collection: str | None = None,
             exclude: tuple[str, ...] = ()) -> tuple[str, list]:
    sql, params = "", []
    if work:
        # B16 Tur 21 (AM110): mecmuanın ana cilde eşlenmiş paragraflarının cümlesi ana ciltte durur (aynı cümle iki kez
        # çıkmasın diye); eser verilen arama onları da kapsar. "namaz" Asâ-yı Mûsâ'da 0 çıkıyor, Arapça ipucu veriyordu.
        sql += (" AND (s.work = ? OR s.paragraph_id IN (SELECT source_paragraph_id FROM paragraph_sources"
                " WHERE paragraph_id > ? AND paragraph_id < ?))")
        params += [work, work + "/", work + "0"]       # paragraf kimliği "<eser>/…": birincil anahtarda aralık
    if group:
        sql += " AND s.work IN (SELECT slug FROM works WHERE group_name = ?)"
        params.append(group)
    if collection:
        sql += " AND s.work IN (SELECT slug FROM works WHERE collection = ?)"
        params.append(collection)
    if exclude:                 # S14.8: aramada gizli eserler (`Library.search_excluded`)
        sql += f" AND s.work NOT IN ({','.join('?' * len(exclude))})"
        params += list(exclude)
    return sql, params


def search(conn: sqlite3.Connection, query: str, work: str | None = None, group: str | None = None,
           limit: int = 20, offset: int = 0, collection: str | None = None, prefix_all: bool = False,
           exclude: tuple[str, ...] = (), variants: dict[str, list[str]] | None = None) -> list[Hit]:
    """Cümle araması, en uygun önce."""
    where, params = _filters(work, group, collection, exclude)
    rows = conn.execute(
        "SELECT s.id, s.work, s.node_id, s.ref, s.incipit, s.text, -bm25(sentences_fts) AS score"
        " FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
        f" WHERE sentences_fts MATCH ?{where} ORDER BY bm25(sentences_fts) LIMIT ? OFFSET ?",
        [to_fts(query, prefix_all, variants=variants), *params, limit, offset])
    return [Hit(*row) for row in rows]


def count_by_work(conn: sqlite3.Connection, query: str, group: str | None = None,
                  collection: str | None = None, prefix_all: bool = False,
                  exclude: tuple[str, ...] = (), work: str | None = None,
                  variants: dict[str, list[str]] | None = None) -> dict[str, int]:
    """Sorguya uyan cümle sayısı, eser başına (katalog sırasıyla). `work` verilirse yalnız o eserin sayısı, mecmuada
    ana cilde eşlenmiş paragraflarının cümleleri de (`_filters`)."""
    where, params = _filters(work, group, collection, exclude)
    expr = to_fts(query, prefix_all, variants=variants)
    if work:
        n = conn.execute("SELECT count(*) FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
                         f" WHERE sentences_fts MATCH ?{where}", [expr, *params]).fetchone()[0]
        return {work: n} if n else {}
    rows = conn.execute(
        "SELECT s.work, count(*) FROM sentences_fts JOIN sentences s ON s.seq = sentences_fts.rowid"
        " JOIN works w ON w.slug = s.work"
        f" WHERE sentences_fts MATCH ?{where} GROUP BY s.work ORDER BY w.ord",
        [expr, *params])
    return dict(rows.fetchall())


def search_nodes(conn: sqlite3.Connection, query: str, work: str | None = None, limit: int = 20,
                 collection: str | None = None, prefix_all: bool = False,
                 exclude: tuple[str, ...] = (), variants: dict[str, list[str]] | None = None) -> list[NodeHit]:
    """Başlık araması (basılı başlık, alt başlık, içindekiler adı)."""
    where, params = (" AND n.work = ?", [work]) if work else ("", [])
    if collection:
        where += " AND n.work IN (SELECT slug FROM works WHERE collection = ?)"
        params.append(collection)
    if exclude:
        where += f" AND n.work NOT IN ({','.join('?' * len(exclude))})"
        params += list(exclude)
    rows = conn.execute(
        "SELECT n.id, n.work, n.ref, n.title, n.subtitle, -bm25(nodes_fts) AS score"
        " FROM nodes_fts JOIN nodes n ON n.seq = nodes_fts.rowid"
        f" WHERE nodes_fts MATCH ?{where} ORDER BY bm25(nodes_fts), n.seq LIMIT ?",
        [to_fts(query, prefix_all, variants=variants), *params, limit])
    return [NodeHit(*row) for row in rows]
