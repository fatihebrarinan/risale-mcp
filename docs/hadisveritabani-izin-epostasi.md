# Hadis Veritabanı (hadisveritabani.info) için izin e-postası (taslak, 2026-12-02)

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

## Taslak

**Kime:** hadisveritabani@meridyendernegi.org

**Konu:** Hadis Veritabanı'nın tercüme ve rical verilerinin kaynağa bağlı, ücretsiz bir yapay zekâ hizmetinde
kullanılması için izin talebi

Muhterem Meridyen Derneği Hadis ve Siyer Araştırmaları Merkezi yetkilileri,

Selamün aleyküm. Ben [Ad Soyad]. Gönüllü olarak, ticari olmayan bir proje yürütüyorum: Âyinedâr (https://ayinedar.org).

Âyinedâr, sorulara İslâm ilimlerinin kaynaklarından, kaynağını göstererek cevap veren ücretsiz bir yapay zekâdır.
Kütüphanesinde Kur'ân-ı Kerîm, 19 hadis kitabı (Kütüb-i Sitte, Muvatta, Müsned, Müstedrek, Mecmaü'z-Zevâid ve
diğerleri, yaklaşık 170 bin rivayet), 15 klasik tefsir, Risale-i Nur Külliyatı ve İslâm ilimlerinin klasikleri var.
Okuyucu sorusunu sohbet sayfasında (https://chat.ayinedar.org) sorabildiği gibi, Claude ve ChatGPT gibi yapay zekâ
asistanlarına eklenti olarak da bağlayabiliyor (https://connect.ayinedar.org).

Çalışmanın esası şudur: yapay zekâ cevabını yazmadan önce kitapları okur, dayandığı her sözü kitabın kendi metninden
alıntılar, bu alıntılar metinle karşılaştırılarak denetlenir ve her biri kitaptaki yeriyle gösterilir. Hadislerde
yapay zekâ hüküm vermez, sıhhat derecesini yalnız kitapların ve âlimlerin verdiği hâliyle, âlimin adıyla söyler.
Yapay zekânın yazdığı hiçbir şey fetva ya da tefsir diye sunulmaz.

Şu an en büyük eksiğimiz hadislerin Türkçesi. Arapça metinleri açık lisanslı dijital baskılardan alıyoruz, ama
güvenilir, mütercimi ve sorumlusu belli bir Türkçe tercümemiz yok. Bu yüzden yapay zekâ kendi tercümesini veriyor ve
biz onu her yerde "Yapay zekâ tercümesi" diye işaretliyoruz. Hadis Veritabanı'nı inceledim. Tercümelerin onay ve teyit
sürecinden geçtiğini, senetlerin de tercüme edildiğini, rical ve hoca-öğrenci bilgilerinin bu kadar emekle
derlendiğini görünce, Türkçe okuyucuya hadisi en sağlam şekilde ulaştırmanın yolunun sizin çalışmanız olduğunu
düşündüm. Bu sebeple izninizi rica ediyorum:

1. Onaylanmış Türkçe tercümelerinizi, rivayetin Arapçasının yanında, sizin adınızla göstermek.
2. Rical bilgilerini (râvînin adı, tabakası, güvenilirliği, doğum ve vefat yılı, yaşadığı yerler) ve hoca-öğrenci
   ilişkilerini, senetteki râvîleri tanıtmak için kullanmak.
3. Uygun görürseniz açıklama, tahric ve konu bilgilerini de.

Kullanım koşullarınızın otomatik veri çekmeyi yasakladığını gördüm. Bu yüzden sitenizden hiçbir veri almadım, izniniz
olmadan da almayacağım. İzin verirseniz verileri sizin uygun gördüğünüz yoldan (bir veri dosyası ya da sizin
belirleyeceğiniz bir erişim) bir kez almayı ve sitenize yük olmamayı isterim.

Kullanımla ilgili şunları açıkça belirtmek isterim:
- Hizmet ücretsizdir, reklam ve gelir yoktur, masrafları kendim karşılıyorum.
- Veriler bir okuma sitesi ya da indirilebilir dosya olarak yeniden yayımlanmaz. Yapay zekâ yalnız sorulan soruyla
  ilgili rivayeti okur ve cevabında kısa alıntılarla kullanır.
- Her tercüme ve rical bilgisinin yanında "Hadis Veritabanı (Meridyen Derneği)" adı ve o rivayetin sitenizdeki
  sayfasına bağlantı bulunur. Böylece okuyucu sitenize yönlenir.
- Metinler değiştirilmez. Sizin tercümeniz yapay zekânın tercümesiyle asla karıştırılmaz. Onaylanmamış tercümeler
  kullanılmaz.
- Sıhhat ve güvenilirlik bilgileri hüküm olarak değil, "Hadis Veritabanı'na göre" diye verilir.
- Bir şartınız varsa ona uyarım. Uygun görmezseniz kullanmam, sonradan vazgeçerseniz çıkarırım.
- Çalışırken bir tercümede ya da kayıtta hata fark edersek size bildirmekten memnuniyet duyarız.

İsterseniz çalışmayı size kısa bir görüşmede gösterebilirim. Tanıtım: https://ayinedar.org, sohbet sayfası:
https://chat.ayinedar.org.

Hadis ilmine ve Türkçe okuyucuya yaptığınız bu büyük hizmetten dolayı Allah razı olsun.

Saygılarımla,
[Ad Soyad]
[e-posta]
[telefon]

## İzin gelirse

- `docs/izinler.md` ve `catalog/permissions.py` (kaynak adı "Hadis Veritabanı (Meridyen Derneği)").
- Verinin biçimine göre hadis kütüphanesiyle eşleme (kitap, numara, metin); tercüme `hadis` profilinde rivayetin
  yanında, kaynak adı ve sayfa bağlantısıyla; rical ayrı katman.
- HA4 ve tercüme programının ilgili maddesi çözülür (`PLANLAR.md` "Dondurulan").
