"""Klasik eserler (E2, `docs/e2-adaylar.md`): OpenITI sürümleri, sabit commit'ten.

    uv run python -m risale_mcp.fetch klasik        # data/raw/openiti/<anahtar>.txt ve .yml

Birinci dilim (kullanıcının seçimi, 2026-11-13): belâgat ve terim eserleri. Her eserin seçilen sürümü (`<eser>`) ve
baskısını doğrulamak için bir karşılaştırma sürümü (`<eser>-<kaynak>`) indirilir; metin yalnız seçilenden alınır.
Anahtar eserin kimliğidir: `data/raw/openiti/` alanlar arasında ortaktır (`delail` Beyhakî'nin Delâil'idir).
Lisans CC BY-NC-SA 4.0 (`docs/izinler.md`, OpenITI satırı).
"""

from pathlib import Path

from risale_mcp.sources import openiti
from risale_mcp.sources.http import PoliteClient

COMMITS = {                                      # 2026-11-13'te depoların son commit'i
    "0475AH": "cc9beb0d9645e8cdce892556423b9926a127054f",
    "0525AH": "6290621b58e063ed1aa47ffd0a6fc1630191e7cb",
    "0650AH": "15542bc9cc4373c7d7132735050ca1335060fd26",
    "0825AH": "bae1fba53712c020fe43e3e60b37dfe61f2b64a8",
    # E5 (2026-11-25'te depoların son commit'i)
    "0150AH": "f9a52b5bbc3a65673fc73fb32331e7f33811c480",
    "0775AH": "61b0c7891699554aeff8dffdb8b1a2a59d2d22ab",
    "0800AH": "5510794124fa4810c19e67582b38260e98b6baea",
    "0925AH": "4f0f4562d1e13083c593e3a0ca6a19a3eb33805e",
    # E9 ve E10 (2026-12-02'de depoların son commit'i; 0775AH değişmemiş)
    "0225AH": "2cfdc8cf1b89abfd15463d1c429fbb822aa5d9a5",
    "0250AH": "0cc00c0646c81988c75a3815fe6d9a5fa65ce592",
    "0400AH": "5bb6966d8df2ed22b1bff5cdbe29bb9c24f3ca29",
    "0600AH": "ea4bdc6517a49d07106f223aa0869aa7c21b9589",
    "0750AH": "3a235a291ba442ce3795048254675dc0a2361f52",
    "1000AH": "55a280982e225ff8652737b70d99a337cb939546",
    "1075AH": "f2c1134cf9bea94a325ff37dafd91671d204ec69",
    "1100AH": "aef851961abf65f7cc4986a0fb420179d60f81c4",
    "1250AH": "3a00e7f208446a7d10db06b476497aae8befa20d",
    "1275AH": "d6d3091d7477cc4d2f4cdcd71e5873e90f5d28e8",
}
# anahtar -> (depo, yazar/eser klasörü, sürüm)
VERSIONS = {
    "delailul-icaz": ("0475AH", "0471CabdQahirJurjani/0471CabdQahirJurjani.DalailIcjaz", "Shamela0012055-ara1"),
    "delailul-icaz-jk": ("0475AH", "0471CabdQahirJurjani/0471CabdQahirJurjani.DalailIcjaz", "JK001019-ara1"),
    "esrarul-belaga": ("0475AH", "0471CabdQahirJurjani/0471CabdQahirJurjani.AsrarBalagha", "Shamela0008187-ara1"),
    "esrarul-belaga-shamay": ("0475AH", "0471CabdQahirJurjani/0471CabdQahirJurjani.AsrarBalagha", "ShamAY0032338-ara1"),
    "miftahul-ulum": ("0650AH", "0626IbnMuhammadKhwarazmiSakkaki/0626IbnMuhammadKhwarazmiSakkaki.MiftahCulum",
               "Shamela0026581-ara1"),
    "miftahul-ulum-jk": ("0650AH", "0626IbnMuhammadKhwarazmiSakkaki/0626IbnMuhammadKhwarazmiSakkaki.MiftahCulum",
                  "JK010081-ara1"),
    # Ta'rîfât: Shamela sürümü (DKİ 1403/1983) noktalamalı ve temiz; JK sürümünde (Ebyârî) OCR artıkları var
    "tarifat": ("0825AH", "0816IbnMuhammadSharifJurjani/0816IbnMuhammadSharifJurjani.Tacrifat", "Shamela0007312-ara1"),
    "tarifat-jk": ("0825AH", "0816IbnMuhammadSharifJurjani/0816IbnMuhammadSharifJurjani.Tacrifat", "JK000768-ara1"),
    # Müfredât: JK sürümü (Kîlânî) her maddeyi "kök : …" paragrafıyla verir, âyetleri işaretler; Shamela sürümünde
    # (Dâvûdî) madde başlığı işareti yer yer kelimelerin içine girmiş ("[الح|شر|/ 14]"): metin kurulamıyor
    "mufredat": ("0525AH", "0502RaghibIsbahani/0502RaghibIsbahani.Mufradat", "JK001150-ara1"),
    "mufredat-shamela": ("0525AH", "0502RaghibIsbahani/0502RaghibIsbahani.Mufradat", "Shamela0023636-ara1"),
    # E5 (2. dilim ve el-Mevâhib, kullanıcının seçimi 2026-11-24; `docs/e5-risalede-anilan-eserler.md`).
    # Şerhu'l-Mevâkıf: OpenITI'de Îcî'nin adı altında "المواقف" diye durur, içi Seyyid Şerîf'in şerhidir (Umeyre,
    # Dâru'l-Cîl 1997); metin "# المتن #" ile ayrılır. Şârihin adıyla duran tek sürüm OCR'dır (Kraken).
    # Aynı baskının iki sürümü: ShamAY başlıklı (Şâmile'nin içindekilerinden, "AUTO"), JK başlıksız; metin ShamAY'den.
    "serhul-mevakif": ("0775AH", "0756CadudDinIji/0756CadudDinIji.Mawaqif", "ShamAY0033881-ara1"),
    "serhul-mevakif-jk": ("0775AH", "0756CadudDinIji/0756CadudDinIji.Mawaqif", "JK001335-ara1"),
    "serhul-makasid": ("0800AH", "0792IbnCumarTaftazani/0792IbnCumarTaftazani.SharhMaqasid", "JK001157-ara1"),
    "serhul-makasid-shamay": ("0800AH", "0792IbnCumarTaftazani/0792IbnCumarTaftazani.SharhMaqasid",
                              "ShamAY0033884-ara1"),
    # Telvîh: JK sürümü yalnız Teftâzânî'nin şerhidir (Tavzîh karışmamış), başlıksız; ShamAY sürümü aynı baskıda
    # (Umeyrât) Tavzîh'le sayfa sayfa iç içe, başlıklı: başlıklar ondan, metin eşleştirilerek alınır.
    "telvih": ("0800AH", "0792IbnCumarTaftazani/0792IbnCumarTaftazani.TalwihCalaTawdih", "JK007110-ara1"),
    "telvih-shamela": ("0800AH", "0792IbnCumarTaftazani/0792IbnCumarTaftazani.TalwihCalaTawdih",
                       "Shamela0009508-ara1"),
    "telvih-shamay": ("0800AH", "0792IbnCumarTaftazani/0792IbnCumarTaftazani.SharhTalwih", "ShamAY0034200-ara1"),
    # Munkız: ShamAY (Câbir) baskının paragraflarıyla; JK aynı baskı, 23 uzun paragraf.
    "munkiz": ("0525AH", "0505Ghazali/0505Ghazali.Munqidh", "ShamAY0033739-ara1"),
    "munkiz-jk": ("0525AH", "0505Ghazali/0505Ghazali.Munqidh", "JK009330-ara1"),
    "fikhul-ekber": ("0150AH", "0150AbuHanifa/0150AbuHanifa.FiqhAkbar", "Shamela0006388-ara1"),
    "mevahib": ("0925AH", "0923AhmadQastallani/0923AhmadQastallani.MawahibLaduniyya", "Shamela0023685-ara1"),
    "ihya": ("0525AH", "0505Ghazali/0505Ghazali.IhyaCulumDin", "JK000001-ara1"),
    "ihya-shamela": ("0525AH", "0505Ghazali/0505Ghazali.IhyaCulumDin", "Shamela0009472-ara1.completed"),
    # E9 siyer (kullanıcının seçimi, 2026-12-02; `docs/e9-e10-secim.md`)
    "ibn-hisam": ("0225AH", "0213IbnHisham/0213IbnHisham.SiraNabawiyya", "Shamela0023833-ara1.completed"),
    "ibn-hisam-jk": ("0225AH", "0213IbnHisham/0213IbnHisham.SiraNabawiyya", "JK000797-ara1"),
    "tabakat": ("0250AH", "0230IbnSacd/0230IbnSacd.TabaqatKubra", "ShamAY0035884-ara1.mARkdown"),
    "tabakat-abbas": ("0250AH", "0230IbnSacd/0230IbnSacd.TabaqatKubra", "Shamela0009351-ara2"),
    "uyunul-eser": ("0750AH", "0734IbnSayyidNas/0734IbnSayyidNas.CuyunAthar", "Shamela0023653-ara1"),
    "sire-ibn-kesir": ("0775AH", "0774IbnKathir/0774IbnKathir.Bidaya", "Shamela0000930-ara6"),
    # E10 fıkıh (kullanıcının seçimi, 2026-12-02)
    "reddul-muhtar": ("1275AH", "1252IbnCabidinDimashqi/1252IbnCabidinDimashqi.RaddMukhtar", "JK000170-ara1"),
    "mecmaul-enhur": ("1100AH", "1078ShaykhiZadahDamadAfandi/1078ShaykhiZadahDamadAfandi.MajmacAnhur", "JK007130-ara1"),
    "merakil-felah": ("1075AH", "1069IbnCammarShurunbulali/1069IbnCammarShurunbulali.MaraqiFalahSharhNurIdah",
                      "Shamela0000412-ara1"),
    "mugnil-muhtac": ("1000AH", "0977KhatibShirbini/0977KhatibShirbini.MughniMuhtaj", "JK000888-ara1"),
    "fethul-muin": ("1000AH", "0987ZaynDinMalibari/0987ZaynDinMalibari.FathMucin", "JK000228-ara1"),
    "hasiyetud-desuki": ("1250AH", "1230IbnAhmadDasuqi/1230IbnAhmadDasuqi.HashiyatCalaSharhKabir", "JK000241-ara1"),
    "risale-kayrevani": ("0400AH", "0386IbnAbiZaydQayrawani/0386IbnAbiZaydQayrawani.Risala", "JK000171-ara1"),
    "kessaful-kina": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.KashshafQinac", "JK000148-ara1"),
    "ravzul-murbi": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.RawdMurbic", "JK000190-ara1"),
    "bidayetul-muctehid": ("0600AH", "0595IbnRushdHafid/0595IbnRushdHafid.BidayatMujtahid", "JK000222-ara1"),
    "bidayetul-muctehid-shamela": ("0600AH", "0595IbnRushdHafid/0595IbnRushdHafid.BidayatMujtahid",
                                   "Shamela0021739-ara1"),
    # Başlıklı karşılaştırma sürümleri (JK fıkıh sürümlerinde başlık satırı yok)
    "reddul-muhtar-shamela": ("1275AH", "1252IbnCabidinDimashqi/1252IbnCabidinDimashqi.RaddMukhtar", "Shamela0021613-ara1"),
    "mecmaul-enhur-shamay": ("1100AH", "1078ShaykhiZadahDamadAfandi/1078ShaykhiZadahDamadAfandi.MajmacAnhur",
                             "ShamAY0034212-ara1"),
    "mecmaul-enhur-shamela": ("1100AH", "1078ShaykhiZadahDamadAfandi/1078ShaykhiZadahDamadAfandi.MajmacAnhur",
                              "Shamela0021644-ara1"),
    "mugnil-muhtac-shamay": ("1000AH", "0977KhatibShirbini/0977KhatibShirbini.MughniMuhtaj", "ShamAY0034254-ara1"),
    "mugnil-muhtac-shamela": ("1000AH", "0977KhatibShirbini/0977KhatibShirbini.MughniMuhtaj", "Shamela0011444BK2-ara1"),
    "fethul-muin-shamay": ("1000AH", "0987ZaynDinMalibari/0987ZaynDinMalibari.FathMucin", "ShamAY0034252-ara1"),
    "fethul-muin-shamela": ("1000AH", "0987ZaynDinMalibari/0987ZaynDinMalibari.FathMucin", "Shamela0011327-ara1"),
    "hasiyetud-desuki-shamela": ("1250AH", "1230IbnAhmadDasuqi/1230IbnAhmadDasuqi.HashiyatCalaSharhKabir",
                                 "Shamela0021604-ara1"),
    "risale-kayrevani-shamela": ("0400AH", "0386IbnAbiZaydQayrawani/0386IbnAbiZaydQayrawani.Risala", "Shamela0011373-ara1"),
    "kessaful-kina-shamay": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.KashshafQinac",
                             "ShamAY0034261-ara1"),
    "kessaful-kina-shamela": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.KashshafQinac",
                              "Shamela0021642-ara1"),
    "ravzul-murbi-shamay": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.RawdMurbic", "ShamAY0034262-ara1"),
    "ravzul-murbi-shamela": ("1075AH", "1051IbnYunusBuhutiHanbali/1051IbnYunusBuhutiHanbali.RawdMurbic",
                             "Shamela0001679-ara1"),
}
TEXTS = {key: openiti.Text(repo, COMMITS[repo], f"{folder}/{folder.rsplit('/', 1)[1]}.{version}")
         for key, (repo, folder, version) in VERSIONS.items()}


def fetch(root: Path, client: PoliteClient, *, refresh: bool = False) -> None:
    openiti.fetch(TEXTS, root, client, refresh=refresh)
