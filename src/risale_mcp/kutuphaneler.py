"""S13.17: sohbetin öbür kütüphaneleri (hadis, tefsir, klasik).

Kullanıcının kararları (2026-11-26, `PLANLAR.md` S13.17):

- **Erişim ölçülerek seçildi** (`data/interim/sohbet/erisim-olcumu-20261126.md`): Risale sohbetin sürecinde kalır
  (`sohbet.Chat`), öbürleri MCP sunucularından çağrılır. Süreç içi tefsir ≈1,26 GB tutuyordu (B12'den sonra
  ≈670 MB) ve veri MCP servisleriyle iki kez durur; makineler arası çağrı ≈90 ms ekler. Adres ayardandır (`SOHBET_<AD>_URL`, iç erişim adresiyle:
  `auth internal-key --new sohbet`, sınırsız ve girdisiz kayıtlı). Adres verilmemişse ve profilin veritabanı bu
  makinedeyse kütüphane süreç içinde açılır (yerel geliştirme, testler); ikisi de yoksa kütüphane yoktur.
  Hepsi ileride tek makineye taşınırsa yalnız adresler değişir.
- **Okuyucu seçer**, ama altyapı dördünün birlikte açık olmasına da uygundur: seçim sorunun bir parametresidir
  (`libraries`), varsayılan yalnız Risale. Seçilen kütüphanenin araçları alan önekiyle modele gider
  (`tefsir_find_ayah`); açıklamanın başında kütüphanenin adı durur. `cite` gitmez (Kaynaklar'ı sayfa kurar),
  `get_ayah` da gitmez (Kur'ân ortak adrestir, Risale'nin `get_ayah`'ı aynı metni ve meali verir).
- **İşaret:** model öbür kütüphanenin cümlesini ya da rivayetini alan adıyla işaretler (`[[tefsir:ibnkesir/2/255/c001]]`,
  `[[hadis:bukhari/1]]`); sayfa alıntıyı o kütüphanenin `cite`'ıyla denetler (`verify`), Kaynaklar tek listedir.
- **Hassas alanlar** (S13.14'ün kararı): hadiste cevap ağırlıkla rivayet, künye ve kitabın verdiği derecedir; serbest
  yorum dardır, hüküm verilmez.

Uzak çağrı MCP'nin streamable-http'sidir, en sade biçimiyle (`Remote`): bir kez `initialize`, oturum kimliği
saklanır, her araç çağrısı tek POST; oturum düşerse bir kez yeniden açılır. SDK'nın istemci oturumu uzun ömürlü bir
sunucuda görev sınırlarına bağlı kaldığı için kullanılmaz.

Erişim ayarı yalnız sunucuda: `SOHBET_TEFSIR_URL`, `SOHBET_HADIS_URL`, `SOHBET_KLASIK_URL` yereldeki git dışı
`.env.sunucu`'dadır, `deploy.sh` gönderir. İç erişim adresi `scripts/sunucu.sh auth --server hadis internal-key --new
sohbet`, `PROFIL=tefsir|klasik scripts/tefsir-sunucu.sh auth internal-key --new sohbet` ile alınır (kullanıcı
`(iç:sohbet)`). Seçim tarayıcıda, turda `turns.libraries`; konuşmada işareti geçen kütüphane sonraki sorularda açık kalır.

**Kapatma** (B15.6, B15.7, 2026-12-02): genel sayfada Risale-i Nur da kapatılabilir (Kur'ân kalır; Risale araçları ve
kuralları gitmez, öbür kütüphanelerin sonuçlarındaki Risale alanları `trim` ile süzülür; "Risale-i Nur'dan" modu
açar); klasik eserlerin ilim grupları tek tek kapanır (`klasik_groups`, `closed_call`). İstekte `risale_off`,
`closed_groups`.

Deneme: deneme dosyasında `## ad [kütüphane: tefsir,hadis]`; tek soru `sohbet sor … --kutuphane tefsir [--kip ayet]
[--risale-kapali] [--kapali-gruplar fikih]`.
"""

import asyncio
import json
import os
import re
from dataclasses import dataclass, field

MAX_RESULT = 40_000          # öbür kütüphanenin bir araç sonucunun modele giden en çok karakteri
DROPPED_TOOLS = {"cite", "get_ayah"}
TIMEOUT = 60.0


@dataclass(frozen=True)
class Kutuphane:
    id: str                  # işaretin ve aracın öneki
    title: str               # sayfadaki adı
    label: str               # talimattaki ve araç açıklamasındaki adı
    profile: str             # süreç içi açılışın profili (`profiles.py`)
    host: str                # MCP sunucusunun Host adı (iç adreste de bu ad beklenir)
    hint: str                # sayfadaki açıklama
    rules: str               # talimata eklenen kurallar
    reading: dict = field(default_factory=dict)     # araç -> durum satırı


