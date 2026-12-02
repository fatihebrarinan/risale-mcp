# B9: Türk hattının işaretleri (rapor, 2026-12-02)

Soru: sitede ve sohbette gösterdiğimiz Türk hattı (risaleoku'nun Kur'ân'ı, `kuran_turk.py` → `turk.json`) Diyanet
baskısının Türk hattından işaretlerde ayrılıyor mu? Harf iskeleti S7e'de denetlenmişti (6236 âyet, 3 gerçek imlâ farkı),
işaretlere bakılmamıştı.

**Yol** (kullanıcının kararı, 2026-12-02): Diyanet'in metni toplu indirilmez (Başkanlığın reddi, 2026-11-12). Türk
hattı Tanzil'in Medine metniyle karakter karakter karşılaştırıldı (`scripts/b9-turk-hat.py` →
`data/interim/b9/karsilastirma.md`). Belirsiz işaretler için kullanıcının izniyle Diyanet'in sitesinde beş sayfada
(2:7–16, 2:101–102, 3:23, 7:8, 7:206, 18:1) kelimelerin metni okundu (tarayıcıda, okuyucu gibi; sitenin API'si
yanıtlarını şifreliyor, o yol kullanılmadı). İkinci bir Türk hattı kaynağı da arandı (aşağıda 5).

## Kısa sonuç

1. **Metin sağlam.** Harekeler 218.421 harfte Medine'yle aynı. Bütün farklar iki yazım geleneğinin bilinen
   ayrılıklarından geliyor (aşağıda 1). risaleoku'nun Türk hattında bir hareke hatası bulunmadı.
2. **Gösterim bozuk.** risaleoku Türk hattının işaretlerini (çeker esre, Secâvendî durakları, sekte, secde, rükû)
   Unicode'un Medine işaretlerinin kod noktalarıyla ama **Diyanet'in Hamdullah yazı tipinin çizdiği anlamlarla**
   kodlamış. Biz bu metni
   standart yazı tipiyle (Noto Naskh) gösteriyoruz. Yazı tipi her kod noktasının Unicode şeklini çizdiği için okuyucu
   birçok işareti yanlış şekilde, bazılarını da başka bir anlamla görüyor. Ayrıca risaleoku'nun yazı tipine ait birkaç
   karakter (cüz numaraları, secde işareti) metne karışmış. Bu durum okuma platformunu, masayı, D5 sayfalarını ve S16.4'ten
   beri sohbetin âyet bloğunu ve Kaynaklar panelini etkiliyor.
3. **Düzeltme yalnız görüntüyü ilgilendiriyor.** `kuran_turk.py` işaretleri Diyanet'in kendi sitesinde kullandığı
   standart Unicode'a çevirir, artıkları atar (aşağıda 3, 4). Adres, eşleme ve araçlar Tanzil'e dayandığı için hiçbirine
   dokunulmuyor. Diyanet'in işaretlerinin bir kısmı (ص, ق, قف, ع, sekte, kasr, medd) Noto Naskh'ta yok: Kur'ân metni
   SIL'in Scheherazade New'uyla gösterilir (aşağıda 4). Önce ve sonra: `data/interim/b9/bugun.png`,
   `deneme-donusum.png`, `sonra-scheherazade.png`.
4. **Risale metinleri de aynı kodlamada.** Çeker esre yazı tipinde düzeldi; Risale'nin âyet alıntılarındaki öbür
   işaretler (ط, kasr, rükû…) sohbette görüntüde çevrilir (aşağıda 4).

## 1. Harekeler: fark yok, gelenek farkı var

| Fark | Sayı | Sebebi |
|---|---:|---|
| İdgamda şedde | 3.737 | Medine idgam edilen harfe şedde koyar (`مِن رَّبِّهِمْ`), Türk hattı koymaz (`مِنْ رَبِّهِمْ`) |
| Mukattaa harfinde üstün elif | 19 | `الٓرٰ`: Türk hattı ر'ya üstün elif koyar |
| Durak işaretinden önce mîm-i cem' | 6 | Türk hattı durma hâlini yazar (`اَبْنَٓاءَهُمْۢ`), Medine geçişi (`أَبْنَآءَهُمُ ۘ`) |
| İmâle, işmam, sekte, sıla | 4 | 11:41, 12:11, 18:1, 25:69: iki hat bu özel okuyuşları farklı işaretliyor |

