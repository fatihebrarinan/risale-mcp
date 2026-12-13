"""S15.3: Otomatik mod. Okuyucu modu seçmeden sorar, kurallar yalnız açık durumlarda bir mod seçer; emin olunamayan
soru serbest soru olarak cevaplanır.

Kullanıcının kararları (2026-11-30, `PLANLAR.md` S15):

- **Kurallarla, model çağrısı olmadan:** bedava, her seferinde aynı. Kural yanlış götürür ya da çok kaçırırsa model
  seçimi düşünülür; ölçü bizim yazdığımız soru → mod setidir (`tests/golden/yonlendirici.json`), okuyucuların
  soruları değil (konuşmaları ekip okumaz).
- **Sıra hadis, âyet, tarama:** "Âyetü'l-Kürsî'nin fazileti hakkındaki hadis sahih mi?" bir hadis sorusudur; "Bakara
  255 Risale'de nerelerde geçiyor?" bir âyet sorusudur (âyet çalışması Risale'deki yerleri de verir).
- **Kapsamı sorunun sözü belirler:** taramada soru Risale'yi anıyorsa ("Risale'de", "Bediüzzaman", eser adı) tarama
  yalnız Risale'de yapılır (`risale`), anmıyorsa açık kütüphanelerde.
- Seçilen mod cevabın başında okuyucuya söylenir ve tek tıkla serbest soruya dönülür (sayfa); kural tutmazsa not yok.
- **Devam sorusu** (D17.2, kullanıcının kararı 2026-12-05; hafif talimatla birlikte, geçici): konuşmanın ilk sorusundan
  sonra Otomatik kip seçmez, soru serbesttir (`sohbet.Chat.ask`); kurallar yalnız yeni soruyu gördüğü için "Bu hadis…"
  diyen devam sorusu hadis çalışmasını baştan açıyordu.

- **İngilizce sorular** (S13.20): her kuralın yanında dar bir İngilizce kalıbı ("Is … a hadith?", "2:255 verse",
  "Ayat al-Kursi", "Where in the Risale … discussed", "Which treatises deal with …"); ölçü setinde `en` sorular.

Kurallar `normalize.search_words` biçiminde çalışır (şapka, çengel, ı=i yok sayılır; kesme kalkar, ek kelimeye
bitişir: "Nur'da" → "nurda").

    uv run python -m risale_mcp.yonlendirici "Bakara 255'i açıklar mısın?"    # elle bakmak
"""

import re
import sys
from dataclasses import dataclass

from risale_mcp.normalize import search_words


@dataclass(frozen=True)
class Route:
    mode: str | None              # None: kural tutmadı (serbest soru)
    risale: bool = False          # taramada yalnız Risale
    rule: str = ""                # hangi kural (ölçüm ve deneme için)


def _norm(text: str) -> str:
    return " ".join(search_words(text or ""))


# ------------------------------------------------------------ hadis

