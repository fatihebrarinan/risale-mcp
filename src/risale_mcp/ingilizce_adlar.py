"""S13.20: Risale'nin bölüm adlarının İngilizcesi, yayımlanmış tercümeden (kullanıcının kararı, 2026-12-13).

İngilizce cevabın kaynakçası ve Kaynaklar paneli bölüm yolunu İngilizce verir ("The Words › The Thirty-Third Word ›
Eleventh Window"). Ad uydurulmaz: Şükran Vahide'nin tercümesinden (Sözler Neşriyat; risaleoku.com'un "Other
Languages" rafı, izin `docs/izinler.md`, mütercim ve yayınevi anılır) alınır. Karşılığı bulunmayan başlık Türkçe kalır.

    uv run python -m risale_mcp.ingilizce_adlar [eser…]     # -> books/ingilizce_adlar.json, rapor data/interim/ingilizce_adlar/

Eşleme (eser başına, Türkçe başlık ağacı ile İngilizce cildin başlık satırları, ikisi de kitap sırasıyla):
1. `numara`: numaralı başlıklar sıralı hizalanır (Needleman–Wunsch). Eşleşme için numara aynı, İngilizce başlık da
   Türkçe türün `TYPES` tablosundaki karşılıklarından biriyle başlamalı (Mertebe: degree, level…). Tablo anlamca
   denetlenmiş karşılıklardır; ilk denemede tür şartı olmadan hizalama rastlantıyla kayıyordu (Âyetü'l-Kübrâ'nın
   Mertebe'leri, İngilizcede başlığı olmadığı için, Yedinci Şuâ'nın mukaddimesindeki "First Matter"lara gidiyordu).
2. `metin`: konu adlı başlıkta bölümün ilk üç paragrafında geçen, iki kitapta da birer kez bulunan Arapça ibare ya da
   özel ad; o satırdan en çok 8 satır önceki, kalıp olmayan, başka bölüme verilmemiş başlık. Sıra bozulmaz.
3. `sira`: iki eşleşme arasında iki tarafta da tek (numarasız) başlık kaldıysa o ikisi.
4. `kural`: tercümede karşılığı bulunmayan, adı yalnız "sıra sayısı + tür" olan başlık ("Birinci Makam") tercümenin
   o tür için en az iki kez kullandığı sözle kurulur ("First Station"); "Birincisi" -> "First". Tercümesi olmayan
   eserlerde (Mesnevî, Barla Lâhikası…) yalnız bu kural.
5. `mecmua`: ana cilde işaret eden mecmua bölümü (`sources`, tek düğüm) ana cildin adını alır (kural hariç).
Rapor (`data/interim/ingilizce_adlar/<eser>.md`) her eşlemeyi yöntemi ve İngilizce cildin satırıyla gösterir.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from risale_mcp import paths

RAW = paths.DATA_DIR / "raw" / "risaleoku_app"
OUT = Path(__file__).parent / "books" / "ingilizce_adlar.json"
REPORT = paths.DATA_DIR / "interim" / "ingilizce_adlar"

# eser -> (İngilizce cilt, cildin adı); kaynakçanın kökü de bu addır
BOOKS = {
    "sozler": ("en_sozler", "The Words"),
    "mektubat": ("en_mektubat", "The Letters"),
    "lemalar": ("en_lemalar", "The Flashes"),
    "sualar": ("en_sualar", "The Rays"),
    "isaratul-icaz": ("en_isarat", "Signs of Miraculousness"),
    "hutbe-i-samiye": ("en_hutbe", "The Damascus Sermon"),
    "asa-yi-musa": ("en_asamusa", "The Staff of Moses"),
    "emirdag-lahikasi": ("en_emirdag", "Emirdağ Letters"),
    "muhakemat": ("en_muhakemat", "Rational Arguments"),
}
# risaleoku'nun "en_tarihce"si ("Bediuzzaman Said Nursi") Tarihçe-i Hayat'ın tercümesi değil, Şükran Vahide'nin kendi
# yazdığı biyografidir: eşlenmez. "Emirdağ Letters" Emirdağ Lâhikası'ndan seçmedir: seçilmeyen mektuplar Türkçe kalır.
TRANSLATOR = "Şükran Vahide"
PUBLISHER = "Sözler Neşriyat"

# Türkçe tür -> İngilizce başlığın sıra sayısından sonra gelebilecek sözler (küçük harf). Numaralı eşleme yalnız
# bunlarla; kural yalnız tercümede en az iki kez geçmiş olanla.
TYPES: dict[str, tuple[str, ...]] = {
    "Nükte": ("point", "subtle point", "matter"), "Nokta": ("point",), "Mes'ele": ("matter", "question", "point", "issue"),
    "İşaret": ("indication", "sign", "allusion", "point"), "Sual": ("question",),
    "Misal": ("example", "comparison", "instance"), "Pencere": ("window",), "Lem'a": ("flash", "gleam"),
    "Esas": ("principle", "fundamental", "basis", "foundation"), "Söz": ("word",), "Devâ": ("remedy", "cure"),
    "Mektub": ("letter",), "Remiz": ("sign", "allusion", "indication", "point"), "Makam": ("station",),
    "Kelime": ("phrase", "word"), "Vecih": ("aspect", "way", "reason"), "Hakikat": ("truth", "reality"),
    "Şuâ": ("ray",), "Kısım": ("part", "section", "category", "sort"), "Fıkra": ("paragraph", "passage", "piece"),
    "Mertebe": ("degree", "level", "stage", "rank"), "Nota": ("note",), "Sebeb": ("reason", "cause"),
    "Ricâ": ("hope",), "Âyet": ("verse",), "Reşha": ("droplet", "drop"), "Bürhan": ("proof",),
    "Mebhas": ("topic", "discussion", "section"), "Cihet": ("aspect", "respect", "way"), "Menba'": ("source",),
    "Temsil": ("comparison", "allegory", "parable"), "Sır": ("mystery", "secret"),
    "Madde": ("matter", "article", "point", "item"), "Hadise": ("event", "incident"), "Hatve": ("step",),
    "Sûret": ("aspect", "form", "way"), "Meyve": ("fruit",), "Mukaddeme": ("premise", "introduction"),
    "Cinayet": ("crime",), "Delil": ("proof", "evidence", "testimony"), "Bab": ("chapter", "section"),
    "Silsile": ("chain",), "Emare": ("sign", "indication"), "Cümle": ("phrase", "sentence"),
    "Telvih": ("allusion",), "Vehim": ("doubt", "misgiving"), "Maksad": ("aim", "purpose"),
    "Muhal": ("impossibility", "absurdity"), "Basamak": ("step", "rung"),
    "Hikmet": ("instance of wisdom", "wisdom", "reason"), "Medar": ("point", "pivot", "basis"),
    "Düstur": ("principle", "rule"), "Kâr": ("profit", "gain"), "Hasaret": ("loss",), "Parça": ("part", "piece"),
    "Zeyl": ("addendum", "appendix"), "Katre": ("drop", "droplet"), "Ders": ("lesson",), "Şube": ("branch",),
    "Fasıl": ("section", "chapter"), "Nümune": ("example", "sample", "specimen"), "Meslek": ("way", "path", "course"),
    "Dal": ("branch",), "Nevi": ("kind", "sort", "type", "category"), "Me'haz": ("source",),
    "Maden": ("mine", "source"), "Levha": ("signboard", "tableau", "picture"),
    "Asıl": ("principle", "fundamental", "root"), "Hüccet": ("proof",), "İkaz": ("warning",),
    "Işık": ("glow", "light", "gleam"), "Mevkıf": ("stopping-place", "station", "stage"), "Hikâye": ("story", "tale"),
    "Şehadet": ("testimony", "witness"), "Makale": ("article",), "Hâşiye": ("footnote", "addition", "note"),
    "Menzil": ("stopping-place", "stage", "station"), "Varta": ("danger", "abyss", "pitfall"),
    "Mukaddime": ("introduction", "preface", "prologue"), "Cilve": ("manifestation", "radiance"),
    "Desise": ("stratagem", "wile", "trick"), "Letafet": ("subtlety",), "Cüz'": ("part",),
    "Şu'le": ("flame", "light"), "Şavk": ("glisten", "gleam", "ray"), "Nur": ("light", "beam"),
    "Ziya": ("gleam", "light"), "Kelâm": ("word", "saying"), "Merhem": ("salve", "cure", "ointment"),
    "Keramet": ("wonder", "marvel"), "Umde": ("principle", "pillar"), "Hatıra": ("memory", "recollection"),
}

_UNITS = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
          "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth",
          "nineteenth"]
_TENS = {20: "twent", 30: "thirt", 40: "fort", 50: "fift", 60: "sixt", 70: "sevent", 80: "eight", 90: "ninet"}
ORDINALS: dict[str, int] = {w: i for i, w in enumerate(_UNITS) if w}
for _t, _stem in _TENS.items():
    ORDINALS[_stem + "ieth"] = _t
    for _u in range(1, 10):
        ORDINALS[f"{_stem}y-{_UNITS[_u]}"] = _t + _u
_ORD = "|".join(sorted(ORDINALS, key=len, reverse=True))
EN_HEAD = re.compile(rf"^(?:the\s+)?({_ORD})\s+(\S.*)$", re.I)
MARKERS = "<&€∑`\\"
LABEL = re.compile(r"^([A-Z][A-Z'’ -]{3,60}):")
SMALL = {"of", "the", "and", "in", "on", "to", "a", "an", "for", "from", "with", "by", "at"}


def ordinal(n: int) -> str:
    """1 -> "First", 33 -> "Thirty-Third"."""
    if n < 20:
        word = _UNITS[n]
    elif n % 10 == 0:
        word = _TENS[n] + "ieth"
    else:
        word = f"{_TENS[n - n % 10]}y-{_UNITS[n % 10]}"
    return "-".join(part.capitalize() for part in word.split("-"))


def title_case(text: str) -> str:
    out = []
    for i, word in enumerate(text.split()):
        if i and word.lower() in SMALL:
            out.append(word.lower())
        else:
            out.append("-".join(part[:1].upper() + part[1:] for part in word.split("-")))
    return " ".join(out)


def clean(title: str) -> str:
    title = re.sub(r"\s*\(\s*[\d*]+\s*\)", "", title)           # dipnot işaretleri "(2)"
    title = re.sub(r"[∫>]", "", title)
    title = re.sub(r"\s+", " ", title).strip(" :.,;")
    lead = re.match(r"^((?:[A-Z][A-Z'’-]+\b\s*){2,})", title)    # baştaki büyük harfli sözler ("THE THIRD BEAM of…")
    if lead:
        title = title_case(lead.group(1).lower()) + " " + title[lead.end():]
        title = title.strip()
    return title


def _parsed(title: str) -> tuple[int | None, str]:
    m = EN_HEAD.match(title)
    return (ORDINALS[m.group(1).lower()], m.group(2).strip().lower()) if m else (None, "")


def english_headings(book: str) -> list[dict]:
    """Cildin metnindeki başlıklar, sırasıyla: {title, number, rest, line}."""
    out = []
    for n, line in enumerate(gzip.open(RAW / book / "text.txt.gz", "rt", encoding="utf-8"), 1):
        s = line.strip()
        if not s:
            continue
        if s[0] in MARKERS and ">" in s:                       # başlık satırı ya da satır içi etiket ("\Fifth Principle:>")
            title = clean(s[1:].split(">")[0])
        elif s[0] == "∫" and ">" in s:                         # kalın söz: yalnız numaralı başlıksa ("∫First Matter:>")
            title = clean(s[1:].split(">")[0])
            if not EN_HEAD.match(title):
                continue
        elif m := LABEL.match(s):                              # büyük harfli paragraf başı ("FIFTH PRINCIPLE: …")
            title = clean(m.group(1))
            if not EN_HEAD.match(title):
                continue
        else:
            continue
        if not title or len(title) > 160:
            continue
        number, rest = _parsed(title)
        out.append({"title": title, "number": number, "rest": rest, "line": n})
    return out


def _book(work: str) -> dict:
    from risale_mcp.catalog import get_work
    return json.loads(get_work(work).book_path.read_text(encoding="utf-8"))


def fits(kind: str | None, rest: str) -> str | None:
    """İngilizce başlığın sıra sayısından sonraki sözü Türkçe türün karşılıklarından biri mi (o karşılık)?"""
    for phrase in TYPES.get(kind or "", ()):
        if rest == phrase or rest.startswith(phrase + " ") or rest.startswith(phrase + "-") \
                or (rest.startswith(phrase) and rest[len(phrase):len(phrase) + 1] in ("s", ":")):
            return phrase
    return None


def _align(tr: list[dict], en: list[dict]) -> list[tuple[int, int]]:
    """Numaralı başlıkların sıralı hizası (numara aynı, tür tutar); (Türkçe sıra, İngilizce sıra) çiftleri."""
    def score(a: dict, b: dict) -> float:
        if a.get("number") is None or a["number"] != b["number"] or not fits(a.get("type"), b["rest"]):
            return -9.0
        return 5.0
    gap = -0.4
    n, m = len(tr), len(en)
    prev = [j * gap for j in range(m + 1)]
    back: list[bytearray] = []
    for i in range(1, n + 1):
        cur = [i * gap] + [0.0] * m
        row = bytearray(m + 1)
        a = tr[i - 1]
        for j in range(1, m + 1):
            best, how = prev[j - 1] + score(a, en[j - 1]), 0
            up = prev[j] + gap
            if up > best:
                best, how = up, 1
            left = cur[j - 1] + gap
            if left > best:
                best, how = left, 2
            cur[j], row[j] = best, how
        back.append(row)
        prev = cur
    pairs, i, j = [], n, m
    while i > 0 and j > 0:
        how = back[i - 1][j]
        if how == 0:
            if score(tr[i - 1], en[j - 1]) > 0:
                pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif how == 1:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


ARABIC = re.compile(r"[ء-يٱ-ۓ][ء-يٱ-ۓً-ٰٟۖ-ۭ\s]{12,}")
NAME = re.compile(r"\b(?:[A-ZÇĞİÖŞÜÂÎÛ][\w’'‑-]{3,}|1[89]\d\d)\b")


def _keys(text: str) -> list[str]:
    from risale_mcp.normalize import search_words
    out = [" ".join(w) for m in ARABIC.finditer(text) if len(w := search_words(m.group())) >= 3]
    for m in NAME.finditer(text):
        word = re.split(r"[’']", m.group())[0]                # Türkçe ek: "Sungur’un" -> "Sungur"
        if len(word) >= 5 or word.isdigit():
            out.append("#" + "".join(search_words(word)))
    return out


def _text_anchors(data: dict, book: str, tr: list[dict], en: list[dict], names: dict) -> None:
    first: dict[str, list[str]] = defaultdict(list)
    tr_count: Counter = Counter()
    for p in data["paragraphs"]:
        if p.get("text"):
            if len(first[p["node_id"]]) < 3:
                first[p["node_id"]].append(p["text"])
            tr_count.update(set(_keys(p["text"])))
    en_lines: dict[str, list[int]] = defaultdict(list)
    for n, line in enumerate(gzip.open(RAW / book / "text.txt.gz", "rt", encoding="utf-8"), 1):
        for key in set(_keys(line)):
            en_lines[key].append(n)
    common = Counter(h["title"] for h in en)
    used = {v["line"] for v in names.values() if "line" in v}
    line_of = lambda i: names.get(tr[i]["id"], {}).get("line")       # noqa: E731
    for i, node in enumerate(tr):
        if node["id"] in names:
            continue
        hits = [en_lines[k][0] for text in first.get(node["id"], []) for k in _keys(text)
                if tr_count[k] == 1 and len(en_lines.get(k, [])) == 1]
        if not hits:
            continue
        at = min(hits)
        before = [h for h in en if h["line"] < at]
        if not before:
            continue
        h = before[-1]
        if at - h["line"] > 8 or h["line"] in used or common[h["title"]] >= 3 or h["number"] is not None:
            continue
        lo = max((line_of(k) for k in range(i) if line_of(k)), default=0)
        hi = min((line_of(k) for k in range(i + 1, len(tr)) if line_of(k)), default=10 ** 9)
        if lo < h["line"] < hi:
            names[node["id"]] = {"title": h["title"], "how": "metin", "line": h["line"]}
            used.add(h["line"])


def plain(node: dict) -> bool:
    """Başlık yalnız sıra sayısı ve türden mi ("Birinci Makam", "Onbirinci Pencere")? Öbürlerinde ("Meyve Risalesinden
    Altıncı Mes'ele") kural bağlamı düşürür: ad kurulmaz, Türkçe kalır."""
    from risale_mcp.normalize import search_words
    words = search_words(node["title"])
    kind = search_words(node.get("type") or "")
    return bool(kind) and len(words) == len(kind) + 1 and words[1:] == kind


def bare_ordinal(title: str) -> int | None:
    """"Birincisi", "Dördüncüsü:" gibi yalnız sıra sayısı olan başlığın numarası."""
    from risale_mcp.normalize import fold, parse_ordinal
    word = fold(title.strip(" :.‑-")).lower()
    if not word or " " in word:
        return None
    for suffix in ("si", "su", "sı", "sü", ""):
        if word.endswith(suffix) and (n := parse_ordinal(word[: len(word) - len(suffix)] if suffix else word)):
            return n
    return None


def attested() -> dict[str, str]:
    """Kuralın sözü: her tür için tercümenin numaralı eşleşmelerde en çok kullandığı karşılık (en az iki kez)."""
    seen: dict[str, Counter] = defaultdict(Counter)
    for work, (book, _) in BOOKS.items():
        tr = _book(work)["outline"][1:]
        en = english_headings(book)
        for i, j in _align(tr, en):
            seen[tr[i]["type"]][fits(tr[i]["type"], en[j]["rest"])] += 1
    return {kind: phrase for kind, c in seen.items() for phrase, k in [c.most_common(1)[0]] if k >= 2}


def match_work(work: str, words: dict[str, str], mapped: dict[str, dict] | None = None) -> tuple[dict, list[str]]:
    """{düğüm: {title, how, line?}} ve rapor satırları. `mapped`: öbür eserlerin eşlemesi (mecmua için)."""
    data = _book(work)
    root, tr = data["outline"][0], data["outline"][1:]
    names: dict[str, dict] = {}
    if work in BOOKS:
        book, root_title = BOOKS[work]
        names[root["id"]] = {"title": root_title, "how": "cilt"}
        en = english_headings(book)
        pairs = _align(tr, en)
        for i, j in pairs:
            names[tr[i]["id"]] = {"title": en[j]["title"], "how": "numara", "line": en[j]["line"]}
        _text_anchors(data, book, tr, en, names)
        index = {h["line"]: j for j, h in enumerate(en)}
        pairs = sorted((i, index[names[n["id"]]["line"]]) for i, n in enumerate(tr)
                       if names.get(n["id"], {}).get("line") in index)
        for (i1, j1), (i2, j2) in zip([(-1, -1), *pairs], [*pairs, (len(tr), len(en))]):
            ts = [i for i in range(i1 + 1, i2) if tr[i]["id"] not in names]
            es = list(range(j1 + 1, j2))
            if len(ts) == 1 and len(es) == 1 and tr[ts[0]].get("number") is None and en[es[0]]["number"] is None:
                names[tr[ts[0]]["id"]] = {"title": en[es[0]]["title"], "how": "sira", "line": en[es[0]]["line"]}
    lines = []
    for node in tr:
        got = names.get(node["id"])
        sources = node.get("sources") or []
        if got is None and mapped and len(sources) == 1 and (other := mapped.get(sources[0])) \
                and other["how"] not in ("kural", "mecmua"):
            got = names[node["id"]] = {"title": other["title"], "how": "mecmua"}
        if got is None and node.get("number") is not None and plain(node) and (word := words.get(node["type"])):
            got = names[node["id"]] = {"title": f"{ordinal(node['number'])} {title_case(word)}", "how": "kural"}
        elif got is None and (n := bare_ordinal(node["title"])):
            got = names[node["id"]] = {"title": ordinal(n), "how": "kural"}
        lines.append(f"| `{node['id']}` | {node['title']} | {got['title'] if got else '—'} | "
                     f"{got['how'] if got else 'yok'} | {got.get('line', '') if got else ''} |")
    return names, lines


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("works", nargs="*")
    args = ap.parse_args(argv)
    from risale_mcp.catalog import KULLIYAT_WORKS
    works = args.works or [w.slug for w in KULLIYAT_WORKS if w.language == "tr" and w.book_path.exists()]
    works = sorted(works, key=lambda w: w not in BOOKS)          # ana ciltler önce (mecmualar onlardan alır)
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    REPORT.mkdir(parents=True, exist_ok=True)
    words = attested()
    mapped: dict[str, dict] = {}
    for work in works:
        names, lines = match_work(work, words, mapped)
        mapped.update(names)
        data[work] = {k: v["title"] for k, v in names.items()}
        hows = Counter(v["how"] for v in names.values())
        missing = sum(1 for line in lines if "| yok |" in line)
        summary = f"{len(lines)} bölüm: " + ", ".join(f"{k} {v}" for k, v in hows.most_common()) + f", karşılıksız {missing}"
        head = [f"# {work} -> " + (f"{BOOKS[work][1]} ({TRANSLATOR}, {PUBLISHER})" if work in BOOKS
                                    else "tercümesi yok: yalnız kural ve mecmua"), "", summary, "",
                "| kimlik | Türkçe | İngilizce | yöntem | satır |", "|---|---|---|---|---|"]
        (REPORT / f"{work}.md").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
        print(f"{work}: {summary}")
    (REPORT / "turler.md").write_text("# Kuralın sözleri (tercümede en çok kullanılan)\n\n" + "\n".join(
        f"- {k} → {v}" for k, v in sorted(words.items())) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
