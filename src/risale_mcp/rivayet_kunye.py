"""Rivayet künyeleri (E7.2–E7.4, 2026-12-02): lafzı ortak rivayetler, mekanik; "aynı hadis" hükmü değildir.

    uv run python -m risale_mcp.rivayet_kunye build [--kayit]   # data/library/hadis/kunye.json (≈3 dk); --kayit
                                                               # kimlikleri depodaki kayda yazar (kabul edilen kurulum)
    uv run python -m risale_mcp.rivayet_kunye rapor    # data/interim/hadis/e7-kunye.md, örneklem e7-kunye-orneklem.md

Kullanıcının kararları (`PLANLAR.md` › E7; ölçüt hatayı en aza çekmek, şüphede bağ kurulmaz):

- **Lafız:** rivayetin metni `hadis_senet.split_unit`'ten (senet dışarıda). Kelimeler `search_words` ve
  `hadith_word` (ابن = بن), ة = ه. 5'li diziler parça sınırını aşmaz. Eşleşmeye girmeyen diziler: Kur'ân'da geçen
  (paylaşılan bir âyet künye kurmaz), zincir kelimesi (حدثنا, أخبرنا…) ya da "بن" taşıyan (râvi adları), çoğu kalıp
  kelimesi olan ("صلى الله عليه وسلم قال…"), çok yaygın olan (`DF_MAX` rivayetten çok).
- **Yıldız, zincirsiz:** çekirdek (künyenin ilk rivayeti) en kısa rivayetten başlanarak seçilir; künyeye çekirdeğin
  dizilerinin en az `COVER`'ını (0,6) ve en az `MIN_SHARED` (3) diziyi kendi metninde taşıyan rivayet girer. Her üye
  çekirdekle doğrudan eşleşir, üye üzerinden başka rivayet bağlanmaz. Birkaç hadis taşıyan uzun rivayet her
  hadisin künyesine ayrı girer, hadisleri birbirine bağlamaz. Üye olan rivayet çekirdek olamaz.
- **Kalıp sözler:** ortak dizi `LONG_SHARED`'den (10) azsa üyenin kendi dizilerinin de en az `SELF`'i (0,3)
  çekirdekle ortak olmalı: kısa bir kalıbı (tevhid, tehlîl, telbiye) içinde geçiren farklı hadisler künyeye girmez.
- **Kalıp zikir ve kapsama** (B19.1, kullanıcının kararı 2026-12-07; ölçü `data/interim/hadis/e7-kalip.md`): (a)
  ortak dizilerin yarısı ya da fazlası bilinen kalıp zikirlerden (`FORMULAS`: teşehhüd, salavât, ezan, kamet,
  telbiye, kunût, istiftah, rükû ve kalkış, tehlîl ve tesbih) geliyorsa kapsama en az 0,9 olmalı (iki ayrı
  teşehhüd); (g) ortak ham 5'li diziler çekirdeğin kelimelerinin en az %35'ini örtmeli (Bedir'de neseb ile sayı).
  Altın sette 5 hatanın 3'ünü düşürür, 2 doğru üyeyi kaybeder; bedeli salavât künyesinin bölünmesi.
- **Kısa sözde tek kelime farkı** (B19.1, K5.2'nin Tur 19 kanıtı): çekirdek en çok 14 kelimeyse, üyede çekirdekle
  hizalanan ve tek farkı bir işlev kelimesi (edat, bağlaç: "إنما" / "ولكن") olan pencere yeter (`variant`);
  olumsuzluk ancak olumsuzlukla yer değiştirir, içerik kelimesi değişirse bağ yok. Altın sette hata artmadı, iki
  30'luk örneklemde 60 / 60 aynı hadis (oturumun Arapçadan okuması).
- **Ayrılmamış rivayet** (`how = yok`) çekirdek olamaz, yalnız künyeye katılır (aynı ölçüyle); "senedi ayrılmadı"
  diye işaretlidir.
- **Kitabın kendi bağı** (E7.3): metinsiz "بمثله / نحوه / بهذا الإسناد" rivayeti, aynı bâbda kendinden önceki tam
  metinli rivayetin künyelerine `method = kitap` ile girer. Tirmizî'nin "وفي الباب عن …" sözü künyede onun sözü olarak
  durur (`fil_bab`), rivayetlerle eşlenmez.
- **Kimlik** (E7.4): `kunye/N`, özgün ve sıralı; kayıt depoda (`books/kunye_kayit.json.gz`), yeniden üretilemez.
  Yeniden kurulumda yeni künyeler eskilerle ortak üyeleriyle eşlenir: eşleşen kimliğini korur, bölünende küçük parça
  yeni kimlik ve `split_from` alır, birleşende yaşamayan kimlik takma ad olur (`aliases`), dağılan künye `retired`'da
  son üyeleriyle durur. Kimlik silinmez, yeniden verilmez. İlk kurulumda numaralar kitap sırasıyladır (Buhârî önce).
- **Kullanıldığı yer:** `hadis_db` `lib_kunye*`, `lib_fil_bab`; araçlar `get_hadith` `parallels`, `get_parallels`,
  `cite` `kunye/N`'yi alır; genel veritabanında isteğe bağlı `hadith_kunye` (şema sürümü artmadı), `find_hadith` ve
  `get_hadith` `parallels`. Eşik 0,6 ilk denemedir; kesin eşik kullanıcının örneklemi okumasından sonra. Yalnız
  kabul edilen kurulum `--kayit` ile kaydı yazar.
"""