TEFSIR_RULES = """\
Tafsir Library (tools tefsir_…): classical works of Qur'anic exegesis in their original Arabic (al-Tabari, \
al-Maturidi, al-Zamakhshari, al-Razi, al-Qurtubi, al-Baydawi, al-Nasafi, Ibn Kathir, al-Jalalayn, al-Suyuti's \
al-Durr al-Manthur, Abu al-Su'ud, Isma'il Haqqi Bursawi, al-Alusi), each divided into verse units. For a verse, \
tefsir_find_ayah gives, for each work in the order of its author's death, the unit that treats it and its places in \
the Risale-i Nur first; read a unit with tefsir_read_section or tefsir_get_passage before relying on it. Each work \
belongs to its author: name him. A section with layer is another person's text (the editor's introduction). Two \
works treating the same verse is not a relation: never say one follows, quotes, agrees with or rejects another \
unless tefsir_text_links records it; a relation you notice yourself is your interpretation. A classical tafsir may \
be called tafsir; your own summary or comparison never is."""

HADIS_RULES = """\
Hadith Library (tools hadis_…): hadith collections in their original Arabic (the Six Books and the Muwatta, Ahmad's \
Musnad, al-Darimi, al-Mustadrak with al-Dhahabi's notes, Ibn Hibban with Shu'ayb al-Arna'ut's grading, Majma' al-Zawa'id, \
Kanz al-'Ummal, Fayd al-Qadir, Kashf al-Khafa, al-Shama'il, al-Shifa, Dala'il al-Nubuwwa); the unit is the report (id \
bukhari/1, musned/14870). Read a report with hadis_get_hadith before relying on it, and mark every claim drawn \
from a report (a grade, a scholar's note, where it is) with that report's id. Never rule on a report's \
soundness yourself: give grades only as the tools hold them, with the scholar's name; layers are other scholars' \
notes, never the book author's. A match in Kashf al-Khafa (book_note) means the saying is discussed there, not that \
it is sound. In a Turkish answer write a grade or term in its Turkish spelling, as Turkish hadith books do (جيد \
ceyyid, حسن hasen, صحيح sahîh, ضعيف zayıf, غريب garîb, مرسل mürsel, منكر münker), never in an English \
transliteration (jayyid, cayyid). A narrator's or scholar's explanation inside a report is theirs, not the Prophet's words. \
hadis_get_parallels lists the reports that share a report's wording (a group, kunye/N): found by words, never call \
them one hadith or the same narration; mark the reports you name with their own ids, never a group id. This is a \
sensitive field: keep your own interpretation of a report (its soundness, its source, which wording is the original) \
short; the answer about a report is mostly the reports, where they are, and their grades as the books give them. Never give a legal ruling. To ask how a hadith in the Risale-i Nur is sourced, use \
find_hadith (Risale tools) first."""

KLASIK_RULES = """\
Classical Islamic Library (tools klasik_…): the classical works the Risale-i Nur refers its reader to and relies \
on, in their original Arabic: al-Fiqh al-Akbar, al-Jurjani's Dala'il al-I'jaz and Asrar al-Balagha, al-Raghib's \
al-Mufradat, al-Ghazali's al-Munqidh and Ihya' (with al-'Iraqi's takhrij as commentary), al-Sakkaki's Miftah \
al-'Ulum, al-Taftazani's al-Talwih and Sharh al-Maqasid, al-Sayyid al-Sharif's al-Ta'rifat and Sharh al-Mawaqif, \
al-Qastallani's al-Mawahib; the Prophet's life (group siyer): Ibn Hisham's Sira, Ibn Sa'd's Tabaqat, Ibn Sayyid \
al-Nas's 'Uyun al-Athar, Ibn Kathir's Sira; law (group fikih, each book with its madhhab): Hanafi Radd al-Muhtar, \
Majma' al-Anhur, Maraqi al-Falah; Shafi'i Mughni al-Muhtaj, Fath al-Mu'in; Maliki al-Risala, Hashiyat al-Dasuqi; \
Hanbali Kashshaf al-Qina', al-Rawd al-Murbi'; comparative Bidayat al-Mujtahid. klasik_search and \
klasik_semantic_search take group (belagat, kelam, tasavvuf, siyer, fikih). klasik_list_works gives, for each work, risale_refs: the places where the Risale-i Nur \
names it, with their kind (havale, nakil, degerlendirme). Each work belongs to its author; a section with layer is \
another person's text (in Sharh al-Mawaqif the base text by al-Iji, in Radd al-Muhtar al-Haskafi's al-Durr \
al-Mukhtar, in Hashiyat al-Dasuqi al-Dardir's commentary); commentary_by in al-Ihya is al-'Iraqi's, not \
al-Ghazali's. Section titles are the edition's. A rhetorical point you derive yourself is your interpretation. In \
law, say what each book says with its madhhab, keep the schools apart, prefer none and never state a ruling in your \
own voice; a siyar book's account is its report ("Ibn Hisham reports…"), never a fact on your own authority."""

