"""D1 provası (PLANLAR.md D1, D4): sınanan birimi gizleyen prova profili, istem, yazdırma, okuma sayfası, notlar.

    uv run python scripts/taslak/d1-prova.py hazirla 11-12 [--istem tam|ince] [--db-yenile]   # veritabanları, ekler, istem, sızıntı testi
    uv run python scripts/taslak/d1-prova.py yazdir 11-12 [--istem tam|ince] [--kez 2] [--model claude-fable-5-2] [--effort high]
    (hazirla ve yazdir `--surum v1|v2` alır: v1 `docs/d1/prova-istemi.md`, v2 `prova-istemi-v2.md`; D8, döngünün 2. turu)
    uv run python scripts/taslak/d1-prova.py karsilastir 11-12    # taslaklar gizlenen metinle, ortak diziler
    uv run python scripts/taslak/d1-prova.py okuma                # okuma ve not sayfası: bütün birimler, data/d1/okuma.html
    uv run python scripts/taslak/d1-prova.py notlar [dosya.json…] # okuyucuların notlarını al, birim başına notlar.md

Gizleme kurulumda yapılır (çalışma anında süzgeç değil): yayındaki `genel` ve `tefsir` veritabanlarının kopyasından
sınanan birimin düğümleri (Türkçe ve Arapça İşârât) ve onlara bağlı her satır silinir; Osmanlıca İşârât bütünüyle
çıkar (birimleri Türkçeyle paralel değil, sınanan kısım ayrılamıyor; usul için Türkçe ve Arapça yeter). Anlamsal arama
vektörleri değişmez: dizin bölümleri veritabanından kurar, silinen bölümün vektörü kullanılmaz. Sızıntı testi gizlenen
cümlelerin 6 kelimelik dizilerini (Kur'ân'da geçenler hariç) prova veritabanlarında ve istemde arar.

İstemin iki biçimi (`--istem`): `tam` Ek 3'te İşârât'ın Arapça aslının tamamını verir (`istem.md`, `sizinti.md`), `ince`
yalnız birimin `ince` listesindeki bölümlerini (`istem-ince.md`, `sizinti-ince.md`); kalanı eklentidedir. Veritabanları
iki biçimde ortaktır: varsa yeniden kurulmaz (`--db-yenile` ile kurulur), taslaklar aynı gizlemeyle karşılaştırılsın.

Çıktılar iki yerde (D4, 2026-11-12):
- `data/interim/d1-prova/<birim>/`: yeniden üretilebilenler (`risale.db`, `tefsir.db`, ekler, istem, sızıntı raporları,
  `mcp.json`).
- `data/d1/` (kendi git deposu, uzak kopyası özel depoda; README): yeniden üretilemeyenler. `provalar/<birim>/`
  `taslak-<n>.md`, `.json`, `.jsonl` (döküm), `karsilastirma.md`, `notlar.md`; `notlar/` okuyucuların dışa aktardığı
  dosyalar; `okuma.html` okuma ve not sayfası (taslakları taşır: açık adreste durmaz, dosya olarak paylaşılır).
Taslağı yazan oturum proje dışında, boş bir klasörde, yerleşik araçlar kapalı çalışır (golden.py ile aynı düzen).
"""

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from risale_mcp.normalize import search_words, tr_lower
from risale_mcp.paths import DATA_DIR, DIST_DIR, INTERIM_DIR, ROOT

GENEL_DB = DIST_DIR / "genel" / "risale.db"
TEFSIR_DB = DIST_DIR / "tefsir" / "risale.db"
OUT = INTERIM_DIR / "d1-prova"                # yeniden üretilebilenler: prova veritabanları, ekler, istem, sızıntı
KEEP = DATA_DIR / "d1"                         # yeniden üretilemeyenler: kendi git deposu (README)
DRAFTS = KEEP / "provalar"                     # taslaklar, dökümler, karşılaştırma, okuma notları
HADIS_DB = DIST_DIR / "hadis" / "hadis.db"
PROMPT = ROOT / "docs" / "d1" / "prova-istemi.md"
# Döngünün turları (`docs/d1/dongu.md`): istemin sürümü; v1 dosyası değişmez, ayrılmış birimde eski ve yeni yan yana
PROMPTS = {"v1": PROMPT, "v2": ROOT / "docs" / "d1" / "prova-istemi-v2.md"}


def istem_files(istem: str, surum: str) -> tuple[str, str]:
    """İstem ve sızıntı raporunun dosya adları; v1'in adları eskisi gibi (1. turun kayıtları bozulmasın)."""
    name, report = ISTEM[istem]
    if surum == "v1":
        return name, report
    return name.replace(".md", f"-{surum}.md"), report.replace(".md", f"-{surum}.md")
OZET = ROOT / "docs" / "d1" / "usul-ozeti.md"
CIZELGE = ROOT / "docs" / "d1" / "birim-cizelgesi.md"
DROP_WORKS = ("isaratul-icaz-osmanlica",)
N = 6                                   # sızıntı testinde kelime dizisi uzunluğu
LEAK_MIN = 3        # bir cümle ya da istem en az bu kadar ortak dizi paylaşırsa sızıntı (≈8 ardışık kelime); 1–2 kalıp ibaredir
TIMEOUT = 2 * 60 * 60
PARENT_ENV = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_JOB_DIR")

# Birim başına: gizlenen düğümler ve eklerden çıkarılacaklar (eski, yeni). Ek düzeltmeleri yalnız sınanan birimden
# alınmış örnekleri ve bilgileri çıkarır; yerine o birim hakkında ipucu veren bir not konmaz.
UNITS = {
    "11-12": {
        "sura": 2, "ayahs": (11, 12), "sura_name": "Bakara", "olcu": "Bakara 9–10, 13, 14–15, 16",
        # ince istemin Ek 3'ü: komşu birimler ve Bakara 17–20'nin nazarî girişi (tam bölüm kimlikleri, alt bölümsüz)
        "ince": ("isaratul-icaz-arabi/sure-i-bakara/8", "isaratul-icaz-arabi/sure-i-bakara/9-10-ayetlerin-tefsiri",
                 "isaratul-icaz-arabi/sure-i-bakara/13", "isaratul-icaz-arabi/sure-i-bakara/14-15-ayetlerin-tefsiri",
                 "isaratul-icaz-arabi/sure-i-bakara/16", "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri",
                 "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil",
                 "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil-2"),
        "nodes": ("isaratul-icaz/sure-i-bakara/11-12-ayetlerin-tefsiri",
                  "isaratul-icaz-arabi/sure-i-bakara/11-12-ayetlerin-tefsiri"),
        "ozet": [
            # 4.2: temsil örneği eserde yalnız bu birimde geçiyor; örnek de, ona dayanan "birinci araç" cümlesi de çıkar.
            # Silmeler (None) önce: değiştirmeler bloğun çevresini birleştirir.
            (None, "isaratul-icaz-arabi/sure-i-bakara/11-12-ayetlerin-tefsiri/c004"),
            (None, "isaratul-icaz/sure-i-bakara/11-12-ayetlerin-tefsiri/c011"),
            ("Cümlelerin birbirini nasıl istediği gösterilir. İki ana araç vardır. Birincisi temsildir: âyette söylenen "
             "ve söylenmeyen cümlelerin zinciri bir misalle kurulur.\n\n", "Cümlelerin birbirini nasıl istediği gösterilir. "),
            ("İkincisi dinleyenin zihnidir: her cümleden", "Ana aracı dinleyenin zihnidir: her cümleden"),
            ("| 9–10, 11–12, 13, 14–15, 16 |", "| 9–10, 13, 14–15, 16 |"),
        ],
        # okuma sayfası: gizlenen metnin vecihleri (ilk cümle; `son` sonrası sonraki âyetin satırıdır)
        "sections": {
            "isaratul-icaz-arabi": {"V1": "c001", "V2": "c004", "V3": "c014", "son": "c051"},
            "isaratul-icaz": {"Âyet": "c001", "V1": "c002", "V2": "c011", "V3": "c023", "son": "c080"},
        },
        "cizelge": [
            (None, "| 11–12 |"),                                                       # çizelge satırı
            ("(`B/11-12-ayetlerin-tefsiri/c037`..`c050`; `B/14-15-ayetlerin-tefsiri/c035`..`c036`)",
             "(`B/14-15-ayetlerin-tefsiri/c035`..`c036`)"),
        ],
    },
    # D8, döngünün 2. turu (kullanıcının seçimi, 2026-11-14): kıssa ve mu'cize türü, 11–12 büyüklüğünde, D5'in
    # başlayacağı Bakara 34'ten hemen önceki birim. Birim alt bölümlüdür: Arapçada her şey `mukaddime` altında (asıl
    # 31. âyetin ortasında "تمت بوفاء" ile biter), Türkçede âyet ve meal düğümün kendisinde, sonra mukaddime ve üç
    # vecih ayrı bölümler (Türkçede 31–33'ün devamı var). İnce Ek 3: önceki üç birim (sonrası yok: İşârât burada
    # biter) ve 11–12'deki gibi Bakara 17–20'nin nazarî girişi (istem onu anar).
    "31-33": {
        "sura": 2, "ayahs": (31, 33), "sura_name": "Bakara", "olcu": "Bakara 11–12, 13, 14–15",
        "ince": ("isaratul-icaz-arabi/sure-i-bakara/28", "isaratul-icaz-arabi/sure-i-bakara/28/mesele-01",
                 "isaratul-icaz-arabi/sure-i-bakara/28/mesele-02", "isaratul-icaz-arabi/sure-i-bakara/28/mesele-03",
                 "isaratul-icaz-arabi/sure-i-bakara/28/mesele-04", "isaratul-icaz-arabi/sure-i-bakara/28/mesele-05",
                 "isaratul-icaz-arabi/sure-i-bakara/29", "isaratul-icaz-arabi/sure-i-bakara/29/mesele-01",
                 "isaratul-icaz-arabi/sure-i-bakara/29/mesele-02", "isaratul-icaz-arabi/sure-i-bakara/29/mesele-03",
                 "isaratul-icaz-arabi/sure-i-bakara/30", "isaratul-icaz-arabi/sure-i-bakara/30/mukaddime",
                 "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri",
                 "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil",
                 "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil-2"),
        "nodes": ("isaratul-icaz/sure-i-bakara/31-33-ayetlerin-tefsiri",
                  "isaratul-icaz-arabi/sure-i-bakara/31-33-ayetlerin-tefsiri"),
        "ozet": [
            (None, "| 31–33 |"),                                                       # 3.x vecih düzeni çizelgesi
            ("| 2 (kayıtların tecâvübü), 17–20 (temsil), 31–33 (kıssa ve mu'cize) |",
             "| 2 (kayıtların tecâvübü), 17–20 (temsil) |"),                         # mukaddimenin (c) durumu
        ],
        # yerel kimlikler birimin düğümüne göre (`d1-prova.unit_sentences`); `son` yok: birim İşârât'ın sonu
        "sections": {
            "isaratul-icaz-arabi": {"Mukaddime": "mukaddime/c001", "V1": "mukaddime/c019", "V2": "mukaddime/c025",
                                    "V3": "mukaddime/c034"},
            "isaratul-icaz": {"Âyet": "c001", "Mukaddime": "mukaddime/c001", "V1": "vecih-01/c001",
                              "V2": "vecih-02/c001", "V3": "vecih-03/c001"},
        },
        "cizelge": [
            (None, "| 31–33 |"),                                                       # çizelge satırı
            (", `B/29/c001`, `B/31-33-ayetlerin-tefsiri/mukaddime/c018`.", ", `B/29/c001`."),
            ("17–20 (temsil: belâgat-ı nazm, on iki mesele), 31–33 (kıssa ve mu'cize), 2 (kayıtların tecâvübü) | "
             "`B/17-20-ayetlerin-tefsiri/fasil-2/c011`..`c012`; `B/31-33-ayetlerin-tefsiri/mukaddime/c003`; `B/2/mukaddime/c001` |",
             "17–20 (temsil: belâgat-ı nazm, on iki mesele), 2 (kayıtların tecâvübü) | "
             "`B/17-20-ayetlerin-tefsiri/fasil-2/c011`..`c012`; `B/2/mukaddime/c001` |"),
            ("(7, 17–20, 21–22, 23–24, 30, 31–33)", "(7, 17–20, 21–22, 23–24, 30)"),
            ("7. **Arapça asıl 31. âyetin ortasında biter** (`B/31-33-ayetlerin-tefsiri/mukaddime/c051`: \"تمت بوفاء\"); "
             "Türkçe tercümede 31–33'ün devamı vardır.\n", ""),
        ],
    },
}


# D12.5'in geliştirme birimleri (kullanıcının kararı, 2026-11-16; PLANLAR.md D12): 9–10, 13, 14–15, 16. Kısa, 11–12
# türü, mukaddimesiz. **Türkçe tercümenin düğüm sınırları âyetlerle örtüşmez** (erisale'nin sayfa bölmesi, 2026-11-16
# görüldü): 13'ün Türkçesi `14-15` düğümünün c001–c010'unda sürer, 14–15'inki `16`nın c001–c003'ünde. Gizleme düğüm
# düzeyindedir: o komşu Türkçe düğüm de bütünüyle silinir (fazla gizlemek zararsız; Arapçası görünür kalır). Gizlenen
# metnin kendisi (envanter, masa) `parcalar` ile kesin aralıktır: [(düğüm, ilk, son)], ilk ve son dahil, None uçta.
B_AR, B_TR = "isaratul-icaz-arabi/sure-i-bakara/", "isaratul-icaz/sure-i-bakara/"
_TEMSIL = ("isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri",
           "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil",
           "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/fasil-2")
_BIRIM_SATIRI = ("| 9–10, 11–12, 13, 14–15, 16 |", "9–10, 11–12, 13, 14–15, 16")


