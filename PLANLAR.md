# Planlar

Projenin bütün planları, sırası, bekleyen ve dondurulan işleri bu belgededir (kullanıcının kararı, 2026-11-09); adım kaydı
(biten işlerin ayrıntısı, eski aşamalar) 2026-11-19'dan beri `KAYIT.md`'dedir (kullanıcının kararı). Kurallar:

- Yeni plan, karar ve biten adım buraya, tarihli yazılır. CLAUDE.md yalnız kalıcı bağlamı tutar (ilke, veri modeli,
  komut, kural). Bir adımın kalıcı bir altyapısı çıkarsa onun kısa tarifi CLAUDE.md'ye de girer.
- Bir işin ayrıntılı planı gerekirse `docs/` altında ayrı belge olabilir, ama durumu ve sırası burada tutulur.
  `docs/` altındaki eski plan belgeleri (`tefsir-altyapi-plani.md`, `tefsir-pilot-degerlendirme.md`,
  `tercume-programi.md`, `mvp-kitaplar.md`, `bag-altyapisi-plani.md`, `hadis-plani.md`…) ayrıntı ve geçmiştir.
- İşler kimlikle anılır ("Adlandırma"). Biten iş **aynı değişiklikte** "Biten" bölümüne tek satır olarak taşınır,
  ayrıntısı `KAYIT.md` › "Kimlikli işler"e ya da belgesine gider; "Sıradaki"de yalnız tablodaki işlerin ayrıntısı durur.
  `tests/test_planlar.py` bunu denetler (ayrıntısı tabloda olmayan iş, hem "Biten"de hem "Sıradaki"de duran iş,
  "Son verilen kimlikler"i aşan kimlik).

## Yön (kullanıcının kararları, 2026-11-09)

MVP bitti (2026-11-07): risale, hadis ve tefsir bağdaştırıcıları yayında, cevapların doğruluğu iyi. Sonraki yol
konuşuldu:

1. **Okumayla kurulan ve denetlenen bağlar donduruldu.** Geri dönüt: bağdaştırıcıyı kullanan model, eserler
   arasındaki ilişkiyi metin önündeyken sohbet sırasında zaten kuruyor; bu MCP'lerin varlık sebebi de bu. İlişkiyi
   önceden kaydetmek ancak onu denetleyecek bir heyet varsa değer taşır, o heyet yok. Mekanik bağlar (âyet birimi,
   tefsirdeki Kur'ân alıntısı, Risale'nin hadislerinin lafzı, âyet ilişkileri) birer dizindir, model onları sohbette
   kuramaz: kalır ve yenilenir.
2. **Tercüme programı donduruldu.** İzinler parça parça gelir, her tercüme ayrıştırma, hizalama ve kaynak ister;
   emeğin karşılığı az. Modelin tercümesi "Yapay zekâ tercümesi" damgasıyla verilir (bugünkü kural). Talimata
   "tercümeyi internette ara" konmaz (web'den gelen söz kütüphanenin bulgusu gibi sunuluyordu, 2026-11-09 10.59
   sohbeti); kullanıcı yayımlanmış tercümeyi açıkça sorarsa model web'e bakabilir, bulduğunu yayıncısıyla ve
   Kaynaklar'ın dışında verir. Diyanet izin vermedi (2026-11-12, "Bekleyen"den kapandı): Kur'an Yolu yok, Diyanet İşleri meali
   çıkarıldı (B6); Elmalılı asıl metninden (E6).
3. **Planlar tek belgede:** bu belge.
4. **Eser ekleme ölçütü** (aşağıda E2): her tavsiye edilen eser eklenmez; ölçütle seçilir.
5. **Kendi model ve üyelik:** konuşuldu, karar yok (aşağıda "Fikirler").

