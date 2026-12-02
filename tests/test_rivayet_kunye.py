"""E7: senet ayırma (`hadis_senet.py`), künyeler ve kimlik kaydı (`rivayet_kunye.py`)."""
import pytest

from risale_mcp import rivayet_kunye as rk
from risale_mcp.hadis_senet import split_unit

NIYYA = "إنما الأعمال بالنيات وإنما لكل امرئ ما نوى فمن كانت هجرته إلى دنيا يصيبها أو إلى امرأة ينكحها فهجرته إلى ما هاجر إليه"
OTHER = "من صام رمضان إيمانا واحتسابا غفر له ما تقدم من ذنبه ومن قام ليلة القدر إيمانا واحتسابا غفر له"


def unit(uid: str, text: str, how: str = "kaynak", node: str = "n1", order: int = 0) -> rk.Unit:
    u = rk.Unit(uid, uid.split("/")[0], order, node, how, segments=[text])
    u.words, u.spans, breaks = rk._tokenize(u.segments)
    start = 0
    for end in breaks:
        for p in range(start, end - rk.K + 1):
            u.shingles.setdefault(tuple(u.words[p:p + rk.K]), []).append(p)
        start = end
    return u


@pytest.fixture(autouse=True)
def no_quran(monkeypatch):
    monkeypatch.setattr(rk, "_quran_shingles", lambda: set())


# ------------------------------------------------------------------ senet

def test_source_split_takes_matn_and_drops_author_comment():
    s = split_unit("tirmidhi", {"text": "x", "isnad": "حدثنا قتيبة عن مالك", "matn": "لا تغضب قال أبو عيسى هذا حديث حسن"})
    assert (s.how, s.segments) == ("kaynak", ["لا تغضب"])


def test_guillemets_without_verdict():
    s = split_unit("musned", {"text": "حدثنا وكيع عن سفيان قال: «لا تغضب» «هذا حديث صحيح»"})
    assert s.how == "isaret" and s.segments == ["لا تغضب"]


def test_unsplit_keeps_whole_text():
    s = split_unit("musned", {"text": "كان ابن عمر يصلي"})
    assert s.how == "yok" and s.segments == ["كان ابن عمر يصلي"]


# ------------------------------------------------------------------ künye

def test_cluster_groups_shared_wording_and_keeps_other_hadith_out():
    units = [unit("bukhari/1", NIYYA, order=1), unit("muslim/1907", "قال " + NIYYA, order=2),
             unit("nasai/75", NIYYA.split(" ", 3)[3], order=3), unit("bukhari/38", OTHER, order=4)]
    ks, _ = rk.cluster(units, log=lambda *_: None)
    assert len(ks) == 1
    assert set(ks[0].members) == {"bukhari/1", "muslim/1907", "nasai/75"}
    assert ks[0].core == "nasai/75"                    # en kısa ayrılmış rivayet çekirdektir


def test_unsplit_report_joins_but_never_opens():
    units = [unit("musned/1", NIYYA, how="yok"), unit("musned/2", "حدثنا فلان " + NIYYA, how="yok")]
    ks, _ = rk.cluster(units, log=lambda *_: None)
    assert ks == []
    units.append(unit("bukhari/1", NIYYA))
    ks, _ = rk.cluster(units, log=lambda *_: None)
    assert len(ks) == 1 and ks[0].core == "bukhari/1" and len(ks[0].members) == 3


def test_pointer_joins_previous_report_of_same_chapter():
    units = [unit("muslim/1", NIYYA, order=1), unit("muslim/2", "عن عمر بمثله", order=2),
             unit("bukhari/1", NIYYA, order=3)]
    ks, _ = rk.cluster(units, log=lambda *_: None)
    assert rk.add_pointers(units, ks) == 1
    m = ks[0].members["muslim/2"]
    assert m["method"] == "kitap" and m["refers_to"] == "muslim/1"


def test_isnad_then_own_text_is_not_a_pointer():
    assert rk._is_pointer(unit("muslim/3", "بهذا الإسناد مثله"))
    assert not rk._is_pointer(unit("muslim/4", "بهذا الإسناد قال من أعتق رقبة مسلمة أعتق الله بكل عضو منه عضوا من النار"))


# ------------------------------------------------------------------ kimlik kaydı

def empty_registry() -> dict:
    return {"next": 1, "kunye": {}, "aliases": {}, "split_from": {}, "retired": {}}


def test_ids_are_kept_across_builds():
    reg = empty_registry()
    ids, reg = rk.assign_ids([["a/1", "b/1"], ["c/1", "d/1", "e/1"]], reg)
    assert ids == ["kunye/1", "kunye/2"]
    ids, reg = rk.assign_ids([["c/1", "d/1", "e/1", "f/1"], ["a/1", "b/1"], ["x/1", "y/1"]], reg)
    assert ids == ["kunye/2", "kunye/1", "kunye/3"]


def test_merge_alias_split_and_retire_never_reuse_ids():
    reg = empty_registry()
    rk.assign_ids([["a/1", "b/1", "c/1", "d/1"], ["e/1", "f/1"], ["g/1", "h/1"]], reg)
    # kunye/1 bölünür, kunye/2 kunye/1'in kalanına katılır, kunye/3 dağılır
    ids, reg = rk.assign_ids([["a/1", "b/1", "e/1", "f/1"], ["c/1", "d/1", "z/1"]], reg)
    assert ids[0] == "kunye/1"
    assert ids[1] == "kunye/4" and reg["split_from"]["kunye/4"] == "kunye/1"
    assert reg["aliases"]["kunye/2"] == "kunye/1"
    assert reg["retired"]["kunye/3"] == ["g/1", "h/1"]
    assert reg["next"] == 5
