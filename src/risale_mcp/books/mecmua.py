"""Mecmuaların ana ciltlere eşlenmesi: metin tek yerde durur.

Mecmua (Asâ-yı Mûsâ, Zülfikâr…) ana ciltlerdeki risalelerden derlenmiştir. Mecmuanın her
paragrafı ana ciltlerdeki karşılığına eşlenir; eşlenen paragrafın metni mecmuada saklanmaz,
yalnızca `source` (ana cilt paragraflarının kimlikleri) kalır. Eşlenemeyen paragraflar
mecmuaya özgüdür ve metinleriyle kalır.

Eşleme baskıdan bağımsızdır: metinler `match_words` ile işaretsiz kelimelere indirilir
("Risâle-i Nûr’un" = "Risale-i Nur’un"), 5 kelimelik diziler karşılaştırılır.
- En çok diziyi paylaşan ana cilt paragrafından başlanır. Baskılar paragrafları farklı
  bölebildiği için yakın komşular, kapsamı artırdıkça eklenir. Mecmua paragrafının
  dizilerinin en az %35'i (ve en az 3 dizi) bu paragraflarda geçiyorsa eşlenir. Eşik
  düşüktür, çünkü Hayrat baskısı başlığı paragrafa katar ("Dördüncü Devâ: …") ve yazımı
  farklıdır ("Çünki"); 5 kelimelik dizilerin rastlantıyla aynı yerde örtüşmesi ise çok nadirdir.
- Aynı metin ana ciltlerde birden çok yerde geçiyorsa bir önceki eşlemenin hemen ardından
  gelen yer seçilir.
- Kısa paragraflar ("Bak!") ancak bir önceki eşlemenin devamıysa ya da (en az iki kelimeyse)
  ana ciltlerde tek bir yerde geçiyorsa eşlenir. "Elhâsıl:" gibi tek kelime kanıt değildir.
- Aslı Arapça eserler ve Hizb-i Nurî metni ana ciltlerden de alıntılar: aynı metin ana ciltte
  de varsa ana cilt seçilir, Hizb-i Nurî yalnızca devam ettirilirken ya da son çare olarak.
- İkinci geçiş: iki eşlemenin arasında kalan paragraflar, o iki yerin arasındaki ana cilt paragraflarıyla
  kelime kelime hizalanır (`_fill_between`): baskı farkı olan kısa satırlar ve şiir mısraları böyle bulunur.
  Satır bağlandığı paragrafın küçük bir parçasıysa (yarısından az) ancak paragrafın başı ya da sonuysa ("Elcevab:",
  "Üçüncüsü:", paragrafı bitiren Arapça: mecmua ayrı satıra almış) ya da yanındaki mecmua paragrafı da aynı ana cilt paragrafına
  eşlenmişse (mecmua paragrafı bölmüş, şiirin mısraları) kalır; paragrafın ortasında tesadüfen geçen söz bağlanmaz
  (`_drop_lone_parts`; B4, 2026-11-21: Nutuk'ta iki kelimelik "İttihad-ı millî..." Divan-ı Harb'in uzun "Yaşasın…
  ittihâd-ı millî!" paragrafına bağlanmıştı).
- Eşlenen paragrafın metni mecmuadan silinir. Bu yüzden `keep_unique` ile mecmuaya özgü kelimesi çok olan
  (en az 8 kelime ve %15) paragraf metniyle kalır; erisale mecmualarında kimlikler kaymasın diye kapalıdır.
- Kısa ana cilt paragrafına (en çok 12 kelime) giden eşleme bölümün ana cildinden kopup tek başına başka bir esere
  gidiyorsa (bölümde en az üç paragraf o ana cilde gidiyor) yeniden bakılır (`_odd_short`; K27.1, B18.2). Çoğu kalıp
  sözdür (besmele, imza, "Cevaben dedim:", âyet, dua) ve başka bir eserin aynı satırına düşüyordu (Zülfikâr'ın
  besmelesi bir talebe takrizine). Önce aynı metin bölümün ana cildinde, komşu eşlemelerin yakınında aranır, bulunursa
  oraya bağlanır (paragrafın tamamı, başı ya da sonu). Bulunmazsa: metin ana ciltlerde tek yerde geçiyorsa bugünkü bağ
  doğrudur (Hakikat Çekirdekleri'nin "46. …" sözü), birden çok yerde geçiyorsa kalıp sözdür, bağlanmaz, metniyle
  mecmuada kalır.
- Mecmua bir ana cilt paragrafını birkaç paragrafa bölmüşse (Hayrat baskısı şiirin her
  satırını ayrı paragraf yapar), aynı düğümde art arda gelen ve ana ciltte örtüşen eşlemeler
  tek kayıtta birleşir; ana cilt paragrafı okunurken bir kez görünür. Kimlikler yeniden
  numaralanmaz, birleşen kaydın kimliği ilkininkidir.
"""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

