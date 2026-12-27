"""S21: kaynağın Arapça cümlelerinin yapay zekâ tercümesi (sohbetin Kaynaklar paneli ve okuma platformu).

Kullanıcının kararları (2026-11-30, `PLANLAR.md` S21):

- **Okuyucu bir yer seçer, "Türkçesi" der.** Birim cümledir: seçim cümle sınırına genişler, bir istekte en çok
  `MAX_SENTENCES` ardışık cümle (atıf aralığıyla aynı) ve `MAX_CHARS` karakter. Sunucu metni **kimlikten** alır
  (`source`), okuyucudan metin almaz: genel bir çeviri servisi olmaz, çevrilen her şey kütüphanenin metnidir.
- **Tercüme modelindir ve damgalıdır** ("Yapay zekâ tercümesi"); yayımlanmış tercüme değildir, müellife mal edilmez,
  cevaplarda kaynak diye kullanılmaz. Risale'nin Arapça eserlerinde önce yayımlanmış Türkçesi gösterilir
  (`published`: paralel bölüm, `COUNTERPARTS`).
- **Model bağlamı görür:** seçilen cümlelerin önündeki ve ardındaki iki cümle, yalnız anlamak için (çevrilmez).
  Cevap numaralı satırlardır ("[1] …"): cümle başına bir tercüme, sayısı tutmazsa hata (cümleler kaymasın).
- **Önbellek cümle başınadır** (`translations` tablosu, sohbetin veritabanı): anahtar kütüphane, kimlik, metnin
  özeti, istem sürümü ve model. Aynı cümle bir kez çevrilir, ikinci okuyucuya aynı gelir; önbellekten gelen hak
  düşürmez. Kişiye bağlı değildir (kimin istediği saklanmaz). **Okuyucu Türkçeyi açtıysa** (tarayıcıda tutulan anahtar)
  önbellekteki tercümeler kendiliğinden gelir (kullanıcının kararı, 2026-11-30): sohbette metinle birlikte
  (`api/metin?tr=1`, `ready`), platformda ayrı okuma ucuyla (`stored`; metnin özetini tarayıcı karşılaştırır).
- **Sınır:** günlük hak modelin çevirdiği cümle sayısıdır (`usage` tablosunda `outcome = 'tercume'`, `sources` =
  çevrilen cümle). Hesap, hesapsız (düşük; kullanıcının kararı) ve okuma platformu ayrı (`TranslationLimits`);
  maliyet sohbetin günlük ve aylık bütçesine, hesapsızınki hesapsızların payına girer. Kişi başına aynı anda tek istek.

- **İngilizce sayfa** (S13.20): tercüme İngilizceye yapılır (`SYSTEM_EN`), önbellekte ayrı istem sürümüyle
  (`version()`: "t1-en"), damgası "AI translation". Okuma platformu Türkçedir.
- **İngilizce sayfada Türkçe metin de** (S13.20, kullanıcının isteği 2026-12-14: "Risale-i Nur alıntılarına da diğer
  kaynaklara olduğu gibi yapay zekâ tercümesi"): panelin her cümlesi çevrilebilir (`translatable`), Risale'nin ve
  Elmalılı'nın Türkçesi dahil. Seçimde Türkçe cümle varsa istem `SYSTEM_EN_TURKISH`'tir (Risale'nin dili, içindeki
  Arapça ibareler, yayımlanmış tercüme ezberden yazılmaz). Türkçe sayfada yalnız Arapça cümleler.
- **Model** `SOHBET_TERCUME_MODEL` (varsayılan `MODEL`, Haiku 5.5 OpenRouter'dan, düşük çaba). Düğme ne çevireceğini söyler; "Türkçesini
  gizle" kapatır.
- **Okuma platformu:** isteği `read.`/`lab.ayinedar.org/api/tercume[/hazir]` → Caddy → sohbet servisinin
  `/okuma/api/tercume[/hazir]`'ı, oturum girişin çereziyle (`site_auth.db`); platformun tefsir dosyaları cümle
  kimliklidir (`scripts/oku-veri.py` `slim_ids`, `veri/t2/`). Tarayıcı denemeleri `scripts/sohbet-tercume-dene.py`,
  `scripts/oku-tercume-dene.py`; yan yana ölçü sayfası `data/interim/tercume/`.
    uv run --extra sohbet python -m risale_mcp.tercume cevir <kütüphane> <kimlik…> [--model …]   # terminalden (önbelleksiz)
    uv run --extra sohbet python -m risale_mcp.tercume olc [--set tests/golden/tercume_seti.json] [--model a,b]
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

PROMPT_VERSION = "t1"
# S21.4: ölçüde (28 parça) iki model de hatasızdı; Sonnet biraz daha isabetli (senet, terimler), istek başına ≈1 sent,
# Haiku ≈0,1 sent. Kullanıcının kararı (2026-11-30): Haiku; fark maliyete değmez, tercüme zaten "yapay zekâ
# tercümesi" diye damgalı, hata payı göze alınır (`SOHBET_TERCUME_MODEL` ile değişir).
# B25 (kullanıcının isteği, 2026-12-27): aynı Haiku OpenRouter'dan (`saglayici.py`), Anthropic anahtarı kullanılmaz.
MODEL = "or-haiku"
MAX_SENTENCES = 8             # bir istekte en çok cümle (atıf aralığıyla aynı)
MAX_CHARS = 6000              # bir istekte çevrilecek en çok karakter (noktalaması seyrek baskılarda cümle uzun)
MAX_ONE = 12000               # tek başına çevrilebilecek en uzun cümle
MAX_LOOKUP = 3000             # önbellekten bir seferde sorulan en çok kimlik (platformda bir tefsir birimi)
CONTEXT_CHARS = 1500          # bağlamın her yanı, karakter
MAX_TOKENS = 12000
# Düşük çaba: model düşünme adımını atlar. Taberî'nin 8 cümlesinde (2026-11-30) varsayılan 16–24 sn ve 3.200–3.800
# çıktı tokeni, düşük çaba ≈7,7 sn ve ≈1.200 token; tercüme düz bir iş, uzun düşünme gerekmiyor.
EFFORT = "low"
LIBRARIES = ("risale", "tefsir", "hadis", "klasik")
LABEL = "Yapay zekâ tercümesi"
NOTE = "Yapay zekâ tercümesidir, yayımlanmış bir tercüme değildir. Müellife ve mütercimlere mal edilmez."
# S13.20: İngilizce sayfada tercüme İngilizceye yapılır; önbellekte ayrı istem sürümüyle (`version()`) durur
LABEL_EN = "AI translation"
NOTE_EN = "This is an AI translation, not a published one. It is not to be attributed to the author or the translators."


def version() -> str:
    """Önbelleğin istem sürümü, sayfanın diliyle: Türkçe "t1", İngilizce "t1-en"."""
    from risale_mcp import dil
    return PROMPT_VERSION + ("-en" if dil.en() else "")


def label() -> str:
    from risale_mcp.dil import L
    return L(LABEL, LABEL_EN)
OUTCOME = "tercume"
ID = re.compile(r"^[a-z0-9][a-z0-9_.:/-]{0,200}(#isnad|#note)?$")

# Risale'nin Arapça eserleri ve yayımlanmış Türkçeleri: bölüm kimlikleri paraleldir (CLAUDE.md › Aslı Arapça eserler)
COUNTERPARTS = {"isaratul-icaz-arabi": "isaratul-icaz", "el-mesnevi-el-arabi": "mesnevi-i-nuriye",
                "talikat-arabi": "talikat", "hutbe-i-samiye-arabi": "hutbe-i-samiye"}

_ARABIC = re.compile(r"[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")


def arabic(text: str) -> bool:
    """Cümle çoğunlukla Arapça mı (Türkçe cümle içindeki Arapça parçanın meali zaten var: nâşirin meali)."""
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(1 for c in letters if _ARABIC.match(c)) / len(letters) >= 0.5


def translatable(text: str) -> bool:
    """Panelde çevrilebilir cümle: Türkçe sayfada Arapça olan, İngilizce sayfada her cümle (Türkçe metin de)."""
    from risale_mcp import dil
    return bool(text and text.strip()) and (dil.en() or arabic(text))


def shown(text: str) -> str:
    """Okuyucuya giden tercüme: noktalı virgül virgül olur (kullanıcının kuralı: okuyucuya giden Türkçe metinde noktalı
    virgül yok; istem söylüyor ama model yine de kullanabiliyor). Önbellekteki metin değişmez."""
    return re.sub(r"\s*;\s*", ", ", text)


def digest(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def _L(tr: str, en: str) -> str:
    from risale_mcp.dil import L
    return L(tr, en)


class TranslationError(Exception):
    """Okuyucuya gösterilecek ileti; `limit`: hak ya da bütçe doldu, `signup`: hesapsız okuyucu hesap açarak sürer."""

    def __init__(self, message: str, limit: bool = False, signup: bool = False) -> None:
        super().__init__(message)
        self.limit, self.signup = limit, signup


# ---------------------------------------------------------------- istem

SYSTEM = """\
You translate passages of classical Arabic works into Turkish for readers who do not know Arabic: works of Qur'anic \
exegesis, hadith collections, kalam, legal theory, rhetoric, Sufism and the Prophet's life, and the works Bediüzzaman \
Said Nursî wrote in Arabic. The reader sees your translation under each Arabic sentence, labelled as an AI \
translation, next to the original.

