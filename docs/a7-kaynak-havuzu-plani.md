# A7 Kaynak havuzunun mimarisi

> **2026-12-23:** bu belge fikir deposudur. İşlerin ayrı aşamalara bölünmüş hâli (öneri) `docs/a7-asamalar.md`'dedir.

Durum ve sıra `PLANLAR.md` › A7'dedir. Bu belge ayrıntıdır. **Son hâl: 2026-12-18** (kullanıcı onayladı). Sıra
aşağıda "Sıra (son hâl)": bütünü tek proje değil, ölçüye bağlı basamaklar.

## Vizyon (kullanıcının sözüyle, 2026-12-18)

Âyinedâr bu alanın ("sektörün") standardı olmalı. Arkada yüzlerce kitaplık bir kütüphane var, sohbet yalnız bu
kütüphanenin arayüzü: okuyucu bunu hissetmeli. Herhangi bir dinî soru, herhangi bir dilde sorulduğunda cevabı hemen
veremese bile söyleyecek ve okuyana bir şey katacak bir cevabı olmalı. Bütün dünya insanlarına hitap etmeli:

- İslâm'ı bilmeyen ve öğrenmek isteyen burada öğrenebilmeli.
- Günlük hayatında fıkıh sorusu soran Müslüman cevabını hemen alabilmeli.
- İslâmî konularda ciddi araştırma yapan burada araştırabilmeli, kıymetli bulgular elde edebilmeli.

Dinî konularda bilgiyi doğrudan kaynaktan almanın önemi insanların nazarında vurgulanmalı: Âyinedâr'ı ayıran ve
kıymetli kılan budur.

**Kaynak konusunda sıfır hata.** Cevaplar değişebilir, sonuçta bu bir yapay zekâ modeli. Ama bir şey varsa onu doğru
göstermeli, yoksa yok demeli. Modelin kendi hataları sıfıra indirilemez, yapay zekânın hata yapabildiği malum,
teknoloji geliştikçe sıfıra yaklaşır.

### Bu vizyondan çıkan iki ayrım

1. **Kaynak hatası ile model hatası ayrıdır.** Kaynak hatası sistemin sorumluluğudur ve sıfır olmalıdır: yanlış söz,
   yanlış adres, yanlış sahip, okunmamış yerden alıntı, ikincil metni müellife mal etmek, **var olanı "yok" demek**.
   Model hatası (yanlış yorum, eksik özet) sıfırlanamaz, azaltılır ve okuyucuya açıkça söylenir.
2. **"Bulunamadı" ile "yok" ayrıdır.** Örnek (2026-12-18): Risale'de İmam Şâfiî'ye nispet edilen "Haram nazar, nisyan
   verir" sözü (`kastamonu-lahikasi/1-105-mektuplar/86/c016`) kütüphanelerde bulunamadı sanılıyordu. Oysa
   Kastalânî'nin el-Mevâhib'inde İmam Şâfiî'ye nispetle meşhur beyit duruyor: "شكوت إلى وكيع سوء حفظى ... فأرشدنى إلى
   ترك المعاصى" (`mevahib/9/1/c042..c043`). Beyit günahı genel olarak anar, "nazar"ı anmaz: aynı söz değil, yakın
   kaynağı. Kaynak kütüphanedeydi, eksik olan **köprüydü**: Türkçe bir ifadeden Arapça bir beyte giden yol. Yani
   "bulunamadı" çoğu zaman "kütüphanede yok" değil, "köprü kurulamadı" demektir. Var olanı bulamamak da kaynak
   hatasıdır. Okuyucuya da hiçbir zaman "yok" denmez, "bu kütüphanelerde bulamadım" denir.

## İlke

**Model kaynak seçmez, ihtiyacını söyler.** Havuz büyürken modelin gördüğü şey büyümez: araç sayısı, aday sayısı,
bağlamın boyu. Bağlar (âyet, hadis) taşıyıcı değildir, soruların azında işe yarar (kullanıcı). Köklü değişikliğe açık
(kullanıcı). Modüller birbirinden olabildiğince bağımsızdır, her biri tek başına denenir, tek başına değer verir,
kendi ölçüsüyle girer ya da bırakılır.

## Kök sorun: huni (2026-12-18)