from __future__ import annotations

import difflib
import gzip
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from risale_mcp.hadis_senet import TOKEN, books, split_unit
from risale_mcp.normalize import search_words
from risale_mcp.paths import INTERIM_DIR, KUNYE_PATH, QURAN_PATH
from risale_mcp.search import hadith_word

K = 5                      # dizi uzunluğu (kelime)
COVER = 0.6                # çekirdeğin dizilerinden üyede bulunması gereken pay (kullanıcının kararı, ilk deneme)
MIN_SHARED = 3             # en az ortak dizi
MIN_SHINGLES = 3           # çekirdek olabilmek için en az dizi
DF_MAX = 400               # bundan çok rivayette geçen dizi eşleşmeye girmez (kalıp)
LONG_SHARED = 10           # bu kadar ortak dizi (≈14 kelime) üyenin uzunluğundan bağımsız yeter
SELF = 0.3                 # daha az ortak dizide üyenin kendi dizilerinden çekirdekle ortak olan pay (kalıp sözler)
BIG = 60                   # raporda elle bakılacak künye boyutu
OUT_PATH = KUNYE_PATH
REGISTRY_PATH = Path(__file__).resolve().parent / "books" / "kunye_kayit.json.gz"
EXCERPT = 240              # üyenin ortak lafız alıntısı (karakter)

_W = lambda w: hadith_word(w).replace("ة", "ه")      # noqa: E731
CHAIN = {_W(x) for x in search_words("حدثنا أخبرنا ثنا أنبأنا أنبأ حدثني أخبرني حدثناه أخبرناه وحدثنا وأخبرنا وحدثني بن")}
FORMULA = {_W(x) for x in search_words(
    "صلى الله عليه وسلم قال قالت رسول النبي عن أن إن رضي عنه عنها عنهما تعالى عز وجل سبحانه يا في من ما لا و ثم "
    "على إلى هذا ذلك كان يقول فقال وقال سمعت")}
POINTER = {_W(x) for x in search_words("بمثله بمثل مثله بنحوه بنحو نحوه بمعناه معناه")}

