# S31: App Store (iPhone)

2026-12-27'de yazıldı. Kaynağı uygulamanın kodu ve Apple'ın o gün okunan sayfaları (başvuru, inceleme kuralları, TestFlight, hesap
silme, tacir beyanı). Öneri olan yerler öneri diye yazılıdır, karar kullanıcınındır.

## Kullanıcının yapacağı

### 1. Apple hesabı ve geliştirici başvurusu

1. **Apple hesabı:** account.apple.com › hesap oluştur (tarayıcıdan olur, iPhone gerekmez). Ad ve soyad kimlikteki gibi (takma ad ya da
   proje adı değil), ülke Türkiye, gerçek doğum tarihi. E-posta ve telefon kodla doğrulanır.
2. **İki aşamalı doğrulama:** aynı sayfada "Oturum Açma ve Güvenlik" bölümünde açık olmalı.
3. **Başvuru:** developer.apple.com/programs/enroll › "Start your enrollment", tür **Individual**. Kimlikteki ad, telefon, açık adres
   (posta kutusu olmaz).
4. **Sözleşme ve ödeme:** yılda 99 $, yerel fiyat ekranda. Hediye kartı bakiyesi geçmez. Kimlik fotoğrafı istenebilir.
5. Takılırsa developer.apple.com/contact: Apple'ın forumunda Türkiye'den başvuranların kimlik, adres ve ödeme adımında takıldığına
   dair çok ileti var. En belirsiz adım budur, bu yüzden en önce başlanır.

**Satıcı adı olarak kişinin gerçek adı görünür.** Proje adı ancak tüzel kişilikle (D-U-N-S numarası) görünür.

**Durum (2026-12-27): ödemede takıldı, Apple desteğinin cevabı bekleniyor.**

- Web formu: "kartınızla yapmak istediğiniz ödeme için onay alınamadı". Denenenler: başkasının kredi kartı (kullanıcının kredi kartı
  yok), kendi banka kartı, noktalama işaretsiz adres. Bankaya istek hiç ulaşmamış.
- Apple Developer uygulaması: "Enroll Now" basılmıyor, bu hesapta uygulama üzerinden olmadığı yazıyor. Sebebi bilinmiyor (web'de başlayan
  başvuru ya da ülke olabilir).
- Apple'ın kuralı (program-enrollment sayfası): bireysel başvuruda kişi kendi kredi kartını kullanır, başkasınınki kullanılırsa başvuru
  gecikir ve kimlik fotoğrafı istenir. Hediye kartı bakiyesi geçmez.
- Cevap beklenirken ikinci Apple hesabı açılmaz. Yedek fikir: yakınının kredi kartına kullanıcının adına ek kart.

### 2. Aynı sırada

- **Expo hesabı** (expo.dev, ücretsiz): Mac olmadığı için paket Expo'nun bulutunda derlenir, ücretsiz planda ayda 15 iPhone derlemesi
  (fiyat sayfası, 2026-12). Uygulamanın kaynak kodu ve imza sertifikası Expo'ya gider, okuyucu verisi gitmez.
- **iPhone'lu bir denemeci:** bu bilgisayarda iPhone öykünücüsü yok.
- **Google Cloud'da iOS istemcisi** (Apple başvurusunu beklemez): sohbetin kullandığı projede Credentials › Create credentials › OAuth
  client ID › iOS, Bundle ID `org.ayinedar.app`. Çıkan kimlik (`…apps.googleusercontent.com`) `SOHBET_GOOGLE_IOS_ID` olur, gizli değildir.

### 3. Geliştirici hesabı açılınca (Certificates, Identifiers & Profiles)

1. **Identifiers › App IDs:** `org.ayinedar.app`, "Sign in with Apple" işaretli.
2. **Keys › +:** "Sign in with Apple" işaretli, bu uygulamaya bağlı. İnen `.p8` dosyası **yalnız bir kez** iner, saklanır.
3. **Services › Sign in with Apple for Email Communication:** sohbetin kod gönderdiği `ayinedar.org` ve `noreply@ayinedar.org` kaydedilir. Kaydedilmezse
   "E-postamı gizle" diyenlere kod ulaşmaz, geri döner. Alan adının SPF kaydı şart, DKIM öneriliyor.