KUTUPHANELER = {
    "tefsir": Kutuphane("tefsir", "Tefsir", "Tafsir Library", "tefsir", "tefsir.risalemcp.com",
                        "Klasik tefsirler (Taberî, Râzî, Beyzâvî, Âlûsî…), Arapça aslından", TEFSIR_RULES,
                        {"find_ayah": "Tefsirlerde {ayah} âyetinin birimleri aranıyor",
                         "read_section": "{section} okunuyor", "get_passage": "{id} okunuyor",
                         "search": "Tefsirlerde “{query}” aranıyor",
                         "semantic_search": "Tefsirlerde “{query}” anlamına yakın yerler aranıyor"}),
    "hadis": Kutuphane("hadis", "Hadis", "Hadith Library", "hadis", "hadis.risalemcp.com",
                       "Hadis kitapları (Kütüb-i Sitte, Müsned, Müstedrek…), Arapça aslından", HADIS_RULES,
                       {"get_hadith": "Hadis kitabında {id} okunuyor",
                        "search_hadith": "Hadis kitaplarında “{query}” aranıyor",
                        "semantic_search": "Hadis kitaplarında “{query}” anlamına yakın rivayetler aranıyor",
                        "find_by_citation": "Hadis kitaplarında “{citation}” künyesi aranıyor",
                        "read_chapter": "Hadis kitabında bir bâb okunuyor",
                        "get_parallels": "Lafzı ortak rivayetlere bakılıyor"}),
    "klasik": Kutuphane("klasik", "Klasik eserler", "Classical Islamic Library", "klasik", "klasik.risalemcp.com",
                        "Belâgat, kelâm, tasavvuf, siyer ve dört mezhebin fıkıh kitapları (İhyâ, İbn Hişâm, Reddü'l-Muhtâr…)", KLASIK_RULES,
                        {"read_section": "{section} okunuyor", "get_passage": "{id} okunuyor",
                         "search": "Klasik eserlerde “{query}” aranıyor",
                         "semantic_search": "Klasik eserlerde “{query}” anlamına yakın yerler aranıyor",
                         "list_works": "Klasik eserlerin listesine bakılıyor"}),
}
ORDER = ("tefsir", "hadis", "klasik")
# S14.8 (G5): model künyeden rivayet numarasını kendisi kurdu (`muslim:4927`); numaralar baskıdan baskıya değişir.
# Kimlik yalnız sonuçlardan alınır, künye find_by_citation ile çözülür.
UNKNOWN_REPORT_HINT = (" A report id comes only from a tool result (search_hadith, semantic_search, find_by_citation, "
                       "read_chapter), written book/number (bukhari/1); never build one from memory, numbers differ "
                       "between editions. For a citation such as \"Müslim, İmâra: 155\" call hadis_find_by_citation.")
MARK_PREFIX = re.compile(r"^(risale|tefsir|hadis|klasik):(.+)$")


# ---------------------------------------------------------------- okuyucunun kapattıkları (B15.6, B15.7)

# B15.6 (kullanıcının onayı, 2026-12-02): genel sayfada okuyucu Risale-i Nur'u da kapatabilir. Kur'ân kapanmaz
# (ortak adres: `get_ayah` kalır); kapalıyken öbür kütüphanelerin ve Kur'ân'ın sonuçlarındaki Risale alanları
# süzülür, yoksa model kapalı kütüphaneden söz eder.
RISALE_KEYS = frozenset({"risale", "risale_note", "in_risale", "in_risale_note", "risale_refs", "risale_quotes",
                         "quoted_in_works", "linked_in_works"})
RISALE_CLOSED = (
    "The reader closed the Risale-i Nur library for this question: its tools (risale_…) are not available and the "
    "other libraries' results leave out its places. Answer from the open libraries and the Qur'an; do not quote, "
    "cite or mention the Risale-i Nur. If the question is about the Risale-i Nur itself, say in one sentence that its "
    "library is closed and the reader can open it in Ayarlar › Kütüphaneler.")

# B15.7 (kullanıcının onayı, 2026-12-02): klasik eserlerin ilim grupları ayrı kütüphane değil, "Klasik eserler"in alt
# seçenekleri; okuyucu tek tek kapatır. Sıra ve sayfadaki adları; eserler katalogdan.
KLASIK_GROUP_TITLES = {"fikih": "Fıkıh", "siyer": "Siyer", "kelam": "Kelâm", "tasavvuf": "Tasavvuf",
                       "belagat": "Belâgat ve dil"}
KLASIK_GROUP_HINTS = {
    "fikih": "Dört mezhebin muteber kitapları, İbn Rüşd'ün Bidâye'si, usûlde Telvîh",
    "siyer": "İbn Hişâm, İbn Sa'd, Uyûnü'l-Eser, İbn Kesîr, Mevâhib",
    "kelam": "el-Fıkhu'l-Ekber, Şerhu'l-Makāsıd, Şerhu'l-Mevâkıf",
    "tasavvuf": "İhyâ ve el-Munkız",
    "belagat": "Delâilü'l-İ'câz, Esrârü'l-Belâğa, Miftâhu'l-Ulûm, el-Müfredât, et-Ta'rîfât",
}


def klasik_works_by_group() -> dict[str, tuple[str, ...]]:
    from risale_mcp.catalog.klasik import KLASIK_WORKS
    out: dict[str, list[str]] = {g: [] for g in KLASIK_GROUP_TITLES}
    for w in KLASIK_WORKS:
        out.setdefault(str(w.group), []).append(w.slug)
    return {g: tuple(v) for g, v in out.items() if v}