from risale_mcp.catalog import WORKS, Group
from risale_mcp.normalize import match_words

SHINGLE = 5
MIN_SCORE = 0.35         # eşlenmek için dizilerin en az bu oranı ana ciltte bulunmalı…
MIN_HITS = 3             # …ve en az bu kadar dizi (5 kelimelik dizilerin rastlantıyla örtüşmesi çok nadirdir)
GROW_UNTIL = 0.9         # komşu paragraf eklemeyi bu kapsamda bırak
GAP = 4                  # komşu sayılan en uzak sıra farkı (arada hâşiye ya da Arapça kayıt olabilir)
CANONICAL_GROUPS = {Group.ESKI_SAID, Group.ANA_CILT}
LAST_RESORT = "hizb-i-nuri"
FILL_COVER = 0.85        # ikinci geçişte kelimelerin en az bu kadarı aynı sırayla bulunmalı
FILL_WINDOW = 60         # iki eşlemenin arası bundan uzunsa aranmaz
FILL_REACH = 8           # tek komşusu olan paragraf için aranacak uzaklık
UNIQUE_WORDS = 8         # `keep_unique`: bu kadar kelime…
UNIQUE_SHARE = 0.15      # …ve bu oran ana cilt paragraflarında yoksa metin mecmuada kalır
ODD_WORDS = 12           # `_odd_short`: bu kadar kelimeye kadar kısa ana cilt paragrafı…
ODD_MAJORITY = 3         # …bölümün en az bu kadar paragrafı başka bir esere gidiyorsa


def _shingles(words: list[str]) -> list[int]:
    return [hash(" ".join(words[i:i + SHINGLE])) for i in range(len(words) - SHINGLE + 1)]


@dataclass
class CanonicalIndex:
    """Ana ciltlerin bütün paragrafları (hâşiyeler dahil), kitap sırasıyla."""
    paragraphs: list[tuple[str, str, str]] = field(default_factory=list)  # (eser, paragraf, düğüm)
    shingles: dict[int, list[int]] = field(default_factory=lambda: defaultdict(list))
    short: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))
    words: list[list[str]] = field(default_factory=list)
    last_resort: set[int] = field(default_factory=set)    # Hizb-i Nurî: ana ciltte karşılığı yoksa
    arabic: set[int] = field(default_factory=set)         # aslı Arapça eserler: beraberlikte ana cilt önce

    @classmethod
    def load(cls, books_dir: Path) -> "CanonicalIndex":
        index = cls()
        for work in WORKS:
            path = books_dir / f"{work.slug}.json"
            # İkincil kaynaktaki (Âsâr-ı Bedîiyye) eserler ana metin sayılmaz; onlar da ana ciltlere eşlenir.
            if work.source and (work.group in CANONICAL_GROUPS or work.slug == "hizb-i-nuri") and not work.is_secondary and not work.private and path.exists():
                index.add(work.slug, json.loads(path.read_text(encoding="utf-8")))
        return index

    def add(self, work: str, book: dict) -> None:
        for p in book["paragraphs"]:
            if "text" not in p:
                continue
            i = len(self.paragraphs)
            self.paragraphs.append((work, p["id"], p["node_id"]))
            if work == LAST_RESORT:
                self.last_resort.add(i)
            if book.get("language") == "ar":
                self.arabic.add(i)
            words = match_words(p["text"])
            self.words.append(words)
            if len(words) < SHINGLE:
                self.short[" ".join(words)].append(i)
            for h in set(_shingles(words)):
                self.shingles[h].append(i)

    def match(self, text: str, previous: int | None) -> list[int]:
        """Metnin ana ciltlerdeki karşılığı: ardışık paragraf sıraları (boşsa eşleşme yok)."""
        words = match_words(text)
        follows = lambda i: previous is not None and 0 < i - previous <= 3   # noqa: E731
        if len(words) < SHINGLE:
            candidates = self.short.get(" ".join(words), [])
            chosen = [i for i in candidates if follows(i)] or (candidates if len(candidates) == 1 and len(words) > 1 else [])
            return chosen[:1]

        own = set(_shingles(words))
        hits = {h: self.shingles[h] for h in own if h in self.shingles}
        votes = Counter(i for found in hits.values() for i in found)
        if not votes:
            return []
        best = max(votes.values())
        tied = sorted(i for i, v in votes.items() if v >= best * 0.9)
        following = next((i for i in tied if follows(i)), None)
        ordinary = {i: v for i, v in votes.items() if i not in self.last_resort}
        if following is None and ordinary:
            top = max(ordinary.values())
            tied = sorted((i for i, v in ordinary.items() if v >= top * 0.9), key=lambda i: (i in self.arabic, i))
            if run := self._accepted(tied[0], ordinary, hits, len(own)):
                return run
            tied = sorted(i for i, v in votes.items() if v >= best * 0.9)
        return self._accepted(following if following is not None else tied[0], votes, hits, len(own))

    def _accepted(self, start: int, votes: Counter, hits: dict[int, list[int]], total: int) -> list[int]:
        run = self._grow(start, votes, hits, total)
        covered = self._coverage(run, hits)
        return sorted(run) if covered >= min(MIN_HITS, total) and covered / total >= MIN_SCORE else []

    @staticmethod
    def _coverage(run: set[int], hits: dict[int, list[int]]) -> int:
        """Kaç dizi bu paragraflardan en az birinde geçiyor?"""
        return sum(1 for found in hits.values() if not run.isdisjoint(found))

    def _grow(self, start: int, votes: Counter, hits: dict[int, list[int]], total: int) -> set[int]:
        """Baskılar paragrafları farklı bölebilir: mecmua paragrafı ana cildin birkaç ardışık
        paragrafını kapsıyorsa, kapsamı en çok artıran yakın komşular (arada en çok 3 kayıt)
        teker teker eklenir."""
        run = {start}
        covered = self._coverage(run, hits)
        while covered / total < GROW_UNTIL:
            near = {i for i in votes if i not in run and min(abs(i - j) for j in run) <= GAP}
            gains = {i: self._coverage(run | {i}, hits) - covered for i in near}
            best = max(gains, key=gains.get, default=None)
            if best is None or gains[best] <= 0:
                break
            run.add(best)
            covered += gains[best]
        return run