Bugün bulmanın neredeyse bütün yükü modelde: model sorguyu kendisi yazar, arama tek geçişte ilk 10–20 sonucu verir,
model bu kısa listeden neyi okuyacağına sonuç parçalarına bakarak karar verir. Doğru yer önce aramadan geçemez,
geçerse sıralamada gömülür, öne çıkarsa okunmaz. Her aşama kendi kaybını öncekinin üstüne ekler. Bulmanın gücü
modelin o an yazdığı sorguya bağlıdır, ilk 20'nin dışı model için yoktur, okunmayan aday için "neden" kaydı yoktur:
kayıp hem büyük hem görünmez. Tek tek köprüler (yamalar) deliği kapatır, huniyi değiştirmez (kullanıcı: "var ama
bulamama"nın onlarca örneği bulunur, köklü ve modüler bir yapı gerekir).

## Yedi modül (kullanıcı onayladı, 2026-12-18)

Kimlikler değişmez. A7.2 "kartlar"dan "fihrist"e genişledi, A7.12 bulma hattı, A7.13 veri güvencesi, A7.14 cevap
tarafı yeni. İlk beşi bulma ve alıntı güvencesini çözer, son ikisi dürüst değerlendirmede görülen açıklardan çıktı
(aşağıda "Dürüst değerlendirme").

| Modül | Kimlikler | Özü |
|---|---|---|
| Ölçü | A7.0 | Test setleri, kayıp muhasebesi, hatanın yeri |
| Fihrist | A7.2 | Anlamayı kurulumda bir kez yapmak |
| Bulma hattı | A7.12 (içinde A7.11, A7.4, A7.3) | Anlama › toplama › eleme › okuma |
| Güvence | A7.6, A7.7 | Kaynakta sıfır hata |
| Genişlik | A7.1, A7.10, A7.5, A7.8 | Yüzlerce kaynak, model karışmadan |
| Veri güvencesi | A7.13 | Kütüphanenin kendisinin doğruluğu, kaynak başına güven derecesi |
| Cevap tarafı | A7.14 | Okuyucu profili, süre bütçesi, dil |

Bakım: A7.9 kural kaydı.

### 1. Ölçü: A7.0 (önce)

Bütün modüllerin karşılaştırılacağı zemin. Ölçü kullanıcının yan yana okumasıdır, sayılar yardımcıdır.

- **Sabit soru seti:** B16 turları ve altın sorulardan, soru türlerine ve üç okuyucuya yayılmış. Bugünkü sohbetin
  cevapları, maliyeti, süresi (ayrıntılı cevap ≈68 sn), araç çağrısı sayısı.
- **Kayıp muhasebesi** (kök sorunun aracı): doğru cevabı belli her test sorusu için hat her aşamada ne düşürdüğünü
  kaydeder. Doğru yer hiçbir yoldan gelmedi mi, elemede mi kesildi, okuyucu "ilgisiz" mi dedi, ana modele ulaşıp
  kullanılmadı mı? "Var ama bulamama"nın örnekleri tesadüfen değil rapor olarak çıkar. Her yolun ve her aşamanın
  katkısı sayıyla görünür, katkısı olmayan kalkar. Önce bugünkü sisteme kurulur.
- **Hatanın yeri:** arama kaçırdı (doğru yer sonuçlara hiç girmedi), sıralama gömdü (girdi ama aşağıda kaldı), model
  kaçırdı (önündeydi, okumadı ya da kullanmadı), kütüphanede yok. Ayrılmazsa yanlış şey düzeltilir.
- **Test setleri** (elle etiketlemeden doğru cevabı belli olanlar, kullanıcı onayladı):

  | Set | Doğru cevap nereden belli | Neyi ölçer |
  |---|---|---|
  | Paralel metinler | İşârât, Mesnevî, Ta'likat, Hutbe: Arapça ve Türkçenin bölüm kimlikleri paralel. Türkçe cümleyle aranır, Arapçadaki karşılık bölüm bulunmalı | Dil köprüsü. Binlerce madde, bedava |
  | Yeniden ifade | Model bir pasajı aslının kelimelerini kullanmadan günümüz Türkçesiyle, İngilizceyle ya da soru olarak yazar, arama aslını bulmalı | Anlamsal aramanın kendisi, her kütüphanede ve dilde |
  | Risale'nin nakilleri (kaçırma ölçüsü) | Hadis eşleşmelerinde bulunmuş olanlar hazır (`hadith_support`). Âlim sözleri ve beyitler için küçük elle set: Şâfiî örneği ve kullanıcının günlük kullanımda kaçırdıkları | Nakil köprüsü. Hangi kitabın önce ekleneceğini de gösterir |
  | Risale'nin göndermeleri | "Tafsilen şurada izah edilmiştir" yerlerinin hedefi veride (`points_to`) | Konu aramasının hedefi bulması |
  | Soru türleri | Kavram, temsil, dağınık cevap, günlük fıkıh (mezhebiyle), başka dilde soru: her türden küçük set | Kaçırma haritasının her satırı |
  | Negatif set | Kütüphanede olmadığı bilinen sözler | Ters hata: yakın bir metin "kaynağı budur" diye sunuluyor mu |

  Kaçırmak bir hata, yakın bir metni kaynak diye göstermek daha büyük bir hata: negatif set sıfır hata vizyonunun
  öbür yüzü.
- **"Kafası karışmıyor" testleri:** gürültü testi (havuza soruyla ilgisiz ya da ikincil gerçek metinler eklenir,
  cevabın dayandığı asıl yerler değişmemeli), tuzak soruları (ikincil bir kaynağın cazip, hazır cevabı olan sorular:
  asıl metin yine önde mi, ikincil olan müellife mal ediliyor mu).
- **Ölçülenler:** doğru yer ilk 10'da ve ilk 50'de mi (kütüphaneye, dile, soru türüne göre ayrı), uçtan uca hatanın
  katmanı.
- **Tek ölçü düzeneği:** bugünkü altı değerlendirme aracı (`golden`, `search_eval`, `tool_snapshot`, `okuma_olc`,
  `hadis_eval`, B16 turları) tek soru biçimi ve tek koşucuda birleşir.
- **Gerçek soruların sesi: kullanıcının kendi hesapları** (kullanıcının kararı, 2026-12-18). Yapay setler gerçek
  sorulardan kolaydır, gerçek kayıplar gerçek sorularda olur. Gerçek soruları kullanıcı kendisi sorar. Altyapı:
  kullanıcının hesaplarından (`RAPOR_HARIC`, S29) sorulan sorular soru, cevap ve bütün ayrıntılarıyla (araç
  çağrıları ve sonuçları, okunan yerler, bulma hattının aşamaları ve kayıpları, süre, maliyet, doğrulama) kendiliğinden
  incelemeye gelir. Okuyucuların konuşmaları okunmaz, değişmez. Kullanıcının hesapsız soruları ayrılamaz: incelenecek
  sorular hesaplı sorulur. Gizliliği koruyan öbür iki yol (okuyuculardan içeriksiz kayıp sayıları, okuyucunun izniyle
  soru paylaşımı) **şimdilik yok** (kullanıcının kararı, 2026-12-18).
- **Ehil okuyucular:** yüzlerce kaynak ve ihtisas isteyen alanlarda (fıkıh, hadis) tek kişinin okuması darboğaz.
  Bir mezhebin görüşünün yanlış aktarılmasını ancak ehli görür. Alan başına davetli okuyucular ölçüye katılır (davet
  altyapısı lab'da). Bu dondurulan denetçi ve heyet akışı değildir: bağ kurmazlar, ölçüye katılırlar. Ne zaman ve
  kimle: kullanıcının kararı.
- **İlk somut iş** (kullanıcı onayladı): paralel metinler ve yeniden ifade setleriyle bugünkü aramanın fotoğrafı,
  kayıp muhasebesiyle birlikte.

### 2. Fihrist: A7.2

Klasik kütüphanelerin fihristi ve mu'cemi gibi. Her bölüm için kurulumda bir kez:

- **Cevapladığı sorular** bugünkü dille. Okuyucunun sorusu eski dilli metinle değil bu sorularla karşılaştırılır:
  soru soruyla karşılaşınca dil farkı büyük ölçüde kapanır. Temsiller için özellikle ("Dünya geçici mi?" misafirhane
  temsilinin sorularına denk gelir).
- **Kavramları** üç dilde: bugünkü Türkçe, Risale'nin terimi, Arapça (kavram köprüsü: "depresyon", "ümitsizlik" →
  ye's, kunût → يأس, قنوط). Külliyatta sayılarak doğrulanır.
- **Naklettiği sözler ve bulunmuş kaynakları** (A7.11'in önceden kurulan köprüleri, bugünkü hadis eşleşmeleri gibi
  kanıtıyla).
- **Kartı:** neyi işler, temsilse ne öğretir.

Fihrist yalnız bulmak içindir: metin diye gösterilmez, alıntılanmaz, atıf almaz, model damgalıdır. Bölümün metni
değişirse yalnız onun kaydı yeniden üretilir (bugünkü vektörler gibi, bölüm metninin özetiyle). Önce Risale.

### 3. Bulma hattı: A7.12

Model bulmanın yükünü taşımaz, ihtiyacını söyler. Dört aşama, her biri tek başına değiştirilir ve ölçülür:

1. **Anlama.** Soru yapılı bir arama planına döner: soru türü, kavramlar, diller, sözün muhtemel aslı (hipotez
   köprüsü), geçen adlar, okuyucunun mezhebi. Tek ucuz model çağrısı, açık durumlarda kural.
2. **Toplama: birçok yol, paralel.** Her yol aynı arayüzde bir modül: plan girer, aday çıkar (kimlik, yol, skor).
   Yeni yol öbürlerine dokunmaz, bulma gücü yolların toplamıdır, birden çok yoldan gelen yer güçlü işarettir. Yollar:
   kelime araması, her kütüphaneye kendi dilinde anlamsal arama, fihristin soruları ve kavramları, hipotezler, ad
   çapası ve pencere araması, göndermeler ve bağlar, başlık ağacında gezinme.
3. **Eleme ve sıralama** (A7.4'ün işçi fikri bu aşamadır). Adaylar birleşir, tekrarlar çıkar, eser, mezhep ve katman
   çeşitliliği kotayla korunur. İlk 30–50 aday tek tek okunur: ucuz bir okuyucu her aday için paralel olarak "ilgili
   mi, hangi kısmı" kararı verir. "Önüne düştü ama okumadı" modelin dikkatine kalmaz. Program işçi de denenir
   (kullanıcının kararı): adımların çoğu model çağırmayan programdır, model okuyucu yalnız hüküm gereken yerde.
4. **Okuma ve yazma.** Ana model elenmiş, sınırlı bir dosya alır: nerelere bakıldığı, kaç adayın neden elendiği de
   yazar. Gerekirse derine iner (A7.3'ün az ve sabit araçlarıyla: katalog, ara, oku, ilgili, atıf).

**A7.11 Köprü ve "bulamadım"ın dürüstlüğü** (kullanıcı yedi parçayı onayladı) hattın içine dağılır:

1. Hipotez köprüsü: model hatırlar, kütüphane doğrular (anlama aşaması, toplamada bir yol). Model hafızasını kaynak
   olarak değil arama fikri olarak kullanır: sözün muhtemel aslı, âlimi, eseri. Her fikir kelimeyle aranır, yalnız
   bulunan okuyucuya ulaşır. Hafıza hiçbir zaman kaynak gösterilmez.
2. Ad çapası: "X'in dediği gibi" naklinde önce adın Arapça biçimleri, sonra adın çevresindeki cümlelerde içerik (yol).
3. Pencere araması: kelime araması ardışık birkaç cümlelik pencerede (arama motorunda değişiklik, yol).
4. Mekanik dil köprüsü: Osmanlıcadaki Arapça kökenli kelimeler Arapça yazıya döner (nisyan → نسيان), lügat ve
   Osmanlıca ciltler yardım eder (anlama).
5. Her kütüphaneye kendi dilinde sorgu (anlama, yol).
6. Önceden kurulmuş köprüler (fihristte).
7. "Bulamadım" sırası: yollar denenmeden "bulamadım" denmez. Denince nerelere bakıldığı, en yakın ne bulunduğu, hangi
   eserde olması beklendiği (kütüphanede yoksa adıyla) söylenir. Yakın kaynak "aynı söz değil, yakın kaynağı" diye
   iki metin yan yana gösterilir, "kaynağı budur" denmez. Okuyucuya "yok" denmez (okuma ve yazma).

**Güvensizlik sinyali:** kütüphane başına bir benzerlik eşiği, düşük benzerliği "sonuçlara güvenme, öbür yollara
bak" sinyaline çevirir. Eşik A7.0'ın setleriyle ayarlanır.

### 4. Güvence: A7.6, A7.7

- **A7.6 Yapılı cevap** (tartışılıyor). Model düz metin değil bloklar yazar: alıntı (kimlik ve sınırları), kendi
  sözü (dayandığı kimliklerle), şu metnin tercümesi. Alıntının metnini veritabanı koyar, sahibini veri yazar,
  Kaynaklar'ı sistem kurar. Bugün `sohbet.py`'nin ≈1500 satırı (569–2106) yazılmış cevabı sonradan denetliyor ve
  onarıyor. Yalnız sohbet ve uygulama için (MCP'de cevabı istemcinin modeli yazar). S30'un cevabın yerel çizimi buna
  dayanır.
  - **Bugünkü durum:** okuyucuya ulaşan alıntı hatası zaten az (deneme haftasında 147 cevabın 6'sında doğrulanamayan
    alıntı, ölçü setlerinde çoğu zaman 0–2). Değeri bugünkü hatayı düzeltmekte değil, kaynak ve dil arttıkça çıkacak
    hatayı baştan engellemekte.

    | Sorun | Yapılı cevapla |
    |---|---|
    | Alıntının sözü yanlış | Çözülür (bugün de nadir) |
    | Yapay zekâ tercümesi alıntıya karışır | Çözülür: tercüme ayrı blok, damgasını sistem koyar |
    | İkincil metin müellifin sözü gibi alıntılanır | Çözülür: sahibini veri yazar |
    | Okunmamış yerden alıntı | Çözülür: yalnız bu turda okunan kimlikler kabul edilir |
    | Modelin kendi cümlesinde yanlış atfetme | Kısmen: "kendi sözü" dayandığı kimlikleri taşır, dayanak çalışmaysa ve cümle müellifi anıyorsa uyarılır. Anlamın doğruluğu denetlenemez |
    | Yanlış okuma, yanlış yorum | Çözülmez |
    | Ezber, kaynaksız iddia | Çözülmez: dayanaksız söz yalnız sayılır |

  - **Neden yine de değerli:** (1) yeni dil ve kaynak türü yeni onarım kuralı istemez (bugünkü kuralların çoğu B16
    turlarında görülen özel durumlar: harf çevrilmiş alıntı, Arapça iskeleti, küme hâlinde işaretler), (2) göz
    boyanmasının alıntı hâli A7.5'in kapısıyla birlikte kapanır, (3) telefon uygulamasının temeli.
  - **Riskler:** model biçime uymayabilir (DeepSeek Flash, akıcılık), model alıntıyı yalnız sınırlarıyla anarsa yorumu
    alıntının gerçek sözüyle uyuşmayabilir (orta yol: model alıntıyı yine yazar, sistem veritabanındaki metinle
    değiştirir, tutmazsa düşürür, modelin yazdığı söz okuyucuya hiç ulaşmaz), akış sırasında blokların çizimi.
  - **Prototip:** A7.0'ın sorularıyla aynı model, iki biçim yan yana. Bakılan: biçim hatası, doğrulanamayan alıntı,
    süre, kullanıcının okumasında akıcılık, dayanaksız "kendi sözü" sayısı (yorum katmanı ilk kez sayıyla görünür).
- **A7.7 Tek adres katmanı.** Kimliklerle ilgili her iş (ad alanı, takma ad, aralık, `ref`, atıf satırı) tek
  modülde. Bugün `kimlik_esleme`, `citations`, `sohbet`'in yabancı işaret fonksiyonları ve `wrong_library_hint`
  arasında dağınık.

### 5. Genişlik: A7.1, A7.10, A7.5, A7.8

- **A7.1 Ortak biçim.** Her kaynak, türü ne olursa olsun, aynı arayüze uyar: birim ve kalıcı adres (cümle, parça,
  rivayet, âyet), üst düğüm zinciri (koleksiyon › raf › eser › bölüm › birim), sahibi, dili, çağı, rolü. Yeni kaynak =
  bağdaştırıcı + fihrist. İlk adımı veriye dokunmayan bir yüz (`library.py` ve kütüphanelerin üstünde), kimlikler
  değişmez.
- **A7.10 Kaynak paketi.** Yeni kaynağın izni, sahibi, rolü, bağdaştırıcısı ve profili tek tarifte. Bugün katalog,
  izinler, kontrol listesi, profiller ve ayrıştırıcı arasında dağınık.
- **A7.5 Yeni kaynak kapısı ve çalışmalar.** Yeni kaynak önce kapalı gelir, yalnız adıyla çağrılınca açılır,
  varsayılana A7.0 düşmezse girer. Kaynaklar hakkındaki çalışmalar ayrı rol ("çalışma"): asıl metnin önüne geçmez,
  dipnotlarındaki göndermeler mekanik olarak bağa dönebilir. **İkincil kaynağa yalnız asıl metnin adresinden
  ulaşılır** (kullanıcının kararı): model bir metnin aslını okumadan o metinle ilgili yazılmış bir makaleye, şerhe
  ya da çalışmaya erişemez. Çalışma serbest arama sonucu olarak gelmez, okunmuş bir asıl yere bağlı gelir.
- **A7.8 Tek sorgu çekirdeği, ince yüzler.** MCP sunucusu, sohbet ve uygulamanın API'si aynı iç arayüzü çağırır,
  yerel ya da uzak olması taşıma ayrıntısı. Bugün sohbet Risale'yi süreç içinde, öbür kütüphaneleri MCP üzerinden HTTP
  ile okuyor, MCP araçları `library.py`'nin üstünde ayrı katman. Bulma hattı bu çekirdeğin üstünde durur.

### 6. Veri güvencesi: A7.13

Sıfır kaynak hatası yalnız cevaba değil kütüphanenin kendisine bağlı. Bazı kaynak hataları veriden gelir: yanlış
ayrıştırılmış başlık (cümle yanlış bölüme düşer, adres yanlış olur), yanlış bağlanmış hâşiye, kaynağın dizgi hatası,
yanlış yazar ya da katman bilgisi, mecmua eşleme hatası. Risale'de bunlar aylar içinde elle denetlendi (taksimat
kontrol arayüzü, kimlik manifestosu, testler). Yüzlerce kaynakta elle denetim imkânsız.

- **Kaynak başına otomatik denetimler:** başlık ağacının tutarlılığı, boş ya da aşırı uzun birimler, dil karışması,
  baskının içindekileriyle ve sayılarıyla karşılaştırma, yazar ve katman bilgisinin tutarlılığı. Kaynak paketi
  (A7.10) denetimlerini kendisi getirir.
- **Güven derecesi:** her kaynağın (gerekirse bölümün) araçlarda görünen derecesi: elle denetlenmiş, otomatik
  denetlenmiş, denetlenmemiş. Model ve okuyucu bunu bilir. Ortak biçime (A7.1) baştan alan olarak girer.

### 7. Cevap tarafı: A7.14

A7'nin ilk beş modülü neyi bulacağımızı çözer, kime nasıl yazacağımızı değil.

- **Okuyucu profili:** İslâm'ı öğrenmek isteyen, günlük fıkıh soran, araştırmacı. Öğrenene Arapça terimlerle dolu
  cevap, araştırmacıya özet yetmez. Profil anlama aşamasının (A7.12) çıktısına girer, cevabın biçimi ona göre
  (bugünkü Özlü · Ayrıntılı ve modlar bunun bir kısmı).
- **Süre bütçesi:** "Günlük fıkıh soran cevabını hemen almalı" (vizyon), bugünkü ≈68 sn "hemen" değil. Soru türüne
  göre bütçe: **hızlı yol** (az yol, okuyucu yok, kısa cevap) ve **derin yol** (araştırmacı). Anlama aşaması seçer.
  Mimari karar, sonradan eklemek zor: hattın iskeletiyle birlikte.
- **Dil:** cevap okuyucunun dilinde. İngilizce soran birine Risale'yi Türkçe alıntılamak yetmez: izinli yayımlanmış
  tercüme (risaleoku'nun öbür dillerdeki kitapları, "Sonra") ya da damgalı yapay zekâ tercümesi. Hangi dilde hangi
  tercümenin bulunduğu veriden gelir.

### Bakım

- **A7.9 Kural kaydı.** Talimat kuralları tek kaynaktan, yüze göre derlenir (MCP talimatı, sohbet, eklentinin
  `instructions.md`'si, ChatGPT, sitenin talimatı). Bugün eklentiye geçecek değişiklik elle taşınıyor. `kipler.py`
  aynı fikri modlar için amaçlıyor.

## Bedel ve riskler (2026-12-18)

- **Fihristin bedeli:** bütün metinlerin ucuz bir modelle bir kez okunması. Tefsir ve hadis kütüphaneleri büyük. Önce
  Risale, bütçe ölçülerek genişler.
- **Süre:** toplama büyük ölçüde program (hızlı), okuyucu çağrıları paralel ve kısa, ana modelin bağlamı küçüldüğü
  için tur sayısı düşebilir. Bugünkü ≈68 saniyeden hızlı da olabilir yavaş da. **Şart:** süre ve maliyet bugünkünü
  geçmez, geçerse o aşama küçülür.
- **Fihrist yanlış olabilir:** yalnız bulmayı etkiler, okuyucuya yanlış bilgi götürmez. Kayıp muhasebesi gösterir.
- **Eleme okuyucusu yanlış eleyebilir:** yeni bir kayıp noktası. Kayıp muhasebesi bunu da ayrı sayar.
- **Fazla mühendislik:** önce kayıp muhasebesi bugünkü sisteme kurulur, sonra yollar ve aşamalar teker teker
  eklenir, her biri katkısını sayıyla göstererek.
- **Hipotez köprüsü modelin hafızasına bağlı:** meşhur sözlerde güçlü, az bilinenlerde zayıf. DeepSeek Flash'ın
  klasik Arapça hafızası zayıf olabilir: bu tek adım için daha güçlü model düşünülebilir (çağrı kısa). Yanlış
  hatırlarsa ya bulunamaz (zarar yok) ya benzer metne düşer (negatif set yakalar).
- **MCP tarafı (ayrı karar):** bulma hattı MCP'de tek araç olarak da sunulabilir, Claude ve ChatGPT kullanıcıları da
  yararlanır, ama eleme çağrılarının maliyeti bize düşer. Araç yüzeyi değişirse eklentilerin talimatları, ChatGPT
  tanımları ve `tool_snapshot` değişir, dizin listelemeleri yeniden incelemeye girebilir (A5.6'daki not).
- **Dürüst sınır:** var olanı kaçırmamak tam garanti edilemez, yokluk ispat edilemez. Garanti edilebilen: bulma oranı
  her soru türü için ölçülür ve yükseltilir, cevap nerelere bakıldığını söyler ("şu raflara baktım, bulamadım").

## Dürüst değerlendirme (2026-12-18)

Vizyondaki hedeflere göre ilk beş modül:

| Hedef | A7'den sonra | Kalan açık |
|---|---|---|
| Var olanı doğru göstermek | Alıntı düzeyinde büyük ölçüde yapısal | "Aynı söz" ile "yakın kaynağı" ayrımı bir hüküm. Verinin kendi doğruluğu (A7.13) |
| Var olanı kaçırmamak | Teoride çok daha iyi, ilk kez ölçülebilir | Garanti yok, yapay setler gerçek sorulardan kolay (kullanıcının kendi soruları) |
| Yüzlerce kaynakta model karışmasın | Yapısal olarak evet | Karışıklık modelden hatta taşınır (aşağıda) |
| Her soru, her dil, üç okuyucu | Neredeyse dokunmuyor | A7.14 |
| "Kütüphanenin arayüzü" hissi | Veriyi verir (nerelere bakıldı) | Görünüm ayrı iş (S30 ve sohbet) |

**Hattın kendi karmaşıklığı:** yollar, kotalar, eşikler her yeni kaynakla yeniden ayar isteyebilir. Çaresi: her
kaynak paketiyle kendi fihristini ve test maddelerini getirir, kayıp muhasebesi her kaynak eklenişinde kendiliğinden
koşar. Yeni kaynak kapısı (A7.5) yalnız ölçü değil, otomatik gerileme testidir.

**Şimdi, hat kurulurken baştan girecekler** (sonradan eklemek pahalı): güven derecesi ortak biçime (A7.1, A7.13),
süre bütçesi ve okuyucu profili anlama aşamasının çıktısına (A7.12, A7.14), kayıp muhasebesinin kayıt noktaları
hattın her aşamasına (A7.0).

## Arızalar ve neyin engellediği

| Arıza | Nasıl olur | Ne engeller |
|---|---|---|
| Yanlış araç ya da kütüphane | Araç listesi uzar, model yanlışını seçer | Bulma hattı, A7.3 (yapısal) |
| Kaçırma: arama | Doğru yer hiçbir sonuca girmez | Toplamanın yolları, fihrist |
| Kaçırma: sıralama | Doğru yer aşağıda kalır, tek eser ilk sıraları doldurur | Eleme: çeşitlilik kotası, okuyucu |
| Kaçırma: model | Doğru yer önündeydi, okumadı | Eleme okuyucusu, sınırlı dosya |
| Bağlam taşması | Çok okur, az düşünür | Sınırlı dosya (yapısal) |
| Göz boyanması | Akıcı ikincil açıklama metnin yerine geçer ya da müellife mal edilir | A7.5'in kapısı, A7.6 (alıntıda yapısal, yorumda kısmen) |
| Ezber | Model alıntısız iddiayı kendi bilgisinden yazar | Tam engelleyen yok, dayanaksız söz sayılır |

## Kaçırma haritası (soru türleri, 2026-12-18)

| Soru türü | Nasıl kaçar | Ne karşılar |
|---|---|---|
| Nakledilen sözün kaynağı | Dil farkı, cümle sınırı | A7.11 (hipotez, ad çapası, pencere), fihrist köprüleri |
| Kavram sorusu ("depresyon", "ümitsizlik") | Bugünkü kelime, metinde eski terim (ye's, kunût) | Fihristin kavramları |
| Temsille anlatılan cevap ("dünya geçici mi?") | Cevap hikâyede, cümlelerde "han", "misafir" geçer | Fihristin soruları ve kartı |
| Bölüme dağılmış cevap | Cümle araması parçaları bulur | Fihrist (bölüm düzeyi), okumanın derinliği |
| Günlük fıkıh | Tek eser ya da mezhep ilk sıraları doldurur | Eleme: eser ve mezhep kotası, okuyucunun mezhebi |
| Başka dilde soru | Sorgu ile metnin dili farklı | Her kütüphaneye kendi dilinde sorgu, fihrist |
| Metin kusurları | Dizgi hataları, farklı yazımlar | Normalizasyon testi (A7.0) |

## Denemeler (2026-12-18)

**Şâfiî'nin beyti** (klasik kütüphane):

| Arama | Sonuç |
|---|---|
| Anlamsal, Türkçe: "İmam Şafii: haram nazar nisyan verir" | İlk 10'da yok. Alakasız fıkıh metinleri, en yüksek benzerlik ≈0,40 ("nisyan" fıkıhtaki "nesîe"ye yaklaştı, "Şâfiî" mezhep görüşlerini getirdi) |
| Anlamsal, Arapça: "قال الشافعي النظر إلى الحرام يورث النسيان" | Konu doğru (İhyâ'da harama bakış, Şâfiî'nin başka sözleri), beyit ilk 10'da yok |
| Kelime: "الشافعي حفظي" | Bulamadı: Mevâhib'de ad bir cümlede (`c042`, "وللإمام الشافعى"), beyit sonrakinde (`c043`), kelime araması hepsini aynı cümlede arıyor |
| Kelime: "وكيع حفظي المعاصي" | Buldu, ama kelimeleri beyti hatırlayan model (oturum) yazdı |

Ders: köprüyü modelin hafızası kurdu, kütüphane doğruladı. Arama üç yerde kendi kusuruyla kaçırdı: dil farkı, cümle
sınırı, fıkıh gürültüsü.

**Günlük fıkıh** (klasik kütüphane, `fikih`, anlamsal): "Namaz kılarken cebimdeki telefon çaldı, kapatmak için elimi
kullandım, namazım bozuldu mu?" Doğru bâba gitti (amel-i kesîr, namazı bozanlar). Ama ilk 8'in 6'sı tek eserden
(Behûtî, Keşşâfü'l-Kınâ', Hanbelî), Hanefî kaynaktan (İbn Âbidîn) 2, Şâfiî ve Mâlikî eserlerinden hiç yok. Doğru yer
bulunuyor, sıralamada gömülüyor.

## A7 işe yarar mı? (2026-12-18)

Bir kısmı kesin işe yarar, bütünü belirsiz. Tek proje olarak ele alınırsa işe yaramama riski yüksek.

- **Kesin değerli:** ölçü (A7.0) ve kullanıcının kendi sorularının incelemesi (geri kalanı hiç yapılmasa da, her
  kararı tahminden sayıya taşır), görülmüş kusurlara doğrudan çözümler (eleme aşamasında çeşitlilik kotası, pencere
  araması), hız (hızlı yol: okuyucunun doğrudan hissedeceği kazanç).
- **Belirsiz:** bugünkü kalite zaten iyi (B20'de ciddi hata yok, doğrulanamayan alıntı 147 cevapta 6) ve Yön
  "cevapların geliştirilmesi arka plana, öne okuyucuya ulaşmak" diyor. Okuyucu iç düzen kazancının çoğunu görmez
  (fihrist, ortak biçim, kaynak paketi, kural kaydı, adres katmanı). "Yüzlerce kaynak" henüz yok, genişlik
  modülleri kaynaklar gelmeden erken. Yedi modül, ≈15 alt iş bir kişi ve Claude için aylar: eski sistem çalışır,
  yenisi yarım kalır tuzağı. Modeller hızla gelişiyor: eleme okuyucusu ve hipotez köprüsü gibi parçaları güçlü
  modeller kendiliğinden yapabilir. Kalıcı olanlar modelden bağımsızdır: ölçü, fihrist, veri güvencesi, yapılı cevap.
- Plan konuşma boyunca her soruyla büyüdü: biriktirmek değil karar vermek için sıra ölçüye bağlandı.

## Sıra (son hâl, kullanıcı onayladı, 2026-12-18)

0. **S30 önde** (kullanıcının kararı, 2026-12-18): telefon uygulaması A7'nin önüne alındı. Uygulamanın API'si
   yapılı cevap biçimiyle başlar (S30.1), A7.6 ileride aynı biçimi içeriden üretir.
1. **A7.0'ın fotoğrafı ve kullanıcının kendi sorularının incelemesi** (birkaç günlük iş, S30'un kapalı testi
   sırasında, S30.2): paralel metinler ve
   yeniden ifade setleriyle bugünkü arama, kayıp muhasebesiyle. Kullanıcının hesaplarından sorulan sorular bütün
   ayrıntılarıyla incelemeye gelir.
2. **Karar noktası, fotoğrafa göre:**
   - **"Çok kayıp var"** (kullanıcının sezgisi bu yönde): A7'nin çekirdeği. Bulma hattının iskeleti (A7.12), eleme
     (çeşitlilik kotası, okuyucu), hızlı yol (A7.14). Fihrist (A7.2) önce yalnız Risale. Yollar ve aşamalar teker
     teker, her biri katkısını sayıyla göstererek.
   - **"Kayıp az":** ağırlık S30'a ve hıza kayar. A7'nin geri kalanı kaynaklar çoğaldıkça gerektiği kadar.
3. **Her iki durumda:** A7.6 (yapılı cevap, önce prototip) ve A7.8 (tek sorgu çekirdeği). Telefon uygulaması (S30)
   bunlara dayandığı için boşa gitmez.
4. **Kaynaklar çoğaldıkça:** A7.1, A7.10, A7.5, A7.13 (genişlik ve veri güvencesi), A7.7, A7.9.

Şimdi, hat kurulurken baştan girecekler ("Dürüst değerlendirme") bu sırada da geçerlidir.

## Bağımlılık

A7.0 önce. A7.12'nin iskeleti A7.0'ın kayıp muhasebesine dayanır. A7.2 (fihrist) ve A7.11'in yolları A7.12'ye takılır.
A7.4 A7.12'nin eleme aşamasıdır, A7.3 derine inme araçlarıdır. A7.6 bağımsız başlayabilir. A7.5 A7.1'e dayanır. A7.7
A7.1 ile birlikte gider. A7.8 A7.12'den önce iyi olur. A7.10 A7.1 ve A7.5'in altyapısı. S30'un API'si A7.6 ve A7.8'e
dayanır. A7.13'ün güven derecesi A7.1 ile, denetimleri A7.10 ile gider. A7.14'ün profili ve süre bütçesi A7.12'nin
anlama aşamasıyla gider.

## Vizyonun A7 dışında kalan parçaları (kimlik almadı)

- **Kaynak edinme:** yüzlerce kitap. Hangisinin önce geleceğine A7.0'ın kaçırma ölçüsü yol gösterir. Her yeni kaynak
  için önce izin.
- **Öbür dillerdeki Risale tercümeleri** ("Sonra"): A7.14'ün dil ayağı onlara dayanır.
- **"Kütüphanenin arayüzü" hissi:** cevapta hangi raflara bakıldığı, ne bulunduğu ve ne bulunamadığı görünür (bulma
  hattı bu bilgiyi verir). S30'un ekranları da buna göre.
- **Doğrudan kaynağın önemi:** tanıtımın ana sözü.

## Açık sorular

- A7.3'ün araçları ve MCP'ye ne zaman gideceği, bulma hattının MCP'de araç olup olmayacağı.
- Fihristi ve eleme okuyucusunu hangi modelin yapacağı.
- Okuyucu doğrudan bir çalışmayı sorarsa A7.5'in kapısı nasıl işler.
- Ehil okuyucuların ne zaman ve kimle ölçüye katılacağı.