# B19.1 (kullanıcının kararı, 2026-12-07; ölçü `data/interim/hadis/e7-kalip.md`): bilinen kalıp zikirler. Ortak
# dizilerin yarısı ya da fazlası bunlardansa (iki ayrı teşehhüd) kapsama en az FORMULA_COVER olmalı (kural a).
FORMULAS = [
    # teşehhüd (İbn Mes'ûd, İbn Abbâs, Ömer, Ebû Mûsâ…)
    "التحيات لله والصلوات والطيبات السلام عليك ايها النبي ورحمة الله وبركاته السلام علينا وعلى عباد الله "
    "الصالحين اشهد ان لا اله الا الله واشهد ان محمدا عبده ورسوله",
    "التحيات المباركات الصلوات الطيبات لله السلام عليك ايها النبي ورحمة الله وبركاته السلام علينا وعلى عباد "
    "الله الصالحين اشهد ان لا اله الا الله واشهد ان محمدا رسول الله",
    "التحيات لله الزاكيات لله الطيبات الصلوات لله السلام عليك ايها النبي ورحمة الله وبركاته",
    "اشهد ان لا اله الا الله وحده لا شريك له واشهد ان محمدا عبده ورسوله",
    # salavât-ı İbrâhîmiyye
    "اللهم صل على محمد وعلى ال محمد كما صليت على ابراهيم وعلى ال ابراهيم انك حميد مجيد اللهم بارك على محمد "
    "وعلى ال محمد كما باركت على ابراهيم وعلى ال ابراهيم انك حميد مجيد",
    "اللهم صل على محمد وعلى ازواجه وذريته كما صليت على ال ابراهيم وبارك على محمد وعلى ازواجه وذريته كما "
    "باركت على ال ابراهيم انك حميد مجيد",
    # ezan, kamet
    "الله اكبر الله اكبر الله اكبر الله اكبر اشهد ان لا اله الا الله اشهد ان لا اله الا الله اشهد ان محمدا "
    "رسول الله اشهد ان محمدا رسول الله حي على الصلاة حي على الصلاة حي على الفلاح حي على الفلاح الله اكبر "
    "الله اكبر لا اله الا الله",
    "قد قامت الصلاة قد قامت الصلاة الله اكبر الله اكبر لا اله الا الله",
    # telbiye
    "لبيك اللهم لبيك لبيك لا شريك لك لبيك ان الحمد والنعمة لك والملك لا شريك لك",
    # kunût
    "اللهم اهدني فيمن هديت وعافني فيمن عافيت وتولني فيمن توليت وبارك لي فيما اعطيت وقني شر ما قضيت فانك "
    "تقضي ولا يقضى عليك وانه لا يذل من واليت تباركت ربنا وتعاليت",
    # istiftah
    "سبحانك اللهم وبحمدك وتبارك اسمك وتعالى جدك ولا اله غيرك",
    "وجهت وجهي للذي فطر السماوات والارض حنيفا وما انا من المشركين ان صلاتي ونسكي ومحياي ومماتي لله رب "
    "العالمين لا شريك له وبذلك امرت وانا من المسلمين",
    "اللهم باعد بيني وبين خطاياي كما باعدت بين المشرق والمغرب اللهم نقني من الخطايا كما ينقى الثوب الابيض "
    "من الدنس اللهم اغسل خطاياي بالماء والثلج والبرد",
    # rükû, secde, kalkış
    "سمع الله لمن حمده ربنا ولك الحمد ملء السماوات وملء الارض وملء ما بينهما وملء ما شئت من شيء بعد",
    "سبحان ربي العظيم سبحان ربي الاعلى",
    # tehlîl ve tesbih
    "لا اله الا الله وحده لا شريك له له الملك وله الحمد وهو على كل شيء قدير",
    "سبحان الله والحمد لله ولا اله الا الله والله اكبر ولا حول ولا قوة الا بالله",
]
FORMULA_SHARE = 0.5        # ortak dizilerin bu payı kalıptansa…
FORMULA_COVER = 0.9        # …kapsama en az bu olmalı (a)
RAW_COVER = 0.35           # ortak ham 5'li diziler çekirdeğin kelimelerinin en az bu payını örtmeli (g)
# Kısa sözde tek kelime farkı (B19.1, K5.2'nin Tur 19 kanıtı: "إنما الشديد" / "ولكن الشديد"): çekirdek en çok
# SHORT_WORDS kelimeyse üyede çekirdekle hizalanan pencere aranır; fark en çok bir kelime ve iki yanı da işlev
# kelimesi (edat, bağlaç) olmalı. İçerik kelimesi değişirse (k203: يوتر / يسجد) bağ kurulmaz.
SHORT_WORDS = 14
RULES = {"a": True, "g": True, "short": True}      # ölçüm için kapatılabilir (kurulumda hepsi açık)
FUNCTION_WORDS = {_W(x) for x in search_words(
    "إنما وإنما فإنما ولكن لكن ولكنه لكنه إن وإن فإن أن وأن قد لقد وقد إذا وإذا فإذا إذ ثم أو بل هو هي و ف "
    "ما لا ولا فلا من في على إلى عن ب ل")} | FORMULA
NEGATION = {_W(x) for x in search_words("لا ولا فلا ما وما فما لن ولن لم ولم ليس وليس")}
FUNCTION_WORDS |= NEGATION


def _formula_shingles() -> set[tuple]:
    out: set[tuple] = set()
    for text in FORMULAS:
        ws = [_W(w) for w in search_words(text)]
        out.update(tuple(ws[i:i + K]) for i in range(len(ws) - K + 1))
    return out
POINTER_PHRASES = ("بهذا الاسناد", "بهذا الحديث", "وبهذا الاسناد")