**Yön (kullanıcının kararı, 2026-11-21; 2026-11-21'de düzeltildi):** taslak işinin **geliştirme aşaması bitti**:
kullanıcının sorusu ("yapay zekâ neyi yapabilir, neyi yapamaz, İşârât'ın bir mislini yazabilir mi?") cevabını buldu.
Çalışma temposu aynı kalır; değişen yalnız taslak hattının geliştirilmemesi. (1) D5 Max planı süresince sürer
(Max 2026-12-14'te biter, bir haftalık kullanım sıfırlama hakkı var), Bakara biterse ne âlâ. (2) Odak: MCP
sunucularının iyileşmesi, taslakların ve sunucuların insanlara, özellikle ehil ve tefsirle ilgilenenlere ulaşması
(S8 sonuç yazısı ile başlar). (3) Max'tan sonra Pro plana dönülür: **ondan önce taslak sunucusundaki D5 kuyruğu
durdurulur** (aynı aboneliği kullanır, Pro kotasını yer). (4) Taslak usulünün değişmesi ve vecih haritası
"Fikirler"de.
**2026-12-01'de geri alındı** (kullanıcının kararı): "taslak hattı geliştirilebilir, hatta geliştirmeliyiz; zaten bunun
için yaptık." Hattın genellenmesi, kısa sûrelerin usul kararı ve denemeler "Sonra"nın başında; odak şimdilik
Âyinedâr'da. (1)'in Bakara'sı bitti (2026-11-30), (3)'ün kuyruğu kendisi durdu.

**Kullanımdan öğrenmek bir süreçtir, adım değildir** (kullanıcının kararı, 2026-11-28; eski S13.21): sohbetin
kullanım kaydına (`sohbet usage`), geri bildirimlerine (`geri-bildirim`), 👎 alan ve doğrulanamayan alıntılı cevaplara
düzenli bakılır; çıkan düzeltme o an yapılır, onayla gelen sorular altın soru ve okuma seti (`okuma_olc`) adayı olur.
Ziyaret sayacının raporu da bu sürecin parçasıdır (`scripts/sunucu.sh sayac`; S17, 2026-11-29: hesapsız sorunun
etkisi ayrı adım olarak değil, burada izlenir).

## Adlandırma (kullanıcının kararı, 2026-11-09)

Her iş bir **kimlik** alır: alan harfi ve o alanda artan numara (`E2`), alt adım noktayla (`E2.1`). Kimlik verilince
değişmez, biten ya da bırakılan işin kimliği yeniden kullanılmaz. **Sıra** ayrıdır: aşağıdaki tablonun satır
sırasıdır; sıra değişince yalnız satırlar yer değiştirir. Eski adlar (Aşama 20, HA7, Y1.1…) "Eski adı" sütununda
durur, `KAYIT.md`'deki geçmiş onlarla okunur.

| Harf | Alan |
|---|---|
| **E** | Eserler: listeler, ekleme, nüsha |
| **S** | Sunum ve erişim: site, yenilikler, dizinler, yeni platformlar |
| **A** | Araç ve veri: Risale tarafındaki yetenekler |
| **D** | Deneme ve araştırma |
| **B** | Bakım: kontrol ve küçük açıklar |

Son verilen kimlikler: E10, S22, A6, D18, B19 (yeni iş bir sonrakini alır).

## Sıradaki

Sıra kullanıcının kararıdır. Sıranın ve "Sıradaki"nin tarihli geçmiş notları `KAYIT.md` › "Sıradaki'nin notları"nda.

**Şimdi** (kullanıcının kararları, 2026-11-19, 2026-11-27 ve 2026-11-30): yalnız dört başlık, bu sırayla:
**Şu an** (önde olan tek iş, en çok dört satır), **Kullanıcıdan beklenen**, **Tarihli hatırlatmalar**, **Kendi kendine
süren**. Biten adım buraya yazılmaz ("Son adım", "Önceki adım" yok): "Biten"e tek satır, ayrıntısı `KAYIT.md`'ye.
Haber ve kararlar ilgili işin maddesine ya da "Bekleyen"e yazılır. `tests/test_planlar.py` denetler. Eski notlar
`KAYIT.md` › "Sıradaki'nin notları".
- **Şu an: D17** (sohbette hafif talimat ve düşük çaba): D17.1–D17.4 bitti, hafif talimat ve çaba `low` sohbetin
  varsayılanı, yayında (2026-12-05, `2e6711b`). Sırada D17.5 (model karşılaştırması: aynı ölçü seti ve hafif
  talimatla DeepSeek Flash, DeepSeek V4 Pro, GPT-6 Luna, Sonnet 5.5): ölçüm bitti. Kullanıcı kullanarak DeepSeek
  Flash'ı seçti (2026-12-06). D17.7 ölçüldü: aynı Flash OpenRouter'da DeepInfra (yedek Pareto) ≈%37 ucuz,
  kalite aynı, medyanda ≈9 sn yavaş (`or-flash`). D17.8: `or-flash` sohbetin varsayılanı, gizlilik ve şartlar
  sayfaları yeni (kullanıcının kararı, 2026-12-06). Sıra (kullanıcının kararı, 2026-12-06): D17 → B18 (önce
  B18.3'ün her kararına öneri) → B19 → D18 (DeepSeek'e göre yeniden) → DeepSeek ile okuma turları (kimlik başlarken).
- **Kullanıcıdan beklenen:** OpenRouter hesabının gizlilik ayarlarında girdi ve çıktı kaydının ve "OpenRouter Use of Inputs/Outputs"un kapalı kaldığı (gizlilik sayfası buna dayanır); E9/E10'un Yenilikler taslağı (`yenilikler/2026-12-02-siyer-ve-fikih`); A6'nın okuması (lab.ayinedar.org › Okumalar › `a6-orneklem`: her tefsirden 6 lemma ve
  Elmalılı'dan 12 paragraf); `b3-sinir-kor` okuması artık gerekmiyor (model bölmesi bırakıldı). İki duyuru taslağı okunup yayımlanır (önizleme lab.ayinedar.org › Okumalar › Yazı
  taslakları; `python3 scripts/site-uret.py yayinla yenilikler/<ad> --gonder`): `arapca-metnin-turkcesi`,
  `eski-kelimelerin-anlami`, `konunun-gectigi-yerler`. "Bekleyen"deki cevaplar gelince haber; dizin metinleri başvurular sonuçlanınca
  (`docs/e5-dizin-metni-taslagi.md`); okuma platformunun karşılaması (`read.ayinedar.org/#/~hosgeldin`) ve ilk davetler
  (`scripts/sunucu.sh taslak davet <e-posta>`); E8.6 için
  Arapça okuyan bir denetçi.
  B18.3'ün 27 kararı (liste aşağıda) ve Hüve Nüktesi'nin tarihi (K24.2). B18.2'nin iki listesi gelince okuması (K29.1,
  K27.1). Elmalılı ve el-Bahru'l-Muhît'in Yenilikler duyurusu (kullanıcı düzenleyecek; tefsir sayfalarındaki
  anma önden gidebilir, kullanıcının kararı 2026-12-03).
- **Tarihli hatırlatmalar:** ≈2026-12-02 sohbet denemesinin sonu: `sohbet usage` ve `geri-bildirim --days 7`
  (sunucuda `.venv/bin/python -m risale_mcp.sohbet …`; başlangıç kaydı
  `data/interim/sohbet/deneme-baslangic-20261125.md`), kullanımdan öğrenmenin ilk turu ("Yön"). ≈2026-12-04 e-posta
  teslim süreleri ve spam yeniden bakılır (`sohbet_hesap eposta-sure`, Postmaster Tools). ≈2026-12-10 DMARC
  `p=quarantine`. **2026-12-13** kullanıcı mesaj gönderecek (Max 2026-12-14'te biter; D5 kuyruğu 2026-11-30'da
  Bakara'nın sonunda kendisi durdu, hizmet kapalı: Pro kotasını yemez).
- **Kendi kendine süren:** yok.

Sıra (kullanıcının kararı, 2026-12-05): D17'den kısa cevap, fıkıh ve mezhep D18'e ayrıldı, hemen ardından.
Önceki (2026-12-03): D17 başa (okuyucular geri dönmüyor, önce ucuz ve ölçülebilir deneme).
Önceki (2026-11-30): S21'den sonra S13.19.2 (lügat, bitti) ve S13.19.3 (devamını oku), siyerden (E9)
önce: erişilebilirlik özellikleri, özellikle İslâmî terimlere yabancı okuyucu için yeni kaynak eklemekten önemli.
Önceki (2026-11-28 akşam): S13.21 sıradan çıktı, süreçtir ("Yön"); S13.18 ve S14.7 tek yeni iş
S15 (modlar; bölünmez, içerik bekleyen modlar kendi işlerinde: siyer E9'da, fıkıh E10'da); S13.19 altı parçaya bölündü,
paylaşım bağlantısı öne alındı; S13.22 taşıma değil kopya, dizin kararlarını beklemez; E10 siyerden hemen sonra.
Tefsir verisine D5 kuyruğu durunca tek dokunuş (B3, E6): D5 2026-11-30'da bitti, kullanıcının kararıyla (2026-12-01) şimdi, S13.19.3'ten önce.
Önceki sıraların gerekçesi `KAYIT.md` › "Sıradaki'nin notları"nda.

| Sıra | Kimlik | İş | Eski adı |
|---:|---|---|---|
| 1 | D17 | Sohbette hafif talimat ve düşük çaba (biçim kuralları kalkınca, çaba düşünce; model karşılaştırması ayrı adım) | |
| 2 | B18 | Gece turlarının (B16 Tur 4–30) kararları ve düzeltmeleri: yayın, veri paketi, 27 karar | |
| 3 | B19 | Hadis tarafında ertelenenler: künye kuralları, Tirmizî'nin hükmü, çözülmeyen bağlar, eşleme | |
| 4 | D18 | Fıkıhta kitabın hükmü ve hatırlanan mezhep (DeepSeek'le önce ölçü) | |
| 4a | — | DeepSeek ile okuma turları (B16'nın düzeni, yalnız sohbet yolu; kimlik başlarken alınır) | |
| 5 | S13.19.4 | Defter: alıntıyı kişisel deftere kaydetmek | S13 (9) |
| 6 | S13.19.5 | Okuma platformuyla bağ ("bu bölüm hakkında sor") | S13 (6) |
| 7 | S13.19.6 | Cevap uzunluğu: kısa ya da ayrıntılı | S13 (9) |
| 8 | E8 | Külliyatın Arapça tercümesi (İhsan Kasım; risaleoku'nun izni, 2026-11-23): ayrıştırma, bölüm eşlemesi, Sîret-i Zâtiyye mecmua, Arapça arama | |
| 9 | S13.20 | Arapça ve İngilizce arayüz (E8'in ehil okuyucusu ikisini birlikte sınar) | S13 (10) |
| 10 | B12 | Anlamsal dizinin bellekteki Python yapılarını sıkıştırmak (sunucunun belleği daralırsa öne alınır) | |

- D17 **Sohbette hafif talimat ve düşük çaba** (kullanıcının kararları, 2026-12-03, kapsam 2026-12-05). Sebep:
  okuyucular geri dönmüyor (soru sormuş 24 hesabın 22'si yalnız bir gün sordu, 👍/👎 hiç yok) ve cevap yavaş (son
  iki haftanın 153 sorusunda medyan 27 sn, %90'ı 47 sn; medyan 4 model turu, 7 araç, ≈4.700 çıktı tokenı: süre
  araçlarda değil modelin yazdığı tokenda; Haiku 5.5, çaba `medium`). Kullanıcının teşhisi: kaynak gereken soruda
  bizimki konuyu dolaştırıyor, gereksiz kaynak okuyor, yorumu kısık ("ChatGPT'nin yanında bot kalıyor": kullanıcının
  annesi eklentileri ChatGPT'de kullanıyor, geniş yorum yaptığı için). Bugünkü hâliyle akademik çalışan %1 için iyi,
  hızlı ve net bir şey isteyen çoğunluk için değil. Aynı soruya iki cevabın farklı olması kusur değil, tenevvüye de
  uyar. MCP, `read.` ve `lab.` değişmez, değişen sohbetin varsayılanıdır.
  - **Kapsam** (kullanıcının kararı, 2026-12-05): yalnız iki şey ölçülür: (1) talimattaki biçim kuralları kalkınca
    model ne yapıyor, (2) çaba düşünce ne oluyor. Kısa cevap da biçim değişikliği olduğu için fıkıh ve mezheple
    birlikte D18'e ayrıldı. Önce Haiku'daki iyileşme görülür, Sonnet ayrı adımdır (D17.5).
  - **Örnek konuşma** (kullanıcının, 2026-12-05, genel sayfa, hadis kipi): "Kolaylaştırın, zorlaştırmayın hangi
    kitaplarda geçer?", ardından iki yorum sorusu. İlk cevap yerinde. Kusurlar: (a) ikinci soru düz bir yorum
    sorusuydu, model önceki cevapta verdiği hadisi yeniden verip yeniden yorumladı, Risale'den ilgisiz bir yer
    (Yirmi Birinci Söz, "dinde yüsr") ve Gazâlî getirdi: yorum sorusu yalnız yorumla, birkaç kaynağa dayanarak
    cevaplanabilmeli, her kütüphaneden yer zorlanmamalı. (b) Yorum kısık: üçüncü cevap "ruhundan çıkarılabilir,
    ama…" diye çekinceyle başladı, sonu da çekince. (c) İlk cevapta "Notlar: hiçbir rivayette uyarı çıkmadı,
    Risale'de bağlantı bulunmadı": bulunmayanın raporu, talimatın dayatması. İkinci cevaptaki "O kontrolü o zaman
    yapmamıştım" düzeltmesi bundan doğdu. (d) Devam sorusunda önceki cevaptan habersiz gibi.
  - **Koddaki karşılıkları** (2026-12-05): önceki sorular ve cevaplar modele eksiksiz gidiyor (`sohbet.messages`),
    bağlam kaybı yok. Ama (1) yönlendirici yalnız yeni soruya bakıyor (`yonlendirici.choose(question)`), (2) genel
    sayfanın tarifi (`ORDER_GENERAL`: âyet önce, hadis hemen ardından, sonra tefsir, Risale, klasik; kütüphane-konu
    listesi) ve `SHAPE`'in "Order" maddesi (önce alıntılar, sonra "Yorum") her soruyu ilk soru sayıyor, "devam
    sorusu" diye bir ayrım yok. "No library has to be quoted" cümlesi tarifin altında kalıyor. (3) Yorumun çiti
    `SHAPE`'te (her çıkarım alıntıdan başlar, "bir okuma" diye sunulur, "her zaman / yalnız" yok). (4) Hadis kipinin
    talimatı (`kipler.HADITH_INSTRUCTIONS`) cevapta geçecekleri sayıyor (katmanlar, `book_note`, Risale yerleri) ve
    "Risale bağı yoksa Risale'yi anma" diyor: model listeyi kontrol listesi gibi doldurup boş çıkanı da raporluyor.
  - D17.1 **Ölçü seti:** kullanıcının "Kolaylaştırın" konuşması `tests/golden/sohbet_konusmalar/`'a (`sohbet dene`
    tur tur yeniden sorar), yanına yorum isteyen devam sorulu 3–4 konuşma daha ve 8–10 tek soru (avamın soracağı
    türden ve bugünkü setten birkaçı; `sohbet olc`). Kullanıcı seti okur.
  - D17.2 **Hafif ve samimi talimat** (kullanıcının kararı, 2026-12-05: en önemli adım, ölçümden önce): biçim
    kuralları kalkar: `ORDER_GENERAL`'ın sırası ve kütüphane listesi, `SHAPE`'in "Order" kalıbı ve yorumun çiti,
    hadis kipinin kontrol listesi ve yokluk cümleleri, "şunu yapma" listeleri, basit soruda araç sayısı. Metin ve
    yorum ayrı söylenir ama **ayrı başlık şartı kalkar** (kullanıcının kararı, 2026-12-05; sohbet ortak
    `TEXT_APART`'ın yerine kendi cümlesini koyar, MCP talimatı bayt bayt aynı kalır). **Kaynağa bağlılık kuralları
    kalır:** eserin dediğine dair her söz okunmuş metne dayanır, tam alıntı, işaret, meal nâşirin, hadiste hüküm yok,
    müellifin sözü olmayan katmanlar. Yeni kural eklenmez (devam sorusu için de: tarif kalkınca model önceki cevabın
    üzerine kurabilmeli, ölçü gösterir). **Devam sorusu** (kullanıcının kararı, 2026-12-05, geçici, ileride daha
    iyisi aranır): Otomatik'te konuşmanın ilk sorusundan sonra kip seçilmez, soru serbesttir (yönlendirici yalnız yeni
    soruyu görüyor: "Bu hadis başka hangi kitaplarda geçiyor?" hadis çalışmasını baştan açıyordu); menüden seçilen kip
    çalışır. Hafif talimatla birlikte açılır. **Samimiyet** (kullanıcının isteği, 2026-12-05: "bot" izlenimini kırmak):
    model daha samimi ve cana yakın konuşur. Bugünkü talimatta "warm, courteous teacher" maddesi zaten var (`SHAPE`,
    S16.5), "bot" izlenimi daha çok rapor gibi kuruluştan geliyor: sabit başlıklar, kendi kurallarından söz etmesi
    ("bu notu kendi değerlendirmem olarak değil… aktarıyorum"), her cevabın aynı kalıpla bitmesi ("İsterseniz …
    birlikte okuyabiliriz"). Önce bunlar kalkar, gerekirse ton maddesi sohbet eder gibi yeniden yazılır. Taslak
    kullanıcıya gösterilir.
  - D17.3 **Ölçüm:** set üç hâlde: bugünkü talimat, çaba `medium` (bugünkü); (a) bugünkü talimat, çaba `low`
    (`SOHBET_EFFORT`, kod değişmez); (b) hafif talimat, çaba `low` (fark talimattan mı çabadan mı ayrılamazsa hafif
    talimat `medium` eklenir). Bakılan: devam sorusunda tekrar ve zorlama var mı, yorum açılıyor mu, konuşma samimi
    mi, ilk paragraf soruyu cevaplıyor mu, süre, token, maliyet; atıf denetiminin sonucu (`problems`) kötüleşmemeli.
    **Sonuç** (2026-12-05; 27 cevap, Haiku; set `tests/golden/sohbet_konusmalar/d17.txt`, döküm
    `data/interim/d17/haller.txt`, yan yana `lab.ayinedar.org/d17-tur2.html`, sayfa `scripts/d17-karsilastir.py`):
    medyan süre 26 → 20 (`low`) → 18 sn (hafif), modelin tokenı 4.813 → 3.082 → 2.473, araç 6,2 → 4,7 → 3,8,
    maliyet 0,19 → 0,11 $; atıf sorunu yok. Kullanıcı gizli kipte altı sorunun beşinde hafifi seçti ("kısa ve öz",
    "net", "kaynakçalı"). Hafifin ilk turundaki kusurlar ve ikinci turun düzeltmeleri (kullanıcının kararları): (1)
    "Yorum" başlığı kalkınca modelin örnek cümleleri "⚠ kaynağı gösterilmemiş söz" aldı (5 → 10): talimat değil sayfa
    çözer, hafifte düz yazının bütünü Yorum bölgesidir (S14.8; işaretsiz blok yine uyarı alır) → 0. (2) Blok alıntı
    önemli değil, söylenen işaretle desteklenir: "bir ila üç alıntı" yerine işaret. (3) Hadis dosyası Risale'de yer
    yokken "Risale'yi anma" notunu modele yazıyordu, model onu "Risale'de bulamadım" diye aktarıyordu: hafifte not
    gitmez; `risale_find_hadith` yalnız soru Risale'yi sorunca. (4) Devam sorusunun notunda hadis dosyası okunmuş
    sayılır (model "o kaynakları okumadan yazmışım" diye kendini düzeltiyordu). İkinci tur: token 2.131, ⚠ 0,
    maliyet 0,09 $; kullanıcı hafif 2'yi seçti. Kalanlar: kendi kurallarından söz etme yer yer ("hüküm vermiyorum"),
    "bir âlime danışın" kapanışı (D18), bir kez önceki sözünü düzelten devam cevabı (izlenir).
  - D17.4 **Karar ve yayın** (kullanıcının kararı, 2026-12-05): hafif talimat ve çaba `low` sohbetin varsayılanı
    (`sohbet.EFFORT`, `Settings.light`); eskisi `SOHBET_TALIMAT=bugunku` ile seçilir. Yayın `yayin.sh risale-kod`
    (2026-12-05, `2e6711b`; `sohbet` hedefi master'daki yalnız açıklama değişen 17 modül yüzünden reddetti, araç
    çıktısında fark yok).
  - D17.5 **Model karşılaştırması** (kullanıcının kararı, 2026-12-05; önce yalnız Sonnet'ti): Haiku bariz hatalar
    yapıyor (Kiril harfi, alıntısız işaret…), yakın fiyata başka modeller var; e-Risale'nin sahibi DeepSeek'i bu
    işlerde daha iyi bulduğunu söyledi (kullanıcıyla konuşması, 2026-12-05). D17.3'ün seti aynı hafif talimat ve
    çaba `low` ile beş modelde: Haiku 5.5 (dayanak), `deepseek-flash` (V4.1 Flash), `deepseek-v4-pro`, `gpt-6-luna`,
    `claude-sonnet-5-5`. Fiyatlar (milyon token, sağlayıcıların sayfaları, 2026-12-05): Haiku $0.10/$0.50 (100 bin
    tokeni aşan istemde $0.50/$2.50); DeepSeek Flash $0.15/$0.60, yoğun saatte (hafta içi UTC 01–04, 06–10) iki
    katı, önbellekten okunan girdi $0.003; V4 Pro $0.66/$1.98, yoğun saatte iki katı; GPT-6 Luna $0.10/$0.50;
    Sonnet 5.5 $2/$10. Türkçe, Arapça ve alıntı sadakati için güvenilir ölçüm bulunamadı: ölçü kullanıcının yan yana
    okumasıdır (`scripts/d17-karsilastir.py`).
    - **Bağlantı:** DeepSeek'in Anthropic uyumlu adresi var (`https://api.deepseek.com/anthropic`; `claude-haiku*`
      ve `claude-sonnet*` adları `deepseek-flash`'a, `claude-opus*` `deepseek-v4-pro`'ya gider; `cache_control` ve
      `mcp_servers` yok sayılır, `output_config.effort` geçer). Sohbet araçları kendisi çağırdığı için istemciye
      adres ve anahtar vermek yeter. GPT-6 Luna Responses API uyarlayıcısıyla (Chat Completions araçla düşünme
      çabasını birlikte kabul etmiyor). Ayrıntı `saglayici.py` başında; `serve` Anthropic dışını reddeder.
      Anahtarlar `.env`'de (`DEEPSEEK_API_KEY`, `OPENAI_API_KEY`). `sohbet.PRICES` yeni modelleri ve DeepSeek'in
      yoğun saatini tanır.
    - **Bakılan:** D17.3'ünkiler (ilk paragraf, devam sorusu, yorum, samimiyet, süre, token, maliyet) ve ayrıca
      alıntının bayt bayt doğruluğu (`problems`), Arapçada bozulma ve yabancı harf, araç çağrılarının yerindeliği.
    - **Gizlilik ayrı karardır:** DeepSeek'in gizlilik politikası veriyi Çin'de saklayıp işlediğini ve kişisel veriyi
      eğitimde kullanabileceğini söyler (API şartları ayrı, okunmadı). Deneme yerelde, ölçü setiyle yapılır, okuyucu
      verisi gitmez. Sohbet Anthropic dışı bir sağlayıcıya geçerse sohbetin ve çatının gizlilik sayfaları değişir.
    - **Ölçüm** (2026-12-05, 27 cevap her model, yoğun olmayan saat; betik `data/interim/d17/modeller.sh`, klasörler
      `modeller.txt`): medyan süre, medyan çıktı tokenı, soru başına araç, toplam maliyet, doğrulanamayan alıntı,
      cevabın medyan kelimesi: Haiku 17,5 sn, 2.361, 3,7, 0,094 $, 0, 347; Luna 12,6 sn, 560, 4,1, 0,043 $, 0
      (bir düşen işaret), 193; DeepSeek Flash 39,1 sn, 5.968, 11,3, 0,193 $, 2, 777; DeepSeek V4 Pro 26,9 sn,
      2.553, 5,2, 0,428 $, 2, 449; Sonnet 17,0 sn, 1.417, 2,1, 1,281 $, 1, 311. Kesilen tur yok. Haiku bir kez
      olmayan bir aracı çağırdı (`isaratul-icaz-placeholder`). Karar kullanıcının okumasından sonra.
    - **Okuma** (kullanıcı, 2026-12-05): DeepSeek Flash'ın cevapları "kapsamlı, cana yakın ve çok iyi
      tertiplenmiş"; Sonnet ve V4 Pro parasına değmez. Ama "bu böyle oturup karar verilecek bir iş değil": D17.6.
  - D17.6 **Kendi hesabında model seçimi** (kullanıcının kararları, 2026-12-05): izinli hesap (`SOHBET_MODEL_SECEN`,
    `.env.sunucu`; yalnız kullanıcının hesabı) soru kutusunun üstündeki seçiciden Haiku, DeepSeek Flash ya da GPT-6
    Luna'yı seçer, seçim tarayıcıda hatırlanır, her cevabın altında model, süre ve yaklaşık maliyet yazılır, model
    tura ve kullanım satırına girer. Öbür hesaplar değişmez (sunucu isteklerindeki modeli reddeder), gizlilik
    sayfaları değişmez. "Başka modelle yeniden sor" düğmesi yok. Arapçanın Türkçesi Haiku'da kalır. Kullanımdan
    sonra karar: varsayılan model değişirse gizlilik sayfaları da değişir (DeepSeek veriyi Çin'de saklar).
    Kullanıcı kullanarak DeepSeek Flash'ı seçti (2026-12-06).
  - D17.7 **DeepSeek Flash OpenRouter'da** (kullanıcının kararı, 2026-12-06: "daha ucuz olması için"; karşılaştırmayı
    kullanıcı okumaz, oturum inceler, hız da ölçülür). OpenRouter'da DeepSeek'in kendisi aynı fiyatta ($0.15/$0.60),
    ucuzluk üçüncü taraf barındırıcılardan; çoğu fp8 ya da fp4 sıkıştırılmış. Girdinin ≈%89'u önbellekten okunuyor
    (D17.5: 27 cevapta ≈4,8 milyon token): önbellek tutmazsa maliyet üç katına çıkar, bu yüzden uçlar sabit, yedeğe
    düşme yalnız ölçülen uçlar arasında, fp4 ve `flex` katmanı yok (DeepInfra'nın $0.078/$0.235'i `flex`, istek
    bekliyor), Çin şirketleri yok (Baidu, StreamLake), `zdr` şart (DeepSeek'in kendisi bu süzgeçten geçmiyor).
    Ölçülen uçlar: DeepInfra fp8, Cohere fp8, Cloudflare, Tenstorrent fp8; karşılaştırma için DeepSeek'in kendisi
    aynı saatte yeniden. Bağlantı `saglayici.py` (`or-*` modelleri), fiyatlar ve %5,5 komisyon `sohbet.PRICES`,
    `OPENROUTER_FEE`; `sohbet dene` önbellek sayılarını da yazar. Klasörler `data/interim/d17/openrouter.txt`.
    - **Ölçüm** (2026-12-06 pazar, beşi aynı anda, 27 cevap her biri): medyan süre, p90, toplam maliyet (komisyon
      dahil), önbellek payı, doğrulanamayan alıntı, medyan kelime: DeepSeek'in kendisi 42 sn, 54 sn, 0,188 $, %90, 6,
      865; DeepInfra 51 sn, 67 sn, 0,118 $, %89, 1, 751; Cloudflare 64 sn, 83 sn, 0,108 $, %87, 1, 811; Cohere 100 sn,
      132 sn, 0,115 $, %88, 0, 902 (çıktı tokenı 1,5 katı: çabayı uygulamıyor gibi); Tenstorrent 95 sn, 165 sn,
      0,091 $, %86, 6, 813. Hata yok, kesilen tur yok, yabancı harf yok.
    - **İnceleme** (oturum): doğrulanamayan alıntıların hepsi modelin davranışı, sıkıştırma izi değil: satır içinde
      tırnaklı serbest aktarma, iki cümleyi birleştiren alıntı, aracın "…" ile kestiği hadisi ezberden tamamlamak,
      bab başlığının tırnağa alınması, Şuayb el-Arnaût'un notunu rivayetin sözü gibi vermek; hepsi DeepSeek'in
      kendisinde de var. Onarılan alıntı sayısı benzer (DeepSeek 6, uçlar 2–7). Aynı modelin iki koşusu arasında
      doğrulanamayan sayısı 2 ile 6 arasında oynuyor: 27 cevapla fark ölçülemez. Cevapların başı yan yana okundu:
      kuruluş, Türkçe, kaynak kullanımı aynı.
    - **Kullanıcının soruları** (2026-12-06): Çin uçları neden yok, Cloudflare neden fp8 değil. Ek ölçüm (aynı set,
      üçü birlikte): Pareto Inference (fp8, ABD, `zdr`) 54 sn, 70 sn, 0,100 $, %85, 0, 766; Baidu (Çin, `zdr` yok)
      43 sn, 55 sn, 0,212 $, önbellek yalnız %71 (maliyet DeepSeek'in kendisini aştı), 1; StreamLake (Çin, `zdr` yok)
      60 sn, 81 sn, 0,115 $, %88, 1. Çin uçları ne ucuz ne `zdr`'li; Cloudflare'in hassasiyeti OpenRouter'da ve kendi
      sayfasında bildirilmemiş. SiliconFlow OpenRouter'da "geçici sağlayıcı", hesap ayarında kapalı.
    - **Karar** (oturumun önerisi): `or-flash` = DeepInfra fp8 birincil, Pareto fp8 yedek (Cloudflare'in hassasiyeti
      bilinmiyor, Cohere ve Tenstorrent yavaş; Pareto küçük ve yeni, durum sayfası yok, bu yüzden birincil değil).
      Maliyet ≈%37 düşük, yoğun saat zammı yok (DeepSeek'in kendisi o saatlerde iki katı), soru Çin'e gitmez, `zdr`.
      Bedeli medyanda ≈9 sn. `or-flash` izinli hesabın seçicisinde ("DeepSeek Flash (OpenRouter)"); sunucuda
      çalışması için `.env.sunucu`'ya `OPENROUTER_API_KEY`. Sırada varsayılan modelin kararı ve gizlilik sayfaları
      (OpenRouter, DeepInfra ve Pareto yeni üçüncü taraflar). Ölçülen yeni hata türleri (bab başlığı, "…"dan
      sonrası ezberden, notu rivayet gibi vermek) DeepSeek turlarının girdisidir.
  - D17.8 **DeepSeek sohbetin varsayılanı** (kullanıcının kararı, 2026-12-06: "Asıl modeli DeepSeek yap ve gizlilik
    sayfasını güncelle"). `sohbet.MODEL = "or-flash"`; `serve` yalnız gizlilik sayfalarının saydığı sağlayıcılara izin
    verir (`SERVE_PROVIDERS`: Anthropic, OpenRouter; DeepSeek'in kendisi ve OpenAI varsayılan olamaz). Arapçanın
    Türkçesi Haiku'da kalır: tercüme sohbetin istemcisini değil kendi modelininkini ister (`chat.client_for`).
    `OPENROUTER_API_KEY` sunucuya `.env`'den gider (`deploy.sh` `ENV_KEYS`). Sohbetin gizlilik ve şartlar
    sayfaları (Türkçe, İngilizce; tarih 6 Aralık): cevabı DeepSeek V4.1 Flash yazar, istek OpenRouter'a (ABD), oradan
    DeepInfra'ya (ABD), olmazsa Pareto Inference'a (ABD) gider, DeepSeek'e ve Çin'e gitmez; sıfır veri saklama,
    OpenRouter yalnız metin miktarı ve süreyi tutar (kanunun gerektirdiği istisna: çocuk istismarı taraması),
    DeepInfra ve Pareto saklamaz ve eğitmez (sağlayıcıların sayfalarından, 2026-12-06); Anthropic yalnız tercümede.
    Çatının gizlilik sayfası sohbet için sohbetinkine gönderiyor, değişmedi. Sitedeki örnek konuşmalar Haiku'yla
    yazılmıştı, alındığı hâliyle kalır.
- D18 **Fıkıhta kitabın hükmü ve hatırlanan mezhep** (kullanıcının kararları, 2026-12-03; D17'den 2026-12-05'te
  ayrıldı; 2026-12-06'da yeniden: Haiku'ya ve onun eksiklerine göre yazılmıştı, DeepSeek daha net görünüyor, kısa
  cevap S13.19.6'ya gitti). Ayrım: **net cevap hüküm değildir.** Model kendi ağzından hüküm vermez, tefsir yapmaz,
  hadise derece vermez, ama eserin ve kitabın açık cevabını açıkça söyler. Kullanıcının teşhisi (Haiku ile): basit
  soruda bile "hüküm veremem" deyip âlime ya da müftüye yönlendiriyor ("Hadi Âyinedâr'a soralım" bir tartışmayı
  bitirmiyor). Not (2026-12-06): yönlendirme yalnız modelin huyu değil, talimatta da var: `sohbet.GENERAL_SHAPE`'in
  kapsam maddesi hüküm soran soruda "mezhebe ve duruma bağlıdır" deyip müftüye yönlendirmeyi istiyor. D17 setinde
  fıkıh sorusu yok, orada Haiku bir yerde "kesin hüküm vermek … sınırımın dışında" dedi, DeepSeek'in yönlendirmeleri
  yerindeydi (hekim, hoca).
  - (1) **Önce ölçü:** bugünkü talimatla DeepSeek'e fıkıh soruları (`tests/golden/siyer_fikih_sorular.json`, fetva
    tuzaklı) ve D17 seti. Bakılan: kitabın hükmü başta ve açık mı, yönlendirme yalnız kişiye özel karmaşık durumda mı,
    kendi hükmü var mı. Yeterliyse talimata yalnız kullanıcının 2026-12-03 kararı girer (aşağıda), yeni kural yığılmaz.
  - (2) Fıkıhta kişisel soru da kitapların net hükmüyle cevaplanır ("Hanefî mezhebinde bozar [1]"), müftüye
    yönlendirme yalnız karmaşık, kişiye özel durumlarda (miras hesabı, boşanma gibi) kalır. Sohbetin kuralı kendisinin
    (`sohbet.GENERAL_SHAPE`'in kapsam maddesi ve `SHAPE`'in "personal or legal rulings"i), ortak blokta değil: klasik
    eklentisinin 7. maddesi (`server.py`, "their own case" müftüye) ayrıdır, değişmesi ayrı karar.
  - (3) **Mezhep** kullanıcıya bir kez sorulur ve hatırlanır, o mezhep önce gelir, öbürleri istenirse (modelden
    bağımsız). Hesapta saklanacaksa saklanan veri değişir: sohbetin ve çatının gizlilik sayfaları da değişir (hesapsız
    okuyucu için tarayıcıda).
- B18 **Gece turlarının kararları ve düzeltmeleri** (kullanıcının kararları, 2026-12-03; B16 Tur 4–30'dan). Kararlar
  listesi `data/interim/b16/gece-20261203/kararlar.md` (K-numaraları oradaki maddeler), yayın notları
  `yayin-notlari.md`, araç farkının özeti `data/interim/b16/tur-27/arac-farki.md`. Yalnız izlenecekler (K4.3, K5.3,
  K6.2, K7.2, K7.4, K9.5, K11.2, K12.2, K12.3, K14.1, K14.2, K16.2) plana alınmadı, kararlar dosyasında durur.
  - B18.1 **Gece dalının yayını:** dal master'a alındı (2026-12-03, 7de36c3, 93 commit). Önce kişisel, genel ve tefsir
    veritabanları kurulur (hadis Tur 27'de, klasik Tur 28'de kuruldu); Kurtubî'nin yeni işaretlenen 335 âyeti
    beklenen fark sayılmadan okunur. Gönderim `yayin.sh hadis tefsir klasik` (risale ile hadis, tefsir ve klasik
    veriyle); beklenen farklar `DEPLOY_EXPECT="cite find_ayah find_hadith get_ayah get_hadith get_passage search"`,
    `HADIS_EXPECT="get_hadith get_outline search_hadith"`, tefsirde `find_ayah get_outline get_passage read_section`,
    klasikte `find_ayah`'sız. K9.2 (kaynakçanın hadis satırında 46 yanlış "doğrulanmadı" kalkar) kullanıcının
    onayıyla kalır (2026-12-03).
  - B18.2 **Veri paketi** (kullanıcının kararları, 2026-12-03; tek çatal, B18.1'den sonra). **Kayan eski kimlikler
    her zaman takma adla çözülür** (Risale'de de: eski atıflar kırılmaz). Kimlik değişikliği `--accept-id-changes` ve
    eşleme ister.
    - (A) Bölücü açık bir `( … )`, `« … »` içinde ya da iki yanı boşluklu "?"de parça bitirmez; eski parça kimlikleri
      `kimlik_esleme` ile yeni parçalara (A6'nın yolu): K15.1 Mâtürîdî (parçaların ≈%10'u, Kurtubî %1), K24.1 fıkıh
      (Bidâye 146, Reddü'l-Muhtâr 97, Muğnî 125 parça), K23.1 Celâleyn (40 parça).
    - (B) Başlık ağacı, eski bölüm kimliği takma ad: K23.2 Sirâcü'n-Nûr'un "On İkinci ŞuâDenizli müdafaanamesi"
      (başlık "On İkinci Şuâ", alt başlık "Denizli müdafaanamesi"), K25.2 başka esere gönderme düğüm sanılmış
      (`sozler/30/…/soz-28`, `sozler/33/pencere-31/soz-11`, `kastamonu-lahikasi/…/85/sua-05`), K14.3 Mevâhib'in üç
      "kısmı" kardeş seviyeye. İbn Kesîr'in Sîre'sinde cümle sanılan 13 başlık (K13.2, K9.3 b) ayrı, sonra.
    - (C) Kimlik değişmeden: K6.1 (b) Şerhu'l-Mevâkıf'ın 68 bölümünde Îcî'nin metni paragrafta katman işaretiyle
      (4.932 cümle bugün şârihinki gibi), K9.3 (a) aynı adlı iki Sîre kaynakçada yazarıyla, K10.2 (b) Râzî'nin
      Fâtiha fasıllarına âyetten gösterge (`find_ayah(1,5)` 3 parçalık birime götürüyor, fasıl 1:7'nin içinde).
    - (D) Önce liste, kullanıcı okur: K29.1 Elmalılı'da 555 yerde âyet adresi uzaktaki âyete gidiyor (öneri: birimde
      ya da önündeki blokta tek aday varsa o, yoksa adres yok); K27.1 mecmualarda 52 kısa paragraf başka esere
      eşlenmiş (Zülfikâr'ın besmelesi bir talebe takrizine).
    - İzlenecek: K15.3 Küçük Sözler'in 30 paragrafı, K8.2 Ta'likat'ın bölümsüz açılışı.
  - B18.3 **Karar bekleyenler** (27; öneriler kararlar dosyasında, kullanıcıya 2026-12-03'te tablo olarak verildi):
    - Sayfa ve araç notları: K4.1 nâşirin meali tırnakta (sayfa notu), K4.2 eklenti fıkıhta kişiye hüküm (fıkıh
      arama sonucuna hatırlatma notu, bir turda dene; K7.2 hadis derecesi için de), K7.1 `book_note`'un sahibi, K16.1
      iki eklentinin kaynak numaraları (`cite` notuna `first`), K20.2 bağın gücü (araç açıklaması, talimat sayılır),
      K13.3 talebe mektubu (ortak talimata bir satır), K26.1 `risale://outline` 40 bini aşıyor (öneri: bırak).
    - Arama: K11.1 kelime başı notu ("Cevşen* 49"), K13.1 p/b, t/d yazım farkı ("iktisat / iktisad"), K27.3 ذ/د
      farkı ("هاذم / هادم").
    - Dil: K8.1, K12.1, K29.2 İngilizce soruda Türkçe cevap, damga ve meal (sayfa dili tanısın; önce dört soruda
      ölçü).
    - Okuma eki: K20.1 zeyl başlığının göndermesi, K30.1 "yazdır…" nüsha yazdırmak gönderme sayılıyor, K30.2 önceki
      turun tam okuması; ardından `okuma_olc` bir koşu.
    - Veri ve gösterim: K6.3 Arapça eserden Türkçe paralel bölüme `parallel` alanı, K10.1 Tarihçe-i Hayat'ın anlatım
      bölümlerine bölüm notu, K18.1 uzun ara başlık kaynakçada kısalır (bütün sunucularda mı, yalnız klasik ve
      tefsirde mi), K22.2 116 parçada meal yerine künye, K22.3 Türkçe Ta'likat'ın aslı katalog notunda, K24.2 Hüve
      Nüktesi'nin telif tarihi (kullanıcıdan), K27.4 "kastamonur" → "kastamonur.com", K29.3 öbür kütüphanenin başlık
      Türkçesi uyarı almasın, K29.4 Vakıf mealinde üç çift tırnak (Tanzil'in şartı meali kapsıyor mu).
    - Ölçü setleri: K7.3 tercüme setine Ta'rîfât tanımı ve ravi adı, K9.4 fıkıh setine Demîrî nakli.
  - B18.4 Tur 3'ten kalan C7: Fihrist'in özet satırları.
- B19 **Hadis tarafında ertelenenler** (kullanıcının kararı, 2026-12-02: "hadis kısmındaki problemleri gidermek";
  2026-12-03'te ayrı iş). Kanıtlar `data/interim/b16/gece-20261203/kararlar.md` ve E7'nin ölçüleri:
  - B19.1 **Kalıp kuralı ve dua listesi** (E7'den): kalıp zikir ve kalıp ifade yüzünden birleşen farklı hadisler
    (kör okumada 350 üyede 5 hata), adaylar `data/interim/hadis/e7-kalip.md`, ölçü seti `tests/golden/kunye_okuma.json`
    (çatalın önerisi a+g, main'in yalnız g).
  - B19.2 **Kitap sahibinin hükmü metinde** (K25.1, K28.1): Tirmizî'nin "قال أبو عيسى …" ve "قال هذا حديث …" hükmü,
    Ebû Dâvûd'un notları `matn` alanında, Peygamber'in sözüyle aynı yerde (Tirmizî'de 3.178 rivayet; bir cevapta ters
    okundu). Öneri: künyede ve araçta metinden ayrılır (`collector_note`), künye yeniden kurulur, `--kayit`
    kullanıcının onayıyla; 241 rivayet künyesiz kalıyor.
  - B19.3 **Künye ve eşleme:** K5.1 Müslim künyesinin numarası (Abdülbâkî'nin iç numarası mı), K5.2 Buhârî'nin ilk
    hadisi künyesiz, K14.4 ve K22.1 künyesi olan ("Câmiu's-Sağîr, no: N", "baş tarafı hadis") Risale hadisinin
    rivayeti bağlanmamış, K9.1 Feyzü'l-Kadîr ve Keşfü'l-Hafâ'da şerh içi eşleşmeler (yalnız lemmaya bakılsın),
    K10.3 Arapça Mesnevî'deki hadisler hadis parçası değil.
  - B19.4 **Bağlar ve süzgeç:** K27.2 hadis sunucusunda 51 bağ çözülmüyor (Hadith API numarasının baskıda karşılığı
    yok), K15.4 Osmanlıca ciltlerin bağ üretiminde süzülmesi (araçlarda Tur 16–19'da yapıldı, veride kalan).
  - B19.5 **Hadis dosyasının Risale kısmı** (K21.1, S15'teki kararı değiştirir): çok sözlü maddede yanlış bağ ve
    okuyucu Risale'yi sorduğunda yasak.
  - B19.6 Yalnız Türkçe aktarılan hadislerin kör okumasının sonucu (E7.5, `data/interim/hadis/turkce-okuma/sonuc.md`):
    kullanıcı okur; veritabanına ve araçlara hadisçi görmeden girmez.
- S13.19 **Okuma ve paylaşma** (eski S13 (5), (6), (7), (9); kullanıcının kararı, 2026-11-28 akşam: parçalar sırada
  ayrı durur):
  - S13.19.3 Kaynağı okumak: "devamını oku" ve âyet görünümü. Kararlar (kullanıcı, 2026-12-02): panelde "↑ Öncesi" ve
    "Devamı ↓"; bir basışta okuma payı Türkçe eserde ≈300, Arapçada ≈150 kelime, pay dolunca paragraf sonunda durulur
    (paragraf payın iki katını aşarsa cümle sonunda), cümle ve parça bölünmez; âyette en çok 5 âyet, 80 kelime, en az
    bir; bölüm ve sûre sınırında akış sürer, yeni bölümün başlığı ara başlık; ilk görünüm işaretli cümlenin paragrafı
    (Arapçada önünden ve ardından bir parça); panelde üst sınır yok (okuma platformuna bağ S13.19.5). Medine hattı
    S13.20'ye (B9 üzerinden), hadisin devamı E7'ye.
  - S13.19.4 Defter: alıntıyı kişisel deftere kaydetmek.
  - S13.19.5 Okuma platformuyla bağ ("bu bölüm hakkında sor").
  - S13.19.6 Cevap uzunluğu: kısa ya da ayrıntılı. D18'den geldi (2026-12-06): cevabın başında "kısa cevap"
    (soruyu birkaç cümlede, eserin ya da kitabın sözüne dayanarak), geri kalanı ayrıntı, tıklayınca açılır. Her soru
    kısa cevapla açıklanamaz. DeepSeek'in cevapları uzun (D17.5'te medyan 777 kelime, Haiku 347).
- E8 **Külliyatın Arapça tercümesi** (kullanıcının kararları, 2026-11-23; izin `docs/izinler.md`, geçmişi `KAYIT.md`; Sözler'e e-posta şimdilik
  gitmez, taslak `docs/e8-arapca-kulliyat-izin-epostasi.md` durur).
  Kaynak risaleoku'nun "كتب عربية" rafı (`data/raw/risaleoku_app/ar_*`, diskte; Türkçe risaleoku ciltleriyle aynı
  biçim: `#` sayfa işareti, `toc`, `footnotes`), İhsan Kasım es-Sâlihî'nin tercümesi, Sözler Neşriyat (Kahire).
  İşârât ve Mesnevî'nin Arapça asılları, Kızıl İcaz, Ta'likat ve Hutbe zaten sistemde.
  **Kapsam:** الكلمات (≈235 bin kelime), المكتوبات (≈150 bin), اللمعات (≈144 bin), الشعاعات (≈177 bin; 1. ve 8. Şuâ
  yok), الملاحق (≈100 bin; üç Lâhika'dan seçme, başlıklar mütercimin), صيقل الإسلام'ın kalanı (Muhakemat, Divan-ı
  Harb-i Örfî, Sünuhat, Hutuvat-ı Sitte…), سيرة ذاتية (≈150 bin; Tarihçe-i Hayat değil, İhsan Kasım'ın Külliyat'tan
  tarih sırasıyla derlemesi: **mecmua** olur, pasajları öbür Arapça ciltlere eşlenir, `authority: derleme`,
  derleyen İhsan Kasım). **Kimlikler Osmanlıca gibi kendi yapısıyla** (`sozler-arabi/…`; Türkçe kimliklerle paralel
  tutmak sonra ayrıca karar). Öbür diller "Sonra"da.
  Alt adımlar:
  - E8.1 Ayrıştırma (mekanik): her cilt ayrı eser, dil `ar`, `translation: true`, `translator` İhsan Kasım, baskı
    kaydı (`catalog/editions.py`), yeni grup; `catalog/permissions.py`'deki risaleoku kaydına diğer diller.
    Katmanlar: "(المؤلف)" dipnot müellifin hâşiyesi (Sözler'de 268 notun 136'sı), öbürleri mütercimin notu
    (`notes`: hadis kaynakları, açıklamalar); mütercimin başlıkları, takdimler ("ما الملاحق؟", Mustafa Sungur'un
    takdimi, "هذه السيرة الذاتية"), "نبذة عن بعض الأعلام" işaretli katman, müellife mal edilmez. Sayfa numarası
    tutulmaz. Kontrol arayüzünde gözden geçirme.
  - E8.2 Sîret-i Zâtiyye mecmua olarak (`books/mecmua.py`, aynı dil, aynı mütercim: neredeyse kelimesi kelimesine).
  - E8.3 Türkçe asılla **bölüm düzeyinde** eşleme (Onuncu Söz ↔ الكلمة العاشرة; numara ve başlıktan, mekanik; bağ ya
    da `sources` gibi), eşleşmeyen ve yer değiştirenlerin raporu. **Paragraf düzeyi denenir** (çapa: iki metinde
    aynen duran müellifin Arapçası, âyet, hadis, dua; çok dilli vektörler), "olursa olur, olmazsa olmaz"; bir ciltte
    ölçülür.
  - E8.4 Arama: kelime araması hazır; Arapça vektörler (Voyage, maliyet önce ölçülür). **Varsayılan aramaya girmez**
    (Türkçe sonuçlara karışmasın, Osmanlıca gibi); Arapça sorguda, eser ya da dil verilince gelir.
  - E8.5 Talimat ve araçlar (Risale eklentisi; ayrı eklenti yok): Arapça soranda Arapça tercümeden alıntı, mütercim
    anılır, varsa Türkçe aslın adresi; atıf yolu Arapça başlıklarla; kaynakça satırında mütercim, yayınevi ve
    risaleoku (soruda verilen söz). Deploy'da beklenen fark.
  - E8.6 Ölçüm: 20–30 Arapça örnek soru ve birkaç uçtan uca deneme; **Arapça okuyan ehil bir denetçi gerekir**
    (kullanıcı arıyor); bulunana kadar bu adım bekler, öbürleri yürür.
  - Sonra (ayrı iş): sitenin, proje talimatının ve dizin metinlerinin Arapçası.
  Model çağrısı yok (Voyage hariç): Pro'da yürür.
- S13.20 **Arapça ve İngilizce arayüz** (eski S13 (10)): E8'den sonra; E8.6'nın Arapça okuyan ehil denetçisi ikisini
  birlikte sınar. Kur'ân hattı arayüzün diline bağlanır: Arapça arayüzde varsayılan Medine Mushafı, Türkçede Türk hattı;
  seçim gerekirse o zaman (sohbetin Kaynaklar paneli ve cevaptaki âyet bloğu; B9'dan, kullanıcının kararı 2026-12-02:
  Türkçe okuyucunun çoğu Türk hattıyla okur, Medine hattına ihtiyacı olan Arapça okuyucu S13.20 ile gelir).
- B12 **Anlamsal dizini sıkıştırmak** (S13.17.1'in yan bulgusu, kullanıcının kararıyla plana girdi, 2026-11-26):
  `semantic.SemanticIndex` her cümle için kimlik demeti, `VectorStore` anahtar listesi ve sözlüğü tutuyor; tefsirde
  552 bin cümlede vektörler 269 MB, bu yapılar ≈650 MB (servis 1,3 GB). Kimlikler ve eserler numpy dizileri (ya da
  veritabanının `seq`'i) olur, anahtar sözlüğü eşlemeden sonra atılır, kurulurken metinler bellekte tutulmaz. Sonuç ve
  sıra değişmez (`search_eval` ve `tool_snapshot` aynı kalmalı). Bütün profillerde (genel ≈230 MB kazanır); MCP
  servisleri, sohbet ve D5'in kendi kopyaları da hafifler.
## Bekleyen (başkasının cevabı)

| Kimlik | İş | Kimde | Eski adı |
|---|---|---|---|
| S4.3 | Claude dizini, Risale ("Risale-i Nur Library"): **bir inceleme uzmanında** (portal, 2026-11-30: "Bir inceleme uzmanı listelemenizi kontrol ediyor. Bir şeye ihtiyacımız olursa birincil iletişim kişinize e-posta göndereceğiz."). Geçmiş: 2026-10-29'da gönderildi, 2026-11-16'da silinip yeniden gönderildi (yine kişi incelemesi), 2026-11-23'te ad değişti; directory@ ve mcp-review@'e yazıldı (2026-11-16, 2026-11-22), cevap yok. **Karar (kullanıcı, 2026-11-30): başvuruya dokunulmaz** (silinmez, yeniden gönderilmez, yeni e-posta yok); `risale.risalemcp.com` ile yeniden başvuru yedek yolu bırakıldı. Gerekçe: başvuru kişinin elinde, silmek yeri sıfırlar; kişi incelemesine düşüren içerik ya da addır, adres değil (eski OAuth'tan iz yok, `.well-known/oauth-*` 404, Hadis'teki gibi); okuyucuya plugin ulaştırır (S4.7). Plugin yayına girdikten sonra da uzun beklerse yine dokunmamak öneri, karar o gün. Öbür üçü (Hadis, Tefsir, Klasik) eski adlarıyla yayında, yeni adlar ("Hadith Library", "Tafsir Library", "Classical Islamic Library") incelemede: "Son düzenlemeniz incelemede; onaylanana kadar yayındaki kayıt kalır." Ayrıntı `docs/s4-dizin-basvurulari.md` §2f | Anthropic | M7 |
| HA4 | Hadis Veritabanı (hadisveritabani.info, Meridyen Derneği): hadisler, onaylı Türkçe tercümeler ve rical bilgileri için izin e-postası gönderildi (2026-12-02; `docs/hadisveritabani-izin-epostasi.md`). Sitenin kullanım koşulları otomatik veri çekmeyi "izinsiz" olarak yasaklıyor: izin gelmeden veri alınmaz, gelince de yol (dosya ya da çekme) cevaba göre. İzin gelirse `docs/izinler.md`, eşleme ve tercüme katmanı (HA4 dondurulandan çıkar) | Meridyen Derneği | |
| E6.1 | Elmalılı: Türkiye Yazma Eserler Kurumu'na izin e-postası gönderildi (2026-11-23; `docs/yek-izin-epostasi.md`): Hak Dini Kur'an Dili neşrinin (haz. Köksal, Kaya) ticari olmayan kullanımının yazılı teyidi ve dijital dosyası. İzin gelirse `docs/izinler.md`'ye, neşir C adayı olur; gelmezse yedek yol A (archive.org Mürşit metni). Birkaç hafta cevap yoksa telefon (0212 514 46 35, dahili 281–282) | Türkiye Yazma Eserler Kurumu | |
| S4.7 | Claude dizini: eklenti (plugin) "Risale-i Nur Library" 1.0.1 gönderildi (2026-11-23; depo `fatihebrarinan/risale-library-plugin` `54ebcd6`, yazar "Nur Hadimleri"). **Taramadan geçti (≈2026-11-25), kullanıcı yayın isteği gönderdi (2026-11-30).** Dört bağdaştırıcının adresini taşıdığı için Claude'da Risale'ye dizinden ulaşmanın yolu budur (S4.3). Yayına girince: Claude kurulum sayfalarının (`site/claude.html`, `en/`) başına dizinden plugin kurma yolu (bugünkü "Claude'a ekle" düğmesi ve elle ekleme ikinci yol; arama kelimesini ya da menü yolunu kullanıcı söyler), eklenti sayfaları ve belgeler, Yenilikler yazısı; S15'in kalanı: MCP hazır komutları ve skill'ler kip kaydından (`kipler.py`; incelemeler bitince, yeni sürüm yeniden taranır). Ret gelirse gerekçesine göre düzeltme, yeni sürüm (`version` artar) | Anthropic | |
| A5.6 | `count_places`'i (iç sayım aracı: kelimenin geçtiği yerler, tefsirde âyete toplanmış) herkese açmak. Bugün yalnız sohbetin iç erişimiyle çağrılır, hiçbir araç listesinde yok (`server.INTERNAL_TOOLS`). Dizin başvuruları sonuçlanınca bakılır: yayımlanmış listelemenin araç listesi değişince yeniden inceleme gerekebilir. Açılırsa model de "bu kavram bu eserde en çok nerede" sorusunu sayfa sayfa aramadan cevaplar (konu taraması skill'i, MCP kullanıcıları); açıklaması İngilizce yazılır, tool_snapshot beklenen farkıyla | Anthropic, OpenAI (dizin kararları) | |
| S4.1 | OpenAI: **Risale-i Nur Library, Hadith Library ve Tafsir Library kabul edildi ve yayımlandı (2026-11-30); Classical Islamic Library hâlâ incelemede.** Kurulum sayfaları dizinden ekleme yoluyla ve duyuru yayında (2026-11-30). Klasik kabul edilince: `site/chatgpt.html` ve `en/`'deki "henüz listede değil" satırları, eklenti sayfası (`klasik.html`, `en/classical.html`) ve belgeler. Dört başvuru **kullanıcının doğrulanmış kendi adıyla** ("Fatih Ebrar İnan"; site ve paket aynı adla, yayında; organizasyon adı "Risale MCP"). Risale "Risale-i Nur Library" adıyla yeniden gönderildi (2026-11-23); Hadis, Tefsir, Klasik paketleri, alan adı jetonları ve demo videolarıyla Risale'nin sonucu beklenmeden gönderildi (2026-11-23; hakeme notlar `docs/s4-dizin-basvurulari.md` §6–§7). İnceleme ≈1 ay. Klasik için ret gelirse gerekçesine göre düzeltme ve itiraz (e-postayı yanıtlayarak) | OpenAI | M7 |

Kapananlar (2026-11-12): E4 Kızıl İcaz'ın Türkçesi (gerek yok, "Biten"); Diyanet (izin yok, "Biten"); Osmanlıcanın
kaynağı (A2'nin ön şartı değil).

## Sonra (sırası belli değil; sıraya girince kimlik alır)

"Sonra" 2026-11-22'de baştan gözden geçirildi (kullanıcının kararı: her iş tek tek; sıraya girenler "Sıradaki"nde,
fikir olanlar "Fikirler"de, gereği kalmayanlar "Dondurulan"da). Kalanlar:

- **Taslak hattının Bakara'dan sonrası** (kullanıcının kararı, 2026-12-01: hat geliştirilir; odak şimdilik Âyinedâr'da
  olduğu için "Sonra"nın başında). Üç parça, sırayla:
  (a) **Hattı genellemek:** birim kimliği bugün sûresiz âyet aralığı (`174-176`); kayıt (`d5/bakara.json`), garaz
  özeti, yayın dosyaları, masa, okuma platformu ve bölme betiği (`d1-bolme.py`) kodda ≈175 yerde Bakara'ya bağlı.
  Sûreli kimlik (ör. `3/1-9`) ve sûre başına kayıt; Bakara'nın bugünkü kimlikleri ve yayın adresleri değişmez
  (takma ad ya da sûre 2'nin varsayılan olması).
  (b) **Kısa sûrelerin usul kararı:** b6 Bakara'dan çıktı; kısa sûrelerde birim ne kadar olmalı (sûre tek birim mi,
  bir nazmın bütünü mü), ahkâm âyetleri. D16'ya göre en büyük maliyet kaldıracı budur: Amme cüzü bölmeye göre
  37–346 birim (`data/d1/d16-rapor.md`).
  (c) **Tefsirlerin atıflarda dengesizliği** (kullanıcının gözlemi, 2026-12-01: "geri kalanı için büyük bir problem"):
  Bakara'nın yayın dosyalarındaki atıflar Keşşâf 848, Ebüssuûd 666, Râzî 541, Âlûsî 333, Beyzâvî 272; Taberî 10,
  Kurtubî 7, Mâtürîdî 6, ed-Dürrü'l-Mensûr 1, İbn Kesîr 1, Nesefî, Celâleyn ve Bursevî 0. Sebebi aranır (istem, araç
  sırası, eserin dili ve uzunluğu, İşârât'ın belâgat ekseni) ve hatta karşılığı bulunur.
  (d) **Denemeler:** kararın birkaç kısa sûrede sınanması ve okunması; gerekirse istem sürümü ("Fikirler"deki "kelime
  mânâsında tek müfessire dayanma" adayı da burada sınanabilir). Kapsam ve hesap D16'nın raporuyla ("Fikirler" ›
  "Kur'ân'ın geri kalanı").
- **Okuyucu notunun paragrafı değişirse** (S10'un açığı; kullanıcının kararı, 2026-11-23: "aklımızda bulunsun"):
  platformda paragrafın kimliği metninden üretilir (`d1-yayin.py`). Taslağın yeni sürümünde paragrafın metni değişirse
  kimliği de değişir; o paragrafa yazılmış not sayfada hiç görünmez, yalnız Notlarım'da ve Word dosyasında kalır.
  Yeni sürümler seyrek, şimdilik bırakıldı. Çözüm yolu: notun sürümü ve seçicisiyle (`secici`) yeni sürümde en yakın
  paragrafı bulup notu orada "önceki sürüme yazılmıştı" diye göstermek. (Söz paragrafta bulunamazsa not paragrafın
  altında açık durur, "bu sürümde bulunamadı" der: bu yapıldı.)
- **Telefon uygulaması: Android ve iOS** (kullanıcının kararı, 2026-11-25: S13.15'ten sonra, koşullu ve iki basamaklı).
  Ad ve alan adı kesinleşti, PWA (ana ekrana eklenen web uygulaması; mağaza ve ayrı kod yok) S13.15.4'te yapıldı; birkaç hafta
  ölçülür (kaç kişi ekledi). Mağaza uygulaması ancak PWA yetmezse (iOS'ta ekleyemeyenler, bildirim isteği, mağazada
  görünmek): önce Android (aynı sayfa ince kabukla, TWA; Play Store bir kerelik 25 $, alan adı doğrulaması), iOS en
  son ve gerekirse (yıllık 99 $; Apple web sarmalayan uygulamayı "asgari işlev" kuralıyla sık reddeder, kabul için
  bildirim ya da çevrimdışı okuma gibi yerel bir şey gerekir: gerçek geliştirme ve bakım). Mağazadaki ad sonradan zor
  değişir: ad ve alan adı önce kesinleşir.
- **Öbür dillerdeki tercümeler** (kullanıcının kararı, 2026-11-23: E8'in Arapça hattı oturduktan sonra, aynı yoldan):
  risaleoku'nun "Other Languages" rafı izne dahil. Tam ya da büyük takımlar: Almanca (14 kitap), İngilizce (11),
  İspanyolca (33), Rusça (20), Urduca (15), Özbekçe (≈97, iki alfabe), Macarca (15); öbürleri küçük kitaplar
  (Bengalce, Yunanca, Fince, Malayca, Felemenkçe, Lehçe, Portekizce, Türkmence, Uygurca, Çince…). Hangi dilin
  ekleneceği ayrı karar.
- **Kalan klasik eserler** (E5'ten sonra, `docs/eserler/klasik.md` (c)): er-Risâletü'l-Hamîdiyye (Risale'nin havale
  ettiği; OpenITI'de yok, izinli nüsha aranır), el-Mîzânü'l-Kübrâ (havale; OpenITI'de yok), el-Fütûhâtü'l-Mekkiyye
  (havale; 1,8 milyon kelime), Fütûhu'l-Gayb, Mektûbât, Mesnevî ve öbürleri; sıraya girince kimlik alır.
- **E7 (b) Yeni hadis kitapları**, OpenITI'de aynı lisansla: Beyhakî'nin es-Sünenü'l-Kübrâ'sı, İbn Ebî Şeybe ve
  Abdürrezzâk'ın Musannef'leri (nüshalar seçilirken bakılır). E7'nin (a) ve (c)'si "Sıradaki"nde.
- **Eklentilerin tam taşınması** (S13.22'nin artığı ve S14.1 K4'ün (2). maddesi; kullanıcının kararı, 2026-11-29:
  dizin başvuruları (S4.1, S4.3, S4.7) sonuçlanınca, incelemedeki başvurular değişmesin diye). Birlikte yapılacaklar:
  - Dizinlerdeki yayıncı adı "Nur Hadimleri" ve Claude eklentisinin genel adı "Risale-i Nur Library" "Âyinedâr" olur
    (K4).
  - Destek adresi `destek@risalemcp.com` yerine `destek@ayinedar.org`: eklenti sayfalarının alt bilgisi
    (`site-uret.py` `FOOTER`, `FOOTER_EN`), sayfaların ve politikaların içindeki ≈30 yer, Claude eklenti paketi
    (`plugin.json`, `marketplace.json`), dizin başvurularının metinleri.
  - Claude eklenti paketinin adresleri `connect.`'e: `plugin.json`'daki ana sayfa, belge, destek, gizlilik ve şartlar,
    `README.md` (`scripts/claude-plugin.py build`, `version` artar, yeniden taranır).
  - MCP sunucularının kendi bilgisindeki site adresi (`server.py` `website_url`) ve alt alan adlarının kök sayfasındaki
    bağlantı `connect.`'e (araç çıktısında beklenen fark: `DEPLOY_EXPECT`, öbür sunucularda da).
  - Claude ve OpenAI portallarındaki belge, gizlilik ve destek adresleri `connect.`'e.
  - Eklentilerin paylaşım resmi yeniden çizilir (bugün Klasik eserler yok: "Risale-i Nur · Hadis · Tefsir"; ad
    değişince). Eklenti sayfalarındaki görünen ad ("Risale-i Nur MCP", `og:site_name`, alt bilgideki "Risale MCP")
    o gün birlikte değerlendirilir (K4 (5): iç proje adı "Risale MCP" kalır).
  - O gün karar: risalemcp.com'un sayfaları `connect.`'e 301 ile yönlensin mi (kök favicon ve simgeler yerinde kalır:
    Claude eklenti simgesini oradan alır; MCP adresleri hiç değişmez, K4 (4)).
- **el-Bahru'l-Muhît** (Ebû Hayyân, `docs/eserler/tefsir.md` (b)): Aralık'taki tek tefsir kurulumunda ("Sıradaki"nin B3, E6 satırı),
  o zaman kimlik alır.

## Dondurulan

Kod, veri ve belgeler yerinde durur; ileride bir heyet çıkarsa altyapı hazır olur.

2026-11-24 (kullanıcının kararı, birkaç kişiyle konuştuktan sonra):
- **A1 Kaynakçada doğrudan bağlantı** (Aşama 20; e-Risale'nin 2026-10-30 görüşmesindeki önerisi): kaynakçadaki her
  satırın yanına, metnin kaynak sitedeki yerine giden bağlantı. **Yoklama (2026-11-24):** erisale'de adres paragrafa
  kadar iner (`/tr/sozler/altinci-soz#180`; sayı ayrıştırıcıdaki `blockIndex`, eser JSON'una yazılmıyor);
  risaleoku'da yalnız sayfaya iner (`#reader/<kitap>?page=<n>`), bu da sayfa bilgisini saklamayı gerektirir
  ("Risale'de sayfa numarası yoktur" ilkesine dokunur), adres de kırılgandır (site Ekim'de baştan değişti, uygulama
  ≈45 MB); Tanzil'in âyet adresi basittir (`tanzil.net/#2:255`). **Dondurma sebepleri:** (1) Günlük kullanan
  okuyucunun kaynakçadaki yere bakmaya ihtiyacı yok; akademik kullanan okuyucunun o eserlere zaten erişimi var.
  (2) Külfeti çok: erisale sayfa ya da paragraf kimliklerini değiştirirse bizim de veriyi ve programı güncellememiz
  gerekir; bizim kimliklerimiz değişmez, onların adresleri değişebilir. (3) Kaynakça uzar: bir adres satırın kendisi
  kadar (≈80 karakter); 17 kaynaklı ciddi bir çalışmada kaynakça iki katına çıkar, model her seferinde bunu yazar,
  cevap yavaşlar. (4) Model adresi kısaltabilir, "düzeltebilir" ya da uydurabilir (ChatGPT satırları kendi yazmaya
  meyilliydi); bozuk bağlantı, hiç olmamasından kötü görünür. Bugün oturmuş olan kaynakça biçimi bozulmasın.
  (5) Tutarsızlık: risaleoku'dan gelen eserler, Ta'likat'ın Türkçesi ve yerel eserler bağlantısız kalırdı.
  e-Risale'nin şartı ("kaynak gösterilsin") bugün zaten yerine geliyor: her kaynakça satırında kaynak adı var.
  Konuşulan ara yol (bağlantılar `cite`'ta ayrı alanda, yalnız kullanıcı isterse) da yapılmadı. Kod değişmedi.

2026-11-22 (kullanıcının kararı; "Sonra"nın gözden geçirilmesi):
- **Konu fihristi** (Aşama 15): anlamsal arama bu işi büyük ölçüde görüyor. Konunun ortak adres olduğu karar yazılı
  kalır (`docs/tefsir-pilot-degerlendirme.md`).
- **Gönderme tablosu** (Aşama 13'ün ertelenen kısmı, ≈1.700 numaralı gönderme): talimatın "metin başka yere
  gönderiyorsa orayı da oku" kuralı ve eski adlar sözlüğü işin çoğunu görüyor.
- **Risale'nin müfessiri adıyla anması** (Y1.7'nin mekanik kısmı): birkaç düzine yer; model sohbette aramayla buluyor.
- **Âyet masasının açıkları** (S5'ten): masa ar-ge içindi, taslak hattının geliştirilmesi bitti.
- **"Notlarımla düzelt"in gerçek okuyucu notuyla denenmesi** (S7'nin açığı): notlar okuyucunun kendi defteri (S10);
  `notlarla` kodu durur.

2026-11-12 (kullanıcının kararı):
- **S3 Gemini** (Aşama 18): Gemini uygulamasında Türkiye için uzak MCP desteği yok (Antigravity ve CLI hariç); şu an
  yapılamaz.
- **B1 Kontrol kuyruğu ve işaretlerin işlenmesi** (Aşama 16): kuyruk paragraflara ayırma içindi, atıf birimi cümle
  olunca gereği kalmadı; Risale'den bugüne hata çıkmadı, çıkarsa kullanıcı bildirir. Kuyruktaki tek şüphe B4'te.
- **A3 Kaynak seçimi** (Aşama 13.3): şu an gerekmiyor.

2026-11-09:

- **Okumayla kurulan ve denetlenen bağlar:** denetçi daveti (Y0.2), aday bağ durumu (Y1.3), denetim arayüzü (Y1.4),
  âyet dosyaları (Y1.8), katkı altyapısı (Y3: OAuth'lu katkı bağdaştırıcısı, `propose_link`, kuyruk), katkılar ve
  aday bağlar (Y4), hadisçi örneklemi (HA6), metinden metne ilişki bağları (`same_view`, `different_view`,
  `objection`, okumayla nakil), hadis model okumalarının bağ kaydına geçişi. Duran: `links.py`, `link_reviews.py`,
  94 denetim kararı (özel depo `data/links/reviews/`), `docs/denetci-olcutu.md`, `docs/denetci-daveti.md`,
  `docs/katki-sartlari.md`, `docs/bag-altyapisi-plani.md`.
- **Tercüme programı:** TR1–TR5, HA4 (hadis tercümeleri), Y0.4'ün (a) şıkkı (izinli tercümeler). Duran: TR1
  envanteri (`docs/tercumeler.md`), `docs/tercume-programi.md`, `docs/turkce-erisim.md`; Risale'deki nâşir mealleri;
  damgalı model tercümesi kuralı.

## Fikirler (konuşuldu, karar yok)

- **Sohbette yorumu derinleştirmenin öbür yolları** (S20'den, kullanıcının kararı 2026-11-30: şimdilik gerek yok;
  gerçek kullanımda sığ bir yorum görülürse o örnekle sebebine bakılır): (a) okumanın derinliği: yorum setinde okunan
  27 bölümün 18'i kısmen, ortalama %35'i okundu; anlam sorusunda alt bölümün tamamını okutmak (süre ve maliyet artar,
  kısmi okuma çoğu zaman doğru seçim); (b) çaba `SOHBET_EFFORT=high` (cevap zaten ortalama 69 sn); (c) "Yorumu
  derinleştir" düğmesi: okuyucu isterse cevabın kaynaklarının metniyle (kısmen okunanların tamamı) yalnız yorum,
  gerekirse daha güçlü modelle, maliyet yalnız isteyene. Eleştirmen turu kullanıcının kararıyla yok (pratik değil).

- **Sohbette model kademeleri** (kullanıcının fikri, 2026-11-26; S13.15 (d)): hızlı ve derin iki model, okuyucu
  seçer. Ad işlevsel etiket ("Hızlı", "Derinlemesine"), çalışan model açıkça yazılır; eser ya da bölüm adı
  kullanılmaz. Açılırsa birlikte tartılır: maliyet (Sonnet soru başı Haiku'nun katları), kota (günlük sorunun kaçı
  derin), ölçüm (`sohbet olc` iki modelde).

- **Sohbette ön arama ve model yönlendirme** (eski S13 (1) ve (2), 2026-11-26'da sıradan çıktı): (1) soru gelince
  anlamsal ve kelime araması birlikte, aday bölümler baştan (konu taraması kipinin dosyası bunun bir kısmını yapıyor;
  risk: modelin kendi aramasını daraltır); (2) Haiku okur, Sonnet yazar ya da soruya göre model. Kullanıcının
  kararları: Haiku sürer (S13.11'in durum değerlendirmesi; Sonnet 13 kat pahalı, dar aramayı o da düzeltmedi), Haiku'nun
  okuma sınırı kabul, zorlanmaz (S13.14). Gerekirse yeniden açılır.

- **"Geliştirme için gönder"** (kullanıcının fikri, 2026-11-23; şimdi yapılmaz): okuyucu kendi defterindeki bir notu
  isterse geliştirmeye gönderir, o not ar-ge notu olur (`masa.py` `kapsam`: `defter` → `arge`). Kişisel defter ile
  ar-ge kaydı arasındaki ayrımı pekiştirir.

"Sonra"dan taşınanlar (kullanıcının kararı, 2026-11-22):
- **Kur'ân'ın geri kalanının taslakları** (kullanıcının kararı, 2026-11-20: D5 yalnız Bakara). Ön şartlar: bütün
  Kur'ân'ın bölmesi (D5.0.4, kural b6; kısa sûreler ve ahkâm için kuralın uzatılması), Bakara'nın gerçek maliyeti ve
  kalitesiyle kapsam ve hesap kararı (D16 bitti, 2026-12-01: ≈28–53 bin $ ya da tek Max'la 8–17 ay, `data/d1/d16-rapor.md`; hesap için şimdilik hiçbir yol). Pro planında yürümez. Fâtiha ve
  Bakara 1–33'te İşârât var; oralarda taslak yalnız okuma platformunun vitrini için (isteğe bağlı).
- **A2 Osmanlıca–Türkçe eşleme** (Aşama 19): kalıcı değeri var, talebi yok; 16 cildin hizalanması büyük iş. e-Risale
  izin verdi, Osmanlıca külliyat elimizde (risaleoku, Envar baskısı, `osmanlica` grubu). Ehil okuyucular isterse açılır.
- **Kur'ân'a kelime düzeyinde adres** (Y1.1): tek kullanım yeri Arapça lügat (âyette kelimeye dokunmak); onunla birlikte.
- **Yerel indirilebilir paket** (Y2.7): talep yok; metnin tamamını dağıtmak izinlerin istisnası olur
  (`docs/izinler.md`). Talep gelirse.
- **Okuma platformunda bütün tefsir birimlerinin tercümesi** (S7'nin açığı): ağır kota ister, Pro'da yürümez.

- **Arapça lügat** (kullanıcının kararı, 2026-11-22: "Fikirler"de kalsın): okuma platformunda âyetteki bir kelimeye
  dokununca kökü ve el-Müfredât'ın o maddesi, Râgıb'ın sözüyle ve kaynağıyla (taslağın kelime mânâsını okuyucu
  lügatçiden denetler). Eklentilere kazancı küçük (Klasik'te el-Müfredât köklere göre bölümlü). Zorluk kök bulmak:
  Kur'ân kelimeleri için hazır sarf verisi var (lisansı bakılır), taslağın Arapça nesrinde zor. Yapılırsa küçük
  başlar: yalnız âyetin kelimeleri, yalnız el-Müfredât; ileride et-Ta'rîfât, Mekāyîs ya da Lisân.
  **2026-11-29:** kullanıcı sohbet için Arapça–Türkçe ve Arapça–İngilizce kelime sözlüğünü andı ("şimdilik kalsın,
  daha detaylı konuşuruz"). Bulgular: risaleoku'nun lügatları yalnız Risale'nin kelimelerinin karşılığıdır (Türkçe,
  Türkmence, Özbekçe, Felemenkçe, İspanyolca), Arapça sözlük yok; izinli kelime kelime Türkçe Kur'ân meali bilinmiyor.
  Konuşulan yol: ilk basamak sohbette Arapça alıntıya "kelime kelime açıkla" (model, "Yapay zekâ tercümesi" damgalı;
  S13.19.2'nin yanında); asıl sözlük Kur'ân kelimelerinde kök (Quranic Arabic Corpus, lisansı okunur), el-Müfredât ve
  Lane's Lexicon (telifsiz, İngilizce); Risale'nin Kur'ân dışı Arapçası sonra (morfoloji aracı gerekir).
- **Ortak derlemler** (e-Risale, Yeni Asya; "Sonra"dan taşındı, kullanıcının kararı, 2026-11-22): e-Risale kendi MCP
  sunucusunu yazmış, ortak çalışmak istemeyebilir; Yeni Asya'nın ihtiyaçları kullanıcının onlarla konuşmasıyla
  belirlenir. Tasarım aşağıda ("Ortak derlemler").
- **Taslak usulünün hedeflere göre değişmesi ve vecih haritası** (kullanıcının kararı, 2026-11-21: "Fikirler kısmında
  kalsın"; şimdi istekli değil). D5.1'in okumasından: model bulmada ve dizmede güçlü (Risale dersi, nazım nükteleri),
  tartmada zayıf (34'te «kâne» tek müfessirden). Fikir: taslak müfessirlerin ayrıldığı yerde tercih yapmak yerine
  ihtilafı göstersin ("burada ayrılıyorlar …; tercih ehlinindir"); iki gayeye (tenevvü, heyete çekirdek) ve dürüstlüğe
  hizmet eder, vecih haritasına doğal geçiştir. Aşağıdaki çerçeveyle birlikte duruyor (önceden "Sonra"daydı).
  **İstem adayı** (D5.1'in okumasından, kullanıcı kabul etti, 2026-11-21; D5 kapanınca buraya taşındı): "kelime
  mânâsında tek müfessire dayanma": bir kelimenin mânâsını bir müfessirden alırken öbürlerinin o kelimede ne dediğine
  bak, ayrılıyorlarsa söyle. Yeni istem sürümü ve deneme ister (h9 kararı bozulmaz); kapı ve nisbet bunu yakalamaz
  (atfın doğruluğuna bakarlar, tercihin tartılmasına değil). Usul sayfasında sınır olarak yazılı.
  **Vecih haritası ve açık yazım** (kullanıcının fikri, 2026-11-18; kullanıcının kararı: D5'le paralel değil, **D5'ten
  sonra büyük ve kendine has bir iş**; sıraya girince kimlik alır). Kaynak: taslaklar arası fark çok; kullanıcıya göre bu,
  "Kur'ân'ın sonsuz bir derya olduğunu gösterme" gizli hedefini açar. Çerçeve (konuşuldu): taslaklar ham madde, ürün
  lafız lafız **vecih haritası** (N taslağın nükteleri çıkarılır, aynı vecihler birleşir, ayrı olanlar dayanağıyla
  kalır: İşârât, Risale, belâgat, istinbat); haritaya girmeden önce tenevvü ile hata ayrılır (nisbet denetçisi, İşârât'la
  çelişki denetimi); ileride başkalarının kendi API anahtarıyla taslak yazdırabileceği bir arayüz (maliyet yazdırana;
  Voyage ve sunucu yükü bize; kaynak izinlerinin üçüncü kişilere nasıl taşınacağı; her metin "yapay zekâ taslağı" damgalı,
  "tefsir" diye anılmaz). Elde 13 için dört, 9–10 için dokuz taslak var: küçük bir harita denemesi buradan başlayabilir.
  **D5 için tek şart:** taslaklar ve ölçü verileri (istem sürümü, kaynaklar, eşleştirme) silinmeden ve yapısal saklanır.

- **Kendi yapay zekâ modeli ve üyelik (2026-11-09):** model eğitmek ya da ince ayar önerilmedi: kaynağa bağlılık
  ilkesine ters (model metni ezberler, atfı hafızadan verir). Claude API'si ve bu bağdaştırıcılarla kendi sohbet
  uygulaması teknik olarak mümkün; eksikleri hesap (OAuth kodu askıda), ödeme, arayüz, kötüye kullanım sınırı, KVKK,
  API maliyeti (altın soru çalıştırmalarından ölçülebilir: M6'da soru başına ≈0,31 $). Asıl engel izinler: risaleoku
  "kazanç olmaması", OpenITI CC BY-NC-SA, Tanzil'in Diyanet mealleri ticari olmayan kullanım; ücretli üyelik bunlarla
  çatışır, önce her kaynaktan yeni izin gerekir. Öneri: düşünülecekse ücretsiz ve bağış destekli, kaynaklara sorarak.
  **2026-11-25: S12 oldu** (ücretsiz sohbet sayfası, model eğitimi yok; "Biten").

- **E3 Sorularla Risale (öneri, 2026-11-09; 2026-11-22'de "Sonra"dan buraya):** İzin e-postası gönderilmedi. Modelin Risale'yi okurken web'deki kaynaklara (Sorularla Risale) bakması
  önerildi. Kullanıcı web aramasına sıcak bakmıyor (belirsizlik, kanıtsızlık). Doğru yol web araması değil, izin
  alınıp `risale/ilgili` koleksiyonuna (`authority: modern`, varsayılan aramaya girmez) eklemek; izin yoksa
  eklenmez, talimata web araması konmaz.
- **Günümüz Türkçesiyle yapay zekâ izahı (2026-11-13; kullanıcının meşveretinden):** taslaklara Arapça asıl ve
  Abdülmecid Nursî üslûbundaki tercümeden sonra üçüncü katman olarak günümüz Türkçesi. Dayanak: amaç i'câzı daha çok
  kişiye açmak; müellif kısalığı zamanın şartlarına bağlar ("kısa tâbirata mecbur olmuştur", `docs/d1/usul-ozeti.md`
  Tenbih). Öneri: bugünkü taslaklara eklenmez (provanın ölçtüğüne katkısı yok, maliyet ≈1/3 artar, okuyucunun notu
  Arapçadan sade metne kayar; nüktelerin çoğu takdim-te'hir, ta'rif-tenkir, edat gibi Arapçanın yapısına bağlı,
  sade Türkçede tercüme değil şerh olur; müellif Abdülmecid tercümesi için bile cezâletin korunamadığını söyler; en
  kolay yayılacak ve "tefsir" diye dolaşacak katman budur). Yeri: ehil Arapçayı onayladıktan sonra, **onaylanmış
  Arapçadan** (taslaktan değil) ayrı yazılır, "yapay zekâ izahı" damgalı. Aradaki dönemde okuyucuya belâgat
  terimleri sözlüğü (hasr, tenkir, takdim, i'tirâz cümlesi…). Bir yol daha: sade Türkçe yerine Risale-i Nur'un o
  âyetle bağlı yerlerini göstermek (müellifin bu asra hitabı İşârât'ı sadeleştirmek değil, temsil ve misalle başka
  bir anlatımdı; modelin yorumu, metinle denetlenmedi). D1.6 okuyucularına sorulabilir: Türkçe tercümeyi rahat
  okuyabildiniz mi, sade bir izah ister miydiniz?
- **Kelime ve hey'et ara çizelgesi (2026-11-13; kullanıcının "kelime kelime taslak" sorusundan):** taslağı kelime
  kelime ayrı ayrı yazdırmak önerilmedi: İşârât'ın esası nazımdır (belâgatin menşei mânâların nazmı, usul özeti 2.2),
  V1 ve V2 doğrudan ilişki, V3'ün işleri de ilişkisel ("neden şu lafız", muvazene, kayıtların garaza akması); ayrı
  üretimler asıl maksatta çelişir, maliyet kelime sayısıyla katlanır, kör prova birim başınadır. (Fâtiha'da birim
  kelimedir ama her kelime öncekiyle nazmıyla açılır.) Yerine bir birim içinde iki geçiş: (1) kelime ve hey'et
  çizelgesi, satır başına i'râb, takdim-te'hir, ta'rif-tenkir, müfessirlerin o kelimede dedikleri ve kaynak
  numaraları; (2) üç vecihli taslak bu çizelgeden seçilerek yazılır. İşârât'ın "bakılacak yerleri önce say" adımının
  genişletilmişi; kazancı atlanan kelimenin görünmesi ve mütehassısın i'râbı hücre hücre denetlemesi. Çizelge ara
  çıktıdır, taslak değil. D2'ye katılmaz (orada değişen yalnız eserler); D3'te ya da ayrı değişke olarak denenir.
  Ölçüt: çizelgeyle V3 gizlenen metnin nüktelerinden daha çoğunu yakalıyor mu.
## Biten (özet)

- B16 Okuma turları (2026-12-02/03): her turda 5 yeni soru, iki yoldan; Tur 1–3 gündüz (yayında), Tur 4–30 gece
  (135 soru, ≈60 düzeltme, master'da 2026-12-03). Kalan kararlar B18 ve B19'da. Ayrıntı `KAYIT.md` › B16 (planı da
  orada).
- B14 Sohbetin SVG'leri (2026-12-03): kullanıcının tarayıcısında görünmeyen ayna figürü ve sol üst simge kendiliğinden
  düzeldi (kullanıcının bildirimi). Ayrıntı `KAYIT.md` › B14.
- E7 Hadis tarafını derinleştirmek (2026-12-02, yayında): senet ayırma, rivayet künyeleri (`kunye/N`, eşik 0,6),
  kitabın kendi bağları, yalnız Türkçe aktarılan hadisler (yerelde), Kaynaklar panelinde rivayetin devamı. Ertelenen
  kalıp kuralı ve dua listesi B19'da. Ayrıntı `KAYIT.md` › E7 (planı da orada).
- B17 Ortak yayın akışı (2026-12-02): bütün deploy'lar `scripts/yayin.sh` ile (ortak kilit, yalnız master'ın commit'i,
  sunucuda yayındaki commit kayıtlı); doğrudan `deploy.sh` durur. Ayrıntı `KAYIT.md` › B17, oturumlar için
  `.claude/skills/yayin/SKILL.md`.
- B15 Düzeltmeler (2026-12-02, yayında): çatının ana sayfası, Kaynaklar panelinin sabit başlığı, "Türkçesi"nin
  kapsamı, örneklerde kayma, Elbânî ve öbür iki âlimin dereceleri çıktı, genel sayfada Risale kapatılır, Klasik'in ilim
  grupları. Cevap kusurları (B15.8–B15.10) B16'ya katıldı. Ayrıntı `KAYIT.md` › B15.1–B15.7.
- E9 ve E10 Siyer ve fıkıh (2026-12-02, yayında): klasik sunucusunda 14 eser (dört siyer, dört mezhepten on fıkıh
  kitabı ve Bidâyetü'l-Müctehid), ilim grupları ve mezhep, Shamela'nın metin katmanı; Şemâil hadis kütüphanesinde;
  fıkıh sınırı talimatta (K5), fetva tuzaklı ölçü seti; sohbetin örneklerinde Siyer 7, Fıkıh 5 soru. Ayrıntı
  `KAYIT.md` › E9 ve E10.
- S22 Sohbetin örnek soruları (2026-12-01): genel sayfada 15 grupta 100 soru (156 adaydan, abonelikle soruldu ve
  puanlandı), yalnız Risale okuyucusunun bilebileceği sorular "Risale-i Nur'dan" modunda (38 soru); her açılışta
  Âyetler ve Hadisler hep var. Siyer grubu E9.4'te genişler. Ayrıntı `KAYIT.md` › S22.
- A6 Tefsirin lemma düzeyi (2026-12-01, yayında; B3 ve E6 içinde): tefsirlerin atıf birimi parça (`p`, baskının
  paragrafı, lemma, söz başları; eski `c` kimlikleri kalıcı eşlemeyle çözülür), kayan âyet birimleri, lemma katmanı ve
  iç araç `get_lemma` (sohbetin âyet dosyasında `by_word`), el-Bahru'l-Muhît ve Elmalılı (archive.org; Arapçası
  adresle). Ayrıntı `KAYIT.md` › A6; okuması kullanıcıda (`a6-orneklem`).
- D16 Bakara'nın maliyet raporu (2026-12-01): ≈2.270 $ eşdeğer, birim başına 14,6 $, maliyeti birim sayısı belirler;
  Kur'ân'ın geri kalanı ≈28–53 bin $ ya da tek Max'la 8–17 ay. Hesap için şimdilik hiçbir yol (kullanıcının kararı).
  Rapor `data/d1/d16-rapor.md`, ayrıntı `KAYIT.md` › D16.
- S21 Kaynağın Arapçasının Türkçesi (2026-11-30, yayında; sohbet ve okuma platformu): seçilen cümlelerin yapay zekâ
  tercümesi (Haiku, düşük çaba), damgalı, cümle başına önbellek; Türkçe bir kez açılınca açık kalır, düğme ne
  çevireceğini söyler; hesap 60, hesapsız 12, platform 150 cümle. Ayrıntı `KAYIT.md` › S21.
- S13.19.3 Kaynağı okumak (2026-12-02, yayında): Kaynaklar panelinde "↑ Öncesi" ve "Devamı ↓" (okuma payı Türkçede
  ≈300, Arapçada ≈150 kelime, paragraf sonunda durur; âyette 5 âyet, 80 kelime), bölüm ve sûre sınırında ara başlıkla
  akış, ilk görünüm işaretli cümlenin paragrafı, cümleler paragrafında akar. Ayrıntı `KAYIT.md` › S13.19.3.
- S13.19.2 Lügat sohbette (2026-11-30, yayında): Kaynaklar panelinde Risale metninde kelimeye dokununca anlamı
  (cevaptaki alıntı kaynağı açar, kullanıcının kararı); eşleme düzeltmesi (şapka sırası, iyelik–nisbet ayrımı) ve
  yapay zekâ denetimi (en sık 800 kayıt, 120 karar `lugat_duzeltme.json`'da). Ayrıntı `KAYIT.md` › S13.19.2.
- S20 Sohbette derin yorum (2026-11-30, yayında): yorumun tarifi talimatta (bağ, yol, sınır, okuyucu; «…» denendi, çıktı), yorum seti `tests/golden/yorum_sorular.json`, ölçü kullanıcının yan yana okuması (`scripts/s12-karsilastir.py --set`). Okuma derinliği, çaba, "Yorumu derinleştir" "Fikirler"de. Ayrıntı `KAYIT.md` › S20.
- S19 Sohbet: kullanıcının 2026-11-30 gözlemleri (2026-11-30, yayında): telefonda odak yok, akışta yalnız değişen düğüm ve bitişte kayma yok, hadis ve âyet çalışmasının eki tıklanır liste, genel sayfada Risale'yi öne alan kalıntılar (S19.6), yorumun işi olumlu (S19.4); Google girişinde yapılacak bir şey yok (S19.5). Ayrıntı `KAYIT.md` › S19.
- A5 Konunun geçtiği yerler (2026-11-30, yayında): taramanın iki eki tek listede (öbür kütüphaneler önce, Risale sonra; dosyanın sırası, 10'ar 10'ar, okunanlar işaretli, satırda neden), dokununca konkordans (kelimeler işaretli; tefsirde âyet, meal ve "Bu âyeti incele"); öbür kütüphaneler bütün veriden (`count_places`, yalnız iç erişim). Herkese açmak A5.6 ("Bekleyen"). Ayrıntı `KAYIT.md` › A5.
- S15 Modlar (2026-11-30, yayında): menüde 5 mod, varsayılan Otomatik (kurallı seçim, `yonlendirici.py`, cevabın
  başında not ve "Serbest soru olarak sor"), Risale-i Nur'dan kalıcı, öbürleri tek soru; hadis çalışması (önce
  hadis kitapları, Risale yalnız sözü anıyorsa); konu taraması açık kütüphanelerde ve kavram ekiyle. Ders, sınama,
  müzakere, karşılaştırma yapılmadı (gerekirse sonra). Ayrıntı `KAYIT.md` › S15.
- S13.19.1 Sohbetin paylaşım bağlantısı (2026-11-29, yayında): her cevabın altında "Paylaş" (konuşmanın buraya
  kadarı ya da yalnız bu cevap), donmuş kopya `/p/<kimlik>`, metni sunucu verir (saklanmayan cevapta imza), arama
  motorlarına kapalı, "Bildirin"; gizlilik ve şartlar. Ayrıntı `KAYIT.md` › S13.19.1.
- S18 Sohbete "Google ile devam et" (2026-11-29, yayında): OpenID Connect, PKCE, Google'dan yalnız doğrulanmış
  e-posta; hesap adresle bağlanır, Google'la açılan hesap parolasız; gizlilik sayfaları. Ayrıntı `KAYIT.md` › S18.
- S13.22 Eklenti sayfaları `connect.ayinedar.org`'da da (2026-11-29, yayında): aynı dosyalar iki alan adında,
  kanonik `connect.`; çatı, sohbet ve davetli bölümler oraya bağlanır; tam taşıma K4'te. Ayrıntı `KAYIT.md` › S13.22.
- S17 Sayaç ve hesapsız soru (2026-11-29, yayında): çerezsiz, IP'siz ziyaret sayacı (`sayac.py`), kök adreste
  hesapsız sohbet (tarayıcı ve bağlantı başına sınır, misafir bütçe payı, hak sayısı söylenmez); ölçüm süreçte
  ("Yön"). Ayrıntı `KAYIT.md` › S17.
- S16 Arayüz ve kullanım kolaylığı (2026-11-29, yayında): ana sayfaya dönüş, seçici satırı ve soru etiketleri,
  hesap akışı (kayıt ve parola yenileme ayrı), âyetin işareti ve kaynakçası (`ayet_isareti.py`), cevapların tonu,
  yeni örnekler. Ayrıntı `KAYIT.md` › S16.
- S14 Bütün İslâm âlemine açılış (2026-11-28, yayında): beş karar (Kur'ân ve Sünnet merkezli, "Risale-i Nur'dan"
  modu, Risale adıyla öne çıkan kütüphane, çatıda Âyinedâr, fıkıhta hüküm yok), envanter, genel ölçü seti, genel sayfa
  (bütün kütüphaneler açık, `search_all`), anlatım, yayın ve duyuru, ince ayarlar (S14.8). S14.7 S15'e katıldı.
  Ayrıntı `docs/s14-acilis-plani.md` ve `KAYIT.md` › S14.
- S13.18, S13.21 (2026-11-28 akşam, kullanıcının kararı): S13.18 (öbür kipler) S15'e katıldı; S13.21 (gerçek
  kullanımdan öğrenmek) süreç oldu ("Yön").
- S13.23 Arayüz ve deneyim (2026-11-27 – 2026-11-28, yayında): doğrulama e-postasının akıbeti ve süresi, sitede küçük
  düzeltmeler, kip menüsü ve kütüphaneler Ayarlar'da, temalar ve ayna figürü, ilk girişte örnek konuşma ve rehber
  (sağ üstteki bildirimle; okuma platformunda da). S13.23.5 (giriş sayfası) S14.5'e katıldı (2026-11-28). Ayrıntı
  `KAYIT.md` › S13.23.x.
- B13 Sohbette tarayıcı kapanınca cevap ve hak kaybı (2026-11-27, yayında): cevap sayfadan bağımsız sürer,
  sayfa yeniden bağlanır, servis kapanırken beklenir, hak yalnız biten cevaptan düşer. Ayrıntı `KAYIT.md` › B13.
- S13.15 Ad, logo ve site düzeni: Âyinedâr (2026-11-26 – 2026-11-27, yayında): ad ve alan adları (`ayinedar.org`,
  marka başvurusu yok), işlevli alt alan adları, logo (kemerli aynada kırmızı kapaklı kitap), sohbet `chat.`, okuma
  platformu `read.`, masa `lab.`, çatı sitesi `ayinedar.org` (S13.15.6: sohbete çağıran ana sayfa, Yenilikler ve
  Çalışmalar çatıda, çatı ve sohbet arama motorlarına açık). Eklentilerin göçü S13.22. Ayrıntı `KAYIT.md` › S13.15.x.
- S13.17 Öbür kütüphaneler sohbette (2026-11-26, yayında; kapandı 2026-11-27, kullanıcının kararı): okuyucu tefsir,
  hadis ve klasik eserleri açar (varsayılan yalnız Risale), araçlar önekli, MCP sunucularına iç anahtarla uzak çağrı,
  alan adlı işaret ve o kütüphanenin `cite`'ıyla denetim, tek Kaynaklar; âyet çalışması kipi (S13.17.3); tur 7 ve 8.
  Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.17.
- Risale'si az birimlere göz atmak (eski D5.2; 2026-11-27, kullanıcı): dersler ve nazımlar uygundu; kuyruk sürüyor.
- S13.16, B11, B10 Küçük açıklar (2026-11-26, yayında; kullanıcının kararları aynı gün): sohbette dili belli olmayan
  soru Türkçe, lügatta ünlüden sonraki ı/i ("sâika" sevk eden, "sâıka" yıldırım), "…" ile birleşen alıntının tutmayan
  parçası metindeki karşılığıyla değişir ya da atılır, işaretsiz tırnaklı söz aranır (bulunursa kaynak, bulunmazsa
  uyarı); dört eklentide kaynakça satırı kaynak adıyla biter (e-Risale, risaleoku.com, OpenITI); Arapça Mesnevî'nin
  sonundaki muhakkik eki çıktı (65 cümle). Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.16, B11, B10.
- S13.1–S13.14 Sohbetin ilk geliştirme adımları (2026-11-25 – 2026-11-26, yayında): sol panel ve sunucuda konuşma
  geçmişi, sekmeli ayarlar, karşılama ve durum satırları, konuşmanın tek kaynakçası ve parçalı kaynaklar, Arapça yazı
  tipi; kullanıcının konuşmalarından ve hata ayıklama turlarından (`sohbet dene`, tur 1–6) gelen düzeltmeler; kipler
  (ad dizini, bölüm künyesi, konu taraması, sayım ve bütün yerler eki); okuma hataları araştırması, Türkçe ölçüm seti
  (`okuma_olc`), göndermeler, okunan pay ve kapsam notu (S13.14, kullanıcının kararıyla durduruldu: Haiku'nun okuma
  sınırı kabul). Açık kalanlar S13.15, S13.18–S13.22. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.1–S13.14.
- S12 Sohbet sayfası (2026-11-25, yayında): `risalemcp.com/sohbet` (2026-11-27'den beri `chat.ayinedar.org`), Claude API'siyle (Haiku 5.5 medium), yalnız
  Risale; e-posta doğrulamalı hesap (Scaleway), araçlar süreç içinde, Kaynaklar'ı ve alıntı denetimini sunucu yapar
  (tutmayanı taşır ya da "doğrulanamadı" der), solda Kaynaklar (kaynak adıyla, telefonda çekmece), 👍/👎, kota ve
  bütçe (kişi günde 10, servis günde 5 $, ayda 100 $, ntfy), kendi gizlilik ve şartlar sayfaları. Kullanıcı telefonda
  denedi; deneme ayı 2026-11-25 – 2026-12-25 idi, aynı gün 5 kişi ve bir haftaya kısaldı (S13.1'den sonra). Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › S12.
- E5 Kalan klasik eserler ve yeni tanıtım (2026-11-25, yayında): Risale'de adı geçen eserlerin raporu
  (`docs/e5-risalede-anilan-eserler.md`), yedi eser (Şerhu'l-Mevâkıf, Şerhu'l-Makāsıd, et-Telvîh, el-Fıkhu'l-Ekber,
  el-Munkız, el-Mevâhib, İhyâ; Îcî'nin metni ve Irâkî'nin tahrici ayrı katman), `risale_refs` (Risale'nin eseri andığı
  yerler, türüyle), İhyâ künyeli hadislere lafız bağı, tanıtım "Risale'nin havale ettiği ve dayandığı klasikler" (site,
  talimat, eklenti 1.0.2). Dizin metni taslağı başvurular sonuçlanınca. Ayrıntı `KAYIT.md` › "Kimlikli işler" › E5.
- S4.7 Claude eklentisi (2026-11-23, dizine gönderildi): herkese açık depo `fatihebrarinan/risale-library-plugin` (dört bağdaştırıcı, sekiz İngilizce skill, metin yok; kaynak `packaging/claude-plugin/`, üretici `scripts/claude-plugin.py`); Claude Code'da ve claude.ai'de denendi; portalın denetimiyle yazar adı "Nur Hadimleri" oldu, skill açıklamaları tırnaklandı (1.0.1). Cevap "Bekleyen"de. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S4.
- E6.1 Elmalılı'nın kaynak adayları (2026-11-23): üç aday (archive.org Mürşit metni, islamilimleri.com, Yazma Eserler
  Kurumu neşri); Kurum'un şartları araştırıldı (her hakkı saklı), izin e-postası gitti ("Bekleyen"). Ekleme (E6.2)
  Aralık'ta. Ayrıntı `KAYIT.md` › "Kimlikli işler" › E6.1.
- S11 Site yazılarını web'de düzenlemek (2026-11-23, yayında; kullanıcının kararları: yalnız kendisi, Markdown,
  telefona da uysun): masanın Okumalar › Yazı taslakları'ndan düzenleyici (`/taslak/onizleme/duzenle.html#<tür>/<ad>`;
  solda metin, sağda sitedeki görünüşü, telefonda sekmeli), her "Kaydet" bir sürüm (`data/yazilar.db`, ana sunucu);
  `site-uret.py cek` düzeltmeleri depoya alır, `yayinla`, `zamanla` ve zamanlı yayın önce bunu yapar. Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › S11.
- A4 Lügat (2026-11-23, yayında): risaleoku.com'un Türkçe lügatı (≈39 bin madde); Risale eklentisinde `lookup_word`
  (ekleri atarak, tamlamalarla; nâşirin lügatı diye), okuma platformunda kelimeye dokununca anlam ("Lügat" düğmesiyle
  kapanır). Atıf "risaleoku.com lügatı" (kullanıcının kararı: kaynağı sorulmaz). Yenilikler yazısı taslakta. Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › A4.
- S10 Davet altyapısı ve okuma platformu (2026-11-23, yayında): tek kullanımlık davet bağlantısı (7 gün; okuyucu
  parolasını kendisi koyar, unutursa yeni bağlantı), varsayılan kapsam `oku`; okuyucunun kişisel defteri (herkes, yönetici
  de, yalnız kendi notunu görür; düzenler, gerçekten siler; tür seçimi yok; seçilen söz notun başında), Notlarım sayfası
  ve Word dosyası; paragraf altında yalnız "Not ekle"; ilk girişte karşılama; kopyalamada damgalı künye satırı; kaldığı
  yer hesapta; telefonda başlık sığar; gizlilik politikası (Türkçe, İngilizce) yenilendi. S10'dan önceki notlar ar-ge
  kaydı olarak ayrı. (h) lügat A4'te. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S10.
- S4'ün dış adımları (kapandı, 2026-11-23, kullanıcının kararı): Claude'da dört listeleme İngilizce adlarla
  ("Risale-i Nur Library", "Hadith Library", "Tafsir Library", "Classical Islamic Library") incelemede, dizin ekibine
  e-posta gitti, alan adı kanıtlandı; OpenAI'de dört başvuru kullanıcının adıyla gönderildi; E8 için risaleoku'ya
  soru gitti. Cevaplar "Bekleyen"de; S4.7 ayrıca bitti. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S4.
- B4, B7, B8 (2026-11-21, kullanıcının onayıyla; ayrıntı `KAYIT.md` › "Kimlikli işler" › "Küçük açıklar"): B4 mecmua
  eşlemesinde kısa satır uzun paragrafın ortasına bağlanmaz (Nutuk "İttihad-ı millî...", Fihrist ve Tılsımlar'da birer
  satır; kimlik değişikliği kabul edildi), B7 tırnaklı ifade bitişik yazılışıyla da aranır (`"her şey"` 15 → 304,
  `"hiç bir"` 20 → 1.645) ve `NEAR` içinde Arapça kelime artık sorguyu bozmuyor, B8 Delâil'in 1.414 dipnot rakamı
  ayrıştırıcıda metinden ayrıldı (arama ve `cite` düzeldi; kimlik ve sayfa değişmedi).
- B5 Üç âyet dizgi şüphesi (kapandı, 2026-11-21, kullanıcının onayı): 2026-10-30 kararı geçerli: metin değişmez,
  `ayah_check = dizgi_suphesi`, araç modele uyarır (`docs/ayet-duzeltmeleri.md`; öbür baskılarda da aynı).
- B2 Risale talimatında öbür eklentilere gönderme (kapandı, 2026-11-21, kullanıcının onayı): yeterli; talimat tek
  Kaynaklar kuralında öbür eklentileri anıyor, model araçlarını zaten görüyor; ayrı cümle eklenmedi.
- D5 Bakara 34–286 (2026-11-21, kullanıcının kararı: "sistem artık tamamen kuruldu"): üretim hattı (bölme b6, 154
  birim; h9 istemi; kalite kapısı d3; izah; kaynak tercümesi; tek komutla birim), sunucuda kalıcı kuyruk (`d1-kuyruk`,
  haftalık pencere koruması %90, alarmlar, durum sayfası, telefona bildirim), D5.1 (Bakara 34) okundu. Kuyruk
  Bakara'nın sonuna kadar kendi kendine sürüyor; 2026-12-13'te bitmemişse durdurulur ("Şimdi"). Kalanlar
  "Fikirler"de; ayrıntı `KAYIT.md` › "Kimlikli işler" › D5.
- S9 Sitede "Çalışmalar" kısmı (2026-11-21, yayında): uzun, kaynaklı yazılar (`docs/calismalar/`); Yenilikler ve
  Çalışmalar için taslak, girişli önizleme (`/taslak/onizleme/`), `yayinla`, zamanlı yayın (`yayin_tarihi`,
  `site-zamanli.timer`), yalnız site gönderen `deploy.sh --site`, sitenin Naskh yazı tipi. İlk yazı İşârât'ın usulü
  (son sürümüyle herkese açık), Yeniliklerde duyurusu. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S9.
- S8 Sonuç yazısı "Yapay zekâ İşârât'ın mislini yazabilir mi?" (2026-11-21): iç sürüm `docs/s8-sonuc-yazisi.md`
  (ayrıntılı, kayıtlarıyla), site sürümü Çalışmalar'da, kısa (551 kelime), 2026-11-24'te kendiliğinden yayımlanır.
  Ayrıntı `KAYIT.md` › "Kimlikli işler" › S8.
- S7 Okuma platformu ve ar-ge masası (2026-11-21, yayında): yayın dosyası (değişmez sürümler, içerikten paragraf
  kimliği), okuma platformu `/oku/` (Kur'ân paneli, yalnız son taslak, izah, atıfta kaynağın metni, okuyucu notu,
  usul sayfası, davetli `oku` hesabı), ar-ge masası `/taslak/` (giriş, Pano, Okumalar, Birimler; tek kabuk âyet
  masası, bütün âyetler, içindekiler ağacı, kapı ve nisbet katmanları), deneyler defteri, İşârât'ın Arapça–Türkçe
  eşlemesi, kaynak tercümesi, Türk hattı; S7b–S7h kullanıcının okumasından. Açıkları "Sonra"da, ayrıntı `KAYIT.md` ›
  "Kimlikli işler" › S7.
- D15 Saklı birimlerde son ölçüm (2026-11-20): 21–22, 26–27, 28; hat h9 (h10 21–22'den sonra bırakıldı); 23 okunan
  yerde yeterli 8, düzeltmeyle 3, emin değil 6, yetersiz 6; kapalı eleştirmen İşârât'sız görülebileni neredeyse hiç
  kaçırmıyor, nisbet tamamlıyor; D5'in şartı (önceki birim taslaktan) tuttu. Rapor `data/d1/d15-rapor.md`.
- D14 Taslak hattının turları (2026-11-19): h3'ten h10'a yedi tur (Risale dersi, zorunlu ders başlıkları, uzunluk
  hedefi kalktı, konu başına ilk 10 Risale yeri, soru kalıpları ve tarama tablosu); 9–10, 13, 14–15'te kör eleştirmen
  ve kullanıcının okumasıyla. h10 taban; nisbet denetçisi (D14.5b) D5.0'ın kalite kapısı adayı.
- D12 Taslak altyapısının ar-gesi (2026-11-17): düzeltme deneyi, fark okuması, üslûp ve Muhâkemât, D12.5'in Tur 0,
  T1 (okuma–yazım ayrımı taban olmadı) ve D turu (d1 kalır, d2 bırakıldı); kalanı D14'te.
- S6 Âyet masasının ikinci hâli (2026-11-17, kullanıcının kararı).
- D13 Me'haz (2026-11-17): dosya İşârât, Risale-i Nur'un konuya dair yerleri (267 paragraf), Keşşâf ve belâgat;
  tefsirler araçla; istinbat etiketi; kör eleştirmen o3. h3 taban oldu (kör: bütün hafif, me'haz açık; kullanıcı 2'ye
  1, ikisi açık). Rapor `data/d1/provalar/9-10/d13-rapor.md`.
- D11 Üretim hattı (2026-11-17): hat ve pilot (D11.1–D11.2) bugünkü tabanın temeli; D11.3 D12.3'e katıldı; kuyruk,
  D5'te uzunluk hedefi ve izah D5.0'a geçti.
- Aşamalar 1–12, 13 (küçültülmüş), 13.2, 14; veri düzeni (2026-11-02); risaleoku geçişi (2026-10-30).
- Tefsir hazırlığı H0–H6 ve Beyzâvî pilotu T0–T7 (2026-11-04).
- Y0.1, Y0.3, Y0.5, Y0.6, Y1.2 (2026-11-05/07).
- MVP M0–M7 (2026-11-06/07): 13 tefsir, hadis kütüphanesi (Kütüb-i Sitte, Muvatta, 9 kitap, eş-Şifâ, Delâil),
  HA2, hadis ve tefsir bağdaştırıcıları yayında.
- D2 Bakara 11–12, E2'nin eserleriyle (2026-11-13): eserler kapsamayı artırmadı, dayanağı güçlendirdi (Delâil 264 ve
  425 bu âyeti işliyor; 26 klasik dayanağın hiçbiri yanlış değil); rapor `data/d1/provalar/11-12/d2-rapor.md`,
  ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E2 Belâgat eserleri ve klasik eserler eklentisi (2026-11-13, yayında): 1. dilim beş eser (Delâilü'l-İ'câz,
  Esrârü'l-Belâğa, el-Müfredât, Miftâhu'l-Ulûm, et-Ta'rîfât), "Klasik Eserler" eklentisi (`/klasik`), site sayfası
  ve Yenilikler yazısı; 2. ve 3. dilim E5'te. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E1 Eser listeleri (2026-11-09): `docs/eserler/tefsir.md`, `hadis.md` (yeni; kütüphanedeki 18 kitaptan üretilir), `klasik.md` (yeni) üç bölümlü; `checklist` elle tutulan (b) ve (c)'yi korur, OpenITI indirmelerini görür ("ham veri 0/13" düzeldi). (b) ve (c) `docs/mvp-kitaplar.md`'deki önerilerden ve künye sayılarından dolduruldu; "?" işaretli şartlar E2.1'de sayılacak.
- S1 Yenilikler ve Open Graph (2026-11-09, yayında): `scripts/site-uret.py`, `docs/yenilikler/`, yazım kılavuzu `docs/yenilikler-kilavuzu.md`; bütün Türkçe sitede "eklenti".
- S2 Sitenin yenilenmesi (2026-11-09, yayında): üç eklentiyi anlatan ana sayfa, `risale.html`, "Hata bildirin", İngilizcesi; ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E4 kapandı (2026-11-12, kullanıcının kararı): Kızıl İcaz'ın Türkçesine gerek yok, model tercümesi damgalı yeter;
  katalogdaki kayıt silindi (73/73). Akgündüz e-postası hiç gönderilmemişti.
- Diyanet'in cevabı (2026-11-12): kaynak dosyalar paylaşılmaz, toplu aktarılmaz, yeniden yayımlanmaz. Kur'an Yolu
  yok; Diyanet İşleri Başkanlığı meali çıkarılır (B6), Türkiye Diyanet Vakfı'nın meali (ayrı kuruluş) kalır;
  Elmalılı E6.
- B6 Diyanet İşleri Başkanlığı meali çıkarıldı (2026-11-12, yayında): Kur'ân katmanı, üç sunucunun talimatı ve
  `get_ayah`, site, ChatGPT paketi, belgeler; Vakfın meali kalır. Yayın kaydı `yayin-20261112-175213`, hadis ve tefsir
  aynı gün; araç çıktısında beklenmeyen fark yok.
- S5 Âyet masası (2026-11-14): âyetten başlayan girişli çalışma sayfası (risalemcp.com/taslak/; solda kaynaklar,
  sağda yapay zekâ taslakları, karşılaştırma, eleştirmen, bilirkişi soruları); "Âyet başına çalışma platformu"
  fikrinin ilk hâli. Açıkları "Sonra"da. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D8 Döngü 2, 31–33'te v1 ve v2 (2026-11-14/15): altı taslak, aynı ölçü; v2 ölçülür iyileşme getirmedi (kapsama %51 →
  %49), yalnız Arapça tırnak kuralı tuttu; Z1 ve Z6 altı taslağın hepsinde. Döngü durdu, karşılaştırma (D7) döngüden
  çıktı, asıl iş için yeni hat D11'e. Ayrıntı "Sıradaki › D8"de.
- D9 Yapay zekâ eleştirmeni ve mekanik denetimler (2026-11-13/14): mekanik denetimler (kapsam adayıyla), Opus
  eleştirmeni (176 not), süzgeç örneklemle (10 notun 10'u, 9 başlığın 9'u kalsın); taslakların sistemli zaafı "nasıl
  vardığı"; D8'e 11 genel usul maddesi; rapor `data/d1/provalar/11-12/d9-rapor.md`. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D6 Bilirkişi okuması (2026-11-13/14; bilirkişi kullanıcı): 24 maddenin 20'si doğru, 3'ü emin değilim, 1'i yanlış;
  ölçme düzeninin kör noktası kapsam ve derece (mutlaklaştırma), D9'a kalıcı denetim; rapor
  `data/d1/provalar/11-12/d6-rapor.md`. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D7 Yapay zekâ karşılaştırıcısı (2026-11-13/14): envanter (41 nükte), 6 taslak × iki kör okuyucu (Fable 5.2, Opus
  5.5), rapor `data/d1/provalar/11-12/yz-karsilastirma.md`; D7.7 sınaması âyet masasında: örneklemin 30 satırında
  güven %95, hiç "tutmuyor" yok; dersler (aynen cömert, iki okuyucu kalır) D8'e. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D1 Taslakların yazılması (2026-11-10/12; kapandı 2026-11-13, kullanıcının kararı): İşârât usul özeti (Arapça asla
  dayanan ikinci sürüm, okur sayfası ve PDF), birim çizelgesi, prova düzeni (`scripts/d1-prova.py`, gizleme profili,
  tam ve ince istem), Bakara 11–12'nin üç taslağı, ölçüt çizelgesi; kalanı D6, D7, D8 oldu; ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D4 Prova okuma ve not platformu (2026-11-12): `data/d1/okuma.html` (iki kip, iki dil, kaynak cümleleri, notlar,
  ölçüt çizelgesi, dışa aktarma), notların rapora işlenmesi, belgeler `docs/d1/`, kapalı kayıtlar `data/d1/` (kendi
  git deposu).
- MVP sonrası düzeltmeler (2026-11-07/09): hata ayıklama adresleri, râvi araması ve `ibn`, hadis `cite`'ında alıntı
  denetimi, tercüme damgası, ChatGPT önbelleği, kesik kaynakça, web içeriği kuralı.

## Ortak derlemler (tasarım, uygulanmadı)

CLAUDE.md'den taşındı (2026-11-09), değiştirilmeden.

Aynı altyapı üç ayrı metin derlemine hizmet edecek. Derlem bir profildir; kod tek, metinler ayrıdır:

| Derlem | Metin | Kullanım |
|---|---|---|
| `kisisel` | Bugünkü veri: bütün kaynakların en kapsamlı birleşimi | Yalnızca kullanıcının kendi çalışması; hiçbir ortak sunucuya çıkmaz |
| `erisale` | Yalnızca e-Risale metni (sonra e-Risale'nin resmi verisi) | e-Risale ile iş birliği (kullanıcı e-Risale ekibinde) |
| `yeniasya` | Yalnızca Yeni Asya'nın verdiği izinli PDF'ler; mevcut verinin hiçbiri kullanılmaz | Yeni Asya ile ortak proje; PDF için ayrı ayrıştırıcı |

- Ortak derlemin metni kardeş koleksiyonda durur (`risale/kulliyat-erisale`, `risale/kulliyat-yeniasya`), profili onu seçer. Böylece metinler karışmaz, Kur'ân ve hadis gibi ortak alanlar kopyalanmaz. Kardeş koleksiyonlarda kimlikler paralel olabilir: o gün tekillik kuralı profil başına iner.
- Her derlemin katalogu, kimlikleri ve altın soruları kendinedir. Sunucu derlemi `--profile` ile seçer; sunucu adı, talimatları ve kurulumu ayrıdır. Uzak sunucuya yalnızca o profilin verisi çıkar.
- Ortak olan: ayrıştırıcılar, cümle bölücü, eşleme, arama, atıf denetimi, kontrol arayüzü. Bölme kuralı değişikliği bütün derlemlerin numaralarını etkileyebileceği için altın örnek testleri her derlem için ayrı çalışır.
- Kur'ân katmanının Arapça metni Tanzil şartıyla her derlemde kullanılabilir; Diyanet mealleri yalnızca ticari olmayan kullanım içindir, ortak derlemlere girerse Diyanet'ten izin gerekir.
- Kod ve mantık kullanıcıda kalır; ortaklara hizmet olarak sunulur. Bu, ortaklarla yazılı olarak (mülkiyet, münhasır olmama) netleştirilecek. Yeni Asya PDF'lerinin `kisisel` derleme girmesi onların iznine bağlıdır; varsayılan olarak girmez.