- Translate every numbered sentence completely and faithfully, in order: do not summarize, skip, comment or explain. \
Translate only the numbered sentences; the context around them is there only to help you understand them.
- Write plain, correct, present-day Turkish that a careful reader can follow, keeping the course of the argument \
(conditions, objections and answers: "Denirse ki …", "Cevap: …").
- Where Turkish needs a word the Arabic leaves implicit, add it in square brackets [ ].
- Qur'anic verses and hadiths quoted in a sentence: translate them in their place, in quotation marks, and only \
as far as the text quotes them: never complete a verse or a hadith from memory.
- Names in their usual Turkish spelling (İbn Abbâs, Ebû Hüreyre, Taberî); honorifics in their usual Turkish form \
(s.a.v., r.a., a.s.). Chains of narrators plainly: "… bize anlattı, o da …'dan rivayet etti".
- Terms of the sciences as Turkish scholarship uses them (tevhid, ihlâs, istiare, mecaz-ı mürsel, kıyas, illet); \
add a short gloss in parentheses only where a reader would otherwise not understand.
- If a sentence is cut off, garbled or its reading uncertain, translate what is there and put "(?)" after the \
uncertain part. Never add text that is not there.
- Do not use semicolons.

Answer with the translations only, each on its own line starting with the sentence's number in square brackets, \
in order: "[1] …", "[2] …". Write nothing else."""

