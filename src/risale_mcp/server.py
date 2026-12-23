"""Aşama 6: MCP sunucusu.

Kullanım:
    uv run risale-mcp                                # stdio: Claude Desktop ve Claude Code başlatır
    uv run risale-mcp --db yol/risale.db
    uv run risale-mcp --transport streamable-http --public-url https://<adres> --open   # açık HTTP (OAuth askıda)
    uv run risale-mcp --transport streamable-http --public-url https://<adres>   # OAuth'lu HTTP (Aşama 12; askıda)
    uv run risale-mcp --transport streamable-http --no-auth   # yerel HTTP (127.0.0.1:8000/mcp), kimlik doğrulamasız
    uv run risale-mcp auth debug-url --new           # açık kipin gizli hata ayıklama adresi
    uv run risale-mcp auth usage                     # kullanım kaydı; hesaplar ve oturumlar (OAuth kipi) (bkz. auth.py)
    npx @modelcontextprotocol/inspector uv run risale-mcp   # MCP Inspector ile elle deneme

Araçlar `library.Library` üzerinden veritabanını salt okunur kullanır; veritabanı yeniden
kurulursa bir sonraki çağrıda yeni dosya açılır. Modelin okuduğu her şey (talimatlar, araç
açıklamaları, hazır komutlar) İngilizcedir; model kullanıcıya onun dilinde cevap verir.
Araçlar sıkıştırılmış JSON metni döndürür (SDK'nın girintili JSON'u uzun metinde boşa token harcar).
"""

import argparse
import base64
import json
import sys
import threading
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated
from urllib.parse import urlparse

import uvicorn
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.middleware.bearer_auth import RequireAuthMiddleware
from mcp.server.auth.routes import build_resource_metadata_url
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import Icon, ToolAnnotations
from pydantic import BaseModel, Field
from starlette.applications import Starlette
from starlette.responses import Response

from risale_mcp.auth import (
    ANON_SEMANTIC_PER_DAY,
    AnonymousGate,
    OpenGate,
    is_unlimited_request,
    is_outside_request,
    AuthStore,
    Provider,
    login_endpoint,
    start_of_day,
    usage_middleware,
    hide_sign_in_middleware,
)
from risale_mcp.auth import main as auth_main
from risale_mcp.auth import settings as auth_settings
from risale_mcp.catalog.klasik import KLASIK_WORKS
from risale_mcp.catalog.tefsir import TEFSIR_WORKS
from risale_mcp.citations import CitationChecker
from risale_mcp.db import DatabaseError
from risale_mcp.env import load_env
from risale_mcp.library import PAGE_CHARS, Library, LibraryError, old_names_note
from risale_mcp.profiles import KISISEL, PROFILES

NAME = "risale"
RELATED_HELP = "Also search sources about the works that are not by the author. Off by default; ask for them only " \
               "when the question calls for them, and keep them apart from the text."
RESOURCE_TEXT_WORDS = 20000      # kaynak olarak eklenen bölüm metninin üst sınırı

# Risale talimatı bloklardan kurulur (S12.10): sohbet sayfası (`sohbet.instructions`) kaynağa bağlılığın ortak
# bloklarını (bulma ve okuma, metne dayanma, alıntı, metin ve yorum ayrımı, müellifin sözü olmayan katmanlar) buradan
# alır, kopyalamaz; MCP'ye özgü kısımları (web, `cite`, kaynakça, bağdaştırıcılar arası numaralama) almaz. MCP'nin
# metni bloklara bölünmeden önceki hâliyle bayt bayt aynıdır (araç çıktısı kaydı denetler).
RISALE_INTRO = """\
Read access to the complete works of Bediüzzaman Said Nursî (the Risale-i Nur volumes, the early works, the \
compilations (mecmua), the Hizbs, the works he wrote in Arabic with their Turkish translations, and Ottoman volumes) and to the \
Qur'an. Texts are split into sentences with stable ids.
"""
FIND = """\
Find: semantic_search for concepts and questions in today's words (the text often uses older words); search \
for the text's own words, names and terms. Results are candidates, not evidence."""
READ = """\
Read what you will rely on, in context: get_passage (a sentence or a range first..last, with context) or \
read_section. When the text you read sends the reader to another place for this topic ("tafsilen", "müracaat et", \
"… izah edilmiştir"), read that place too before answering; a passing mention or a list of treatises is not such a \
pointer. Old names in the text: {old_names}. text_elsewhere on a section gives the same.""".replace(
    "{old_names}", old_names_note())
MCP_CITE_STEP = """\
Before writing the answer, call cite once with every sentence or range you quote or rely on, in the order of \
their numbers, and the exact words you quote: every quotation you will show, each with its words. Fix what it \
flags."""
GROUNDED = """\
Every statement about the works rests on text you read with these tools: what the works say, where, and what \
a section is about never come from a web search or memory. """
MCP_WEB = "Use the web only for outside context, listed apart. "
NEVER_INVENT = """\
Never invent references, ids, quotations or titles; if the tools do not return something, say you could not find \
it in the works."""
QUOTE_EXACTLY = """\
Quote the works only in block quotes on their own line (> "…"), exactly as returned; in your prose put \
quotation marks around at most a single term. A parable or one line of thought running over consecutive \
sentences of one section is quoted as one block with one source (a range, at most 8 sentences); a longer passage \
is quoted as consecutive blocks, each with its own range."""
MCP_PERMISSION = """\
The texts are served with the permission of their sources (e-Risale, risaleoku.com and the others the works \
name), on condition that the source is named, which the bibliography does."""
MCP_BIBLIOGRAPHY = """\
Always cite through a bibliography, in short answers too: end each quotation (and each claim drawn from a \
source) with its number, e.g. [1], and finish the answer with a "Kaynaklar" list, the bibliography lines cite \
returns, unchanged, with the indented Âyet and Hadis lines under a source and their notes such as (doğrulanmadı); \
sources outside the works go in a separate list after it. Never write references in the body or give sentence \
numbers. If the same answer also cites another connector (Risale-i Nur, tafsir, hadith), keep one Kaynaklar list: \
call each server's cite with first set to the number after the last one already used, and give all the \
lines in one list, in number order. Give cite the answer's language (language): the list's heading ("Kaynaklar" \
in Turkish) is the heading cite returns, and the fixed words of its lines are in that language."""
TEXT_APART = "Keep what the text says apart from your own interpretation, under separate headings."


def risale_layers(connectors: bool = True) -> str:
    """Müellifin sözü olmayan katmanlar: MCP ile sohbetin ortak bloğu. `connectors=False` (sohbet): başka
    bağdaştırıcının metni ve yalnız yerel profilde gelen model okumaları anılmaz."""
    readings = ("Its \
model_readings, report_flags and verdicts (where present) are model readers' leads and rule-based checks, never a \
verdict." if connectors else "")
    return """\
Layers that are not the author's words:
- Hadiths: a hadith part carries hadith_support, the evidence for it (found, partly_found, located_chapter, read_chapter, cited, phrase_found, marked, unsupported). \
It is evidence, not a verdict: never rule on a hadith yourself, never call it sound or weak from memory. With \
phrase_found or cited do not present a listed report as the source of the words; located_reports are the ones found \
through the citation. find_hadith \
gives the reports and their books; give grades only as get_hadith lists them, with the scholar's name.""" + \
        (" " + readings if readings else "") + """
- A part with kind_unverified was called a hadith only by the words around it: say it is presented as a hadith in the text, do not vouch for it.
- Translations of verses and hadiths in the works (publisher_translation) are the publishers'. Use them only to \
convey the meaning, say whose they are, never quote them as the text. The author's own explanation ("Yani, …") \
is text.
- Qur'an: copy the vowelled Arabic from get_ayah (or as the works quote it), never from memory. Cite a verse as \
get_ayah's ref ("Bakara Sûresi, 2:255", no ›), name the translation (Türkiye Diyanet Vakfı) and mention covers_verses. \
A translation aids the meaning; it does not replace the Arabic.
- Your own translation (of Arabic the tools return without a translation: a hadith, a passage of the Arabic works""" + \
        (""", \
another connector's text""" if connectors else "") + """) is labelled where it begins, in Turkish "Yapay zekâ tercümesi:" (in English "AI \
translation:", in another language the same label in it), a phrase or a long passage alike; it is never a \
quotation, never cited, never attributed to the author. The label marks only your \
translation of the source's words: never put it on your own summary, explanation or a remark about your sources.
- Writing dates (written, in list_works, get_outline and read_section): state when, where and in which language a \
work was written only from this field, never from memory. Dates come from secondary lists: name its source, say \
"estimated" when estimated is set, mention what note says when the sources differ, and say the date is not known if \
the field is absent.
- Verse links (find_ayah links, read_section linked_verses) were found by rules, not verdicts: never call a \
passage the tafsir of a verse; give the link's kind and evidence sentence; a weak link is one sentence's \
reference, not the section's topic. Bring verses up only when they matter to the question. A link's reviews \
are named people's checks of the link, not of the passage's meaning: say who checked it only if asked.
- The Turkish versions of works the author wrote in Arabic are translations (parallel ids: isaratul-icaz-arabi/… \
↔ isaratul-icaz/…). Sections marked as İhsan Kasım's translation render Turkish originals: quote the original. \
In Kızıl İcaz, "quote" paragraphs are Ahdarî's verses; commentary_by marks Abdülmecid Nursî's commentary, \
cite it as his. Check subtitles and paragraph kinds.
- Compilations reuse main-volume text: cite the main volume's sentences they return.
- A result or work with an authority field is not the author's own text (derleme: a later compilation; baskasi: \
another author's text; nakil: a memoir or report; serh: a commentary; modern: a modern explanation). Say whose it is, \
never present it as his words; reported sayings stay reports. translation: true marks a work that is a translation \
of the original (the work's note names the translator where known): say so when it matters.
"""


INSTRUCTIONS = (RISALE_INTRO + f"""
Workflow:
1. {FIND}
2. {READ}
3. {MCP_CITE_STEP}

Answering:
1. {GROUNDED}{MCP_WEB}{NEVER_INVENT}
2. {QUOTE_EXACTLY}
3. {MCP_PERMISSION}
4. {MCP_BIBLIOGRAPHY}
5. {TEXT_APART} Answer in the user's language.

""" + risale_layers())


class ReportSource(BaseModel):
    id: str = Field(description="A report id as the tools return it, e.g. 'muslim/2937'.")
    quote: str | None = Field(default=None, description="The words you quote from it, exactly as get_hadith returns "
                                                         "them (… for omitted parts); leave out if you only paraphrase.")


