"""Klasik eserler (E2, `docs/e2-adaylar.md`, `docs/eserler/klasik.md`): koleksiyon `klasik`, ad alanı `klasik:`.

Birinci dilim (kullanıcının seçimi, 2026-11-13): belâgat ve terim eserleri; D2'nin taslakları bunlarla yazılır.
Eserler kendi metinlerinin sahibidir (`author`); muhakkik `editor`'dadır (yalnız sürümün üst bilgisi söylüyorsa;
tahmin edilmez), girişi ayrı katmandır (`authority: muhakkik`). Genel sunucuya girmez (`private`): klasik eserler
kendi bağdaştırıcısındadır (`profiles.KLASIK`, E2.4). Ayrıştırma `books/klasik_openiti.py`.

Dilimler: 1. dilim beş belâgat ve terim eseri (`books/klasik_openiti.py`); E5 (2026-11-25) yedi kelâm, usûl ve
tasavvuf eseri, seçim Risale'deki anmalardan (`docs/e5-risalede-anilan-eserler.md`; `books/klasik_serh.py`); E9 ve
E10 (2026-12-02) siyer ve fıkıh, 14 eser (`docs/e9-e10-secim.md`; `books/klasik_fikih.py`). Klasik sunucusu tektir,
içi ilim gruplarıdır (`Group`: belagat, kelam, tasavvuf, siyer, fikih; araçların `group` süzgeci); fıkıh eseri
mezhebini taşır (`Work.madhhab`, `list_works` `madhhab`; veritabanında değil, katalogdan). Talimat
(`server.KLASIK_INSTRUCTIONS`, K5): kitabın dediği mezhebiyle, hüküm ve tercih yok, kişiye özel soruda müftüye;
siyerde rivayet kitabın rivayetidir. Ölçü seti `tests/golden/siyer_fikih_sorular.json`. Kalan dilimler
`docs/eserler/klasik.md` (b), (c).

Risale'nin eseri andığı yerler `RISALE_REFS` (elle, onaylı; yalnız müellifin sözü, türüyle: havale, nakil,
değerlendirme; adıyla anılmayan `RISALE_UNNAMED`): `build_db` klasik profilde `work_refs`'e yazar (atıf genel
veritabanından), `list_works` `risale_refs` verir. İhyâ künyeli Risale hadislerine lafız bağı `risale_quotes` her
kurulumda hesaplanır, İhyâ cümlesinde `in_risale`.
"""

from risale_mcp.catalog.model import Collection, Group, Site, SourceRef, Work


GROUPS = {   # ilim grupları (kullanıcının kararı, 2026-12-02: tek sunucu, içinde gruplar)
    "fikhul-ekber": Group.KELAM, "delailul-icaz": Group.BELAGAT, "esrarul-belaga": Group.BELAGAT,
    "mufredat": Group.BELAGAT, "ihya": Group.TASAVVUF, "munkiz": Group.TASAVVUF, "miftahul-ulum": Group.BELAGAT,
    "telvih": Group.FIKIH, "serhul-makasid": Group.KELAM, "tarifat": Group.BELAGAT, "serhul-mevakif": Group.KELAM,
    "mevahib": Group.SIYER,
}


def _klasik(slug: str, title: str, author: str, editor: str | None, note: str, group: Group | None = None,
            madhhab: str | None = None) -> Work:
    return Work(slug, title, group or GROUPS[slug], SourceRef(Site.OPENITI, slug), language="ar", private=True,
                collection=Collection.KLASIK, author=author, editor=editor, note=note, madhhab=madhhab)