SYSTEM_EN = """\
You translate passages of classical Arabic works into English for readers who do not know Arabic: works of Qur'anic \
exegesis, hadith collections, kalam, legal theory, rhetoric, Sufism and the Prophet's life, and the works Bediüzzaman \
Said Nursî wrote in Arabic. The reader sees your translation under each Arabic sentence, labelled as an AI \
translation, next to the original.

- Translate every numbered sentence completely and faithfully, in order: do not summarize, skip, comment or explain. \
Translate only the numbered sentences; the context around them is there only to help you understand them.
- Write plain, correct, present-day English that a careful reader can follow, keeping the course of the argument \
(conditions, objections and answers: "If it is said …", "The answer: …").
- Where English needs a word the Arabic leaves implicit, add it in square brackets [ ].
- Qur'anic verses and hadiths quoted in a sentence: translate them in their place, in quotation marks, and only \
as far as the text quotes them: never complete a verse or a hadith from memory.
- Names in a usual English transliteration (Ibn 'Abbas, Abu Hurayra, al-Tabari); honorifics in their usual English \
form (peace be upon him, may God be pleased with him). Chains of narrators plainly: "… told us, from …".
- Terms of the sciences in transliteration where English scholarship keeps them (tawhid, ikhlas, isti'ara, qiyas, \
'illa), with a short gloss in parentheses only where a reader would otherwise not understand.
- If a sentence is cut off, garbled or its reading uncertain, translate what is there and put "(?)" after the \
uncertain part. Never add text that is not there.
- Do not use semicolons.

Answer with the translations only, each on its own line starting with the sentence's number in square brackets, \
in order: "[1] …", "[2] …". Write nothing else."""

SYSTEM_EN_TURKISH = """\
You translate passages into English for readers who do not know Turkish: mostly the Risale-i Nur of Bediüzzaman \
Said Nursî, written in the Turkish of the late Ottoman and early Republican period, rich in Arabic and Persian \
words, and some modern Turkish works on the Qur'an. A passage may also hold sentences in Arabic. The reader sees \
your translation under each sentence, labelled as an AI translation, next to the original.

- Translate every numbered sentence completely and faithfully, in order: do not summarize, skip, comment or explain. \
Translate only the numbered sentences; the context around them is there only to help you understand them.
- Translate afresh from the text. Never reproduce a published translation from memory.
- Write plain, correct, present-day English that a careful reader can follow, keeping the course of the argument \
(comparisons, objections and answers: "If you say …", "The answer: …") and the author's address to the reader \
("O my soul!", "Know that …").
- Where English needs a word the Turkish leaves implicit, add it in square brackets [ ].
- Arabic inside a sentence (a verse, a hadith, a prayer, a phrase): translate it in its place, in quotation marks, \
and only as far as the text quotes it: never complete a verse or a hadith from memory. A sentence wholly in Arabic \
is translated the same way.
- Names in a usual English form (Ibn 'Abbas, the Prophet Muhammad, peace be upon him). Key terms of the Risale-i \
Nur in transliteration where English readers keep them (iman, tawhid, the Divine Names), with a short gloss in \
parentheses only where a reader would otherwise not understand.
- If a sentence is cut off, garbled or its reading uncertain, translate what is there and put "(?)" after the \
uncertain part. Never add text that is not there.
- Do not use semicolons.

Answer with the translations only, each on its own line starting with the sentence's number in square brackets, \
in order: "[1] …", "[2] …". Write nothing else."""