class Source(BaseModel):
    id: str = Field(description="A sentence id, or a range 'first_id..last_id' (the last may be short: "
                                "'sozler/10/c010..c015'), as the tools return them.")
    quote: str | None = Field(default=None, description="The words you quote from it, exactly as you will show them "
                                                         "(… for omitted parts); leave out if you only paraphrase.")


class TextSource(Source):
    """Tefsir ve klasik sunucularında aynı alanlar, örneksiz (S4.3)."""
    id: str = Field(description="A sentence id, or a range 'first_id..last_id' (the last may be short: "
                                "'…/c010..c015'), as the tools return them.")


# Müfessirlerin eserleri (tefsir altyapısı, T6): yalnız veritabanında böyle bir eser varsa talimata eklenir (bugün yerel
# profil); genel sunucunun talimatı değişmez. Müfessirin eseri gerçek tefsirdir ve öyle anılır; modelin kendi yazdığı
# hiçbir şey "tefsir" diye anılmaz; Risale'nin bir yeri kuralla bulunan bağla tefsir diye anılmaz (kullanıcının
# açıklaması, 2026-11-04).
# A4: lügat aracı yalnız lügatı olan veritabanında (Risale profilleri)
LUGAT_INSTRUCTIONS = """
- Dictionary (lookup_word): old words and phrases of the text can be looked up in risaleoku.com's Ottoman \
Turkish–Turkish dictionary. It is the publisher's dictionary, not the author's words: use it to understand a word and \
to explain it to the user in your own words, say a meaning comes from it ("risaleoku.com lügatı") when you give one, \
never quote it as the text and never put it in Kaynaklar. A match by stem is a candidate: check it fits the sentence."""

CLASSICAL_INSTRUCTIONS = """

Classical works of other authors (list_works collection tefsir, e.g. al-Baydawi's Anwar al-Tanzil):
- They are their own authors' texts: name the author (the author field) and never attribute their words to \
Bediüzzaman. A section with layer (authority muhakkik, by) is the editor's introduction, not the author's.
- A unit opens with the edition's printed verse (paragraph kind ayah): that is the Qur'an, cite it with get_ayah, \
not as the author's sentence. printed gives the edition's volume/page as secondary information; the address is the id.
- find_ayah lists them after the Risale's places (classical_works): the Risale comes first. Give what each says \
in its own words, with its own citation, and keep them apart; text_links shows links recorded between texts, with \
their kind, method and reviews. The same verse is not a relation: never say one text explains, follows or \
rejects another unless a link says so.
- A classical tafsir work is tafsir and may be called so (al-Baydawi's tafsir of the verse). Your own writing is \
not: never call your summary, comparison or draft a tafsir. A Risale passage stays under the rule above: give its \
link's kind and evidence, not "tafsir"."""


TEFSIR_INSTRUCTIONS = """\
Read access to classical works of Qur'anic exegesis (tafsir) and to the Qur'an: al-Tabari, al-Maturidi, \
al-Zamakhshari, al-Razi, al-Qurtubi, al-Baydawi, al-Nasafi, Abu Hayyan (al-Bahr al-Muhit), Ibn Kathir, al-Jalalayn, \
al-Suyuti (al-Durr al-Manthur), Abu al-Su'ud, Isma'il Haqqi Bursawi, al-Alusi, and Elmalili Hamdi Yazir's Turkish Hak \
Dini Kur'an Dili (list_works). The Arabic works are in their original Arabic, split into parts with stable ids (a part \
follows the edition's paragraphs and lemmas, since classical prose has few sentence marks: its id ends in p012); \
each work is divided into verse units (the part that treats a verse or verses). An older id ending in c012 is \
resolved to its parts. Elmalili is in Turkish and only searched when named (work): his edition's Arabic could not \
be read, so where it quotes the Qur'an the text shows the verse's address ("[Yûnus Sûresi, 10:2]": quote the verse \
with get_ayah) and elsewhere "[Arapça: çözülemedi]": never fill it in, say his Arabic is not available here.

Workflow:
1. For a verse: find_ayah(sura, ayah) gives the verse and, for each work in the order of its author's death, the \
unit that treats it and the sentences that quote it. Read the unit with read_section (its id), or a sentence or \
range with get_passage. search finds the works' own words (an Arabic word also matches its forms with attached \
و ف ب ل ك and the article); semantic_search finds meaning.
2. Before writing the answer, call cite once with every sentence or range you quote or rely on and the exact words \
you quote. End each quotation with its number [1] and finish with the "Kaynaklar" list cite returns, unchanged. \
If the same answer also cites another connector (Risale-i Nur, tafsir, hadith), keep one Kaynaklar list: \
call each server's cite with first set to the number after the last one already used, and give all the \
lines in one list, in number order. Give cite the answer's language (language): the list's heading ("Kaynaklar" in Turkish) is the heading cite \
returns, and the fixed words of its lines are in that language.

Work ids (use them for work, section and ids; list_works gives the rest): {work_ids}.

Answering:
1. Every statement about what a work says rests on text you read with these tools. Never invent a work, a reference \
or a quotation; if the tools do not return it, say so. Anything from a web search is outside these books: say so, list it apart from Kaynaklar, label your \
translation of it, and never present it as a finding of this library's search.
2. Quote the Arabic exactly as returned, in a block quote on its own line. If the user does not write in Arabic, \
after the quotation give your own translation into the user's language on a separate line, labelled as your own \
translation (in Turkish: "Yapay zekâ tercümesi:"), and say it is not a published translation. Never put your \
translation inside the quotation, never cite it, never attribute it to the author; it does not replace the text. \
Every translation you make yourself carries that label where it begins, a phrase or a long passage alike; the \
label marks only translation, never your own summary, explanation or a remark about your sources. Add no \
vowel marks to the quoted Arabic, and under "what the text says" give only what the work says (a name or a source \
you add yourself is yours).
3. Each work belongs to its author: name the author (author). A section with layer is another person's text (the \
editor's introduction); a unit opens with the edition's printed verse (kind ayah): that is the Qur'an, cite it with \
get_ayah. printed is the edition's volume/page, secondary to the id.
4. Keep what each work says apart, each with its own citation. Two works treating the same verse is not a relation: \
never say one follows, quotes, agrees with or rejects another unless text_links records it. A relation you notice \
yourself is your interpretation: put it under a separate heading, quote both ends, and do not present it as a \
recorded link.
5. A classical tafsir may be called tafsir. Your own summary, comparison or draft is never a tafsir.
6. This server holds no text of the Risale-i Nur. find_ayah lists first, under risale, the places in the Risale-i \
Nur tied to the verse (id, citation, kind of tie): give them first. Their text is on the Risale-i Nur server, not \
here; never quote the Risale from memory, and name the tie by its kind. Say what the Risale-i Nur says (beyond \
these ties) only after reading it with the Risale-i Nur connector in this conversation, and cite it there; otherwise \
say you have not checked it there.
7. Hadiths inside these works: report what the author says; never rule on a hadith's soundness yourself.
8. Answer in the user's language."""

# Eser kimlikleri katalogdan (model "zamakhshari", "qurtubi" diye tahmin ediyordu; M6 ölçümü, 2026-11-07)
TEFSIR_INSTRUCTIONS = TEFSIR_INSTRUCTIONS.replace("{work_ids}", ", ".join(
    f"{w.slug} ({w.author})" for w in TEFSIR_WORKS))


