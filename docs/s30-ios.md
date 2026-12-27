# S30.10: App Store (iPhone)

2026-12-27'de yazıldı. Kaynağı uygulamanın kodu ve Apple'ın o gün okunan sayfaları (başvuru, inceleme kuralları, TestFlight, hesap
silme, tacir beyanı). Öneri olan yerler öneri diye yazılıdır, karar kullanıcınındır.

## Kullanıcının yapacağı

1. **Apple Developer Program'a bireysel başvuru.** Yıllık 99 $ (yerel fiyat başvuruda görünür). Şartı: iki aşamalı doğrulaması açık bir
   Apple hesabı, hesapta gerçek ad ve soyad (takma ad ya da proje adı onayı geciktirir), telefon ve açık adres (posta kutusu olmaz).
   - **Satıcı adı olarak kişinin gerçek adı görünür.** Proje adı ancak tüzel kişilikle (D-U-N-S numarası) görünür.
   - Apple'ın forumunda Türkiye'den başvuranların kimlik, adres ve ödeme adımında takıldığına dair çok sayıda ileti var. En belirsiz
     adım budur, bu yüzden en önce başlanır.
2. **iPhone'lu bir denemeci** (kendisi ya da yakını): ilk derlemeler gerçek telefonda görülür, bu bilgisayarda iPhone öykünücüsü yok.
3. **Expo hesabı** (ücretsiz): Mac olmadığı için iPhone paketi Expo'nun bulutunda derlenir. Ücretsiz planda ayda 15 iPhone derlemesi
   (fiyat sayfası, 2026-12). Uygulamanın kaynak kodu ve imza sertifikası Expo'ya gider, okuyucu verisi gitmez.

## Uygulamada yapılacak

| İş | Neden |
|---|---|
| Yazı tipleri iOS için de eklenir | `app.json`'daki liste yalnız `android` altında, iPhone'da Kur'ân ve Arapça yazısı gelmez |
| Kopyalandı bildirimi iOS karşılığıyla | `ToastAndroid` (`Bloklar.tsx`) iPhone'da bir şey göstermez |
| Yapay zekâ izni: ilk sorudan önce bir kez, sorunun hangi sağlayıcıya gittiğini söyleyen ve onay alan ekran | Kural 5.1.2(i): kişisel veri üçüncü taraf yapay zekâya gidiyorsa açıkça söylenir ve izin alınır |
| Klavye, geri kaydırma, panel ve çentik denemesi | Yalnız Android'de denendi |
| Bulutta derleme ayarı (`eas.json`), şifreleme beyanı | Yükleme için |

**Google girişi (öneri): ilk iPhone sürümünde olmasın.** Google düğmesi olursa kural 4.8 denk bir seçenek (Apple ile giriş) ister. Yalnız
kendi hesabımız olursa bu şart yoktur. Uygulama Google modülü yokken düğmeyi zaten gizliyor (`modules/google-giris`). Google'la hesap
açmış okuyucu "Parolamı unuttum" ile parola koyup aynı hesaba girer. İstenirse sonra Apple ile girişle birlikte eklenir: o zaman
sunucuya Apple belirtecinin denetimi, gizli e-posta adresleri ve hesap silinince Apple belirtecinin iptali de gerekir.

**Hazır olanlar:** hesapsız kullanım, uygulama içinden hesap silme, cevabı bildirme, inceleme hesabı, gizlilik sayfası.

## Mağazada yapılacak

- **Metin:** ad, alt başlık (30 karakter), açıklama ve anahtar kelimeler, `docs/s30-magaza.md`'deki metinden. Google Play adı geçmez.
- **Görseller:** iPhone ekran görüntüleri, gerçek telefondan ya da bulut öykünücüsünden.
- **Gizlilik etiketleri ve yaş derecelendirmesi:** Play formlarının cevaplarından.
- **Tacir beyanı (AB):** tacir değil (ücretsiz, reklamsız). Hesabın sahibi beyan eder.
- **Eserlerin izinleri:** kural 5.2.2 istenince yazılı izin gösterilmesini ister, `docs/izinler.md`'deki yazışmalar hazır bulunur.
- Gizlilik sayfasının uygulama bölümüne iPhone (Google Play yerine App Store) satırı.

## Sıra

1. Başvuru (kullanıcı), aynı anda uygulamadaki işler.
2. Hesap açılınca ilk derleme, denemecinin iPhone'unda Arapça ve genel deneme.
3. **TestFlight:** açık bağlantıyla 10 binden az kişi. İlk derleme Apple'ın incelemesinden geçer. Google'ın 12 kişi ve 14 gün şartı
   burada yok.
4. Hatalar düzelince App Store incelemesi. Reddedilirse gerekçeye göre düzeltilip yeniden gönderilir.