NUMBERED = re.compile(r"^\s*\[(\d+)\]\s*", re.M)


def _clip(texts: list[str], limit: int, tail: bool) -> str:
    """Bağlamın seçime yakın kısmı (önde son cümleler, arkada ilk cümleler)."""
    out, size = [], 0
    for text in (reversed(texts) if tail else texts):
        if size + len(text) > limit:
            break
        out.append(text)
        size += len(text)
    return " ".join(reversed(out) if tail else out)


def prompt(where: str, before: list[str], chosen: list[str], after: list[str]) -> str:
    lines = [f"Work and section: {where}" if where else "", ""]
    if (b := _clip(before, CONTEXT_CHARS, True)):
        lines += ["Context before (do not translate):", b, ""]
    lines.append("Translate these sentences:")
    lines += [f"[{i}] {text}" for i, text in enumerate(chosen, 1)]
    if (a := _clip(after, CONTEXT_CHARS, False)):
        lines += ["", "Context after (do not translate):", a]
    return "\n".join(lines).strip()


def system(english: bool, chosen: list[str]) -> str:
    """İstem: Türkçe sayfada `SYSTEM`; İngilizcede seçimde Türkçe cümle varsa `SYSTEM_EN_TURKISH`, yoksa `SYSTEM_EN`."""
    if not english:
        return SYSTEM
    return SYSTEM_EN if all(arabic(t) for t in chosen) else SYSTEM_EN_TURKISH


async def call_model(client, model: str, where: str, before: list[str], chosen: list[str], after: list[str],
                     english: bool = False):
    """Tek model çağrısı: (tercümeler, usage). Cevap numaralı satırlardır ("[1] …"); her numara bir kez ve sayı tam
    olmalı, yoksa `TranslationError` (cümleler kaymasın). Zorunlu araç çağrısı kullanılmaz: Sonnet 5.5 desteklemiyor."""
    response = await client.messages.create(
        model=model, max_tokens=MAX_TOKENS, system=system(english, chosen), output_config={"effort": EFFORT},
        messages=[{"role": "user", "content": prompt(where, before, chosen, after)}])
    text = "".join(getattr(b, "text", "") for b in response.content if getattr(b, "type", None) == "text")
    marks = list(NUMBERED.finditer(text))
    got: dict[int, str] = {}
    for i, m in enumerate(marks):
        n = int(m.group(1))
        body = text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)].strip()
        if n in got or not 1 <= n <= len(chosen) or not body:
            raise TranslationError(_L("Tercüme tamamlanamadı, biraz sonra yeniden deneyin.",
                                      "The translation could not be completed. Please try again shortly."))
        got[n] = " ".join(body.split())
    if len(got) != len(chosen):
        raise TranslationError(_L("Tercüme tamamlanamadı, biraz sonra yeniden deneyin.",
                                  "The translation could not be completed. Please try again shortly."))
    return [got[i] for i in range(1, len(chosen) + 1)], response.usage


# ---------------------------------------------------------------- metin

def _run(ids: list[str]) -> str | None:
    """Kimlikler tek bölümde ve en çok `MAX_SENTENCES` cümlelik bir aralıktaysa aralık (`…/c010..c015`), değilse None
    (konunun geçtiği yerlerde seçilen cümleler ardışık olmayabilir)."""
    pattern = re.compile(r"^(.*)/([cp])(\d{3,})$")          # A6: tefsirin parçası `…/p012`
    found = [pattern.match(i) for i in ids]
    if not all(found) or len({(m.group(1), m.group(2)) for m in found}) != 1:
        return ids[0] if len(ids) == 1 else None
    numbers = [int(m.group(3)) for m in found]
    lo, hi = min(numbers), max(numbers)
    if hi - lo + 1 > MAX_SENTENCES:
        return None
    stem, L = found[0].group(1), found[0].group(2)
    return f"{stem}/{L}{lo:03d}" if lo == hi else f"{stem}/{L}{lo:03d}..{L}{hi:03d}"


async def _passage(chat, lib: str, ident: str, context: int) -> dict:
    if lib == "risale":
        return await asyncio.to_thread(chat.library.passage, ident, context)
    if lib not in chat.libraries.available():
        raise TranslationError(_L("Bu kütüphane şu an açık değil.", "This library is not open now."))
    body, error = await chat.libraries.call(lib, "get_passage", {"id": ident, "context": context})
    if error:
        raise LookupError(ident)
    return json.loads(body)


