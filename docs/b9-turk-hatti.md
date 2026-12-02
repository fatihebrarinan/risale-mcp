# B9: Türk hattının işaretleri (rapor, 2026-12-02)

Soru: sitede ve sohbette gösterdiğimiz Türk hattı (risaleoku'nun Kur'ân'ı, `kuran_turk.py` → `turk.json`) Diyanet
baskısının Türk hattından işaretlerde ayrılıyor mu? Harf iskeleti S7e'de denetlenmişti (6236 âyet, 3 gerçek imlâ farkı),
işaretlere bakılmamıştı.

**Yol** (kullanıcının kararı, 2026-12-02): Diyanet'in metni toplu indirilmez (Başkanlığın reddi, 2026-11-12). Türk
hattı Tanzil'in Medine metniyle karakter karakter karşılaştırıldı (`scripts/b9-turk-hat.py` →
`data/interim/b9/karsilastirma.md`). Diyanet'in sitesinden küçük bir örneklem alınacaktı, ama birkaç âyeti sitenin
API'sinden çekme isteği bu oturumun izin katmanında reddedildi. Örneklem yapılmadı (aşağıda "Açık kalan").

## Kısa sonuç

1. **Metin sağlam.** Harekeler 218.421 harfte Medine'yle aynı. Bütün farklar iki yazım geleneğinin bilinen
   ayrılıklarından geliyor (aşağıda 1). risaleoku'nun Türk hattında bir hareke hatası bulunmadı.
2. **Gösterim bozuk.** risaleoku Türk hattının işaretlerini (çeker esre, Secâvendî durakları, sekte, secde, rükû)
   Unicode'un Medine işaretlerinin kod noktalarıyla ama **kendi yazı tipinin çizdiği anlamlarla** kodlamış. Biz bu metni
   standart yazı tipiyle (Noto Naskh) gösteriyoruz. Yazı tipi her kod noktasının Unicode şeklini çizdiği için okuyucu
   birçok işareti yanlış şekilde, bazılarını da başka bir anlamla görüyor. Ayrıca risaleoku'nun yazı tipine ait birkaç
   karakter (cüz numaraları, secde işareti) metne karışmış. Bu durum okuma platformunu, masayı, D5 sayfalarını ve S16.4'ten
   beri sohbetin âyet bloğunu ve Kaynaklar panelini etkiliyor.
3. **Düzeltmesi kolay ve yalnız görüntüyü ilgilendiriyor.** `kuran_turk.py`'de bir dönüşüm tablosu yeterli: işaretler
   standart Unicode karşılıklarına çevrilir, artıklar atılır. Adres, eşleme ve araçlar Tanzil'e dayandığı için hiçbirine
   dokunulmuyor. Deneme dönüşümü Noto Naskh'ta bir Türk mushafı gibi görünüyor (`data/interim/b9/bugun.png` ile
   `deneme-donusum.png`).

## 1. Harekeler: fark yok, gelenek farkı var

| Fark | Sayı | Sebebi |
|---|---:|---|
| İdgamda şedde | 3.737 | Medine idgam edilen harfe şedde koyar (`مِن رَّبِّهِمْ`), Türk hattı koymaz (`مِنْ رَبِّهِمْ`) |
| Mukattaa harfinde üstün elif | 19 | `الٓرٰ`: Türk hattı ر'ya üstün elif koyar |
| Durak işaretinden önce mîm-i cem' | 6 | Türk hattı durma hâlini yazar (`اَبْنَٓاءَهُمْۢ`), Medine geçişi (`أَبْنَآءَهُمُ ۘ`) |
| İmâle, işmam, sekte, sıla | 4 | 11:41, 12:11, 18:1, 25:69: iki hat bu özel okuyuşları farklı işaretliyor |

25:69 `ف۪يه۪۫`'de ه iki işaret taşıyor (çeker esre ve `U+06EB`). Bu, bütün metinde benzeri olmayan tek yer. risaleoku'nun
kendi yazı tipinde bile tuhaf görünebilir, örneklemde bakılacaklar listesinde.

## 2. Metne karışan artıklar (kesin hata)