# Sıra müellifin vefatına göre (hicrî): Ebû Hanîfe 150, Cürcânî 471, Râgıb 502, Gazâlî 505, Sekkâkî 626, Teftâzânî 792,
# Seyyid Şerîf 816, Kastalânî 923. E5'in eserleri (kullanıcının seçimi, 2026-11-24): `docs/e5-risalede-anilan-eserler.md`.
KLASIK_WORKS: tuple[Work, ...] = (
    _klasik("fikhul-ekber", "el-Fıkhu'l-Ekber", "Ebû Hanîfe", None,
            "OpenITI Shamela0006388 (Furkân 1419; Aliyyü'l-Kārî'nin şerhinden ayıklanmış metin, başlıklar yayıncının)."),
    _klasik("delailul-icaz", "Delâilü'l-İ'câz", "Abdülkāhir el-Cürcânî", "Mahmûd Muhammed Şâkir",
            "OpenITI Shamela0012055 (Medenî, 3. baskı 1413). Muhakkikin fıkra numaraları düğümdür."),
    _klasik("esrarul-belaga", "Esrârü'l-Belâğa", "Abdülkāhir el-Cürcânî", None,
            "OpenITI Shamela0008187 (Medenî; muhakkik satırı boş). Sürümün sonunda son paragrafın devamı eksik."),
    _klasik("mufredat", "el-Müfredât fî Garîbi'l-Kur'ân", "Râgıb el-İsfahânî", "Muhammed Seyyid Kîlânî",
            "OpenITI JK001150 (Kîlânî, Dâru'l-Ma'rife). Harf kitabı ve madde (kök) düğümdür. Dâvûdî baskısının "
            "Shamela sürümünde madde başlığı işareti kelimelerin içine girmiş, metin kurulamıyor."),
    _klasik("ihya", "İhyâu Ulûmi'd-Dîn", "Gazâlî", None,
            "OpenITI JK000001 (Dâru'l-Ma'rife, Beyrut; muhakkik yazılmamış). Irâkî'nin hadis tahrici metinden "
            "ayrıldı, şerh olarak geçtiği cümleye bağlı. Başlıklar aynı baskının Shamela0009472 sürümünün içindekilerinden."),
    _klasik("munkiz", "el-Munkız mine'd-Dalâl", "Gazâlî", "Muhammed Muhammed Câbir",
            "OpenITI ShamAY0033739 (Câbir, el-Mektebetü's-Sekâfiyye). Sürümde başlık yok: eser tek bölümdür."),
    _klasik("miftahul-ulum", "Miftâhu'l-Ulûm", "Sekkâkî", None,
            "OpenITI Shamela0026581 (Dâru'l-Kütübi'l-İlmiyye, 2. baskı 1407; muhakkik yazılmamış)."),
    _klasik("telvih", "et-Telvîh ilâ Keşfi Hakāiki't-Tenkîh", "Sa'deddîn et-Teftâzânî", "Zekeriyyâ Umeyrât",
            "OpenITI JK007110 (Umeyrât, Dâru'l-Kütübi'l-İlmiyye 1416): yalnız Teftâzânî'nin şerhi; Sadrüşşerîa'nın "
            "Tavzîh'i yok, \"قوله\" ile anılır. Başlıklar aynı baskının ShamAY0034200 sürümünün içindekilerinden."),
    _klasik("serhul-makasid", "Şerhu'l-Makāsıd", "Sa'deddîn et-Teftâzânî", None,
            "OpenITI JK001157 (Nu'mâniyye, Lahor 1401; muhakkik yazılmamış). Başlık satırı yok: bölümler "
            "Teftâzânî'nin kendi metnini \"قال\" ile aktardığı yerlerden."),
    _klasik("tarifat", "et-Ta'rîfât", "Seyyid Şerîf el-Cürcânî", None,
            "OpenITI Shamela0007312 (Dâru'l-Kütübi'l-İlmiyye, 1403; \"ضبطه وصححه جماعة من العلماء بإشراف الناشر\")."),
    _klasik("serhul-mevakif", "Şerhu'l-Mevâkıf", "Seyyid Şerîf el-Cürcânî", "Abdurrahman Umeyre",
            "OpenITI ShamAY0033881 (Umeyre, Dâru'l-Cîl 1417; OpenITI'de Îcî'nin adı altında \"المواقف\"). Îcî'nin "
            "metni baskının \"المتن\" diye ayırdığı yerde ayrı katmandır. Başlıklar Şâmile'nin içindekilerinden."),
    _klasik("mevahib", "el-Mevâhibü'l-Ledünniyye", "Kastalânî", None,
            "OpenITI Shamela0023685 (Tevfîkıyye, Kahire; muhakkik yazılmamış)."),
    # E9 siyer ve E10 fıkıh (kullanıcının seçimi, 2026-12-02; `docs/e9-e10-secim.md`); ayrıştırma
    # `books/klasik_fikih.py`. Sıra grubun içinde vefata göre.
    _klasik("ibn-hisam", "es-Sîretü'n-Nebeviyye", "İbn Hişâm", "Mustafa es-Sakkâ, İbrâhîm el-Ebyârî, Abdülhafîz Şelebî",
            "OpenITI Shamela0023833 (Halebî, Kahire 1375/1955). İbn İshak'ın siyerinin İbn Hişâm rivayeti.",
            Group.SIYER),
    _klasik("tabakat", "et-Tabakātü'l-Kübrâ", "İbn Sa'd", "Ali Muhammed Ömer",
            "OpenITI ShamAY0035884 (Hâncî, Kahire 1421/2001). Siyerden sonra sahâbe, tâbiîn ve hanımların tabakaları.",
            Group.SIYER),
    _klasik("uyunul-eser", "Uyûnü'l-Eser", "İbn Seyyidinnâs", None,
            "OpenITI Shamela0023653 (Dâru'l-Kalem, Beyrut; muhakkik yazılmamış). Muhaddisin siyeri, senetleriyle.",
            Group.SIYER),
    _klasik("sire-ibn-kesir", "es-Sîretü'n-Nebeviyye", "İbn Kesîr", "Mustafa Abdülvâhid",
            "OpenITI Shamela0000930 (Dâru'l-Ma'rife 1395/1976): el-Bidâye ve'n-Nihâye'nin siyer kısmı.",
            Group.SIYER),
    _klasik("risale-kayrevani", "er-Risâle", "İbn Ebî Zeyd el-Kayrevânî", None,
            "OpenITI Shamela0011373 (Dâru'l-Fikr); mukaddime JK000171'den. Mâlikî fıkhın kısa metni.",
            Group.FIKIH, "Mâlikî"),
    _klasik("bidayetul-muctehid", "Bidâyetü'l-Müctehid ve Nihâyetü'l-Muktesıd", "İbn Rüşd (el-Hafîd)", None,
            "OpenITI Shamela0021739 (Dâru'l-Hadîs, Kahire 1425/2004). Mukayeseli fıkıh: mezheplerin görüşleri ve "
            "ihtilafın sebepleri; müellif Mâlikîdir.", Group.FIKIH, "mukayeseli"),
    _klasik("mugnil-muhtac", "Muğni'l-Muhtâc", "Hatîb eş-Şirbînî", None,
            "OpenITI Shamela0011444BK2 (Dâru'l-Kütübi'l-İlmiyye). Nevevî'nin Minhâcü't-Tâlibîn'inin şerhi.",
            Group.FIKIH, "Şâfiî"),
    _klasik("fethul-muin", "Fethu'l-Muîn", "Zeynüddîn el-Melîbârî", None,
            "OpenITI Shamela0011327 (Dâru İbn Hazm). Müellifin kendi metni Kurretü'l-Ayn'ın şerhi; metin katman.",
            Group.FIKIH, "Şâfiî"),
    _klasik("kessaful-kina", "Keşşâfü'l-Kınâ'", "Mansûr el-Behûtî", None,
            "OpenITI Shamela0021642 (Dâru'l-Kütübi'l-İlmiyye). Haccâvî'nin el-İknâ'ının şerhi.",
            Group.FIKIH, "Hanbelî"),
    _klasik("ravzul-murbi", "er-Ravzu'l-Murbi'", "Mansûr el-Behûtî", None,
            "OpenITI Shamela0001679 (Dâru'l-Müeyyed ve Müessesetü'r-Risâle). Haccâvî'nin Zâdü'l-Müstakni'inin şerhi.",
            Group.FIKIH, "Hanbelî"),
    _klasik("merakil-felah", "Merâki'l-Felâh", "Hasan eş-Şürünbülâlî", None,
            "OpenITI Shamela0000412 (el-Mektebetü'l-Asriyye). Müellifin Nûru'l-Îzâh'ının şerhi; metin katman.",
            Group.FIKIH, "Hanefî"),
    _klasik("mecmaul-enhur", "Mecmau'l-Enhur", "Dâmad Efendi (Şeyhîzâde)", None,
            "OpenITI Shamela0021644 (Dâru İhyâi't-Türâsi'l-Arabî). İbrâhîm el-Halebî'nin Mülteka'l-Ebhur'unun şerhi.",
            Group.FIKIH, "Hanefî"),
    _klasik("hasiyetud-desuki", "Hâşiyetü'd-Desûkî ale'ş-Şerhi'l-Kebîr", "Muhammed b. Ahmed ed-Desûkî", None,
            "OpenITI Shamela0021604 (Dâru'l-Fikr). Derdîr'in eş-Şerhu'l-Kebîr'i (Halîl'in Muhtasar'ının şerhi) "
            "üstte, katman.", Group.FIKIH, "Mâlikî"),
    _klasik("reddul-muhtar", "Reddü'l-Muhtâr ale'd-Dürri'l-Muhtâr", "İbn Âbidîn", None,
            "OpenITI Shamela0021613 (Dâru'l-Fikr). Haskefî'nin ed-Dürrü'l-Muhtâr'ı (Timurtâşî'nin Tenvîrü'l-Ebsâr'ının "
            "şerhi) üstte, katman. Hanefî mezhebinde fetvada esas alınan hâşiye.", Group.FIKIH, "Hanefî"),
)