# Klasik eserler sunucusu (E2.4): belâgat, dil ve terim eserleri (1. dilim, 2026-11-13). Tefsir sunucusunun kurallarıyla
# aynı zemin: eser kendi yazarınındır, muhakkikin girişi ve fıkra numaraları ayrı katmandır, modelin yazdığı tefsir
# değildir; Risale'nin metni burada yoktur ve eserler arasındaki ilişki kayıtlı değilse kurulmaz.
KLASIK_INSTRUCTIONS = """\
Read access to classical works of Islamic learning, many of them works the Risale-i Nur refers its reader to and \
relies on, and to the Qur'an, by field (group in list_works; search and semantic_search take it): belagat \
(rhetoric, language and terms), kelam (theology), tasavvuf, siyer (the Prophet's life and his Companions) and fikih \
(law and its principles: authoritative books of the four schools and a comparative one; each law book gives its \
madhhab): {work_list} (list_works). \
Texts are in their original Arabic, split into sentences with stable ids, in the sections of the chosen edition \
(al-Mufradat: by root; al-Ta'rifat: by chapter of the alphabet; some unpunctuated editions give long sentences).

Workflow:
1. Find: search for the works' own Arabic words and terms (an Arabic word also matches its forms with attached \
و ف ب ل ك and the article); semantic_search for a meaning or a question in any language; get_outline and \
read_section to browse; find_ayah for where a verse is quoted. Results are candidates.
2. Read what you will rely on, in context: read_section or get_passage (a sentence or a range first..last).
3. Before writing the answer, call cite once with every sentence or range you quote or rely on and the exact \
words you quote. End each quotation with its number [1] and finish with the "Kaynaklar" list cite returns, \
unchanged. If the same answer also cites another connector (Risale-i Nur, tafsir, hadith), keep one Kaynaklar \
list: call each server's cite with first set to the number after the last one already used, and give all the \
lines in one list, in number order. Give cite the answer's language (language): the list's heading ("Kaynaklar" in Turkish) is the heading cite \
returns, and the fixed words of its lines are in that language.

Work ids (use them for work, section and ids): {work_ids}.

Answering:
1. Every statement about what a work says rests on text you read with these tools. Never invent a work, a \
reference or a quotation; if the tools do not return it, say so. Anything from a web search is outside these \
books: say so, list it apart from Kaynaklar, label your translation of it, and never present it as a finding of \
this library's search.
2. Quote the Arabic exactly as returned, in a block quote on its own line. If the user does not write in Arabic, \
after the quotation give your own translation into the user's language on a separate line, labelled as your own \
translation (in Turkish: "Yapay zekâ tercümesi:"), and say it is not a published translation. Never put your \
translation inside the quotation, never cite it, never attribute it to the author. Every translation you make \
yourself carries that label where it begins; the label marks only translation, never your own summary, explanation \
or a remark about your sources. Add no vowel marks to the quoted Arabic.
3. Each work belongs to its author: name the author (author). A section with layer is another person's text, \
never the author's: the editor's introduction, or in Sharh al-Mawaqif the base text (المتن, layer by al-Iji) that \
Sayyid Sharif's commentary explains. Section titles are the edition's (in Sharh al-Mawaqif and al-Talwih: the \
Shamela table of contents; in Sharh al-Maqasid: taken from the text, with the subtitle saying so), and al-Jurjani's \
Dala'il is divided into the editor's (Mahmud Shakir's) numbered paragraphs: name them as the edition's, not as the \
author's division. printed is the edition's volume/page, secondary to the id.
4. Keep what each work says apart, each with its own citation. Never say one work follows, quotes or answers \
another unless you have read both places; a relation you notice yourself is your interpretation, under a separate \
heading, with both ends quoted.
5. This server holds no text of the Risale-i Nur. list_works gives, for each work, risale_refs: the places where \
the Risale-i Nur names it, by id and citation, with their kind (havale: sends the reader there for the details; \
nakil: quotes or reports it; degerlendirme: judges or compares it; unnamed: the Risale does not name the work). \
Use them to say why a work is here, by their kind (never call a nakil a referral); which passage of the work is \
meant is not recorded unless section_here gives it. Quote or explain the Risale-i Nur only after reading it with \
the Risale-i Nur connector in this conversation, and cite it there; otherwise say you have not checked it there. In \
al-Ihya, a sentence with in_risale holds the wording of a hadith that the Risale-i Nur quotes and whose publisher's \
note cites al-Ihya (a mechanical match of the wording): give it by id and citation; the hadith's evidence is on the \
Risale-i Nur connector (find_hadith). In al-Ihya, commentary_by marks al-'Iraqi's takhrij (his source notes on the \
hadiths), never al-Ghazali's words.
6. Your own summary, comparison or draft is never a tafsir. A rhetorical point you derive yourself is your \
interpretation: say so.
7. Law (fikih): say what each book says, with the book, its author and its madhhab ("Ibn 'Abidin, a Hanafi, writes \
in Radd al-Muhtar that …"), and keep the schools apart. Never state a ruling in your own voice ("it is permitted", \
"you must"), never prefer one school or one book, and never give a fatwa. When the user asks about their own case \
(what they should do, whether their act is valid), show in general what the books say and tell them plainly to ask \
a qualified scholar (a mufti) about their case; these books are not a fatwa. To a general question about what \
the schools or the books hold, add no such referral. Never apply a rule to their case to \
reach a result for them: no inheritance shares, amounts or verdicts on their act, even when asked to calculate. In a law book a section titled \
المتن is the base text another author wrote (layer, by): in Radd al-Muhtar al-Haskafi's al-Durr al-Mukhtar, in \
Hashiyat al-Dasuqi al-Dardir's al-Sharh al-Kabir; never attribute it to the author of the commentary.
8. Siyar books report narrations, mostly with their chains: give what a book reports as its report ("Ibn Hisham \
reports from Ibn Ishaq that …"), never as a fact on your own authority, and never grade a report yourself.
9. Answer in the user's language."""
KLASIK_INSTRUCTIONS = KLASIK_INSTRUCTIONS.replace("{work_list}", "rhetoric and terms: al-Jurjani's Dala'il "
    "al-I'jaz and Asrar al-Balagha, al-Raghib al-Isfahani's al-Mufradat fi Gharib al-Qur'an, al-Sakkaki's Miftah "
    "al-'Ulum, al-Sayyid al-Sharif al-Jurjani's al-Ta'rifat; theology: Abu Hanifa's al-Fiqh al-Akbar, al-Taftazani's "
    "Sharh al-Maqasid, al-Sayyid al-Sharif's Sharh al-Mawaqif; Sufism: al-Ghazali's al-Munqidh min al-Dalal and Ihya' "
    "'Ulum al-Din (with al-'Iraqi's takhrij as commentary); siyar: Ibn Hisham's al-Sira al-Nabawiyya, Ibn Sa'd's "
    "al-Tabaqat al-Kubra, Ibn Sayyid al-Nas's 'Uyun al-Athar, Ibn Kathir's al-Sira al-Nabawiyya, al-Qastallani's "
    "al-Mawahib al-Laduniyya; law: Hanafi: Ibn 'Abidin's Radd al-Muhtar, Damad Efendi's Majma' al-Anhur, "
    "al-Shurunbulali's Maraqi al-Falah; Shafi'i: al-Khatib al-Shirbini's Mughni al-Muhtaj, al-Malibari's Fath "
    "al-Mu'in; Maliki: Ibn Abi Zayd's al-Risala, al-Dasuqi's Hashiya on al-Dardir's al-Sharh al-Kabir; Hanbali: "
    "al-Buhuti's Kashshaf al-Qina' and al-Rawd al-Murbi'; comparative: Ibn Rushd's Bidayat al-Mujtahid; law's "
    "principles: al-Taftazani's al-Talwih").replace("{work_ids}", ", ".join(f"{w.slug} ({w.author})" for w in KLASIK_WORKS))

HADIS_INSTRUCTIONS = """\
Read access to hadith collections and to the Qur'an: the Six Books and the Muwatta (with scholars' grades where the \
source holds them), Ahmad's Musnad, al-Darimi, al-Tabarani's al-Mu'jam al-Saghir, al-Hakim's al-Mustadrak (with \
al-Dhahabi's notes), Ibn Hibban (al-Ihsan, with Shu'ayb al-Arna'ut's grading from his edition), al-Haythami's Majma' \
al-Zawa'id, Kanz al-'Ummal, al-Munawi's Fayd al-Qadir, al-'Ajluni's Kashf al-Khafa, al-Tirmidhi's al-Shama'il, Qadi 'Iyad's al-Shifa and \
al-Bayhaqi's Dala'il al-Nubuwwa (list_books). The unit is the report: its id is the edition's number \
(musned/14870) or, where the edition has none, this library's sequence (sifa/s00007).

Workflow:
1. Find: search_hadith for Arabic words (an Arabic word also matches its forms with attached و ف ب ل ك and the \
article; ابن and بن count as one) or a Companion's or narrator's name in the chain (narrator), semantic_search for a meaning or a question in any language, find_by_citation for a reference such as \
"Buharî, Ezân: 148" or "Müsned 14870". Results are candidates. Browse with list_books, get_outline, read_chapter.
2. Read the report with get_hadith before relying on it: its text, chain (isnad) and text (matn) where the edition \
separates them, printed page, other scholars' layers, and the places in the Risale-i Nur linked to it. Its \
parallels are the groups (kunye/N) of other reports that share its wording; get_parallels lists a group. A group is \
found by words, not by a scholar: never call its reports one hadith or the same narration because they are grouped.
3. Before writing the answer, call cite once with every report you quote or rely on and the exact words of every \
quotation you will show (sources: [{id, quote}]); fix what it flags. End each quotation and each claim drawn from a \
report (a grade, a remark) with that report's number [1], and finish with the "Kaynaklar" list cite returns, unchanged. If the same answer also cites another connector (Risale-i Nur, tafsir, hadith), keep one Kaynaklar list: \
call each server's cite with first set to the number after the last one already used, and give all the \
lines in one list, in number order. Give cite the answer's language (language): the list's heading ("Kaynaklar" in Turkish) is the heading cite \
returns, and the fixed words of its lines are in that language.

Answering:
1. Every statement about a report rests on what you read with these tools; never invent a report, a number or a \
wording. If the tools do not return it, say you could not find it in these books. Anything from a web search is outside these books: say so, list it apart from Kaynaklar, label your \
translation of it, and never present it as a finding of this library's search.
2. Never rule on a report's soundness yourself. Give grades only as the tools hold them, with the scholar's name; \
layers are other scholars' notes (al-Dhahabi, Shu'ayb al-Arna'ut, the editor), name them and never attribute them to the \
book's author. A match in Kashf al-Khafa (book_note) means the saying is discussed there, not that it is sound.
3. Quote the Arabic exactly as returned (add no vowel marks), in a block quote on its own line. If the user does not \
write in Arabic, after the quotation give your own translation on a separate line, labelled as your own translation \
(in Turkish: "Yapay zekâ tercümesi:"), and say it is not a published translation; never put it inside the quotation \
or cite it. Every translation you make yourself carries that label where it begins: a phrase, a whole report, or a \
report retold part by part; the label marks only translation, never your own summary or a remark about your \
sources. A narrator's or scholar's explanation inside a report is theirs, not the Prophet's words.
4. A citation's volume:page may belong to another edition than this library's: say so when find_by_citation warns.
5. The places in the Risale-i Nur are given by id and citation only; their text is on the Risale-i Nur server, not \
here. Never quote the Risale from memory. Say what the Risale-i Nur says about a report or a topic (where it treats \
it, how it reads it) only after reading it with the Risale-i Nur connector in this conversation, and cite it there; \
otherwise say you have not checked it there.
6. Answer in the user's language."""


def read_only(title: str) -> ToolAnnotations:
    """Salt okunur aracın işaretleri; başlık dizin listesi için `annotations.title`'da da durur."""
    return ToolAnnotations(title=title, read_only_hint=True, destructive_hint=False, idempotent_hint=True,
                           open_world_hint=False)


def _json(payload: object) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


OUTLINE_MARGIN = 400          # kesilen çocuk listesinde notlara kalan yer, karakter


def _outline_json(build: Callable[[int], dict], depth: int) -> str:
    """Başlık ağacı bir sonuca sığana kadar (`PAGE_CHARS`, read_section'ın sayfası) derinlik düşer.

    B16 Tur 25 (IM130): varsayılan derinlik 2'de tefsirlerin hepsi (Celâleyn ≈1 milyon karakter), hadis kitaplarının
    çoğu, klasiklerin yarısı ve derinlik 3'te büyük Risale ciltleri sonucu taşırıyordu; istemci sonucu kesip dosyaya
    yazıyordu. Derinlik 1'in altına inilmez (kimliksiz kök yol göstermez): düz yapılı kitapta (Müsned'in 1.344
    müsnedi, Mecma'nın 3.890 bâbı) ilk çocuklar sığdığı kadar verilir, toplamı söylenir. Kesilen derinlik ve nasıl
    sürüleceği sonuçta söylenir."""
    floor = min(depth, 1)
    for shown in range(depth, floor - 1, -1):
        payload = build(shown)
        text = _json(payload)
        if len(text) <= PAGE_CHARS:
            break
    notes = []
    if shown < depth:
        notes.append(f"The tree at depth {depth} is too long for one result; it is shown at depth {shown}. For deeper "
                     f"levels, call get_outline with a section's id.")
    children = payload.get("children") or []
    if len(text) > PAGE_CHARS and len(children) > 1:
        low, high = 1, len(children)                      # sığan en çok çocuk (ikili arama)
        while low < high:
            mid = (low + high + 1) // 2
            if len(_json({**payload, "children": children[:mid]})) <= PAGE_CHARS - OUTLINE_MARGIN:
                low = mid
            else:
                high = mid - 1
        payload["children"] = children[:low]
        payload["children_shown"], payload["children_total"] = low, len(children)
        notes.append(f"Only the first {low} of its {len(children)} subsections fit in one result; find the others by "
                     f"searching, or by a section's id.")
    if notes:
        payload["depth_shown"] = shown
        payload["depth_note"] = " ".join(notes)
        text = _json(payload)
    return text