# S13.20: İngilizce sayfada adlar ve açıklamalar
KLASIK_GROUP_EN = {
    "fikih": ("Law (fiqh)", "Authoritative books of the four schools, Ibn Rushd's Bidaya, al-Talwih in legal theory"),
    "siyer": ("Siyar", "Ibn Hisham, Ibn Sa'd, 'Uyun al-Athar, Ibn Kathir, al-Mawahib"),
    "kelam": ("Theology (kalam)", "al-Fiqh al-Akbar, Sharh al-Maqasid, Sharh al-Mawaqif"),
    "tasavvuf": ("Sufism", "al-Ihya and al-Munqidh"),
    "belagat": ("Rhetoric and language", "Dala'il al-I'jaz, Asrar al-Balagha, Miftah al-'Ulum, al-Mufradat, al-Ta'rifat"),
}
LIBRARY_EN = {
    "tefsir": ("Tafsir", "Classical tafsirs (al-Tabari, al-Razi, al-Baydawi, al-Alusi…), in their Arabic original"),
    "hadis": ("Hadith", "Hadith collections (the Six Books, the Musnad, al-Mustadrak…), in their Arabic original"),
    "klasik": ("Classical works", "Rhetoric, theology, Sufism, siyar and the law books of the four schools (al-Ihya, "
               "Ibn Hisham, Radd al-Muhtar…)"),
}


def klasik_groups() -> list[dict]:
    """Sayfanın alt seçenekleri: id, ad, içi ve eser sayısı (sayfanın dilinde)."""
    from risale_mcp import dil
    works = klasik_works_by_group()
    if dil.en():
        return [{"id": g, "title": KLASIK_GROUP_EN[g][0], "hint": f"{KLASIK_GROUP_EN[g][1]} ({len(works[g])} works)"}
                for g in KLASIK_GROUP_TITLES if g in works]
    return [{"id": g, "title": KLASIK_GROUP_TITLES[g], "hint": f"{KLASIK_GROUP_HINTS[g]} ({len(works[g])} eser)"}
            for g in KLASIK_GROUP_TITLES if g in works]


def closed_groups(value) -> tuple[str, ...]:
    """Okuyucunun kapattığı klasik gruplar (bilinmeyen atılır); hepsi kapalıysa klasik kapalı sayılır (seçimden)."""
    wanted = {str(v) for v in value} if isinstance(value, (list, tuple, set)) else set()
    return tuple(g for g in KLASIK_GROUP_TITLES if g in wanted)


def closed_works(groups: tuple[str, ...]) -> frozenset[str]:
    works = klasik_works_by_group()
    return frozenset(s for g in groups for s in works.get(g, ()))


def groups_note(groups: tuple[str, ...]) -> str:
    """Kapalı grupların talimat satırı."""
    if not groups:
        return ""
    names = ", ".join(f"{g} ({', '.join(klasik_works_by_group().get(g, ()))})" for g in groups)
    return (f"In the Classical Islamic Library the reader closed these groups for this question: {names}. Do not use "
            "their works; the tools leave them out. If the question needs them, say in one sentence that the reader "
            "can open them in Ayarlar › Kütüphaneler.")


def closed_call(name: str, args: dict, works: frozenset[str]) -> str | None:
    """Kapalı gruba yönelen klasik çağrısının ret iletisi (grup, eser ya da okunan yer)."""
    if not works:
        return None
    groups = {g for g, ws in klasik_works_by_group().items() if set(ws) <= works}
    if str(args.get("group") or "") in groups:
        return f"The reader closed the group {args.get('group')} for this question."
    for key in ("work", "section", "id", "node"):
        value = str(args.get(key) or "")
        if value and value.split("/")[0].split("..")[0] in works:
            return f"The reader closed the group of {value.split('/')[0]} for this question; use the open works."
    return None


def trim(text: str, risale: bool = True, works: frozenset[str] = frozenset()) -> str:
    """Araç sonucundan okuyucunun kapattıklarını süzer: Risale kapalıysa Risale alanları (`RISALE_KEYS`), kapalı
    klasik eserlerin satırları (kimliğin ya da `work`'ün eseri) ve eser başına sayımları. JSON değilse aynen."""
    if risale and not works:
        return text
    try:
        data = json.loads(text)
    except ValueError:
        return text

    def slug(item: dict) -> str:
        for key in ("work", "id", "section", "node_id"):
            if isinstance(item.get(key), str) and item[key]:
                return item[key].removeprefix("klasik:").split("/")[0]
        return ""

    def walk(o):
        if isinstance(o, dict):
            return {k: walk(v) for k, v in o.items()
                    if not (not risale and k in RISALE_KEYS) and not (works and k in works)}
        if isinstance(o, list):
            return [walk(v) for v in o if not (works and isinstance(v, dict) and slug(v) in works)]
        return o
    return json.dumps(walk(data), ensure_ascii=False, separators=(",", ":"))


def split_id(ident: str) -> tuple[str | None, str]:
    """`tefsir:ibnkesir/2/255/c001` -> ("tefsir", "ibnkesir/2/255/c001"); Risale'nin kimliği öneksizdir
    (modelin yazdığı `risale:` öneki atılır)."""
    m = MARK_PREFIX.match(ident)
    if not m:
        return None, ident
    return (None if m.group(1) == "risale" else m.group(1)), m.group(2)


ID_KEYS = ("id", "section", "work", "first", "last")


def own_ids(kutuphane: str, args: dict) -> dict:
    """B16 (A2): `search_all` kimlikleri kütüphanenin önekiyle verir ("klasik:hasiyetud-desuki/3/8"), model onları
    olduğu gibi önekli araca geçiriyordu (hata, boşa tur). Aracın kendi kütüphanesinin öneki atılır; `cite`'ın
    kaynaklarında da."""
    prefix = kutuphane + ":"

    def strip(value):
        return value.removeprefix(prefix) if isinstance(value, str) else value

    out = {k: (strip(v) if k in ID_KEYS else v) for k, v in (args or {}).items()}
    if isinstance(out.get("sources"), list):
        out["sources"] = [{**s, "id": strip(s.get("id"))} if isinstance(s, dict) else s for s in out["sources"]]
    return out


