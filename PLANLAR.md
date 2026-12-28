# Planlar

Projenin bütün planları, sırası, bekleyen ve dondurulan işleri bu belgededir (kullanıcının kararı, 2026-11-09); adım kaydı
(biten işlerin ayrıntısı, eski aşamalar) 2026-11-19'dan beri `KAYIT.md`'dedir (kullanıcının kararı). Kurallar:

- Yeni plan, karar ve biten adım buraya, tarihli yazılır. CLAUDE.md yalnız kalıcı bağlamı tutar (ilke, veri modeli,
  komut, kural). Bir adımın kalıcı bir altyapısı çıkarsa onun kısa tarifi CLAUDE.md'ye de girer.
- Bir işin ayrıntılı planı gerekirse `docs/` altında ayrı belge olabilir, ama durumu ve sırası burada tutulur.
  `docs/` altındaki eski plan belgeleri (`tefsir-altyapi-plani.md`, `tefsir-pilot-degerlendirme.md`,
  `tercume-programi.md`, `mvp-kitaplar.md`, `bag-altyapisi-plani.md`, `hadis-plani.md`…) ayrıntı ve geçmiştir.
- İşler kimlikle anılır ("Adlandırma"). Biten iş **aynı değişiklikte** buradan çıkar: `KAYIT.md` › "Biten işler"e
  tek satır iner, ayrıntısı `KAYIT.md` › "Kimlikli işler"e ya da belgesine gider (2026-12-14'e kadar "Biten" bu
  belgedeydi); "Sıradaki"de yalnız tablodaki işlerin ayrıntısı durur.
  `tests/test_planlar.py` bunu denetler (ayrıntısı tabloda olmayan iş, hem KAYIT'ın "Biten"inde hem "Sıradaki"de duran iş,
  "Son verilen kimlikler"i aşan kimlik).

## Yön

Projenin gidişatı üzerine güncel kararlar. Geçersiz olan ya da bir işe inen karar tarihiyle `KAYIT.md` ›
"Yönün eski kararları"na taşınır (kullanıcının kararı, 2026-12-14).

**Âyinedâr bu alanın standardı olmalı** (kullanıcının vizyonu, 2026-12-18; ayrıntı ve kullanıcının sözü
`docs/a7-kaynak-havuzu-plani.md` › Vizyon). Arkada yüzlerce kitaplık bir kütüphane, sohbet onun arayüzü. Herhangi bir
dinî soru, herhangi bir dilde: cevabı hemen veremese bile okuyana bir şey katan bir cevap. Üç okuyucu: İslâm'ı
öğrenmek isteyen, günlük fıkıh sorusu soran, ciddi araştırma yapan. Bilgiyi doğrudan kaynaktan almanın önemi
vurgulanır. **Kaynak konusunda sıfır hata:** varsa doğru gösterilir, yoksa "bulamadım" denir. Var olanı kaçırmak da
kaynak hatasıdır. Modelin kendi hatası sıfırlanamaz, azaltılır. İlk iş ölçmek (A7).

**10 Ocak 2027'ye kadar yeni özellik eklenmez** (kullanıcının kararı, 2026-12-28). Kullanıcı Âyinedâr'ı her gün yaklaşık bir
saat, kendi okuması ve araştırması sırasında okuyucu olarak kullanır ve kısa not tutar: ne arıyordum, ne oldu, yarın yine
açmak ister miyim. Notlar hemen düzeltmeye çevrilmez, 10 Ocak'ta birlikte okunur, sıradaki iş onlardan çıkar. Süren işler
(S30, S31) bundan etkilenmez. İstisna S33 (kullanıcının kararı, 2026-12-28): sohbetin yorumu hemen ele alınır.