@contextmanager
def _tool_errors() -> Iterator[None]:
    """Modelin düzeltebileceği hatalar (yanlış kimlik, geçersiz sorgu) ona ileti olarak gider."""
    try:
        yield
    except (LibraryError, DatabaseError) as error:
        raise ToolError(str(error)) from None


# ---------------------------------------------------------------- kaynaklar için Markdown

def _works_markdown(works: list[dict]) -> str:
    lines = ["# Works", ""]
    for w in works:
        size = f"{w['sentences']} sentences" if w.get("sentences") is not None else f"not available ({w['status']})"
        lines.append(f"- `{w['id']}` {w['title']} [{w['group']}] — {size}")
    return "\n".join(lines) + "\n"


def _outline_markdown(node: dict, depth: int = 0) -> list[str]:
    subtitle = f" — {node['subtitle']}" if node.get("subtitle") else ""
    lines = [f"{'  ' * depth}- {node['title']}{subtitle} `{node['id']}`"]
    for child in node.get("children", []):
        lines += _outline_markdown(child, depth + 1)
    return lines


def _section_markdown(section: dict) -> str:
    """Okuma sonucu: başlıklar, numaralı cümleler ("[32] …"), hâşiyeler."""
    lines = []
    for item in section["items"]:
        if "section" in item:
            lines += ["", f"## {item['ref']}", *([f"*{item['subtitle']}*"] if item.get("subtitle") else []), ""]
        elif "gap" in item:
            lines += [f"[{item['gap']}]", ""]
        else:
            text = " ".join(f"[{int(s['id'].rsplit('/', 1)[1][1:])}] {s['text']}" for s in item["sentences"])
            if "canonical" in item:
                text += f" (main volume: {item['canonical']['ref']})"
            if item["kind"] == "hasiye":
                text = f"> Commentary by {item['commentary_by']}: {text}" if "commentary_by" in item else f"> Hâşiye: {text}"
            lines += [text, ""]
    if section["next_cursor"]:
        lines.append(f"[Continues; read the rest with read_section(cursor={section['next_cursor']!r}).]")
    return "\n".join(lines).strip() + "\n"


# ---------------------------------------------------------------- sunucu

STATIC_DIR = Path(__file__).parent / "static"
STATIC = {"/icon.png": ("icon.png", "image/png"), "/icon.svg": ("icon.svg", "image/svg+xml"),
          "/favicon.ico": ("favicon.ico", "image/x-icon")}
# Hadis, tefsir ve klasik sunucularının kendi simgesi (S4.6: aynı çizim, zemin rengi farklı). Her biri kendi alt
# alan adındadır (hadis.risalemcp.com); o sunucu /icon.png ve /favicon.ico'da kendi simgesini, kökte simge bağlantılı
# küçük bir sayfa verir (MCP `icons` ve alan adına bakan istemciler için; Claude'un arayüzü kök alan adınınkini alır). Bütün dosyalar her sunucuda durur.
# Dizindeki ve sunucu bilgisindeki adlar (kullanıcının kararı, 2026-11-22; önceden "Risale MCP …"). Proje ve
# sunucuların alan adı risalemcp.com kalır, tanıtım ve yayıncı adı Âyinedâr'dır (2026-12-23, S14.1 K4).
RISALE_TITLE = "Risale-i Nur Library"
VARIANTS = {"hadis": ("Hadith Library", "hadis.html"), "tefsir": ("Tafsir Library", "tefsir.html"),
            "klasik": ("Classical Islamic Library", "klasik.html")}
for _variant in VARIANTS:
    STATIC[f"/icon-{_variant}.png"] = (f"icon-{_variant}.png", "image/png")
    STATIC[f"/icon-{_variant}.svg"] = (f"icon-{_variant}.svg", "image/svg+xml")
    STATIC[f"/favicon-{_variant}.ico"] = (f"favicon-{_variant}.ico", "image/x-icon")


def _icons(public_url: str | None, variant: str = "") -> list[Icon]:
    """Sunucunun ikonu (MCP `icons`, 2025-11-25): HTTP'de adresiyle, stdio'da gömülü (data: URI).
    `variant`: hadis, tefsir, klasik sunucularının kendi simgesi; boşsa Risale'ninki."""
    name = f"icon-{variant}" if variant else "icon"
    if public_url:
        base = public_url.rstrip("/")
        return [Icon(src=f"{base}/{name}.png", mime_type="image/png", sizes=["256x256"]),
                Icon(src=f"{base}/{name}.svg", mime_type="image/svg+xml", sizes=["any"])]
    data = base64.b64encode((STATIC_DIR / f"{name}.png").read_bytes()).decode()
    return [Icon(src=f"data:image/png;base64,{data}", mime_type="image/png", sizes=["256x256"])]


def _static(name: str, media: str):
    body = (STATIC_DIR / name).read_bytes()

    async def endpoint(_request) -> Response:
        return Response(body, media_type=media, headers={"Cache-Control": "public, max-age=86400"})
    return endpoint


def _own_static(variant: str) -> dict[str, tuple[str, str]]:
    """Sunucunun yolları: alt alan adlı sunucuda /icon.png, /icon.svg, /favicon.ico onun kendi simgesidir."""
    if not variant:
        return STATIC
    own = {"/icon.png": f"icon-{variant}.png", "/icon.svg": f"icon-{variant}.svg", "/favicon.ico": f"favicon-{variant}.ico"}
    return {path: (own.get(path, name), media) for path, (name, media) in STATIC.items()}


def _landing(variant: str):
    """Alt alan adının kökü: simge servisleri (Claude, dizin) simge bağlantısını burada arar."""
    title, page = VARIANTS[variant]
    body = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/icon.svg" type="image/svg+xml">'
            '<link rel="apple-touch-icon" href="/icon.png"></head><body style="font-family:sans-serif;margin:2rem">'
            f'<p><img src="/icon.png" alt="" width="64" height="64"></p><h1>{title}</h1>'
            '<p>This is an MCP server; add it to your assistant with the address <code>/mcp</code> on this domain.</p>'
            f'<p><a href="https://connect.ayinedar.org/{page}">connect.ayinedar.org</a></p></body></html>').encode()

    async def endpoint(_request) -> Response:
        return Response(body, media_type="text/html; charset=utf-8", headers={"Cache-Control": "public, max-age=3600"})
    return endpoint


def _warm(library: Library, citations: CitationChecker) -> None:
    """Dizinleri ilk aramadan önce kurar: anlamsal aramanın eşlemesi (sunucuda ≈1,6 sn) ve başlık ağacı."""
    citations.refresh()
    try:
        library._semantic_index()
    except Exception:                    # vektör yoksa araç çağrılınca açıklamalı hata verir
        pass
    try:
        if library.has_lugat():          # lügatın eşleme dizini (≈1,5 sn)
            library.lexicon()
    except Exception:
        pass


# B7 (2026-11-21): Risale bileşikleri çoğunlukla bitişik yazar; tırnaklı ifade bitişik yazılışıyla da aranır
# (`search.joined_forms`). Yalnız Risale sunucusunda söylenir: tefsir ve klasik eserler Arapçadır.
SEARCH_JOINED_HELP = (" The text often writes compounds as one word (hiçbir, herşey, Âhirzaman); a quoted phrase also "
                      "matches that joined spelling.")

