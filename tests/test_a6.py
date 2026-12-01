"""A6: tefsirin parçaları (lemma ve söz başıyla bölme), eski kimliklerin eşlemesi, lemma katmanı."""

from risale_mcp import kimlik_esleme, sentences, tefsir_lemma
from risale_mcp.library import _wanted_words, unit_word


def test_lemma_split_opens_new_part():
    text = ("وهذا كلام طويل في بيان معنى الآية الكريمة على ما ذكره أهل التفسير {فرجع موسى إلى قومه} أي بعد ما "
            "استوفى الأربعين")
    parts = sentences.split(text, lemma=True)
    assert len(parts) == 2
    assert text[parts[1][0]:].startswith("{فرجع")


def test_lemma_split_keeps_quoted_verse():
    # "بقوله تعالى {…}" âyeti anan sözden hemen sonra: bölünmez
    text = "وتقييده بما ذكر هنا لزيادة الترغيب في نكاحهن وتقييده بقوله تعالى {بإذن أهلهن} وتصديره بالفاء"
    assert len(sentences.split(text, lemma=True)) == 1


def test_lemma_split_needs_enough_words_before():
    assert len(sentences.split("أي قصير {فرجع موسى} ثم كلام", lemma=True)) == 1


def test_marker_split():
    markers = sentences.starts_pattern(["وفي الحديث", "وقيل"])
    text = ("فثبت ان اهل الكبائر لا يخلدون فى النار بفضل الله ورحمته الواسعة وفي الحديث (ان الله يرفع) "
            "وقيل دفن")
    parts = sentences.split(text, markers=markers)
    assert [text[a:b].split()[0] for a, b in parts] == ["فثبت", "وفي"]      # "وقيل" önünde 8 kelime yok


def test_unit_word():
    assert unit_word("razi/2/3/p012") == "parça"
    assert unit_word("sozler/10/c032") == "cümle"


def _book(ids_texts):
    return {"sentences": [{"id": i, "text": t} for i, t in ids_texts]}


def test_build_map_split_and_range():
    old = _book([("w/1/c001", "الف باء جيم دال"), ("w/1/c002", "هاء واو")])
    new = _book([("w/1/p001", "الف باء"), ("w/1/p002", "جيم دال"), ("w/1/p003", "هاء واو")])
    mapping, stat = kimlik_esleme.build_map(old, new)
    assert mapping == {"w/1/c001": "w/1/p001..p002", "w/1/c002": "w/1/p003"}
    assert stat["aralik"] == 1 and stat["tek"] == 1 and stat["yaklasik"] == 0


class _Quran:
    def __init__(self, ayahs):
        self.ayahs = {(2, n): {"text_clean": t} for n, t in ayahs.items()}


def test_unit_lemmas_groups_parts():
    quran = _Quran({3: "الذين يؤمنون بالغيب ويقيمون الصلاة ومما رزقناهم ينفقون"})
    parts = [{"id": "b/2/3/p001", "text": "الذين يؤمنون بالغيب إما موصول بالمتقين"},
             {"id": "b/2/3/p002", "text": "والإيمان في اللغة التصديق"},
             {"id": "b/2/3/p003", "text": "ويقيمون الصلاة أي يعدلون أركانها"},
             {"id": "b/2/3/p004", "text": "ومما رزقناهم ينفقون الرزق في اللغة الحظ"}]
    groups = tefsir_lemma.unit_lemmas(2, 3, 3, parts, quran)
    assert [(g["first"], g["last"], g["text"]) for g in groups] == [
        ("b/2/3/p001", "b/2/3/p002", "الذين يؤمنون بالغيب"),
        ("b/2/3/p003", "b/2/3/p003", "ويقيمون الصلاة"),
        ("b/2/3/p004", "b/2/3/p004", "ومما رزقناهم ينفقون")]
    assert groups[1]["word_start"] == 4 and groups[1]["word_end"] == 5


def test_unit_lemmas_general_before_first_lemma_and_no_going_back():
    quran = _Quran({3: "الذين يؤمنون بالغيب ويقيمون الصلاة"})
    parts = [{"id": "x/p001", "text": "نزلت في قوم من المؤمنين"},
             {"id": "x/p002", "text": "ويقيمون الصلاة أي يحافظون عليها"},
             {"id": "x/p003", "text": "يؤمنون بالغيب وقد مر"}]          # geriye dönüş: önceki lemmanın içinde kalır
    groups = tefsir_lemma.unit_lemmas(2, 3, 3, parts, quran)
    assert groups[0] == {"first": "x/p001", "last": "x/p001", "genel": True}
    assert groups[1]["first"] == "x/p002" and groups[1]["last"] == "x/p003"


def test_wanted_words():
    words = "الذين يؤمنون بالغيب ويقيمون الصلاة".split()
    assert _wanted_words("3", words) == {3}
    assert _wanted_words("2-3", words) == {2, 3}
    assert _wanted_words("يؤمنون بالغيب", words) == {2, 3}
    assert _wanted_words("الغيب", words) == {3}
    assert _wanted_words("الزكاة", words) == set()
