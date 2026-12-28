# A7'nin aşamalara ayrılması (kullanıcı onayladı, 2026-12-23)

`docs/a7-kaynak-havuzu-plani.md` tek başlık altında beş ayrı işi topluyordu: ölçmek, bulmayı iyileştirmek, cevabı
iyileştirmek, altyapıyı düzenlemek, yeni kaynaklara hazırlanmak. Bu belge onları ayırır. Eski belge fikir deposu
olarak kalır, hangi fikrin hangi aşamaya düştüğü aşağıdaki tablodadır.

## Gerçek iyileştirme nasıl anlaşılır

Her iş başlamadan önce şu üç türden hangisi olduğu yazılır.

| Tür | Okuyucu ne görür | İşe yaradığı nasıl anlaşılır |
|---|---|---|
| **Ölçme** | Hiçbir şey | Bir karar verdirir. Verdirmiyorsa boşa gitmiştir |
| **İyileştirme** | Daha iyi ya da daha hızlı cevap | Aynı sorular önce ve sonra sorulur, kullanıcı hangisinin yeni olduğunu bilmeden okur. Düzelen cevap bozulandan çoksa kalır, değilse geri alınır |
| **Altyapı** | Hiçbir şey, böyle olması gerekir | Araç çıktıları aynı kalır, adı belli bir sonraki iş kolaylaşır. O işin adı yoksa başlanmaz |

Komplikasyonun belirtisi: "okuyucuya faydası ne" sorusuna "ileride lazım olur" diye cevap vermek.

## Bugün elimizde ne var

A7.0'ın istediği hesabın ilk hâli kayıtlı dökümlerden çıkarıldı (model çağrılmadı, `scripts/a7-kayip.py`). 11 Aralık'ın
denemeleri: 26 genel soru, her soru için önceden okunarak belirlenmiş yerler (âyetler hariç 118). Birer cevap bağlantı
kopması yüzünden boş döndü, onlar sayılmadı.

| Beklenen yer | Ayrıntılı cevap (114 yer) | Özlü cevap (112 yer) |
|---|---:|---:|
| Cevapta | 73 (%64) | 55 (%49) |
| Okundu, kullanılmadı | 2 (%2) | 5 (%4) |
| Sonuçta çıktı, okunmadı | 12 (%11) | 12 (%11) |
| Hiç gelmedi | 27 (%24) | 40 (%36) |

Sekiz koşu birlikte alınınca 118 yerin 93'ü en az bir cevaba girmiş, 20'si hiçbirinde görünmemiş. Yani kaybın çoğu
kütüphanenin ulaşılamayan yerleri değil. Aynı yer bir koşuda bulunuyor, öbüründe bulunmuyor.

**Bu sayı tek başına karar verdirmez.** Aynı denemede ayrı bir modelin okuduğu 12 özlü cevabın 9'u iyi, 3'ü zayıf,
hiçbiri başarısız değildi. Fark şuradan geliyor:

- G13 (vahyin başlangıcı) "kaçtı" sayılıyor, ama cevap aynı rivayeti Buhârî'nin başka yerinden okumuş (3 yerine 6581).
- G23 (80 km'de namaz) "kaçtı" sayılıyor, ama cevap dört mezhebin fıkıh kitabına dayanıyor. Set o kitaplardan önce yazılmıştı.
- G9 (Allah'ın sıfatları) gerçek kayıp: Ebû Hanîfe'nin, Teftâzânî'nin ve Mevâkıf'ın tasnifleri cevapta yok, okuyucu
  farklı tasnifler olduğunu tam öğrenemiyor.

Bu yüzden B23'te önerilen eşik (kayıp %20'yi geçerse büyük bulma hattı, %10'un altında A7 kapanır) **kalktı**. O
eşikle bugünkü sayı bizi aylar sürecek işe sokardı, oysa cevapların çoğu iyi. Ölçü kayıp yer değil, **zayıf cevaptır**. Kayıp
hesabı yalnız zayıf cevabın sebebini bulmaya yarar.

## Aşamalar

Her aşama ayrı iştir. Bir aşama bitip sonucu konuşulmadan sonrakine geçilmez. Kimlik yalnız sıraya giren işe verilir:
A7 yalnız ölçme olur, sonraki iş sırası gelince A8'i alır.

### 1. Ölçme (A7): hangi cevap zayıf, neden?

- **Yapılacak:** 26 genel soru ve kullanıcının kendi seçtiği 15 kadar gerçek soru, bugünkü özlü sohbete sorulur.
  Kullanıcı okur, her cevaba "iyi, zayıf, başarısız" ve bir cümle sebep yazar. Zayıfların dökümüne bakılır: aranmadı mı,
  arandı da çıkmadı mı, çıktı da okunmadı mı, okundu da kötü mü yazıldı.
- **Çıktı:** tek sayfa. Kaç zayıf cevap var, en çok hangi sebepten.
- **Biter:** en sık sebep belli olunca. Zayıf cevap çok azsa (öneri: 40'ta 4 ya da daha az) 2. ve 3. aşama açılmaz.
- **Girmeyecekler:** binlerce maddelik yapay setler, altı ölçü aracını birleştirmek, ehil okuyucular. Bunlar ölçme değil,
  ölçme altyapısıdır.

- **Sonuç** (2026-12-28): en sık sebep beşinci bir şey çıktı: metin bulundu ve okundu, **model yanlış aktardı**. Aynı 8 soruda model değişince
  hata 9–13'ten 0–1'e indi. Ölçü kullanıcının okumasından iki hakemli iddia denetimine döndü. Bu yüzden 2. aşama şimdi açılmaz. Durum ve
  kalanlar `PLANLAR.md` › A7, tablolar `KAYIT.md` › A7.

### 2. Bulmayı iyileştirme: en sık sebebe tek düzeltme

- **Açılır:** 1. aşamada zayıflığın sebebi "aranmadı", "çıkmadı" ya da "okunmadı" ise.
- **Yapılacak:** her seferinde tek değişiklik, küçükten başlayarak. Bugünkü adaylar:
  - ilk ortak aramanın genişliği (şu an tek sorguyla her kütüphaneden 5 sonuç)
  - tek eserin ilk sıraları doldurması (fıkıh denemesinde ilk 8'in 6'sı Keşşâfü'l-Kınâ')
  - iki cümleye bölünen sözün kelimeyle bulunamaması (Şâfiî'nin beyti)
- **Kalır:** kullanıcının okumasında düzelen cevap bozulandan çoksa, süre ve maliyet artmadıysa. Yoksa geri alınır.
- **Büyük işler** (dört aşamalı bulma hattı, fihrist) ancak küçük düzeltmeler aynı sebebi çözemezse, ayrı iş olarak konuşulur.

### 3. Cevabı iyileştirme: buldu ama iyi anlatamadı

- **Açılır:** sebep yazmaysa ya da okuyucular hızdan şikâyet ederse.
- **Adaylar:** hız, okuyucunun seviyesi, başka dilde cevap, yapılı cevap.
- **Kalır:** 2. aşamayla aynı ölçü. 2 ile 3'ün hangisinin önce geleceğini 1. aşamanın sayfası söyler.

### 4. Altyapıyı düzenleme: iş yaparken yolu kesen parça

- **Açılır:** "şu iş, şu parça yüzünden yapılamıyor" cümlesi kurulabildiğinde. Kendi başına sıraya girmez.
- **Yapılacak:** yalnız o parça. Adaylar: tek adres katmanı, tek sorgu çekirdeği, talimat kurallarının tek kaynağı.
- **Biter:** araç çıktılarında fark yok (`tool_snapshot`), bekleyen iş yapılabiliyor.

### 5. Yeni kaynaklara hazırlık

- **Açılır:** izni alınmış, eklenecek belli bir kaynak olduğunda.
- **Yapılacak:** o kaynağın gerektirdiği kadar ortak biçim, giriş kapısı ve otomatik denetim. Yüzlerce kaynak için değil,
  sıradaki kaynak için.
- **Kalır:** 1. aşamanın soruları yeni kaynakla kötüleşmiyorsa.

## Eski parçalar nereye düştü

| Eski kimlik | Aşama |
|---|---|
| A7.0 ölçü | 1 (küçülerek) |
| A7.2 fihrist, A7.3 derine inme araçları, A7.4 eleme, A7.11 köprü, A7.12 bulma hattı | 2 |
| A7.6 yapılı cevap, A7.14 okuyucu profili, süre, dil | 3 |
| A7.7 adres katmanı, A7.8 sorgu çekirdeği, A7.9 kural kaydı | 4 |
| A7.1 ortak biçim, A7.5 yeni kaynak kapısı, A7.10 kaynak paketi, A7.13 veri güvencesi | 5 |