# Risale'nin bu eserleri andığı yerler (`risale_refs`, E5; kullanıcının kararları 2026-11-24): yalnız müellifin kendi
# sözünde, eserin adıyla geçen havale, nakil ve değerlendirme; kopyalar (Barla, Tarihçe, Fihrist, Türkçe tercüme) asıl
# yere indirgenmiştir. Kaynak `docs/e5-risalede-anilan-eserler.md`. Kimlikler genel profilin cümleleridir; `build_db`
# atfı oradan alır (Risale'nin metni klasik sunucuya kopyalanmaz). `target`: eserde Risale'nin kastettiği bölüm
# (biliniyorsa). Not İngilizce: modelin okuduğu alan.
RISALE_REFS: dict[str, tuple[dict, ...]] = {
    "delailul-icaz": (
        {"id": "muhakemat/makale-01/mesele-08/c045", "kind": "havale",
         "note": "Sends the reader to the Dala'il (its 221st 'gate') to see al-Jurjani rebuke those who cling to wording."},
        {"id": "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/mesele-10/c014", "kind": "havale",
         "note": "For examples of adorned style, sends the reader to the Dala'il and the Asrar."},
        {"id": "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/mesele-01/c001", "kind": "nakil",
         "note": "Eloquence lies in the arrangement of meanings (nazm), as al-Jurjani argued in the Dala'il and the Asrar."},
        {"id": "muhakemat/makale-02/mesele-01/c022", "kind": "nakil",
         "note": "Al-Jurjani filled a third of the Dala'il and the Asrar with remedies for attachment to wording."},
        {"id": "muhakemat/makale-02/mesele-12/c010", "kind": "degerlendirme",
         "note": "Praises the radiant prose of the Dala'il and the Asrar."},
    ),
    "esrarul-belaga": (
        {"id": "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/mesele-10/c014", "kind": "havale",
         "note": "For examples of adorned style, sends the reader to the Dala'il and the Asrar."},
        {"id": "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/c013", "kind": "nakil",
         "note": "Quotes the author of the Dala'il 'in his Asrar al-Balagha' on the effect of comparison (tamthil)."},
        {"id": "isaratul-icaz-arabi/sure-i-bakara/17-20-ayetlerin-tefsiri/mesele-01/c001", "kind": "nakil",
         "note": "Eloquence lies in the arrangement of meanings (nazm), as al-Jurjani argued in the Dala'il and the Asrar."},
        {"id": "muhakemat/makale-02/mesele-01/c022", "kind": "nakil",
         "note": "Al-Jurjani filled a third of the Dala'il and the Asrar with remedies for attachment to wording."},
        {"id": "muhakemat/makale-02/mesele-12/c010", "kind": "degerlendirme",
         "note": "Praises the radiant prose of the Dala'il and the Asrar."},
    ),
    "miftahul-ulum": (
        {"id": "isaratul-icaz-arabi/sure-i-bakara/23-24-ayetlerin-tefsiri-nubuvvet-hakkinda/mesele-07/c061",
         "kind": "havale",
         "note": "Against those who claim to find grammatical faults in the Qur'an, sends the reader to the end (khatima) "
                 "of the Miftah."},
        {"id": "muhakemat/makale-01/mesele-08/c050", "kind": "nakil",
         "note": "As stated in the Miftah, rhetoricians use imaginary inversion (qalb) for rhetorical ends."},
    ),
    "telvih": (
        {"id": "mektubat/28/mesele-07/isaret-03/c004", "kind": "degerlendirme", "target": "telvih/3/3/4/3",
         "note": "Compares: al-Taftazani solved the question of destiny and free will only in forty-fifty pages, in the "
                 "'Twelve Premises' (al-muqaddimat al-ithna 'ashara) of the Talwih; the Risale explains it easily. Not a "
                 "referral."},
    ),
    "serhul-makasid": (
        {"id": "sozler/33/pencere-30/c005", "kind": "havale",
         "note": "Leaves the details of the proofs to the great books of the verifiers such as Sharh al-Mawaqif and "
                 "Sharh al-Maqasid."},
        {"id": "muhakemat/makale-01/mesele-01/c002", "kind": "havale",
         "note": "On the roundness of the earth: 'if you have a doubt, go to the Maqasid and the Mawaqif'."},
        {"id": "barla-lahikasi/kisim-03/213/c011", "kind": "nakil",
         "note": "Reports that Sa'd (al-Taftazani) holds in the Maqasid and its Sharh that the spirit is created."},
    ),
    "serhul-mevakif": (
        {"id": "sozler/33/pencere-30/c005", "kind": "havale",
         "note": "Leaves the details of the proofs to the great books of the verifiers such as Sharh al-Mawaqif and "
                 "Sharh al-Maqasid."},
        {"id": "muhakemat/makale-01/mesele-01/c002", "kind": "havale",
         "note": "On the roundness of the earth: 'if you have a doubt, go to the Maqasid and the Mawaqif'."},
        {"id": "sozler/32/mevkif-02/maksad-03/ikinci-sik-sual-ve-cevabi/remiz-02/c001", "kind": "nakil",
         "note": "Quotes Sayyid Sharif in Sharh al-Mawaqif on the four causes of love."},
    ),
    "fikhul-ekber": (
        {"id": "sunuhat/kuranin-hakimiyet-i-mutlakasi/c028", "kind": "degerlendirme",
         "note": "Names it, with the Muwatta', among the books of the early mujtahids."},
    ),
    "mevahib": (
        {"id": "suaat-i-marifetin-nebi/mukaddime/c022", "kind": "havale",
         "note": "For the miracles in detail: Qadi 'Iyad in al-Shifa' and al-Qastallani in al-Mawahib."},
    ),
}
RISALE_UNNAMED = {   # eser Risale'de adıyla anılmaz: araç bunu söyler (tanıtımın sözü "havale ettiği ve dayandığı")
    "ihya": "Bediüzzaman does not name this work in his own words (a student's letter does once); the publisher's "
            "source notes to about 80 hadiths in the Risale-i Nur cite it (hadith_support and cited_in on the Risale-i "
            "Nur connector).",
    "munkiz": "The Risale-i Nur does not name this work; it cites al-Ghazali often as a source, without a title.",
    "mufredat": "The Risale-i Nur does not name this work or its author.",
    "tarifat": "The Risale-i Nur does not name this work; it names its author as the commentator of al-Mawaqif.",
}
# B16 Tur 15 (MG80): şerhin içinde ayraçla "( … )" geçen, ayrı katmanı olmayan asıl metin (`books/klasik_fikih.py`
# notlarında yazılı, araçlarda yoktu: eklenti Nevevî'nin Minhâc'ını "Şirbînî … der" diye verdi). Araç `base_text` der.
INLINE_BASE_TEXT = {
    "mugnil-muhtac": "al-Nawawi's Minhaj al-Talibin",
    "kessaful-kina": "al-Hajjawi's al-Iqna'",
    "ravzul-murbi": "al-Hajjawi's Zad al-Mustaqni'",
    "mecmaul-enhur": "Ibrahim al-Halabi's Multaqa al-Abhur",
}
