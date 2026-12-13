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

**Yön (kullanıcının kararı, 2026-12-11): öne erişilebilirlik ve tanıtım.** B20'nin ilk iki turunda ciddi hata
çıkmadı, kullanıcının kendi soruları (fıkıh dahil) iyi cevaplandı. Cevapların geliştirilmesi arka plana alınır, öne
okuyucuya ulaşmak geçer: kullanıcı sayısı çok az (son 30 günde 27 kullanıcı, soru sormuş 25 hesabın 19'u yalnız bir
gün geldi). Tanıtımın bir kısmı kullanıcının kardeşinde (Âyinedâr'ın Instagram hesabı, gönderi ve reklam). Model
DeepSeek kalır (kullanıcının kararı: öbürlerinden çok iyi).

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

Son verilen kimlikler: E10, S28, A6, D18, B22 (yeni iş bir sonrakini alır).

## Sıradaki

Sıra kullanıcının kararıdır. Sıranın ve "Sıradaki"nin tarihli geçmiş notları `KAYIT.md` › "Sıradaki'nin notları"nda.

**Şimdi** (kullanıcının kararları, 2026-11-19, 2026-11-27 ve 2026-11-30): yalnız dört başlık, bu sırayla:
**Şu an** (önde olan tek iş, en çok dört satır), **Kullanıcıdan beklenen**, **Tarihli hatırlatmalar**, **Kendi kendine
süren**. Biten adım buraya yazılmaz ("Son adım", "Önceki adım" yok): "Biten"e tek satır, ayrıntısı `KAYIT.md`'ye.
Haber ve kararlar ilgili işin maddesine ya da "Bekleyen"e yazılır. `tests/test_planlar.py` denetler. Eski notlar
`KAYIT.md` › "Sıradaki'nin notları".
- **Şu an: S28.8** (ana sayfa ve sohbetin yeni görünümü yayında; kullanıcı öbür sayfaların küçük değişikliklerini söyleyecek). S28.4–S28.8 yayında (2026-12-12 ve 13); sonra
  sohbetin temaları ve işlev renkleri (S28.7'nin kalanları). Sıra (2026-12-11):
  B22 (bitti) → S26 (bitti) → S24 (bitti) → S27 (bitti) → S13.19.6 (bitti) → S25 (2026-12-12 kalktı, "Dondurulan") →
  S28. E8 "Sonra"da.
- **Kullanıcıdan beklenen:** Dört Yenilikler taslağı okunup yayımlanır (önizleme lab.ayinedar.org › Okumalar › Yazı taslakları; `python3
  scripts/site-uret.py yayinla yenilikler/<ad> --gonder`): `arapca-metnin-turkcesi`, `eski-kelimelerin-anlami`,
  `konunun-gectigi-yerler`, `siyer-ve-fikih` (E9/E10).
- **Tarihli hatırlatmalar:** ≈2026-12-02 sohbet denemesinin sonu: `sohbet usage` ve `geri-bildirim --days 7`
  (sunucuda `.venv/bin/python -m risale_mcp.sohbet …`; başlangıç kaydı
  `data/interim/sohbet/deneme-baslangic-20261125.md`), kullanımdan öğrenmenin ilk turu ("Yön"). ≈2026-12-04 e-posta
  teslim süreleri ve spam yeniden bakılır (`sohbet_hesap eposta-sure`, Postmaster Tools). ≈2026-12-10 DMARC
  `p=quarantine`. **2026-12-13** kullanıcı mesaj gönderecek (Max 2026-12-14'te biter; D5 kuyruğu 2026-11-30'da
  Bakara'nın sonunda kendisi durdu, hizmet kapalı: Pro kotasını yemez).
- **Kendi kendine süren:** yok.

| Sıra | Kimlik | İş | Eski adı |
|---:|---|---|---|
| 1 | S28 | Sitelerin baştan yenilenmesi: görsel kimlik ve tasarım (ilk alt adım S28.1: brief'i netleştirmek) | |
| 2 | B20 | DeepSeek ile okuma turları (B16'nın düzeni, yalnız sohbet yolu; Tur 1–2 yayında 2026-12-07, sonraki turlar kullanıcı isteyince) | |
| 3 | S13.20 | Arapça ve İngilizce arayüz (İngilizcesi E8'i beklemez, Arapçası E8'den sonra) | S13 (10) |
| 4 | B12 | Anlamsal dizinin bellekteki Python yapılarını sıkıştırmak (sunucunun belleği daralırsa öne alınır) | |

- S28 **Sitelerin baştan yenilenmesi: görsel kimlik ve tasarım** (kullanıcının kararları, 2026-12-11 ve 12). Kullanıcı ve
  Claude yürütür (2026-12-12: tasarımcı arkadaş yoğun, büyük ihtimalle katılamayacak). Kapsam bütün siteler:
  ayinedar.org, chat., read., lab., connect. Logo yeni yönlerden sıfırdan çizilir (bugünkü kemerli ayna ve kitap
  simgesi, renkler ve dört tema bağlayıcı değil). Brief: Claude Docs
  "Ayinedar – Logo ve Görsel Kimlik Brief'i". Brief'teki "bir dellal gibi kaynakları tanıtıyor" kalır (kullanıcının
  kararı: Risale-i Nur'un ve Peygamber Efendimiz'in (asm) dellâllığı ayrı, bu da bir nevi dellâllık); "Kur'ân'ın
  âyinedârı" denmez kuralı yerinde.
  - S28.1 **Brief'i netleştirmek** (bitti, 2026-12-12; kararlar brief'te ve `KAYIT.md` › S28.1).
  - S28.2 **Logo, simge, palet, yazı tipleri** (bitti, 2026-12-12; seçilenler `secilen/`): Claude SVG'yi elle çizer (resim üreten model yok), kullanıcı seçer.
    Tuval `claude.ai/artifact/MgCyXb3jcwEfNsCRBPcsRT`, çizimler ve betikler `data/interim/ayinedar-logo/s28-16px/`.
    **Simge seçildi** (2026-12-12, on turdan sonra): "kalem güneşi ve nokta", yedi kitap, kapaklarda ortalı iki satır
    yazı, ortada paletten bağımsız gümüş ayna (`tur10/`, `yedi`; ayrıntı `KAYIT.md` › S28.2). **Palet seçildi:** dört
    turdan sonra "Kum ve zeytin" (`palet4/`). **Yazı tipleri seçildi:** ad Fraunces, cevap metni Literata, arayüz ve
    site Inter, Arapça Scheherazade New (`yazi/`, `site/`). **Yatay logo seçildi:** Fraunces küçük metin boyu çizimi
    (`yatay/`, `secilen`).
  - S28.3 Ortak tasarım sistemi: bugün `site/style.css`, `ayinedar.css`, `sohbet.css` ve `oku-app.html`'nin satır içi
    stili ayrı; renk ve yazı tipi değişkenleri tek yerde. **İlk sürüm (2026-12-12):** `src/risale_mcp/tasarim.py` tek
    kaynak, `tasarim/` (ayinedar.css, küçültülmüş yazı tipleri, saydam logo SVG'leri, ornek.html), `tests/test_tasarim.py`.
    Saydam logo yapıldı (kullanıcı "önemli" dedi; S28.5'in favicon ve paylaşım resimleri bu SVG'lerden). **Bitti**
    (2026-12-12, kullanıcı inceleme sayfasını onayladı).
  - S28.4 Sitelere uygulama (**bitti**, 2026-12-12, kullanıcı onayladı): çatı, sohbet, connect., read., lab. **Yalnız logo, renkler (açık ve koyu) ve yazı
    tipleri** (kullanıcının kararı, 2026-12-12): düzen ve tasarım değişikliği S28.7'de. Sohbetin sepya ve zümrüt
    temaları sonra (kullanıcı: "temaları sonra yaparız, şu anda temellere odaklanalım"), S28.4'te oldukları gibi kalır.
    **Çatı ve connect. yapıldı** (yerelde, yayımlanmadı): `style.css` renkleri `--ay-*`'a bağlı, gövde Inter, örnek
    cevaplar Literata, Arapça ortak yazı tipiyle, menü ve ana sayfada yeni simge; `site-uret.py` `tasarim/`'ı iki
    sitenin `/tasarim/`'ine kopyalar. connect.'in simgesi ve iki sitenin sekme simgeleri S28.5'e kaldı (connect.'inki
    bağlayıcı simgesi). **Sohbet yapıldı** (yerelde): `sohbet.css` açık ve koyu `--ay-*`'a bağlı, sepya ve zümrüt
    kendi renkleriyle (ortak stil sepyayı açık, zümrüdü koyu sayar), giriş, tanıtım ve belge sayfaları da; Arapça ve
    Kur'ân metni eski boyunda (%125); yeni konuşmanın ayna figürlerinin (S13.23.4) yerinde simge. **Okuma platformu
    ve masa yapıldı** (yerelde): `oku-app.html`, `oku-usul.html`, masa şablonu ve D5 sayfalarının stili temel
    renklerde `--ay-*`, yazı tipleri ortak (`oku-veri.py` `tasarim/`'ı platforma kopyalar, masa `oku/tasarim/`'den
    alır); işlev renkleri (yapay zekâ mor, kaynak mavi, vurgu sarı) S28.7'ye kaldı. Girişin (`site_auth.py`) renkleri
    paletten, yazı tipi sistemin (giriş sayfası girişin arkasındaki dosyaları yükleyemez). **Yayında** (2026-12-12:
    `site`, `risale-kod`, `taslak`; platform, masa, giriş ve deneyler elle kurulup gönderildi).
  - S28.5 Simgeler ve paylaşım resimleri: favicon, PWA simgeleri; eklenti ve dizin simgeleri dizin başvuruları
    sonuçlanınca ("Sonra" › "Eklentilerin tam taşınması"). **Yapıldı** (2026-12-12, kullanıcının seçimleri: sekmede
    zeminsiz simge, ICO ve uygulama simgeleri kum zeminli, paylaşım kartı koyu zeytin, tarayıcı çubuğu sayfanın zemini;
    `4363bf7`, ayrıntı `KAYIT.md`). Çatıda ve sohbette, read. ve lab. simgeyi çatıdan alır. connect.'e dokunulmadı.
    **Yayında** (2026-12-12, `0c0430f`; sohbetin genel sayfası baş satırlarını iki kez yazıyordu, düzeldi).
  - S28.6 Instagram profil resmi (kullanıcının kararı, 2026-12-12: logo yeter, şablonlar "Sonra"ya). **Yapıldı**:
    `packaging/sosyal/profil-1080.png`, kum zeminli kare, çizim daire kırpmasının içinde (`tasarim.icons()`
    `profil-kum.svg`, `scripts/ikon-ayinedar.sh`). Kalan: kullanıcı hesaba yükler.
  - S28.7 Sitelerin tasarımında değişiklikler (kullanıcının isteği, 2026-12-12): logo, tema ve yazı tipleri
    uygulandıktan sonra (S28.4'ün ardından); sohbetin ek temaları (sepya, zümrüt) da burada konuşulur. Yeni
    konuşmanın karşılama figürü de burada (S28.4'te ayna figürlerinin yerine simge kondu, kullanıcı: "şimdilik uygun").
    Kullanıcının istekleri (2026-12-13): daha profesyonel görünüm. Baş bölümde ad ve logo yerine tanıtım ve ürünün
    kendisi, ölçülü hareket, daha kısa sayfa, paletin renkleri daha çok. Önerilenlerin hepsi kabul: menü tek satır
    ve telefonda açılır, geniş ızgara, tutarlı kartlar, ürün görüntüsü, sütunlu alt bilgi, tekrarsız ve savunmasız
    dil, örnek cevap sabit çerçevede "Cevabın tamamı" ile (kısaltılmadan). Sıra: önce çatının ana sayfası için
    taslaklar, seçilince alt sayfalar ve connect., en son sohbetin temaları ve işlev renkleri. İlk taslaklar (A kum
    ve zeytin, B koyu zeytin ve altın, C kütüphane renkleri): `claude.ai/artifact/1VqYnPeCbxvTbEcXukw1b4`.
    Kullanıcı önce paleti sordu (2026-12-13): az renk kalır, canlılık koyu ve açık alanlardan, ikinci ana renk yok,
    tek vurgu kil (altın uyarı rengiyle çakışır), hata kırmızısı kilden ayrılır, projeler aynı paletle. Kil panosu
    (açık kil `#a84c29`, koyu `#e48e66`, zemini `#f8ece4`/`#3a2a1e`, yeni hata `#9b1c31`/`#f08a9a`):
    `claude.ai/artifact/WHYGnvk9ZFNJFgNBYT1JpR`. Kullanıcı kili sevmedi (2026-12-13): palet bugünkü gibi kalır, yeni
    renk yok. Kütüphanelere renk verme işi tasarım adımından sonra. Aynı panoya bugünkü paletle üç yeni yön kondu
    (D yayın: ortalı başlık, kartsız, çizgili ve numaralı bölümler; E gece: koyu zeytin sayfa, kâğıt pencere, tek kum
    bandı; F simge ve tur: canlanan logo, sekmeli ürün turu; A karşılaştırma için kaldı, B ve C kalktı). Kullanıcının
    istekleriyle G (A'nın düzeni) ve H (D'nin düzeni): F'nin canlanan logosu Nasıl çalışır'da solda, sonra yavaşça
    döner, sağda kısa metin; baş bölümde E'nin hafif yeşil parıltısı; Nasıl çalışır ve Neye güvenebilirsiniz bandı
    koyu temada koyu yeşil, açık temada açık yeşil. Kullanıcı G'yi seçti (2026-12-13, ufak değişiklikler sonra
    konuşulacak). Alt sayfa taslakları G'nin çerçevesiyle, her sayfa türünden bir örnek, içerik bugünkü sayfalardan
    olduğu gibi: `claude.ai/artifact/Y9xNqWMc8nxuzdumC4hd98`; connect.'in menüdeki adı ("Âyinedâr · Eklentiler")
    öneri. Kullanıcı düzeni onayladı, connect.'in adı "Âyinedâr · Eklentiler" (2026-12-13). **Uygulandı ve yayında**
    (2026-12-13, üç adım, her birinde kullanıcı önizlemeyi onayladı; ayrıntı `KAYIT.md` › S28.7): iki sitenin çerçevesi
    ve alt sayfaları, ayinedar.org ana sayfası (G), connect. ana sayfası. Kalanlar: kütüphanelere renk, sohbetin
    temaları (sepya, zümrüt) ve işlev renkleri, karşılama figürü (G'nin küçük değişiklikleri S28.8'e ayrıldı).
    connect.'in sekme başlıkları, `og:site_name` ve paylaşım kartı da "Âyinedâr · Eklentiler" oldu (kullanıcının
    kararı, 2026-12-13; İngilizcede "Âyinedâr · Connectors"; ayrıntı `KAYIT.md` › S28.7).
  - S28.8 **G'nin küçük değişiklikleri ve sohbetin yeni görünümü** (kullanıcının kararları, 2026-12-13: "biraz
    uzayabilir, S28.8 olarak ele alalım"). Ana sayfanın on maddesi yapıldı (dalda `53aab76`; saydam sekme simgesi,
    kaydırdıkça ilerleyen örnek sohbet, aynanın çevresinde dönen kitaplar, başlıklarda Literata'nın "j"si, anlamlı
    çizimli üç renkli proje kartları, kısa güvence maddeleri), sohbetle birlikte yayımlanacak. Sohbet: amaç daha
    profesyonel görünüm. Onaylanan yön: tek parça soru kutusu (seçenekler içinde), üst bant kalkar (hesap önerisi sol
    panelin altında; hesapsız hak dolunca cevabın altındaki iletinin yanında "Hesap oluşturun"), Kaynaklar paneli cevap
    gelince açılır, tanıtım turu ilk cevaptan sonra, sabit tek başlık ve kategorisiz dört örnek, kaynaklar kart,
    telefonda tek satır üst çubuk. Temalar (sepya, zümrüt) ve işlev renkleri de bu adımda. Örnek alınan ürün yok.
    Taslak panosu: `claude.ai/artifact/7eHFvz2saftR6s9ocpC6h7`; kullanıcı "gayet başarılı" dedi, temalar kaldı,
    işlev renklerinde A (paletin içinde, yeni renk yok). Sohbet uygulandı (dalda `ae842be`; ayrıntı `KAYIT.md` ›
    S28.8). **Yayında** (2026-12-13, `bfa275a`; kullanıcı "uygun, mastera al ve yayınla"). Diğer sayfaların küçük
    değişikliklerini kullanıcı sonra söyleyecek.
- B20 **DeepSeek ile okuma turları** (kullanıcının kararları, 2026-12-06 ve 2026-12-07): B16'nın gece düzeni,
  yalnız sohbet yolu (`sohbet dene`, DeepSeek V4.1 Flash), her turda 5 konuşma × 5 soru. Sorular
  `tests/golden/b20_turlar.json`, dosyalar `data/interim/b20/tur-0N/`, kararlar `data/interim/b20/gece-20261207/kararlar.md`.
  - **Tur 1 ve 2 bitti** (2026-12-07, yayında `61d84a4`; ayrıntı `KAYIT.md` › B20): 50 cevap, yanlış bilgi yok;
    K2.1 ve K2.2 yapıldı, K1.1 D18'e. Sonraki turlar kullanıcı isteyince.
  - **Bilinen kusurlar** (B18'den kalanlar, kullanıcının kararı 2026-12-07; K-numaraları
    `data/interim/b16/gece-20261203/kararlar.md`'deki maddeler):
    - (1) Turlarda sınanacak bilinen hatalar (B18.3'ten): K4.2 eklentinin fıkıhta kaynaksız hükmü, K20.2 bağın
      gücünün müellifin sözüne hüküm diye kullanılması, K8.1 cevap dilinin kayması, K13.3 ve K10.1 müellifin olmayan
      metnin (talebe mektubu, Tarihçe'nin anlatımı) ona mal edilmesi, K29.4 Vakıf mealinin kaynağında çift tırnak
      (2:154, 4:78, 7:155), K11.1 "Cevşen" aramasında kelime başı, K7.3'ün damga kısmı.
    - (2) İbn Kesîr'in Sîre'sinde cümle sanılan 13 başlık (K13.2, K9.3 b; B18.2'den ayrılmıştı): `sire-ibn-kesir/56`'da
      önceki paragrafın cümlesi başlık olmuş, Hudeybiye'nin 380 parçası onun altında; Uhud gibi büyük bölümler
      başlıksız. Başlık ağacı değişir, eski kimlikler takma adla.
    - (3) Elmalılı'da birim sınırı kayması (B18.2 (D)'de görüldü): bazı yerlerde birimin âyet aralığı kaymış
      (Mâide'nin girişi, `elmalili/11/102-107`); yaygınlığı sayılmadı.
    - (4) B19 bitince turlar onun düzeltmelerini sınar, özellikle hadis soruları (B19.2 Tirmizî'nin hükmü bir
      cevapta ters okunmuştu, B19.5 hadis dosyasının Risale kısmı). B19 ayrı iş olarak kalır (kullanıcının kararı,
      2026-12-07).
- S13.20 **Arapça ve İngilizce arayüz** (eski S13 (10)): Arapça kısmı E8'den sonra, İngilizcesi E8'i beklemez
  (kullanıcının kararı, 2026-12-11); E8.6'nın Arapça okuyan ehil denetçisi Arapçayı sınar. Kur'ân hattı arayüzün diline bağlanır: Arapça arayüzde varsayılan Medine Mushafı, Türkçede Türk hattı;
  seçim gerekirse o zaman (sohbetin Kaynaklar paneli ve cevaptaki âyet bloğu; B9'dan, kullanıcının kararı 2026-12-02:
  Türkçe okuyucunun çoğu Türk hattıyla okur, Medine hattına ihtiyacı olan Arapça okuyucu S13.20 ile gelir).
  Kütüphane sayfasının (S27, `ayinedar.org/kutuphane.html`) İngilizcesi de bu işte (kullanıcının kararı,
  2026-12-11): `site-uret.py` `library_page`'in `en/library.html` karşılığı, çatının ve connect.'in İngilizce sayı
  kartları onun bölümlerine bağlanır, İngilizce menüye girer.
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
| S4.7 | Claude dizini: eklenti (plugin) "Risale-i Nur Library" 1.0.1 gönderildi (2026-11-23; depo `fatihebrarinan/risale-library-plugin` `54ebcd6`, yazar "Nur Hadimleri"). **Taramadan geçti (≈2026-11-25), kullanıcı yayın isteği gönderdi (2026-11-30).** Dört bağdaştırıcının adresini taşıdığı için Claude'da Risale'ye dizinden ulaşmanın yolu budur (S4.3). Yayına girince: Claude kurulum sayfalarının (`site/claude.html`, `en/`) başına dizinden plugin kurma yolu (bugünkü "Claude'a ekle" düğmesi ve elle ekleme ikinci yol; arama kelimesini ya da menü yolunu kullanıcı söyler), eklenti sayfaları ve belgeler, Yenilikler yazısı; S15'in kalanı: MCP hazır komutları ve skill'ler kip kaydından (`kipler.py`; incelemeler bitince, yeni sürüm yeniden taranır). Ret gelirse gerekçesine göre düzeltme, yeni sürüm (`version` artar). **Dizinde kabul alana kadar eklenti depoya dokunulmaz** (kullanıcının kararı, 2026-12-06): `packaging/claude-plugin/instructions.md`'de bekleyen değişiklik var (B18.3 K12.1: `cite`'ın `language`'ı ve Kaynaklar başlığı), kabulden sonra `claude-plugin.py build` ile yeni sürüm | Anthropic | |
| A5.6 | `count_places`'i (iç sayım aracı: kelimenin geçtiği yerler, tefsirde âyete toplanmış) herkese açmak. Bugün yalnız sohbetin iç erişimiyle çağrılır, hiçbir araç listesinde yok (`server.INTERNAL_TOOLS`). Dizin başvuruları sonuçlanınca bakılır: yayımlanmış listelemenin araç listesi değişince yeniden inceleme gerekebilir. Açılırsa model de "bu kavram bu eserde en çok nerede" sorusunu sayfa sayfa aramadan cevaplar (konu taraması skill'i, MCP kullanıcıları); açıklaması İngilizce yazılır, tool_snapshot beklenen farkıyla | Anthropic, OpenAI (dizin kararları) | |
| S4.1 | OpenAI: **Risale-i Nur Library, Hadith Library ve Tafsir Library kabul edildi ve yayımlandı (2026-11-30); Classical Islamic Library hâlâ incelemede.** Kurulum sayfaları dizinden ekleme yoluyla ve duyuru yayında (2026-11-30). Klasik kabul edilince: `site/chatgpt.html` ve `en/`'deki "henüz listede değil" satırları, eklenti sayfası (`klasik.html`, `en/classical.html`) ve belgeler. Dört başvuru **kullanıcının doğrulanmış kendi adıyla** ("Fatih Ebrar İnan"; site ve paket aynı adla, yayında; organizasyon adı "Risale MCP"). Risale "Risale-i Nur Library" adıyla yeniden gönderildi (2026-11-23); Hadis, Tefsir, Klasik paketleri, alan adı jetonları ve demo videolarıyla Risale'nin sonucu beklenmeden gönderildi (2026-11-23; hakeme notlar `docs/s4-dizin-basvurulari.md` §6–§7). İnceleme ≈1 ay. Klasik için ret gelirse gerekçesine göre düzeltme ve itiraz (e-postayı yanıtlayarak) | OpenAI | M7 |

Kapananlar (2026-11-12): E4 Kızıl İcaz'ın Türkçesi (gerek yok, "Biten"); Diyanet (izin yok, "Biten"); Osmanlıcanın
kaynağı (A2'nin ön şartı değil).

## Sonra (sırası belli değil; sıraya girince kimlik alır)

"Sonra" 2026-11-22'de baştan gözden geçirildi (kullanıcının kararı: her iş tek tek; sıraya girenler "Sıradaki"nde,
fikir olanlar "Fikirler"de, gereği kalmayanlar "Dondurulan"da). Kalanlar:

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
  - Sonra (ayrı iş): sitenin, proje talimatının ve dizin metinlerinin Arapçası.
  Model çağrısı yok (Voyage hariç): Pro'da yürür.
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

- S13.19.6 Cevabın uzunluğu (2026-12-12, yayında 65e1e23 ve 2b7a418, `sohbet`): sayfada herkese `Özlü · Ayrıntılı`,
  varsayılan özlü ("kısa" denmez); özlü cevap sorunun önünde sayısız bir not ve açık düşünme (26 genel soruda 68 →
  38,5 sn, cevap yarıya, 12 soruda iyi cevap 10'a karşı 9). Tur sınırı, ön arama ve kapalı düşünme denendi, bırakıldı
  (kapalı düşünmede okuma hataları iki kat). D17.6 ve S23.2'nin hesap seçicisi kalktı, hız için barındırıcı
  "Fikirler"de. Ayrıntı `KAYIT.md` › S13.19.6.
- B22 Sohbette ve sitelerde küçük düzeltmeler (2026-12-11, yayında a244925 ve 9c24a38, `risale-kod`): Vakıf meali
  okunur, sepyanın gri metni AA'nın üstünde, connect.'in simgesi Âyinedâr'ın, JSON-LD'de yayıncı Âyinedâr, sayılar
  işaretle; Instagram hesabı (`ayinedar.ai`) alt bilgilerde, paylaş menüsünden Instagram kartı kalktı, telefonda
  "Aradığınızı buldunuz mu?" düğmeleri tek satırda; `isarat-usul/`'de ilk alıntının kaynağı geri geldi. Ayrıntı
  `KAYIT.md` › B22.
- S27 Kütüphane sayfası (2026-12-11, yayında fd3f957, `yayin.sh site`): `ayinedar.org/kutuphane.html`, `site-uret.py` profillerin
  veritabanlarından ve katalogdan üretir (Risale gruplarıyla, Kur'ân, tefsir vefat sırasıyla, hadis rivayet sayısıyla,
  klasik ilimlere göre, fıkıhta mezhep); vefat OpenITI kimliğinden; menüde "Kütüphane"; çatının ve connect.'in Türkçe
  sayı kartları bölümlere bağlanır. Ayrıntı `KAYIT.md` › S27.
- S24 Paylaşım menüsü ve Instagram'dan sohbete yol (2026-12-11, yayında 9902d28): cevabın altında "Bu cevabı paylaş"; pencerede
  bağlantı ve WhatsApp (soru ve `?k=wa`'lı bağlantıyla); Instagram alıntı kartı yazıldı, sonra kaldırıldı (B22 (7));
  paylaşılan sayfada soru kutulu "Siz de sorun"; `?q=` ile dolu soru kutusu, `?k=ig|wa|paylasim` kişisiz sayılır;
  uygulama içi tarayıcıda "tarayıcıda açın" şeridi ve giriş sayfasında not (Instagram içinde deneme yapılamadı:
  kullanıcının hesabı yok).
  Ayrıntı `KAYIT.md` › S24.
- S26 Kullanımı ölçmek (2026-12-11, yayında de3ebfa): sohbette kişisiz olay sayaçları (`sayac.EVENTS`: Kaynaklar paneli, kaynak
  metni, "Türkçesi", kopyalama, örnek soru, paylaşım, paylaşılan sayfa, cevap bitmeden kapatma), geri gelme raporu
  (yalnız hesaplılar, kullanım kaydından), 👍/👎'nin yerine "Aradığınızı buldunuz mu?" (Evet, Kısmen, Hayır; kullanıcının
  kararı: yalnız son cevabın altında), gizlilik sayfaları. Ayrıntı `KAYIT.md` › S26.
- S23 Sohbette hız ve akış (2026-12-11; S23.1–S23.3 yayında, S23.4 dalda): süreler ölçülür (ilk metin 35 sn, süre modelin düşünmesinde, paralel
  araç kazancı 0,1 sn), düşünme denemesi (kapalıda ilk metin 15 sn ama okuma hataları iki kat; düşünme açık kalır,
  kullanıcının hesabındaki seçici 2026-12-12'de kalktı), akışta âyet ve geçici Kaynaklar. Ayrıntı `KAYIT.md` › S23.1–S23.4.
- B21 Biriken geçici dosyaların temizliği (2026-12-07): ≈24 GB silindi (prova veritabanları, eski kopyalar, birleşmiş
  worktree ve dallar, eski araç kayıtları), önlem `scripts/temizlik.py` ve `yayin.sh durum`'daki satır. Ayrıntı
  `KAYIT.md` › B21.
- B19 Hadis tarafında ertelenenler (2026-12-07, yayında): künyede kalıp zikir, kapsama ve kısa söz
  kuralları (kayıt yenilendi), Tirmizî ve Ebû Dâvûd'un sözü `collector_note`, Feyz ve Keşf'te yalnız lemma
  (şerhte anılan ayrı), numaralı künye, Arapça eserde Türkçenin işareti, API numarası metinle (çözülmeyen 51 → 3),
  hadis dosyasının Risale kısmı. K5.2 "Sonra"da. Ayrıntı `KAYIT.md` › B19 (planı da orada).
- B18 Gece turlarının kararları ve düzeltmeleri (2026-12-03 – 2026-12-07, yayında): gece dalının yayını, veri paketi
  (parça bölücüsü, başlık ağacı, Îcî'nin metni, Elmalılı'nın eşit adayları, mecmuanın kopuk paragrafı; eski
  kimlikler takma adla), 27 karar, Fihrist'in özet satırları. Kalanlar B20'nin bilinen kusurlarında.
  Ayrıntı `KAYIT.md` › B18 (planı da orada).
- D17 Sohbette hafif talimat, düşük çaba ve model (2026-12-03 – 2026-12-06, yayında): hafif ve samimi talimat,
  çaba `low`; beş model ölçüldü, kullanıcı kullanarak DeepSeek V4.1 Flash'ı seçti; OpenRouter'dan DeepInfra (yedek
  Pareto), sıfır veri saklama, ≈%37 ucuz; sohbetin varsayılanı, gizlilik ve şartlar sayfaları yeni. Ayrıntı
  `KAYIT.md` › D17 (planı da orada).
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
  adresle). Ayrıntı `KAYIT.md` › A6; `a6-orneklem` okuması gerekmedi (kullanıcının kararı, 2026-12-11).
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