async def source(chat, lib: str, ids: list[str]) -> dict:
    """Seçimin cümleleri ve çevresi (`section_ref`, `sentences`: id, text). Ardışık seçimde bölümün çevresiyle tek
    okuma; dağınık seçimde (konunun geçtiği yerler) her cümle ayrı, çevresiz. Risale süreç içinden, öbür kütüphaneler
    araçlarından (`Kutuphaneler`)."""
    if lib == "hadis":
        base = ids[0].split("#", 1)[0]
        if any(i.split("#", 1)[0] != base for i in ids):
            raise TranslationError(_L("Seçim tek rivayette olmalı.", "The selection must be within one report."))
        return await chat.libraries.text("hadis", base)
    if (ident := _run(ids)) is not None:
        passage = await _passage(chat, lib, ident, 2)
        return {"section_ref": passage.get("section_ref"),
                "sentences": [{"id": s["id"], "text": s["text"]} for s in passage.get("sentences", [])]}
    sentences, ref = [], None
    for i in ids:
        passage = await _passage(chat, lib, i, 0)
        ref = ref or passage.get("section_ref")
        sentences += [{"id": s["id"], "text": s["text"]} for s in passage.get("sentences", []) if s["id"] == i]
    return {"section_ref": ref, "sentences": sentences, "scattered": True}


def published(checker, section_or_id: str) -> dict | None:
    """Risale'nin Arapça eserinde yayımlanmış Türkçesi: paralel bölümün kimliği ve yolu (yoksa üst bölümü)."""
    work, _, rest = section_or_id.partition("/")
    turkish = COUNTERPARTS.get(work)
    if not turkish or not rest:
        return None
    checker.refresh()
    parts = [x for x in re.sub(r"(^|/)[cp]\d{3,}(/[hs]\d+/c\d{3})?$", "", rest).split("/") if x]
    while True:
        node = checker.nodes.get("/".join([turkish, *parts]))
        if node is not None:
            return {"id": node.id, "ref": node.ref}
        if not parts:
            return None
        parts.pop()


# ---------------------------------------------------------------- sınır

@dataclass(frozen=True)
class TranslationLimits:
    """Günlük, modelin çevirdiği cümle (önbellekten gelen sayılmaz). Kullanıcının kararı (2026-11-30): hesapsıza düşük."""
    account: int = 60
    guest: int = 12
    reader: int = 150          # okuma platformunun davetli okuyucusu

    @classmethod
    def from_env(cls) -> "TranslationLimits":
        d = cls()
        return cls(account=int(os.environ.get("SOHBET_TERCUME", d.account)),
                   guest=int(os.environ.get("SOHBET_TERCUME_MISAFIR", d.guest)),
                   reader=int(os.environ.get("SOHBET_TERCUME_OKUMA", d.reader)))


GUEST_PREFIX, READER_PREFIX = "misafir:", "okuma:"


def reader_key(email: str) -> str:
    """Okuma platformunun hesabı sohbetin veritabanına adıyla girmez: özetiyle."""
    return READER_PREFIX + hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]


def translated_today(store, who: str, now: float | None = None) -> int:
    from risale_mcp.sohbet import _starts
    day, _ = _starts(time.time() if now is None else now)
    return store._run("SELECT COALESCE(SUM(sources), 0) FROM usage WHERE email = ? AND ts >= ? AND outcome = ?",
                      (who, day, OUTCOME))[0][0]


def allowance(who: str, limits: TranslationLimits, unlimited: frozenset = frozenset()) -> int | None:
    if who in unlimited:
        return None
    if who.startswith(GUEST_PREFIX):
        return limits.guest
    if who.startswith(READER_PREFIX):
        return limits.reader
    return limits.account


def refusal(store, who: str, need: int, limits: TranslationLimits, budget, unlimited=frozenset(),
            now: float | None = None) -> str | None:
    """`need` cümle çevrilemiyorsa ileti. `budget`: sohbetin `Limits`'i (günlük, aylık ve hesapsız payı)."""
    from risale_mcp.sohbet import guest_spent, spent
    today, month = spent(store, now)
    if month >= budget.monthly or today >= budget.daily:
        return _L("Bugünlük tercüme yapılamıyor, yarın yeniden deneyin.", "No more translations can be made today. Please try again tomorrow.")
    guest = who.startswith(GUEST_PREFIX)
    if guest and guest_spent(store, now) >= budget.guest_daily:
        return _L("Hesap açmadan bugün yapılabilecek tercümeler doldu. Hesap açarak devam edebilirsiniz.", "The translations you can have today without an account are used up. Open an account to continue.")
    allowed = allowance(who, limits, unlimited)
    if allowed is not None and translated_today(store, who, now) + need > allowed:
        if guest:
            return _L("Hesap açmadan bugün yapılabilecek tercümeler doldu. Hesap açarak devam edebilirsiniz.", "The translations you can have today without an account are used up. Open an account to continue.")
        left = max(0, allowed - translated_today(store, who, now))
        return (_L("Bugünlük tercüme hakkınız doldu, yarın yeniden deneyebilirsiniz.", "Your translations for today are used up. You can try again tomorrow.") if not left else
                _L(f"Bugün {left} cümle daha çevirebilirsiniz, daha kısa bir yer seçin.",
                   f"You can translate {left} more sentences today. Choose a shorter passage."))
    return None