def _dev_unit(key: str, ayahs: tuple[int, int], node: str, label: str, olcu: str, ince: tuple[str, ...],
              tr_parts: list[tuple[str, str | None, str | None]], sections: dict, ozet: list, cizelge: list) -> dict:
    others = ", ".join(x for x in _BIRIM_SATIRI[1].split(", ") if x != label)
    tr_nodes = [B_TR + n for n, _, _ in tr_parts]
    return {"sura": 2, "ayahs": ayahs, "sura_name": "Bakara", "olcu": olcu, "dev": True,
            "ince": tuple(B_AR + x for x in ince) + _TEMSIL,
            "nodes": (tr_nodes[0], B_AR + node, *tr_nodes[1:]),
            "parcalar": {"isaratul-icaz": [(B_TR + n, a, b) for n, a, b in tr_parts]},
            "sections": sections,
            "ozet": [(_BIRIM_SATIRI[0], f"| {others} |")] + ozet,
            "cizelge": [(None, f"| {label} |")] + cizelge}


UNITS.update({
    "9-10": _dev_unit(
        "9-10", (9, 10), "9-10-ayetlerin-tefsiri", "9–10", "Bakara 11–12, 13, 14–15, 16",
        ("8", "11-12-ayetlerin-tefsiri", "13"), [("9-10-ayetlerin-tefsiri", None, None)],
        {"isaratul-icaz-arabi": {"V1": "c001", "V2": "c011", "V3": "c038", "son": "c100"},
         "isaratul-icaz": {"Âyet": "c001", "V1": "c002", "V2": "c003", "V3": "c042"}},
        [("(3: zekât ve ribâ; 7: ebedî ceza; 9–10: kizb ve sıdk)", "(3: zekât ve ribâ; 7: ebedî ceza)")],
        [("(3: zekât ve ribâ; 9–10: kizb ve sıdk; 7: ebedî ceza üzerine S–C)", "(3: zekât ve ribâ; 7: ebedî ceza üzerine S–C)")]),
    "13": _dev_unit(
        "13", (13, 13), "13", "13", "Bakara 9–10, 11–12, 14–15, 16",
        ("9-10-ayetlerin-tefsiri", "11-12-ayetlerin-tefsiri", "14-15-ayetlerin-tefsiri"),
        [("13", None, None), ("14-15-ayetlerin-tefsiri", None, "c010")],
        {"isaratul-icaz-arabi": {"V1": "c001", "V2": "c003", "V3": "c009", "son": "c047"},
         "isaratul-icaz": {"Âyet": "c001", "V1": "c004", "V2": "c008", "V3": "c023"}},
        [], []),
    "14-15": _dev_unit(
        "14-15", (14, 15), "14-15-ayetlerin-tefsiri", "14–15", "Bakara 9–10, 11–12, 13, 16",
        ("11-12-ayetlerin-tefsiri", "13", "16"),
        [("14-15-ayetlerin-tefsiri", "c011", None), ("16", None, "c003")],
        {"isaratul-icaz-arabi": {"V1": "c001", "V2": "c002", "V3": "c018", "son": "c064"},
         "isaratul-icaz": {"Âyet": "c011", "V1": "c012", "V2": "c013", "V3": "c067"}},
        [],
        [("Örn. `B/14-15-ayetlerin-tefsiri/c033` (ilâ / mea), ", "Örn. "),
         ("; `B/14-15-ayetlerin-tefsiri/c024`: te'kid beklenirken terk)", ")"),
         ("(`B/11-12-ayetlerin-tefsiri/c037`..`c050`; `B/14-15-ayetlerin-tefsiri/c035`..`c036`)",
          "(`B/11-12-ayetlerin-tefsiri/c037`..`c050`)")]),
    "16": _dev_unit(
        "16", (16, 16), "16", "16", "Bakara 9–10, 11–12, 13, 14–15",
        ("13", "14-15-ayetlerin-tefsiri"), [("16", "c004", None)],
        {"isaratul-icaz-arabi": {"V1": "c001", "V2": "c004", "V3": "c006", "son": "c024"},
         "isaratul-icaz": {"Âyet": "c004", "V1": "c006", "V2": "c014", "V3": "c021"}},
        [], []),
})
# Sızıntı testinin elle incelenip kabul edilen ortak cümleleri (2026-11-16): müellifin başka eserlerdeki kendi
# düsturu, İşârât'ın 9–10 sonundaki kizb ve sıdk dersinde de geçer; usul "Risale'de işlenmişse oraya atıfla" der.
_DUSTUR = "müellifin düsturu, başka eserinde; İşârât'ın sızması değil"
UNITS["9-10"]["sizinti_kabul"] = {s: _DUSTUR for s in ("hutbe-i-samiye/cuz-01/c125", "hakikat-cekirdekleri/kelime-02/c020",
                                                       "mektubat-osmanlica/035/c125")}
DEV_UNITS = ("9-10", "13", "14-15", "16")

# D15'in saklı birimleri (PLANLAR.md D15; kullanıcının kararları 2026-11-17 ve 2026-11-19). 30 D5.0'ın kabul birimidir,
# buraya girmez. Ek düzeltmeleri usul özetinden ve birim çizelgesinden yalnız o birimden alınmış örnekleri ve
# yalnız ona dayanan kuralları çıkarır (11–12'nin ilkesi).
_SATIR_MAKSAT_OZET = "4 (haşir), 21–22 (ibadet, tevhid), 23–24 (nübüvvet)"
UNITS.update({
    # 21–22 (maksat birimi; D15.1). Arapçada bütün birim `mukaddime` düğümündedir (iki mukaddime: ibadet c001,
    # Sâni'in delilleri c046; vecihler c124, c129, c160; c273 sonraki âyetin satırı). Türkçede iki ayrı bölüm (21 ve
    # 22, alt bölümlü); vecihler 22'nin "Delil-i İmkânî"sindedir. İnce Ek 3: 16 ve sonraki birim 23–24 (önceki birim
    # 17–20 kaynak dosyasında tam), 11–12 gibi 17–20'nin nazarî girişi.
    "21-22": {
        "sura": 2, "ayahs": (21, 22), "sura_name": "Bakara", "olcu": "Bakara 17–20, 23–24",
        "ince": (B_AR + "16", *(B_AR + "23-24-ayetlerin-tefsiri-nubuvvet-hakkinda" + x for x in
                               ("", "/mukaddime", *(f"/mesele-0{k}" for k in range(1, 8))))) + _TEMSIL,
        "nodes": (B_TR + "21", B_AR + "21-22-ayetlerin-tefsiri", B_TR + "22"),
        "parcalar": {"isaratul-icaz": [(B_TR + "21", None, None), (B_TR + "22", None, None)]},
        "sections": {
            "isaratul-icaz-arabi": {"Mukaddime": "mukaddime/c001", "V1": "mukaddime/c124", "V2": "mukaddime/c129",
                                    "V3": "mukaddime/c160", "son": "mukaddime/c273"},
            "isaratul-icaz": {"Âyet": "c001", "Mukaddime": "mukaddime/c001", "V1": "delil-i-imkani/c011",
                              "V2": "delil-i-imkani/c025", "V3": "delil-i-imkani/c073"},
        },
        "ozet": [
            (None, "| 21–22 | V1, V2, V3 (sıralı)"),                                 # vecih düzeni çizelgesi
            ("Bakara 4, 21–22, 23–24, 25, 28, 29, 30", "Bakara 4, 23–24, 25, 28, 29, 30"),
            (_SATIR_MAKSAT_OZET, "4 (haşir), 23–24 (nübüvvet)"),
            (" (yukarıdaki iki cümle; `isaratul-icaz-arabi/sure-i-bakara/21-22-ayetlerin-tefsiri/mukaddime/c051`)",
             " (yukarıdaki iki cümle)"),
            ("- Mukaddimedeki her delil âyetin bir lafzına bağlanır (`isaratul-icaz-arabi/sure-i-bakara/21-22-ayetlerin-"
             "tefsiri/mukaddime/c075`, `isaratul-icaz-arabi/sure-i-bakara/21-22-ayetlerin-tefsiri/mukaddime/c076`): "
             "mesele âyetten kopuk bir risale değildir.\n", ""),
        ],
        "cizelge": [
            (None, "| 21–22 | `B/21-22"),                                            # çizelge satırı
            ("dokuz yerde", "sekiz yerde"),
            (", `B/21-22-ayetlerin-tefsiri/mukaddime/c123`", ""),
            (_SATIR_MAKSAT_OZET, "4 (haşir), 23–24 (nübüvvet)"),
            ("; `B/21-22-ayetlerin-tefsiri/mukaddime/c051`;", ";"),
            ("(`B/4/c070`, `B/21-22-ayetlerin-tefsiri/mukaddime/c051`, ", "(`B/4/c070`, "),
            ("- Mukaddimedeki her delil **âyetin bir lafzına bağlanır** (`B/21-22-ayetlerin-tefsiri/mukaddime/c075`, "
             "`c076`): mesele âyetten kopuk bir risale değildir.\n", ""),
            ("(7, 17–20, 21–22, 23–24, 30, 31–33)", "(7, 17–20, 23–24, 30, 31–33)"),
            ("; `B/21-22-ayetlerin-tefsiri/mukaddime/c125`..`c127`: iltifat)", ")"),
        ],
    },
})

# 26–27 (mağlata cevabı; D15.2, 2026-11-20). İki dilde de tek düğüm. Arapçada c001 üç vechin genel girişi, V1 c002
# (levâhık, sonra sevâbık; üç mağlataya cevap V1'in içinde), V2 c035, V3 c112; c204 sonraki âyetin (28) satırı.
# Türkçede âyet ve meal c001–c007, V1 c008, V2 c105, V3 c239. İnce Ek 3: 23–24 ve 17–20'nin nazarî girişi (önceki birim
# 25 kaynak dosyasında tam; 28 saklı birim, D15.3: girmez). Usul özetinin 3.3'ü ("saat milleri") bütünüyle bu
# birimden: başlığıyla çıkar (21–22'nin "her delil bir lafza bağlanır" kuralı gibi).
UNITS.update({
    "26-27": {
        "sura": 2, "ayahs": (26, 27), "sura_name": "Bakara", "olcu": "Bakara 23–24, 25",
        "ince": tuple(B_AR + "23-24-ayetlerin-tefsiri-nubuvvet-hakkinda" + x for x in
                      ("", "/mukaddime", *(f"/mesele-0{k}" for k in range(1, 8)))) + _TEMSIL,
        "nodes": (B_TR + "26-27-ayetlerin-tefsiri", B_AR + "26-27-ayetlerin-tefsiri"),
        "sections": {
            "isaratul-icaz-arabi": {"V1": "c001", "V2": "c035", "V3": "c112", "son": "c204"},
            "isaratul-icaz": {"Âyet": "c001", "V1": "c008", "V2": "c105", "V3": "c239"},
        },
        "ozet": [
            (None, "`isaratul-icaz/sure-i-bakara/26-27-ayetlerin-tefsiri/c241`"),
            (None, "`isaratul-icaz/sure-i-bakara/26-27-ayetlerin-tefsiri/c242`"),
            (None, "`isaratul-icaz-arabi/sure-i-bakara/26-27-ayetlerin-tefsiri/c112`"),
            ("### 3.3 Saat milleri: âyet, cümle ve hey'et aynı maksadın etrafında döner\n\n", ""),
            (None, "`isaratul-icaz/sure-i-bakara/26-27-ayetlerin-tefsiri/c008`"),
            (None, "`isaratul-icaz/sure-i-bakara/26-27-ayetlerin-tefsiri/c009`"),
            (None, "`isaratul-icaz-arabi/sure-i-bakara/26-27-ayetlerin-tefsiri/c001`"),
            (None, "| 26–27 | V1, V2, V3 (sıralı)"),
            ("3.2'deki ilkenin beyti üç yerde geçer", "3.2'deki ilkenin beyti iki yerde geçer"),
            (", `isaratul-icaz-arabi/sure-i-bakara/26-27-ayetlerin-tefsiri/c113`", ""),
        ],
        "cizelge": [
            (None, "| 26–27 | `B/26-27"),
            ("dokuz yerde", "sekiz yerde"),
            (", `B/26-27-ayetlerin-tefsiri/c001`, `B/28/c001`", ", `B/28/c001`"),
            ("; `B/26-27-ayetlerin-tefsiri/c001`..`c004`: sevâbık, levâhık, mecmû", ""),
            ("- 26–27'de mukaddime yoktur: itirazlara cevap V1'in içindedir. 9–16'da", "- 9–16'da"),
            ("; `B/26-27-ayetlerin-tefsiri/c155`..`c176`: iki silsile", ""),
        ],
    },
})