def selected(value) -> tuple[str, ...]:
    """Okuyucunun seçimi, bilinen kütüphaneler sabit sırayla."""
    wanted = {str(v) for v in value} if isinstance(value, (list, tuple, set)) else set()
    return tuple(k for k in ORDER if k in wanted)


# ---------------------------------------------------------------- istemciler

class Unavailable(Exception):
    """Kütüphaneye ulaşılamıyor."""


class InProcess:
    """Profilin veritabanı bu makinedeyse kütüphane süreç içinde (yerel geliştirme, testler)."""

    def __init__(self, kutuphane: Kutuphane) -> None:
        self.kutuphane = kutuphane
        self._server = None
        self._lock = asyncio.Lock()      # aynı anda iki çağrı veritabanı bağlantısını paylaşmasın (deneme turları)

    def _open(self):
        if self._server is None:
            from risale_mcp.profiles import PROFILES
            from risale_mcp.server import create_server
            profile = PROFILES[self.kutuphane.profile]
            if self.kutuphane.profile == "hadis":
                from risale_mcp.hadis_library import HadisLibrary
                library = HadisLibrary(profile.db, profile.vectors)
            else:
                from risale_mcp.library import Library
                library = Library(profile.db, profile.vectors)
            library.conn
            self._server = create_server(library, profile=self.kutuphane.profile)
        return self._server

    async def list_tools(self) -> list[dict]:
        server = await asyncio.to_thread(self._open)
        return [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
                for t in await server.list_tools()]

    async def call(self, name: str, args: dict) -> tuple[str, bool]:
        from mcp.server.mcpserver.exceptions import ToolError
        async with self._lock:
            server = await asyncio.to_thread(self._open)
            try:
                result = await server.call_tool(name, args)
            except ToolError as e:
                return str(e), True
        return "".join(getattr(c, "text", "") for c in result.content), bool(getattr(result, "is_error", False))


class Remote:
    """MCP sunucusu (streamable-http), iç erişim adresiyle."""

    def __init__(self, kutuphane: Kutuphane, url: str) -> None:
        self.kutuphane, self.url = kutuphane, url
        self.session: str | None = None
        self.version: str | None = None
        self._http = None
        self._lock = asyncio.Lock()
        self._next = 0

    def _client(self):
        if self._http is None:
            import httpx2
            self._http = httpx2.AsyncClient(timeout=TIMEOUT)
        return self._http

    def _headers(self) -> dict:
        h = {"Host": self.kutuphane.host, "Accept": "application/json, text/event-stream",
             "Content-Type": "application/json"}
        if self.session:
            h["Mcp-Session-Id"] = self.session
        if self.version:
            h["MCP-Protocol-Version"] = self.version
        return h

    async def _post(self, message: dict):
        try:
            response = await self._client().post(self.url, headers=self._headers(), content=json.dumps(message))
        except Exception as e:
            raise Unavailable(f"{self.kutuphane.id}: {type(e).__name__}") from None
        return response

    @staticmethod
    def _message(response, ident: int) -> dict:
        kind = response.headers.get("content-type", "")
        if kind.startswith("text/event-stream"):
            for block in response.text.split("\n\n"):
                data = "\n".join(line[5:].lstrip() for line in block.splitlines() if line.startswith("data:"))
                if data:
                    message = json.loads(data)
                    if message.get("id") == ident:
                        return message
            raise Unavailable("no response in the event stream")
        return response.json()

    async def _initialize(self) -> None:
        from mcp.types import LATEST_PROTOCOL_VERSION
        self.session = self.version = None
        self._next += 1
        ident = self._next
        response = await self._post({"jsonrpc": "2.0", "id": ident, "method": "initialize", "params": {
            "protocolVersion": LATEST_PROTOCOL_VERSION, "capabilities": {},
            "clientInfo": {"name": "risale-sohbet", "version": "1"}}})
        if response.status_code != 200:
            raise Unavailable(f"{self.kutuphane.id}: initialize HTTP {response.status_code}")
        result = self._message(response, ident).get("result") or {}
        self.session = response.headers.get("mcp-session-id")
        self.version = result.get("protocolVersion")
        await self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    async def _rpc(self, method: str, params: dict) -> dict:
        """Kilit yalnız oturum açılırken: açık oturumda çağrılar aynı anda gider (okuyucular birbirini beklemesin)."""
        for attempt in range(2):
            async with self._lock:
                if self.session is None and self.version is None:
                    await self._initialize()
                self._next += 1
                ident, session = self._next, self.session
            response = await self._post({"jsonrpc": "2.0", "id": ident, "method": method, "params": params})
            if response.status_code in (400, 404) and attempt == 0:      # oturum düştü: bir kez yeniden
                async with self._lock:
                    if self.session == session:          # başka bir çağrı yenilemediyse
                        self.session = self.version = None
                continue
            if response.status_code != 200:
                raise Unavailable(f"{self.kutuphane.id}: HTTP {response.status_code}")
            message = self._message(response, ident)
            if "error" in message:
                raise Unavailable(f"{self.kutuphane.id}: {message['error'].get('message')}")
            return message.get("result") or {}
        raise Unavailable(f"{self.kutuphane.id}: session")

    async def list_tools(self) -> list[dict]:
        result = await self._rpc("tools/list", {})
        return [{"name": t["name"], "description": t.get("description") or "", "input_schema": t["inputSchema"]}
                for t in result.get("tools", [])]

    async def call(self, name: str, args: dict) -> tuple[str, bool]:
        result = await self._rpc("tools/call", {"name": name, "arguments": args})
        text = "".join(c.get("text", "") for c in result.get("content", []) if isinstance(c, dict))
        return text, bool(result.get("isError"))