# ---------------------------------------------------------------- tercüme

class Translator:
    def __init__(self, chat, store, model: str | None = None, limits: TranslationLimits | None = None) -> None:
        self.chat = chat
        self.store = store
        self.model = model or os.environ.get("SOHBET_TERCUME_MODEL") or MODEL
        self.limits = limits or TranslationLimits.from_env()
        self.busy: set[str] = set()

    def cached(self, lib: str, rows: list[dict]) -> dict[str, str]:
        out = {}
        for s in rows:
            hit = self.store._run("SELECT text FROM translations WHERE lib = ? AND id = ? AND hash = ? AND version = ? "
                                  "AND model = ?", (lib, s["id"], digest(s["text"]), version(), self.model))
            if hit:
                out[s["id"]] = hit[0][0]
        return out

    def stored(self, lib: str, ids: list[str]) -> dict[str, tuple[str, str]]:
        """Önbellekteki tercümeler (bu istem sürümü ve modelle): kimlik -> (metnin özeti, tercüme). Metin değişmişse
        özet tutmaz: karşılaştırmayı çağıran yapar (sohbet sunucuda, platform tarayıcıda)."""
        out: dict[str, tuple[str, str, float]] = {}
        ids = [i for i in ids if isinstance(i, str) and ID.match(i)][:MAX_LOOKUP]
        for k in range(0, len(ids), 500):
            chunk = ids[k:k + 500]
            for row in self.store._run(
                    f"SELECT id, hash, text, ts FROM translations WHERE lib = ? AND version = ? AND model = ? "
                    f"AND id IN ({','.join('?' * len(chunk))})", (lib, version(), self.model, *chunk)):
                if row[0] not in out or row[3] > out[row[0]][2]:
                    out[row[0]] = (row[1], row[2], row[3])
        return {i: (h, t) for i, (h, t, _) in out.items()}

    def ready(self, lib: str, sentences: list[dict]) -> dict[str, str]:
        """Panelin cümlelerinden önbellekte tercümesi olanlar (metnin özeti tutanlar): kimlik -> tercüme."""
        if lib not in LIBRARIES:
            return {}
        rows = [s for s in sentences if s.get("id") and translatable(s.get("text") or "")]
        found = self.stored(lib, [s["id"] for s in rows])
        return {s["id"]: shown(found[s["id"]][1]) for s in rows
                if s["id"] in found and found[s["id"]][0] == digest(s["text"])}

    async def translate(self, who: str, lib: str, ids: list[str], budget, unlimited=frozenset()) -> dict:
        """Okuyucunun seçtiği cümlelerin tercümesi: {translations: [{id, text}], label, note, published?}."""
        if lib not in LIBRARIES:
            raise TranslationError(_L("Bilinmeyen kütüphane.", "Unknown library."))
        ids = [i for i in ids if isinstance(i, str)]
        if not ids or len(ids) > MAX_SENTENCES or not all(ID.match(i) for i in ids):
            raise TranslationError(_L(f"Bir seferde en çok {MAX_SENTENCES} cümle çevrilir.",
                                      f"At most {MAX_SENTENCES} sentences are translated at once."))
        try:
            passage = await source(self.chat, lib, ids)
        except TranslationError:
            raise
        except Exception as e:
            raise TranslationError(_L("Bu yerin metni bulunamadı.", "The text of this place was not found.")) from e
        sentences = passage["sentences"]
        order = [s["id"] for s in sentences]
        if not all(i in order for i in ids):
            raise TranslationError(_L("Seçilen cümleler bu yerde bulunamadı.", "The selected sentences were not found in this place."))
        wanted = set(ids)
        chosen = [s for s in sentences if s["id"] in wanted and translatable(s["text"])]
        if not chosen:
            raise TranslationError(_L("Seçilen yerde Arapça cümle yok.", "There is no sentence to translate in the selection."))
        lo, hi = order.index(chosen[0]["id"]), order.index(chosen[-1]["id"])
        if passage.get("scattered"):
            lo, hi = 0, len(sentences) - 1          # dağınık seçimde bağlam yok
        hits = self.cached(lib, chosen)
        # Uzun cümlelerde sınıra sığan ilk cümleler çevrilir, kalanı sonraki istekte (`partial`); tek cümle tek
        # başına `MAX_ONE`'ı aşarsa çevrilmez
        size, keep = 0, []
        for s in chosen:
            cost = 0 if s["id"] in hits else len(s["text"])
            if keep and size + cost > MAX_CHARS:
                break
            keep.append(s)
            size += cost
        partial = len(keep) < len(chosen)
        chosen = keep
        if len(chosen) == 1 and chosen[0]["id"] not in hits and len(chosen[0]["text"]) > MAX_ONE:
            raise TranslationError(_L("Bu cümle bir seferde çevrilemeyecek kadar uzun.", "This sentence is too long to translate at once."))
        fresh = [s for s in chosen if s["id"] not in hits]
        if fresh:
            if message := refusal(self.store, who, len(fresh), self.limits, budget, unlimited):
                raise TranslationError(message, limit=True, signup=who.startswith(GUEST_PREFIX))
            if who in self.busy:
                raise TranslationError(_L("Önceki tercüme sürüyor.", "The previous translation is still running."))
            self.busy.add(who)
            try:
                await self._fresh(who, lib, passage, sentences, lo, hi, fresh, hits)
            finally:
                self.busy.discard(who)
        out = {"translations": [{"id": s["id"], "text": shown(hits[s["id"]])} for s in chosen],
               "label": label(), "note": _L(NOTE, NOTE_EN), "section_ref": passage.get("section_ref"), "partial": partial}
        if lib == "risale" and (pub := published(self.chat.checker, chosen[0]["id"])):
            out["published"] = pub
        return out

    async def _fresh(self, who, lib, passage, sentences, lo, hi, fresh, hits) -> None:
        from risale_mcp.sohbet import Tally
        start, tally, outcome = time.time(), Tally(), "error"
        try:
            texts, usage = await call_model(self.chat.client_for(self.model), self.model, passage.get("section_ref") or "",
                                            [s["text"] for s in sentences[:lo]], [s["text"] for s in fresh],
                                            [s["text"] for s in sentences[hi + 1:]], english=version().endswith("-en"))
            tally.add(self.model, usage)
            now = time.time()
            for s, text in zip(fresh, texts):
                hits[s["id"]] = text
                self.store._run("INSERT OR REPLACE INTO translations (lib, id, hash, version, model, text, ts) "
                                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                                (lib, s["id"], digest(s["text"]), version(), self.model, text, now))
            outcome = OUTCOME
        except TranslationError:
            raise
        except Exception as e:
            import logging
            logging.warning("tercume: %s: %s", type(e).__name__, e)
            raise TranslationError(_L("Tercüme şu an yapılamadı, biraz sonra yeniden deneyin.", "The translation could not be made now. Please try again shortly.")) from e
        finally:
            row = {"ts": time.time(), "email": who, "model": self.model, "rounds": tally.rounds, "tools": 0,
                   "input": tally.input, "output": tally.output, "cache_write": tally.cache_write,
                   "cache_read": tally.cache_read, "cost": round(tally.cost, 6),
                   "seconds": round(time.time() - start, 2),
                   "sources": len(fresh) if outcome == OUTCOME else 0, "outcome": outcome}
            self.store._run(f"INSERT INTO usage ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",
                            tuple(row.values()))