4. Sunucunun ayarları `.env.sunucu`'ya: `SOHBET_GOOGLE_IOS_ID`, `SOHBET_APPLE_ID=org.ayinedar.app`, `SOHBET_APPLE_TEAM`,
   `SOHBET_APPLE_KEY_ID`, `SOHBET_APPLE_KEY` (`.p8`'in içi tek satır, satır sonları `\n`). Dördü tamam olmadan Apple düğmesi de iPhone'daki
   Google düğmesi de görünmez.

## Giriş ve inceleme riski

Karar (kullanıcı, 2026-12-27): iPhone'da **Google girişi var**, bunun şartı olan **Apple ile giriş de var**.

Kural 4.8: Google gibi bir girişi olan uygulama, yalnız ad ve e-posta alan, e-postayı gizlemeye izin veren ve izlemeyen denk bir giriş de
sunar. Risk yalnız Google tek başına konursa vardı (ret gerekçesi olur). Apple ile giriş bu şartı karşılar. Karşılığında iki iş gelir ve
ikisi de yapıldı: hesap silinince Apple'daki izin de iptal edilir, gizli e-posta adresleri tanınır.

## Uygulamada yapılanlar (S31.2, S31.3, gerçek iPhone'da denenmedi)

| İş | Nerede |
|---|---|
| Yazı tipleri: iPhone adı dosyanın içinden okur, iki dosya aynı adı taşıyordu. Aile adları dosya adından yazılır | `tasarim._app_names`, `app.json` |
| Yapay zekâ izni: ilk sorudan önce, metin ve sürüm sunucudan (kural 5.1.2(i)) | `App.tsx` `askConsent`, `sohbet_v1.ai_notice` |
| Soru pencereleri sistemin kendi penceresi: iPhone açık bir sayfanın üstüne ikinci pencere açmaz | `Parca.tsx` `ask`, `askText` |
| Kopyalandı bildirimi alıntının altında | `Bloklar.tsx` |
| Uygulama silinip yeniden kurulunca eski oturum gelmez (Anahtar Zinciri silinmez) | `yerel.ts` `NEW_ON_IPHONE` |
| Google girişi (sistemin giriş penceresi, PKCE), Apple ile giriş | `GirisYollari.ios.ts` |
| Sunucu: iOS istemcisinin belirteci, Apple belirtecinin denetimi, hesap silinince iptal | `sohbet_hesap.py`, `sohbet_v1.py` |
| Türkçe ve İngilizce bildirimi, şifreleme beyanı, `eas.json` | `app.json` |

Android paketine iPhone modülleri girmez (`package.json` `autolinking`, `tests/test_uygulama.py`).

**Gerçek iPhone'da bakılacaklar:** Arapça ve Kur'ân yazısının satır yüksekliği, klavye açılınca alttaki boşluk, uzun basınca kopyalama ile
metin seçmenin çakışması, basınca görünür tepki (Android'in dalgası orada yok), Ayarlar'dan girişe geçiş, Google ve Apple ile giriş.

**App Store adresi:** App Store Connect'te uygulama kaydı açılınca belli olan numara `App.tsx`'teki `STORE`'a yazılır.

**Derleme** (yalnız uygulamanın klasörü gider): `cd uygulama && EAS_NO_VCS=1 npx eas-cli@latest build -p ios --profile production`, sonra
`npx eas-cli@latest submit -p ios`. Komutlar hesap açılınca ilk kez çalışacak.

**Hazır olanlar:** hesapsız kullanım, uygulama içinden hesap silme, cevabı bildirme, inceleme hesabı, gizlilik sayfası.

## Mağazada yapılacak

- **Metin:** ad, alt başlık (30 karakter), açıklama ve anahtar kelimeler, `docs/s30-magaza.md`'deki metinden. Google Play adı geçmez.
- **Görseller:** iPhone ekran görüntüleri, gerçek telefondan ya da bulut öykünücüsünden.
- **Gizlilik etiketleri ve yaş derecelendirmesi:** Play formlarının cevaplarından.
- **Tacir beyanı (AB):** tacir değil (ücretsiz, reklamsız). Hesabın sahibi beyan eder.
- **Eserlerin izinleri:** kural 5.2.2 istenince yazılı izin gösterilmesini ister, `docs/izinler.md`'deki yazışmalar hazır bulunur.
- Gizlilik sayfalarına aşağıdaki satırlar.

## Gizlilik sayfasının iPhone satırları (taslak, kullanıcı okumadan yayımlanmaz)

Sohbetin `gizlilik.html` ve `en-privacy.html` sayfalarına, ilk TestFlight derlemesinden önce girer.

- "Âyinedâr'ın Android uygulaması" yerine: "Âyinedâr'ın Android ve iPhone uygulamaları".
- **iPhone'da yedek:** "iPhone'da iCloud yedeğini açtıysanız bunlar yedeğinize girer. Oturum anahtarı telefonun Anahtar Zinciri'nde durur,
  uygulamayı kaldırıp yeniden kurunca silinir."
- **iPhone'da Google ile giriş:** "iPhone'da Google'ın giriş sayfası sistemin güvenli penceresinde açılır. Alınan ve saklanan yine yalnız
  e-posta adresinizdir."
- **Apple ile giriş:** "Apple'dan e-posta adresinizi (gizlemeyi seçerseniz Apple'ın verdiği yönlendirme adresini) ve Apple'ın bu uygulama
  için size verdiği kimlik numarasını alırız. Adınızı istemeyiz. Bunların yanında, hesabınızı silince Apple'daki izni geri almaya yarayan
  bir anahtar saklanır. Hesabınızı silince hepsi silinir ve izin geri alınır."
- **Yapay zekâ izni:** "iPhone'da ilk sorunuzdan önce sorunuzun hangi hizmetlere gönderildiği söylenir ve izniniz istenir. İzin verdiğiniz
  yalnız telefonunuzda hatırlanır."
- **App Store:** "Uygulamayı App Store'dan kurarsanız Apple kurulumları ve telefon ayarlarınıza göre hata raporlarını kendi gizlilik
  politikasına göre toplar. Biz bunların kimseyi tanıtmayan sayılarını ve hata raporlarını görürüz."

## Sıra

1. Başvuru (kullanıcı). Uygulamadaki işler yapıldı.
2. Hesap açılınca ilk derleme, denemecinin iPhone'unda Arapça ve genel deneme.
3. **TestFlight:** açık bağlantıyla 10 binden az kişi. İlk derleme Apple'ın incelemesinden geçer. Google'ın 12 kişi ve 14 gün şartı
   burada yok.
4. Hatalar düzelince App Store incelemesi. Reddedilirse gerekçeye göre düzeltilip yeniden gönderilir.