def _client_for(kutuphane: Kutuphane):
    url = os.environ.get(f"SOHBET_{kutuphane.id.upper()}_URL", "").strip()
    if url:
        return Remote(kutuphane, url)
    from risale_mcp.profiles import PROFILES
    if PROFILES[kutuphane.profile].db.exists():
        return InProcess(kutuphane)
    return None


# ---------------------------------------------------------------- sohbetin kullandığı katman

class Kutuphaneler:
    """Öbür kütüphanelerin istemcileri, araçları ve işaret denetimi."""

    def __init__(self, clients: dict | None = None) -> None:
        self.clients = clients if clients is not None else {
            k: c for k in ORDER if (c := _client_for(KUTUPHANELER[k])) is not None}
        self._tools: dict[str, list[dict]] = {}

    def available(self) -> tuple[str, ...]:
        return tuple(k for k in ORDER if k in self.clients)

    def public(self) -> list[dict]:
        """Sayfanın seçicisi için; klasikte ilim grupları da (B15.7)."""
        from risale_mcp import dil
        return [{"id": k, "title": LIBRARY_EN[k][0] if dil.en() else KUTUPHANELER[k].title,
                 "hint": LIBRARY_EN[k][1] if dil.en() else KUTUPHANELER[k].hint,
                 **({"groups": klasik_groups()} if k == "klasik" else {})} for k in self.available()]

    async def tools(self, kutuphane: str) -> list[dict]:
        """Kütüphanenin araçları, önekli adlarıyla; ulaşılamazsa Unavailable."""
        if kutuphane not in self._tools:
            k = KUTUPHANELER[kutuphane]
            listed = await self.clients[kutuphane].list_tools()
            self._tools[kutuphane] = [
                {"name": f"{k.id}_{t['name']}", "description": f"[{k.label}] {t['description']}",
                 "input_schema": t["input_schema"]}
                for t in listed if t["name"] not in DROPPED_TOOLS]
        return self._tools[kutuphane]

    def owner(self, tool: str, chosen: tuple[str, ...]) -> tuple[str, str] | None:
        """Önekli araç adı seçilen bir kütüphanenin mi: (kütüphane, aracın kendi adı)."""
        head, _, name = tool.partition("_")
        return (head, name) if head in chosen and head in self.clients and name else None

    async def call(self, kutuphane: str, name: str, args: dict) -> tuple[str, bool]:
        args = own_ids(kutuphane, args)
        try:
            text, error = await self.clients[kutuphane].call(name, args)
        except Unavailable:
            return (f"The {KUTUPHANELER[kutuphane].label} cannot be reached now; answer from the other libraries and "
                    "say that this one could not be checked."), True
        if len(text) > MAX_RESULT:
            text = (text[:MAX_RESULT] + f"\n[Result cut at {MAX_RESULT} characters: ask for less, e.g. a smaller "
                    "depth, a section or a limit.]")
        if error and kutuphane == "hadis" and name == "get_hadith":
            text += UNKNOWN_REPORT_HINT
        return text, error

    async def verify(self, kutuphane: str, items: list[dict], lang: str = "tr") -> list[dict]:
        """İşaretlerin denetimi: her öğe {id, quote?}; dönen her kayıtta cite_as, source_name ve tutmuyorsa problem
        (bilinmeyen kimlikte `unknown: True`). Kimlik cümle değilse ve alıntısızsa bölüm atfı denenir."""
        if not items:
            return []
        text, error = await self.call(kutuphane, "cite", {"sources": items, **({"language": lang} if lang != "tr" else {})})
        try:
            records = json.loads(text)["sources"] if not error else []
        except (ValueError, KeyError):
            records = []
        if len(records) != len(items):
            return [{"id": i["id"], "problem": "The library could not check this source.", "unchecked": True}
                    for i in items]
        out = []
        for item, record in zip(items, records):
            unknown = record.get("status") == "unknown_id" or "Unknown report id" in str(record.get("problem", ""))
            if unknown and not item.get("quote") and kutuphane != "hadis":
                section = await self._section(kutuphane, item["id"], lang)
                if section:
                    out.append(section)
                    continue
            entry = {"id": item["id"], "cite_as": record.get("cite_as"), "source_name": record.get("source_name")}
            if record.get("status") not in (None, "ok") or record.get("problem"):
                entry["problem"] = record.get("problem") or "The quoted words are not in this source."
                entry["unknown"] = unknown
            out.append(entry)
        return out

    async def _section(self, kutuphane: str, ident: str, lang: str = "tr") -> dict | None:
        text, error = await self.call(kutuphane, "get_outline", {"section": ident, "depth": 0})
        if error:
            return None
        try:
            node = json.loads(text)
        except ValueError:
            return None
        ref = node.get("ref") or node.get("title")
        if ref:                                          # S13.20: eserin adı okuyucunun dilinde
            from risale_mcp import cite_dili
            ref = cite_dili.localize_root(ref, ident.split("/", 1)[0], lang)
        return {"id": ident, "cite_as": ref, "section": True, "source_name": "OpenITI"} if ref else None

    async def text(self, kutuphane: str, ident: str, direction: str = "") -> dict:
        """`_text`, başlığındaki eser adı okuyucunun dilinde (S30.9: İngilizce sayfada Türkçe ad kalıyordu)."""
        from risale_mcp import cite_dili, dil
        data = await self._text(kutuphane, ident, direction)
        if (lang := dil.current()) != "tr":
            local = cite_dili.localize_report if kutuphane == "hadis" else (
                lambda ref, i, to: cite_dili.localize_root(ref, i.split("/", 1)[0], to))
            if data.get("section_ref"):
                data["section_ref"] = local(data["section_ref"], ident, lang)
            if kutuphane == "hadis":                     # komşu rivayetin künyesi kendi başlığındadır
                for s in data.get("sentences", []):
                    if s.get("heading"):
                        s["heading"] = [local(h, s["id"], lang) for h in s["heading"]]
                if data.get("anchor_heading"):
                    data["anchor_heading"] = [local(h, ident, lang) for h in data["anchor_heading"]]
        return data

    async def _text(self, kutuphane: str, ident: str, direction: str = "") -> dict:
        """Sayfanın metin paneli için: Risale'ninkiyle aynı biçim (section_ref, sentences: id, text, target; S13.19.3:
        p, node, heading, more_before, more_after). Tefsir ve klasikte iç araç `read_on`; sunucu onu henüz
        tanımıyorsa (kod gönderilmeden önce) ilk görünüm eski yoldan, devamsız gelir."""
        if kutuphane == "hadis":
            # E7.6: iç araç `read_on` (aynı bâbın önceki ve sonraki rivayeti); sunucu onu henüz tanımıyorsa (kod
            # gönderilmeden önce) ilk görünüm eski yoldan, devamsız gelir
            body, error = await self.call("hadis", "read_on", {"id": ident, "direction": direction})
            if not error:
                return json.loads(body)
            if direction:
                raise LookupError(ident)
            body, error = await self.call("hadis", "get_hadith", {"id": ident})
            if error:
                raise LookupError(ident)
            report = json.loads(body)
            parts = [{"id": ident, "text": report.get("matn") or report.get("text") or "", "target": True}]
            if report.get("isnad") and report.get("matn"):
                parts.insert(0, {"id": ident + "#isnad", "text": report["isnad"], "target": False})
            return {"section_ref": report.get("cite_as"), "sentences": parts}
        body, error = await self.call(kutuphane, "read_on", {"id": ident, "direction": direction})
        if not error:
            data = json.loads(body)
            keep = ("id", "text", "target", "p", "node", "heading", "hasiye")
            data["sentences"] = [{k: s[k] for k in keep if k in s} for s in data.get("sentences", [])]
            return data
        if direction:
            raise LookupError(ident)
        body, error = await self.call(kutuphane, "get_passage", {"id": ident, "context": 2})
        if error:
            body, error = await self.call(kutuphane, "read_section", {"section": ident, "max_words": 300})
            if error:
                raise LookupError(ident)
            section = json.loads(body)
            sentences = [{"id": s["id"], "text": s["text"], "target": False}
                         for item in section.get("items", []) for s in item.get("sentences", [])][:8]
            return {"section_ref": section.get("ref") or ident, "sentences": sentences}
        passage = json.loads(body)
        return {"section_ref": passage.get("section_ref"),
                "sentences": [{"id": s["id"], "text": s["text"], "target": bool(s.get("target"))}
                              for s in passage.get("sentences", [])]}


