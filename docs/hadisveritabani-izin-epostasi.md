# Hadis Veritabanı (hadisveritabani.info) için izin e-postası (gönderildi, 2026-12-02)

E-postayı kullanıcı gönderir; köşeli ayraçlı yerleri kullanıcı doldurur. Telefon numarası depoya yazılmaz. İzin
gelmeden siteden hiçbir veri alınmaz.

## Site hakkında bilinenler (2026-12-02, tarayıcıda bakıldı)

- **Kim yürütüyor:** Meridyen Derneği, Hadis ve Siyer Araştırmaları Merkezi. İletişim sayfası (`/iletisim`): Altunizade
  Mah. Mahir İz Cad. No: 26 Kat: 3, Üsküdar/İstanbul; `hadisveritabani@meridyendernegi.org`; bir de iletişim formu.
  Yazılımı Renca Yazılım yapmış. Dernek ayrıca sonpeygamber.info'yu (2007'den beri) ve hakemli *Hadis ve Siyer
  Araştırmaları* dergisini (DergiPark, `hvsad`) yayımlıyor. 2022'deki açılış haberinde (Takvim, 27 Mart 2022) proje
  koordinatörü Fatma Ekinci, altı yıllık çalışma ve yaklaşık 283 bin rivayet deniyor; bu bilgiler güncel mi,
  doğrulanmadı (e-postada isim anılmadı, merkeze yazıldı).
- **İçerik:** her rivayette Arapça metin (harekeli, senet dahil), Türkçe tercüme (senet de tercüme edilmiş: "Bize
  Humeydî, ona Süfyân…"), kaynak ve numara (ör. `# HUM28` Müsned-i Humeydî, c.1, s.163; `# İM004227-2` İbn Mâce, Zühd,
  26), sahâbî, "Senedi ve Konuları" bölümü, açıklama ve tahric alanları, sesli okuma. Tercümelerde onay süreci var:
  "Tercümesi onaylanmamış olan hadisler arama sonuçlarında listelenir, ancak onaylanıncaya kadar tercümesi gösterilmez"
  (ana sayfa); sıralama "terceme teyiti", "açıklama", "terceme onayı" diye kademeli.
- **Rical:** 13.804 râvî kaydı: meşhur adı, tam adı, derecesi (sahâbî, tâbiîn, etbâu't-tâbiîn…), güvenilirliği, doğum ve
  vefat yılı, yaşadığı yerler, senetteki sırasına göre rivayet sayıları. Ayrıca **Hoca - Öğrenci** ilişkileri ve
  **Kavramlar** (hadis usulü terimleri, Arapçasıyla tanımları).
- **Kullanım koşulları** (`/kullanim-kosullari`, son güncelleme 14 Mayıs 2026): içerik "izin verilen kişisel kullanım
  sınırları içinde" kullanılabilir; "kaynak gösterilmeden, ticari amaçla, toplu şekilde veya sistematik olarak
  kopyalanması, çoğaltılması, yayımlanması ya da yeniden dağıtılması yasaktır"; "otomatik sorgular, izinsiz veri
  çekme" de yasak. Site otomatik istemcilere 403 veriyor. **Bu yüzden siteden veri çekilmez; e-posta veri dosyası ya da
  erişim yolu ister.**

## Bizim için değeri

- **Türkçe tercüme (HA4, dondurulmuş tercüme programı):** bugün hadis kitaplarının Türkçesi yok, model kendi tercümesini
  "Yapay zekâ tercümesi" damgasıyla veriyor. Mütercimi bir kuruma bağlı, onay sürecinden geçmiş tercüme HA4'ün aradığı
  şeydir ("mütercimi belli ve izinli kaynak").
- **Rical ve hoca-öğrenci:** hadis sunucusunda râvî bilgisi yok; `search_hadith(narrator)` yalnız senette ad arıyor.
- **Eşleme:** onların kimlikleri kitap kısaltması ve numara (`HUM28`, `İM004227`); bizim kitaplarımız OpenITI
  baskılarının numarasıyla. Eşleme kitap, numara ve metinle yapılır; baskı farkı olabilir (Hadith API'de olduğu gibi).
- Hüküm verilmez kuralı değişmez: derece ve güvenilirlik yine "kaynağın dediği", sitenin adıyla.

## Gönderilen metin

Kullanıcı "otomatik veri çekilmez" maddesini çıkarıp gönderdi (2026-12-02): izin gelirse veri çekmek de seçenek kalsın. Konuya ve izin cümlesine "hadis" de eklendi: ileride sitenin hadis metinleri de alınabilsin.

**Kime:** hadisveritabani@meridyendernegi.org

**Konu:** Hadis Veritabanı'nın hadis ve tercümeleri için izin talebi

Selamün aleyküm,

Ben [Ad Soyad]. Gönüllü olarak Âyinedâr'ı (https://ayinedar.org) yürütüyorum. Âyinedâr, sorulara Kur'ân, hadis
kitapları, tefsirler ve Risale-i Nur'dan, alıntıları metinle denetleyerek ve kaynağını göstererek cevap veren ücretsiz,
reklamsız bir yapay zekâdır. Hadislere hüküm vermez.

Hadislerin güvenilir bir Türkçesi elimizde yok. Onaylı hadislerinizi, tercümelerinizi ve rical bilgilerinizi kullanmak için izninizi
rica ediyorum. Şartlarımız şunlar:
- Her tercümenin yanında adınız ve rivayetin sitenizdeki sayfasına bağlantı bulunur.
- Metin değiştirilmez, ayrıca yayımlanmaz, onaylanmamış tercüme kullanılmaz.
- Şartınız varsa uyarım, vazgeçerseniz çıkarırım.

Hizmetinizden dolayı Allah razı olsun.

Saygılarımla,
[Ad Soyad]
[e-posta] · [telefon]

## İzin gelirse

- `docs/izinler.md` ve `catalog/permissions.py` (kaynak adı "Hadis Veritabanı (Meridyen Derneği)").
- Verinin biçimine göre hadis kütüphanesiyle eşleme (kitap, numara, metin); tercüme `hadis` profilinde rivayetin
  yanında, kaynak adı ve sayfa bağlantısıyla; rical ayrı katman.
- HA4 ve tercüme programının ilgili maddesi çözülür (`PLANLAR.md` "Dondurulan").