| Ne | Nerede | Okuyucu ne görüyor |
|---|---|---|
| Cüz numarası (٢…٢٧) | 22 âyetin başında (2:142, 2:253, 3:92, … 51:31; öbür cüzler sûre başında başlıyor) | `٢ سَيَقُولُ`: âyetin önünde bir rakam. Cüz sınırları Türk mushafının sayfa düzenine göre (26. cüz 45:33'te) |
| Secde işareti `ښ` (U+069A) | 14 secde âyeti (7:206 … 96:19) | Âyetin sonunda Peştuca bir harf. 7:206'da yanında iki görünmez yön karakteri de var |
| Sekte `۔` (U+06D4) | Hafs'ın dört sektesi: 18:1, 36:52, 75:27, 83:14 | Tire benzeri bir nokta. 36:52'de kelimenin içine düşmüş (`مَرْقَدِنَ۔اۢ`), harf bağı kopuyor |
| Görünmez bağ kesici (U+200C) | 15 yer | Çoğu zararsız (elif ya da dal'dan sonra). 27:36'da `اٰتٰينِ‌ىَ` rasmda olmayan bir ى'yi kopuk gösteriyor |

## 3. İşaretlerin anlamı: risaleoku'nun kodlaması

Aynı iskelet konumunda iki hattın durak işaretleri yan yana kondu (tam tablo `karsilastirma.md` 2. bölümde). Sıklık,
yer (âyet sonu ya da âyet içi), Medine'yle örtüşme ve Fâtiha'nın bilinen Türk mushafı işaretleri (2, 3, 6. âyetlerin
sonunda لا, 4 ve 5'in sonunda ط) birlikte okununca şu çıkıyor:

| Kod noktası | Sayı | Unicode'daki şekli (bizde görünen) | risaleoku'daki anlamı | Güven |
|---|---:|---|---|---|
| U+06EA `۪` | 10.012 | harfin altında küçük boş halka | **çeker esre** | kesin (`الرَّح۪يمِ`) |
| U+06EB `۫` | 249 | harfin üstünde boş halka | **çeker ötre** (`مُسْتَهْزِؤُ۫نَ`, `دَاوُ۫دَ`), ama `اُو۫تُوا`'da vavın üstünde | ötreden sonra kesin, vavın üstünde belirsiz |
| U+06DC `ۜ` | 3.514 | küçük س | **ط** (vakf-ı mutlak) | çok kuvvetli: en sık işaret, Fâtiha tutuyor |
| U+06D9 `ۙ` | 1.393 | لا | **لا** | kesin |
| U+06DA `ۚ` | 1.659 | ج | **ج** | kesin |
| U+06DB `ۛ` | 46 | üç nokta | **muânaka** | kesin (2:2 iki hatta aynı) |
| U+06E2 `ۢ` | 82 | küçük م | **م** (vakf-ı lâzım) | kuvvetli (Medine'nin lâzımıyla 19 yerde örtüşüyor) |
| U+06D8 `ۘ` | 228 | küçük م | **ز** (mücevvez) olmalı | orta. Bizde lâzım (م) diye görünüyor, anlamı ters |
| U+06D6 `ۖ` | 159 | صلى | ص, ق, قف ya da صل'den biri | belirsiz |
| U+06D7 `ۗ` | 103 | قلى | ص, ق, قف ya da صل'den biri | belirsiz |
| U+06E0 `۠` | 85 | dik dikdörtgen sıfır | bir durak işareti (`لَكُمْ۠`, `تَخَفْ۠`) | belirsiz |
| U+06DF `۟` | 445 | yuvarlak sıfır (Medine'de "okunmaz") | **rükû (ع)**: hep âyet sonunda, 2:7, 2:20, 2:29… | kuvvetli. Bizde son harf "okunmaz" gibi görünüyor |
| U+06EC `۬` | 486 | dolu halka | **okunmayan harf** (`اُو۬لٰٓئِكَ`, `اَنَا۬`) | kuvvetli |
| U+06E8 `ۨ` | 34 | küçük ن | **nûn-u kutnî** (`يَوْمَئِذٍۨ الْحَقُّ`) | kesin, şekli de yakın |

Okuyucunun bugün gördüğü en ağır yanlışlar şunlar: çeker esre 10 bin yerde dikey çizgi yerine harfin altında halka,
3.500 ط küçük bir س, 228 ز (büyük ihtimalle) lâzım işareti م, rükû işareti son harfin "okunmaz" olduğunu söyleyen
Medine işareti gibi.

## 4. Düzeltme önerisi (karar sizin)

`kuran_turk.py`'de görüntü için dönüşüm. `turk.json` yeniden üretilir, sonra platform, masa ve sohbet yeniden kurulur.
Adres ve araçlar değişmez.

- **Kesin olanlar hemen yapılabilir:** cüz numaraları atılır. Secde `ښ` → `۩` (U+06E9). Sekte `۔` → `ۜ` (U+06DC,
  Unicode'un sekte işareti; 36:52'de elifin ardına). Çeker esre U+06EA → U+0656. Ötreden sonraki U+06EB → U+0657.
  ط U+06DC → U+0615 (küçük ط). Okunmaz harf U+06EC → U+06DF. Yön karakterleri ve rasmda olmayan 27:36 ى'si için ayrı
  karar. Noto Naskh bu kod noktalarının hepsini çiziyor. Deneme görüntüsünde çeker esre, ط, ز ve sekte doğru şekilde.
- **Belirsizler örneklemden sonra:** `ۘ` (ز?), `ۖ`, `ۗ`, `۠` ve vavın üstündeki `۫`. Bunlar için bir mushafta 5 yere
  bakmak yeter: 2:7 `غِشَاوَةٌ`'dan sonra (ۘ), 2:16 `بِالْهُدٰى`'dan sonra (ۖ), 2:101 `الْكِتَابَ`'dan sonra (ۗ),
  2:102 `مِنْ خَلَاقٍ`'tan sonra (۠), 3:19 `اُو۫تُوا الْكِتَابَ`'ın vavı (۫).
- **Rükû işareti:** Türk mushafında kenarda duran ع. Satır içinde göstermenin yolu yok, önerim atmak.

## Açık kalan

- **Diyanet örneklemi yapılamadı.** Diyanet'in sitesindeki API'den (`kuran.diyanet.gov.tr/api/v2/ayet/<sûre>/<âyet>`)
  birkaç âyet çekme isteği izin katmanında reddedildi. Belirsiz beş işaret için üç yol var: (a) isteğe izin vermeniz
  (yalnız yukarıdaki 5 âyet ve sitenin işaret açıklamaları, `isaretciler`), (b) bu 5 yere basılı bir mushafta sizin
  bakmanız (bir dakika), (c) risaleoku'ya yazı tiplerinin işaret tablosunu sormak.
- **Yan bulgu (B9'un dışında):** Risale metinleri de çeker esreyi U+06EA ile taşıyor (Sözler'de 2.652, İşârât'ın
  Arapçasında 986 kez; erisale ve risaleoku kendi yazı tipleriyle gösteriyor). Bizim sayfalarımızda o da halka olarak
  görünüyor. Aynı dönüşüm gösterim katmanında Risale metnine de uygulanabilir, ama `text` alanı değişmemeli.