@dataclass
class Unit:
    id: str
    book: str
    order: int                         # kitap sırası (hadis_db.ORDER) ve kitaptaki sıra
    node: str
    how: str
    words: list[str] = field(default_factory=list)
    spans: list[tuple[int, int, int]] = field(default_factory=list)    # her kelimenin (parça, başlangıç, bitiş) yeri
    segments: list[str] = field(default_factory=list)
    shingles: dict[tuple, list[int]] = field(default_factory=dict)     # dizi -> konumlar
    api: int | None = None             # Kütüb-i Sitte'de Hadith API numarası (Risale'nin rivayet kimliği `bukhari:6094`)


def _quran_shingles() -> set[tuple]:
    out: set[tuple] = set()
    if not QURAN_PATH.exists():
        return out
    quran = json.loads(QURAN_PATH.read_text(encoding="utf-8"))
    for sura in quran["suras"]:
        words = [_W(w) for a in sura["ayahs"] for w in search_words(a.get("text_clean") or a["text"])]
        out.update(tuple(words[i:i + K]) for i in range(len(words) - K + 1))
    return out


def _tokenize(segments: list[str]) -> tuple[list[str], list[tuple[int, int, int]], list[int]]:
    """Kelimeler, her birinin parçadaki yeri ve parça sınırları (dizi sınırı aşmaz)."""
    words, spans, breaks = [], [], []
    for si, seg in enumerate(segments):
        for m in TOKEN.finditer(seg):
            for w in search_words(m.group()):
                words.append(_W(w))
                spans.append((si, m.start(), m.end()))
        breaks.append(len(words))
    return words, spans, breaks


def load_units() -> list[Unit]:
    units = []
    for b_ord, (key, hadiths) in enumerate(books()):
        for i, h in enumerate(hadiths):
            if not (h.get("text") or "").strip():
                continue
            s = split_unit(key, h)
            u = Unit(h["id"], key, b_ord * 1_000_000 + i, h["node_id"], s.how, segments=s.segments,
                     api=int(h["api"]) if h.get("api") is not None else None)
            u.words, u.spans, breaks = _tokenize(s.segments)
            start = 0
            for end in breaks:
                for p in range(start, end - K + 1):
                    u.shingles.setdefault(tuple(u.words[p:p + K]), []).append(p)
                start = end
            units.append(u)
    return units


def _usable(sh: tuple, quran: set[tuple]) -> bool:
    if any(w in CHAIN for w in sh):
        return False
    if sum(w in FORMULA for w in sh) >= 4:
        return False
    return sh not in quran


def _is_pointer(u: Unit) -> bool:
    """Metinsiz gönderme: "بمثله", "نحوه", "بهذا الإسناد مثله" (en çok 12 kelime). "بهذا الإسناد" yalnız senedin aynı
    olduğunu söyler: ardından kendi metni geliyorsa ("بهذا الإسناد قال من أعتق…") gönderme değildir."""
    if not u.words or len(u.words) > 12:
        return False
    if any(w in POINTER for w in u.words):
        return True
    return " ".join(u.words) in POINTER_PHRASES


@dataclass
class Kunye:
    core: str
    members: dict[str, dict] = field(default_factory=dict)            # rivayet -> {score, how, method, excerpt}


def _excerpt(u: Unit, positions: list[int]) -> str:
    """Üyenin metninde ortak dizilerin kapladığı yer (baskının yazısıyla, en çok EXCERPT karakter): ortak dizilerin en
    çok bulunduğu parçada ilkinden sonuncusuna."""
    if not positions:
        return ""
    by_seg: dict[int, list[int]] = defaultdict(list)
    for p in positions:
        by_seg[u.spans[p][0]].append(p)
    seg_i, pos = max(by_seg.items(), key=lambda x: (len(x[1]), -x[0]))
    first, last = min(pos), min(max(pos) + K - 1, len(u.spans) - 1)
    a, b = u.spans[first][1], u.spans[last][2] if u.spans[last][0] == seg_i else len(u.segments[seg_i])
    text = u.segments[seg_i][a:b]
    return text if len(text) <= EXCERPT else text[:EXCERPT].rsplit(" ", 1)[0] + "…"


def _raw_cover(core: Unit, member: Unit) -> float:
    """Ham 5'li dizilerle (zincir ve kalıp atılmadan) çekirdeğin kelimelerinden örtülen pay (kural g)."""
    shared = core.shingles.keys() & member.shingles.keys()
    cov = [False] * len(core.words)
    for sh in shared:
        for p in core.shingles[sh]:
            for q in range(p, p + K):
                cov[q] = True
    return sum(cov) / max(1, len(cov))