@dataclass
class MappingReport:
    mapped: int = 0
    unique: int = 0
    unique_hasiye: int = 0
    sources: Counter = field(default_factory=Counter)        # ana cilt -> eşlenen paragraf sayısı
    unique_samples: list[str] = field(default_factory=list)
    merged: int = 0                                          # öncekiyle birleşen eşlenmiş paragraf
    filled: int = 0                                          # ikinci geçişte bulunan
    kept_unique: int = 0                                     # özgü kelimesi çok olduğu için metniyle kalan
    odd_moved: list[str] = field(default_factory=list)       # kopuk kısa paragraf bölümün ana cildine taşındı (K27.1)
    odd_short: list[str] = field(default_factory=list)       # kopuk kısa kalıp söz, metniyle kaldı (K27.1)


def _fill_short_backwards(mains: list[dict], found: list[list[int]], index: CanonicalIndex) -> None:
    """Eşlenmemiş kısa paragraf ("﷽", "Bak!"), sonraki paragrafın ana cilt karşılığından hemen
    önce aynı metin duruyorsa oraya bağlanır. Sondan başa gidilir ki art arda kısalar da bağlansın."""
    for k in range(len(mains) - 2, -1, -1):
        nxt = found[k + 1]
        if found[k] or not nxt:
            continue
        key = " ".join(match_words(mains[k]["text"]))
        if len(key.split()) < SHINGLE and nxt[0] - 1 in index.short.get(key, ()):
            found[k] = [nxt[0] - 1]


def _aligned(words: list[str], target: list[str]) -> float:
    """`words`'ün ne kadarı `target`'ta aynı sırayla (en az iki kelimelik parçalar hâlinde) geçiyor?"""
    if not words or len(set(words) & set(target)) < 0.7 * len(set(words)):
        return 0.0
    if len(words) < 3:
        return 1.0 if any(target[i:i + len(words)] == words for i in range(len(target))) else 0.0
    blocks = SequenceMatcher(None, target, words, autojunk=False).get_matching_blocks()
    return sum(b.size for b in blocks if b.size >= 2) / len(words)


