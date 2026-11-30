"""S15.3: Otomatik modun kuralları ölçü setiyle kilitli (`tests/golden/yonlendirici.json`)."""

import json
from pathlib import Path

from risale_mcp import kipler, yonlendirici

SET = Path(__file__).parent / "golden" / "yonlendirici.json"


def test_router_matches_its_set():
    wrong = []
    for x in json.loads(SET.read_text(encoding="utf-8"))["questions"]:
        r = yonlendirici.choose(x["q"])
        if r.mode != x["mode"] or (x["mode"] == "tarama" and r.risale != x.get("risale", False)):
            wrong.append((x["q"][:70], x["mode"], r.mode, r.rule))
    assert not wrong, wrong


def test_router_modes_exist():
    for mode in ("ayet", "hadis", "tarama"):
        assert mode in kipler.KIPLER
    assert yonlendirici.choose("").mode is None
