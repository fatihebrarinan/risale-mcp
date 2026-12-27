# S30.7: Google Play'e girilecekler

Play Console'da doldurulacak alanların hazır cevapları. Kaynağı: kod, sohbetin gizlilik sayfası (`#uygulama`, `#hesap-silme`)
ve Google'ın yardım sayfaları (2026-12-23'te okundu). Biri değişirse öbürleri de değişir.

## Mağaza sayfası (Türkçe)

- **Ad** (en çok 30): Âyinedâr
  (kullanıcının önerisi, 2026-12-23. Herkese açılırken "Âyinedâr: İslâmî Kaynaklar" yeniden konuşulur: aramada konuyu söyler)
- **Kısa açıklama** (en çok 80): Kur'ân, hadis, tefsir ve Risale-i Nur'dan, yeri ve kaynağı gösterilen cevaplar.
- **Tam açıklama** (en çok 4000):

<!-- aciklama -->
Sorunuzu bugünün diliyle yazın, cevap eserlerin kendi sözleriyle ve yerleriyle gelsin.

Âyinedâr, İslâmî kaynaklar üzerine çalışan bir araştırma aracıdır. Yapay zekâ sorunuz için eserlere bakar, bulduğu yerleri okur ve cevabı alıntılarla yazar. Her alıntının yanında kaynağı vardır. Dokunun, o yeri öncesi ve sonrasıyla okuyun.

HANGİ KAYNAKLAR
• Kur'ân-ı Kerîm ve Türkiye Diyanet Vakfı meali
• Kütüb-i Sitte ve öbür hadis kitapları
• Taberî'den Elmalılı'ya klasik tefsirler
• Risale-i Nur Külliyatı
• Belâgat, kelâm, tasavvuf, siyer ve fıkıh eserleri

NELER YAPABİLİRSİNİZ
• Soru sorun, devam sorusuyla derinleştirin
• Özlü ya da ayrıntılı cevap seçin
• Kaynaklar panelinden alıntıların yerlerini açın
• Arapça metnin Türkçesini isteyin
• Bir cevabı bağlantıyla paylaşın
• Yazı boyutunu, Arapça için ayrıca, büyütün
• Açık ya da koyu görünümde okuyun

BİLMENİZ GEREKENLER
• Cevapları yapay zekâ yazar ve yanılabilir. Alıntılar eserlerin metniyle denetlenir, doğrulanamayan alıntı işaretli görünür.
• Âyinedâr tefsir yazmaz, fetva vermez, hadis hakkında hüküm vermez. Dinî hükümleri ehline sorun.
• Söyledikleri eser sahiplerine mal edilmez.
• Hatalı ya da uygunsuz bulduğunuz cevabı uygulamanın içinden bildirebilirsiniz.

ÜCRETSİZ VE REKLAMSIZ
Âyinedâr gönüllü ve bağımsız bir projedir. Hesap açmadan deneyebilirsiniz. Hesap açarsanız konuşmalarınız saklanır, yalnız siz görürsünüz ve dilediğiniz an silersiniz. Reklam ve izleme aracı yoktur.

Görüş ve hata bildirimi: destek@ayinedar.org
<!-- /aciklama -->

- **Kategori:** Kitaplar ve Referans. **E-posta:** destek@ayinedar.org. **Web sitesi:** https://ayinedar.org
- **Gizlilik politikası:** https://chat.ayinedar.org/gizlilik
- **Görseller:** `packaging/play/` (simge 512, öne çıkan görsel 1024×500, telefon ekranları), İngilizce sayfanınkiler
  `packaging/play/en/`. Yüklenecek kopyaları paketlerle birlikte `~/Android/play/`'de.

## Mağaza sayfası (İngilizce, S30.9)

Varsayılan dil test boyunca Türkçedir. İngilizce arayüzlü sürüm yüklenince bu sayfa çeviri olarak eklenir, herkese açılmadan önce
varsayılan dil İngilizceye çevrilir (kullanıcının isteği). Türkçe telefon Türkçe sayfayı görmeyi sürdürür.

- **App name:** Âyinedâr
- **Short description:** Answers from the Qur'an, hadith, tafsir and the Risale-i Nur, with sources.
- **Full description:**

<!-- description -->
Ask your question in everyday words, and read the answer in the words of the works themselves, with the place of every quotation.

Âyinedâr is a research tool for Islamic sources. For each question, AI searches the works, reads the passages it finds and writes an answer with quotations. Every quotation carries its source. Tap it to read the passage with what comes before and after.

THE SOURCES
• The Qur'an, with the Turkish translation of the Türkiye Diyanet Vakfı
• The Six Books and other hadith collections
• Classical tafsirs, from al-Tabari to Elmalılı
• The Risale-i Nur collection
• Works on rhetoric, theology, Sufism, the life of the Prophet and law