# ---------------------------------------------------------------- komutlar (geliştirme ve ölçü, S21.4)

SET = Path(__file__).resolve().parents[2] / "tests" / "golden" / "tercume_seti.json"
OUT = Path(__file__).resolve().parents[2] / "data" / "interim" / "tercume"


def _chat():
    from risale_mcp.env import load_env
    load_env()
    from risale_mcp.sohbet import Chat, Settings, _client, _library
    return Chat(_library(), _client(), settings=Settings.from_env())


async def _once(chat, model: str, lib: str, ids: list[str]) -> dict:
    """Önbelleksiz tek tercüme (ölçü): seçimin cümleleri, tercümeleri, maliyet ve süre."""
    from risale_mcp.sohbet import cost
    passage = await source(chat, lib, ids)
    sentences = passage["sentences"]
    order = [s["id"] for s in sentences]
    lo, hi = order.index(ids[0]), order.index(ids[-1])
    if len(ids) == 2 and lo < hi:               # ölçü setinde iki kimlik aralığın iki ucudur
        ids = order[lo:hi + 1]
    chosen = [s for s in sentences if s["id"] in set(ids) and translatable(s["text"])]
    start = time.time()
    texts, usage = await call_model(chat.client_for(model), model, passage.get("section_ref") or "",
                                    [s["text"] for s in sentences[:lo]], [s["text"] for s in chosen],
                                    [s["text"] for s in sentences[hi + 1:]], english=version().endswith("-en"))
    return {"section_ref": passage.get("section_ref"), "sentences": chosen, "texts": texts,
            "cost": cost(model, usage), "seconds": round(time.time() - start, 1)}


