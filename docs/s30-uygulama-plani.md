# S30. Telefon uygulaması: plan (2026-12-23)

Karar ve gerekçe `PLANLAR.md` › S30'da. Bu belge ekranları, API sözleşmesini, girişi, ilk sürümün sınırını ve adımları
tutar. Sonunda kullanıcının vereceği kararlar var.

**İlke:** uygulama ince, sunucu kalın. Alıntıyı ayırmak, numaralamak, damgalamak, Arapçanın kodlamasını düzeltmek
sunucunun işidir. Uygulama yalnız hazır blokları çizer. Sebep: mağazadaki eski sürümler aylarca yaşar, sunucudaki
hata bir yayınla düzelir, telefondaki düzelmez.

## Bugünkü durum (koddan ve kayıtlı cevaplardan)

- **Uçlar hazır:** soru, kopan cevaba yeniden bağlanma, konuşmalar, metin, geçtiği yerler, tercüme, paylaşım, geri
  bildirim, ayarlar. Hepsi çerezle çalışıyor.
- **Cevap tek parça markdown.** Alıntı, âyet, yer listesi ve kaynak numarasını `sohbet.js` ayırıyor. Bu mantık sunucuya
  geçmeli.
- **Ölçüm:** yerelde kayıtlı 827 tekil cevabın yapıları sayıldı.