# S4.3 (2026-11-22): tefsir ve klasik sunucuları Risale'nin araç açıklamalarını aynen taşıyordu (hâşiye, telif
# tarihi, Risale'nin bağ türleri, `sozler/10` örnekleri). Dizin ölçütü: açıklama aracın gerçek davranışına uymalı.
# Bu sunucularda araçların açıklaması ve parametre yardımları buradan gelir; imzalar aynı kalır.
TEXTS_DOCS = {
    "list_works": "List the works on this server with their ids, titles, authors, language, sizes (sections, "
                  "sentences) and the edition each comes from (note).",
    "get_outline": "Show the heading tree of a work or section: ids, titles, subtitles (a subtitle also marks a "
                   "section that is another person's text, such as the editor's introduction) and the number of "
                   "sentences under each section. Sections cut off by the depth limit show their number of "
                   "subsections.",
    "read_section": "Read a section and its subsections in book order: headings (ref; layer: the section is "
                    "another person's text, such as the editor's introduction), paragraphs as sentences (id, text, "
                    "printed: the edition's volume and page) and quoted Arabic marked by kind, with the verse's "
                    "address for a Qur'anic quotation (arabic). Long sections come in pages: pass next_cursor back "
                    "to continue.",
    "get_passage": "Get sentences (or a range) with their text and the edition's volume and page (printed), "
                   "optionally with neighbouring sentences; layer marks another person's text. A range of up to 8 "
                   "sentences in one section also returns cite_as, its reference. A range past the end of its "
                   "section stops at its last sentence (see note).",
    "search": "Search the works sentence by sentence by their own words, best matches first: the total, matches per "
              "work, matching section titles, and sentences (id, author, cite_as, text). An unquoted Arabic word "
              "also matches its forms with attached و ف ب ل ك and the article (الكتاب: والكتاب, بالكتاب, كتاب). If "
              "no word matches exactly, each unquoted word is retried once as a word start and the result carries "
              "expanded. Read a result in context before relying on it.",
    "semantic_search": "Find passages by meaning: the sentences closest to the query (id, author, cite_as, text, "
                       "similarity) and the sections where the topic concentrates. The query may be in any "
                       "language. For exact words or terms use search. Read a result in context before relying on "
                       "it.",
    "find_sentence": "Find a sentence from its opening words, e.g. when the user quotes a sentence. Vowel marks are "
                     "optional and the last word may be incomplete.",
    "find_ayah": "List where a Qur'anic verse (or any verse of a sura) is quoted in the works: the sentence and the "
                 "Arabic as quoted (results; via 'source': marked as a verse by the edition, via 'text': found in "
                 "the Qur'an's text; check warns when the words differ from the named verse). For one verse it also "
                 "returns the verse itself (quran).",
    "cite": "Get the references to show for the passages you use, checked against the works. Call it once before "
            "writing the answer, with every sentence or range you quote or rely on, and every quotation you will "
            "show in the answer with its words (a quotation left out is not checked and may end up under the wrong "
            "number; widen a range that a quotation runs past). Returns, for each source, cite_as (the full "
            "reference to show), a problem to fix if any (a range longer than 8 sentences or past its section, "
            "quoted words that are not in those sentences, with where they occur), and the bibliography lines "
            "\"[n] cite_as\" for the answer's Kaynaklar list (copy them unchanged).",
}
KLASIK_DOCS = TEXTS_DOCS | {      # E5: Risale'nin eseri andığı yerler (`risale_refs`) yalnız klasik sunucuda
    "list_works": "List the works on this server with their ids, titles, authors, field of learning (group: "
                  "belagat, kelam, tasavvuf, siyer, fikih), the madhhab of a law book (madhhab), language, sizes "
                  "(sections, sentences), the edition each comes from (note) and where the Risale-i Nur names each "
                  "work (risale_refs: id, citation, kind, note).",
}
TEFSIR_DOCS = TEXTS_DOCS | {
    "get_outline": TEXTS_DOCS["get_outline"] + " A tafsir is divided by sura, then into verse units (the part that "
                   "treats a verse or verses).",
    "read_section": TEXTS_DOCS["read_section"].replace(
        "headings (ref;", "headings (ref; verses: the verses a unit treats; a unit opens with the edition's printed "
        "verse, kind ayah;"),
    "find_ayah": TEXTS_DOCS["find_ayah"].replace(
        "(quran).", "(quran); risale: the places in the Risale-i Nur tied to it (id, citation, kind of tie, "
        "strength; their text is on the Risale-i Nur server, not here); and classical_works, each work in the order "
        "of its author's death: the unit that treats the verse (units: section id, verses, printed) and the "
        "sentences elsewhere in the work that quote it (quotations)."),
}
# parametre yardımları: (Risale, tefsir, klasik)
PARAM_HELP = {
    "group": ("Only this group: eski-said, ana-cilt, mecmua, hizb or osmanlica.",
              "Only this group (list_works gives each work's group).",
              "Only this field of learning: belagat (rhetoric, language, terms), kelam (theology), tasavvuf, siyer "
              "(the Prophet's life), fikih (law and its principles; each work gives its madhhab)."),
    "related": (RELATED_HELP, "Has no effect on this server: all its works are searched by default.",
                "Has no effect on this server: all its works are searched by default."),
    "outline": ("A work id (e.g. 'sozler') or a section id (e.g. 'sozler/10').",
                "A work id (e.g. 'beyzavi') or a section id (e.g. 'beyzavi/2' for a sura, 'beyzavi/2/255' for a "
                "verse unit).",
                "A work id (e.g. 'delailul-icaz') or a section id (e.g. 'tarifat/2')."),
    "passage": ("A sentence id, or a range 'first_id..last_id' (the last may be short: 'sozler/10/c010..c015').",
                "A sentence id, or a range 'first_id..last_id' (the last may be short: "
                "'ibnkesir/2/255/c001..c003').",
                "A sentence id, or a range 'first_id..last_id' (the last may be short: 'tarifat/2/c001..c003')."),
    "query": ("Words (all must occur), \"exact phrase\", prefix*, OR, -exclude, NEAR(a b, 5). Marks and Turkish "
              "letters are optional." + SEARCH_JOINED_HELP,
              "Words (all must occur), \"exact phrase\", prefix*, OR, -exclude, NEAR(a b, 5). Vowel marks are "
              "optional.",
              "Words (all must occur), \"exact phrase\", prefix*, OR, -exclude, NEAR(a b, 5). Vowel marks are "
              "optional."),
    "meaning": ("A question or concept in your own (today's) words, e.g. 'Ölüm neden bir nimettir?' or "
                "'ümitsizlik'.",
                "A question or concept in your own words, in any language, e.g. 'kalplerin mühürlenmesi mecaz mı' "
                "or 'the merit of the Throne Verse'.",
                "A question or concept in your own words, in any language, e.g. 'the definition of metaphor' or "
                "'i'câz nazımdadır'."),
}
SITE_DOCS = {"risale": "risale.html", "hadis": "hadith.html", "tefsir": "tafsir.html", "klasik": "classical.html"}


def _version() -> str:
    try:
        from importlib.metadata import version
        return version("risale-mcp")
    except Exception:
        return "0"


# A5.1: yalnız sohbetin iç erişimiyle (ya da süreç içinde) çağrılan araçlar. Hiçbir araç listesinde görünmez (MCP
# `tools/list`, araç çıktısı kaydı, sohbetin model listesi): dizin listelemeleri ve ChatGPT'nin önbelleğe aldığı
# tanımlar değişmez. Dışarıdan gelen çağrı bilinmeyen araç gibi reddedilir. Eklentilerde açılmaz (2026-12-23, A5.6).
INTERNAL_TOOLS = frozenset({"count_places", "get_lemma", "read_on"})   # get_lemma: A6.4, tefsir sunucusunda
# read_on: S13.19.3, sohbetin Kaynaklar panelinde metnin ilk görünümü ve "devamını oku" (Risale, tefsir, klasik;
# hadiste E7.6: aynı bâbın önceki ve sonraki rivayeti)


def _hide_internal_tools(server: MCPServer) -> None:
    listed = server.list_tools

    async def list_tools():
        return [t for t in await listed() if t.name not in INTERNAL_TOOLS]
    server.list_tools = list_tools


def _internal_only(name: str) -> None:
    if is_outside_request():
        raise ToolError(f"Unknown tool: {name}")


