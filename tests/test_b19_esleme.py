"""B19.3–B19.4: numaralı künye (K14.4, K22.1), Feyz ve Keşf'in şerhinde anılan söz (K9.1 C), aslı Arapça eserde
Türkçenin işaretiyle hadis (K10.3), Hadith API numarasının metinle çözülmesi (K27.2)."""

import sqlite3

from risale_mcp import hadis
from risale_mcp.arabic_kinds import Twins
from risale_mcp.hadis import Corpus, Mentions, Report, _by_number, _tahric_near, words
from risale_mcp.hadis_kunye import parse as parse_citation


def corpus(*reports: Report) -> Corpus:
    return Corpus(list(reports))


def parsed(raw: str) -> dict:
    return {raw: parse_citation(raw).citations}


FEYZ = Report("feyz:10026", "فيض القدير", "10026", "(يوزن يوم القيامة مداد العلماء ودم الشهداء) أي الحبر",
              "kutuphane", key_text="يوزن يوم القيامة مداد العلماء ودم الشهداء")
KENZ = Report("kenz:5058", "كنز العمال", "5058", "لا إله إلا الله الملك الحق المبين كان له أمان من الفقر", "kutuphane")


def test_numbered_citation_resolves_to_the_report():
    c = corpus(FEYZ, KENZ)
    # Câmiu's-Sağîr'in numarası Feyz'in numarasıdır; kelimelerin çoğu ortak: partly_found
    how, i, _ = _by_number(c, "يوزن مداد العلماء بدماء الشهداء", parsed("Süyûtî, el-Câmiu's-Sağîr, no: 10026"))
    assert how == "partly_found" and c.reports[i].id == "feyz:10026"
    # Elbânî'nin "Sahîhu'l-Câmi"i başka numaralıdır
    assert _by_number(c, "يوزن مداد العلماء بدماء الشهداء",
                      parsed("el-Elbânî, Sahîhu'l-Câmii's-Sağîr, no: 10026")) is None
    # parça rivayette aynen geçiyor: yeri bulunmuş
    how, i, _ = _by_number(c, "مداد العلماء ودم الشهداء", parsed("Süyûtî, el-Câmiu's-Sağîr, no: 10026"))
    assert how == "located"


def test_head_only_citation_needs_the_head():
    c = corpus(KENZ)
    text = "لا إله إلا الله الملك الحق المبين محمد رسول الله صادق الوعد الأمين"
    how, i, _ = _by_number(c, text, parsed("Baş tarafı Hadis olarak: Zebidi, İthaf, 5/131; Kenzü'l-ummal, no: 5058'de"))
    assert how == "partly_found" and c.reports[i].id == "kenz:5058"
    # başka söz: kelimelerin azı ortak, "baş tarafı" da denmemiş
    assert _by_number(c, "من قال لا إله إلا الله دخل الجنة وإن زنى وإن سرق", parsed("Kenzü'l-ummal, no: 5058")) is None


def test_saying_in_the_commentary_is_mentioned_not_matched():
    entry = Report("kesfulhafa:1320", "كشف الخفاء", "1320",
                   "الدنيا مزرعة الآخرة قال في المقاصد لم أقف عليه وفي معناه حب الدنيا رأس كل خطيئة رواه البيهقي",
                   "kutuphane", key_text="الدنيا مزرعة الآخرة")
    c = corpus(entry)
    assert c.match("حب الدنيا رأس كل خطيئة")[0] == "none"            # eşleşme yalnız lemmada
    m = Mentions([entry]).find("حب الدنيا رأس كل خطيئة", set())
    assert m == [{"report": "kesfulhafa:1320", "near": "رواه"}]
    assert Mentions([entry]).find("الدنيا مزرعة الآخرة", set()) == []    # lemmadaki söz anılan değildir
    assert _tahric_near("قال فلان حب الدنيا رأس كل خطيئة وهذا كلام طويل", words("حب الدنيا رأس كل خطيئة")) is None


def test_arabic_work_gets_hadith_from_turkish_twin_mark():
    tr = {"paragraphs": [{"node_id": "mesnevi-i-nuriye/katre/x", "text": "Hadîste: لولاك لولاك لما خلقت الأفلاك var.",
                          "arabic": [{"start": 9, "end": 37, "kind": "hadis", "source": "Aclûnî, Keşfü'l-Hafâ: 2:164"}]}]}
    twins = Twins({"mesnevi-i-nuriye": tr})
    p = {"node_id": "el-mesnevi-el-arabi/katre/x", "text": "قال: لَولاكَ لَولاكَ لَما خَلَقتُ الأفلاكَ. ثم"}
    [(start, end, source)] = twins.find(p)
    assert p["text"][start:end].startswith("لَولاكَ") and p["text"][start:end].endswith("الأفلاكَ")
    assert source.startswith("Aclûnî")
    assert twins.find({**p, "node_id": "el-mesnevi-el-arabi/katre/y"}) == []      # paralel yer değil


def test_api_number_resolved_by_text(tmp_path):
    from risale_mcp.hadis_db import TextResolver
    import json
    (tmp_path / "ara-bukhari.json").write_text(json.dumps({"hadiths": [
        {"hadithnumber": 1154, "text": "حدثنا فلان عن فلان قال من تعار من الليل فقال لا إله إلا الله وحده"}]}))
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE lib_units (id, book, text)")
    conn.executemany("INSERT INTO lib_units VALUES (?, 'bukhari', ?)", [
        ("bukhari/1103", "حدثنا فلان عن فلان قال من تعار من الليل فقال لا إله إلا الله وحده"),
        ("bukhari/1104", "حدثنا فلان عن فلان قال كان النبي يصلي من الليل")])
    resolve = TextResolver(conn, tmp_path)
    assert resolve("hadis-derlem:bukhari:1154") == "bukhari/1103"
    assert resolve("hadis-derlem:bukhari:9999") is None


def test_support_counts_twin_mark_as_marked():
    entry = {"match": "none", "cited": False}
    assert hadis.support(entry, "paralel", None, None) == "marked"
    assert hadis.support(entry, "baglam", None, None) == "unsupported"