def _formula_heavy(shared: set[tuple], formula: set[tuple]) -> bool:
    return bool(shared) and sum(sh in formula for sh in shared) / len(shared) >= FORMULA_SHARE


def _one_function_word_off(core: Unit, member: Unit) -> bool:
    """Üyede çekirdekle hizalanan pencere: tek fark bir işlev kelimesi (değişen, eklenen ya da düşen)."""
    a = core.words
    starts = set()
    for sh in core.shingles.keys() & member.shingles.keys():
        for pc in core.shingles[sh]:
            for pm in member.shingles[sh]:
                starts.update((pm - pc - 1, pm - pc, pm - pc + 1))
    for start in sorted(s for s in starts if s >= 0):
        for size in (len(a) - 1, len(a), len(a) + 1):
            b = member.words[start:start + size]
            if len(b) != size:
                continue
            ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
            if len(ops) != 1:
                continue
            _, a1, a2, b1, b2 = ops[0]
            da, db = a[a1:a2], b[b1:b2]
            if len(da) > 1 or len(db) > 1 or not all(w in FUNCTION_WORDS for w in da + db):
                continue
            # olumsuzluk ancak olumsuzlukla yer değiştirir ("لا يفلح" / "لن يفلح"); eklenip düşmesi anlamı çevirir
            neg_a, neg_b = any(w in NEGATION for w in da), any(w in NEGATION for w in db)
            if neg_a != neg_b:
                continue
            return True
    return False


def accept(cu: Unit, mu: Unit, core: set[tuple], member: set[tuple], n: int, formula: set[tuple]) -> str:
    """Üye çekirdeğe girer mi: `lafiz`, `variant` (kısa sözde tek işlev kelimesi farkı) ya da düşme sebebi.
    `core`, `member` kullanılır diziler, `n` ortak olanların sayısı."""
    variant = False
    need = max(MIN_SHARED, math.ceil(COVER * len(core)))
    if not (n >= need and (n >= LONG_SHARED or n >= SELF * len(member))):
        # kısa sözde tek işlev kelimesi farkı; üye çekirdekten çok uzunsa (kalıbı içinde geçiren başka hadis) değil
        if not (RULES["short"] and len(cu.words) <= SHORT_WORDS and len(member) * SELF <= len(core)
                and _one_function_word_off(cu, mu)):
            return "below"
        variant = True
    if RULES["a"] and n / len(core) < FORMULA_COVER and _formula_heavy(core & member, formula):
        return "formula_dropped"
    if RULES["g"] and _raw_cover(cu, mu) < RAW_COVER:
        return "cover_dropped"
    return "variant" if variant else "lafiz"


def cluster(units: list[Unit], log=print) -> tuple[list[Kunye], dict]:
    t0 = time.time()
    quran = _quran_shingles()
    formula = _formula_shingles()
    df: Counter = Counter()
    for u in units:
        df.update(u.shingles.keys())
    usable: dict[int, set[tuple]] = {}
    postings: dict[tuple, list[int]] = defaultdict(list)
    for i, u in enumerate(units):
        keep = {sh for sh in u.shingles if df[sh] <= DF_MAX and _usable(sh, quran)}
        usable[i] = keep
        for sh in keep:
            postings[sh].append(i)
    log(f"diziler hazır: {len(postings)} kullanılır dizi, {time.time() - t0:.0f} sn")
    # çekirdek adayları: ayrılmış, en az MIN_SHINGLES dizi; en kısadan başlanır, eşitlikte kitap sırası
    order = sorted((i for i, u in enumerate(units) if u.how != "yok" and len(usable[i]) >= MIN_SHINGLES),
                   key=lambda i: (len(usable[i]), units[i].order))
    member_of: dict[int, int] = Counter()           # rivayet kaç künyede
    is_member: set[int] = set()
    kunyeler: list[Kunye] = []
    stats = Counter()
    for i in order:
        if i in is_member:
            continue
        core = usable[i]
        need = max(MIN_SHARED, math.ceil(COVER * len(core)))
        shared: Counter = Counter()
        for sh in core:
            for j in postings[sh]:
                if j != i:
                    shared[j] += 1
        # Kısa çekirdek (tevhid, tehlîl, telbiye gibi kalıplar) birçok farklı hadisin içinde geçer: ortak lafız kısaysa
        # üyenin kendi metninin de en az SELF'i çekirdek olmalı (2026-12-02 ilk kurulum: 234 rivayetlik tehlîl künyesi).
        members = []
        for j, n in shared.items():
            verdict = accept(units[i], units[j], core, usable[j], n, formula)
            stats[verdict] += 1
            if verdict in ("lafiz", "variant"):
                members.append((j, n, verdict == "variant"))
        if not members:
            continue
        k = Kunye(core=units[i].id)
        k.members[units[i].id] = {"score": 1.0, "how": units[i].how, "method": "lafiz", "core": True,
                                  "excerpt": _excerpt(units[i], [p for sh in core for p in units[i].shingles[sh]])}
        for j, n, variant in sorted(members, key=lambda x: units[x[0]].order):
            u = units[j]
            pos = [p for sh in core if sh in u.shingles for p in u.shingles[sh]]
            k.members[u.id] = {"score": round(n / len(core), 2), "how": u.how, "method": "lafiz",
                               "excerpt": _excerpt(u, pos), **({"variant": "function_word"} if variant else {})}
            is_member.add(j)
            member_of[j] += 1
        is_member.add(i)
        member_of[i] += 1
        kunyeler.append(k)
    stats["seconds"] = round(time.time() - t0)
    log(f"künyeler: {len(kunyeler)}, {stats['seconds']} sn")
    return kunyeler, dict(stats)