_HADIS = "hadis\\w*"
HADIS_RULES = (
    ("hadis-mi", re.compile(rf"\b{_HADIS}\s+(mi|mu|midir|mudur|degil\w*)\b")),
    ("hadis-var-mi", re.compile(rf"\b{_HADIS}\s+(olarak\s+)?(var|gec\w*|bulun\w*|rivayet\w*)\s+m[iu]\w*\b")),
    ("hadis-kaynak", re.compile(rf"\b{_HADIS}\s+(\w+\s+){{0,3}}(kaynag\w*|hangi\s+kitap\w*|nerede\s+gec\w*|sahih\w*|"
                                rf"zayif\w*|mevzu\w*|uydurma\w*|derece\w*|kacinci|kimden|kim\s+rivayet\w*|"
                                rf"senedi\w*|ravi\w*)")),
    ("kacinci-hadis", re.compile(r"\b(kacinci|numarali|nolu)\s+(hadis|rivayet)")),
    # S13.20: İngilizce ("Is … a hadith?", "the source of the hadith …", "Is this hadith sound?")
    ("en-hadith-mi", re.compile(r"\b(is|was)\b.*\b(a|really\s+a|an\s+authentic|a\s+sound)\s+hadith$")),
    ("en-hadith-kaynak", re.compile(r"\bhadith\w*\s+(\w+\s+){0,16}(source\w*|sound|authentic\w*|weak|fabricated|grade\w*|"
                                    r"chain\w*|narrat\w*|which\s+(book|collection)\w*|where\s+(is|does|do|in)\b|"
                                    r"found\s+in)")),
    ("en-kaynak-hadith", re.compile(r"\b(source\w*|grade\w*|authenticity|which\s+(book|collection)\w*)\s+(\w+\s+){0,4}"
                                    r"hadith\w*")),
    ("hadis-nerelerde", re.compile(rf"\b{_HADIS}\s+(\w+\s+){{0,4}}nerelerde\b")),
    ("rivayet-kaynak", re.compile(r"\brivayet\w*\s+(\w+\s+){0,3}(hangi\s+kitap\w*|kaynag\w*|sahih\w*\s+m[iu]\w*|"
                                  r"nerede\s+gec\w*)")),
    ("kunye", re.compile(r"\b(buhari|muslim|tirmizi|ebu\s+davud|ebudavud|nesai|ibn\s+mace|ibni\s+mace|musned|"
                         r"muvatta|mustedrek|darimi)\w*\s+(\w+\s+){0,3}\d{1,5}[a-z]{0,5}\b")),
)
# Tırnaklı bir söz ve "sözünün kaynağı" ("Cennet annelerin ayakları altındadır" sözünün kaynağı nedir?)
_QUOTED = re.compile(r"[\"“”«»]")
_SAYING = re.compile(r"\bsozu\w*\s+(\w+\s+){0,4}(kaynag\w*|hadis\w*|asl\w*|sahih\w*|hangi\s+kitap\w*)")


def _hadis(t: str, raw: str) -> str:
    for name, rule in HADIS_RULES:
        if rule.search(t):
            return name
    if _QUOTED.search(raw) and _SAYING.search(t):
        return "soz-kaynak"
    return ""


# ------------------------------------------------------------ âyet

def _sura_names() -> list[tuple[str, int]]:
    from risale_mcp.quran import SURA_NAMES
    out = [(_norm(name), i + 1) for i, name in enumerate(SURA_NAMES)]
    return sorted(out, key=lambda x: -len(x[0]))        # uzun ad önce ("al i imran", "nas" değil "nasr")


SURAS = _sura_names()
# Gündelik kelime ya da kişi adı olan sûre adları: yalnız yanında "âyet", "sûre", "tefsir", "meal" varsa
COMMON = {"nur", "insan", "nas", "fil", "cin", "hac", "asr", "rum", "kalem", "kaf", "duha", "fecr", "kadr", "nisa",
          "saf", "feth", "leyl", "sems", "kamer", "tin", "alak", "nahl", "neml", "hud", "yusuf", "ibrahim", "meryem",
          "muhammed", "lokman", "yunus", "nuh", "taha", "sad", "ta ha", "hadid", "hucurat", "mulk", "tur", "beled",
          "kehf", "zariyat", "kevser", "nasr", "tevbe", "secde", "furkan", "maun", "fatiha", "ihlas", "felak", "zilzal",
          "nebe", "fussilet", "sura", "zuhruf", "duhan", "ahkaf", "kaf", "necm", "rahman", "vakia", "haşr", "hasr",
          "mumin", "muminun", "enam", "araf", "enfal", "ankebut", "ahzab", "sebe", "fatir", "yasin", "saffat", "zumer"}
_VERSE_WORD = re.compile(r"\b(ayet\w*|sure\w*|tefsir\w*|meal\w*|mufessir\w*|kuran\w*|"
                         r"verse\w*|surah?|tafsir\w*|quran\w*|commentator\w*|exege\w*)\b")
_NAMED = (("ayetel-kursi", re.compile(r"\b(ayet\w*\s?(el|ul)?\s?kursi\w*|ayat\w*\s?(al|el|ul)?\s?kursi\w*|"
                                      r"verse\s+of\s+the\s+throne|throne\s+verse)")),
          ("amenerrasulu", re.compile(r"\bamener\s?rasul\w*")))
_ADDRESS = re.compile(r"(?<![\d:/])\b(\d{1,3})\s*[:/]\s*(\d{1,3})\b(?![\d:/])")