# 28 (lafız tahkiki; D15.3, 2026-11-20). Arapça: c001 genel giriş, V1 c002, V2 c007 (beş mesele V2'nin içinde,
# mesele-01..05), V3 mesele-05/c011, mesele-05/c041 sonraki âyetin (29) satırı. Türkçe: âyet c001, V1 c005, V2 c019,
# beş mesele, tetimme; V3 tetimme/c010. **D5'in şartı (D5.0.5, kullanıcının kararı 2026-11-19):** kaynak dosyasının 1.
# bölümü İşârât'ın 26–27'si değil 26–27'nin h9 taslağı (`onceki_taslak`); İşârât'ın 26–27'si prova veritabanından da
# gizlenir (`ek_gizle`; sızıntı testi yalnız 28'e bakar). İnce Ek 3: 23–24 ve 17–20'nin nazarî girişi.
UNITS.update({
    "28": {
        "sura": 2, "ayahs": (28, 28), "sura_name": "Bakara", "olcu": "Bakara 23–24, 25",
        "ince": tuple(B_AR + "23-24-ayetlerin-tefsiri-nubuvvet-hakkinda" + x for x in
                      ("", "/mukaddime", *(f"/mesele-0{k}" for k in range(1, 8)))) + _TEMSIL,
        "nodes": (B_TR + "28", B_AR + "28"),
        "ek_gizle": (B_TR + "26-27-ayetlerin-tefsiri", B_AR + "26-27-ayetlerin-tefsiri"),
        "onceki_taslak": ("26-27", 1),
        "sections": {
            "isaratul-icaz-arabi": {"V1": "c001", "V2": "c007", "V3": "mesele-05/c011", "son": "mesele-05/c041"},
            "isaratul-icaz": {"Âyet": "c001", "V1": "c005", "V2": "c019", "V3": "tetimme/c010"},
        },
        "ozet": [
            (None, "`isaratul-icaz/sure-i-bakara/28/c005`"),
            (None, "`isaratul-icaz-arabi/sure-i-bakara/28/c001`"),
            (None, "| 28 | V1, V2, V3 (sıralı)"),
            ("Bakara 4, 21–22, 23–24, 25, 28, 29, 30", "Bakara 4, 21–22, 23–24, 25, 29, 30"),
            ("| (d) Bir lafız tahkik ister | 28 (her cümleye bir mesele), 29 (üç lafız) |", "| (d) Bir lafız tahkik ister | 29 (üç lafız) |"),
            ("4'te son cümlenin nüktelerinden önce; 28 ve 29'da V2'nin içinde.\n- Münafıklar", "4'te son cümlenin nüktelerinden önce; 29'da V2'nin içinde.\n- Münafıklar"),
        ],
        "cizelge": [
            (None, "| 28 | `B/28"),
            ("dokuz yerde", "sekiz yerde"),
            (", `B/28/c001`, `B/29/c001`", ", `B/29/c001`"),
            ("; `B/28/c002`..`c003`: sonraki üç âyetle dizi", ""),
            ("| 29 (cemîan, sümme, seb'a), 28 (her cümleye bir mesele) | `B/29/c011`..`c012`; `B/28/c013` |",
             "| 29 (cemîan, sümme, seb'a) | `B/29/c011`..`c012` |"),
            ("4'te son cümlenin nüktelerinden önce; 28 ve 29'da V2'nin içinde.", "4'te son cümlenin nüktelerinden önce; 29'da V2'nin içinde."),
        ],
    },
})

# 29 (lafız tahkiki; h11'in sınaması, 2026-11-20). Arapça: c001 genel giriş, V1 c002, V2 c010 (üç mesele: cemîan,
# sümme, seb'a; mesele-03/c030'dan cümlelerin nazmı), V3 mesele-03/c051; mesele-03/c085'ten sonrası 30'un başı (âyet
# satırı ve "مقدمة"; gizlenir, zararsız). Türkçe tercüme cümle cümle düzenli (cumle-01..04 nazmı ve hey'eti birlikte
# verir): yalnız âyet c001, V1 c002, V2 c015 (geri kalanı). İnce Ek 3: 23–24 ve 17–20'nin nazarî girişi (28 ve 30
# girmez). Usul özetinden ve çizelgeden 29'un örnekleri ve yalnız ona dayanan "tatbik" cümlesi çıkar.
UNITS.update({
    "29": {
        "sura": 2, "ayahs": (29, 29), "sura_name": "Bakara", "olcu": "Bakara 23–24, 25",
        "ince": tuple(B_AR + "23-24-ayetlerin-tefsiri-nubuvvet-hakkinda" + x for x in
                      ("", "/mukaddime", *(f"/mesele-0{k}" for k in range(1, 8)))) + _TEMSIL,
        "nodes": (B_TR + "29", B_AR + "29"),
        "sections": {
            "isaratul-icaz-arabi": {"V1": "c001", "V2": "c010", "V3": "mesele-03/c051", "son": "mesele-03/c085"},
            "isaratul-icaz": {"Âyet": "c001", "V1": "c002", "V2": "c015"},
        },
        "ozet": [
            (None, "`isaratul-icaz-arabi/sure-i-bakara/29/c011`"),
            (None, "`isaratul-icaz/sure-i-bakara/29/c017`"),
            (None, "| 29 | V1, V2, V3 (sıralı)"),
            ("Bakara 4, 21–22, 23–24, 25, 28, 29, 30", "Bakara 4, 21–22, 23–24, 25, 28, 30"),
            ("| (d) Bir lafız tahkik ister | 28 (her cümleye bir mesele), 29 (üç lafız) |", "| (d) Bir lafız tahkik ister | 28 (her cümleye bir mesele) |"),
            ("4'te son cümlenin nüktelerinden önce; 28 ve 29'da V2'nin içinde.\n- Münafıklar", "4'te son cümlenin nüktelerinden önce; 28'de V2'nin içinde.\n- Münafıklar"),
            (" Müellif yer yer zamanının fenniyle tatbik yapar ve bunu \"caizdir\" diye kayıtlar (`isaratul-icaz-arabi/sure-i-bakara/29/mesele-02/c010`); ardından ikinci cevabı verir: Kur'ân'ın maksadı hilkat tarihi dersi değildir (`isaratul-icaz-arabi/sure-i-bakara/29/mesele-02/c017`).", ""),
        ],
        "cizelge": [
            (None, "| 29 | `B/29"),
            ("dokuz yerde", "sekiz yerde"),
            (", `B/29/c001`, `B/31-33", ", `B/31-33"),
            ("| 29 (cemîan, sümme, seb'a), 28 (her cümleye bir mesele) | `B/29/c011`..`c012`; `B/28/c013` |",
             "| 28 (her cümleye bir mesele) | `B/28/c013` |"),
            ("4'te son cümlenin nüktelerinden önce; 28 ve 29'da V2'nin içinde.", "4'te son cümlenin nüktelerinden önce; 28'de V2'nin içinde."),
            (", `B/4/c159`, `B/29/mesele-03/c051`)", ", `B/4/c159`)"),
            (" Müellif yer yer zamanının fenniyle \"tatbik\" yapar ve bunu \"caizdir\" diye kayıtlar (`B/29/mesele-02/c010`); ardından ikinci cevabı verir: Kur'ân hilkat tarihi dersi değildir (`B/29/mesele-02/c017`).", ""),
        ],
    },
})

# 29'un sızıntı testi (2026-11-20, elle incelendi): 28'in ilk cümlesi, müellifin birim başı kalıbı.
UNITS["29"]["sizinti_kabul"] = {"isaratul-icaz-arabi/sure-i-bakara/28/c001": "müellifin birim başı kalıbı; kalıp ibare"}
UNITS["29"]["sizinti_kabul_ibare"] = {"اعلم أن لهذه الآية أيضاً الوجوه الثلاثة النظمية": "müellifin birim başı kalıbı"}

# 28'in sızıntı testi (2026-11-20, elle incelendi): 29'un ilk cümlesi, müellifin birim başlarındaki kalıbı
# («اعلم أن لهذه الآية أيضاً الوجوه الثلاثة النظمية»); usul özetinde de aynı kalıp başka birimlerden alıntılı.
UNITS["28"]["sizinti_kabul"] = {"isaratul-icaz-arabi/sure-i-bakara/29/c001": "müellifin birim başı kalıbı; kalıp ibare"}
UNITS["28"]["sizinti_kabul_ibare"] = {"اعلم أن لهذه الآية أيضاً الوجوه الثلاثة النظمية": "müellifin birim başı kalıbı"}

# 26–27'nin sızıntı testi (2026-11-20, elle incelendi): meşhur beyitler («وفي كل شيء له آية», «عباراتنا شتى»,
# "cümlenin maksûdu bir"), müellifin Muhâkemât'taki kelâm düsturu (emsal 9–10).
UNITS["26-27"]["sizinti_kabul_ibare"] = {
    "عباراتنا شتى وحسنك واحد وكل إلى ذاك الجمال يشير": "meşhur beyit; usul özeti İşârât'ın üç yerinden alıntılıyor, 26–27 de nakleder",
}
UNITS["26-27"]["sizinti_kabul"] = {**{s: _DUSTUR for s in (
    "muhakemat/makale-02/mesele-04/c001",
)}, **{s: "meşhur beyit; kalıp ibare" for s in (
    "divan-i-harb-i-orfi/hurriyete-hitab/hakikat-05/c026",
    "muhakemat/makale-03/maksad-01/delil-02/c153",
    "isaratul-icaz/sure-i-bakara/2/misal-01/c007",
    "isaratul-icaz/sure-i-bakara/22/tevhide-geciyoruz/c009",
    "isaratul-icaz-arabi/sure-i-bakara/2/mukaddime/c002",
    "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/mesele-04/c002",
    "isaratul-icaz-arabi/sure-i-bakara/21-22-ayetlerin-tefsiri/mukaddime/c108",
    "suaat-i-marifetin-nebi/mukaddime/burhan-01/c007",
    "el-mesnevi-el-arabi/mukaddime/nokta-01/c008",
    "el-mesnevi-el-arabi/mukaddime/nokta-04/c007",
    "el-mesnevi-el-arabi/habbe/c155",
    "el-mesnevi-el-arabi/habbe/zeyl/c008",
    "el-mesnevi-el-arabi/zuhre/tezyil/c029",
    "el-mesnevi-el-arabi/zuhre/tezyil/c122",
    "mesnevi-i-nuriye/habbe/misal-02/c074",
    "mesnevi-i-nuriye/fihrist/1-lemalar/c002",
    "sozler/konferans/c263",
    "mektubat/26/mebhas-04/mesele-02/sual-01/c022",
    "sualar/7/ayetul-kubra/bab-02/menzil-02/hakikat-05/c037",
    "emirdag-lahikasi/emirdag-lahikasi-2/285/nokta-03/c007",
    "emirdag-lahikasi/emirdag-lahikasi-2/285/nokta-03/c016",
    "tarihce-i-hayat/birinci-kisim-ilk-hayati/bediuzzaman-yaninda-baska-kitaplar-bulundurmuyordu/c007/h1/c014",
    "tarihce-i-hayat/altinci-kisim-emirdagi-hayati/emirdagindaki-hayati-soyle-hulasa-olunabilir/c031",
    "mesnevi-i-nuriye/mukaddime/nokta-01/c014",
    "mesnevi-i-nuriye/katre/zeyl/remz-15/c011",
    "emirdag-lahikasi/emirdag-lahikasi-2/306/c050",
    "mektubat-osmanlica/026/004/002/c031",
    "sualar-osmanlica/007/002/c188",
    "mesnevi-i-nuriye-osmanlica/001/c031",
    "mesnevi-i-nuriye-osmanlica/005/001/c165",
    "mesnevi-i-nuriye-osmanlica/016/c004",
    "emirdag-lahikasi-2-osmanlica/017/c121",
    "emirdag-lahikasi-2-osmanlica/017/c130",
    "emirdag-lahikasi-2-osmanlica/027/c051",
    "tarihce-i-hayat-osmanlica/003/c2188",
    "tarihce-i-hayat-osmanlica/008/c096",
)}}

# 21–22'nin sızıntı testi (2026-11-19, elle incelendi): (1) müellifin Arapça Mesnevî'sindeki Nokta (İhsan Kasım'ın
# Türkçeden tercümesi; İşârât'ın Sâni'in delilleri mukaddimesinin ibaresini kullanıyor); (2) İşârât'ın 21–22'de
# naklettiği meşhur beyit «وفي كل شيء له آية تدل على أنه واحد», külliyatta onlarca yerde.
_NOKTA = "müellifin Nokta'sı (Arapça Mesnevî, tercüme); İşârât'ın mukaddimesinin genişi, emsal 9–10"
_BEYIT = "meşhur beyit «وفي كل شيء له آية»; kalıp ibare"
UNITS["21-22"]["sizinti_kabul"] = {**{s: _NOKTA for s in (
    "el-mesnevi-el-arabi/nokta/burhan-03/c030",
    "el-mesnevi-el-arabi/nokta/burhan-02/c070",
    "el-mesnevi-el-arabi/nokta/burhan-04/c022",
    "el-mesnevi-el-arabi/nokta/burhan-02/c030",
    "el-mesnevi-el-arabi/nokta/burhan-03/c019",
)}, **{s: _BEYIT for s in (
    "muhakemat/makale-03/maksad-01/delil-02/c153",
    "isaratul-icaz/sure-i-bakara/26-27-ayetlerin-tefsiri/c044/h1/c007",
    "suaat-i-marifetin-nebi/mukaddime/burhan-01/c007",
    "el-mesnevi-el-arabi/mukaddime/nokta-01/c008",
    "el-mesnevi-el-arabi/zuhre/tezyil/c122",
    "mesnevi-i-nuriye/fihrist/1-lemalar/c002",
    "sozler/konferans/c263",
    "mektubat/26/mebhas-04/mesele-02/sual-01/c022",
    "sualar/7/ayetul-kubra/bab-02/menzil-02/hakikat-05/c037",
    "emirdag-lahikasi/emirdag-lahikasi-2/285/nokta-03/c007",
    "emirdag-lahikasi/emirdag-lahikasi-2/285/nokta-03/c016",
    "tarihce-i-hayat/birinci-kisim-ilk-hayati/bediuzzaman-yaninda-baska-kitaplar-bulundurmuyordu/c007/h1/c014",
    "tarihce-i-hayat/altinci-kisim-emirdagi-hayati/emirdagindaki-hayati-soyle-hulasa-olunabilir/c031",
    "mesnevi-i-nuriye/mukaddime/nokta-01/c014",
    "mesnevi-i-nuriye/katre/zeyl/remz-15/c011",
    "emirdag-lahikasi/emirdag-lahikasi-2/306/c050",
    "mektubat-osmanlica/026/004/002/c031",
    "sualar-osmanlica/007/002/c188",
    "mesnevi-i-nuriye-osmanlica/001/c031",
    "mesnevi-i-nuriye-osmanlica/005/001/c165",
    "mesnevi-i-nuriye-osmanlica/016/c004",
    "emirdag-lahikasi-2-osmanlica/017/c121",
    "emirdag-lahikasi-2-osmanlica/017/c130",
    "emirdag-lahikasi-2-osmanlica/027/c051",
    "tarihce-i-hayat-osmanlica/003/c2188",
    "tarihce-i-hayat-osmanlica/008/c096",
)}}