def _fill_between(mains: list[dict], found: list[list[int]], index: CanonicalIndex) -> int:
    """Eşlenmemiş paragraflar, iki yanındaki eşlemenin arasındaki ana cilt paragraflarında aranır."""
    filled, k, new = 0, 0, set()
    while k < len(mains):
        if found[k]:
            k += 1
            continue
        end = k
        while end < len(mains) and not found[end]:
            end += 1
        before = found[k - 1][-1] if k else None
        after = found[end][0] if end < len(mains) else None
        if before is None and after is None:
            break
        low = after - FILL_REACH if before is None else before
        high = before + FILL_REACH if after is None else after
        same_work = before is None or after is None or index.paragraphs[before][0] == index.paragraphs[after][0]
        if same_work and 0 <= high - low <= FILL_WINDOW:
            cursor = max(low, 0)
            for i in range(k, end):
                if mains[i]["kind"] == "signature":
                    continue
                words = match_words(mains[i]["text"])
                scored = [(_aligned(words, index.words[j]), -j) for j in range(cursor, min(high + 1, len(index.words)))
                          if _plausible(words, j, index, cursor, after)]
                score, at = max(scored, default=(0.0, 0))
                if score >= FILL_COVER:
                    found[i], cursor = [-at], -at
                    filled += 1
                    new.add(i)
        k = end
    return filled - _drop_lone_parts(mains, found, new, index)


def _drop_lone_parts(mains: list[dict], found: list[list[int]], filled: set[int], index: CanonicalIndex) -> int:
    """İkinci geçişte bağlanan kısa parça, paragrafın başı ya da sonu değilse ve yanındaki mecmua paragrafı aynı ana cilt
    paragrafına eşlenmemişse çözülür (bölünmüş paragrafın parçası değil, uzun bir paragrafta tesadüfen geçen söz).
    Sonuç değişmeyene kadar."""
    dropped, changed = 0, True
    while changed:
        changed = False
        for k in sorted(filled):
            if not found[k]:
                continue
            target = found[k][0]
            words = match_words(mains[k]["text"])
            whole = index.words[target]
            if 2 * len(words) >= len(whole) or _aligned(words, whole[:len(words) + 2]) >= FILL_COVER \
                    or _aligned(words, whole[-len(words) - 2:]) >= FILL_COVER:
                continue
            neighbours = [found[i] for i in (k - 1, k + 1) if 0 <= i < len(found)]
            if not any(target in f for f in neighbours):
                found[k], changed = [], True
                dropped += 1
    return dropped


def _odd_short(mains: list[dict], found: list[list[int]], index: CanonicalIndex) -> tuple[list[str], list[str]]:
    """Bölümün paragrafları bir esere giderken tek başına başka esere eşlenen kısa paragraf (K27.1): bölümün ana
    cildinde komşuların yakınında bulunursa oraya taşınır; bulunmazsa ana ciltlerde tek yerde geçiyorsa bağı kalır,
    birden çok yerde geçiyorsa (kalıp söz) çözülür. Sonuç: (taşınan, çözülen) mecmua paragrafları."""
    # Boşluksuz ve Arapça elifsiz karşılaştırılır: baskılar Farsça ve Arapçada kelimeleri farklı ayırır ve yazar
    # ("خداست" / "خدا است")
    if not hasattr(index, "joined"):
        index.joined = [_flat(w) for w in index.words]
    by_node: dict[str, list[int]] = defaultdict(list)
    for k, p in enumerate(mains):
        if found[k]:
            by_node[p["node_id"]].append(k)
    moved, dropped = [], []
    for ks in by_node.values():
        works = Counter(index.paragraphs[found[k][0]][0] for k in ks)
        main, n = works.most_common(1)[0]
        if n < ODD_MAJORITY:
            continue
        for pos, k in enumerate(ks):
            work = index.paragraphs[found[k][0]][0]
            if work == main or works[work] != 1 or len(index.words[found[k][0]]) > ODD_WORDS:
                continue
            phrase = _flat(match_words(mains[k]["text"]))
            if not phrase:
                continue
            anchors = [found[j][0] for j in ks[max(0, pos - 2):pos] + ks[pos + 1:pos + 3]
                       if index.paragraphs[found[j][0]][0] == main]
            # ana ciltte bölüm başlığı olan söz (Münazarat'ın soruları): başlık paragraf değildir, bağlanmaz
            heads = {index.paragraphs[a][2].rpartition("/")[2].replace("-", "") for a in anchors}
            if any(len(h) >= 10 and h in phrase.replace("ı", "i") and len(phrase) - len(h) <= 3 for h in heads):
                found[k] = []
                dropped.append(mains[k]["id"])
                continue
            near = sorted({i for a in anchors for i in range(max(0, a - FILL_WINDOW), a + FILL_WINDOW + 1)
                           if i < len(index.paragraphs) and index.paragraphs[i][0] == main
                           and phrase in index.joined[i]},
                          key=lambda i: min(abs(i - a) for a in anchors))
            # paragrafın tamamı ya da büyük kısmı, başı ya da sonu (uzun paragrafın ortasındaki söz değil)
            fits = [i for i in near if 2 * len(phrase) >= len(index.joined[i])
                    or index.joined[i].startswith(phrase) or index.joined[i].endswith(phrase)]
            if fits:
                found[k] = [fits[0]]
                moved.append(mains[k]["id"])
            elif sum(phrase in j or index.joined[found[k][0]] in j for j in index.joined) > 1:
                found[k] = []
                dropped.append(mains[k]["id"])
    return moved, dropped