def create_server(library: Library, public_url: str | None = None, store: AuthStore | None = None,
                  anonymous: bool = False, anonymous_semantic: int = ANON_SEMANTIC_PER_DAY,
                  warm: bool = False, open_access: bool = False, profile: str = "kisisel") -> MCPServer:
    """`public_url` verilirse sunucu OAuth ile korunur (giriş sayfası `/login`) ve her istek kaydedilir.
    `anonymous`: hesapsızlar da kullanır (`http_app` kapıyı kurar); anlamsal aramaları günde `anonymous_semantic`
    ile sınırlıdır, hesabı olan `sign_in` aracıyla giriş yapar."""
    protected = {}
    if public_url and open_access:                 # açık kip: OAuth yok, kayıt ve sınırlar sürer (http_app kapıyı kurar)
        store = store or AuthStore()
        protected = {"middleware": [usage_middleware(store)]}
    elif public_url:
        store = store or AuthStore()
        provider = Provider(store, public_url)
        protected = {"auth": auth_settings(public_url), "auth_server_provider": provider,
                     "middleware": [usage_middleware(store), *([hide_sign_in_middleware()] if anonymous else [])]}
    try:                                                       # veritabanı olmadan da kurulur (testler, ilk açılış)
        classical = library.has_classical()
    except Exception:
        classical = False
    try:
        has_lugat = profile not in ("tefsir", "klasik", "hadis") and library.has_lugat()
    except Exception:
        has_lugat = False
    tefsir = profile == "tefsir"                # tefsir sunucusu (MVP M5): kendi adı, talimatı ve araç seti
    klasik = profile == "klasik"                # klasik eserler sunucusu (E2.4): tefsirinkiyle aynı araç seti
    texts_only = tefsir or klasik               # Risale'ye özgü araçlar (hadis), kaynaklar ve hazır komutlar yok
    hadis = profile == "hadis"                  # hadis sunucusu (MVP M5): birimi hadis, kendi araçları
    docs = TEFSIR_DOCS if tefsir else KLASIK_DOCS if klasik else {}     # boşsa docstring (Risale)
    which = 1 if tefsir else 2 if klasik else 0
    helps = {key: values[which] for key, values in PARAM_HELP.items()}
    meta = {"version": _version(),
            "website_url": f"https://connect.ayinedar.org/en/{SITE_DOCS['hadis' if hadis else profile if texts_only else 'risale']}"}
    if hadis:
        server = MCPServer("hadis", title=VARIANTS["hadis"][0], instructions=HADIS_INSTRUCTIONS,
                           description="Report-level, citable access to hadith collections and the Qur'an.",
                           icons=_icons(public_url, "hadis"), **meta, **protected)
    elif tefsir:
        from risale_mcp.catalog.tefsir import SEARCH_EXCLUDED as _TEFSIR_EXCLUDED
        library.search_excluded = library.search_excluded | _TEFSIR_EXCLUDED     # E6: Türkçe Elmalılı eser verilmeden aranmaz
        server = MCPServer("tefsir", title=VARIANTS["tefsir"][0], instructions=TEFSIR_INSTRUCTIONS,
                           description="Citable access to classical tafsir works and the Qur'an.",
                           icons=_icons(public_url, "tefsir"), **meta, **protected)
    elif klasik:
        server = MCPServer("klasik", title=VARIANTS["klasik"][0], instructions=KLASIK_INSTRUCTIONS,
                           description="Citable access to classical Arabic works on rhetoric, theology, Sufism, "
                                       "the Prophet's life and law, and the Qur'an.",
                           icons=_icons(public_url, "klasik"), **meta, **protected)
    else:
        server = MCPServer(NAME, title=RISALE_TITLE,
                           instructions=INSTRUCTIONS + (LUGAT_INSTRUCTIONS if has_lugat else "")
                           + (CLASSICAL_INSTRUCTIONS if classical else ""),
                           description="Sentence-level, citable access to the works of Bediüzzaman Said Nursî.",
                           icons=_icons(public_url), **meta, **protected)
    _hide_internal_tools(server)
    variant = profile if profile in VARIANTS else ""
    for path, (name, media) in _own_static(variant).items():    # ikon: istemciler sunucu adresinden de alabilir
        server.custom_route(path, methods=["GET"], include_in_schema=False)(_static(name, media))
    if variant:
        server.custom_route("/", methods=["GET"], include_in_schema=False)(_landing(variant))
    if public_url and not open_access:
        server.custom_route("/login", methods=["GET", "POST"], include_in_schema=False)(login_endpoint(provider))
    if hadis:
        _hadis_tools(server, library)
        return server
    citations = CitationChecker(library)
    if warm:
        threading.Thread(target=_warm, args=(library, citations), daemon=True).start()

    @server.tool(title="List works", description=docs.get("list_works"), annotations=read_only("List works"),
                 structured_output=False)
    def list_works(
        group: Annotated[str | None, Field(description=helps["group"])] = None,
    ) -> str:
        """List the works with their ids, groups and sizes, and when they were written (written) where known. Works
        whose text could not be found are listed as not available."""
        with _tool_errors():
            return _json(library.works(group))

    @server.tool(title="Show outline", description=docs.get("get_outline"), annotations=read_only("Show outline"),
                 structured_output=False)
    def get_outline(
        section: Annotated[str, Field(description=helps["outline"])],
        depth: Annotated[int, Field(description="How many levels of subsections to include.", ge=0, le=6)] = 2,
    ) -> str:
        """Show the heading tree of a work or section: ids, titles, subtitles, when each treatise was written (written) and the number of sentences under
        each section. Sections cut off by the depth limit show their number of subsections. profile counts, for the
        whole section, its hâşiyes and quoted verses and gives the signatures in it (signed: who signs a letter;
        a student's signature means a student's letter, not the author's)."""
        with _tool_errors():
            return _outline_json(lambda d: library.outline(section, d), depth)

    @server.tool(title="Read section", description=docs.get("read_section"), annotations=read_only("Read section"),
                 structured_output=False)
    def read_section(
        section: Annotated[str, Field(description="A section id from get_outline or a search result's ref path.")],
        cursor: Annotated[str | None, Field(description="next_cursor from the previous call, to continue.")] = None,
        max_words: Annotated[int, Field(description="Approximate size of one page.", ge=200, le=8000)] = 1500,
    ) -> str:
        """Read a section and its subsections in book order: when it was written (written; with section when that
        is the enclosing treatise), headings (ref; linked_verses: verses the section links to; written), paragraphs as sentences (id, text), the author's hâşiyes (hasiye_of: their sentence;
        commentary_by: someone else's commentary), the publisher's translations of quoted verses and hadiths, and
        gaps where the source lacks text. Long sections come in pages: pass next_cursor back to continue. The first
        page also carries profile (as in get_outline: hâşiye and verse counts, signatures)."""
        with _tool_errors():
            return _json(library.read_section(section, cursor, max_words))

    @server.tool(title="Get passage", description=docs.get("get_passage"), annotations=read_only("Get passage"),
                 structured_output=False)
    def get_passage(
        id: Annotated[str, Field(description=helps["passage"])],
        context: Annotated[int, Field(description="Neighbouring sentences to add on each side.", ge=0, le=20)] = 0,
    ) -> str:
        """Get sentences (or a range) with their text, attached hâşiyes and the publisher's translations of quoted
        verses, optionally with neighbouring sentences. A range of up to 8 sentences in one section also returns
        cite_as, its reference. A range past the end of its section stops at its last sentence (see note)."""
        with _tool_errors():
            return _json(library.passage(id, context))

    @server.tool(title="Search the text", description=docs.get("search"), annotations=read_only("Search the text"),
                 structured_output=False)
    def search(
        query: Annotated[str, Field(description=helps["query"])],
        work: Annotated[str | None, Field(description="Only this work id.")] = None,
        group: Annotated[str | None, Field(description=helps["group"])] = None,
        limit: Annotated[int, Field(ge=1, le=50)] = 20,
        offset: Annotated[int, Field(ge=0)] = 0,
        include_related: Annotated[bool, Field(description=helps["related"])] = False,
    ) -> str:
        """Search the works sentence by sentence by the text's own words, best matches first: the total, matches
        per work, matching section titles, and sentences (id, cite_as, text). An unquoted Arabic word also matches its
        forms with attached و ف ب ل ك and the article (الكتاب: والكتاب, بالكتاب, كتاب). If no word matches exactly, each
        unquoted word is retried once as a word start (Turkish suffixes) and the result carries expanded. A query
        naming a treatise ("İhlâs Risalesi") also returns named_sections: where that treatise's text is. Read a
        result in context before relying on it."""
        with _tool_errors():
            return _json(library.search(query, work, group, limit, offset, include_related))

    @server.tool(title="Read on", annotations=read_only("Read on"), structured_output=False)
    def read_on(
        id: Annotated[str, Field(description="A sentence, range or section id; with direction, the sentence shown "
                                             "last (after) or first (before).")],
        direction: Annotated[str, Field(description="after or before; empty for the first view.")] = "",
    ) -> str:
        """Internal (the chat page's source panel): the text around a source, and reading on before or after it."""
        _internal_only("read_on")
        with _tool_errors():
            return _json(library.read_on(id, direction))

    if texts_only:
        @server.tool(title="Count places", annotations=read_only("Count places"), structured_output=False)
        def count_places(
            query: Annotated[str, Field(description="Words, as in search.")],
            by: Annotated[str, Field(description="section, or verse (tafsir units counted per verse).")] = "section",
            limit: Annotated[int, Field(ge=1, le=300)] = 300,
            within: Annotated[list[str] | None, Field(description="Section ids: return the matching sentences "
                                                                  "there instead of counts.")] = None,
        ) -> str:
            """Internal (the chat page's topic survey): where the words occur, counted per section or verse."""
            _internal_only("count_places")
            with _tool_errors():
                return _json(library.count_places(query, by, limit, within))

    if not texts_only:
        @server.tool(title="Find a hadith", annotations=read_only("Find a hadith"), structured_output=False)
        def find_hadith(
            text: Annotated[str, Field(description="Arabic words of the hadith, as the works quote them.")],
            limit: Annotated[int, Field(ge=1, le=50)] = 20,
        ) -> str:
            """Where the works quote a hadith, the evidence for it (hadith_support), and the reports that carry it, with
        their books, numbers and scholars' grades where held. Reports come from outside the works."""
            with _tool_errors():
                return _json(library.find_hadith(text, limit))

        @server.tool(title="Read a report", annotations=read_only("Read a report"), structured_output=False)
        def get_hadith(
            id: Annotated[str, Field(description="A report id from find_hadith.")],
        ) -> str:
            """The full Arabic text of a report (the compiler's own remark after it, such as al-Tirmidhi's grading, apart
        in collector_note), its book and number, scholars' grades where held, its source, and
        where the works quote it (linked_in_works: the sentence, how the link was made: corpus = the words occur in
        the report, cited_chapter = a short part in the cited chapter, reading = two blind readers in the cited
        region)."""
            with _tool_errors():
                return _json(library.hadith(id))

    @server.tool(title="Search by meaning", description=docs.get("semantic_search"), annotations=read_only("Search by meaning"),
                 structured_output=False)
    def semantic_search(
        query: Annotated[str, Field(description=helps["meaning"])],
        work: Annotated[str | None, Field(description="Only this work id.")] = None,
        group: Annotated[str | None, Field(description=helps["group"])] = None,
        limit: Annotated[int, Field(ge=1, le=50)] = 10,
        offset: Annotated[int, Field(ge=0)] = 0,
        include_related: Annotated[bool, Field(description=helps["related"])] = False,
    ) -> str:
        """Find passages by meaning: the sentences closest to the query (id, cite_as, text, similarity) and the
        sections where the topic concentrates. For concepts and questions; the text often uses other, older words.
        For exact words, phrases or terms use search. A query naming a treatise also returns named_sections. Read a
        result in context before relying on it."""
        with _tool_errors():
            limited = open_access or (anonymous and get_access_token() is None)
            if limited and not is_unlimited_request() \
                    and store.anonymous_calls("semantic_search", start_of_day()) >= anonymous_semantic:
                raise ToolError("The shared daily limit of semantic searches on this server is reached. Use search "
                                "with the text's own words instead; semantic_search works again tomorrow."
                                + ("" if open_access else " A user with an account can sign in for unlimited use."))
            return _json(library.semantic_search(query, work, group, limit, offset, include_related))

    if anonymous:
        @server.tool(title="Sign in", annotations=read_only("Sign in"), structured_output=False)
        def sign_in() -> str:
            """Sign in to this server with an account (only if the user asks to sign in or has an account): without
            an account, semantic_search has a shared daily limit. Calling this without being signed in makes Claude
            show the user a sign-in card; afterwards it reports who is signed in."""
            token = get_access_token()
            return _json({"signed_in_as": token.subject if token else None})

    if tefsir:
        @server.tool(title="Commentary on a word of a verse", annotations=read_only("Commentary on a word of a verse"),
                     structured_output=False)
        def get_lemma(
            sura: Annotated[str, Field(description="Sura number or name, e.g. '2' or 'Bakara'.")],
            ayah: Annotated[int, Field(ge=1, description="Verse number.")],
            word: Annotated[str | None, Field(description="Only the commentary on these words of the verse: a word "
                                                          "number ('3'), a range ('2-3') or the Arabic words "
                                                          "('بالغيب'). Omit for all the verse's lemmas.")] = None,
        ) -> str:
            """Internal: how each tafsir explains the words of a verse, word by word, in the order of the authors'
            death. A lemma is the words of the verse a commentator quotes before explaining them; for each, the
            parts that explain it (id, cite_as, text, cut at about 250 words: read the rest with get_passage). The
            verse's words are numbered in verse.words."""
            _internal_only("get_lemma")
            with _tool_errors():
                return _json(library.lemma(sura, ayah, word))

    if classical:
        @server.tool(title="Links between texts", annotations=read_only("Links between texts"), structured_output=False)
        def text_links(
            id: Annotated[str, Field(description="A sentence id, a range first..last or a section id.")],
            limit: Annotated[int, Field(ge=1, le=100)] = 50,
        ) -> str:
            """List the links recorded between this text and other texts (the Risale and classical works), both
            directions: the other end's id and citation (available false: its text is not on this server), the kind
            (quote: same_words, transmits; relation: same_view, different_view, objection), the method and strength,
            and reviewers' checks (each reviewer by a fixed number; names are not published; see find_ayah for
            fields and review_fields). A link is a recorded relation with its evidence, not a verdict."""
            with _tool_errors():
                return _json(library.text_links(id, limit))

    @server.tool(title="Find sentence", description=docs.get("find_sentence"), annotations=read_only("Find sentence"),
                 structured_output=False)
    def find_sentence(
        incipit: Annotated[str, Field(description="The first words of the sentence, as the user quotes them.")],
        scope: Annotated[str | None, Field(description="Only inside this work or section id.")] = None,
    ) -> str:
        """Find a sentence from its opening words, e.g. when the user quotes a sentence or gives a reference like
        Dokuzuncu Hakikat › "Hiç mümkün müdür ki; ölmüş…". Marks are optional and the last word may be incomplete."""
        with _tool_errors():
            return _json(library.find_sentence(incipit, scope))

    @server.tool(title="Find verse in the works", description=docs.get("find_ayah"), annotations=read_only("Find verse in the works"),
                 structured_output=False)
    def find_ayah(
        sura: Annotated[str, Field(description="Sura number (1–114) or name, e.g. '2' or 'Bakara'.")],
        ayah: Annotated[int | None, Field(description="Verse number; without it, every quoted verse of the sura.")] = None,
        limit: Annotated[int, Field(ge=1, le=50)] = 30,
        offset: Annotated[int, Field(ge=0)] = 0,
    ) -> str:
        """List where a Qur'anic verse (or any verse of a sura) is quoted in the works: the sentence, the Arabic
        as quoted, the publisher's translation and source. via 'source': marked as a verse by the edition; via
        'text': an unmarked quotation found in the Qur'an's text. check warns when the words differ from the
        named verse. For one verse it also returns the verse (quran) and links: places that tie themselves to it,
        strong first, each with its evidence sentence. Link kinds: isaret (the text says it points to, alludes to
        or explains the verse), acilis (the section opens with it), izah (the author's "Yani…" explanation; in
        works he wrote in Arabic the Turkish wording is the translator's), dayanak (the text relies on it: "…
        sırrınca"), risale (the verse's allusion to the Risale-i Nur). A link with reviews was checked by a human
        reviewer, shown by a fixed number, not a name (status reviewed or disputed, the reviewer's own strength,
        the reviewer's fields that the link needs, date, reason); competent false: the reviewer is not registered in
        a field this link needs, so the decision is recorded but does not count as a check. review_fields: the
        fields the link needs (kuran, hadis, tefsir, risale) and those covered by competent reviewers who accepted
        it; call a link checked only when all are covered, and report a dispute as a dispute. A link without
        reviews was found by rules and nobody has checked it."""
        with _tool_errors():
            return _json(library.find_ayah(sura, ayah, limit, offset))

    @server.tool(title="Get Qur'an verse", annotations=read_only("Get Qur'an verse"), structured_output=False)
    def get_ayah(
        sura: Annotated[str, Field(description="Sura number (1–114) or name, e.g. '2' or 'Bakara'.")],
        ayah: Annotated[int, Field(description="Verse number.", ge=1)],
        end: Annotated[int | None, Field(description="Last verse of a range (at most 30 verses).", ge=1)] = None,
        context: Annotated[int, Field(description="Neighbouring verses to add on each side.", ge=0, le=10)] = 0,
    ) -> str:
        """Get a verse (or a range) of the Qur'an itself: the vowelled Arabic (Medina Mushaf), the Türkiye
        Diyanet Vakfı translation, the ref to cite ("Bakara Sûresi, 2:255"), and how often
        the works quote it and link to it (find_ayah lists them). A translation of several verses together says
        which (covers_verses); ask for that range to read it whole."""
        with _tool_errors():
            return _json(library.ayahs(sura, ayah, end, context))

    if has_lugat:
        @server.tool(title="Look up a word", annotations=read_only("Look up a word"), structured_output=False)
        def lookup_word(
            words: Annotated[list[str], Field(description="Words or phrases as written in the text, e.g. 'kâinatın', "
                                                          "'âb-ı hayat', 'hikmet-i İlahiye'.",
                                              min_length=1, max_length=30)],
        ) -> str:
            """Look up old words and phrases of the works in risaleoku.com's Ottoman Turkish–Turkish dictionary: each
        match's headword and meaning. Suffixes are removed to find the headword (how: exact, variant = another
        spelling, stem = found after removing suffixes, with the stem); a phrase not in the dictionary comes back word
        by word (parts). The dictionary is the publisher's, not the author's words: use it to understand and explain a
        word, never quote it as the text."""
            with _tool_errors():
                return _json(library.lookup_words(words))

    @server.tool(title="Build references", description=docs.get("cite"), annotations=read_only("Build references"),
                 structured_output=False)
    def cite(
        sources: Annotated[list[TextSource if texts_only else Source], Field(description="The sentences you quote or rely on, in the order of "
                                                           "their numbers in your answer ([1], [2]…).",
                                               min_length=1, max_length=50)],
        first: Annotated[int, Field(description="Number of the first source; set it to continue the numbering when "
                                                "the answer also cites another connector's sources.", ge=1)] = 1,
        language: Annotated[str | None, Field(description="The answer's language (tr, en, ar; another language gets "
                                                          "English): the list's heading and the fixed words of its "
                                                          "lines follow it; titles stay as they are.")] = None,
    ) -> str:
        """Get the references to show for the passages you use, checked against the works. Call it once before
        writing the answer, with every sentence or range you quote or rely on, and every quotation you will show
        in the answer with its words (a quotation left out is not checked and may end up under the wrong number;
        widen a range that a quotation runs past). Returns,
        for each source, cite_as (the full reference to show), a problem to fix if any (a range longer than 8
        sentences or past its section, quoted words that are not in those sentences, with where they occur), and
        the bibliography lines "[n] cite_as" for the answer's Kaynaklar list, with indented lines under a source for
        the verses and hadiths inside its quoted words (the publisher's references; copy them unchanged)."""
        with _tool_errors():
            result = citations.sources([source.model_dump() for source in sources], first, language)
            if version := library.corpus_version():          # atfın dayandığı metin sürümü (manifest.py)
                result["corpus_version"] = version
            return _json(result)

    if not texts_only:
        # ------------------------------------------------------------ kaynaklar (kullanıcının eklediği bağlam)

        @server.resource("risale://works", name="works", mime_type="text/markdown",
                         description="All works with their ids.")
        def works_resource() -> str:
            return _works_markdown(library.works())

        @server.resource("risale://outline/{work}", name="outline", mime_type="text/markdown",
                         description="The full heading tree of a work.")
        def outline_resource(work: str) -> str:
            outline = library.outline(work, depth=20)
            return f"# {outline['ref']}\n\n" + "\n".join(_outline_markdown(outline)) + "\n"

        @server.resource("risale://text/{+section}", name="text", mime_type="text/markdown",
                         description="The text of a section with numbered sentences, e.g. risale://text/sozler/10.")
        def text_resource(section: str) -> str:
            return _section_markdown(library.read_section(section, max_words=RESOURCE_TEXT_WORDS, max_chars=None))

        # ------------------------------------------------------------ hazır komutlar

        @server.prompt(title="Topic survey")
        def topic_survey(topic: str, scope: str = "") -> str:
            """Where a topic is treated across the works, grouped by work, with citations."""
            where = f" Limit the survey to {scope}." if scope else ""
            return (
                f"Survey where the topic “{topic}” is treated in the works.{where}\n"
                "1. Find the passages with semantic_search (the topic as a concept and as a question; its sections show "
                "where it concentrates) and with search for the text's own terms (Ottoman and modern spellings, word "
                "beginnings with *; by_work shows the spread).\n"
                "2. For the main passages, read enough context (get_passage with context, or read_section) to be sure "
                "the passage is really about the topic.\n"
                "3. Report the places grouped by work, in the works' order: for each, the reference with the incipit "
                "and one sentence on what is said there. Mark the central treatments.\n"
                "4. End with what you could not find or what remains uncertain."
            )

        @server.prompt(title="Text and commentary")
        def text_and_commentary(question: str) -> str:
            """Answer a question in two parts: what the text says, then interpretation."""
            return (
                f"Question: {question}\n"
                "Answer under two headings.\n"
                "## What the text says — only what the works say, as close quotations or paraphrases, each with its "
                "reference (section path and incipit). Search and read the passages first.\n"
                "## Commentary — your interpretation and synthesis, clearly marked as yours; tie each point to the "
                "passages above. If perspectives differ, give each with the sentences it rests on."
            )

        @server.prompt(title="Discussion partner")
        def discuss(topic: str) -> str:
            """Think through a topic together, grounded in the text."""
            return (
                f"Let us think through “{topic}” together, as in a müzakere (study circle).\n"
                "Find the relevant passages first and keep every step tied to them. Ask me questions, offer readings "
                "of the text and test them against other passages; point out where the text is silent. Keep "
                "quotations and your own views apart, and cite with section path and incipit."
            )

        @server.prompt(title="Self test")
        def self_test(section: str) -> str:
            """Quiz the user on a section and check the answers against the text."""
            return (
                f"Quiz me on the section {section}.\n"
                "Read the section with read_section (all pages). Ask one question at a time about its arguments, "
                "examples and terms, in order. After each answer, check it against the text, quote the relevant "
                "sentence with its reference, then ask the next question. At the end, summarise what to reread."
            )

        @server.prompt(title="Lesson plan")
        def lesson_plan(subject: str) -> str:
            """Prepare a cited lesson plan on a topic or section."""
            return (
                f"Prepare a lesson (ders) on: {subject}.\n"
                "If it is a section id, read it; if it is a topic, search for its main passages first. Give the plan as: "
                "aim; the passages to read aloud (references with incipits, in order); the main points of each passage "
                "with the sentences they rest on; difficult words and their meaning in context; questions for "
                "discussion. Do not include anything the text does not support."
            )

    return server