**Öne erişilebilirlik ve tanıtım** (kullanıcının kararı, 2026-12-11). B20'nin ilk iki turunda ciddi hata
çıkmadı, kullanıcının kendi soruları (fıkıh dahil) iyi cevaplandı. Cevapların geliştirilmesi arka plana alınır, öne
okuyucuya ulaşmak geçer: kullanıcı sayısı çok az (son 30 günde 27 kullanıcı, soru sormuş 25 hesabın 19'u yalnız bir
gün geldi). Tanıtımın bir kısmı kullanıcının kardeşinde (Âyinedâr'ın Instagram hesabı, gönderi ve reklam). Model
DeepSeek kalır (kullanıcının kararı: öbürlerinden çok iyi). 2026-12-28'in ölçümü bunun aksini gösterdi (A7): okuyucuların modeli
şimdilik değişmedi, karar kullanıcınındır.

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

Son verilen kimlikler: E10, S33, A7, D18, B26 (yeni iş bir sonrakini alır).

## Sıradaki

Sıra kullanıcının kararıdır. Sıranın ve "Sıradaki"nin tarihli geçmiş notları `KAYIT.md` › "Sıradaki'nin notları"nda.

**Şimdi** (kullanıcının kararları, 2026-11-19, 2026-11-27 ve 2026-11-30): yalnız dört başlık, bu sırayla:
**Şu an** (önde olan tek iş, en çok dört satır), **Kullanıcıdan beklenen**, **Tarihli hatırlatmalar**, **Kendi kendine
süren**. Biten adım buraya yazılmaz ("Son adım", "Önceki adım" yok): `KAYIT.md` › "Biten işler"e tek satır, ayrıntısı da `KAYIT.md`'ye.
Haber ve kararlar ilgili işin maddesine ya da "Bekleyen"e yazılır. `tests/test_planlar.py` denetler. Eski notlar
`KAYIT.md` › "Sıradaki'nin notları".
- **Şu an:** **Günlük kullanım dönemi** (10 Ocak 2027'ye kadar, Yön): kullanıcı Âyinedâr'ı her gün okuyucu olarak kullanır, modelleri
  kendi okumasıyla karşılaştırır (hesaplarında model seçici var, `KAYIT.md` › A7). Yeni özellik eklenmez, süren işler etkilenmez, istisna S33. S30'un kapalı testinde yalnız testçilerin
  bildirdiği hatalar düzeltilir.
- **Kullanıcıdan beklenen:** Günlük notlar (Yön). S33.5 ve B26: master'a alma ve sohbetin yayını için onay.
  OpenRouter kredisi 3 $'ın altına inmeden yükleme (okuyucuların sohbeti de aynı krediden). Eklentiler: Claude'da Hadis'in ad değişikliği ("Hadith Library") kabul edilince haber: **dört listelemenin
  metni ve adresleri o gün topluca** girilir, sitedeki Hadis adı değişir (kullanıcının kararı, 2026-12-23).
  Instagram profil resmi hesaba yüklenir (`packaging/sosyal/profil-1080.png`, S28.6).
  S30: testçilerin görüşleri not edilir, sayı 12'nin altına düşmesin diye birkaç yedek davet. S31: Apple desteğinin cevabı bekleniyor (ödeme geçmedi, 2026-12-27), gelince buraya aktarılır. Beklemeden yapılabilir: Expo hesabı, iPhone'lu
  denemeci, Google Cloud'da iOS istemcisi (`docs/s31-ios.md`).
- **Tarihli hatırlatmalar:** 2027-01-06 Hadis'in adı hâlâ onaylanmadıysa Claude'daki öbür üç listeleme beklemeden güncellenir (öneri).
  2026-12-30 testçi sayısına bakılır, testçilere haftanın küçük görevi. 2027-01-10
  üretim erişimi başvurusu (12 kişi 2026-12-27'de tamamlandı, 14 gün; S30.8). 2027-01-10 günlük kullanım notları birlikte
  okunur. Aynı gün konuşulacaklar (öneri): okuyucuların modeli değişsin mi (günde 14 soruda ayda Helium ≈25 $, Sonnet ≈36 $, DeepSeek ≈1 $),
  DeepSeek kalırsa yedek uç (Pareto bugünkü sürümü, 1017'yi, artık sunmuyor, DeepInfra kesilirse sohbetin yedeği yok), `docs/a7-asamalar.md`'nin
  hangi aşamasının açılacağı (yeni kimlikle), sohbette tercümenin cevaptan Kaynaklar paneline taşınması ("Sonra"nın ilk maddesi).
- **Kendi kendine süren:** Yok.

| Sıra | Kimlik | İş | Eski adı |
|---:|---|---|---|
| 1 | S33 | Sohbette kaynak sıkı, yorum serbest: talimatın yorumu daraltan cümleleri yeniden yazılır | |
| 2 | S30 | Telefon uygulaması (Play Store): gerçek, yerel bir uygulama, API yapılı cevap biçimiyle | |
| 3 | S31 | iPhone uygulaması (App Store): önce TestFlight, Google ve Apple ile giriş | |

**S33. Sohbette kaynak sıkı, yorum serbest** (kullanıcının fikri ve kararı, 2026-12-28: 10 Ocak beklenmez). İki şey ayrılır. (1) Doğru
kaynağı bulmak ve ona dayanmak: Âyinedâr'ı Âyinedâr yapan budur, aynen kalır. (2) Yorumun yalnız kaynağın dediğiyle sınırlı
kalması: bırakılır. Model kaynaktan yola çıkıp yeni pencere açsın, başka açıdan baksın, yeni bir şey söylesin.
- **Bakılan:** 23 Aralık'ın özlü cevaplarından dördünde (G10, G19, G21, G22) modelin kendi sözü çoğunlukla sonda bir iki cümle ve metnin
  dediğini başka kelimelerle söylüyor. Claude Sonnet 5.6'nın iki cevabında da (G19, G22) öyle. Bunlar bilgi sorusuydu.
- **Değişecek dört yer** (`sohbet.py`, sebep oldukları denenmedi): `SHAPE_LIGHT` › firmness "Your reading explains what the text says and how it
  holds together", `SHAPE_LIGHT` › Your own reading "when the question invites it", Scope "only the works and the Qur'an", `SHORT_NOTE`.
  Yeni kural eklenmez, cümleler yeniden yazılır. MCP talimatı değişmez.
- **Kalan sınırlar:** esere, müellife, âyete ya da hadise söylemediği söz nispet edilmez, yorumun kime ait olduğu belli olur, fetva ve
  hadis hükmü verilmez, yorum "tefsir" diye anılmaz.
- **Dikkat:** nispet hatası artabilir. G19'da DeepSeek Lem'alar'ın sözünü "Kur'an'ın bu konudaki ölçüsü" diye verdi.
- **S33.1 Cümleler** (kullanıcıyla konuşuldu, 2026-12-28; `sohbet.FREE_SHAPE`, `SHORT_NOTE_FREE`, `kipler.VERSE_FREE`): izin dili, ödev ve örnek
  listesi yok, "yoksa zorlama". Model yorumunda genel bilgisini kendi sözü olarak kullanabilir, âyet, hadis, âlim görüşü, araştırma,
  istatistik ve alıntı ezberden verilmez. Okuyucunun itirazını dile getirebilir, müellifi notlamaz. `SOHBET_TALIMAT=serbest` ile açılır.
- **S33.2 Deneme** (2026-12-28): iki soru (Y10 hastalık, G22 namaz), Sonnet, Helium, Sol, DeepSeek, eski ve yeni
  istem, 16 cevap, 1,08 $. Adları gizli sayfa `lab.ayinedar.org/s33-istem.html` (`scripts/s33-yan-yana.py`), nispet denetiminin bulguları
  sayfada adlarla açılır (`data/interim/s33/bulgular.json`).
  **Kullanıcının okuması** (adlar gizli): 8 çiftin 4'ü eşit, 2'sinde yeni (Sol Y10, Helium G22 "yakın"), 2'sinde eski (DeepSeek'in ikisi, "A'da sık
  sık metnin söylediğini model tekrar söylemiş"). Nispet denetimindeki iki gerçek hata da yeni istemin DeepSeek cevabında (G22). Yani cümleleri
  gevşetmek yorumu belirgin açmadı, okuyucuların modelinde kötü geldi. Yeni istem yayına alınmadı. İki soru az, ikisi de yorumun dar geldiği gerçek soru değildi.
- **S33.3 Karar** (kullanıcı, 2026-12-28): istem değişmez, bugünkü kalır. Denenen istem kodda anahtarla durur
  (`SOHBET_TALIMAT=serbest`), sonuçları S33.2'de, akılda bulunsun diye.
- **S33.4 Niyet paragrafı** (kullanıcının fikri, 2026-12-28; `sohbet.INTENT`, `SOHBET_TALIMAT=niyet`): girişe görev olarak değil niyet olarak: "Bu sayfa şu inançla
  kuruldu: Kur'ân tükenmez bir deryadır, ona ve onu açıklayan eserlere her bakan yeni bir şey görebilir. Okuyucuya son sözü söylemek
  değil, kendisinin de bakabileceği bir pencere açmak isteriz. Bunu okuyucuya anlatman gerekmez, cevabından hissedilsin." Slogana kaçarsa çıkar.
  **Deneme** (2026-12-28): bugünkü istem ve yalnız bu paragraf eklenmiş hâli, Sonnet ve DeepSeek (kullanıcının seçimi),
  iki yeni soru (G3 sırât-ı müstakîm, Y12 şükür ile kanaat), 8 cevap, 0,51 $. Adları gizli sayfa
  `lab.ayinedar.org/s33-niyet.html`, bulgular `data/interim/s33/niyet-bulgular.json`. **Kullanıcının okuması:** belirgin
  fark yok, paragraf kalabilir.
- **S33.5 Karar ve denetim** (2026-12-28): kullanıcı S33.3'ten döndü: okumadaki fark küçüktü, yeni istem daha doğru bir yol. Ölçü baştan
  kondu: DeepSeek'te kaynağa yanlış söz söyletme belirgin artmazsa geçilir. 20 soru, bugünkü istem ve `serbest+niyet`, 40 cevap, 0,11 $,
  denetim adlar gizliyken. Sonuç: anlamı değişen söz 3 ve 4, yanlış esere ya da bölüme mal edilen söz 2 ve 2, ikisinde de 20
  cevabın 5'inde. Küçük kusur 2 ve 6. Yani belirgin artış yok, ama yeni istem lehine de bir işaret yok. Bulgular `data/interim/s33/yirmi-bulgular.json`,
  adlar `yirmi-anahtar.json`. Varsayılan artık `serbest+niyet` (`sohbet.TALIMAT`), dönüş `SOHBET_TALIMAT=hafif`. Yayında değil.
  DeepSeek'in istemden bağımsız olarak dört cevabın birinde kaynağı yanlış aktarması 10 Ocak'taki model kararına girer.

**S30. Telefon uygulaması (Play Store)** (kullanıcının kararı, 2026-12-18: önce "Sonra"nın başına yazıldı, aynı gün
A7'nin önüne alındı: kullanıcılar uygulamaya hemen alışmaya başlasın, kullanıcı sayısı artsın, arka planda Âyinedâr
büyüsün. Yön'deki "öne okuyucuya ulaşmak" kararıyla uyumlu.) İnsanlar Âyinedâr'ı Play Store'da arıyor, bulamayınca "öyle bir uygulama yok" diyor. Dindar çevre web uygulamasına aşina
değil, telefon uygulamalarını seviyor (yüzlerce ezan vakti, vecize, Risale okuma uygulaması). Ana ekrana ekleme
(PWA, S13.15.4) yetmiyor. İstenen web sayfasını telefona taşımak (TWA) değil, sağlam, akıcı, kullanıcı dostu gerçek
bir uygulama. Bu, 2026-11-25'in "mağaza ancak PWA yetmezse, ince kabukla" kararının yerine geçer.
**Konuşulan yol (karar değil):** React Native ve Expo (TypeScript): yerel bileşenler, harekeli Arapçayı telefonun
kendi yazı motoru dizer, tek koddan önce Android, sonra iOS, ekran hatası mağaza beklemeden düzelir.
**Sunucu:** sohbetin API'si (`api/sor`, `api/konusmalar`, `api/metin`, `api/paylas`, `api/paylasim/bildir`, `hesap`)
uygulamanın da arka yüzü olur. Gerekenler: sürümlü ve geriye uyumlu API (mağazadaki eski sürümler aylarca yaşar),
uygulamaya uygun giriş (telefonun Google girişi, oturum anahtarı), cevabın yerel çizimi (alıntı, Arapça, [1],
Kaynaklar, kaynağa dokununca bağlamıyla okuma). Cevabın biçimi baştan sözleşme olarak sabitlenir (S30.1), A7 onu
içeriden üretir.
**İlk sürüm:** soru ve cevap (Özlü · Ayrıntılı), kaynaktan bağlamla okuma, geçmiş, paylaşım, karanlık mod, yazı
boyutu, hesapsız soru, giriş ve hesap silme. **Sonraki sürümler:** çevrimdışı külliyat (metni uygulamada dağıtmak:
önce e-Risale ve risaleoku'ya haber), bildirim, widget, iOS (yıllık 99 $).
**Play Store şartları** (başlarken yeniden bakılır): bir kerelik 25 $ ve kimlik doğrulaması, yeni kişisel hesapta en
az 12 kişiyle 14 gün kapalı test, yapay zekâ cevabını uygulama içinden bildirme, hesabı uygulamadan ve web'den
silme, veri güvenliği formu, her yıl hedef Android sürümü. Mağazadaki ad sonradan zor değişir (ad ve alan adı
kesinleşti: Âyinedâr). Gizlilik sayfaları uygulamaya göre güncellenir.
- S30.1 **API yapılı cevap biçimiyle başlar** (2026-12-18): uygulama A7.6'yı beklemez. Sunucu bugünkü denetlenmiş
  cevabı (alıntıların kimliği denetimden sonra belli) bloklara çevirip gönderir: metin, alıntı, tercüme, Kaynaklar
  (yorum ayrı blok olmaz, kullanıcının kararı, 2026-12-23). Cevap biçimi baştan sözleşme olarak sabitlenir, uygulama ilk günden blokları yerel çizer. A7.6 ileride
  aynı biçimi sunucunun içinde kendi yoluyla üretir: uygulama değişmez, mağazadaki eski sürümler bozulmaz.
  **Yapıldı (2026-12-23, yayında `92a03d0`):** `bloklar.py`, `sohbet_v1.py`, sözleşmenin şeması
  `uygulama/api-v1.schema.json`. Ayrıntı `KAYIT.md` › S30.1. Uygulama yayımlanmadan gizlilik sayfaları
  bildirilen cevapları (`reports`) anmalı (S30.7).
- S30.2 **A7'nin ölçmesi kapalı test sırasında** (kullanıcının kararı, 2026-12-18): Play Store'un 12 kişiyle 14
  günlük kapalı testi doğal bekleme aralığı. Fotoğrafın kodu S30'a dokunmaz. Kullanıcının kendi sorularının
  inceleme altyapısı uygulamanın denemelerinde de kullanılır. S30 bitince A7'nin karar noktası için sayılar hazır.
- S30.3 **Yayından önce bütçe:** kullanıcı artınca model maliyeti artar, bugünkü sınırlara (kişi günde 10, servis
  günde 5 $, ayda 100 $) yeniden bakılır.
- S30.4 **Plan belgesi** (2026-12-23): `docs/s30-uygulama-plani.md`, kullanıcının kararları sonunda. Adım sırası:
  S30.1 API, S30.5 prototip (kullanıcının telefonunda, Arapça dizgi burada sınanır), S30.6 ilk sürüm, S30.7 mağaza
  hazırlığı, S30.8 kapalı test ve yayın.
- S30.5 **Prototip yapıldı** (2026-12-23): `uygulama/`, kullanıcı telefonunda denedi, Arapça rahat okunuyor, çerçeve
  kesinleşti (React Native, Expo). Ayrıntı `KAYIT.md` › S30.5.
- S30.6 **İlk sürümün ekranları yapıldı** (2026-12-23, paket 0.2.0, arayüzü 0.3.0'da siteye benzetildi): giriş, konuşmalar,
  paylaşma, geri bildirim, bildirme, ayarlar. Kullanıcı 0.3.0'ı denedi: "çok daha iyi", ufak arayüz istekleri
  ileride gelebilir. Ayrıntı `KAYIT.md` › S30.6. S30.7'ye kalan: Google girişi için Google Cloud'da Android istemcisi (paket adı ve
  mağaza imzasının parmak izi), gizlilik sayfasına telefonda duran son konuşma ve paylaşım anahtarları.
- S30.7 **Mağaza hazırlığı** (2026-12-23, sürüyor). Hazır: yükleme anahtarı (`~/Android/ayinedar-imza/`, depoda değil), imzalı
  paket (`uygulama-derle.sh magaza`), mağaza metni, görseller (`packaging/play/`), formların cevapları
  (`docs/s30-magaza.md`), gizlilik ve şartlar sayfalarının uygulama bölümü. Kullanıcı onayladı, yayında. Play Console hesabı
  onaylandı, uygulamanın adı şimdilik "Âyinedâr" (herkese açılırken yeniden bakılır). Formlar ve
  mağaza sayfası dolduruldu, inceleme hesabı açıldı. Bütçe
  gerçek kullanımla hesaplandı (plan belgesi), öneri: sınırlar şimdilik değişmesin.
  **Google girişi çözüldü** (2026-12-23): Play'in üç imza anahtarı var, üçü de Google Cloud'da kayıtlı olmalı, üçüncüsü eksikti.
  Ayrıntı `docs/s30-magaza.md` › "Google Cloud".
- S30.8 **Kapalı test** (2026-12-23, yayında): 0.4.1, Alpha kanalı, testçiler Google Grubu'ndan. Davetler
  gidiyor, ilk gün 3 kişi katıldı. Başvurunun şartı 12 kişinin 14 gün kesintisiz kayıtlı kalması. Ayrıntı `docs/s30-magaza.md` ›
  "Kapalı test". A7'nin ölçmesi bu sırada (S30.2).
- S30.9 **İngilizce arayüz** (kullanıcının kararı, 2026-12-23: "sonra"dan öne alındı, herkese açılmadan önce mağazanın varsayılan
  dili İngilizce olsun diye). Yapıldı, sürüm 0.4.0: dil telefondan (Türkçe değilse İngilizce), Ayarlar'dan değişir. Sunucu
  tarafı yayında. Kalan: mağazaya İngilizce sayfa, açılıştan önce varsayılan dilin çevrilmesi. Ayrıntı `KAYIT.md` › S30.9.
- S30.10 iOS ayrı iş oldu: S31.
- S30.11 **Uygulamanın yeni sürümü** (2026-12-28, S32'den kaldı): alıntı kartının kıvrık köşesi ve geri bildirimi sonradan
  değiştirme kodda hazır, paketi derlenmedi (testçilerdeki 0.4.1). Tek başına sürüm çıkarmaz, testçilerin bildirdiği ilk
  düzeltmeyle birlikte gider. Düzeltme gerekmezse 2027-01-10'daki üretim başvurusundan önce yeniden bakılır. Paketten önce:
  `version` ve `versionCode` artar, tip denetimi, kartın sade hâli telefonda denenir, giriş de denenir (paket S31'in iPhone
  hazırlığındaki ortak kodu da taşır). Ayrıntı `KAYIT.md` › S32.
- **Büyüklük:** A7'den küçük ama birkaç haftalık iş (uygulama, giriş, sürümlü API, hesap silme ve bildirme, gizlilik
  sayfaları, veri güvenliği formu, mağaza süreci).

**S31. iPhone uygulaması (App Store)** (2026-12-27, kullanıcının isteği: talep çok, en az 10 kullanıcı hazır). Plan
`docs/s31-ios.md`. Google girişi iPhone'da da olur, kural 4.8 için yanına Apple ile giriş gelir (kullanıcının kararı, 2026-12-27).
- S31.1 **Apple Developer başvurusu: ödemede takıldı, iş duruyor.** Apple hesabı açıldı, web'de ödeme onayı alınamadı, uygulamadan
  başvuru bu hesapta kapalı. Kullanıcı Apple desteğine yazdı (2026-12-27), cevap gelene kadar beklenir (denenenler `docs/s31-ios.md`).
- S31.2 **Uygulamanın iPhone'a hazırlanması:** kod yazıldı (2026-12-27), gerçek iPhone'da denenmedi.
- S31.3 **Giriş** (Google ve Apple): kod yazıldı (2026-12-27), anahtarlar gelene kadar kapalı. Gizlilik sayfasının iPhone satırları taslak,
  kullanıcı okur, ilk TestFlight'tan önce yayımlanır (`docs/s31-ios.md`).
- S31.4 **İlk derleme ve TestFlight** (hesap açılınca, Expo'nun bulutunda), gerçek iPhone'da deneme.
- S31.5 **App Store:** metin, görseller, formlar, inceleme.

## Bekleyen (başkasının cevabı)

| Kimlik | İş | Kimde | Eski adı |
|---|---|---|---|
| HA4 | Hadis Veritabanı (hadisveritabani.info, Meridyen Derneği): hadisler, onaylı Türkçe tercümeler ve rical bilgileri için izin e-postası gönderildi (2026-12-02; `docs/hadisveritabani-izin-epostasi.md`). Sitenin kullanım koşulları otomatik veri çekmeyi "izinsiz" olarak yasaklıyor: izin gelmeden veri alınmaz, gelince de yol (dosya ya da çekme) cevaba göre. İzin gelirse `docs/izinler.md`, eşleme ve tercüme katmanı (HA4 dondurulandan çıkar) | Meridyen Derneği | |
| E6.1 | Elmalılı: Türkiye Yazma Eserler Kurumu'na izin e-postası gönderildi (2026-11-23; `docs/yek-izin-epostasi.md`): Hak Dini Kur'an Dili neşrinin (haz. Köksal, Kaya) ticari olmayan kullanımının yazılı teyidi ve dijital dosyası. İzin gelirse `docs/izinler.md`'ye, neşir C adayı olur; gelmezse yedek yol A (archive.org Mürşit metni). Birkaç hafta cevap yoksa telefon (0212 514 46 35, dahili 281–282) | Türkiye Yazma Eserler Kurumu | |

Kapananlar (2026-11-12): E4 Kızıl İcaz'ın Türkçesi (gerek yok, `KAYIT.md` › "Biten işler"); Diyanet (izin yok, orada); Osmanlıcanın
kaynağı (A2'nin ön şartı değil).

## Sonra (sırası belli değil; sıraya girince kimlik alır)

"Sonra" 2026-11-22'de baştan gözden geçirildi (kullanıcının kararı: her iş tek tek; sıraya girenler "Sıradaki"nde,
fikir olanlar "Fikirler"de, gereği kalmayanlar "Dondurulan"da). Kalanlar:

- **Sohbette tercüme cevaptan Kaynaklar paneline** (kullanıcının fikri, 2026-12-28, 10 Ocak 2027'de ele alınır): model her
  alıntıdan sonra tercüme yazmaz, okuyucu isterse kaynağın Türkçesini açar. Amaç: cevap sadeleşir, cevapla tercüme
  ayrılır, okuyucu neyi okuyacağını seçer, panel ve çeviri daha çok kullanılır. **Karar (kullanıcı, 2026-12-28): tercüme
  alıntının altında değil, panelde açılır.** Yalnız sohbet için, eklentilerde panel yok, MCP talimatı değişmez.
  - **Bakılan (2026-12-28):** son dört ölçümde "Yapay zekâ tercümesi" satırları cevap metninin %12–16'sı, bazı hadis
    sorularında %30'un üstünde. Cevaptaki tercümede hata var (kürsî sorusu: `بين يدي العرش` "arşın iki eli önünde"
    olmuş), paneldeki çeviri yalnız bu işe ayrılmış ve bağlamı görüyor (`tercume.py`). Para kazancı önemsiz (soru başı ≈0,3 sent).
  - **Öneri (karar değil):** (1) model alıntıdan önce ne dendiğini kendi cümlesiyle, tırnaksız ve sahibinin adıyla
    söyler, cevap Arapça okunmadan da anlaşılır. (2) Alıntının altında küçük bir "Türkçesi": tek dokunuşla panel açılır,
    vurgulu yerin çevirisi kendiliğinden başlar (bugün iki adım). (3) Vakıf meali ve nâşirin meali yerinde kalır.
  - **Önce çözülecekler:** günlük çeviri hakkı (hesapsız 12, hesaplı 60 cümle) az gelir. Uygulamada panel çevirisi yok.
    Panel cümlenin tamamını çeviriyor, alıntı bazen uzun cümlenin küçük bir parçası. İngilizce sayfada Türkçe alıntılar da
    aynı durumda. Hadis sorusunda cevap çoğu zaman hadisin mânâsıdır, model onu damgasız tercüme edebilir. Paylaşılan ve
    kopyalanan cevapta tercüme kalmaz.
  - **10 Ocak'a kadar gözlem:** kullanıcı Arapça alıntılarda tercümeyi okuyor mu, satır olmasaydı dokunur muydu. Sonra iki
    hâl aynı sorularda yan yana konur, hükmü kullanıcının okuması verir.
- **Risale sayfasının İngilizce örnek konuşması** (S13.20'den, 2026-12-13): genel sayfanınki yayında.
  `ornek-konusma-en.json` yalnız `SOHBET_GENEL` kapanırsa gerekir: `sohbet ornek --dil en --soru …`.

- **Instagram gönderi (4:5) ve hikâye (9:16) şablonları** (S28.6'dan, kullanıcının kararı 2026-12-12): hesaptan
  düzenli paylaşım yapılmaya karar verilirse (Yenilikler yazısı, sohbetten bir cevap). Renk ve yazı tipleri
  `tasarim/`'den, düzen paylaşım kartlarındaki gibi (`scripts/paylasim-*.html`). S24'ün alıntı kartı sohbetten
  kaldırıldı (B22 (7)), çizimi gerekirse `eab8327`'deki `sohbet.js` (`drawCard`).

- E8 **Külliyatın Arapça tercümesi** (kullanıcının kararı, 2026-12-11: Sıradaki'nden "Sonra"ya alındı, kimliği
  kalır; kararları 2026-11-23; izin `docs/izinler.md`, geçmişi `KAYIT.md`; Sözler'e e-posta şimdilik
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
  - Sonra (ayrı iş): sitenin, proje talimatının ve dizin metinlerinin Arapçası. Sohbetin Arapça arayüzü de burada
    (S13.20'den ayrıldı, kullanıcının kararı 2026-12-13): sağdan sola düzen, E8.6'nın Arapça okuyan ehil denetçisi
    sınar. Kur'ân hattı arayüzün diline bağlanır: Arapça arayüzde varsayılan Medine Mushafı, Türkçede Türk hattı;
    seçim gerekirse o zaman (sohbetin Kaynaklar paneli ve cevaptaki âyet bloğu; B9'dan, kullanıcının kararı
    2026-12-02: Türkçe okuyucunun çoğu Türk hattıyla okur, Medine hattına ihtiyacı olan Arapça okuyucu bununla gelir).
  Model çağrısı yok (Voyage hariç): Pro'da yürür.
- **İbn Kesîr'in Sîre'sinde cümle sanılan 13 başlık** (B20'den, K13.2 ve K9.3 b; kullanıcının kararı 2026-12-13:
  turlardan bağımsız veri hatası). `sire-ibn-kesir/56`'da önceki paragrafın cümlesi başlık olmuş, Hudeybiye'nin 380
  parçası onun altında. Uhud gibi büyük bölümler başlıksız. Başlık ağacı değişir, eski kimlikler takma adla.
- **Elmalılı'da birim sınırı kayması** (B20'den, B18.2 (D)'de görüldü; kullanıcının kararı 2026-12-13). Bazı
  yerlerde birimin âyet aralığı kaymış (Mâide'nin girişi, `elmalili/11/102-107`). Önce yaygınlığı sayılır.
- **Buhârî'nin ilk hadisinin künyesi** (B19'un K5.2'si; kullanıcının kararı, 2026-12-11: "Sonra"ya). `bukhari/1`
  kısaltılmış rivayet ("إلى الله ورسوله" yok), en yakın üyeyle ortak dizi %47, eşik 0,6, künyesiz kalıyor. Çözüm
  kapsama eşiği ya da "kısım" kuralı, ikisi de bütün künyeleri etkiler. Ayrıntı `KAYIT.md` › B19.
- **Modların özellikleri Otomatik'te** (kullanıcının kararı, 2026-12-11: mantıklı, üstüne daha çok düşünülecek;
  aklımızda bulunsun). Kullanıcı modları kullanmıyor, yalnız Otomatik ve Risale-i Nur'dan. Otomatik kural eşleşince
  aynı modu çalıştırıyor (`yonlendirici.py`); kaybolan, devam sorularında ve kuralın yakalamadığı sorularda (sûre
  numarasız anılan âyet, "hadis mi" demeden sorulan söz) modların ekleri. Öneri: cevapta âyet ya da hadis geçince
  "Âyetin geçtiği yerler" ve "Sözün geçtiği yerler" listeleri kendiliğinden, kapalı (veritabanından, model
  maliyeti yok); âyet bloğunun altında "Tefsirlerde oku", hadisin altında "Rivayetleri gör" düğmeleri o modda
  sorar; menüde Otomatik, Risale-i Nur'dan ve Konu taraması kalabilir.
- **S13.19.4 Defter: alıntıyı kişisel deftere kaydetmek** ve **S13.19.5 Okuma platformuyla bağ** ("bu bölüm
  hakkında sor"; kullanıcının kararı, 2026-12-11: sıradan çıktı).
- **D18 sıradan çıktı** (kullanıcının kararı, 2026-12-11: kullanıcının fıkıh sorularına cevaplar iyi). Plan aynen:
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
    - (4) **"Evet ya da hayır de" baskısı** (B20 K1.1, kullanıcının kararı 2026-12-07: hüküm meselesiyle birlikte
      burada konuşulur). DeepSeek hadiste (TH03, "Hayır — söz uydurma değil.") ve kelâmda (YS08, "'kün' gerçek bir söz
      mü?" → "Hayır") cevaba hüküm kelimesiyle başladı, fıkıhta (FK07) başlamadı, müftüye yönlendirdi. Kanıt ve öneri
      `data/interim/b20/gece-20261207/kararlar.md` › K1.1 (öneri: kural yığılmasın, gerekirse hadis ve akideyi birlikte
      kapsayan tek cümle).
- **Ana ciltlerdeki tekrar metinler** (kullanıcının kararı, 2026-12-06: şimdilik kalır; B18.3 K20.1 d'den): aynı metin
  birden çok ana ciltte duruyor ve birbirini bilmiyor (Onaltıncı Mektûb'un Zeyli `mektubat/16/zeyl`,
  `sualar/14/zeyl` ve Tarihçe'deki `…/mektub-16/zeyl`, 107–109 cümle). Mecmualar ana cilde eşleniyor, ana ciltlerin
  kendi aralarındaki tekrarlar eşlenmiyor.

- **Taslak hattının Bakara'dan sonrası** (hat 2026-12-23'te donduruldu, betikler `scripts/taslak/`, B23) (kullanıcının kararı, 2026-12-01: hat geliştirilir; odak şimdilik Âyinedâr'da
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
  dizin başvuruları (S4.1, S4.3, S4.7) sonuçlanınca, incelemedeki başvurular değişmesin diye). **2026-12-23'te başladı**
  (kullanıcının kararı: önce OpenAI, sonra Claude): dört ChatGPT paketi ve Claude eklentisi 1.1.0 aynı gün onaylandı ve yayında, site ve destek adresi
  yayında (`c5b0a08`), sunucu bilgisindeki adres sıradaki kod yayınıyla gider, adımlar `docs/s4-dizin-basvurulari.md` §10. Kalan: Claude'daki dört listeleme, paylaşım resmi, sayfalardaki görünen ad,
  301 kararı (yeni listelemeler onaylanınca). `count_places` ve `get_lemma` herkese açılmaz (A5.6 kapandı, `KAYIT.md`). Bütün liste:
  - Dizinlerdeki yayıncı adı "Nur Hadimleri" ve Claude eklentisinin genel adı "Risale-i Nur Library" "Âyinedâr" olur
    (K4).
  - Destek adresi `destek@risalemcp.com` yerine `destek@ayinedar.org`: eklenti sayfalarının alt bilgisi
    (`site-uret.py` `FOOTER`, `FOOTER_EN`), sayfaların ve politikaların içindeki ≈30 yer, Claude eklenti paketi
    (`plugin.json`, `marketplace.json`), dizin başvurularının metinleri.
  - Claude eklenti paketinin adresleri `connect.`'e: `plugin.json`'daki ana sayfa, belge, destek, gizlilik ve şartlar,
    `README.md` (`scripts/claude-plugin.py build`, `version` artar, yeniden taranır).
  - Claude eklentisinin üç metni, "Hadith Library" ad değişikliğinin sürümüyle birlikte (kullanıcının onayı, 2026-12-23,
    ayrı sürüm çıkarılmaz), `packaging/claude-plugin/instructions.md`: satır 27 tercüme etiketi `labelled "Yapay zekâ
    tercümesi:" in Turkish ("AI translation:" in English)`, satır 4 `Use both if needed, and search again when the first
    results do not answer the question.` (`topic-survey`'deki "Search more than once" kalır), satır 21 `Answer the
    question directly, at the length it needs` (cümlenin devamı kalır).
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

2026-12-12 (kullanıcının kararı):
- **S25 Ana ekrana ekleme rehberi** (ikinci ziyarette öneri, cihaza göre resimli adımlar, ana ekrandan açılışın
  sayılması): özü sohbette zaten var. Ayarlar › Görünüm'deki kutu Android'de tarayıcının ekleme penceresini açar,
  iPhone'da Paylaş › Ana Ekrana Ekle yolunu söyler, ana ekrandan açılınca gizlenir (S13.15.4). Uygulama içi
  tarayıcıda "tarayıcıda açın" şeridi S24'le geldi. Kendiliğinden çıkan öneri tanıtım bildirimi ve şeridin yanında
  bir pencere daha olurdu, resimli adımlar tarayıcılar değiştikçe eskir ve S28 görselleri baştan ele alacak. Ana
  ekrandan açılış sayacı da eklenmedi.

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

2026-11-09 (kullanıcının kararı; gerekçesi `KAYIT.md` › "Yönün eski kararları"):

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

- **Hız için barındırıcı değiştirmek** (2026-12-12; kullanıcının kararı: fikirlerde dursun): ayrıntılı cevap ≈68 sn,
  sürenin %89'u model. Aynı model (DeepSeek V4.1 Flash) OpenRouter'da başka barındırıcılarda daha hızlı olabilir;
  şart ABD ve metni saklamamak. Model ve talimat aynı kalır, kalite değişmez. Önce turun süresi "başlamayı bekleme"
  ve "yazma hızı" diye ayrılıp barındırıcılar aynı sorularla karşılaştırılır. Barındırıcı değişirse gizlilik
  sayfaları değişir (`saglayici.py`).

- **Kaynak sahiplerinden bağlantı** (2026-12-11; kullanıcı düşünecek): e-Risale ve risaleoku izin verdi; onlardan
  "Âyinedâr'a sorun" gibi bir bağlantı istemek hedef kitleye en doğrudan yol olabilir. Dışarıya istek, karar
  kullanıcının.

- **Dershaneler, hocalar ve kısa videolar** (2026-12-11; aklımızda bulunsun, içerik üretimi ayrıca konuşulacak):
  ders yapanlara ders planı özelliği, Instagram için 30 saniyelik ekran kaydı videoları (bir soru, cevap ve kaynak).

- **Seçilmiş örnek cevap sayfaları arama motoruna açık** (2026-12-11; kullanıcının kararı: şimdilik gerek yok).
  Paylaşılan cevaplar bilerek kapalı (`noindex`); seçilmiş, denetlenmiş gerçek cevaplar Google'dan ziyaretçi
  getirebilir.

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
  uygulaması teknik olarak mümkün; eksikleri hesap (OAuth kodu silindi, son hâli git'te `1e8e0d5`), ödeme, arayüz, kötüye kullanım sınırı, KVKK,
  API maliyeti (altın soru çalıştırmalarından ölçülebilir: M6'da soru başına ≈0,31 $). Asıl engel izinler: risaleoku
  "kazanç olmaması", OpenITI CC BY-NC-SA, Tanzil'in Diyanet mealleri ticari olmayan kullanım; ücretli üyelik bunlarla
  çatışır, önce her kaynaktan yeni izin gerekir. Öneri: düşünülecekse ücretsiz ve bağış destekli, kaynaklara sorarak.
  **2026-11-25: S12 oldu** (ücretsiz sohbet sayfası, model eğitimi yok; `KAYIT.md` › "Biten işler").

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