25:69 `ف۪يه۪۫`'de ه çeker esre ve medd taşıyor (sılada uzun okunan zamir): Diyanet'in kodlamasında anlamlı, hata değil.

## 2. Metne karışan artıklar (kesin hata)

| Ne | Nerede | Okuyucu ne görüyor |
|---|---|---|
| Cüz numarası (٢…٢٧) | 22 âyetin başında (2:142, 2:253, 3:92, … 51:31; öbür cüzler sûre başında başlıyor) | `٢ سَيَقُولُ`: âyetin önünde bir rakam. Cüz sınırları Türk mushafının sayfa düzenine göre (26. cüz 45:33'te) |
| Secde işareti `ښ` (U+069A) | 14 secde âyeti (7:206 … 96:19) | Âyetin sonunda Peştuca bir harf. 7:206'da yanında iki görünmez yön karakteri de var |
| Sekte `۔` (U+06D4) | Hafs'ın dört sektesi: 18:1, 36:52, 75:27, 83:14 | Tire benzeri bir nokta. 36:52'de kelimenin içine düşmüş (`مَرْقَدِنَ۔اۢ`), harf bağı kopuyor |
| Görünmez bağ kesici (U+200C) | 15 yer | Çoğu zararsız (elif ya da dal'dan sonra). 27:36'da `اٰتٰينِ‌ىَ` rasmda olmayan bir ى'yi kopuk gösteriyor |

## 3. İşaretlerin anlamı ve Diyanet'in kodlaması

risaleoku'nun metni Diyanet'in "Shaikh Hamdullah Mushaf" yazı tipinin kodlamasındadır (aynı kodlama bir GitHub deposunda
ve kuranmeali.com'da da var, aşağıda 5). Diyanet kendi sitesinde ise aynı metni **standart Unicode** ile verir. Beş
sayfadaki kelimeler iki kodlamayı bire bir eşledi:

| İşaret | risaleoku (Hamdullah) | Noto Naskh'ta bugün görünen | Diyanet'in sitesi | Örnek |
|---|---|---|---|---|
| çeker esre | U+06EA | altta halka | U+0656 | 2:7 `عَظٖیمٌ` |
| ط (mutlak) | U+06DC | küçük س | U+0615 | 2:7 `سَمْعِهِمْؕ` |
| ز (mücevvez) | U+06D8 | küçük م (lâzım gibi) | U+0617 | 2:7 `غِشَاوَةٌؗ` |
| ص (murahhas) | U+06D6 | صلى | U+08D5 | 2:16 `بِالْهُدٰىࣕ` |
| ق (kîle) | U+06D7 | قلى | U+08D7 | 2:101 `الْكِتَابَࣗ` |
| قف | U+06E0 | dikdörtgen sıfır | U+08DE | 2:102 `خَلَاقٍࣞ` |
| م (lâzım) | U+06E2 | küçük م | U+06D8 | 2:8 `بِمُؤْمِنٖینَۘ` |
| لا, ج, muânaka | U+06D9, U+06DA, U+06DB | doğru | aynı | 2:14 |
| ع (rükû) | U+06DF | "okunmaz" halkası | U+08D6 | 2:7 |
| kasr (okunmayan harf) | U+06EC | dolu halka | U+10EFE | 2:16 `اُو𐻾لٰٓئِكَ` |
| medd | U+06EB | üstte halka | U+10EFF (ötre kalır) | 2:14 `مُسْتَهْزِؤُ𐻿نَ`, 3:23 `اُو𐻿تُوا` |
| nûn-u kutnî | U+06E8 | küçük ن | U+08D9 | 7:8 `یَوْمَئِذٍࣙ` |
| sekte | U+06D4 | tire | U+10EFD | 18:1 `عِوَجًا𐻽ؕ` |
| secde | U+069A `ښ` | Peştuca harf | satır içinde yok | 7:206 |

U+10EFD–10EFF, Diyanet'in 2018 mushafına dayanan Unicode önerisiyle (L2/21-133) 2022'de eklenen "Türkiye'de kullanılan
Kur'ân işaretleri"dir. Diyanet ye harfini Farsça ی (U+06CC) yazar, risaleoku Arapça ي, bu fark görüntüde yok, dokunulmadı.

## 4. Yapılan

- `kuran_turk.display` (`kuran_turk.py`): bütün işaretler Diyanet'in standart kodlamasına çevrilir, cüz numaraları
  atılır (yerleri `juz`), rükû yerleri `ruku`'da da tutulur, secde Unicode'un `۩`'ı (Diyanet satır içinde göstermez,
  bizde kalır). `turk.json` yeniden üretildi: 6236 âyet, iskelet yine Tanzil'le aynı. Testler `tests/test_kuran_turk.py`.
- **Risale metinleri:** onlar da çeker esreyi U+06EA ile taşıyor (Sözler'de 2.652, külliyatta ≈29 bin). `text` asla
  değişmediği için düzeltme yazı tipindedir: sitenin, sohbetin, okuma platformunun ve masanın Noto Naskh'ında U+06EA
  çeker esrenin glifine bağlandı (`scripts/naskh-turk.py`; Tanzil'in tek U+06EA'sı 11:41'deki imâlede de dikey esre
  görünür). Sohbette Arapça yazı tipi sırası bizim Naskh'la başlar (yerelde Amiri olan okuyucuda da aynı görünsün).
- **Kur'ân'ın yazı tipi (kullanıcının izniyle, 2026-12-02):** U+08D5, U+08D6, U+08D7, U+08DE, U+08D9 ve
  U+10EFD–10EFF Noto Naskh'ta yok. SIL'in Scheherazade New 4.500'ü (OFL 1.1; özeti SIL'in listesiyle denetlendi,
  değiştirilmeden, 125 KB) Kur'ân metninde kullanılır: sohbetin âyet bloğu ve Kaynaklar panelindeki âyetler
  (`kuran.woff2`, sınıf `.kuran`), okuma platformunun âyetleri (`fonts/kuran.woff2`), masanın âyet çipleri ve D5
  sayfalarının âyetleri. Lisans `scripts/oku-fonts/OFL-ScheherazadeNew.txt` ve `site/fonts/`'ta. Öbür Arapça
  (tefsirler, hadis, klasikler) Noto Naskh'ta kalır.
- **Risale metinlerinin öbür işaretleri:** Risale'nin Arapçası da aynı kodlamada (veritabanında ط 1.044, kasr 264,
  medd 102, rükû 89, قف 47, ز 57, م 34; çoğu Hizbü'l-Kur'ân, Tesbihat ve İşârât). Metin değişmediği için sohbette
  yalnız görüntüde düzelir: bu karakterleri taşıyan Risale cümlesi (panel) ve Risale alıntı bloğu (cevap) aynı çeviriyle
  Kur'ân yazı tipinde gösterilir (`sohbet.js` › `quranText`, `RISALE_HAMDULLAH`). Eski cevaplardaki âyet blokları da
  eski kodlamayla saklandığı için aynı çeviriden geçer; yalnız ز taşıyan 14 âyette eski ile yeni ayırt edilemez,
  orada dokunulmaz. JavaScript çevirisinin Python'la aynı sonucu verdiği test edilir (`test_js_matches_python`).
  Okuma platformu ve masadaki Risale ve İşârât alıntılarında bu düzeltme yok (orada Risale'nin Arapçası seyrek).

## 5. İkinci bir Türk hattı kaynağı

Web'de makinece okunur, Diyanet'ten bağımsız bir Türk hattı metni bulunamadı. Bulunanların hepsi Diyanet'ten türeme:
github.com/alperenugus/Kuran (Diyanet'in mushaf sayfasından alınmış, iki kodlamayla, CC BY 4.0 diyor ama Diyanet
yeniden yayına izin vermedi) ve kuranmeali.com (Hamdullah kodlaması, lisans notu yok). Hayrat Neşriyat'ın Kur'ân'ı
yalnız sayfa resmi. Öbür adaylar resim, Medine hattı ya da erişilemez. risaleoku Diyanet'ten bağımsız elimizdeki tek
metin olarak kalıyor. İkinci kaynak gerekirse Hayrat'a izin ve metin için yazılabilir. Bu kaynaklar yalnız karşılaştırma
için anılır, hiçbiri kullanılmadı.
