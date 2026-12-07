"""B19.2: kitap sahibinin metinden sonraki sözü matn'dan ayrılır (`hadis_senet.collector_note`)."""

from risale_mcp.hadis_senet import collector_note, collector_note_text


def test_tirmizi_abu_isa():
    head, note = collector_note("tirmidhi", "لرزقتم كما يرزق الطير تغدو خماصا وتروح بطانا قال أبو عيسى هذا حديث حسن صحيح",
                                "حدثنا علي بن سعيد")
    assert head.endswith("وتروح بطانا") and note.startswith("قال أبو عيسى")


def test_tirmizi_glued_and_verdict_without_name():
    _, note = collector_note("tirmidhi", "فلم يرد عليهقال أبو عيسى هذا حديث حسن صحيح", "حدثنا نصر")
    assert note.startswith("قال أبو عيسى")
    head, note = collector_note("tirmidhi", "وتمنى على الله قال هذا حديث حسن قال ومعنى قوله", "حدثنا سفيان")
    assert head == "وتمنى على الله" and note.startswith("قال هذا حديث")
    head, note = collector_note("tirmidhi", "المرء مع من أحب وفي الباب عن علي وعبد الله قال أبو عيسى هذا حديث", "حدثنا")
    assert head == "المرء مع من أحب" and note.startswith("وفي الباب")


def test_abu_davud_trailing_collation_note():
    isnad = "حدثنا أبو بكر بن أبي شيبة ومسدد المعنى قالا ثنا سفيان"
    head, note = collector_note("abudawud", "ارحموا أهل الأرض يرحمكم من في السماء لم يقل مسدد مولى عبد الله بن عمرو", isnad)
    assert head.endswith("من في السماء") and note.startswith("لم يقل مسدد")


def test_narrative_and_mid_text_notes_stay():
    # "لم يقل" anlatının parçası (ardından gelen ad senette yok)
    assert collector_note("abudawud", "فخرج ولم يقل شيئا ثم رجع", "حدثنا قتيبة")[1] is None
    # notun ardında uzun metin: ortaya örülmüş, kesilmez
    long_tail = " ".join(["كلمة"] * 20)
    assert collector_note("abudawud", f"قال ولم يقل قتيبة القناع {long_tail}", "حدثنا قتيبة")[1] is None
    # "فقال أبو عبد الله" kıssanın içindeki biridir; Buhârî'de "قال أبو داود" Tayâlisî'dir
    assert collector_note("bukhari", "فقال أبو عبد الله نعم", "حدثنا")[1] is None
    assert collector_note("bukhari", "ليس نبي بعدي وقال أبو داود حدثنا شعبة", "حدثنا")[1] is None
    assert collector_note("malik", "قال مالك وهذا الأمر عندنا", "حدثني")[1] is None


def test_combined_vocalized_text_cut_only_after_chain():
    text = ("حَدَّثَنَا قُتَيْبَةُ، حَدَّثَنَا اللَّيْثُ، عَنْ أَبِي هُرَيْرَةَ، قَالَ قَالَ رَسُولُ اللَّهِ صلى الله عليه وسلم "
            "‏\"‏ الْمَرْءُ مَعَ مَنْ أَحَبَّ ‏\"‏ ‏.‏ قَالَ أَبُو عِيسَى هَذَا حَدِيثٌ حَسَنٌ")
    head, note = collector_note_text("tirmidhi", text)
    assert "أَحَبَّ" in head and note.startswith("قَالَ أَبُو عِيسَى")
    # senedin içindeki "قال أبو داود هو …" (Peygambere geçişten önce) ayrılmaz
    assert collector_note_text("abudawud", "حدثنا شعبة قال أبو داود هو ابن الحجاج عن قتادة")[1] is None