def _flat(words: list[str]) -> str:
    return "".join(words).replace("ا", "")


def _plausible(words: list[str], j: int, index: CanonicalIndex, cursor: int, after: int | None) -> bool:
    """Metnin büyük kısmı değilse (başlık, "Elcevab:") yalnızca komşu paragrafta aranır: uzak bir paragrafa düşmesin."""
    return (2 * len(words) >= len(index.words[j]) or j - cursor <= 1
            or (after is not None and 0 <= after - j <= 1))


def _unique_words(words: list[str], sources: list[int], index: CanonicalIndex) -> bool:
    known = {w for i in sources for w in index.words[i]}
    missing = sum(w not in known for w in words)
    return missing >= UNIQUE_WORDS and missing / max(len(words), 1) >= UNIQUE_SHARE


def map_to_canonical(book: dict, index: CanonicalIndex, kinds: frozenset[str] | None = None,
                     keep_unique: bool = False, fill: bool = True) -> MappingReport:
    """Mecmua JSON'unu yerinde değiştirir: eşlenen paragrafların metni yerine `source`,
    düğümlerde `sources` (karşılık gelen ana cilt düğümleri) yazılır. `kinds` verilirse yalnızca bu
    türdeki paragraflar eşlenir."""
    report = MappingReport()
    mains = [p for p in book["paragraphs"] if p["kind"] != "hasiye"]
    found: list[list[int]] = []
    previous: int | None = None
    for p in mains:
        found.append(index.match(p["text"], previous) if kinds is None or p["kind"] in kinds else [])
        previous = found[-1][-1] if found[-1] else previous
    _fill_short_backwards(mains, found, index)
    if kinds is None and fill:
        report.filled = _fill_between(mains, found, index)
    if keep_unique:
        for k, p in enumerate(mains):
            if found[k] and _unique_words(match_words(p["text"]), found[k], index):
                found[k] = []
                report.kept_unique += 1
    if kinds is None:
        report.odd_moved, report.odd_short = _odd_short(mains, found, index)
    found_by_id = {p["id"]: f for p, f in zip(mains, found)}

    mapped_ids: set[str] = set()
    merged_into: dict[str, str] = {}            # birleşen paragraf -> birleştiği kayıt
    node_sources: dict[str, list[str]] = defaultdict(list)
    kept = []
    for p in book["paragraphs"]:
        if p["kind"] == "hasiye":
            if p["parent_id"] in merged_into:
                p = p | {"parent_id": merged_into[p["parent_id"]]}
            if p["parent_id"] in mapped_ids:
                if index.match(p["text"], None):
                    continue                    # hâşiye de ana ciltte: metniyle orada duruyor
                report.unique_hasiye += 1
            kept.append(p)
            continue
        if not found_by_id[p["id"]]:
            report.unique += 1
            if len(report.unique_samples) < 12:
                report.unique_samples.append(f"{p['id']}: {p['text'][:70]}")
            kept.append(p)
            continue
        canonical = [index.paragraphs[i] for i in found_by_id[p["id"]]]
        mapped_ids.add(p["id"])
        report.mapped += 1
        report.sources[canonical[0][0]] += 1
        for _, _, node in canonical:
            if node not in node_sources[p["node_id"]]:
                node_sources[p["node_id"]].append(node)
        source = [pid for _, pid, _ in canonical]
        previous = kept[-1] if kept else None
        if previous and "source" in previous and previous["node_id"] == p["node_id"] \
                and not set(previous["source"]).isdisjoint(source):
            previous["source"] += [pid for pid in source if pid not in previous["source"]]
            merged_into[p["id"]] = previous["id"]
            mapped_ids.add(previous["id"])
            report.merged += 1
            continue
        kept.append({"id": p["id"], "node_id": p["node_id"], "kind": p["kind"], "source": source})
    book["paragraphs"] = kept
    for node in book["outline"]:
        if node["id"] in node_sources:
            node["sources"] = node_sources[node["id"]]
    return report