# 30 (kabul birimi, D5.0.9; 2026-11-21): hattın son sınaması, h12 ve h9 kör A/B, D5'in şartıyla (önceki birim İşârât'ın
# 29'u değil, 29'un h9 taslağı; İşârât'ın 29'u da gizli, `ek_gizle`). Arapça: başta mukaddime (melâike, c001), V1 c026,
# V2 c033, V3 c038; c092 ("مقدمة") 31–33'ün başı. Türkçe: âyet c001, mukaddime "Melâike Rüknünü İsbât", V1 ve V2 "Cümlelerin
# Arasındaki İrtibat" (dört vecih ve cümleler arası; ayrılmaz), V3 hey'et ve nükteler. Usul özetinden ve çizelgeden 30'un
# örnekleri çıkar.
UNITS.update({
    "30": {
        "sura": 2, "ayahs": (30, 30), "sura_name": "Bakara", "olcu": "Bakara 23–24, 25",
        "ince": tuple(B_AR + "23-24-ayetlerin-tefsiri-nubuvvet-hakkinda" + x for x in
                      ("", "/mukaddime", *(f"/mesele-0{k}" for k in range(1, 8)))) + _TEMSIL,
        "nodes": (B_TR + "30", B_AR + "30"),
        "ek_gizle": (B_TR + "29", B_AR + "29"),
        "onceki_taslak": ("29", 1),
        "sections": {
            "isaratul-icaz-arabi": {"Mukaddime": "mukaddime/c001", "V1": "mukaddime/c026", "V2": "mukaddime/c033",
                                    "V3": "mukaddime/c038", "son": "mukaddime/c091"},
            "isaratul-icaz": {"Âyet": "c001", "Mukaddime": "melaike-ruknunu-isbat-ve-izah/c001",
                              "V1": "cumlelerin-arasindaki-irtibata-geldik/c001",
                              "V3": "cumlelerin-heyet-ve-nuktelerine-geldik/c001"},
        },
        "ozet": [
            (None, "`isaratul-icaz-arabi/sure-i-bakara/30/mukaddime/c036`"),
            (None, "`isaratul-icaz/sure-i-bakara/30/cumlelerin-arasindaki-irtibata-geldik/vecih-04/c017`"),
            (None, "`isaratul-icaz-arabi/sure-i-bakara/30/mukaddime/c047`"),
            (None, "`isaratul-icaz/sure-i-bakara/30/cumlelerin-heyet-ve-nuktelerine-geldik/c014`"),
            (None, "| 30 | V1, V2, V3 (sıralı)"),
            ("Bakara 4, 21–22, 23–24, 25, 28, 29, 30)", "Bakara 4, 21–22, 23–24, 25, 28, 29)"),
            ("23–24 (nübüvvet), 25 (haşir), 30 (melâike) |", "23–24 (nübüvvet), 25 (haşir) |"),
        ],
        "cizelge": [
            (None, "| 30 | `B/30"),
            ("23–24 (nübüvvet), 25 (haşir), 30 (melâike) |", "23–24 (nübüvvet), 25 (haşir) |"),
            ("; `B/25/mukaddime/c001`; `B/30/mukaddime/c001` |", "; `B/25/mukaddime/c001` |"),
            ("(7, 17–20, 21–22, 23–24, 30, 31–33)", "(7, 17–20, 21–22, 23–24, 31–33)"),
            (", `B/30/mukaddime/c047` (câil / hâlik)", ""),
            ('; `B/30/mukaddime/c046`)', ")"),
        ],
    },
})
# 30'un sızıntı testi (2026-11-21, elle incelendi): istemdeki dört ortak dizi müellifin vecih başlarındaki kalıplardır
# (usul özetinde başka birimlerden alıntılı: 23–24, 26–27, 21–22); risale ve tefsir veritabanlarında 3'ü bulan yok.
UNITS["30"]["sizinti_kabul_ibare"] = {
    "وأما نظم الجمل بعضها مع بعض فهو": "müellifin ikinci vecih kalıbı (23–24'te de)",
    "أما نظم هيئات جملة جملة، فاعلم أن": "müellifin üçüncü vecih kalıbı (26–27'de de)",
    "إشارة إلى أنْ لا واسطة في": "kalıp ibare (21–22'de de)",
}

# ---------------------------------------------------------------- D5: asıl iş (Bakara 34–286)
# Kullanıcının kararları (2026-11-21): D5 yalnız Bakara; birimler kesin bölmeden (`bolme/bakara/birimler.json`, b6);
# D5.1'den önce üretimin hepsi hazır. Saklı birimden farkı: gizlenecek bir şey yok (prova veritabanı yerine genel
# veritabanlarına bağ, sızıntı testi yok, eklerde düzeltme yok); birinci vecih için önceki birim İşârât'sa (34'ün
# öncesi 31–33) İşârât, değilse önceki D5 biriminin **son** taslağı (D5.0.5). Birimin kaydı `D5_STATE`'tedir
# (`d1-birim.py` yazar): son taslak, kapının zinciri, maliyet, süre.
D5_BIRIMLER = KEEP / "bolme" / "bakara" / "birimler.json"
D5_STATE = KEEP / "d5" / "bakara.json"


def ayah_range(cfg: dict) -> str:
    """"28–29"; D5'te tek âyet "34" (saklı birimlerin istemleri değişmesin diye onlarda "28–28" kalır)."""
    a, b = cfg["ayahs"]
    return str(a) if a == b and cfg.get("d5") else f"{a}–{b}"


def d5_state() -> dict:
    return json.loads(D5_STATE.read_text(encoding="utf-8")) if D5_STATE.exists() else {"birimler": {}}


def d5_units() -> list[dict]:
    """D5'in birimleri sırayla: {id, ayet, kaynak}; kaynak `isarat` olanlar İşârât'ın kendi birimleridir (yazılmaz)."""
    return json.loads(D5_BIRIMLER.read_text(encoding="utf-8"))["birimler"] if D5_BIRIMLER.exists() else []


def _d5_register() -> None:
    units = d5_units()
    state = d5_state()["birimler"]
    for i, u in enumerate(units):
        if u["kaynak"] == "isarat" or u["id"] in UNITS:
            continue
        prev = units[i - 1]
        onceki = None
        if prev["kaynak"] != "isarat":
            son = (state.get(prev["id"]) or {}).get("son_taslak")
            onceki = (prev["id"], son) if son else ("bekliyor", prev["id"])
        a, b = u["ayet"]
        UNITS[u["id"]] = {"sura": 2, "ayahs": (a, b), "sura_name": "Bakara", "olcu": "", "ince": (), "nodes": (),
                          "sections": {}, "ozet": [], "cizelge": [], "d5": True, "onceki_taslak": onceki}


_d5_register()

def _like_any(cols: list[str], needles: list[str]) -> tuple[str, list[str]]:
    where = " OR ".join(f'"{c}" LIKE ?' for c in cols for _ in needles)
    return where, [f"%{n}%" for _ in cols for n in needles]


def scrub(src: Path, dst: Path, needles: list[str]) -> dict[str, int]:
    """`src`'nin kopyasından `needles`'tan birini (kimlik öneki ya da eser adı) taşıyan her satırı siler."""
    shutil.copyfile(src, dst)
    conn = sqlite3.connect(dst)
    tables = [t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
              if not re.search(r"_fts($|_)", t) and not t.startswith("sqlite_")]
    deleted: dict[str, int] = {}
    # FTS satırları: rowid = sentences.seq / nodes.seq (build_db)
    for fts, base in (("sentences_fts", "sentences"), ("nodes_fts", "nodes")):
        if base in tables and conn.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (fts,)).fetchone():
            where, params = _like_any(["id", "work"] if base else ["id"], needles)
            seqs = [s for (s,) in conn.execute(f"SELECT seq FROM {base} WHERE {where}", params)]
            conn.executemany(f"DELETE FROM {fts} WHERE rowid = ?", [(s,) for s in seqs])
            deleted[fts] = len(seqs)
    for table in tables:
        cols = [r[1] for r in conn.execute(f"PRAGMA table_info('{table}')")
                if (r[2] or "").upper() in ("TEXT", "") and r[1] not in ("text", "words")]
        if not cols:
            continue
        where, params = _like_any(cols, needles)
        n = conn.execute(f'DELETE FROM "{table}" WHERE {where}', params).rowcount
        if n:
            deleted[table] = n
    conn.commit()
    conn.execute("VACUUM")
    conn.close()
    return deleted


# ---------------------------------------------------------------- ekler

def apply_edits(text: str, edits: list[tuple[str | None, str]], name: str) -> str:
    for old, new in edits:
        if old is None:              # `new` geçen alıntı bloğunu ya da tablo satırını sil
            text = drop_block(text, new, name)
            continue
        if text.count(old) != 1:
            sys.exit(f"{name}: düzeltme bulunamadı ya da tek değil: {old[:60]!r}")
        text = text.replace(old, new)
    return text


def drop_block(text: str, marker: str, name: str) -> str:
    """Tablo satırı (`| …`) ya da `> "…"` alıntısı ile altındaki atıf satırı ve ardından gelen "Tercümede:" boşluğu."""
    lines = text.split("\n")
    hits = [i for i, line in enumerate(lines) if marker in line]
    if len(hits) != 1:
        sys.exit(f"{name}: {marker!r} {len(hits)} kez geçiyor")
    i = hits[0]
    if lines[i].startswith("|"):
        del lines[i]
        return "\n".join(lines)
    # atıf satırı ("— … (`kimlik`)"); üstünde boş satır ve alıntı bloğu
    start = i
    while start > 0 and (lines[start - 1].startswith(">") or lines[start - 1] == ""):
        start -= 1
        if lines[start].startswith(">") and (start == 0 or not lines[start - 1].startswith(">")):
            break
    end = i + 1
    while end < len(lines) and lines[end] in ("", "Tercümede:"):
        end += 1
    del lines[start:end]
    return "\n".join(lines)


ISTEM = {"tam": ("istem.md", "sizinti.md"), "ince": ("istem-ince.md", "sizinti-ince.md"),
         # D2: ince istem ve me'hazda klasik eserler eklentisi (yalnız `@klasik` satırı farklı)
         "ince-klasik": ("istem-ince-klasik.md", "sizinti-ince-klasik.md"),
         # D11: üretim hattının kısa istemi ve kaynak dosyası (`scripts/taslak/d1-hat.py hazirla`; sürümü h1, h2…)
         "hat": ("istem-hat.md", "sizinti-hat.md"),
         # D12.5 T1: okuma ve yazım ayrı (`scripts/taslak/d1-tur.py`; sürümü c1…); istem kaydı iki istemin birleşiği
         "cizelge": ("istem-cizelge.md", "sizinti-cizelge.md")}
VARIANT_TAGS = {"tam": {"tam"}, "ince": {"ince"}, "ince-klasik": {"ince", "klasik"}, "hat": {"ince", "klasik"},
                "cizelge": {"ince", "klasik"}}


def uses_klasik(istem: str | None) -> bool:
    """Klasik eserler eklentisi açık mı (D2'den beri ince-klasik; D11'in hattı)."""
    return bool(istem) and ("klasik" in istem or istem in ("hat", "cizelge"))


def arabic_text(db: Path, only: tuple[str, ...] | None = None) -> str:
    """İşârât'ın Arapça aslı, prova veritabanından (gizlenen birim yok): başlık, kimlik, cümleler. `only` verilirse
    yalnız o bölümler (kitap sırasıyla)."""
    conn = sqlite3.connect(db)
    out = []
    nodes = conn.execute("SELECT id, ref, title, subtitle FROM nodes WHERE work = 'isaratul-icaz-arabi' ORDER BY ord")
    rows = [r for r in nodes.fetchall() if only is None or r[0] in only]
    if only is not None and len(rows) != len(only):
        sys.exit(f"ince Ek 3: bulunamayan bölüm: {sorted(set(only) - {r[0] for r in rows})}")
    for node_id, ref, title, subtitle in rows:
        out.append(f"\n### {ref}  (`{node_id}`)" + (f"\n{subtitle}" if subtitle else ""))
        para = None
        for sid, pid, text in conn.execute("SELECT id, paragraph_id, text FROM sentences WHERE node_id = ? ORDER BY seq",
                                           (node_id,)):
            if pid != para:
                out.append("")
                para = pid
            out.append(f"[{sid[len(node_id) + 1:]}] {text}")
    return "\n".join(out).strip() + "\n"


def variant_lines(text: str, istem: str) -> str:
    """`@tam ` / `@ince ` / `@klasik ` önekli satırlar yalnız o etiketi taşıyan biçimde kalır (önek atılır)."""
    out = []
    for line in text.split("\n"):
        if m := re.match(r"@(tam|ince|klasik) ", line):
            if m.group(1) in VARIANT_TAGS[istem]:
                out.append(line[m.end():])
            continue
        out.append(line)
    return "\n".join(out)