def _hadis_tools(server: MCPServer, library) -> None:
    """Hadis sunucusunun araçları (`hadis_library.HadisLibrary`); Kur'ân araçları ortak `Library`'den."""

    @server.tool(title="List books", annotations=read_only("List books"), structured_output=False)
    def list_books() -> str:
        """The hadith books with their ids, authors, number of reports and editions."""
        with _tool_errors():
            return _json(library.books())

    @server.tool(title="Show outline", annotations=read_only("Show outline"), structured_output=False)
    def get_outline(
        id: Annotated[str, Field(description="A book id (from list_books) or a chapter id.")],
        depth: Annotated[int, Field(ge=0, le=4)] = 2,
    ) -> str:
        """The tree of a book or chapter (books, chapters, companions' musnads) with the number of reports in each."""
        with _tool_errors():
            return _outline_json(lambda d: library.tree(id, d), depth)

    @server.tool(title="Read chapter", annotations=read_only("Read chapter"), structured_output=False)
    def read_chapter(
        id: Annotated[str, Field(description="A chapter id from get_outline.")],
        cursor: Annotated[int, Field(ge=0)] = 0,
    ) -> str:
        """The reports of a chapter in order, with their full text, printed page and other scholars' layers;
        next_cursor continues."""
        with _tool_errors():
            return _json(library.chapter(id, cursor))

    @server.tool(title="Read a report", annotations=read_only("Read a report"), structured_output=False)
    def get_hadith(
        id: Annotated[str, Field(description="A report id, e.g. musned/14870 or sifa/s00007.")],
    ) -> str:
        """A report: its book, number, text (isnad and matn where the edition separates them; the compiler's own remark
        after it, such as al-Tirmidhi's grading, apart in collector_note), printed page, other scholars' layers (by), and
        the places in the Risale-i Nur linked to it (in_risale: id and citation)."""
        with _tool_errors():
            return _json(library.report(id))

    @server.tool(title="Reports sharing wording", annotations=read_only("Reports sharing wording"),
                 structured_output=False)
    def get_parallels(
        id: Annotated[str, Field(description="A group id from get_hadith's parallels (kunye/12), or a report id to get "
                                             "all its groups.")],
    ) -> str:
        """The reports in these books that share a report's wording (a group, kunye/N): for each, its citation, the
        share of the core report's wording it contains, and where the shared words stand. Found mechanically by words,
        not a ruling that they are one hadith; a group may miss reports worded differently."""
        with _tool_errors():
            return _json(library.parallels(id))

    @server.tool(title="Search the reports", annotations=read_only("Search the reports"), structured_output=False)
    def search_hadith(
        query: Annotated[str | None, Field(description="Arabic words of the report; quote an exact phrase; OR, -word "
                                                       "as in search.")] = None,
        book: Annotated[str | None, Field(description="Only this book id.")] = None,
        limit: Annotated[int, Field(ge=1, le=50)] = 20,
        offset: Annotated[int, Field(ge=0)] = 0,
        narrator: Annotated[str | None, Field(description="A Companion's or narrator's name in Arabic, searched in the "
                                                          "chain, e.g. 'النواس بن سمعان'.")] = None,
    ) -> str:
        """Search the reports by their own Arabic words (query), by a narrator in the chain (narrator), or both, best
        matches first. An unquoted Arabic word also matches its forms with attached و ف ب ل ك and the article; ابن and
        بن count as the same word. A report is often worded differently from how it is remembered: if nothing
        matches, search fewer and more distinctive words, add the narrator, or use semantic_search."""
        with _tool_errors():
            return _json(library.search_reports(query, book, limit, offset, narrator))

    @server.tool(title="Count places", annotations=read_only("Count places"), structured_output=False)
    def count_places(
        query: Annotated[str, Field(description="Arabic words of the reports, as in search_hadith.")],
        limit: Annotated[int, Field(ge=1, le=300)] = 300,
    ) -> str:
        """Internal (the chat page's topic survey): the reports with the words, counted per book."""
        _internal_only("count_places")
        with _tool_errors():
            return _json(library.count_places(query, limit))

    @server.tool(title="Read on", annotations=read_only("Read on"), structured_output=False)
    def read_on(
        id: Annotated[str, Field(description="A report id; with direction, the report shown last (after) or first "
                                             "(before).")],
        direction: Annotated[str, Field(description="after or before; empty for the first view.")] = "",
    ) -> str:
        """Internal (the chat page's source panel): a report, and the report before or after it in its chapter."""
        _internal_only("read_on")
        with _tool_errors():
            return _json(library.read_on(id, direction))

    @server.tool(title="Search by meaning", annotations=read_only("Search by meaning"), structured_output=False)
    def semantic_search(
        query: Annotated[str, Field(description="A question or concept, in any language (e.g. 'patience in hardship').")],
        book: Annotated[str | None, Field(description="Only this book id.")] = None,
        limit: Annotated[int, Field(ge=1, le=30)] = 10,
        offset: Annotated[int, Field(ge=0)] = 0,
    ) -> str:
        """Reports nearest in meaning to the query (each report's text, not its chain), with similarity. Candidates:
        read the report with get_hadith before relying on it."""
        with _tool_errors():
            return _json(library.semantic(query, book, limit, offset))

    @server.tool(title="Find by reference", annotations=read_only("Find by reference"), structured_output=False)
    def find_by_citation(
        citation: Annotated[str, Field(description="A reference in English or Turkish, e.g. 'Bukhari, Adhan: 148', 'Buharî, Ezân: 148', 'Musnad 14870', 'Müstedrek, 4:123'.")],
    ) -> str:
        """The reports a reference points to in this library: a chapter's region in the Six Books, a report by its
        number, or the reports on a printed page (another edition's page may differ: see note)."""
        with _tool_errors():
            return _json(library.by_citation(citation))

    @server.tool(title="Get Qur'an verse", annotations=read_only("Get Qur'an verse"), structured_output=False)
    def get_ayah(
        sura: Annotated[str, Field(description="Sura number (1–114) or name, e.g. '2' or 'Bakara'.")],
        ayah: Annotated[int, Field(description="Verse number.", ge=1)],
        end: Annotated[int | None, Field(description="Last verse of a range.")] = None,
    ) -> str:
        """A verse or range of the Qur'an: the Arabic text (Medina mushaf), the Türkiye Diyanet Vakfı translation and its citation."""
        with _tool_errors():
            return _json(library.ayahs(sura, ayah, end))

    @server.tool(title="Build references", annotations=read_only("Build references"), structured_output=False)
    def cite(
        sources: Annotated[list[ReportSource] | None, Field(
            description="Every report you quote or rely on, in the order of their numbers, each with the words you "
                        "quote from it.")] = None,
        first: Annotated[int, Field(description="Number of the first report; set it to continue the numbering when "
                                                "the answer also cites another connector's sources.", ge=1)] = 1,
        ids: Annotated[list[str] | None, Field(description="Older form: report ids without quotations; use sources.")] = None,
        language: Annotated[str | None, Field(description="The answer's language (tr, en, ar; another language gets "
                                                          "English): the list's heading and the fixed words of its "
                                                          "lines follow it; titles stay as they are.")] = None,
    ) -> str:
        """Get the references for the reports you use, checked against the books. Call it once before writing the
        answer, with every report you quote or rely on and every quotation you will show with its exact words (a
        quotation left out is not checked). Returns, for each report, cite_as and a problem to fix if any (quoted
        words that are not in the report, with where they occur, or that are another scholar's note), and the
        bibliography lines "[n] cite_as" for the answer's Kaynaklar list."""
        with _tool_errors():
            items = [s.model_dump() for s in sources or []] + [{"id": i} for i in ids or []]
            if not items:
                raise LibraryError("Give sources: [{id, quote}] for every report you use.")
            return _json(library.cite_reports(items, first, legacy=bool(ids), language=language))