def add_pointers(units: list[Unit], kunyeler: list[Kunye]) -> int:
    """E7.3: metinsiz gönderme rivayeti, aynı bâbda önündeki tam metinli rivayetin künyelerine (`method = kitap`)."""
    where: dict[str, list[Kunye]] = defaultdict(list)
    for k in kunyeler:
        for uid in k.members:
            where[uid].append(k)
    added = 0
    prev: Unit | None = None
    for u in units:
        if prev is not None and prev.book == u.book and prev.node == u.node and _is_pointer(u):
            for k in where.get(prev.id, []):
                if u.id not in k.members:
                    k.members[u.id] = {"score": None, "how": u.how, "method": "kitap", "refers_to": prev.id,
                                       "excerpt": " ".join(u.segments)[:EXCERPT]}
                    added += 1
            continue                               # gönderme rivayeti sonrakinin dayanağı olmaz
        prev = u
    return added


def fil_bab(units: list[Unit]) -> dict[str, str]:
    """Tirmizî'nin "وفي الباب عن …" sözü (kendi sözü; rivayetlerle eşlenmez)."""
    out = {}
    for key, hadiths in books():
        if key != "tirmidhi":
            continue
        for h in hadiths:
            text = h.get("text") or ""
            i = text.find("وفي الباب")
            if i < 0:
                continue
            rest = text[i:]
            j = rest.find("قال أبو عيسى", 10)
            out[h["id"]] = (rest[:j] if j > 0 else rest).strip().rstrip(".")[:400]
    return out


# ------------------------------------------------------------------ kimlik kaydı

def load_registry(path: Path = REGISTRY_PATH) -> dict:
    if path.exists():
        return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
    return {"next": 1, "kunye": {}, "aliases": {}, "split_from": {}, "retired": {}}