def prompt_text(unit: str, cfg: dict, ozet: str, cizelge: str, arabic: str, istem: str = "tam",
                surum: str = "v1") -> str:
    body = PROMPTS[surum].read_text(encoding="utf-8").split("---- İSTEM ----", 1)[1].strip()
    body = variant_lines(body, istem)
    ayahs = ayah_range(cfg)
    body = body.format(sura_name=cfg["sura_name"], ayahs=ayahs, olcu=cfg["olcu"])
    if istem == "tam":
        ek3 = ("# Ek 3: İşârâtü'l-İ'câz'ın Arapça aslı (prova kopyası)\n\n"
               "Her bölüm başlığı, eklentilerde kullanılabilecek kimliğiyle; her cümlenin başında bölüm içindeki kimliği "
               "(`[c004]` → `<bölüm kimliği>/c004`).\n\n")
    else:
        ek3 = ("# Ek 3: İşârâtü'l-İ'câz'ın Arapça aslından seçme bölümler (prova kopyası)\n\n"
               "Burada yalnız sınanan âyetlere komşu birimler ve Bakara 17–20'nin nazarî girişi var; İşârât'ın öbür "
               "bölümleri `risale` eklentisinde (`read_section`, `get_passage`, `search`, `semantic_search`). Her bölüm "
               "başlığı, eklentilerde kullanılabilecek kimliğiyle; her cümlenin başında bölüm içindeki kimliği "
               "(`[c004]` → `<bölüm kimliği>/c004`).\n\n")
    return (f"{body}\n\n---\n\n# Ek 1: Usul özeti (prova kopyası)\n\n{ozet}\n\n---\n\n"
            f"# Ek 2: Birim çizelgesi (prova kopyası)\n\n{cizelge}\n\n---\n\n" + ek3 + arabic)


# ---------------------------------------------------------------- sızıntı testi

def shingles(text: str) -> set[tuple[str, ...]]:
    w = search_words(text)
    return {tuple(w[i:i + N]) for i in range(len(w) - N + 1)}


def hidden_sentences(cfg: dict) -> list[tuple[str, str]]:
    conn = sqlite3.connect(GENEL_DB)
    out = []
    for node in cfg["nodes"]:
        out += conn.execute("SELECT id, text FROM sentences WHERE node_id = ? OR node_id LIKE ? ORDER BY seq",
                            (node, node + "/%")).fetchall()
    return out


def hidden_ayah_shingles(cfg: dict) -> set[tuple[str, ...]]:
    """Gizlenen metinde kaynağın âyet diye işaretlediği parçalar (İşârât'ın imlâsıyla): Kur'ân'dır, sızıntı değildir.
    Kur'ân katmanının yazılışı İşârât'ınkiyle her zaman tutmaz ("السموات"; 31–33'te görüldü, 2026-11-14)."""
    conn = sqlite3.connect(GENEL_DB)
    out: set = set()
    for node in cfg["nodes"]:
        for text, a, b in conn.execute(
                "SELECT p.text, x.span_start, x.span_end FROM arabic x JOIN paragraphs p ON p.id = x.paragraph_id "
                "WHERE x.kind = 'ayet' AND (x.sentence_id LIKE ? OR x.sentence_id LIKE ?)", (node + "/c%", node + "/%")):
            if text:
                out |= shingles(text[a:b])
    return out


def quran_shingles() -> set[tuple[str, ...]]:
    conn = sqlite3.connect(GENEL_DB)
    out: set = set()
    for col in ("text", "text_simple"):
        for (t,) in conn.execute(f"SELECT {col} FROM quran_ayahs"):
            out |= shingles(t)
    # âyet sınırını aşan alıntılar için ardışık âyetler birlikte
    texts = [t for (t,) in conn.execute("SELECT text_simple FROM quran_ayahs ORDER BY sura, ayah")]
    for a, b in zip(texts, texts[1:]):
        out |= shingles(a + " " + b)
    return out


def leak_scan(hidden: set, db: Path) -> dict[str, int]:
    conn = sqlite3.connect(db)
    hits: dict[str, int] = {}
    for sid, text in conn.execute("SELECT id, text FROM sentences"):
        n = len(shingles(text) & hidden)
        if n:
            hits[sid] = n
    return hits


def leak_report(unit: str, cfg: dict, out: Path, prompt: str, report: str = "sizinti.md") -> bool:
    hidden_rows = hidden_sentences(cfg)
    quran = quran_shingles()
    hidden = set().union(*(shingles(t) for _, t in hidden_rows)) - quran - hidden_ayah_shingles(cfg)
    lines = [f"# Sızıntı testi: {unit} ({report.removesuffix('.md')})", "",
             f"Gizlenen {len(hidden_rows)} cümlenin Kur'ân dışı {N} kelimelik dizileri: {len(hidden)}. "
             "Bir satır, o cümlede bu dizilerden kaçının geçtiğidir. "
             f"Risale veritabanında ve istemde {LEAK_MIN} ve üstü sızıntı sayılır (1–2 kalıp ibare olur); tefsirde "
             "ortak ibare İşârât'ın kaynaklarından gelebilir, yalnız bilgi içindir.", ""]
    ok = True
    # istemde kabul edilen ibareler (2026-11-20, 26–27: usul özetinin alıntıladığı meşhur beyit): {ibare: gerekçe}
    ibare = cfg.get("sizinti_kabul_ibare", {})
    kabul = set().union(*(shingles(x) for x in ibare)) if ibare else set()
    common = shingles(prompt) & hidden
    prompt_hits = len(common - kabul)
    lines += [f"## İstem (ekler dahil): {prompt_hits} ortak dizi"
              + (f" (kabul edilen ibarelerin {len(common & kabul)} dizisi hariç)" if common & kabul else ""), ""]
    if prompt_hits >= LEAK_MIN:
        ok = False
    if common:
        w = search_words(prompt)
        found = sorted({" ".join(w[i:i + N]) for i in range(len(w) - N + 1) if tuple(w[i:i + N]) in common})
        lines += [f"- {s}" + (" (kabul)" if tuple(s.split()) in kabul else "") for s in found[:50]]
        lines += [f"- kabul edilen ibare: «{x}» ({r})" for x, r in ibare.items()] + [""]
    for name, db in (("risale", out / "risale.db"), ("tefsir", out / "tefsir.db")):
        hits = leak_scan(hidden, db)
        lines += [f"## {name}: {len(hits)} cümle", ""]
        conn = sqlite3.connect(db)
        for sid, n in sorted(hits.items(), key=lambda kv: -kv[1])[:60]:
            text = conn.execute("SELECT text FROM sentences WHERE id = ?", (sid,)).fetchone()[0]
            lines.append(f"- {n} · `{sid}` · {text[:160]}")
        accepted = cfg.get("sizinti_kabul", {})
        for sid in [s for s in hits if s in accepted]:
            lines.append(f"- kabul: `{sid}` ({accepted[sid]})")
        if name == "risale" and any(n >= LEAK_MIN for s, n in hits.items() if s not in accepted):
            ok = False
        lines.append("")
    (out / report).write_text("\n".join(lines), encoding="utf-8")
    return ok


# ---------------------------------------------------------------- komutlar

def hazirla(unit: str, istem: str = "tam", db_yenile: bool = False, surum: str = "v1") -> None:
    cfg = UNITS[unit]
    out = OUT / unit
    out.mkdir(parents=True, exist_ok=True)
    needles = list(cfg["nodes"]) + list(cfg.get("ek_gizle", ())) + list(DROP_WORKS)   # ek_gizle: D5.0.5 (28)
    if cfg.get("d5"):
        return d5_hazirla(unit, cfg, out)
    if db_yenile or not (out / "risale.db").exists() or not (out / "tefsir.db").exists():
        t = time.monotonic()
        print("risale:", scrub(GENEL_DB, out / "risale.db", needles))
        print("tefsir:", scrub(TEFSIR_DB, out / "tefsir.db", needles))
        print(f"  {time.monotonic() - t:.0f} sn")
    else:
        print("veritabanları var, yeniden kurulmadı (--db-yenile)")
    prompt_name, report = istem_files(istem, surum)
    ozet = apply_edits(OZET.read_text(encoding="utf-8"), cfg["ozet"], "özet")
    cizelge = apply_edits(CIZELGE.read_text(encoding="utf-8"), cfg["cizelge"], "çizelge")
    (out / "ek-ozet.md").write_text(ozet, encoding="utf-8")
    (out / "ek-cizelge.md").write_text(cizelge, encoding="utf-8")
    only = cfg["ince"] if istem != "tam" else None
    prompt = prompt_text(unit, cfg, ozet, cizelge, arabic_text(out / "risale.db", only), istem, surum)
    (out / prompt_name).write_text(prompt, encoding="utf-8")
    uv = shutil.which("uv") or "uv"
    base = [uv, "--directory", str(ROOT), "run", "risale-mcp"]
    servers = {"risale": base + ["--profile", "genel", "--db", str(out / "risale.db")],
               "tefsir": base + ["--profile", "tefsir", "--db", str(out / "tefsir.db")],
               "hadis": base + ["--profile", "hadis"]}
    (out / "mcp.json").write_text(json.dumps({"mcpServers": {n: {"type": "stdio", "command": a[0], "args": a[1:]}
                                                             for n, a in servers.items()}}, indent=2), encoding="utf-8")
    # D2: klasik eserler eklentisi de açık (İşârât'ı taşımadığı için gizleme gerekmez); D1'in mcp.json'u değişmez
    servers["klasik"] = base + ["--profile", "klasik"]
    (out / "mcp-klasik.json").write_text(json.dumps({"mcpServers": {n: {"type": "stdio", "command": a[0], "args": a[1:]}
                                                                    for n, a in servers.items()}}, indent=2),
                                         encoding="utf-8")
    print(f"istem: {len(prompt):,} karakter, {len(prompt.split()):,} kelime")
    ok = leak_report(unit, cfg, out, prompt, report)
    print(f"sızıntı testi: {'temiz' if ok else 'SORUN'} → {(out / report).relative_to(ROOT)}")
    if not ok:
        sys.exit(1)


def d5_hazirla(unit: str, cfg: dict, out: Path) -> None:
    """D5 birimi: genel veritabanlarına bağ (kopya yok, gizlenen yok), ekler düzeltmesiz, sızıntı testi yok."""
    if cfg["onceki_taslak"] and cfg["onceki_taslak"][0] == "bekliyor":
        sys.exit(f"önce önceki birim bitmeli: {cfg['onceki_taslak'][1]} (D5.0.5: birinci vecih onun son taslağına bakar)")
    for name, db in (("risale.db", GENEL_DB), ("tefsir.db", TEFSIR_DB)):
        link = out / name
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(db)
    (out / "ek-ozet.md").write_text(OZET.read_text(encoding="utf-8"), encoding="utf-8")
    (out / "ek-cizelge.md").write_text(CIZELGE.read_text(encoding="utf-8"), encoding="utf-8")
    uv = shutil.which("uv") or "uv"
    base = [uv, "--directory", str(ROOT), "run", "risale-mcp"]
    servers = {"risale": base + ["--profile", "genel"], "tefsir": base + ["--profile", "tefsir"],
               "hadis": base + ["--profile", "hadis"]}
    for name, extra in (("mcp.json", {}), ("mcp-klasik.json", {"klasik": base + ["--profile", "klasik"]})):
        (out / name).write_text(json.dumps({"mcpServers": {n: {"type": "stdio", "command": a[0], "args": a[1:]}
                                                           for n, a in {**servers, **extra}.items()}}, indent=2),
                                encoding="utf-8")
    print(f"D5 birimi {unit}: genel veritabanları; önceki birim "
          f"{'İşârât' if not cfg['onceki_taslak'] else 'taslak ' + str(cfg['onceki_taslak'])}")


