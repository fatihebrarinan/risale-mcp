"""B16 Tur 28 (IS145): baskının ayraçsız yazıp adresini ardına koyduğu âyet (İbn Hişâm, Kurtubî) Kur'ân metniyle
doğrulanıp işaretlenir; tutmayan adres işaretlenmez."""
import pytest

from risale_mcp.paths import QURAN_PATH
from risale_mcp.quran import Match, Quran

pytestmark = pytest.mark.skipif(not QURAN_PATH.exists(), reason="quran.json yok")


@pytest.fixture(scope="module")
def q():
    return Quran.load()


def test_verse_before_its_address_is_found(q):
    text = ("قال الحسن: وأنزل الله تعالى فيمن ارتد عن إسلامه لذلك: وما جعلنا الرؤيا التي أريناك إلا فتنة للناس، "
            "والشجرة الملعونة في القرآن، ونخوفهم، فما يزيدهم إلا طغيانا كبيرا 17: 60.")
    [found] = q.locate_addressed(text)
    assert found.match == Match(17, 60, 60)
    assert text[found.start:found.end].startswith("وما جعلنا الرؤيا")
    assert text[found.start:found.end].endswith("طغيانا كبيرا")


def test_range_address_and_quote_spanning_verses(q):
    text = "قال تعالى: لإيلاف قريش. إيلافهم رحلة الشتاء والصيف. فليعبدوا رب هذا البيت 106: 1- 3"
    [found] = q.locate_addressed(text)
    assert found.match == Match(106, 1, 3)
    assert text[found.start:found.end].startswith("لإيلاف قريش")


def test_two_addresses_in_one_paragraph_each_take_their_own_words(q):
    text = "يقول الله تعالى: قتل أصحاب 85: 4 الأخدود، النار ذات الوقود، إذ هم عليها قعود 85: 4- 6."
    first, second = q.locate_addressed(text)
    assert text[first.start:first.end] == "قتل أصحاب" and first.match.sura == 85
    assert text[second.start:second.end].startswith("الأخدود") and second.match == Match(85, 4, 6)


def test_an_address_that_does_not_hold_is_not_marked(q):
    assert q.locate_addressed("حدثنا فلان عن فلان قال كذا وكذا في الجزء 2: 255") == []
    assert q.locate_addressed("وما جعلنا الرؤيا التي أريناك إلا فتنة للناس 2: 60") == []    # adres başka âyet
    assert q.locate_addressed("الحمد 1: 2") == []                                          # tek kelime
