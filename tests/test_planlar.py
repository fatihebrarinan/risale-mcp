"""PLANLAR.md'nin düzeni: "Sıradaki"de yalnız tablodaki işlerin ayrıntısı durur, biten iş oradan çıkar.

Kural belgenin başındadır (kullanıcının isteği, 2026-11-12: S1 ve S2 bittikten sonra ayrıntıları "Sıradaki"de
kalmıştı).
"""

import re
from pathlib import Path

PLANS = Path(__file__).resolve().parents[1] / "PLANLAR.md"
KAYIT = Path(__file__).resolve().parents[1] / "KAYIT.md"
FINISHED = "Biten işler (özet)"
LETTERS = "ESADB"
ID = rf"[{LETTERS}]\d+"


def sections(path: Path = PLANS) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts), 2)}


def _expand(cell: str) -> set[str]:
    m = re.fullmatch(rf"([{LETTERS}])(\d+)\s*[–-]\s*[{LETTERS}]?(\d+)", cell.strip())
    if m:
        return {f"{m[1]}{n}" for n in range(int(m[2]), int(m[3]) + 1)}
    return set(re.findall(ID, cell))


def table_ids(body: str) -> set[str]:
    ids: set[str] = set()
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 2 and re.match(ID, cells[1]):
            ids |= _expand(cells[1])
    return ids


def detail_ids(body: str) -> set[str]:
    """Ayrıntı başlıkları: `**D1. …**` ve `- D1.3 …` / `- B2 …` satırları (üst kimliğe indirilir)."""
    found = re.findall(rf"^\*\*({ID})\.", body, flags=re.M)
    found += re.findall(rf"^- ({ID})(?:\.\d+[a-z]?)?\s", body, flags=re.M)
    return set(found)


def test_next_details_are_in_table():
    s = sections()
    body = s["Sıradaki"]
    missing = detail_ids(body) - table_ids(body)
    assert not missing, f"'Sıradaki'de ayrıntısı olup tabloda olmayan işler (bittiyse Kayıt'a taşı): {sorted(missing)}"


def test_finished_not_in_next():
    """Biten işlerin özeti 2026-12-14'ten beri `KAYIT.md`'nin başındadır (kullanıcının kararı)."""
    finished = set(re.findall(rf"^- ({ID})\s", sections(KAYIT)[FINISHED], flags=re.M))
    nxt = sections()["Sıradaki"]
    both = finished & (table_ids(nxt) | detail_ids(nxt))
    assert not both, f"hem KAYIT.md › 'Biten işler'de hem 'Sıradaki'de: {sorted(both)}"


def test_ids_within_last_given():
    s = sections()
    m = re.search(r"Son verilen kimlikler: ([^(\n]+)", s["Adlandırma (kullanıcının kararı, 2026-11-09)"])
    last = {i[0]: int(i[1:]) for i in re.findall(ID, m[1])}
    assert set(last) == set(LETTERS)
    bodies = [s[k] for k in s if not k.startswith("Adlandırma")] + [sections(KAYIT)[FINISHED]]
    used = {i for b in bodies for i in re.findall(rf"(?<![\w.]){ID}(?![\d])", b)}
    over = sorted(i for i in used if int(i[1:]) > last[i[0]])
    assert not over, f"'Son verilen kimlikler'i aşan kimlikler (satırı güncelle): {over}"


SIMDI_HEADS = ("Şu an", "Kullanıcıdan beklenen", "Tarihli hatırlatmalar", "Kendi kendine süren")
SIMDI_MAX_LINES = 40


def test_simdi_stays_short():
    """"Şimdi" yalnız dört başlık taşır, bu sırayla; biten adım ("Son adım", "Önceki adım") ve haber yazılmaz
    (kullanıcının kararı, 2026-11-30: blok her adımda büyüyüp çorbaya dönmüştü)."""
    body = sections()["Sıradaki"]
    start = body.index("**Şimdi**")
    end = body.index("\n\n", start)
    block = body[start:end]
    heads = re.findall(r"^- \*\*([^*:]+?)(?::\s*[^*]*)?:?\*\*", block, flags=re.M)
    heads = [h.split(":")[0].strip() for h in heads]
    assert heads == list(SIMDI_HEADS), f"'Şimdi'nin başlıkları {list(SIMDI_HEADS)} olmalı, şu an: {heads}"
    assert not re.search(r"(Son|Önceki) adım", block.split("\n- ", 1)[1]), "'Şimdi'de biten adım yazılmaz"
    lines = block.count("\n") + 1
    assert lines <= SIMDI_MAX_LINES, f"'Şimdi' {lines} satır (en çok {SIMDI_MAX_LINES}): biteni KAYIT.md'ye taşı"


def test_order_notes_go_to_kayit():
    """"Şimdi" bloğu ile sıra tablosu arasında serbest metin durmaz: sıranın tarihli notları ve gerekçesi ("Sıra
    (kullanıcının kararı, …)", "Önceki (…)") `KAYIT.md` › "Sıradaki'nin notları"na yazılır, sıranın kendisi tabloda ve
    "Şu an"dadır (kullanıcının kararı, 2026-12-11: paragraf tablonun üçüncü kopyası olmuş, "Önceki"ler birikmişti)."""
    body = sections()["Sıradaki"]
    start = body.index("- **Şu an")
    table = body.index("\n| Sıra |", start)
    loose = [ln for ln in body[start:table].splitlines() if ln.strip() and not ln.startswith(("- ", "  "))]
    assert not loose, ("'Şimdi' ile sıra tablosu arasında madde dışı metin var; sıra notunu KAYIT.md › \"Sıradaki'nin "
                       f"notları\"na taşı, kararı ilgili işin maddesine yaz: {loose[:2]}")
    stray = re.findall(r"^Önceki \(\d{4}-\d{2}-\d{2}.*$", body, flags=re.M)
    assert not stray, f"'Sıradaki'de eski sıra notu (KAYIT.md › \"Sıradaki'nin notları\"na taşı): {stray[:3]}"
