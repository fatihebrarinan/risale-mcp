"""archive.org'dan Elmalılı'nın Hak Dîni Kur'ân Dili (E6, A yolu; `books/elmalili.py`).

    uv run python -m risale_mcp.fetch elmalili     # data/raw/archive_org/elmalili/metadata.json ve pdf/<sûre>.pdf

Öğenin üst verisi bir kez indirilir; her sûrenin "Text PDF"i (114) sûre numarasıyla kaydedilir, boyutu üst veriyle
denetlenir (tutmayan yeniden indirilir). Yalnız okuma yolu (`/download/`, `/metadata/`) kullanılır.
"""

import json
import urllib.parse
from pathlib import Path

from risale_mcp.sources.http import PoliteClient

ITEM = "ElmaliliKuranTefsiri"


def fetch(root: Path, client: PoliteClient, *, refresh: bool = False) -> list[int]:
    """İnen ya da zaten doğru olan sûreler; boyutu tutmayan kalırsa hata."""
    root.mkdir(parents=True, exist_ok=True)
    meta_path = root / "metadata.json"
    if refresh or not meta_path.exists():
        meta_path.write_bytes(client.get(f"https://archive.org/metadata/{ITEM}"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    (root / "pdf").mkdir(exist_ok=True)
    done, bad = [], []
    for f in meta["files"]:
        if f.get("format") != "Text PDF":
            continue
        sura = int(f["name"].split(" ")[0])
        path = root / "pdf" / f"{sura}.pdf"
        if refresh or not path.exists() or path.stat().st_size != int(f["size"]):
            path.write_bytes(client.get(f"https://archive.org/download/{ITEM}/{urllib.parse.quote(f['name'])}"))
        (done if path.stat().st_size == int(f["size"]) else bad).append(sura)
    if bad:
        raise SystemExit(f"archive.org: boyutu üst veriyle tutmayan sûreler: {sorted(bad)}")
    return sorted(done)