# S14.4: genel sayfada (Kur'ân ve Sünnet merkezli, K1) klasik eserler Risale'ye göre tarif edilmez (K3)
KLASIK_GENERAL = ("the classical works the Risale-i Nur refers its reader to and relies on",
                  "classical works of the Islamic sciences (kalam, rhetoric, terms, the inner life, the Prophet's life, "
                  "law of the four schools; "
                  "among them the works the Risale-i Nur refers its reader to)")


# S19.6 (kullanıcının kararı, 2026-11-30): genel sayfada tefsirin sonucunda Risale'nin yerleri "önce" diye anılmaz
TEFSIR_GENERAL = ("the unit that treats it and its places in the Risale-i Nur first;",
                  "the unit that treats it, and its places in the Risale-i Nur;")


def _general_rules(rules: str) -> str:
    for old, new in (KLASIK_GENERAL, TEFSIR_GENERAL):
        rules = rules.replace(old, new)
    return rules


def instructions(chosen: tuple[str, ...], unavailable: tuple[str, ...] = (), general: bool = False,
                 risale: bool = True, groups: tuple[str, ...] = ()) -> str:
    """Seçilen kütüphanelerin talimata eklenen bloğu (sohbetin talimatının sonunda; seçime göre önbellekte ayrı).
    `general` (S14.4): genel sayfanın talimatıyla; Risale önce gelmez, her kütüphane kendi sesiyle. `risale` (B15.6):
    okuyucu Risale'yi kapattıysa yanlış; `groups` (B15.7): kapalı klasik gruplar."""
    if not chosen:
        return ("Only the Risale-i Nur and the Qur'an are open for this question: the reader closed the other "
                "libraries. If the question needs them, answer from what is open and say the reader can open the "
                "hadith, tafsir and classical libraries on the page.") if general else ""
    head = ("The libraries open for this question beside the Risale-i Nur (its rules come last), each with its own "
            "rules:" if general and risale
            else "The libraries open for this question, each with its own rules:" if general
            else "Other libraries the reader opened for this conversation, beside the Risale-i Nur:")
    lines = [head, ""]
    lines += [(_general_rules(KUTUPHANELER[k].rules) if general else KUTUPHANELER[k].rules) + "\n" for k in chosen]
    lines.append(
        "In these libraries: mark a quotation or a statement drawn from them with the library's name before the id: "
        "[[tefsir:ibnkesir/2/255/c001]], a range [[tefsir:ibnkesir/2/255/c001..c003]], a report [[hadis:bukhari/1]], "
        "[[klasik:tarifat/2/c001]]. The Risale-i Nur's ids stay without a name. Quote the Arabic exactly as returned, "
        "in a block quote, with no vowel marks added; after it, on its own line, give your own translation into the "
        "reader's language, labelled where it begins (in Turkish \"Yapay zekâ tercümesi:\", in English \"AI translation:\"), never inside the "
        "quotation and never with a mark. Your rendering of these works' words inside your own sentences is never in "
        "quotation marks: write it as plain prose (\"Taberî halifeyi, yeryüzünde birbirinin yerine geçen nesil diye "
        "anlar\"). Keep the Risale-i Nur first and apart: what each library says has its own "
        "quotations and marks; never present a classical work's words as the Risale's, or the Risale's as a "
        "tafsir. Read in these libraries only what the question needs: their results are long.")
    if general:
        lines[-1] = lines[-1].replace("Keep the Risale-i Nur first and apart: what each library says",
                                      "Keep each library apart: what each says")
        # S14.8 (kullanıcının kararı, 2026-11-28): genel sayfada öbür kütüphaneleri okumaktan caydırmaz
        lines[-1] = lines[-1].replace(" Read in these libraries only what the question needs: their results are long.",
                                      "")
    if unavailable:
        lines.append("Not reachable now: " + ", ".join(KUTUPHANELER[k].label for k in unavailable)
                     + ". Say so if the question needs it.")
    if groups and "klasik" in chosen:
        lines.append(groups_note(groups))
    if not risale:
        lines.append(RISALE_CLOSED)
    return "\n".join(lines)


