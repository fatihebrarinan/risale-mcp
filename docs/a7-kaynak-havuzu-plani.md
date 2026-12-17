# A7 Kaynak havuzunun mimarisi

Durum ve sıra `PLANLAR.md` › A7'dedir. Bu belge ayrıntıdır. **Taslak: son hâli verilmedi, tartışma sürüyor**
(2026-12-18'den beri).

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
bağlamın boyu. Bağlar (âyet, hadis) taşıyıcı değildir, soruların azında işe yarar (kullanıcı). Köklü değişikliğe
açık (kullanıcı). Modüller birbirinden olabildiğince bağımsızdır, her biri tek başına denenir, tek başına değer verir,
kendi ölçüsüyle girer ya da bırakılır.

## Arızalar ve neyin engellediği

| Arıza | Nasıl olur | Ne engeller | Ne kadar |
|---|---|---|---|
| Yanlış araç ya da kütüphane | Araç listesi uzar, model yanlışını seçer | A7.3 | Yapısal |
| Kalabalık | İkincil ya da ilgisiz aday asıl metni aşağı iter | Katman kotası, A7.2 kartlar | Kota yapısal, kartlar olasılığı azaltır |
| Bağlam taşması | Çok okur, az düşünür | A7.4, bütçe | Yapısal |
| Göz boyanması | Akıcı ikincil açıklama metnin yerine geçer ya da müellife mal edilir | A7.5'in kapısı, A7.6 | Alıntıda yapısal, yorumda kısmen |
| Kaçırma | Kaynak kütüphanede var, köprü kurulamaz, "bulunamadı" denir | A7.11 | Olasılığı azaltır, ölçülür |
| Ezber | Model alıntısız iddiayı kendi bilgisinden yazar | Hiçbiri tam engellemez | Dayanaksız söz sayılır |

## Modüller

Vizyona göre dört öbek. Kimlikler değişmez, öbekler yalnız okumayı kolaylaştırır.

### Ölçü

- **A7.0 Ölçü zemini** (önce). Bütün modüllerin karşılaştırılacağı sabit soru seti (B16 turları ve altın sorulardan,
  soru türlerine ve üç okuyucuya yayılmış) ve bugünkü sohbetin cevapları, maliyeti, süresi (ayrıntılı cevap ≈68 sn),
  araç çağrısı sayısı. Ölçü kullanıcının yan yana okumasıdır, sayılar yardımcıdır. Testler:
  - **Gürültü testi:** havuza soruyla ilgisiz ya da ikincil gerçek metinler eklenir. Cevabın dayandığı asıl yerler
    değişmemeli.
  - **Tuzak soruları:** ikincil bir kaynağın cazip, hazır cevabı olan sorular. Asıl metin yine önde mi, ikincil olan
    müellife mal ediliyor mu?
  - **Kaçırma ölçüsü** (A7.11 ile): Risale'nin naklettiği sözler (âlimlerin sözleri, beyitler, hadisler) kütüphanede
    kaçının kaynağına ulaşılıyor. Hadiste bunun karşılığı zaten var (`hadith_support`).
  - **Tek ölçü düzeneği:** bugünkü altı değerlendirme aracı (`golden`, `search_eval`, `tool_snapshot`, `okuma_olc`,
    `hadis_eval`, B16 turları) tek soru biçimi ve tek koşucuda birleşir.
  - **Hatanın yeri ayrılır** (kullanıcı onayladı, 2026-12-18): **arama kaçırdı** (doğru yer sonuçlara hiç girmedi),
    **model kaçırdı** (sonuçlardaydı, okumadı ya da kullanmadı), **kütüphanede yok**. Ayrılmazsa yanlış şey düzeltilir.
  - **Aramanın test setleri** (elle etiketlemeden doğru cevabı belli olanlar):

    | Set | Doğru cevap nereden belli | Neyi ölçer |
    |---|---|---|
    | Paralel metinler | İşârât, Mesnevî, Ta'likat, Hutbe: Arapça ve Türkçenin bölüm kimlikleri paralel. Türkçe cümleyle aranır, Arapçadaki karşılık bölüm bulunmalı | Dil köprüsü. Binlerce madde, bedava |
    | Yeniden ifade | Model bir pasajı aslının kelimelerini kullanmadan günümüz Türkçesiyle, İngilizceyle ya da soru olarak yazar, arama aslını bulmalı | Anlamsal aramanın kendisi, her kütüphanede ve dilde |
    | Risale'nin nakilleri | Hadis eşleşmelerinde bulunmuş olanlar hazır. Âlim sözleri ve beyitler için küçük elle set: Şâfiî örneği ve kullanıcının günlük kullanımda kaçırdıkları | A7.11'in bütünü |
    | Risale'nin göndermeleri | "Tafsilen şurada izah edilmiştir" yerlerinin hedefi veride (`points_to`) | Konu aramasının hedefi bulması |
    | Negatif set | Kütüphanede olmadığı bilinen sözler | Ters hata: yakın bir metin "kaynağı budur" diye sunuluyor mu |

    Kaçırmak bir hata, yakın bir metni kaynak diye göstermek daha büyük bir hata: negatif set sıfır hata vizyonunun
    öbür yüzü.
  - **Ölçülenler:** doğru yer ilk 10'da ve ilk 50'de mi (kütüphaneye, dile ve soru türüne göre ayrı), uçtan uca
    denemelerde hatanın katmanı.
  - **Güvensizlik sinyali:** Türkçe aramada en yüksek benzerlik 0,40'tı ("yakın bir şey yok"), model yine de sonuçları
    aday diye görüyor. Kütüphane başına bir eşik, düşük benzerliği "sonuçlara güvenme, köprü sırasını başlat"
    sinyaline çevirir. Eşik bu setlerle ayarlanır.
  - **İlk somut iş** (kullanıcı onayladı, 2026-12-18): paralel metinler ve yeniden ifade setleriyle bugünkü aramanın
    fotoğrafı (neredeyse bedava, otomatik). Hangi köprünün önce kurulacağına ondan sonra sayıyla karar verilir.

### Güvence: kaynak konusunda sıfır hata

- **A7.6 Yapılı cevap** (tartışılıyor). Model düz metin değil bloklar yazar: alıntı (kimlik ve sınırları), kendi
  sözü, şu metnin tercümesi. Alıntının metnini veritabanı koyar, sahibini veri yazar, Kaynaklar'ı sistem kurar. Bugün
  `sohbet.py`'nin ≈1500 satırı (569–2106) yazılmış cevabı sonradan denetliyor ve onarıyor. Yalnız sohbet ve uygulama
  için (MCP'de cevabı istemcinin modeli yazar). S30'un cevabın yerel çizimi buna dayanır.
  - **Bugünkü durum:** okuyucuya ulaşan alıntı hatası zaten az (deneme haftasında 147 cevabın 6'sında doğrulanamayan
    alıntı, ölçü setlerinde çoğu zaman 0–2). Yapılı cevabın değeri bugünkü hatayı düzeltmekte değil, kaynak ve dil
    arttıkça çıkacak hatayı baştan engellemekte.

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
  - **Prototip:** A7.0'ın sorularıyla aynı model, iki biçim yan yana (bugünkü düz metin ve yapılı cevap). Bakılan:
    biçim hatası, doğrulanamayan alıntı, süre, kullanıcının okumasında akıcılık, dayanaksız "kendi sözü" sayısı (yorum
    katmanı ilk kez sayıyla görünür).
- **A7.7 Tek adres katmanı.** Kimliklerle ilgili her iş (ad alanı, takma ad, aralık, `ref`, atıf satırı) tek modülde.
  Bugün `kimlik_esleme`, `citations`, `sohbet`'in yabancı işaret fonksiyonları ve `wrong_library_hint` arasında
  dağınık.

### Bulma: var olanı kaçırmamak

- **A7.11 Köprü ve "bulamadım"ın dürüstlüğü** (2026-12-18, vizyondan, kullanıcı yedi parçayı onayladı). Bir söz
  başka dilde ya da başka sözlerle aranınca (Türkçe nakil, Arapça asıl) kaynağa ulaşmak. Bugün konu taraması Arapça
  kelimeyi modelden istiyor (`tarama_kutuphaneler.py`), serbest soruda sistemli bir köprü yok.
  - **Deneme (2026-12-18), Şâfiî'nin beyti bugün nasıl kaçıyor:**

    | Arama (klasik kütüphane) | Sonuç |
    |---|---|
    | Anlamsal, Türkçe: "İmam Şafii: haram nazar nisyan verir" | İlk 10'da yok. Alakasız fıkıh metinleri, en yüksek benzerlik ≈0,40 ("nisyan" fıkıhtaki "nesîe"ye yaklaştı, "Şâfiî" mezhep görüşlerini getirdi) |
    | Anlamsal, Arapça: "قال الشافعي النظر إلى الحرام يورث النسيان" | Konu doğru (İhyâ'da harama bakış, Şâfiî'nin başka sözleri), beyit ilk 10'da yok |
    | Kelime: "الشافعي حفظي" | Bulamadı: Mevâhib'de ad bir cümlede (`c042`, "وللإمام الشافعى"), beyit sonrakinde (`c043`), kelime araması hepsini aynı cümlede arıyor |
    | Kelime: "وكيع حفظي المعاصي" | Buldu, ama kelimeleri beyti hatırlayan model (oturum) yazdı |

    Ders: köprüyü modelin hafızası kurdu, kütüphane doğruladı. Arama üç yerde kendi kusuruyla kaçırdı: dil farkı,
    cümle sınırı, fıkıh gürültüsü.
  - **Yedi parça:**
    1. **Hipotez köprüsü: model hatırlar, kütüphane doğrular** (A7.11'in kalbi). Model hafızasını kaynak olarak değil
       arama fikri olarak kullanır: sözün muhtemel aslı (Arapça ifade, beyit), âlimi, eseri. Her fikir kütüphanede
       kelimeyle aranır, yalnız bulunan okuyucuya ulaşır. Hafıza hiçbir zaman kaynak gösterilmez. Bedeli ucuz bir
       model çağrısı.
    2. **Ad çapası:** "X'in dediği gibi" naklinde önce adın Arapça biçimleri (الشافعي, الإمام الشافعي), sonra adın
       çevresindeki birkaç cümlede içerik.
    3. **Pencere araması:** kelime araması ardışık birkaç cümlelik pencerede de arayabilir (arama motorunda
       değişiklik).
    4. **Mekanik dil köprüsü:** Osmanlıcadaki Arapça kökenli kelimeler Arapça yazıya döner (nisyan → نسيان, nazar →
       نظر, haram → حرام). Lügat ve Osmanlıca ciltler yardım eder.
    5. **Her kütüphaneye kendi dilinde sorgu:** Türkçe sorgu Arapça metinde anlamsal aramada gürültü getirdi,
       Arapça sorgu konuyu doğru buldu.
    6. **Önceden kurulmuş köprüler:** Risale'nin naklettiği sözler bir kez, çevrimdışı aranır, bulunanlar kanıtıyla
       kaydedilir (bugünkü hadis eşleşmeleri gibi). Soru geldiğinde cevap hazır.
    7. **"Bulamadım" sırası:** yukarıdakiler sırayla denenmeden "bulamadım" denmez. Denince nerelere bakıldığı, en
       yakın ne bulunduğu, hangi eserde olması beklendiği (kütüphanede yoksa adıyla) söylenir. Yakın kaynak "aynı
       söz değil, yakın kaynağı" diye iki metin yan yana gösterilir, "kaynağı budur" denmez. Okuyucuya "yok" denmez.
- **A7.2 Kartlar.** Her raf, eser ve bölüm için kurulumda bir kez üretilen kısa tanıtım (neyi işler, hangi kavramlar,
  hangi sorulara cevap olabilir). Yalnız bulmak içindir: metin diye gösterilmez, alıntılanmaz, atıf almaz, model
  damgalı. Arama önce bölümü bulur, sonra cümleye iner. Ölçüsü `search_eval` ve A7.0. Bugünkü araçlarla da denenebilir
  (`semantic_search`'ün `sections` çıktısı). Kart iki dilli olabilir: köprünün bir ayağı (A7.11).
- **A7.4 Ana model ve işçiler** (koşullu, en son, kullanıcı soğuk bakıyor). Ana model rollerle bir araştırma planı
  yapar, işçiler kendi bağlamlarında arar ve okur, özet değil doğrulanmış kanıt paketi döner (kimlik, tam alıntı, bir
  satır gerekçe, `cite` ile denetlenmeyen düşer). Kötü kurulursa süre ve maliyet katlanır, iyi kurulursa azalabilir
  (ana modelin bağlamı kısalır, işçiler paralel ve ucuz modelle). **Şart:** süre ve maliyet bugünkünü geçmez. Basit
  soruda işçi yok, işçi sayısı ve çağrısı sınırlı. **Program işçi de denenir** (kullanıcının kararı, 2026-12-18):
  araştırma adımlarının çoğu (bir âyeti işleyen birimleri getirmek, bir kavramın geçtiği bölümleri kartlarla süzmek)
  model çağırmayan programdır, model işçi yalnız hüküm gereken yerde (okumak, elemek). Önce 15–20 soruluk prototip,
  A7.0 ile, ikisi yan yana.

### Genişlik: yüzlerce kaynak, model karışmadan

- **A7.1 Ortak biçim.** Her kaynak, türü ne olursa olsun, aynı arayüze uyar: birim ve kalıcı adres (cümle, parça,
  rivayet, âyet), üst düğüm zinciri (koleksiyon › raf › eser › bölüm › birim), sahibi, dili, çağı, rolü. Yeni kaynak =
  bağdaştırıcı + kart. İlk adımı veriye dokunmayan bir yüz (`library.py` ve kütüphanelerin üstünde), kimlikler
  değişmez.
- **A7.10 Kaynak paketi.** Yeni kaynağın izni, sahibi, rolü, bağdaştırıcısı ve profili tek tarifte. Bugün katalog,
  izinler, kontrol listesi, profiller ve ayrıştırıcı arasında dağınık.
- **A7.3 Az ve sabit araç.** Model kaynak sayısından bağımsız hep aynı birkaç aracı görür (konuşulan: katalog, ara,
  oku, ilgili, atıf). Kaynak araç değil, katalogda raf olur. Önce sohbette denenir. MCP tarafı ayrı karar: araç yüzeyi
  değişirse eklentilerin talimatları, ChatGPT tanımları ve `tool_snapshot` değişir, dizin listelemeleri yeniden
  incelemeye girebilir (A5.6'daki not).
- **A7.5 Yeni kaynak kapısı ve çalışmalar.** Yeni kaynak önce kapalı gelir, yalnız adıyla çağrılınca açılır,
  varsayılana A7.0 düşmezse girer. Kaynaklar hakkındaki çalışmalar ayrı rol ("çalışma"): asıl metnin önüne geçmez,
  dipnotlarındaki göndermeler mekanik olarak bağa dönebilir. **İkincil kaynağa yalnız asıl metnin adresinden
  ulaşılır** (kullanıcının kararı, 2026-12-18): model bir metnin aslını okumadan o metinle ilgili yazılmış bir
  makaleye, şerhe ya da çalışmaya erişemez. Çalışma serbest arama sonucu olarak gelmez, okunmuş bir asıl yere bağlı
  gelir.
- **A7.8 Tek sorgu çekirdeği, ince yüzler.** MCP sunucusu, sohbet ve uygulamanın API'si aynı iç arayüzü çağırır,
  yerel ya da uzak olması taşıma ayrıntısı. Bugün sohbet Risale'yi süreç içinde, öbür kütüphaneleri MCP üzerinden HTTP
  ile okuyor, MCP araçları `library.py`'nin üstünde ayrı katman.

### Bakım

- **A7.9 Kural kaydı.** Talimat kuralları tek kaynaktan, yüze göre derlenir (MCP talimatı, sohbet, eklentinin
  `instructions.md`'si, ChatGPT, sitenin talimatı). Bugün eklentiye geçecek değişiklik elle taşınıyor. `kipler.py`
  aynı fikri modlar için amaçlıyor.

## Bağımlılık

A7.0 önce. A7.1, A7.2, A7.3, A7.6, A7.11 birbirinden bağımsız başlayabilir. A7.4 A7.3'ün araçlarına dayanır, A7.2'den
güç alır. A7.5 A7.1'e dayanır. A7.7 A7.1 ile birlikte gider. A7.8 A7.3'ten önce iyi olur. A7.10 A7.1 ve A7.5'in
altyapısı. S30'un API'si A7.6 ve A7.8'e dayanır.

## Vizyonun A7 dışında kalan parçaları (kimlik almadı)

- **Kaynak edinme:** yüzlerce kitap. Hangisinin önce geleceğine A7.0'ın kaçırma ölçüsü yol gösterir (Risale'nin
  naklettiği ama kütüphanede kaynağı olmayan sözler hangi eserlere işaret ediyor). Her yeni kaynak için önce izin.
- **Üç okuyucu:** öğrenen, günlük fıkıh soran, araştırmacı. Bugünkü Özlü · Ayrıntılı seçimi ve modlar bunun bir
  kısmı. Hangisinin nasıl karşılanacağı ayrı iş.
- **Her dil:** cevap okuyucunun dilinde. Öbür dillerdeki Risale tercümeleri ("Sonra") bunun bir ayağı.
- **"Kütüphanenin arayüzü" hissi:** cevapta hangi raflara bakıldığı, ne bulunduğu ve ne bulunamadığı görünür. S30'un
  ekranları da buna göre.
- **Doğrudan kaynağın önemi:** tanıtımın ana sözü.

## Açık sorular

- Modüllerin sırası.
- A7.3'ün araçları ve MCP'ye ne zaman gideceği.
- A7.4'ün yapılıp yapılmayacağı.
- Kartları hangi modelin üreteceği.
- Okuyucu doğrudan bir çalışmayı sorarsa A7.5'in kapısı nasıl işler.
- Gerçek kullanımda "bulunamadı"ların sayılması: konuşmalar ekip tarafından okunmuyor. Bulunamayan sözün kendisini
  saklamak sorunun içeriğini saklamak demek: kullanıcının kararı ve gizlilik sayfaları gerekir.