def _ayet(t: str, raw: str) -> str:
    for name, rule in _NAMED:
        if rule.search(t):
            return name
    verse_word = bool(_VERSE_WORD.search(t))
    for m in _ADDRESS.finditer(raw or ""):
        if 1 <= int(m.group(1)) <= 114 and verse_word:     # "2:255"; künye ("2:29") yalnız âyet sözüyle
            return "adres"
    for name, number in SURAS:
        rule = re.compile(rf"(?<!risale i )\b{re.escape(name)}(\w{{0,6}})?(\s+sure\w*)?\s+(\d{{1,3}})[a-z]{{0,4}}\b")
        if m := rule.search(t):
            if name in COMMON and not verse_word:
                continue
            if m.group(1) and not verse_word and not m.group(2):     # "Bakara'nın 255" de âyet: ek + sayı
                if not re.match(r"^(nin|nın|in|un|nun|da|de|ta|te|daki|deki|ya|ye|yi|i|u)$", m.group(1)):
                    continue
            return "sure-ayet"
    return ""


# ------------------------------------------------------------ tarama

SURVEY_RULES = (
    ("nerelerde", re.compile(r"\bnerelerde\b")),
    # yalnız çoğul: "hangi Söz'de", "hangi bölümde" tek yer sorar (altın sorular A1, A2, A6)
    ("hangi-yerlerde", re.compile(r"\bhangi\s+(risale|eser|kitap|bolum|yer|soz|mektub|mektup|lema|sua|lahika)\w*"
                                  r"(lerde|larda)\b")),
    ("gectigi-yerler", re.compile(r"\b(gectigi|anlatildigi|islendigi|bahsedildigi|zikredildigi|bahsettigi|"
                                  r"anlattigi|ele\s+alindigi)\s+(butun\s+|diger\s+)?yer\w*")),
    ("konu-taramasi", re.compile(r"\bkonu\s+taramasi\w*")),
    # S13.20: İngilizce ("Where in the Risale-i Nur is compassion discussed?", "Which treatises deal with …")
    ("en-where-discussed", re.compile(r"\bwhere\b\s+(\w+\s+){0,10}(discussed|treated|mentioned|explained|dealt\s+with|"
                                      r"written\s+about)\b")),
    ("en-which-works", re.compile(r"\bwhich\s+(treatise|work|book|section|place|letter|word|flash|ray)s\s+"
                                  r"(\w+\s+){0,2}(discuss|treat|deal|mention|explain|speak|talk)\w*")),
    ("en-all-places", re.compile(r"\b(all\s+the\s+places|topic\s+survey)\b")),
)
_RISALE = re.compile(r"\b(risale\w*|bediuzzaman\w*|ustad\w*|said\s+nursi\w*|nursi\w*|kulliyat\w*|sozler\w*|"
                     r"mektubat\w*|lemalar\w*|sualar\w*|lahika\w*|isaratul\w*|mesnevi\w*|tarihce\w*)")


def mentions_risale(question: str) -> bool:
    """Soru Risale'yi anıyor mu ("Risale'de", "Bediüzzaman", eser adı): taramanın kapsamı (elle seçilen taramada da)."""
    question = question or ""
    return bool(_RISALE.search(_norm(question[-TAIL:] if len(question) > LONG else question)))


def _tarama(t: str) -> str:
    for name, rule in SURVEY_RULES:
        if rule.search(t):
            return name
    return ""


LONG = 400                  # bundan uzun soruda okuyucunun kendi sözü sondadır (yapıştırılan metin önde)
TAIL = 250


def choose(question: str) -> Route:
    """Sorudan mod; açık durum yoksa `Route(None)` (serbest soru). Uzun soruda yalnız son kısma bakılır: yapıştırılan
    metnin sözleri ("rivâyet-i sahîha ile") kural tetiklemesin (altın soru K1)."""
    question = question or ""
    if len(question) > LONG:
        question = question[-TAIL:]
    t = _norm(question)
    if rule := _hadis(t, question):
        return Route("hadis", rule=rule)
    if rule := _ayet(t, question):
        return Route("ayet", rule=rule)
    if rule := _tarama(t):
        return Route("tarama", risale=bool(_RISALE.search(t)), rule=rule)
    return Route(None)


def main(argv: list[str]) -> int:
    for question in argv or [line.strip() for line in sys.stdin if line.strip()]:
        r = choose(question)
        print(f"{r.mode or 'serbest'}{' (yalnız Risale)' if r.risale else ''}\t{r.rule}\t{question}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