def http_security(public_url: str, extra_hosts: Sequence[str] = ()) -> TransportSecuritySettings:
    """DNS rebinding koruması: tünel isteği dış adresin Host başlığıyla iletir, o da izinlidir. `extra_hosts`:
    sunucuya ulaşan öbür dış adlar (alt alan adlı sunucuda eski yol, mcp.risalemcp.com/hadis)."""
    hosts = [urlparse(public_url).netloc, *extra_hosts]
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True, allowed_hosts=[*hosts, "127.0.0.1:*", "localhost:*"],
        allowed_origins=[*(f"https://{h}" for h in hosts), "https://claude.ai", "https://claude.com",
                         "http://127.0.0.1:*", "http://localhost:*"])


def http_app(server: MCPServer, public_url: str, anonymous: bool = False, open_store: AuthStore | None = None,
             extra_hosts: Sequence[str] = ()):
    """OAuth'lu HTTP uygulaması; `anonymous` ise `/mcp` önüne hesapsız erişim kapısı (`auth.AnonymousGate`) konur.
    `open_store` verilirse açık kip: OAuth'suz uygulamanın önüne `auth.OpenGate` (dakika sınırı, hata ayıklama adresi)."""
    app = server.streamable_http_app(transport_security=http_security(public_url, extra_hosts))
    if open_store is not None:
        return OpenGate(app, open_store)
    if anonymous:
        for route in app.router.routes:
            if getattr(route, "path", None) == "/mcp" and isinstance(route.app, RequireAuthMiddleware):
                metadata = str(build_resource_metadata_url(server.settings.auth.resource_server_url))
                route.app = AnonymousGate(route.app, route.app.app, metadata)
                break
        else:
            raise RuntimeError("/mcp route not found")
    return app


def main() -> None:
    if sys.argv[1:2] == ["auth"]:
        auth_main(sys.argv[2:])
        return
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", choices=PROFILES, default=KISISEL.name, help="sunulacak veri (`profiles.py`)")
    parser.add_argument("--db", type=Path, help="profilin veritabanı yerine bu dosya")
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP için dinlenen adres (tünel aynı makinede)")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--public-url", help="HTTP: sunucunun dışarıdan adresi (https://…); OAuth'u açar")
    parser.add_argument("--no-auth", action="store_true", help="HTTP: kimlik doğrulamasız, yalnızca 127.0.0.1")
    parser.add_argument("--anonymous", action="store_true",
                        help="HTTP + --public-url: hesapsızlar da kullanır (anlamsal arama sınırlı), hesaplılar sınırsız")
    parser.add_argument("--open", action="store_true",
                        help="HTTP + --public-url: OAuth'suz, herkes hesapsız (sınırlı); gizli hata ayıklama adresi")
    parser.add_argument("--extra-host", action="append", default=[],
                        help="HTTP: sunucuya ulaşan öbür dış ad (Host başlığı), ör. eski yol için mcp.risalemcp.com")
    parser.add_argument("--anonymous-semantic", type=int, default=ANON_SEMANTIC_PER_DAY,
                        help="hesapsızların günlük toplam anlamsal arama sınırı")
    args = parser.parse_args()
    load_env()                                    # VOYAGE_API_KEY: proje klasöründeki .env
    profile = PROFILES[args.profile]
    if profile.name == "hadis":
        from risale_mcp.hadis_library import HadisLibrary
        library = HadisLibrary(args.db or profile.db, profile.vectors)
    else:
        library = Library(args.db or profile.db, profile.vectors)
    library.conn                                  # veritabanı yoksa başlarken açık hata
    if args.transport == "stdio":
        create_server(library, warm=True, profile=args.profile).run("stdio")
        return
    if not (args.public_url or args.no_auth):
        sys.exit("HTTP için --public-url https://… (OAuth) ya da --no-auth (yalnızca bu bilgisayar) verin.")
    if args.no_auth and args.host != "127.0.0.1":
        sys.exit("--no-auth yalnızca 127.0.0.1'de çalışır: metinler kimlik doğrulamasız dışarı açılmaz.")
    security = None
    if args.public_url:
        if not args.public_url.startswith("https://"):
            sys.exit("--public-url https:// ile başlamalı.")
        if not args.open and not AuthStore().users():
            sys.exit("Henüz hesap yok: önce `risale-mcp auth add-user <ad>`.")
        security = http_security(args.public_url, args.extra_host)
    if args.no_auth:
        create_server(library, warm=True, profile=args.profile).run("streamable-http", host=args.host, port=args.port, transport_security=security)
        return
    if (args.anonymous or args.open) and not args.public_url:
        sys.exit("--anonymous ve --open yalnızca --public-url ile kullanılır.")
    if args.open:
        store = AuthStore(server=args.profile)
        server = create_server(library, args.public_url, store, anonymous_semantic=args.anonymous_semantic,
                               warm=True, open_access=True, profile=args.profile)
        uvicorn.run(http_app(server, args.public_url, open_store=store, extra_hosts=args.extra_host),
                    host=args.host, port=args.port,
                    access_log=False)
        return
    server = create_server(library, args.public_url, anonymous=args.anonymous,
                           anonymous_semantic=args.anonymous_semantic, warm=True, profile=args.profile)
    # Erişim günlüğü kapalı: istemcinin IP adresini sistem günlüğüne yazıyordu; kullanım kaydı (auth.py) yeter
    # (gizlilik politikası: IP adresi kaydedilmez).
    uvicorn.run(http_app(server, args.public_url, args.anonymous, extra_hosts=args.extra_host), host=args.host, port=args.port, access_log=False)


if __name__ == "__main__":
    main()