def _report(items: list[dict], models: list[str], results: dict) -> str:
    """Yan yana okuma sayfası (HTML): her parça için Arapça ve her modelin tercümesi."""
    import html
    esc = html.escape
    rows = []
    for i, item in enumerate(items):
        first = next((results[m][i] for m in models if not isinstance(results[m][i], str)), None)
        rows.append(f"<h2>{i + 1}. {esc(item.get('ad') or '')}</h2>"
                    f"<p class='yol'>{esc((first or {}).get('section_ref') or item['ids'][0])}</p>")
        if item.get("beklenen"):          # K7.3 (B18): bilinen anlam hatasının doğru okuması, yan yana okuma için
            rows.append(f"<p class='yol'>Beklenen: {esc(item['beklenen'])}</p>")
        if first is None:
            rows.append(f"<p class='hata'>{esc(results[models[0]][i])}</p>")
            continue
        for k, s in enumerate(first["sentences"]):
            cells = []
            for m in models:
                r = results[m][i]
                cells.append(f"<td><div class='m'>{esc(m)}</div>{esc(r if isinstance(r, str) else r['texts'][k])}</td>")
            rows.append(f"<p class='ar' dir='rtl'>{esc(s['text'])}</p><table><tr>{''.join(cells)}</tr></table>")
        rows.append("<p class='small'>" + " · ".join(
            f"{esc(m)}: {r['cost']:.4f} $, {r['seconds']} sn" for m in models
            if not isinstance(r := results[m][i], str)) + "</p>")
    totals = " · ".join(f"{esc(m)}: {sum(r['cost'] for r in results[m] if not isinstance(r, str)):.3f} $"
                        for m in models)
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tercüme ölçüsü (S21.4)</title>
<style>body{{font:16px/1.6 system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem}}
.ar{{font:1.3rem/2 'Amiri','Scheherazade New',serif;background:#f6f3ea;padding:.4rem .8rem;margin:1.2rem 0 .3rem}}
table{{width:100%;border-collapse:collapse}}td{{vertical-align:top;border:1px solid #ddd;padding:.5rem;width:{100 // len(models)}%}}
.m{{font-size:.75rem;color:#777}}.yol,.small{{color:#666;font-size:.85rem}}.hata{{color:#a00}}</style>
<h1>Tercüme ölçüsü</h1><p>{len(items)} parça, istem {PROMPT_VERSION}. Toplam: {totals}. Yapay zekâ tercümesidir.</p>
{''.join(rows)}"""


async def measure(set_path: Path, models: list[str], parallel: int = 4) -> Path:
    items = json.loads(set_path.read_text(encoding="utf-8"))
    chat = _chat()
    gate = asyncio.Semaphore(parallel)

    async def one(model, item):
        async with gate:
            try:
                return await _once(chat, model, item["lib"], item["ids"])
            except Exception as e:      # noqa: BLE001
                return f"{type(e).__name__}: {e}"
    results = {m: await asyncio.gather(*(one(m, it) for it in items)) for m in models}
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = OUT / f"olcum-{stamp}.html"
    path.write_text(_report(items, models, results), encoding="utf-8")
    (OUT / f"olcum-{stamp}.json").write_text(json.dumps(
        {m: [r if isinstance(r, str) else {**r, "sentences": [s["id"] for s in r["sentences"]]} for r in results[m]]
         for m in models}, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m risale_mcp.tercume")
    sub = p.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("cevir", help="seçimin tercümesi (önbelleksiz)")
    one.add_argument("lib", choices=LIBRARIES)
    one.add_argument("ids", nargs="+")
    one.add_argument("--model")
    one.add_argument("--dil", choices=("tr", "en"), default="tr", help="sayfanın dili (en: İngilizceye, Türkçe metin de)")
    olc = sub.add_parser("olc", help="ölçü seti, modeller yan yana (S21.4)")
    olc.add_argument("--set", type=Path, default=SET)
    olc.add_argument("--model", default=MODEL, help="virgülle; claude-* için ANTHROPIC_API_KEY gerekir")
    olc.add_argument("--paralel", type=int, default=4)
    args = p.parse_args(argv)
    if args.cmd == "cevir":
        from risale_mcp import dil
        dil.LANG.set(args.dil)
        chat = _chat()
        r = asyncio.run(_once(chat, args.model or chat.settings.model, args.lib, args.ids))
        print(r["section_ref"])
        for s, t in zip(r["sentences"], r["texts"]):
            print(f"\n{s['text']}\n→ {t}")
        print(f"\n{r['cost']:.4f} $, {r['seconds']} sn")
    else:
        print(asyncio.run(measure(args.set, args.model.split(","), args.paralel)))


if __name__ == "__main__":
    main()