| Yapı | Cevap | Blokta karşılığı |
|---|---:|---|
| Alıntı | 689 | `quote` (2630 alıntının 2565'inin kaynak numarası var) |
| Liste, numaralı liste | 578, 22 | `list` |
| Kapalı ek (`:::ek`) | 504 | `fold` |
| Başlık | 185 | `heading` |
| Geçtiği yerler (`:::yerler`) | 65 | `places` |
| Doğrulanamayan alıntı taşıyan | 44 | `quote` içinde `verified: false` |
| Sayfanın da bilmediği (tablo, iç içe liste) | 4 | düz metin |

- 2630 alıntının 810'unun hemen ardında "Yapay zekâ tercümesi:", 44'ünün ardında meal satırı var. Etiket sabit, çevirici
  onu alıntıya bağlayabilir.
- **Yorum ayrı blok değildir** (kullanıcının kararı, 2026-12-23: "cevap bir olsun"). Modelin sözü `paragraph`'tır,
  sözleşmede yorum için ayrı tür ya da alan açılmaz.
- **Numarasız 65 alıntı** numarasız gösterilir, kaynak uydurulmaz.

## API sözleşmesi (`/api/v1/`)

Sitenin bugünkü uçları (`/api/…`) değişmez, v1 onların yanına gelir ve aynı işi çağırır (soru hattı, kota, denetim tek).

### Uyum kuralları

1. v1'de alan silinmez, anlamı değişmez, yalnız yeni alan eklenir. Bozan değişiklik v2 olur.
2. Her blok `type` ve `text` (düz metin karşılığı) taşır. Uygulama tanımadığı bloğu `text`'iyle gösterir. Böylece A7'nin
   yeni blokları eski sürümü bozmaz.
3. Uygulama her istekte sürümünü söyler (`X-Ayinedar-App: android/1.0.0`). `config` en eski desteklenen sürümü verir,
   daha eskisi "Güncelleyin" ekranı görür.
4. Hatanın sabit bir kodu vardır (`quota`, `guest_quota`, `budget`, `busy`, `signed_out`, `not_found`, `invalid`,
   `upgrade`, `server` …, tamamı `sohbet_v1.CODES`), yanında okuyucuya gösterilecek ileti. Uygulama iletiye değil koda bakar.
5. Alan adları İngilizcedir.

### Cevap

```json
{
  "v": 1,
  "lang": "tr",
  "blocks": [
    {"type": "paragraph", "text": "Sabır üç kısımdır.",
     "spans": [{"t": "Sabır "}, {"t": "üç kısımdır", "b": true}, {"t": ". "}, {"ref": 1, "id": "lemalar/2/…/c010"}]},
    {"type": "quote", "layer": "tefsir", "script": "arabic", "verified": true, "refs": [{"n": 2, "id": "…"}],
     "text": "…", "spans": [{"t": "…"}],
     "translation": {"by": "ai", "label": "Yapay zekâ tercümesi", "text": "…"}},
    {"type": "fold", "title": "…", "text": "…", "blocks": []},
    {"type": "places", "title": "…", "text": "…", "lists": []}
  ],
  "sources": [
    {"n": 1, "id": "lemalar/2/…/c010..c012", "layer": "risale", "header": "Lem'alar › İkinci Lem'a",
     "label": "“…” ile başlayan 3 cümle", "source_name": "e-Risale", "verified": true}
  ]
}
```

- **Biçimin tamamı** `uygulama/api-v1.schema.json`'dadır, sunucunun testi onunla denetler. `text` numarasızdır,
  içindeki satır arası korunur. Bir alıntının birkaç yerinin art arda gelen mealleri tek `translation`'dadır.
- **`script`:** `quran`, `arabic`, `latin`. Yazı tipi ve yönü buna göre.
- **`layer`:** `kuran`, `hadis`, `tefsir`, `risale`, `klasik`. Rengi ve yazı tipini uygulama buna göre seçer.
- **`translation.by`:** `ai` (yapay zekâ), `publisher` (nâşirin meali), `vakif` (Türkiye Diyanet Vakfı). Üçü
  karıştırılmaz, etiketi sunucu yazar.
- **Kaynak numarası cevap başınadır** (varsayımım). Site bütün konuşmaya tek kaynakça tutuyor, çünkü yanda paneli var.
  Telefonda Kaynaklar her cevabın altında durur. Komşu cümlelerin birleşmesi sitedeki kuralla, sunucuda yapılır.
- Âyetin ve Risale Arapçasının görüntü çevirisi (`quranText`) sunucuda uygulanır.

### Akış

Server-Sent Events sürer, olaylar numaralıdır (`id:`), kopan bağlantı kaldığı yerden devam eder (B13 hazır).

| Olay | İşi |
|---|---|
| `job` | İlk olay: soru, konuşma, mod (yeniden bağlanan uygulama ekranı bundan kurar) |
| `status` | Ne yapılıyor ("Hadis kitaplarında aranıyor"), `step` doğruysa adımlar listesine girer |
| `block` | `{i, count, block}`: i'nci bloğun son hâli, `count` o anki blok sayısı. Yazılan blok saniyede en çok 4 kez yenilenir |
| `reset` | Ara metin silindi, yeniden yazılıyor |
| `done` | Denetlenmiş cevabın tamamı. Numaralar burada kesinleşir |
| `error` | Kod ve ileti |

Akış sırasında da blok gittiği için uygulamada markdown okuyan kod hiç olmaz. İşin olayları sitenin SSE satırı olarak
saklanır, v1 onları okuyup kendi olaylarına çevirir, sitenin aldığı satırlara dokunulmaz. Kopan bağlantı
`ask/stream?from=<son id>` ile döner: önce `reset` ve blokların o anki hâli gelir, sonra yenileri. Uygulama `done` ya da
`error` olayını alınca `ask/received` ile bildirir, cevap o zaman bellekten silinir (bildirilmezse en çok bir saat).

### Uçlar

| v1 | Karşılığı | Not |
|---|---|---|
| `GET config` | yeni | en eski sürüm, kütüphaneler, örnek sorular, duyuru |
| `POST guest` | yeni | hesapsız cihaz anahtarı |
| `POST auth/google/nonce`, `auth/google`, `auth/login`, `auth/code`, `auth/redeem`, `auth/logout`, `GET auth/code/status` | `google`, `giris`, `kayit`, `parola`, `cikis` | JSON |
| `GET me`, `POST me/settings`, `POST me/delete` | `api/durum`, `api/ayarlar`, `hesap` | |
| `POST ask`, `GET ask/stream`, `POST ask/received` | `api/sor`, `api/sor/devam` | |
| `GET conversations`, `conversation`, `POST conversation/rename`, `conversation/delete` | `api/konusma…` | eski cevaplar da okunurken bloğa çevrilir |
| `GET text`, `GET places`, `POST translate` | `api/metin`, `api/yerler`, `api/tercume` | |
| `POST share`, `share/delete`, `GET shares` | `api/paylas…` | bağlantı yine `chat.ayinedar.org/p/…` |
| `POST feedback`, `POST report` | `api/geri-bildirim`, yeni | bildirme aşağıda |

### Denetim

- 827 kayıtlı cevabın hepsi çevrilir: markdown'daki her kelime bloklarda da var mı, her numara bir kaynağa gidiyor mu,
  tanınmayan yapı kaldı mı. Ölçüt sıfır kayıp.
- Küçük bir seçme testlere girer. JSON şeması depoda durur, uygulamanın tipleri ondan üretilir.
- Sitenin kendi çıktısı değişmediği mevcut testler ve `sohbet-arayuz-dene.py` ile görülür.

## Giriş ve güvenlik

- **Oturum:** çerez yerine `Authorization: Bearer`. Aynı `sessions` tablosu, sunucuda yine yalnız özeti durur. Telefonda
  şifreli depoda (Android Keystore) tutulur, yedeğe girmez.
- **Süre:** sitede 30 gün sabit. Uygulama kullanıcısını ayda bir dışarı atmak olmaz: 90 gün, kullandıkça uzar
  (varsayımım). Parola yenilenince hepsi kapanır.
- **Google girişi:** telefonun kendi hesap seçicisi, sonuç kimlik belirteci. **Dikkat:** sitede belirteç doğrudan
  Google'dan geldiği için imzası denetlenmiyor (`google_email`). Uygulamada belirteci istemci getirir, bu yüzden imza
  Google'ın açık anahtarlarıyla mutlaka denetlenmeli, yoksa herkes başkasının hesabına girebilir. Bugünkü fonksiyon bu
  yol için kullanılmaz. Gereken paketler (`pyjwt`, `cryptography`) ortamda kurulu.
- **E-posta:** bugünkü 6 haneli kod ve parola akışı, sınırları ve kilit kuralıyla.
- **Hesapsız soru:** cihaz başına günde 3. Bağlantı başına 10 sınırı uygulamada sorun çıkarır: mobil operatörler çok
  sayıda telefonu aynı adresten çıkarabilir, ilgisiz kişiler birbirinin hakkını bitirir. Öneri: uygulama anahtarı taşıyan
  istekte bağlantı sınırı 100, yeni anahtar verme sayısı da bağlantı başına sınırlı. Anahtar taklit edilebilir, asıl
  koruma hesapsız soruların günlük 2 $ tavanıdır. Kötüye kullanım görülürse Play Integrity eklenir.

## Ekranlar

1. **Soru:** soru kutusu, `Özlü · Ayrıntılı`, birkaç örnek soru. Uygulama doğrudan buraya açılır, giriş istemez.
2. **Cevap:** adımlar, akan bloklar, altında Kaynaklar. Alıntıya basılı tutunca kaynağıyla kopyalanır. Altta paylaş,
   "Aradığınızı buldunuz mu?", "Bu cevabı bildir". Devam sorusu aynı ekranda.
3. **Kaynak:** [1]'e ya da Kaynaklar satırına dokununca alttan açılan sayfa: adres, alıntı işaretli, öncesi ve devamı,
   Arapçada "Türkçesi". Tam ekrana büyür.
4. **Geçmiş:** konuşmalar, ad değiştirme, silme. Hesapsızda yalnız telefondaki konuşma ve hesap açma çağrısı.
5. **Hesap ve ayarlar:** giriş, saklama ayarı, paylaşım bağlantıları, tema, yazı boyutu (Arapça ayrı), hesabı sil,
   gizlilik, hakkında ve kaynak sahipleri.

Görünüm S28'in kimliğinden: renkler `tasarim.py`'den üretilen bir TypeScript dosyasıyla gelir. Yazı tipleri bugün
`woff2`, Android bunu uygulama içinde yüklemez, `tasarim.py` aynı kaynaktan `ttf` de üretecek. TalkBack etiketleri ve
sistemin yazı büyütmesi baştan gözetilir.

## İlk sürümün sınırı

| İlk sürümde | Sonra |
|---|---|
| Soru, akan cevap, Kaynaklar, bağlamla okuma | Mod seçici (sunucu modu kendisi seçiyor) |
| Hesapsız soru, Google ve e-postayla giriş | Lügat (kelimeye dokunma), ilk ek adayı |
| Geçmiş, paylaşım, geri bildirim, bildirme | Paylaşılan bağlantının uygulamada açılması |
| Arapçanın Türkçesi | Çevrimdışı külliyat (önce e-Risale ve risaleoku'ya haber) |
| Açık ve koyu tema, yazı boyutu | Bildirim, widget, iOS |
| Türkçe arayüz, metinler ayrı dosyada | İngilizce arayüz (0.4.0'da geldi, S30.9) |
| Hesap silme | |

## Teknik seçim

- **React Native ve Expo, TypeScript.** Prototip Expo SDK 58 ile (React Native 0.88). Çerçevenin kesinleşmesi
  kullanıcının telefondaki denemesinden sonra.
- **Derleme bu bilgisayarda**, `scripts/uygulama-derle.sh` (gerekenler başında: JDK 17 ve Android SDK `~/Android`
  altında). Expo hesabı ve bulutu gerekmez. Yazı tipleri ve renkler `risale_mcp.tasarim uygulama` ile üretilir.
- **Üçüncü taraf SDK yok:** reklam, analitik, çökme servisi konmaz. Çökmeler Play Console'un kendi raporundan izlenir.
- **Mağaza beklemeden güncelleme ilk sürümde kapalı** (varsayımım): Expo'nun sunucusuna istek göndermek gizlilik
  sayfasını değiştirir. Gerekirse kendi sunucumuzdan verilir. İnce uygulama ilkesi ihtiyacı zaten azaltır.
- **İmza anahtarı** depoya girmez, yedeği ayrı yerde. Play App Signing açılır.

## Google Play şartları (resmî sayfalardan, 2026-12-23)

- **Kapalı test:** kişisel hesapta en az 12 kişi, kesintisiz 14 gün. Başvuruda testçilerin özellikleri kullanıp
  kullanmadığı, ne dedikleri ve neyin değiştiği soruluyor, zayıf kullanımda test uzatılabiliyor. İnceleme çoğu zaman 7
  gün ya da daha kısa. ([kaynak](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en))
- **Herkese görünen bilgi:** kişisel hesapta yasal ad, ülke ve geliştirici e-postası. Tam adres yalnız para
  kazanılıyorsa. Geliştirici adı yasal addan farklı olabilir ve değiştirilebilir.
  ([kaynak](https://support.google.com/googleplay/android-developer/answer/13628312?hl=en))
- **Hesap silme:** uygulamanın içinden ve uygulamayı yeniden kurdurmayan bir web adresinden.
  ([kaynak](https://support.google.com/googleplay/android-developer/answer/13327111?hl=en)) Web adresi hazır:
  `chat.ayinedar.org/hesap`. Girişsiz açanı giriş sayfasına yolluyor, oraya nasıl silineceğini anlatan kısa bir sayfa
  eklenir.
- **Yapay zekâ içeriği:** sakıncalı cevabı uygulamadan çıkmadan bildirme.
  ([kaynak](https://support.google.com/googleplay/android-developer/answer/13985936?hl=en)) "Bu cevabı bildir" soruyu ve
  cevabı ekibe gönderir, bunu göndermeden önce açıkça söyler.
- **Hedef sürüm:** Android 16 (API 36).
  ([kaynak](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en))
- **Doğrulanmadı:** kayıt ücretinin tutarı (25 $ diye biliyoruz) ve hesap açarken istenen kimlik belgesi bu sayfalarda
  yazmıyor, açarken görülecek.

## Gizlilik

Değişecek sayfalar: sohbetin gizlilik sayfası ve çatınınki. Yeni olanlar: cihaz anahtarı, uygulama sürümü, bildirilen
cevabın saklanması, Google Play'in kendi topladıkları. Veri güvenliği formu bu sayfayla satır satır tutmalı.

## Bütçe (S30.3)

Aralık ölçümlerinde cevap başına maliyet ortalama 0,003–0,004 $ (B20'nin 1. ve 2. turu, 15–25 soruluk setler). Bugünkü
sınırlar buna göre yaklaşık şu kadar cevap kaldırır:

| Tavan | Cevap |
|---|---|
| Günde 5 $ | 1250–1650 |
| Ayda 100 $ | 25–33 bin, günde ortalama 830–1100 |
| Hesapsız, günde 2 $ | 500–650 |

Darlık günlükte değil aylık tavanda. Bugünkü kullanımla (30 günde 27 kullanıcı) çok uzak, tanıtımla birlikte yeniden
bakılır.

**Gerçek kullanımla (sunucudan, 2026-12-23):** son 30 günde 390 cevap, 2,42 $. Son 14 günde özlü cevap ortalama 0,0025 $,
ayrıntılı 0,0060 $. En yoğun gün 40 soru, 0,17 $. Bu ortalamalarla ayda 100 $ yaklaşık 16–40 bin, günde 5 $ yaklaşık
830–2000 cevap kaldırır. Öneri: sınırlar kapalı testte ve ilk yayında değişmesin (günde 2 $'ı geçince bildirim zaten geliyor).

## Adımlar

Her adımın sonunda durulur, kullanıcı görür.

| Adım | İş | Kullanıcının göreceği |
|---|---|---|
| S30.4 | Bu belge | Belge ve kararlar |
| S30.1 | API: blok çevirici, akış, giriş, uçlar | Aynı cevabın sitedeki hâli ve bloklardan çizilmiş hâli yan yana (lab) |
| S30.5 | Prototip: tek soru, akış, Arapça, kaynak sayfası | Kendi telefonunda APK |
| S30.6 | İlk sürümün tamamı | Yeni APK |
| S30.7 | Mağaza: gizlilik, veri formu, görseller, açıklama, bütçe | Mağaza sayfasının taslağı |
| S30.8 | Kapalı test (A7.0'ın fotoğrafı bu sırada, S30.2), düzeltmeler, başvuru, yayın | Mağazada Âyinedâr |

**S30.5'te Arapça için bakılacaklar:** harekelerin üstten ve alttan kesilmemesi, satır aralığı, uzun âyet, Türkçe cümle
içindeki Arapça, [1] numarasının sağdan sola metindeki yeri, seçip kopyalama, en büyük yazı boyutu, eski bir Android.
Geçmezse çerçeve kararı yeniden açılır.

## Riskler

| Risk | Karşılığı |
|---|---|
| Arapça dizgi Android'de bozulur | En başta, prototipte bakılır |
| Testçiler kurup kullanmaz, Google testi uzatır | 12'den fazla kişi, her haftaya küçük bir görev |
| Bloğa çevirmede metin kaybı | 827 cevapta otomatik denetim, `text` yedeği |
| Eski sürüm mağazada kalır | Uyum kuralları, en eski sürüm sınırı |
| Aynı hesap sitede ve uygulamada aynı anda sorar | Bugün hesap başına tek süren cevap var, biri "sürüyor" iletisi alır. Bir cihazın aldığı cevabın öbüründen silinmemesi S30.1'de denetlenir |

## Kullanıcının kararları (2026-12-23)

1. **Paket adı** `org.ayinedar.app`: uygulamanın Play Store'daki değişmez kimliği, okuyucu görmez.
2. **Mağazada görünen e-posta** `destek@ayinedar.org`. **Geliştirici adı bekliyor** ("Âyinedâr" ya da "Nur Hadimleri").
   Hesap açılırken gerekir, sonradan değiştirilebilir.
3. **Kodun yeri** bu depoda `uygulama/`.
4. **İlk sürümün sınırı** yukarıdaki tablodur.
5. **Yorum ayrı blok olmaz**, cevap tek parçadır.
6. **Bütçe** şimdilik iş değil, yayından önce bir kez bakılır (S30.3).