WHAT YOU CAN DO
• Ask a question and go deeper with follow-ups
• Choose a concise or a detailed answer
• Open the place of each quotation from the Sources panel
• Translate Arabic and Turkish passages into English
• Share an answer with a link
• Enlarge the text, with a separate setting for Arabic
• Read in light or dark mode

GOOD TO KNOW
• Answers are written by AI and can be wrong. Quotations are checked against the text of the works, and any that cannot be verified are marked.
• The works are in Arabic and Turkish. Quotations are shown in the original, and English translations are made by AI and labelled as such.
• Âyinedâr does not write tafsir, give fatwas or rule on hadiths. For religious rulings, ask a qualified scholar.
• What it says is not to be attributed to the authors of the works.
• You can report a wrong or inappropriate answer from within the app.

FREE, WITHOUT ADS
Âyinedâr is an independent volunteer project. You can try it without an account. With an account, your conversations are kept, only you see them, and you can delete them whenever you like. There are no ads and no trackers.

Feedback and problems: destek@ayinedar.org
<!-- /description -->

## Uygulama içeriği

| Soru | Cevap |
|---|---|
| Uygulama erişimi | Bütün özellikler hesapsız açılır. Hesap isteyen kısım (saklanan konuşmalar) için "Evet, kısıtlı bölüm var" denir ve inceleme hesabı verilir. Açıldı (2026-12-23), bilgileri `~/Android/play/inceleme-hesabi.txt`'de, depoda değil. Parolası değişirse formda da değişir |
| Reklam | Yok |
| Hedef yaş | **Öneri: 16–17 ve 18 üstü.** 13 altını seçmek aile politikasını getirir. Kullanıcının kararı |
| İçerik derecelendirmesi | Tür: referans. Şiddet, cinsellik, kumar, uyuşturucu yok. Kullanıcılar birbirine yazamaz. Yapay zekâ içerik üretir, içeride bildirme var. Paylaşım bağlantısı sorulursa: evet, kullanıcı kendi cevabını bağlantıyla paylaşabilir |
| Haber, sağlık, finans, devlet | Hayır |
| Tacir beyanı (AB, İngiltere) | Tacir değil: ücretsiz, reklamsız, satış yok. **Hesabın sahibi beyan eder**, son gün 1 Şubat 2027 |
| Hesap silme adresi | https://chat.ayinedar.org/gizlilik#hesap-silme |
| Hesabı silmeden veri silme adresi | https://chat.ayinedar.org/gizlilik#veri-silme |

Formlar 2026-12-23'te dolduruldu. İçerik derecelendirmesinde "Online içerik" evet (yapay zekâ içeriğini açıkça sayıyor), öbürleri hayır:
paylaşım yalnız web bağlantısı üretir, kullanıcılar uygulamada birbirini görmez (tarifi açık sayfalarda bulunamadı, yorumumuz). Hedef
yaş 16–17 ve 18 üstü. Finans özelliği yok. Harici pazarlama için öneri kapalı. **Yapay zekâ etiketi:** simge ve öne çıkan görsel evet
(logoyu Claude çizdi), ekran görüntüleri hayır (uygulamanın gerçek ekranı). Yeni görsel yüklenince aynı ayrım.

## Veri güvenliği formu

- Veri toplanıyor mu: **evet**. Aktarımda şifreli mi: **evet** (yalnız https). Silme istenebilir mi: **evet**.
- **Paylaşılan veri: yok.** Google'ın tanımında geliştirici adına ve talimatıyla işleyen hizmet sağlayıcıya (OpenRouter ve
  barındırıcıları, Voyage AI, Scaleway, Hetzner) gönderim paylaşım sayılmaz. Paylaşım bağlantısını kullanıcı
  kendisi açar, o da istisnadır.

| Veri türü | Ne | Zorunlu mu | Amaç |
|---|---|---|---|
| Kişisel bilgiler › E-posta adresi | Hesap açılırsa | İsteğe bağlı | Hesap yönetimi |
| Kişisel bilgiler › Kullanıcı kimlikleri | Hesapsızın rastgele anahtarı (günlük hak sayımı) | Zorunlu | Uygulama işlevi, kötüye kullanımın önlenmesi |
| Mesajlar › Uygulama içi diğer mesajlar | Sorular ve cevaplar ("chat content") | Zorunlu | Uygulama işlevi |
| Uygulama etkinliği › Kullanıcının ürettiği diğer içerik | Geri bildirim ve bildirme notları | İsteğe bağlı | Uygulama işlevi, analiz |
| Uygulama etkinliği › Diğer işlemler | Soru başına kullanım satırı (süre, metin miktarı, maliyet) | Zorunlu | Uygulama işlevi, analiz, kötüye kullanımın önlenmesi |