def save_registry(reg: dict, path: Path = REGISTRY_PATH) -> None:
    data = json.dumps(reg, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    path.write_bytes(gzip.compress(data, mtime=0))


def assign_ids(groups: list[list[str]], reg: dict, sort_key=None) -> tuple[list[str], dict]:
    """Yeni künyelere kimlik: eski kayıtla ortak üyelere göre. `groups` üye listeleri; dönen liste aynı sırada
    kimlikler. Kayıt yerinde güncellenir (yalnız ekler; silinen kimlik yok)."""
    old = {kid: set(m) for kid, m in reg["kunye"].items()}
    by_member: dict[str, list[str]] = defaultdict(list)
    for kid, m in old.items():
        for uid in m:
            by_member[uid].append(kid)
    cand = []
    for gi, g in enumerate(groups):
        c = Counter(kid for uid in g for kid in by_member.get(uid, ()))
        for kid, inter in c.items():
            cand.append((inter, gi, kid))
    cand.sort(key=lambda x: (-x[0], x[1], x[2]))
    ids: list[str | None] = [None] * len(groups)
    taken: set[str] = set()
    best_old: dict[int, str] = {}
    for inter, gi, kid in cand:
        best_old.setdefault(gi, kid)
        if ids[gi] is None and kid not in taken and inter * 2 >= min(len(groups[gi]), len(old[kid])):
            ids[gi] = kid
            taken.add(kid)
    order = sorted(range(len(groups)), key=sort_key) if sort_key else range(len(groups))
    for gi in order:
        if ids[gi] is None:
            ids[gi] = f"kunye/{reg['next']}"
            reg["next"] += 1
            if gi in best_old:                     # bölünmenin küçük parçası
                reg["split_from"][ids[gi]] = best_old[gi]
    new_members = {kid: groups[gi] for gi, kid in enumerate(ids)}
    for kid in old:
        if kid in taken:
            continue
        c = Counter(ids[gi] for gi, g in enumerate(groups) for uid in g if uid in old[kid])
        if c:
            target, n = c.most_common(1)[0]
            if n * 2 >= len(old[kid]):
                reg["aliases"][kid] = target          # birleşti
                continue
        reg["retired"][kid] = sorted(old[kid])        # dağıldı: son üyeleriyle durur
    for kid in list(reg["kunye"]):
        if kid not in new_members:
            del reg["kunye"][kid]
    for kid, m in new_members.items():
        reg["kunye"][kid] = sorted(m)
        reg["aliases"].pop(kid, None)
        reg["retired"].pop(kid, None)
    return ids, reg


# ------------------------------------------------------------------ kurulum

def build(log=print, keep_registry: bool = False) -> dict:
    """`keep_registry`: kimlikler kayda yazılır (yalnız kabul edilen kurulumda; denemede kayda dokunulmaz)."""
    units = load_units()
    log(f"rivayet: {len(units)}")
    kunyeler, stats = cluster(units, log)
    stats["pointers"] = add_pointers(units, kunyeler)
    pos = {u.id: u.order for u in units}
    groups = [sorted(k.members, key=pos.get) for k in kunyeler]
    reg = load_registry() if keep_registry else load_registry(Path("/nonexistent"))
    first = not reg["kunye"]
    ids, reg = assign_ids(groups, reg, sort_key=lambda gi: min(pos[m] for m in groups[gi]))
    if keep_registry:
        save_registry(reg)
    tb = fil_bab(units)
    out = {"meta": {"built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "k": K, "cover": COVER,
                    "min_shared": MIN_SHARED, "df_max": DF_MAX, "first_registry": first, "registry": keep_registry, **stats},
           "kunye": [], "aliases": reg["aliases"], "split_from": reg["split_from"], "retired": reg["retired"],
           "fil_bab": tb}
    api = {u.id: u.api for u in units if u.api is not None}
    for kid, k, g in sorted(zip(ids, kunyeler, groups), key=lambda x: int(x[0].split("/")[1])):
        out["kunye"].append({"id": kid, "core": k.core,
                             "members": [{"id": m, **k.members[m], **({"api": api[m]} if m in api else {})} for m in g]})
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    log(f"{OUT_PATH}: {len(out['kunye'])} künye, gönderme {stats['pointers']}")
    return out


# ------------------------------------------------------------------ rapor

def _bands(ks: list[dict]) -> list[tuple[tuple[float, float], int]]:
    edges = [(0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01)]
    scores = [m["score"] for k in ks for m in k["members"] if m["score"] is not None and m["id"] != k["core"]]
    return [((lo, min(hi, 1.0)), sum(lo <= s < hi for s in scores)) for lo, hi in edges]


def report() -> None:
    data = json.loads(OUT_PATH.read_text(encoding="utf-8"))
    ks = data["kunye"]
    book = lambda uid: uid.split("/")[0]          # noqa: E731
    sizes = Counter(len(k["members"]) for k in ks)
    members = sum(len(k["members"]) for k in ks)
    distinct = len({m["id"] for k in ks for m in k["members"]})
    cross = sum(len({book(m["id"]) for m in k["members"]}) > 1 for k in ks)
    hows = Counter(m["how"] for k in ks for m in k["members"])
    methods = Counter(m["method"] for k in ks for m in k["members"])
    multi = Counter(Counter(m["id"] for k in ks for m in k["members"]).values())
    big = sorted(ks, key=lambda k: -len(k["members"]))
    lines = ["# E7.2 Künyeler: rapor", "",
             f"Üretildi: `uv run python -m risale_mcp.rivayet_kunye rapor` ({data['meta']['built_at']}). Kurallar modülün "
             f"başında. Ayar: dizi {data['meta']['k']} kelime, kapsama {data['meta']['cover']}, en az "
             f"{data['meta']['min_shared']} ortak dizi, dizinin en çok {data['meta']['df_max']} rivayette geçmesi.", "",
             f"- **Künye:** {len(ks)}; üyelik {members}, künyeye giren rivayet {distinct}; kitaplar arası künye {cross} "
             f"(%{100 * cross / max(len(ks), 1):.0f}).",
             f"- **Üyenin ayrımı:** " + ", ".join(f"{h} {n}" for h, n in hows.most_common()) + ".",
             f"- **Yöntem:** " + ", ".join(f"{h} {n}" for h, n in methods.most_common())
             + " (kitap: metinsiz \"بمثله / نحوه\" rivayeti önündekine).",
             f"- **Birden çok künyedeki rivayet:** " + ", ".join(f"{c} künyede {n}" for c, n in sorted(multi.items()) if c > 1)
             + ".",
             f"- **Tirmizî'nin \"وفي الباب\" sözü:** {len(data['fil_bab'])} rivayette.",
             f"- **Kısa sözde tek işlev kelimesi farkıyla üye** (B19.1): "
             f"{sum(1 for k in ks for m in k['members'] if m.get('variant'))}.",
             "- **Üyenin puanı** (çekirdeğin dizilerinden üyede bulunan pay; eşik yükselirse alttaki dilimler düşer): "
             + ", ".join(f"{lo:.1f}–{hi:.1f}: {n}" for (lo, hi), n in _bands(ks)) + ".", "",
             "| Boyut | Künye |", "|---|---:|"]
    for lo, hi in ((2, 2), (3, 3), (4, 5), (6, 10), (11, 20), (21, 60), (61, 10 ** 6)):
        n = sum(v for s, v in sizes.items() if lo <= s <= hi)
        lines.append(f"| {lo}{'' if lo == hi else ('+' if hi > 10 ** 5 else f'–{hi}')} | {n} |")
    lines += ["", f"## En büyük 20 künye (>{BIG} rivayet elle bakılır)", ""]
    for k in big[:20]:
        core = next(m for m in k["members"] if m["id"] == k["core"])
        books_ = Counter(book(m["id"]) for m in k["members"])
        lines.append(f"- `{k['id']}` {len(k['members'])} rivayet, çekirdek `{k['core']}`: «{core['excerpt'][:120]}» — "
                     + ", ".join(f"{b} {n}" for b, n in books_.most_common(6)))
    (INTERIM_DIR / "hadis" / "e7-kunye.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # örneklem: 40 künye, boyuta göre katmanlı; her üyenin ortak lafzı
    random.seed(12)
    pools = [[k for k in ks if len(k["members"]) == 2], [k for k in ks if 3 <= len(k["members"]) <= 5],
             [k for k in ks if 6 <= len(k["members"]) <= 20], [k for k in ks if len(k["members"]) > 20]]
    picks = []
    for pool, n in zip(pools, (14, 14, 8, 4)):
        picks += random.sample(pool, min(n, len(pool)))
    s = ["# E7.2 Künyeler: okuma örneklemi (40)", "",
         "Her künyede çekirdek önce (★), sonra üyeler kitap sırasıyla; puan çekirdeğin dizilerinden üyede bulunan pay. "
         "Soru: bu rivayetler aynı hadisin rivayetleri mi? Her künyenin altına ✓ (hepsi aynı hadis), ✗ (en az biri "
         "başka hadis: hangisi) yazın. Eşik bu okumadan sonra konacak.", ""]
    for n, k in enumerate(picks, 1):
        s.append(f"## {n}. `{k['id']}` ({len(k['members'])} rivayet)")
        shown = [m for m in k["members"] if m["id"] == k["core"]] + [m for m in k["members"] if m["id"] != k["core"]]
        for m in shown[:12]:
            tag = "★" if m["id"] == k["core"] else (f"{m['score']}" if m["score"] is not None else "kitap")
            note = " (senedi ayrılmadı)" if m["how"] == "yok" else ""
            s.append(f"- {tag} `{m['id']}`{note}: {m['excerpt']}")
        if len(shown) > 12:
            s.append(f"- … {len(shown) - 12} rivayet daha")
        s += ["", "Karar: ", ""]
    (INTERIM_DIR / "hadis" / "e7-kunye-orneklem.md").write_text("\n".join(s) + "\n", encoding="utf-8")
    print(INTERIM_DIR / "hadis" / "e7-kunye.md")


def main() -> None:
    cmd = sys.argv[1:2]
    if cmd == ["build"]:
        build(keep_registry="--kayit" in sys.argv)
    elif cmd == ["rapor"]:
        report()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