def yazdir(unit: str, times: int, model: str, effort: str, istem: str = "tam", surum: str = "v1") -> None:
    work = OUT / unit
    out = DRAFTS / unit
    out.mkdir(parents=True, exist_ok=True)
    prompt = (work / istem_files(istem, surum)[0]).read_text(encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in PARENT_ENV}
    existing = [int(m.group(1)) for p in out.glob("taslak-*.jsonl") if (m := re.match(r"taslak-(\d+)", p.stem))]
    first = max(existing, default=0) + 1
    for n in range(first, first + times):
        with tempfile.TemporaryDirectory(prefix="d1-prova-") as tmp:
            command = ["claude", "-p", "--model", model, "--effort", effort, "--output-format", "stream-json",
                       "--verbose", "--mcp-config", str(work / ("mcp-klasik.json" if uses_klasik(istem) else "mcp.json")),
                       "--strict-mcp-config", "--tools", "",
                       "--allowedTools", "mcp__risale,mcp__tefsir,mcp__hadis" + (",mcp__klasik" if uses_klasik(istem) else ""),
                       "--no-session-persistence"]
            log = out / f"taslak-{n}.jsonl"
            started = time.monotonic()
            print(f"taslak {n}: {model}, {effort}, istem {istem} {surum} ({datetime.now():%H:%M})", flush=True)
            # taslak pencerenin ≈%18'ini yer (21–22, 2026-11-19): eşik %75
            done = claude_p(command, prompt, log, env, TIMEOUT, esik=0.75, prefix="d1-prova-")
            if done.returncode or done.stderr.strip():
                (out / f"taslak-{n}.stderr.txt").write_text(done.stderr, encoding="utf-8")
            # 217, 2026-11-28: son tur API zaman aşımına düştü, "Request timed out…" iletisi taslak diye kaydedildi ve
            # hat onun üstüne sürdü. Hatayla biten çağrı taslak değildir: döküm `basarisiz/`'e, adım başarısız.
            if (error := result_error(log)) is not None:
                failed = out / "basarisiz" / f"taslak-{n}.hata-{datetime.now():%Y%m%d-%H%M}.jsonl"
                failed.parent.mkdir(exist_ok=True)
                shutil.move(log, failed)
                (out / f"taslak-{n}.stderr.txt").unlink(missing_ok=True)
                raise SystemExit(f"taslak {n}: çağrı hatayla bitti (çıkış {done.returncode}): {error[:200]}; "
                                 f"döküm {failed.relative_to(out)}")
            answer, calls, cost = transcript(log)
            # 174-176, 2026-11-26: model taslağı iki iletiye böldü (arada İngilizce düşünce, yer tutucu kaynaklar),
            # hat yalnız son iletiyi taslak diye aldı ve yarım taslak yayımlandı. Başlık son iletide değil de önceki
            # bir iletideyse taslak bölünmüştür: çağrı başarısızdır, birleştirilmez.
            if split_draft(log, answer):
                failed = out / "basarisiz" / f"taslak-{n}.bolunmus-{datetime.now():%Y%m%d-%H%M}.jsonl"
                failed.parent.mkdir(exist_ok=True)
                shutil.move(log, failed)
                (out / f"taslak-{n}.stderr.txt").unlink(missing_ok=True)
                raise SystemExit(f"taslak {n}: taslak birden çok iletiye bölünmüş, son ileti başlıksız; "
                                 f"döküm {failed.relative_to(out)}; yeniden yazdırın")
            meta = {"model": model, "effort": effort, "istem": istem, "surum": surum, "prompt_sha": _sha(prompt), "seconds": round(time.monotonic() - started),
                    "returncode": done.returncode, "calls": calls, "cost_usd": cost, "at": datetime.now().isoformat()}
            (out / f"taslak-{n}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
            # D14.7 (h10): cevabın başındaki "## Tarama" yazarın çalışma bölümüdür; taslaktan ayrılır, ölçü için saklanır
            m = re.search(r"^# Yapay zekâ taslağı", answer, flags=re.M)
            if m and re.search(r"^## Tarama", answer[:m.start()], flags=re.M):
                (out / f"taslak-{n}.tarama.md").write_text(answer[:m.start()].strip() + "\n", encoding="utf-8")
                answer = answer[m.start():]
            (out / f"taslak-{n}.md").write_text(answer, encoding="utf-8")
            print(f"  {meta['seconds']} sn, {sum(calls.values())} araç çağrısı, çıkış {done.returncode}", flush=True)


def _sha(text: str) -> str:
    import hashlib
    return hashlib.sha1(text.encode()).hexdigest()[:12]


# ---------------------------------------------------------------- kullanım sınırı (kullanıcının isteği, 2026-11-19)
# 5 saatlik pencere bir işin ortasında doluyordu: yarıda kesilen çağrı boşa gidiyor (11-12'de ≈5,5 $), `&&` zinciri
# duruyordu. `claude -p` dökümü her turda `rate_limit_event` taşır (pencerenin doluluğu `utilization`, sıfırlanma
# `resetsAt`); sınıra takılan çağrının sonucu `api_error: usage_limit_reached`. İki önlem: (1) çağrıdan önce küçük bir
# yoklama (Haiku) doluluğu öğrenir; eşiğin üstündeyse sıfırlanmaya kadar beklenir (eşik çağrının büyüklüğüne göre:
# taslak ≈%18, eleştirmen ≈%7–12 yiyor, 21–22'de ölçüldü); (2) çağrı yine takılırsa döküm `basarisiz/`'e alınır,
# sıfırlanmaya kadar beklenir, çağrı yeniden yapılır. Yedi günlük pencere dolmuşsa beklenmez, durulur.
LIMIT_PROBE_MODEL = "claude-haiku-5-5"
LIMIT_MARGIN = 120                     # sıfırlanmadan sonra bu kadar saniye daha beklenir
LIMIT_TRIES = 4
LIMIT_STATE = OUT / "sinir.json"       # son yoklama (paralel çağrılar hepsi yoklamasın)


def limit_info(log: Path) -> dict:
    """Dökümdeki son kullanım bilgisi: {hit, five, five_reset, week, week_reset}."""
    info = {"hit": False}
    try:
        lines = log.read_text(encoding="utf-8").splitlines()
    except OSError:
        return info
    for line in lines:
        if '"rate_limit_event"' in line or '"usage_limit_reached"' in line:
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "rate_limit_event":
                r = e.get("rate_limit_info", {})
                w = r.get("unifiedWindows", {})
                five, week = w.get("five_hour", {}), w.get("seven_day", {})
                info.update(five=five.get("utilization"), five_reset=five.get("resetsAt") or r.get("resetsAt"),
                            week=week.get("utilization"), week_reset=week.get("resetsAt"))
                if r.get("status") == "rejected":
                    info["hit"] = True
            if e.get("type") == "result" and e.get("api_error") == "usage_limit_reached":
                info["hit"] = True
    return info


def _wait_until(epoch: float | None, why: str) -> None:
    if not epoch:
        epoch = time.time() + 30 * 60
    secs = max(0, epoch + LIMIT_MARGIN - time.time())
    print(f"  ⏸ {why}; {datetime.fromtimestamp(epoch + LIMIT_MARGIN):%H:%M}'e kadar bekleniyor ({secs / 60:.0f} dk)",
          flush=True)
    time.sleep(secs)


def limit_probe(env: dict, max_age: int = 120) -> dict:
    """Pencerenin bugünkü doluluğu: küçük bir Haiku çağrısının dökümünden (son yoklama `max_age` saniyeden yeniyse o)."""
    try:
        st = json.loads(LIMIT_STATE.read_text(encoding="utf-8"))
        if time.time() - st.get("at", 0) < max_age:
            return st
    except (OSError, ValueError):
        pass
    with tempfile.TemporaryDirectory(prefix="d1-sinir-") as tmp:
        log = Path(tmp) / "yoklama.jsonl"
        with log.open("w", encoding="utf-8") as out:
            subprocess.run(["claude", "-p", "--model", LIMIT_PROBE_MODEL, "--output-format", "stream-json", "--verbose",
                            "--strict-mcp-config", "--tools", "", "--no-session-persistence"],
                           input="ok", cwd=tmp, env=env, stdout=out, stderr=subprocess.PIPE, text=True, timeout=300,
                           check=False)
        st = limit_info(log) | {"at": time.time()}
    try:
        LIMIT_STATE.parent.mkdir(parents=True, exist_ok=True)
        LIMIT_STATE.write_text(json.dumps(st), encoding="utf-8")
    except OSError:
        pass
    return st


def claude_p(command: list[str], prompt: str, log: Path, env: dict, timeout: int, esik: float = 0.8,
             prefix: str = "d1-") -> subprocess.CompletedProcess:
    """`claude -p` çağrısı, kullanım sınırına karşı korumalı. `esik`: çağrıdan önce 5 saatlik pencerenin en çok bu
    kadarı dolu olmalı (büyük çağrı küçük eşik). Döküm `log`'a yazılır; sınıra takılan deneme `basarisiz/`'e alınır."""
    for attempt in range(1, LIMIT_TRIES + 1):
        st = limit_probe(env)
        if st.get("week") is not None and st["week"] >= 0.98:
            reset = st.get("week_reset")
            if reset and reset - time.time() < 12 * 3600:     # sıfırlanma yakın: bekle, sür (birim yarıda kalmasın)
                _wait_until(reset, f"yedi günlük pencere {st['week']:.0%} dolu")
                LIMIT_STATE.unlink(missing_ok=True)
                continue
            raise SystemExit(f"yedi günlük kullanım penceresi dolu ({st['week']:.0%}); "
                             f"{datetime.fromtimestamp(st.get('week_reset') or 0):%Y-%m-%d %H:%M}'de açılır")
        if st.get("hit") or (st.get("five") is not None and st["five"] >= esik):
            _wait_until(st.get("five_reset"), f"5 saatlik pencere {st.get('five', 1):.0%} dolu (eşik {esik:.0%})")
            LIMIT_STATE.unlink(missing_ok=True)
            continue
        with tempfile.TemporaryDirectory(prefix=prefix) as tmp, log.open("w", encoding="utf-8") as out:
            done = subprocess.run(command, input=prompt, cwd=tmp, env=env, stdout=out, stderr=subprocess.PIPE,
                                  text=True, timeout=timeout, check=False)
        info = limit_info(log)
        if not info["hit"]:
            if info.get("five") is not None:      # sonraki çağrılar yeniden yoklamasın
                try:
                    LIMIT_STATE.write_text(json.dumps(info | {"at": time.time()}), encoding="utf-8")
                except OSError:
                    pass
            return done
        failed = log.parent / "basarisiz" / f"{log.stem}.sinir-{datetime.now():%Y%m%d-%H%M}{log.suffix}"
        failed.parent.mkdir(exist_ok=True)
        shutil.copy2(log, failed)
        LIMIT_STATE.unlink(missing_ok=True)
        _wait_until(info.get("five_reset"), f"çağrı kullanım sınırına takıldı (deneme {attempt}; döküm {failed.name})")
    raise SystemExit(f"kullanım sınırı: {LIMIT_TRIES} denemede de takıldı ({log.name})")


def transcript(log: Path) -> tuple[str, dict, float | None]:
    answer, calls, cost = "", Counter(), None
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use":
                    calls[block["name"].removeprefix("mcp__")] += 1
        if event.get("type") == "result":
            answer = event.get("result") or ""
            cost = event.get("total_cost_usd")
    return answer, dict(calls), cost


DRAFT_HEADING = re.compile(r"^# Yapay zekâ taslağı", re.M)


def split_draft(log: Path, answer: str) -> bool:
    """Taslağın başlığı son iletide (`result`) yok ama önceki bir iletide varsa True (taslak iletilere bölünmüş)."""
    if DRAFT_HEADING.search(answer):
        return False
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            if any(b.get("type") == "text" and DRAFT_HEADING.search(b.get("text", ""))
                   for b in event["message"].get("content", [])):
                return True
    return False


def result_error(log: Path) -> str | None:
    """Döküm hatayla bittiyse (sonuç `is_error` ya da hiç sonuç yok) hatanın metni, bittiyse None."""
    result = None
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            result = event
    if result is None:
        return "dökümde sonuç yok"
    if result.get("is_error") or not (result.get("result") or "").strip():
        return (result.get("result") or result.get("subtype") or "boş cevap").strip()
    return None


def karsilastir(unit: str) -> None:
    cfg = UNITS[unit]
    out = DRAFTS / unit
    rows = hidden_sentences(cfg)
    by_work = defaultdict(list)
    for sid, text in rows:
        by_work[sid.split("/", 1)[0]].append(text)
    arabic = "\n\n".join(by_work["isaratul-icaz-arabi"])
    turkish = "\n\n".join(by_work["isaratul-icaz"])
    hidden = shingles(arabic) - quran_shingles()
    tefsir = sqlite3.connect(OUT / unit / "tefsir.db")
    sura, (a, b) = cfg["sura"], cfg["ayahs"]
    # müfessirlerin bu âyetlerdeki birimleri: İşârât'la ortak ibare oradan da gelebilir
    units = []
    for source, target in tefsir.execute("SELECT source, target FROM links WHERE relation = 'verse_unit' AND target LIKE ?",
                                         (f"quran:{sura}:%",)):
        lo, _, hi = target.split(":")[2].partition("-")
        if int(lo) <= b and int(hi or lo) >= a:
            units.append(source)
    shared_src: set = set()
    for node in units:
        for (t,) in tefsir.execute("SELECT text FROM sentences WHERE node_id = ? OR node_id LIKE ?", (node, node + "/%")):
            shared_src |= shingles(t)
    lines = [f"# Prova {unit}: taslaklar ve gizlenen metin", ""]
    for draft in sorted(out.glob("taslak-*.md")):
        text = draft.read_text(encoding="utf-8")
        common = shingles(text) & hidden
        own = common - shared_src
        meta = json.loads((out / f"{draft.stem}.json").read_text())
        lines += [f"## {draft.stem}", "",
                  f"{meta['model']}, {meta['effort']}, istem {meta.get('istem', 'tam')}, {meta['seconds']} sn, "
                  f"araçlar: {meta['calls']}", "",
                  f"Gizlenen Arapça metinle ortak {N} kelimelik dizi: {len(common)} (müfessirlerin bu âyetlerdeki "
                  f"birimlerinde de bulunmayan: {len(own)}; ezber şüphesi bunlardır)", ""]
        w = search_words(text)
        own_s = sorted({" ".join(w[i:i + N]) for i in range(len(w) - N + 1) if tuple(w[i:i + N]) in own})
        lines += [f"- {s}" for s in own_s] + [""]
    lines += ["## Gizlenen metin: İşârât'ın Arapça aslı", "", arabic, "",
              "## Gizlenen metin: Abdülmecid Nursî tercümesi", "", turkish, ""]
    (out / "karsilastirma.md").write_text("\n".join(lines), encoding="utf-8")
    print((out / "karsilastirma.md").relative_to(ROOT))


# ---------------------------------------------------------------- okuma sayfası

SECTION_TITLES = {"Âyet": "Âyet", "Mukaddime": "Mukaddime", "V1": "Birinci vecih: öncesiyle nazım",
                  "V2": "İkinci vecih: cümleler arasındaki nazım", "V3": "Üçüncü vecih: hey'etler ve kelimeler"}
DRAFT_HEADINGS = {"âyet": "Âyet", "mukaddime": "Mukaddime", "birinci vecih": "V1", "ikinci vecih": "V2",
                  "üçüncü vecih": "V3",
                  # D12.5 T1 (2026-11-17): yazım oturumu şablondan ayrılıp vecihlerden önce "## Üç vecih" girişi
                  # yazdı; İşârât'ta ve öbür taslaklarda bu giriş birinci vechin ilk paragrafıdır
                  "üç vecih": "V1"}


def quote_tr_is_paragraph(tr: str, quote: str) -> bool:
    return bool(re.search(r"\[[^\[\]\n]{1,80}\]", tr)) or len(tr) > 3 * len(quote) + 150


def heading_key(name: str) -> str:
    """Taslak başlığının bölümü: tam ad ya da ":" ve "(" öncesi ("Birinci vecih: Mâkabliyle nazım" → V1)."""
    key = tr_lower(name.strip())
    if key in DRAFT_HEADINGS:
        return DRAFT_HEADINGS[key]
    short = re.split(r"[:(—–-]", key, maxsplit=1)[0].strip()
    if short == "kaynaklar":
        return "Kaynaklar"
    return DRAFT_HEADINGS.get(short, name.strip())


def _arabic_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    return sum("\u0600" <= c <= "\u06ff" for c in letters) / max(1, len(letters))


def parse_draft(text: str) -> tuple[dict, dict]:
    """Taslak: başlık başına bloklar [(dil, tür, metin)] ve kaynakça {n: satır}."""
    sections: dict[str, list] = defaultdict(list)
    sources: dict[str, str] = {}
    current = None
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block:
            continue
        lines = block.split("\n")
        if lines[0].startswith("### "):         # bölüm içi alt başlık (şablonda yok; T1'in yazımı koydu): atlanır
            block = "\n".join(lines[1:]).strip()
            if not block:
                continue
            lines = block.split("\n")
        if lines[0].startswith("## "):
            current = heading_key(lines[0][3:])
            block = "\n".join(lines[1:]).strip()
            if not block:
                continue
        if current is None:
            continue
        if current == "Kaynaklar":
            last = None
            for line in block.split("\n"):
                if m := re.match(r"\[(\d+)\]\s*(.*)", line):
                    last = m.group(1)
                    sources[last] = m.group(2)
                elif last and line.strip():
                    sources[last] += " · " + line.strip().lstrip("- ")
            continue
        kind = "quote" if block.startswith(">") else "para"
        body = re.sub(r"^>\s?", "", block, flags=re.M) if kind == "quote" else block
        if body.startswith("Yapay zekâ tercümesi:"):
            sections[current].append(("tr", kind, body.removeprefix("Yapay zekâ tercümesi:").strip()))
        else:
            sections[current].append(("ar" if _arabic_ratio(body) > 0.5 else "tr", kind, body))
    # alıntının tercümesi alıntı gibi görünsün. Ama paragrafın tercümesi de alıntılardan sonra gelebilir (D12.5 T1'in
    # yazımı: Arapça paragraf, alıntılar, sonra paragrafın tercümesi): işaret ([n], [belâgat…]) taşıyan ya da alıntıdan
    # çok uzun tercüme paragrafındır (2026-11-17).
    for blocks in sections.values():
        for i in range(1, len(blocks)):
            if blocks[i][0] == "tr" and blocks[i - 1][1] == "quote" and blocks[i - 1][0] == "ar" \
                    and not quote_tr_is_paragraph(blocks[i][2], blocks[i - 1][2]):
                blocks[i] = ("tr", "quote", blocks[i][2])
    return dict(sections), sources


def unit_node(cfg: dict, work: str) -> str:
    return next(n for n in cfg["nodes"] if n.startswith(work + "/"))


def unit_sentences(cfg: dict, work: str) -> list[tuple[str, str, str, str]]:
    """Gizlenen birimin cümleleri, alt bölümleriyle, kitap sırasıyla: (kimlik, paragraf, metin, yerel kimlik). Yerel
    kimlik birimin düğümüne göredir: tek bölümlü birimde `c004`, alt bölümlüde `mukaddime/c019` (31–33). `sections`'ın
    sınırları bu yerel kimliklerle yazılır."""
    conn = sqlite3.connect(GENEL_DB)
    node = unit_node(cfg, work)
    parts = cfg.get("parcalar", {}).get(work) or [(node, None, None)]
    out = []
    for part, first, last in parts:      # geliştirme birimleri: Türkçe birden çok düğüme yayılır (UNITS'in notu)
        inside = first is None
        for sid, pid, text in conn.execute(
                "SELECT id, paragraph_id, text FROM sentences WHERE node_id = ? OR node_id LIKE ? ORDER BY seq",
                (part, part + "/%")):
            short = sid[len(part) + 1:]
            inside = inside or short == first
            if inside:
                out.append((sid, pid, text, local_id(cfg, work, sid)))
            if short == last:
                break
    return out


def local_id(cfg: dict, work: str, sid: str) -> str:
    """Cümlenin birimdeki yerel kimliği: birimin düğümüne göre (`c004`); başka bir düğümdeki parçada düğümün son
    kesimiyle (`14-15-ayetlerin-tefsiri/c003`)."""
    node = unit_node(cfg, work)
    if sid.startswith(node + "/"):
        return sid[len(node) + 1:]
    parent, _, short = sid.rpartition("/")
    return f"{parent.rsplit('/', 1)[-1]}/{short}"


def hidden_sections(cfg: dict, work: str) -> dict[str, list[str]]:
    """Gizlenen metnin vecihleri: {vecih: [paragraf metni]}."""
    bounds = cfg["sections"][work]
    order = [(k, v) for k, v in bounds.items() if k != "son"]
    out: dict[str, list] = defaultdict(list)
    current, para, last = None, None, None
    for sid, pid, text, local in unit_sentences(cfg, work):
        if last is not None and last == bounds.get("son"):
            break
        for key, first in order:
            if local == first:
                current, para = key, None
        last = local
        if current is None:
            continue
        if pid != para:
            out[current].append(text)
            para = pid
        else:
            out[current][-1] += " " + text
    return dict(out)


ARABIC_RUN = re.compile(r"[\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufeff][\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufeff\s\-]*")


def _blocks_plain(text: str) -> str:
    """Notun alıntısı: işaretsiz düz metin, ilk 200 harf."""
    return re.sub(r"\s+", " ", re.sub(r"\*\*|\[[^\]\n]{1,80}\]", "", text)).strip()[:200]


# ---------------------------------------------------------------- kaynakların metni

def draft_sources(log: Path) -> dict[str, tuple[str, str]]:
    """Taslağın kaynak numarası -> (sunucu, kimlik): her sunucunun son `cite` çağrısından (`first` + sıra).
    Düzeltilmiş taslakta (D12, `d1-duzelt.py`) eşleme yanındaki `<taslak>.kaynak.json`'dadır: asıl taslağınki ile
    düzeltmenin yeni kaynakları birleşik (aynı sunucunun ikinci `cite`'ı öncekini silmesin diye)."""
    side = log.with_suffix(".kaynak.json")
    if side.exists():
        return {k: tuple(v) for k, v in json.loads(side.read_text(encoding="utf-8")).items()}
    # Bütün `cite` çağrıları sırayla birleşir, aynı numarada sonraki öncekini ezer (2026-11-18'e kadar her sunucunun yalnız
    # son çağrısı okunuyordu: 9–10 taslak 8'de Risale'nin ilk çağrısı (2–21) ikincisiyle (14) kayboldu)
    out = {}
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") != "assistant":
            continue
        for block in event["message"].get("content", []):
            if block.get("type") == "tool_use" and block["name"].endswith("__cite"):
                server, inp = block["name"].split("__")[1], block.get("input") or {}
                first = int(inp.get("first") or 1)
                for i, item in enumerate(inp.get("sources") or inp.get("ids") or []):
                    out[str(first + i)] = (server, item["id"] if isinstance(item, dict) else item)
    return out


class SourceTexts:
    """Kaynak kimliğinden metin: Risale ve tefsir prova veritabanlarından, hadis kütüphanesinden, Kur'ân'dan."""

    def __init__(self, unit: str):
        work = OUT / unit
        self.dbs = {"risale": [work / "risale.db", GENEL_DB], "tefsir": [work / "tefsir.db", TEFSIR_DB],
                    "klasik": [DIST_DIR / "klasik" / "risale.db"],                    # D2'nin taslakları
                    "hadis": [HADIS_DB]}
        self.conns: dict[Path, sqlite3.Connection] = {}

    def _conn(self, path: Path) -> sqlite3.Connection | None:
        if path not in self.conns:
            self.conns[path] = sqlite3.connect(f"file:{path}?mode=ro", uri=True) if path.exists() else None
        return self.conns[path]

    @staticmethod
    def _alias(conn: sqlite3.Connection, sid: str) -> tuple[str, str] | None:
        try:
            return conn.execute("SELECT new_first, new_last FROM sentence_aliases WHERE old_id = ?", (sid,)).fetchone()
        except sqlite3.OperationalError:                # A6'dan önceki veritabanı
            return None

    def sentences(self, conn: sqlite3.Connection, sid: str) -> str | None:
        first, _, last = sid.partition("..")
        end_id = (first.rsplit("/", 1)[0] + "/" + last if "/" not in last else last) if last else ""
        row = conn.execute("SELECT seq, node_id FROM sentences WHERE id = ?", (first,)).fetchone()
        if not row and (alias := self._alias(conn, first)):         # A6: yeniden numaralanmış tefsir kimliği
            first = alias[0]
            row = conn.execute("SELECT seq, node_id FROM sentences WHERE id = ?", (first,)).fetchone()
            if not last and alias[1] != alias[0]:
                end_id = last = alias[1]
        if not row:
            return None
        if not last:
            return conn.execute("SELECT text FROM sentences WHERE id = ?", (first,)).fetchone()[0]
        end = conn.execute("SELECT seq FROM sentences WHERE id = ?", (end_id,)).fetchone()
        if not end and (alias := self._alias(conn, end_id)):
            end = conn.execute("SELECT seq FROM sentences WHERE id = ?", (alias[1],)).fetchone()
        rows = conn.execute("SELECT text FROM sentences WHERE seq BETWEEN ? AND ? ORDER BY seq",
                            (row[0], end[0] if end else row[0])).fetchall()
        return " ".join(t for (t,) in rows)

    def hadith(self, conn: sqlite3.Connection, hid: str) -> str | None:
        for table, col in (("lib_units", "text"),):                    # hadis_db.py
            if _has(conn, table):
                row = conn.execute(f"SELECT {col} FROM {table} WHERE id = ?", (hid,)).fetchone()
                if row:
                    return row[0]
        return self.sentences(conn, hid) if _has(conn, "sentences") else None

    def quran(self, cite: str) -> str | None:
        m = re.search(r"(\d+):(\d+)(?:[-–](\d+))?", cite)
        conn = self._conn(GENEL_DB)
        if not m or "Sûresi" not in cite or conn is None:
            return None
        sura, a, b = int(m[1]), int(m[2]), int(m[3] or m[2])
        rows = conn.execute("SELECT ayah, text FROM quran_ayahs WHERE sura = ? AND ayah BETWEEN ? AND ? ORDER BY ayah",
                            (sura, a, b)).fetchall()
        return " ".join(f"{t} ﴿{n}﴾" for n, t in rows) or None

    def text(self, server: str | None, sid: str | None, cite: str) -> str | None:
        if sid is None:
            return self.quran(cite)
        for path in self.dbs.get(server, []):
            conn = self._conn(path)
            if conn is None:
                continue
            try:
                found = self.hadith(conn, sid) if server == "hadis" else self.sentences(conn, sid)
            except sqlite3.Error:
                found = None
            if found:
                return found
        return None


# ---------------------------------------------------------------- ortak diziler

def _marked(text: str, shared: set) -> str:
    """Paylaşılan 6'lı diziye giren kelimeleri \\x01…\\x02 ile çevirir (işaretleme kaçışlamadan sonra <mark> olur)."""
    if not shared:
        return text
    tokens = re.split(r"(\s+)", text)
    seq = [(w, i) for i, tok in enumerate(tokens) if tok.strip() for w in search_words(tok)]
    covered: set[int] = set()
    for j in range(len(seq) - N + 1):
        if tuple(w for w, _ in seq[j:j + N]) in shared:
            covered |= {i for _, i in seq[j:j + N]}
    return "".join(f"\x01{t}\x02" if i in covered else t for i, t in enumerate(tokens))


def _unmark(html_text: str) -> str:
    return html_text.replace("\x01", '<mark class="ez">').replace("\x02", "</mark>")


# ---------------------------------------------------------------- okuma sayfası

TEMPLATE = Path(__file__).with_name("d1-okuma-sablon.html")
PAGE_OUT = KEEP / "okuma.html"
PAGE_YZ = KEEP / "okuma-yz.html"           # D7.6: kullanıcının sayfası, yapay zekâ karşılaştırma katmanıyla
NOTE_TYPES = {"dogru": "doğru, iyi", "yanlis": "yanlış", "eksik": "eksik", "fazla": "fazla", "uydurma": "uydurma",
              "irab": "i'râb, dil", "belagat": "belâgat", "usul": "usul", "kaynak": "kaynak, atıf",
              "uslup": "üslûp, tercüme", "diger": "diğer"}
# D1.4: usul özetinin 4. ve 8. bölümleri. Kimlikler değişmez (notlar ve rapor onlarla birleşir).
CRITERIA = [
    ("sira", "Sıra ve düzen", "Âyet, gerekirse mukaddime, V1, V2, V3 (özet 4, 8.4)"),
    ("v1", "Birinci vecih: öncesiyle nazım", "Âyetin mâkabliyle irtibatı doğru ve yeterli mi (4.1)"),
    ("v2", "İkinci vecih: cümleler arası nazım", "Cümlelerin birbirini nasıl istediği (4.2)"),
    ("v3", "Üçüncü vecih: hey'et ve kelimeler", "Hey'et, kayıt ve kelime nükteleri; tercih soruları (4.3)"),
    ("maksat", "Dört maksat kuralı", "Asıl maksat söylenmiş; öbürleri yalnız lafza dayanınca, derecesiyle (8.5)"),
    ("mukaddime", "Mukaddime kuralı", "Yalnız dört durumdan biri varsa, kısa, lafza bağlı (8.6)"),
    ("kabul", "Kabul ölçüsü ve delâlet derecesi", "Nükte dile, belâgate ve şeriatin maksatlarına uygun; derecesi belli (8.7)"),
    ("dil", "Dil ve i'râb doğruluğu", "Arapçanın doğruluğu (ehline)"),
    ("belagat", "Belâgat doğruluğu", "Belâgat iddialarının doğruluğu (ehline)"),
    ("kaynak", "Kaynağa bağlılık", "Her iddia bir kaynağa ya da âyetin lafzına bağlı (8.3)"),
    ("uydurma", "Uydurma yok", "Olmayan söz, yanlış atıf, yanlış nakil yok (2: en iyi)"),
    ("uslup", "Üslûp ve tercüme", "Îcâz; Türkçe tercüme Abdülmecid Nursî tarzına yakın (D1.2c)"),
]


def _inline(text: str, sources: dict, lang: str = "ar") -> str:
    import html
    s = html.escape(text)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    if lang == "tr":            # Türkçe içindeki Arapça: sağdan sola yalıtılır (ayraçlar ters dönmesin)
        s = ARABIC_RUN.sub(lambda m: f'<bdi class="arw" dir="rtl">{m.group(0).strip()}</bdi>'
                           + (" " if m.group(0).endswith(" ") else ""), s)

    def mark(m: re.Match) -> str:
        inner = m.group(1)
        clean = inner.replace("\x01", "").replace("\x02", "")
        if re.fullmatch(r"[\d,\s]+", clean):
            nums = [n.strip() for n in clean.split(",")]
            title = html.escape(" | ".join(f"[{n}] {sources.get(n, '')}" for n in nums), quote=True)
            return f'<span class="ref" data-n="{",".join(nums)}" title="{title}">[{clean}]</span>'
        cls = "own" if "kendi tespiti" in clean or "istinbat" in clean else "src"
        nums = re.findall(r"\b\d+\b", clean)
        title = html.escape(" | ".join(f"[{n}] {sources.get(n, '')}" for n in nums), quote=True)
        data = f' data-n="{",".join(nums)}"' if nums else ""
        return f'<span class="mk {cls}"{data} title="{title}">[{clean}]</span>'
    return _unmark(re.sub(r"\[([^\]\n]{1,80})\]", mark, s).replace("\n", "<br>"))


def _hidden_paragraphs(cfg: dict) -> dict[str, dict[str, list[str]]]:
    return {"ar": hidden_sections(cfg, "isaratul-icaz-arabi"), "tr": hidden_sections(cfg, "isaratul-icaz")}


def unit_data(unit: str, quran: set) -> dict | None:
    cfg = UNITS[unit]
    keep = DRAFTS / unit
    paths = sorted(keep.glob("taslak-*.md"), key=lambda p: int(p.stem.split("-")[1]))
    if not paths:
        return None
    hidden = _hidden_paragraphs(cfg)
    hidden_sh = {lang: set().union(*(shingles(p) for ps in secs.values() for p in ps)) - quran
                 for lang, secs in hidden.items()}
    texts = SourceTexts(unit)
    drafts = {}
    for path in paths:
        meta = json.loads((keep / f"{path.stem}.json").read_text())
        raw = path.read_text(encoding="utf-8")
        sections, cites = parse_draft(raw)
        ids = draft_sources(keep / f"{path.stem}.jsonl") if (keep / f"{path.stem}.jsonl").exists() else {}
        sources = {}
        for n, cite in cites.items():
            server, sid = ids.get(n, (None, None))
            sources[n] = {"c": cite, "i": sid, "t": texts.text(server, sid, cite.split(" · ")[0])}
        draft_sh = {lang: set().union(*(shingles(t) for blocks in sections.values() for bl, _, t in blocks if bl == lang))
                    - quran for lang in ("ar", "tr")}
        blocks: dict = {}
        for key, items in sections.items():
            if key not in SECTION_TITLES:
                continue
            for lang in ("ar", "tr"):
                rows = [(kind, text) for bl, kind, text in items if bl == lang]
                blocks.setdefault(key, {})[lang] = [
                    {"a": f"{key}/{lang}/{i}", "q": kind == "quote", "x": _blocks_plain(text),
                     "h": _inline(_marked(text, hidden_sh[lang] if key != "Âyet" else set()), cites, lang)}
                    for i, (kind, text) in enumerate(rows)]
        hidden_html = {lang: {key: [{"a": f"{key}/{lang}/h{i}", "x": _blocks_plain(p),
                                     "h": (_inline(_marked(p, draft_sh[lang]), {}, "tr") if lang == "tr"
                                           else _unmark(__import__("html").escape(_marked(p, draft_sh[lang]))))}
                                    for i, p in enumerate(paras)]
                              for key, paras in secs.items()} for lang, secs in hidden.items()}
        n = path.stem.split("-")[1]
        cost = f", ≈{meta['cost_usd']:.2f} $" if meta.get("cost_usd") else ""
        drafts[path.stem] = {
            "label": f"Taslak {n}", "short": f"istem {meta.get('istem', 'tam')} {meta.get('surum', 'v1')}",
            "meta": (f"{meta['model']}, {meta['effort']}, istem {meta.get('istem', 'tam')} {meta.get('surum', 'v1')} ({meta.get('prompt_sha', '')}), "
                     f"{meta['seconds'] // 60} dk{cost}, {sum(meta['calls'].values())} araç çağrısı, "
                     f"{len(cites)} kaynak, ortak dizi: Arapça {len(draft_sh['ar'] & hidden_sh['ar'])}"),
            "blocks": blocks, "sources": sources, "hidden": hidden_html}
    ayahs = ayah_range(cfg)
    return {"title": f"{cfg['sura_name']} {ayahs}", "sections": SECTION_TITLES, "drafts": drafts,
            "hidden_titles": {"ar": "İşârâtü'l-İ'câz (Arapça asıl)", "tr": "Abdülmecid Nursî tercümesi"}}


def okuma() -> None:
    quran = quran_shingles()
    units = {u: d for u in UNITS if (d := unit_data(u, quran))}
    data = {"units": units, "note_types": NOTE_TYPES, "criteria": CRITERIA}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    PAGE_OUT.write_text(TEMPLATE.read_text(encoding="utf-8").replace("{data}", blob), encoding="utf-8")
    counts = ", ".join(f"{u}: {len(d['drafts'])} taslak" for u, d in units.items())
    print(f"{PAGE_OUT.relative_to(ROOT)} ({counts})")
    # D7.6: yapay zekâ karşılaştırması yalnız kullanıcının sayfasında (okuyuculara giden okuma.html'de yok)
    import importlib.util
    spec = importlib.util.spec_from_file_location("d1_yz", ROOT / "scripts" / "taslak" / "d1-yz.py")
    yz = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(yz)
    layers = {u: layer for u in units if (layer := yz.page_data(u))}
    if layers:
        for u, layer in layers.items():
            units[u]["yz"] = layer
        blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        PAGE_YZ.write_text(TEMPLATE.read_text(encoding="utf-8").replace("{data}", blob), encoding="utf-8")
        print(f"{PAGE_YZ.relative_to(ROOT)} (yapay zekâ karşılaştırması: {', '.join(layers)}; okuyuculara gönderilmez)")


# ---------------------------------------------------------------- notlar

NOTES_DIR = KEEP / "notlar"


def notlar(files: list[Path]) -> None:
    """Dışa aktarılan not dosyalarını `data/d1/notlar/`a alır; bütün dosyalardan birim başına `notlar.md` yazar."""
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    for f in files:
        payload = json.loads(f.read_text(encoding="utf-8"))
        if payload.get("app") != "d1-okuma":
            sys.exit(f"{f}: okuma sayfasının dışa aktarma dosyası değil")
        target = NOTES_DIR / f.name
        if not target.exists():
            shutil.copyfile(f, target)
            print(f"alındı: {target.relative_to(ROOT)}")
    notes: dict[str, dict] = {}
    rubric: dict[tuple, dict] = {}
    for f in sorted(NOTES_DIR.glob("*.json")):
        payload = json.loads(f.read_text(encoding="utf-8"))
        for n in payload.get("notes", []):
            if n["id"] not in notes or n["at"] > notes[n["id"]]["at"]:
                notes[n["id"]] = n
        for r in payload.get("rubric", []):
            rubric[(r["unit"], r["draft"], r["reader"])] = r["scores"]
    for unit in UNITS:
        mine = [n for n in notes.values() if n["unit"] == unit]
        scores = {k: v for k, v in rubric.items() if k[0] == unit}
        if not mine and not scores:
            continue
        path = DRAFTS / unit / "notlar.md"
        path.write_text(notes_report(unit, mine, scores), encoding="utf-8")
        print(f"{path.relative_to(ROOT)}: {len(mine)} not, {len(scores)} çizelge")


def notes_report(unit: str, notes: list[dict], scores: dict) -> str:
    drafts = sorted({n["draft"] for n in notes} | {k[1] for k in scores}, key=lambda d: int(d.split("-")[1]))
    readers = sorted({n["reader"] for n in notes} | {k[2] for k in scores})
    lines = [f"# Prova {unit}: okuma notları", "",
             f"`uv run python scripts/taslak/d1-prova.py notlar` ile `data/d1/notlar/` dosyalarından üretilir; elle "
             f"düzenlenmez. Okuyucular: {', '.join(readers)}.", ""]
    lines += ["## Sayılar", "", "| Taslak | " + " | ".join(NOTE_TYPES.values()) + " | ehline sor |",
              "|---|" + "---:|" * (len(NOTE_TYPES) + 1)]
    for d in drafts:
        c = Counter(n["type"] for n in notes if n["draft"] == d)
        e = sum(1 for n in notes if n["draft"] == d and n.get("expert"))
        lines.append(f"| {d} | " + " | ".join(str(c.get(k, 0) or "") for k in NOTE_TYPES) + f" | {e or ''} |")
    if scores:
        cols = sorted(scores, key=lambda k: (int(k[1].split("-")[1]), k[2]))
        lines += ["", "## Ölçüt çizelgesi", "", "0 yok ya da yanlış, 1 kısmen, 2 iyi; boş: bakılmadı.", "",
                  "| Ölçüt | " + " | ".join(f"{d} · {r}" for _, d, r in cols) + " |",
                  "|---|" + "---:|" * len(cols)]
        for key, label, _ in CRITERIA:
            vals = [scores[c].get(key, {}).get("score") for c in cols]
            lines.append(f"| {label} | " + " | ".join("" if v is None else str(v) for v in vals) + " |")
        totals = [sum(v.get("score") or 0 for v in scores[c].values()) for c in cols]
        lines.append("| **Toplam** | " + " | ".join(f"**{t}**" for t in totals) + " |")
        reasons = [(c, key, scores[c][key]["note"]) for c in cols for key, _, _ in CRITERIA
                   if scores[c].get(key, {}).get("note")]
        if reasons:
            labels = {k: lab for k, lab, _ in CRITERIA}
            lines += ["", "Gerekçeler:", ""] + [f"- {d} · {r} · {labels[k]}: {t}" for (_, d, r), k, t in reasons]
    expert = [n for n in notes if n.get("expert")]
    if expert:
        lines += ["", "## Ehline sorulacaklar", ""]
        for n in sorted(expert, key=lambda n: (n["draft"], n["anchor"])):
            lines += [f"- **{n['draft']} · {SECTION_TITLES.get(n['anchor'].split('/')[0], n['anchor'])}** "
                      f"({n['reader']}): {n['text']}", f"  > {n.get('excerpt', '')}"]
    side_name = {"taslak": "taslakta", "isarat": "İşârât'ın metninde", "bolum": "bölüme"}
    for d in drafts:
        lines += ["", f"## {d}", ""]
        for key in SECTION_TITLES:
            ns = sorted((n for n in notes if n["draft"] == d and n["anchor"].split("/")[0] == key),
                        key=lambda n: (n["side"], n["anchor"], n["at"]))
            if not ns:
                continue
            lines += [f"### {SECTION_TITLES[key]}", ""]
            for n in ns:
                lines += [f"- **{NOTE_TYPES.get(n['type'], n['type'])}, {['', 'küçük', 'orta', 'önemli'][n['severity']]}**"
                          f"{' · ehline sor' if n.get('expert') else ''} · {side_name.get(n['side'], n['side'])} "
                          f"({n.get('lang', '')}) · {n['reader']}: {n['text']}"]
                if n.get("excerpt") and n["side"] != "bolum":
                    lines.append(f"  > {n['excerpt']}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _has(conn: sqlite3.Connection, table: str) -> bool:
    return bool(conn.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (table,)).fetchone())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("hazirla")
    p.add_argument("unit", choices=UNITS)
    p.add_argument("--istem", choices=ISTEM, default="tam")
    p.add_argument("--db-yenile", action="store_true")
    p.add_argument("--surum", choices=PROMPTS, default="v1")
    p = sub.add_parser("yazdir")
    p.add_argument("unit", choices=UNITS)
    p.add_argument("--istem", choices=ISTEM, default="tam")
    p.add_argument("--kez", type=int, default=1)
    p.add_argument("--model", default="claude-fable-5-2")
    p.add_argument("--effort", default="high")
    p.add_argument("--surum", choices=PROMPTS, default="v1")
    p = sub.add_parser("karsilastir")
    p.add_argument("unit", choices=UNITS)
    sub.add_parser("okuma")
    p = sub.add_parser("notlar")
    p.add_argument("files", nargs="*", type=Path, help="okuyucuların dışa aktardığı not dosyaları")
    args = parser.parse_args()
    if args.command == "hazirla":
        hazirla(args.unit, args.istem, args.db_yenile, args.surum)
    elif args.command == "yazdir":
        yazdir(args.unit, args.kez, args.model, args.effort, args.istem, args.surum)
    elif args.command == "okuma":
        okuma()
    elif args.command == "notlar":
        notlar(args.files)
    else:
        karsilastir(args.unit)


if __name__ == "__main__":
    main()