def _work_label(kutuphane: str, ident: str) -> str:
    """Okuyucuya kimlik değil eserin adı: "razi/36/82" -> "Râzî'nin Mefâtîhu'l-Gayb'ı" yerine "Mefâtîhu'l-Gayb"."""
    slug = str(ident or "").split("/")[0]
    try:
        from risale_mcp.catalog.klasik import KLASIK_WORKS
        from risale_mcp.catalog.tefsir import TEFSIR_WORKS
        work = next((w for w in (*TEFSIR_WORKS, *KLASIK_WORKS) if w.slug == slug), None)
    except Exception:
        work = None
    return work.title if work else str(ident or "")


# S13.20: İngilizce sayfanın durum satırları
READING_EN = {
    "tefsir": {"find_ayah": "Searching the tafsirs for the verse {ayah}", "read_section": "Reading {section}",
               "get_passage": "Reading {id}", "search": "Searching the tafsirs for “{query}”",
               "semantic_search": "Searching the tafsirs for places close in meaning to “{query}”"},
    "hadis": {"get_hadith": "Reading {id} in the hadith collection",
              "search_hadith": "Searching the hadith collections for “{query}”",
              "semantic_search": "Searching the hadith collections for reports close in meaning to “{query}”",
              "find_by_citation": "Searching the hadith collections for the reference “{citation}”",
              "read_chapter": "Reading a chapter in a hadith collection",
              "get_parallels": "Looking at reports with shared wording"},
    "klasik": {"read_section": "Reading {section}", "get_passage": "Reading {id}",
               "search": "Searching the classical works for “{query}”",
               "semantic_search": "Searching the classical works for places close in meaning to “{query}”",
               "list_works": "Looking at the list of classical works"},
}


def status_line(kutuphane: str, name: str, args: dict) -> str:
    from risale_mcp import dil
    k = KUTUPHANELER[kutuphane]
    pattern = (READING_EN.get(kutuphane, {}) if dil.en() else k.reading).get(name)
    if pattern:
        values = {key: " ".join(str(args.get(key) or "").split())[:60] for key in ("query", "section", "id",
                                                                                     "citation")}
        if kutuphane != "hadis":
            for key in ("section", "id"):
                if values[key]:
                    values[key] = _work_label(kutuphane, values[key])
        values["ayah"] = f"{args.get('sura', '')} {args.get('ayah', '')}".strip()
        try:
            return pattern.format(**values)
        except (KeyError, IndexError):
            pass
    return f"Looking at the {LIBRARY_EN[kutuphane][0]} library" if dil.en() else f"{k.title} kütüphanesine bakılıyor"
