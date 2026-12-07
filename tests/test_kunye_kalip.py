"""B19.1: kalıp zikir kuralı (a), kapsama (g) ve kısa sözde tek işlev kelimesi farkı (`rivayet_kunye.accept`)."""

from risale_mcp import rivayet_kunye as K


def unit(uid: str, text: str) -> K.Unit:
    u = K.Unit(uid, uid.split("/")[0], 0, "n", "isaret", segments=[text])
    u.words, u.spans, breaks = K._tokenize(u.segments)
    for p in range(len(u.words) - K.K + 1):
        u.shingles.setdefault(tuple(u.words[p:p + K.K]), []).append(p)
    return u


def verdict(core_text: str, member_text: str) -> str:
    c, m = unit("a/1", core_text), unit("b/1", member_text)
    core, member = set(c.shingles), set(m.shingles)
    return K.accept(c, m, core, member, len(core & member), K._formula_shingles())


def test_one_function_word_differs():
    assert verdict("ليس الشديد بالصرعة إنما الشديد الذي يملك نفسه عند الغضب",
                   "ليس الشديد بالصرعة ولكن الشديد الذي يملك نفسه عند الغضب") == "variant"
    assert verdict("لا يفلح قوم أسندوا أمرهم إلى امرأة", "لن يفلح قوم أسندوا أمرهم إلى امرأة") == "variant"


def test_negation_and_content_words_do_not_join():
    # olumsuzluk düşerse anlam döner
    assert verdict("من مات لا يشرك بالله شيئا دخل الجنة", "من مات يشرك بالله شيئا دخل الجنة") == "below"
    # içerik kelimesi değişirse (k203: يوتر / يسجد) bağ yok
    assert verdict("ما من مسلم يغرس غرسا إلا كان له صدقة", "ما من مسلم يزرع غرسا إلا كان له صدقة") == "below"


def test_formula_heavy_needs_high_cover():
    ibn_masud = ("التحيات لله والصلوات والطيبات السلام عليك أيها النبي ورحمة الله وبركاته السلام علينا وعلى عباد "
                 "الله الصالحين أشهد أن لا إله إلا الله وأشهد أن محمدا عبده ورسوله")
    umar = ("التحيات لله الزاكيات لله الطيبات الصلوات لله السلام عليك أيها النبي ورحمة الله وبركاته السلام علينا "
            "وعلى عباد الله الصالحين أشهد أن لا إله إلا الله وأشهد أن محمدا عبده ورسوله")
    assert verdict(ibn_masud, umar) == "formula_dropped"
    assert verdict(ibn_masud, "قال " + ibn_masud) == "lafiz"
