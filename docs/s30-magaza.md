# S30.7: Google Play'e girilecekler

Play Console'da doldurulacak alanların hazır cevapları. Kaynağı: kod, sohbetin gizlilik sayfası (`#uygulama`, `#hesap-silme`)
ve Google'ın yardım sayfaları (2026-12-23'te okundu). Biri değişirse öbürleri de değişir.

## Mağaza sayfası (Türkçe)

- **Ad** (en çok 30): Âyinedâr: İslâmî Kaynaklar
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
- **Görseller:** `packaging/play/` (simge 512, öne çıkan görsel 1024×500, telefon ekranları).

## Uygulama içeriği

| Soru | Cevap |
|---|---|
| Uygulama erişimi | Bütün özellikler hesapsız açılır. Hesap isteyen kısım (saklanan konuşmalar) için inceleme hesabı verilir, kapalı test öncesinde açılır |
| Reklam | Yok |
| Hedef yaş | **Öneri: 16–17 ve 18 üstü.** 13 altını seçmek aile politikasını getirir. Kullanıcının kararı |
| İçerik derecelendirmesi | Tür: referans. Şiddet, cinsellik, kumar, uyuşturucu yok. Kullanıcılar birbirine yazamaz. Yapay zekâ içerik üretir, içeride bildirme var. Paylaşım bağlantısı sorulursa: evet, kullanıcı kendi cevabını bağlantıyla paylaşabilir |
| Haber, sağlık, finans, devlet | Hayır |
| Tacir beyanı (AB, İngiltere) | Tacir değil: ücretsiz, reklamsız, satış yok. **Hesabın sahibi beyan eder**, son gün 1 Şubat 2027 |
| Hesap silme adresi | https://chat.ayinedar.org/gizlilik#hesap-silme |

## Veri güvenliği formu

- Veri toplanıyor mu: **evet**. Aktarımda şifreli mi: **evet** (yalnız https). Silme istenebilir mi: **evet**.
- **Paylaşılan veri: yok.** Google'ın tanımında geliştirici adına ve talimatıyla işleyen hizmet sağlayıcıya (OpenRouter ve
  barındırıcıları, Voyage AI, Anthropic, Scaleway, Hetzner) gönderim paylaşım sayılmaz. Paylaşım bağlantısını kullanıcı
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

Sitenin girişindeki projede yeni bir "Android" istemcisi açılır: paket adı `org.ayinedar.app`, SHA-1 parmak izi. İki parmak izi
gerekir: Play Console'un **uygulama imzası** (Test ve yayın › Uygulama bütünlüğü, ilk yüklemeden sonra görünür) ve elden
denenecek paketler için yükleme anahtarınınki (`keytool -list -v`). Sunucuda değişiklik gerekmez.

## Sıra

1. Hesap doğrulanır, uygulama açılır (ad, dil Türkçe, uygulama, ücretsiz).
2. Paket iç teste yüklenir (`scripts/uygulama-derle.sh magaza`), Google girişi için parmak izi alınır.
3. Mağaza sayfası, uygulama içeriği ve veri güvenliği doldurulur. Önce gizlilik sayfası yayında olmalı.
4. Kapalı test: en az 12 kişi, 14 gün kesintisiz (S30.8).