- **Toplanmaz:** konum, rehber, fotoğraf, dosya, ses, takvim, reklam kimliği, cihaz kimliği. Çökme kaydını uygulama
  göndermez, Google kendi toplar.
- IP adresi yalnız sunucunun belleğinde, özetlenerek sayılır, saklanmaz.

## Google Cloud (Google ile giriş)

**Çalışıyor (2026-12-23).** Sitenin girişindeki projede, web istemcisinin yanında **üç** "Android" istemcisi var: hepsinin paket adı
`org.ayinedar.app`, SHA-1'leri Play'in üç uygulama imzası anahtarının (gizli değildir):

1. Android 16 ve öncesinin klasik anahtarı: `80:89:CB:D3:D0:E2:20:5D:E4:72:77:BD:CF:9C:F9:7C:8F:17:40:C4`
2. Android 17'nin kuantum sonrası anahtarı: `15:8C:D6:77:5B:EE:5B:B3:5C:22:D5:FF:EF:C0:11:FB:A0:07:71:B9`
3. Android 17'nin ikinci klasik anahtarı: Play Console'dan alınır (aşağıda), değeri buraya yazılmadı

**Üçüncü anahtar nerede:** Play Console › Google Play ile korunanlar › Google Play Uygulama İmzalama'yı yönet. Sayfada ayrı bir
kopyalama yeri yok, **"bütün anahtarları kopyala"** üçünü birden verir. Yeni uygulamalar karma imzaya kendiliğinden girer, Android 17
paketi 2 ve 3 ile birlikte doğrular (Google'ın yardım sayfası: üç parmak izi de kaydedilir). Biri eksikse giriş "[16] Account reauth
failed" der. Hata ekranındaki `[1]` satırı imzaların **yalnız birini** gösterir, eksik olanı söylemez.

Anahtar değişirse yeni parmak izleri de eklenir, uygulamada ve sunucuda değişiklik gerekmez. Uygulama sunucunun verdiği web
istemcisinin kimliğini kullanır (`config.google_client_id`, `SOHBET_GOOGLE_ID`), kayıtlar onunla aynı projede olmalı. Yükleme
anahtarı (`2A:B2:19:FF:…`) kaydedilmez, telefona giden paketi Google yeniden imzalar. Elden kurulan deneme paketinde Google girişi
çalışmaz (şablonun deneme imzası).

## Sıra

1. Hesap doğrulanır, uygulama açılır (ad Âyinedâr, dil Türkçe, uygulama, ücretsiz).
2. Paket iç teste yüklenir (`scripts/uygulama-derle.sh magaza`), Google girişi için parmak izi alınır.
3. Mağaza sayfası, uygulama içeriği ve veri güvenliği doldurulur. Önce gizlilik sayfası yayında olmalı.
4. Kapalı test: en az 12 kişi, 14 gün kesintisiz (S30.8).

## Kapalı test (S30.8)

- Alpha kanalı, testçiler Google Grubu'ndan (adres yazılmaz, kişiler kendileri katılır). 0.4.1, incelemeye 2026-12-23'te
  gönderildi, aynı gün **yayında**. Üretim erişimi için sayaç: en az 12 kişi kayıtlı, 14 gün kesintisiz (ilk gün 3 kişi). Yani
  süre 12. kişi katılınca dolmaya başlar, başvuru en erken ondan 14 gün sonra. **12 kişi 2026-12-27'de tamamlandı**, 14 gün
  2027-01-10'da dolar (Play Console'un sayacı esas).
- **Davet:** mesajda iki bağlantı, önce grup, sonra test. Test bağlantısı grupta da ileti olarak durur. Grupta yalnız sahipler
  yazabildiği için görüşler destek adresine istenir.
- **Dahili teste katılan kişi kapalı teste giremez**, önce dahiliden çıkar. Dahili testin katılımcısı 12'ye sayılmaz.
- Grup ayarları: arama ve ileti görüntüleme "Web'deki herkes" (görüntüleme yalnız üyelere açıkken bağlantı dışarıdan "izniniz yok"
  dedi), katılım "Herkes katılabilir", yayın ve **üye listesi yalnız sahiplere**. Duyurular herkese açık olduğundan özel şey yazılmaz.
- Testçi üç adım atar, hepsi aynı Google hesabıyla: gruba katılır, teste katılır, Play'den kurar. En az 12 kişi 14 gün aralıksız
  kalmalı. Gelen görüşler not edilir, herkese açma başvurusunda sorulur.
