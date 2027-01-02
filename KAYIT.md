# Kayıt

Adım kaydı: biten işlerin ayrıntısı ve eski aşamalar. 2026-11-19'a kadar `PLANLAR.md`'nin "Kayıt" bölümüydü;
plan belgesi açık işleri taşısın diye ayrıldı (kullanıcının kararı, 2026-11-19). Açık işler, sıra ve kurallar
`PLANLAR.md`'dedir; biten iş oradan çıkar, aşağıdaki "Biten işler"e tek satır iner, ayrıntısı "Kimlikli işler"e
gelir. Gündemden çıkan yön kararları "Yönün eski kararları"nda, fikirler sonda "Eski fikirler"dedir.

## Biten işler (özet)

Biten her iş aynı değişiklikte buraya tek satır iner, en yeni üstte; ayrıntısı aşağıda ("Kimlikli işler")
ya da belgesindedir. 2026-12-14'e kadar `PLANLAR.md`'nin "Biten" bölümüydü (kullanıcının kararı).

- S42 Metin panelinde her meal kendi Arapça ibaresiyle başlar, Arapçayla başlayan Türkçe cümleler doğru yönde (2027-01-01, yayında `5538501`).
- S41 Konuşmanın adını sorunun başı yerine model koyar (2027-01-01, yayında `3666434`).
- S40 Cevap yazılırken başka konuşmaya geçilebilir, cevap sürer (2027-01-01, yayında `3666434`).
- S39 Sohbette yeni sorulan soru ekranın en üstüne gelir, önceki konuşma yukarıda kalır (2027-01-01, yayında `11dbec1`).
- S38 Yeni konuşmada "Rastgele bir yer aç" ve "Örnek soru sor", yavaş dönen simge (2026-12-31, yayında `8cf71ba`). Telefon uygulamasında yok.
- S37 Okurken kullanım öne: ana sayfa, sohbet, giriş, Hakkında ve paylaşım kartlarının yazıları sadeleşti (2026-12-31, yayında
  `b1a1fe3`). Uygulamadaki iki yazı sonraki sürümle gelir.
- S36 "Aradığınızı buldunuz mu?" sadeleşti: seçim, not kutusu, "Gönder", sonra yalnız teşekkür. Paylaşma penceresi, cevabın
  maliyeti ve sabah raporu da (2026-12-30, yayında `051ef13`)
- D18 Fıkıhta kitabın hükmü ve hatırlanan mezhep: yapılmadan kapandı, sorun Haiku'nundu (2026-12-30, kullanıcının kararı).
- S35 Sohbetin araçları 41'den 9'a: aynı iş tek araçta, kütüphane parametrede (2026-12-30, yayında `f821f81`). Eski düzenin
  silinmesi (S35.4) 10 Ocak'ta, `PLANLAR.md` › Tarihli hatırlatmalar.
- S34 Modsuz sohbet: mod menüsü ve yönlendirici kalktı, araçları model seçiyor, kapsam kütüphane düğmesinde
  (2026-12-29, yayında 2026-12-30, `949488e`).
- B26 "Adresi bulunamadı": doğru kaynağın adresi alıntının harekesi atılınca düşüyordu (2026-12-28, yayında `ca4fb52`).
- S33 Sohbette kaynak sıkı, yorum serbest: yeni istem ve niyet paragrafı varsayılan (2026-12-28, yayında `ca4fb52`).
- S32 Sohbette dört küçük iş: kıvrık köşeli alıntı kartı, sonradan değişen geri bildirim, Ctrl+A yalnız konuşma, seçicide
  sınanan modeller (2026-12-28, sohbet sayfasında yayında `29e41c9`). Uygulamanın yeni sürümü S30.11'de.
- A7 Ölçme: zayıf cevabın sebebi model (DeepSeek önündeki metni yanlış aktarıyor), kullanıcının hesaplarına model seçici
  (2026-12-28, yayında `dc3d6a8`; aşamalar `docs/a7-asamalar.md`).
- B25 Tercüme ("Türkçesi") OpenRouter'dan, Anthropic anahtarı canlıda kullanılmıyor (2026-12-27, yayında `26f15cc`).
- B24 Sohbette iki kusur: kopan bağlantı yeniden denenir, başka eserin sözü kendi numarasını alır (yayında 2026-12-27, `26f15cc`).
- Yönerge dosyalarının denetimi (`/doctor prompt-audit`, 2026-12-23): `CLAUDE.md`, yayın skill'i ve bellek düzeltildi. Her aşamada
  durma kuralı kalktı, onay yalnız adı geçen işlerde istenir (`CLAUDE.md` › Çalışma kuralları, kullanıcının onayı).
- B23 A7'den önce altyapı temizliği (2026-12-23): kapalı denemeler ve hesaplı giriş (OAuth) silindi, taslak hattı `scripts/taslak/`'a
  alınıp donduruldu (hiçbir şey silinmedi), `CLAUDE.md` 57 KB'den 41 KB'ye indi, ayrıntısı `docs/calisma-rehberi.md`'de.
- S4 dört ChatGPT eklentisinin 1.1.0 sürümü onaylandı ve yayında (2026-12-23, gönderildiği gün).
- S4.7 Claude eklentisi yayında (2026-12-23): 1.0.x denetimden döndü (README'de kurulum adımları, skill'lerde web adresi), 1.1.0
  (`3c15481`) aynı gün kabul edildi ve yayımlandı, dizinde "Ayinedar" diye aranınca çıkıyor. Portalın yönetim sayfası eski adı
  gösteriyor (kullanıcı: onların hatası). Adresi `https://claude.ai/customize/plugins/id/541aec56-8043-4d9b-bcde-cf4d0331afc4%40anthropic-plugin-directory`. Kurulum sayfalarına
  "dördü bir arada" yolu eklendi (bağdaştırıcılar eklentiyle bağlı gelir; telefonda eklenemedi, sayfada telefon anılmaz). Dizinde logosu
  çıkmıyor: `plugin.json` `icon` belgeye uygun, sebep bilinmiyor. 1.1.1 eski yeşil simge yerine Âyinedâr logosunu taşır.
- A5.6 `count_places`'i eklentilerde açmak (2026-12-23): bırakıldı, `get_lemma` da kapalı kalır (kullanıcının sorusu: "şu anki hale
  çok şey katar mı?"). Sayımı `search` zaten veriyor (`total`, `by_work`), aracın sohbetteki işi tıklanan listeyi beslemek; `get_lemma`'nın
  işi dar (uzun tefsirde bir kelimenin şerhi), katkısı ölçülmedi. İkisinin çıktısı 40 bin karakter sınırını aşıyor (en çok 85 bin). Okuma
  turlarında kelime kelime tefsir sorusunda zorlanma görülürse `get_lemma` denenir.
- S29 Sabah kullanım raporu (2026-12-17, yayında `f5357a0`): her sabah 08.00'de dünün ve son 7 günün sayıları
  kullanıcıya e-postayla, kullanıcının iki hesabı ayrı. Ayrıntı `KAYIT.md` › S29.
- S28.11 Sohbette rehberin düğmesi ve eski Safari (2026-12-14, yayında `a56b529`): rehber ilk sorudan önce, üst şeritte
  Kaynaklar'ın yanında "Nasıl kullanılır?" düğmesiyle. Safari 15.4'ten eskisinde bozulan arayüz (`<dialog>`, `dvh`,
  `color-mix` yedekleri). Ayrıntı `KAYIT.md` › S28.11.
- B12 Anlamsal dizini sıkıştırmak (2026-12-14, yayında `f4a449f`): sunucuların belleği tefsir 1,76 → 0,67 GB, klasik
  822 → 343 MB, risale 378 → 250 MB; anlamsal arama 4–6 kat hızlı; araç çıktıları aynı. Ayrıntı `KAYIT.md` › B12.
- S13.20 İngilizce arayüz (2026-12-13, yayında `4b29195`): sohbet `chat.ayinedar.org/en/` (dil çerezi, sayfa, hesap,
  e-posta, sunucunun metinleri, tercüme, 107 İngilizce örnek soru), `en/about`, kütüphane sayfası
  `ayinedar.org/en/library.html`; Arapçası E8'in yanında ayrı iş. Ekleri (2026-12-14, kapandı): dil tarayıcıdan
  (sohbet ve siteler, seçim `ayinedar.org`'da ortak çerezde), İngilizce kaynakçada eser ve bölüm adları (Vahide),
  İngilizce panelde Risale'nin tercümesi, yeni İngilizce örnek konuşma, araç kaydında İngilizce `cite`. Tefsirlerin
  İngilizce kaynakçasında sûre ve âyet adları gerekmedi (kullanıcının kararı). Ayrıntı `KAYIT.md`.

- B20 DeepSeek ile okuma turları (2026-12-13, kullanıcının kararıyla kapandı): Tur 1–2 (2026-12-07, 50 cevap,
  yanlış bilgi yok) yeterli görüldü, yeni tur gerekirse açılır. İki veri hatası "Sonra"ya, bilinen kusurlar
  kullanımdan öğrenmeye. Ayrıntı `KAYIT.md` › B20.
- S28 Sitelerin baştan yenilenmesi (2026-12-13, kullanıcının kararıyla kapandı): logo, palet, yazı tipleri, ortak tasarım
  sistemi, simgeler, iki sitenin ve sohbetin yeni görünümü, eklentiler sitesi, son olarak dizin duyurusu. Kalan ve
  başka işe bağlı olanlar maddesinde (S28.10). Ayrıntı `KAYIT.md` › S28.1–S28.10.
- S4.1 ve S4.3 Dizinler (kullanıcı bildirdi, 2026-12-13): OpenAI'de Classical Islamic Library de kabul edildi, Claude'da
  Risale-i Nur Library kabul edildi; dört eklenti iki dizinde de listede. Ayrıntı `docs/s4-dizin-basvurulari.md`.
- S13.19.6 Cevabın uzunluğu (2026-12-12, yayında 65e1e23 ve 2b7a418, `sohbet`): sayfada herkese `Özlü · Ayrıntılı`,
  varsayılan özlü ("kısa" denmez); özlü cevap sorunun önünde sayısız bir not ve açık düşünme (26 genel soruda 68 →
  38,5 sn, cevap yarıya, 12 soruda iyi cevap 10'a karşı 9). Tur sınırı, ön arama ve kapalı düşünme denendi, bırakıldı
  (kapalı düşünmede okuma hataları iki kat). D17.6 ve S23.2'nin hesap seçicisi kalktı, hız için barındırıcı
  "Fikirler"de. Ayrıntı `KAYIT.md` › S13.19.6.
- B22 Sohbette ve sitelerde küçük düzeltmeler (2026-12-11, yayında a244925 ve 9c24a38, `risale-kod`): Vakıf meali
  okunur, sepyanın gri metni AA'nın üstünde, connect.'in simgesi Âyinedâr'ın, JSON-LD'de yayıncı Âyinedâr, sayılar
  işaretle; Instagram hesabı (`ayinedar.ai`) alt bilgilerde, paylaş menüsünden Instagram kartı kalktı, telefonda
  "Aradığınızı buldunuz mu?" düğmeleri tek satırda; `isarat-usul/`'de ilk alıntının kaynağı geri geldi. Ayrıntı
  `KAYIT.md` › B22.
- S27 Kütüphane sayfası (2026-12-11, yayında fd3f957, `yayin.sh site`): `ayinedar.org/kutuphane.html`, `site-uret.py` profillerin
  veritabanlarından ve katalogdan üretir (Risale gruplarıyla, Kur'ân, tefsir vefat sırasıyla, hadis rivayet sayısıyla,
  klasik ilimlere göre, fıkıhta mezhep); vefat OpenITI kimliğinden; menüde "Kütüphane"; çatının ve connect.'in Türkçe
  sayı kartları bölümlere bağlanır. Ayrıntı `KAYIT.md` › S27.
- S24 Paylaşım menüsü ve Instagram'dan sohbete yol (2026-12-11, yayında 9902d28): cevabın altında "Bu cevabı paylaş"; pencerede
  bağlantı ve WhatsApp (soru ve `?k=wa`'lı bağlantıyla); Instagram alıntı kartı yazıldı, sonra kaldırıldı (B22 (7));
  paylaşılan sayfada soru kutulu "Siz de sorun"; `?q=` ile dolu soru kutusu, `?k=ig|wa|paylasim` kişisiz sayılır;
  uygulama içi tarayıcıda "tarayıcıda açın" şeridi ve giriş sayfasında not (Instagram içinde deneme yapılamadı:
  kullanıcının hesabı yok).
  Ayrıntı `KAYIT.md` › S24.
- S26 Kullanımı ölçmek (2026-12-11, yayında de3ebfa): sohbette kişisiz olay sayaçları (`sayac.EVENTS`: Kaynaklar paneli, kaynak
  metni, "Türkçesi", kopyalama, örnek soru, paylaşım, paylaşılan sayfa, cevap bitmeden kapatma), geri gelme raporu
  (yalnız hesaplılar, kullanım kaydından), 👍/👎'nin yerine "Aradığınızı buldunuz mu?" (Evet, Kısmen, Hayır; kullanıcının
  kararı: yalnız son cevabın altında), gizlilik sayfaları. Ayrıntı `KAYIT.md` › S26.
- S23 Sohbette hız ve akış (2026-12-11; S23.1–S23.3 yayında, S23.4 dalda): süreler ölçülür (ilk metin 35 sn, süre modelin düşünmesinde, paralel
  araç kazancı 0,1 sn), düşünme denemesi (kapalıda ilk metin 15 sn ama okuma hataları iki kat; düşünme açık kalır,
  kullanıcının hesabındaki seçici 2026-12-12'de kalktı), akışta âyet ve geçici Kaynaklar. Ayrıntı `KAYIT.md` › S23.1–S23.4.
- B21 Biriken geçici dosyaların temizliği (2026-12-07): ≈24 GB silindi (prova veritabanları, eski kopyalar, birleşmiş
  worktree ve dallar, eski araç kayıtları), önlem `scripts/temizlik.py` ve `yayin.sh durum`'daki satır. Ayrıntı
  `KAYIT.md` › B21.
- B19 Hadis tarafında ertelenenler (2026-12-07, yayında): künyede kalıp zikir, kapsama ve kısa söz
  kuralları (kayıt yenilendi), Tirmizî ve Ebû Dâvûd'un sözü `collector_note`, Feyz ve Keşf'te yalnız lemma
  (şerhte anılan ayrı), numaralı künye, Arapça eserde Türkçenin işareti, API numarası metinle (çözülmeyen 51 → 3),
  hadis dosyasının Risale kısmı. K5.2 "Sonra"da. Ayrıntı `KAYIT.md` › B19 (planı da orada).
- B18 Gece turlarının kararları ve düzeltmeleri (2026-12-03 – 2026-12-07, yayında): gece dalının yayını, veri paketi
  (parça bölücüsü, başlık ağacı, Îcî'nin metni, Elmalılı'nın eşit adayları, mecmuanın kopuk paragrafı; eski
  kimlikler takma adla), 27 karar, Fihrist'in özet satırları. Kalanlar B20'nin bilinen kusurlarında.
  Ayrıntı `KAYIT.md` › B18 (planı da orada).
- D17 Sohbette hafif talimat, düşük çaba ve model (2026-12-03 – 2026-12-06, yayında): hafif ve samimi talimat,
  çaba `low`; beş model ölçüldü, kullanıcı kullanarak DeepSeek V4.1 Flash'ı seçti; OpenRouter'dan DeepInfra (yedek
  Pareto), sıfır veri saklama, ≈%37 ucuz; sohbetin varsayılanı, gizlilik ve şartlar sayfaları yeni. Ayrıntı
  `KAYIT.md` › D17 (planı da orada).
- B16 Okuma turları (2026-12-02/03): her turda 5 yeni soru, iki yoldan; Tur 1–3 gündüz (yayında), Tur 4–30 gece
  (135 soru, ≈60 düzeltme, master'da 2026-12-03). Kalan kararlar B18 ve B19'da. Ayrıntı `KAYIT.md` › B16 (planı da
  orada).
- B14 Sohbetin SVG'leri (2026-12-03): kullanıcının tarayıcısında görünmeyen ayna figürü ve sol üst simge kendiliğinden
  düzeldi (kullanıcının bildirimi). Ayrıntı `KAYIT.md` › B14.
- E7 Hadis tarafını derinleştirmek (2026-12-02, yayında): senet ayırma, rivayet künyeleri (`kunye/N`, eşik 0,6),
  kitabın kendi bağları, yalnız Türkçe aktarılan hadisler (yerelde), Kaynaklar panelinde rivayetin devamı. Ertelenen
  kalıp kuralı ve dua listesi B19'da. Ayrıntı `KAYIT.md` › E7 (planı da orada).
- B17 Ortak yayın akışı (2026-12-02): bütün deploy'lar `scripts/yayin.sh` ile (ortak kilit, yalnız master'ın commit'i,
  sunucuda yayındaki commit kayıtlı); doğrudan `deploy.sh` durur. Ayrıntı `KAYIT.md` › B17, oturumlar için
  `.claude/skills/yayin/SKILL.md`.
- B15 Düzeltmeler (2026-12-02, yayında): çatının ana sayfası, Kaynaklar panelinin sabit başlığı, "Türkçesi"nin
  kapsamı, örneklerde kayma, Elbânî ve öbür iki âlimin dereceleri çıktı, genel sayfada Risale kapatılır, Klasik'in ilim
  grupları. Cevap kusurları (B15.8–B15.10) B16'ya katıldı. Ayrıntı `KAYIT.md` › B15.1–B15.7.
- E9 ve E10 Siyer ve fıkıh (2026-12-02, yayında): klasik sunucusunda 14 eser (dört siyer, dört mezhepten on fıkıh
  kitabı ve Bidâyetü'l-Müctehid), ilim grupları ve mezhep, Shamela'nın metin katmanı; Şemâil hadis kütüphanesinde;
  fıkıh sınırı talimatta (K5), fetva tuzaklı ölçü seti; sohbetin örneklerinde Siyer 7, Fıkıh 5 soru. Ayrıntı
  `KAYIT.md` › E9 ve E10.
- S22 Sohbetin örnek soruları (2026-12-01): genel sayfada 15 grupta 100 soru (156 adaydan, abonelikle soruldu ve
  puanlandı), yalnız Risale okuyucusunun bilebileceği sorular "Risale-i Nur'dan" modunda (38 soru); her açılışta
  Âyetler ve Hadisler hep var. Siyer grubu E9.4'te genişler. Ayrıntı `KAYIT.md` › S22.
- A6 Tefsirin lemma düzeyi (2026-12-01, yayında; B3 ve E6 içinde): tefsirlerin atıf birimi parça (`p`, baskının
  paragrafı, lemma, söz başları; eski `c` kimlikleri kalıcı eşlemeyle çözülür), kayan âyet birimleri, lemma katmanı ve
  iç araç `get_lemma` (sohbetin âyet dosyasında `by_word`), el-Bahru'l-Muhît ve Elmalılı (archive.org; Arapçası
  adresle). Ayrıntı `KAYIT.md` › A6; `a6-orneklem` okuması gerekmedi (kullanıcının kararı, 2026-12-11).
- D16 Bakara'nın maliyet raporu (2026-12-01): ≈2.270 $ eşdeğer, birim başına 14,6 $, maliyeti birim sayısı belirler;
  Kur'ân'ın geri kalanı ≈28–53 bin $ ya da tek Max'la 8–17 ay. Hesap için şimdilik hiçbir yol (kullanıcının kararı).
  Rapor `data/d1/d16-rapor.md`, ayrıntı `KAYIT.md` › D16.
- S21 Kaynağın Arapçasının Türkçesi (2026-11-30, yayında; sohbet ve okuma platformu): seçilen cümlelerin yapay zekâ
  tercümesi (Haiku, düşük çaba), damgalı, cümle başına önbellek; Türkçe bir kez açılınca açık kalır, düğme ne
  çevireceğini söyler; hesap 60, hesapsız 12, platform 150 cümle. Ayrıntı `KAYIT.md` › S21.
- S13.19.3 Kaynağı okumak (2026-12-02, yayında): Kaynaklar panelinde "↑ Öncesi" ve "Devamı ↓" (okuma payı Türkçede
  ≈300, Arapçada ≈150 kelime, paragraf sonunda durur; âyette 5 âyet, 80 kelime), bölüm ve sûre sınırında ara başlıkla
  akış, ilk görünüm işaretli cümlenin paragrafı, cümleler paragrafında akar. Ayrıntı `KAYIT.md` › S13.19.3.
- S13.19.2 Lügat sohbette (2026-11-30, yayında): Kaynaklar panelinde Risale metninde kelimeye dokununca anlamı
  (cevaptaki alıntı kaynağı açar, kullanıcının kararı); eşleme düzeltmesi (şapka sırası, iyelik–nisbet ayrımı) ve
  yapay zekâ denetimi (en sık 800 kayıt, 120 karar `lugat_duzeltme.json`'da). Ayrıntı `KAYIT.md` › S13.19.2.
- S20 Sohbette derin yorum (2026-11-30, yayında): yorumun tarifi talimatta (bağ, yol, sınır, okuyucu; «…» denendi, çıktı), yorum seti `tests/golden/yorum_sorular.json`, ölçü kullanıcının yan yana okuması (`scripts/s12-karsilastir.py --set`). Okuma derinliği, çaba, "Yorumu derinleştir" "Fikirler"de. Ayrıntı `KAYIT.md` › S20.
- S19 Sohbet: kullanıcının 2026-11-30 gözlemleri (2026-11-30, yayında): telefonda odak yok, akışta yalnız değişen düğüm ve bitişte kayma yok, hadis ve âyet çalışmasının eki tıklanır liste, genel sayfada Risale'yi öne alan kalıntılar (S19.6), yorumun işi olumlu (S19.4); Google girişinde yapılacak bir şey yok (S19.5). Ayrıntı `KAYIT.md` › S19.
- A5 Konunun geçtiği yerler (2026-11-30, yayında): taramanın iki eki tek listede (öbür kütüphaneler önce, Risale sonra; dosyanın sırası, 10'ar 10'ar, okunanlar işaretli, satırda neden), dokununca konkordans (kelimeler işaretli; tefsirde âyet, meal ve "Bu âyeti incele"); öbür kütüphaneler bütün veriden (`count_places`, yalnız iç erişim). Herkese açmak A5.6 ("Bekleyen"). Ayrıntı `KAYIT.md` › A5.
- S15 Modlar (2026-11-30, yayında): menüde 5 mod, varsayılan Otomatik (kurallı seçim, `yonlendirici.py`, cevabın
  başında not ve "Serbest soru olarak sor"), Risale-i Nur'dan kalıcı, öbürleri tek soru; hadis çalışması (önce
  hadis kitapları, Risale yalnız sözü anıyorsa); konu taraması açık kütüphanelerde ve kavram ekiyle. Ders, sınama,
  müzakere, karşılaştırma yapılmadı (gerekirse sonra). Ayrıntı `KAYIT.md` › S15.
- S13.19.1 Sohbetin paylaşım bağlantısı (2026-11-29, yayında): her cevabın altında "Paylaş" (konuşmanın buraya
  kadarı ya da yalnız bu cevap), donmuş kopya `/p/<kimlik>`, metni sunucu verir (saklanmayan cevapta imza), arama
  motorlarına kapalı, "Bildirin"; gizlilik ve şartlar. Ayrıntı `KAYIT.md` › S13.19.1.
- S18 Sohbete "Google ile devam et" (2026-11-29, yayında): OpenID Connect, PKCE, Google'dan yalnız doğrulanmış
  e-posta; hesap adresle bağlanır, Google'la açılan hesap parolasız; gizlilik sayfaları. Ayrıntı `KAYIT.md` › S18.
- S13.22 Eklenti sayfaları `connect.ayinedar.org`'da da (2026-11-29, yayında): aynı dosyalar iki alan adında,
  kanonik `connect.`; çatı, sohbet ve davetli bölümler oraya bağlanır; tam taşıma K4'te. Ayrıntı `KAYIT.md` › S13.22.
- S17 Sayaç ve hesapsız soru (2026-11-29, yayında): çerezsiz, IP'siz ziyaret sayacı (`sayac.py`), kök adreste
  hesapsız sohbet (tarayıcı ve bağlantı başına sınır, misafir bütçe payı, hak sayısı söylenmez); ölçüm süreçte
  ("Yön"). Ayrıntı `KAYIT.md` › S17.
- S16 Arayüz ve kullanım kolaylığı (2026-11-29, yayında): ana sayfaya dönüş, seçici satırı ve soru etiketleri,
  hesap akışı (kayıt ve parola yenileme ayrı), âyetin işareti ve kaynakçası (`ayet_isareti.py`), cevapların tonu,
  yeni örnekler. Ayrıntı `KAYIT.md` › S16.
- S14 Bütün İslâm âlemine açılış (2026-11-28, yayında): beş karar (Kur'ân ve Sünnet merkezli, "Risale-i Nur'dan"
  modu, Risale adıyla öne çıkan kütüphane, çatıda Âyinedâr, fıkıhta hüküm yok), envanter, genel ölçü seti, genel sayfa
  (bütün kütüphaneler açık, `search_all`), anlatım, yayın ve duyuru, ince ayarlar (S14.8). S14.7 S15'e katıldı.
  Ayrıntı `docs/s14-acilis-plani.md` ve `KAYIT.md` › S14.
- S13.18, S13.21 (2026-11-28 akşam, kullanıcının kararı): S13.18 (öbür kipler) S15'e katıldı; S13.21 (gerçek
  kullanımdan öğrenmek) süreç oldu ("Yön").
- S13.23 Arayüz ve deneyim (2026-11-27 – 2026-11-28, yayında): doğrulama e-postasının akıbeti ve süresi, sitede küçük
  düzeltmeler, kip menüsü ve kütüphaneler Ayarlar'da, temalar ve ayna figürü, ilk girişte örnek konuşma ve rehber
  (sağ üstteki bildirimle; okuma platformunda da). S13.23.5 (giriş sayfası) S14.5'e katıldı (2026-11-28). Ayrıntı
  `KAYIT.md` › S13.23.x.
- B13 Sohbette tarayıcı kapanınca cevap ve hak kaybı (2026-11-27, yayında): cevap sayfadan bağımsız sürer,
  sayfa yeniden bağlanır, servis kapanırken beklenir, hak yalnız biten cevaptan düşer. Ayrıntı `KAYIT.md` › B13.
- S13.15 Ad, logo ve site düzeni: Âyinedâr (2026-11-26 – 2026-11-27, yayında): ad ve alan adları (`ayinedar.org`,
  marka başvurusu yok), işlevli alt alan adları, logo (kemerli aynada kırmızı kapaklı kitap), sohbet `chat.`, okuma
  platformu `read.`, masa `lab.`, çatı sitesi `ayinedar.org` (S13.15.6: sohbete çağıran ana sayfa, Yenilikler ve
  Çalışmalar çatıda, çatı ve sohbet arama motorlarına açık). Eklentilerin göçü S13.22. Ayrıntı `KAYIT.md` › S13.15.x.
- S13.17 Öbür kütüphaneler sohbette (2026-11-26, yayında; kapandı 2026-11-27, kullanıcının kararı): okuyucu tefsir,
  hadis ve klasik eserleri açar (varsayılan yalnız Risale), araçlar önekli, MCP sunucularına iç anahtarla uzak çağrı,
  alan adlı işaret ve o kütüphanenin `cite`'ıyla denetim, tek Kaynaklar; âyet çalışması kipi (S13.17.3); tur 7 ve 8.
  Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.17.
- Risale'si az birimlere göz atmak (eski D5.2; 2026-11-27, kullanıcı): dersler ve nazımlar uygundu; kuyruk sürüyor.
- S13.16, B11, B10 Küçük açıklar (2026-11-26, yayında; kullanıcının kararları aynı gün): sohbette dili belli olmayan
  soru Türkçe, lügatta ünlüden sonraki ı/i ("sâika" sevk eden, "sâıka" yıldırım), "…" ile birleşen alıntının tutmayan
  parçası metindeki karşılığıyla değişir ya da atılır, işaretsiz tırnaklı söz aranır (bulunursa kaynak, bulunmazsa
  uyarı); dört eklentide kaynakça satırı kaynak adıyla biter (e-Risale, risaleoku.com, OpenITI); Arapça Mesnevî'nin
  sonundaki muhakkik eki çıktı (65 cümle). Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.16, B11, B10.
- S13.1–S13.14 Sohbetin ilk geliştirme adımları (2026-11-25 – 2026-11-26, yayında): sol panel ve sunucuda konuşma
  geçmişi, sekmeli ayarlar, karşılama ve durum satırları, konuşmanın tek kaynakçası ve parçalı kaynaklar, Arapça yazı
  tipi; kullanıcının konuşmalarından ve hata ayıklama turlarından (`sohbet dene`, tur 1–6) gelen düzeltmeler; kipler
  (ad dizini, bölüm künyesi, konu taraması, sayım ve bütün yerler eki); okuma hataları araştırması, Türkçe ölçüm seti
  (`okuma_olc`), göndermeler, okunan pay ve kapsam notu (S13.14, kullanıcının kararıyla durduruldu: Haiku'nun okuma
  sınırı kabul). Açık kalanlar S13.15, S13.18–S13.22. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S13.1–S13.14.
- S12 Sohbet sayfası (2026-11-25, yayında): `risalemcp.com/sohbet` (2026-11-27'den beri `chat.ayinedar.org`), Claude API'siyle (Haiku 5.5 medium), yalnız
  Risale; e-posta doğrulamalı hesap (Scaleway), araçlar süreç içinde, Kaynaklar'ı ve alıntı denetimini sunucu yapar
  (tutmayanı taşır ya da "doğrulanamadı" der), solda Kaynaklar (kaynak adıyla, telefonda çekmece), 👍/👎, kota ve
  bütçe (kişi günde 10, servis günde 5 $, ayda 100 $, ntfy), kendi gizlilik ve şartlar sayfaları. Kullanıcı telefonda
  denedi; deneme ayı 2026-11-25 – 2026-12-25 idi, aynı gün 5 kişi ve bir haftaya kısaldı (S13.1'den sonra). Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › S12.
- E5 Kalan klasik eserler ve yeni tanıtım (2026-11-25, yayında): Risale'de adı geçen eserlerin raporu
  (`docs/e5-risalede-anilan-eserler.md`), yedi eser (Şerhu'l-Mevâkıf, Şerhu'l-Makāsıd, et-Telvîh, el-Fıkhu'l-Ekber,
  el-Munkız, el-Mevâhib, İhyâ; Îcî'nin metni ve Irâkî'nin tahrici ayrı katman), `risale_refs` (Risale'nin eseri andığı
  yerler, türüyle), İhyâ künyeli hadislere lafız bağı, tanıtım "Risale'nin havale ettiği ve dayandığı klasikler" (site,
  talimat, eklenti 1.0.2). Dizin metni taslağı başvurular sonuçlanınca. Ayrıntı `KAYIT.md` › "Kimlikli işler" › E5.
- S4.7 Claude eklentisi (2026-11-23, dizine gönderildi): herkese açık depo `fatihebrarinan/risale-library-plugin` (dört bağdaştırıcı, sekiz İngilizce skill, metin yok; kaynak `packaging/claude-plugin/`, üretici `scripts/claude-plugin.py`); Claude Code'da ve claude.ai'de denendi; portalın denetimiyle yazar adı "Nur Hadimleri" oldu, skill açıklamaları tırnaklandı (1.0.1). Cevap "Bekleyen"de. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S4.
- E6.1 Elmalılı'nın kaynak adayları (2026-11-23): üç aday (archive.org Mürşit metni, islamilimleri.com, Yazma Eserler
  Kurumu neşri); Kurum'un şartları araştırıldı (her hakkı saklı), izin e-postası gitti ("Bekleyen"). Ekleme (E6.2)
  Aralık'ta. Ayrıntı `KAYIT.md` › "Kimlikli işler" › E6.1.
- S11 Site yazılarını web'de düzenlemek (2026-11-23, yayında; kullanıcının kararları: yalnız kendisi, Markdown,
  telefona da uysun): masanın Okumalar › Yazı taslakları'ndan düzenleyici (`/taslak/onizleme/duzenle.html#<tür>/<ad>`;
  solda metin, sağda sitedeki görünüşü, telefonda sekmeli), her "Kaydet" bir sürüm (`data/yazilar.db`, ana sunucu);
  `site-uret.py cek` düzeltmeleri depoya alır, `yayinla`, `zamanla` ve zamanlı yayın önce bunu yapar. Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › S11.
- A4 Lügat (2026-11-23, yayında): risaleoku.com'un Türkçe lügatı (≈39 bin madde); Risale eklentisinde `lookup_word`
  (ekleri atarak, tamlamalarla; nâşirin lügatı diye), okuma platformunda kelimeye dokununca anlam ("Lügat" düğmesiyle
  kapanır). Atıf "risaleoku.com lügatı" (kullanıcının kararı: kaynağı sorulmaz). Yenilikler yazısı yayımlanmayacak (kullanıcının kararı, 2026-12-13). Ayrıntı
  `KAYIT.md` › "Kimlikli işler" › A4.
- S10 Davet altyapısı ve okuma platformu (2026-11-23, yayında): tek kullanımlık davet bağlantısı (7 gün; okuyucu
  parolasını kendisi koyar, unutursa yeni bağlantı), varsayılan kapsam `oku`; okuyucunun kişisel defteri (herkes, yönetici
  de, yalnız kendi notunu görür; düzenler, gerçekten siler; tür seçimi yok; seçilen söz notun başında), Notlarım sayfası
  ve Word dosyası; paragraf altında yalnız "Not ekle"; ilk girişte karşılama; kopyalamada damgalı künye satırı; kaldığı
  yer hesapta; telefonda başlık sığar; gizlilik politikası (Türkçe, İngilizce) yenilendi. S10'dan önceki notlar ar-ge
  kaydı olarak ayrı. (h) lügat A4'te. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S10.
- S4'ün dış adımları (kapandı, 2026-11-23, kullanıcının kararı): Claude'da dört listeleme İngilizce adlarla
  ("Risale-i Nur Library", "Hadith Library", "Tafsir Library", "Classical Islamic Library") incelemede, dizin ekibine
  e-posta gitti, alan adı kanıtlandı; OpenAI'de dört başvuru kullanıcının adıyla gönderildi; E8 için risaleoku'ya
  soru gitti. Cevaplar "Bekleyen"de; S4.7 ayrıca bitti. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S4.
- B4, B7, B8 (2026-11-21, kullanıcının onayıyla; ayrıntı `KAYIT.md` › "Kimlikli işler" › "Küçük açıklar"): B4 mecmua
  eşlemesinde kısa satır uzun paragrafın ortasına bağlanmaz (Nutuk "İttihad-ı millî...", Fihrist ve Tılsımlar'da birer
  satır; kimlik değişikliği kabul edildi), B7 tırnaklı ifade bitişik yazılışıyla da aranır (`"her şey"` 15 → 304,
  `"hiç bir"` 20 → 1.645) ve `NEAR` içinde Arapça kelime artık sorguyu bozmuyor, B8 Delâil'in 1.414 dipnot rakamı
  ayrıştırıcıda metinden ayrıldı (arama ve `cite` düzeldi; kimlik ve sayfa değişmedi).
- B5 Üç âyet dizgi şüphesi (kapandı, 2026-11-21, kullanıcının onayı): 2026-10-30 kararı geçerli: metin değişmez,
  `ayah_check = dizgi_suphesi`, araç modele uyarır (`docs/ayet-duzeltmeleri.md`; öbür baskılarda da aynı).
- B2 Risale talimatında öbür eklentilere gönderme (kapandı, 2026-11-21, kullanıcının onayı): yeterli; talimat tek
  Kaynaklar kuralında öbür eklentileri anıyor, model araçlarını zaten görüyor; ayrı cümle eklenmedi.
- D5 Bakara 34–286 (2026-11-21, kullanıcının kararı: "sistem artık tamamen kuruldu"): üretim hattı (bölme b6, 154
  birim; h9 istemi; kalite kapısı d3; izah; kaynak tercümesi; tek komutla birim), sunucuda kalıcı kuyruk (`d1-kuyruk`,
  haftalık pencere koruması %90, alarmlar, durum sayfası, telefona bildirim), D5.1 (Bakara 34) okundu. Kuyruk
  Bakara'nın sonuna kadar kendi kendine sürüyor; 2026-12-13'te bitmemişse durdurulur ("Şimdi"). Kalanlar
  "Fikirler"de; ayrıntı `KAYIT.md` › "Kimlikli işler" › D5.
- S9 Sitede "Çalışmalar" kısmı (2026-11-21, yayında): uzun, kaynaklı yazılar (`docs/calismalar/`); Yenilikler ve
  Çalışmalar için taslak, girişli önizleme (`/taslak/onizleme/`), `yayinla`, zamanlı yayın (`yayin_tarihi`,
  `site-zamanli.timer`), yalnız site gönderen `deploy.sh --site`, sitenin Naskh yazı tipi. İlk yazı İşârât'ın usulü
  (son sürümüyle herkese açık), Yeniliklerde duyurusu. Ayrıntı `KAYIT.md` › "Kimlikli işler" › S9.
- S8 Sonuç yazısı "Yapay zekâ İşârât'ın mislini yazabilir mi?" (2026-11-21): iç sürüm `docs/s8-sonuc-yazisi.md`
  (ayrıntılı, kayıtlarıyla), site sürümü Çalışmalar'da, kısa (551 kelime), 2026-11-24'te kendiliğinden yayımlanır.
  Ayrıntı `KAYIT.md` › "Kimlikli işler" › S8.
- S7 Okuma platformu ve ar-ge masası (2026-11-21, yayında): yayın dosyası (değişmez sürümler, içerikten paragraf
  kimliği), okuma platformu `/oku/` (Kur'ân paneli, yalnız son taslak, izah, atıfta kaynağın metni, okuyucu notu,
  usul sayfası, davetli `oku` hesabı), ar-ge masası `/taslak/` (giriş, Pano, Okumalar, Birimler; tek kabuk âyet
  masası, bütün âyetler, içindekiler ağacı, kapı ve nisbet katmanları), deneyler defteri, İşârât'ın Arapça–Türkçe
  eşlemesi, kaynak tercümesi, Türk hattı; S7b–S7h kullanıcının okumasından. Açıkları "Sonra"da, ayrıntı `KAYIT.md` ›
  "Kimlikli işler" › S7.
- D15 Saklı birimlerde son ölçüm (2026-11-20): 21–22, 26–27, 28; hat h9 (h10 21–22'den sonra bırakıldı); 23 okunan
  yerde yeterli 8, düzeltmeyle 3, emin değil 6, yetersiz 6; kapalı eleştirmen İşârât'sız görülebileni neredeyse hiç
  kaçırmıyor, nisbet tamamlıyor; D5'in şartı (önceki birim taslaktan) tuttu. Rapor `data/d1/d15-rapor.md`.
- D14 Taslak hattının turları (2026-11-19): h3'ten h10'a yedi tur (Risale dersi, zorunlu ders başlıkları, uzunluk
  hedefi kalktı, konu başına ilk 10 Risale yeri, soru kalıpları ve tarama tablosu); 9–10, 13, 14–15'te kör eleştirmen
  ve kullanıcının okumasıyla. h10 taban; nisbet denetçisi (D14.5b) D5.0'ın kalite kapısı adayı.
- D12 Taslak altyapısının ar-gesi (2026-11-17): düzeltme deneyi, fark okuması, üslûp ve Muhâkemât, D12.5'in Tur 0,
  T1 (okuma–yazım ayrımı taban olmadı) ve D turu (d1 kalır, d2 bırakıldı); kalanı D14'te.
- S6 Âyet masasının ikinci hâli (2026-11-17, kullanıcının kararı).
- D13 Me'haz (2026-11-17): dosya İşârât, Risale-i Nur'un konuya dair yerleri (267 paragraf), Keşşâf ve belâgat;
  tefsirler araçla; istinbat etiketi; kör eleştirmen o3. h3 taban oldu (kör: bütün hafif, me'haz açık; kullanıcı 2'ye
  1, ikisi açık). Rapor `data/d1/provalar/9-10/d13-rapor.md`.
- D11 Üretim hattı (2026-11-17): hat ve pilot (D11.1–D11.2) bugünkü tabanın temeli; D11.3 D12.3'e katıldı; kuyruk,
  D5'te uzunluk hedefi ve izah D5.0'a geçti.
- Aşamalar 1–12, 13 (küçültülmüş), 13.2, 14; veri düzeni (2026-11-02); risaleoku geçişi (2026-10-30).
- Tefsir hazırlığı H0–H6 ve Beyzâvî pilotu T0–T7 (2026-11-04).
- Y0.1, Y0.3, Y0.5, Y0.6, Y1.2 (2026-11-05/07).
- MVP M0–M7 (2026-11-06/07): 13 tefsir, hadis kütüphanesi (Kütüb-i Sitte, Muvatta, 9 kitap, eş-Şifâ, Delâil),
  HA2, hadis ve tefsir bağdaştırıcıları yayında.
- D2 Bakara 11–12, E2'nin eserleriyle (2026-11-13): eserler kapsamayı artırmadı, dayanağı güçlendirdi (Delâil 264 ve
  425 bu âyeti işliyor; 26 klasik dayanağın hiçbiri yanlış değil); rapor `data/d1/provalar/11-12/d2-rapor.md`,
  ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E2 Belâgat eserleri ve klasik eserler eklentisi (2026-11-13, yayında): 1. dilim beş eser (Delâilü'l-İ'câz,
  Esrârü'l-Belâğa, el-Müfredât, Miftâhu'l-Ulûm, et-Ta'rîfât), "Klasik Eserler" eklentisi (`/klasik`), site sayfası
  ve Yenilikler yazısı; 2. ve 3. dilim E5'te. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E1 Eser listeleri (2026-11-09): `docs/eserler/tefsir.md`, `hadis.md` (yeni; kütüphanedeki 18 kitaptan üretilir), `klasik.md` (yeni) üç bölümlü; `checklist` elle tutulan (b) ve (c)'yi korur, OpenITI indirmelerini görür ("ham veri 0/13" düzeldi). (b) ve (c) `docs/mvp-kitaplar.md`'deki önerilerden ve künye sayılarından dolduruldu; "?" işaretli şartlar E2.1'de sayılacak.
- S1 Yenilikler ve Open Graph (2026-11-09, yayında): `scripts/site-uret.py`, `docs/yenilikler/`, yazım kılavuzu `docs/yenilikler-kilavuzu.md`; bütün Türkçe sitede "eklenti".
- S2 Sitenin yenilenmesi (2026-11-09, yayında): üç eklentiyi anlatan ana sayfa, `risale.html`, "Hata bildirin", İngilizcesi; ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- E4 kapandı (2026-11-12, kullanıcının kararı): Kızıl İcaz'ın Türkçesine gerek yok, model tercümesi damgalı yeter;
  katalogdaki kayıt silindi (73/73). Akgündüz e-postası hiç gönderilmemişti.
- Diyanet'in cevabı (2026-11-12): kaynak dosyalar paylaşılmaz, toplu aktarılmaz, yeniden yayımlanmaz. Kur'an Yolu
  yok; Diyanet İşleri Başkanlığı meali çıkarılır (B6), Türkiye Diyanet Vakfı'nın meali (ayrı kuruluş) kalır;
  Elmalılı E6.
- B6 Diyanet İşleri Başkanlığı meali çıkarıldı (2026-11-12, yayında): Kur'ân katmanı, üç sunucunun talimatı ve
  `get_ayah`, site, ChatGPT paketi, belgeler; Vakfın meali kalır. Yayın kaydı `yayin-20261112-175213`, hadis ve tefsir
  aynı gün; araç çıktısında beklenmeyen fark yok.
- S5 Âyet masası (2026-11-14): âyetten başlayan girişli çalışma sayfası (risalemcp.com/taslak/; solda kaynaklar,
  sağda yapay zekâ taslakları, karşılaştırma, eleştirmen, bilirkişi soruları); "Âyet başına çalışma platformu"
  fikrinin ilk hâli. Açıkları "Sonra"da. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D8 Döngü 2, 31–33'te v1 ve v2 (2026-11-14/15): altı taslak, aynı ölçü; v2 ölçülür iyileşme getirmedi (kapsama %51 →
  %49), yalnız Arapça tırnak kuralı tuttu; Z1 ve Z6 altı taslağın hepsinde. Döngü durdu, karşılaştırma (D7) döngüden
  çıktı, asıl iş için yeni hat D11'e. Ayrıntı "Sıradaki › D8"de.
- D9 Yapay zekâ eleştirmeni ve mekanik denetimler (2026-11-13/14): mekanik denetimler (kapsam adayıyla), Opus
  eleştirmeni (176 not), süzgeç örneklemle (10 notun 10'u, 9 başlığın 9'u kalsın); taslakların sistemli zaafı "nasıl
  vardığı"; D8'e 11 genel usul maddesi; rapor `data/d1/provalar/11-12/d9-rapor.md`. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D6 Bilirkişi okuması (2026-11-13/14; bilirkişi kullanıcı): 24 maddenin 20'si doğru, 3'ü emin değilim, 1'i yanlış;
  ölçme düzeninin kör noktası kapsam ve derece (mutlaklaştırma), D9'a kalıcı denetim; rapor
  `data/d1/provalar/11-12/d6-rapor.md`. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D7 Yapay zekâ karşılaştırıcısı (2026-11-13/14): envanter (41 nükte), 6 taslak × iki kör okuyucu (Fable 5.2, Opus
  5.5), rapor `data/d1/provalar/11-12/yz-karsilastirma.md`; D7.7 sınaması âyet masasında: örneklemin 30 satırında
  güven %95, hiç "tutmuyor" yok; dersler (aynen cömert, iki okuyucu kalır) D8'e. Ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D1 Taslakların yazılması (2026-11-10/12; kapandı 2026-11-13, kullanıcının kararı): İşârât usul özeti (Arapça asla
  dayanan ikinci sürüm, okur sayfası ve PDF), birim çizelgesi, prova düzeni (`scripts/d1-prova.py`, gizleme profili,
  tam ve ince istem), Bakara 11–12'nin üç taslağı, ölçüt çizelgesi; kalanı D6, D7, D8 oldu; ayrıntı `KAYIT.md` › "Kimlikli işler"de.
- D4 Prova okuma ve not platformu (2026-11-12): `data/d1/okuma.html` (iki kip, iki dil, kaynak cümleleri, notlar,
  ölçüt çizelgesi, dışa aktarma), notların rapora işlenmesi, belgeler `docs/d1/`, kapalı kayıtlar `data/d1/` (kendi
  git deposu).
- MVP sonrası düzeltmeler (2026-11-07/09): hata ayıklama adresleri, râvi araması ve `ibn`, hadis `cite`'ında alıntı
  denetimi, tercüme damgası, ChatGPT önbelleği, kesik kaynakça, web içeriği kuralı.

## Sıradaki'nin notları

`PLANLAR.md` "Sıradaki"nin başındaki tarihli notlar (2026-11-12 – 2026-11-19); yerini "Şimdi" bloğu aldı.

Sıra kullanıcının kararıdır (2026-11-12; 2026-11-13'te D1 bölündü; 2026-11-15'te D8 kapandı, D11 açıldı).
**2026-11-16 (kullanıcının değerlendirmesi):** S4'e ara verildi (Claude'da üç eklenti dizinde, Risale için dizin ekibine
e-posta gitti; OpenAI'de kendi adıyla başvuru kararı kullanıcıda), "Bekleyen"e geçti. D11 ve D5 için hazır değiliz,
çok ar-ge gerekiyor: D12 açıldı, masanın ikinci hâli S6. D1–D9'un ortak zemini, döngü ve D8 "Kayıt › Kimlikli
işler"e taşındı (bitmişlerdi, "Sıradaki"de kalmışlardı).
**2026-11-17 (kullanıcının kararı):** "Sıradaki" yalnız taslakların ar-gesi ve yazımıdır: A1, A2 ve küçük açıklar
"Sonra"ya indi; S6 bitti; D12 bitti, kalan turları D14'e geçti; D13 (me'haz) açıldı. D11 bitti, kalanı D5.0;
saklı birimlerde ölçüm kendi aşaması (D15). Yol: D13 → D14 → D15 → D5.
**2026-11-17 (D13'ten sonra):** D13 bitti, h3 taban; biten D11, D12, D13 ve S6'nın ayrıntısı "Kayıt › Kimlikli
işler"e taşındı. Yol: D14 → D15 → D5.
**2026-11-19 (D14.7'den sonra):** D14 bitti, **h10 taban** (kullanıcının kararı). Sırada D15; kullanıcı yeni oturumda
başlayacak (`/clear`), D15'in başlangıç tarifi aşağıda D15'te.
**2026-11-19 (D15'in başı):** D14'ün ayrıntısı "Kayıt › Kimlikli işler"e taşındı. D15.1 (21–22) başladı; yan yana
D5.0.4 birim bölmesi (kural b5, Bakara 34–286 153 birim). Aynı gün (kullanıcının kararı): yan işler (bölme,
S7) plana yazılıp bekler, önde tek iş D15; D5.0 alt adımlara bölündü (D5.0.1–D5.0.9); S7 okuma platformu oldu.

**"Şimdi" bloğunun 2026-11-23 – 2026-11-25 notları** (2026-11-25'te sadeleştirildi, kullanıcının isteği):
- **2026-11-25 (gece):** **E5 bitti ve yayında** (kesintisiz, kullanıcının izniyle). Klasik eklentide 12 eser:
  yedi yeni eser (Şerhu'l-Mevâkıf, Şerhu'l-Makāsıd, et-Telvîh, el-Fıkhu'l-Ekber, el-Munkız, el-Mevâhib, İhyâ),
  `risale_refs`, İhyâ'da Irâkî'nin tahrici şerh ve Risale hadislerine lafız bağı; site ve talimat yeni tanıtımla.
  2026-11-25: kullanıcı `risale_refs` listesine baktı; Yenilikler'de iki duyuru yayımlandı (klasik eserlerin 2.
  dilimi, İşârât'ın misli çalışması; taslak masada açılmıyordu, sunucudaki `docs/` eskiydi: `deploy.sh --site` artık
  yazıların aslını da gönderir); Claude eklentisi 1.0.2 ve ana depo push edildi (dizin eklentiyi yeniden tarar).
  **Kullanıcıdan beklenen:** dizin metinleri başvurular sonuçlanınca (`docs/e5-dizin-metni-taslagi.md`).
  **B10 açık** ("Sıradaki" 1).
  **E7'nin ön çalışması bitti** (2026-11-25, yayınsız; `docs/e7-on-calisma.md`): (a) Kütüb-i Sitte ve Muvatta'da
  lafız gruplaması denendi; geçişli grup zincirleme yapıyor (0,4'te 439'luk grup), öneri çift çift ortak lafız bağı;
  (c) 101 Türkçe sözün 9'unda yalnız kitap düzeyinde künye var; anlamsal arama 10 sözde 0,6'nın üstünde aday buldu.
  Raporun sonundaki beş kararı kullanıcı **E7'nin başında** verecek (kullanıcının kararı, 2026-11-25): E7'ye
  geçilince önce bu kararlar sorulur, sonra iş başlar.
- **Önde (2026-11-23):** **S11 bitti ve yayında:** site yazılarının taslakları masadan düzenlenir (Okumalar › Yazı
  taslakları; düzeltmeler yayımlarken depoya alınır). **A4 bitti ve yayında** (lügat: Risale eklentisinde `lookup_word`, okuma platformunda
  kelimeye dokununca anlam). Kullanıcıdan beklenen: Yenilikler taslağını (`docs/yenilikler/2026-11-23-lugat.md`,
  önizleme `python3 scripts/site-uret.py onizle`) okuyup yayımlamak; eşleme örneklerine bakmak
  (`data/interim/lugat/olcum.md`). Önceki adım **S10** de yayında; kullanıcıdan beklenen: karşılama sayfasını
  (`/oku/#/~hosgeldin`) ve kopyalama damgasını okuyup düzeltmek, sonra ilk davetler (`scripts/sunucu.sh taslak davet
  <e-posta>`). **E6.1 bitti (2026-11-23):** Elmalılı'nın kaynak adayları bulundu, Yazma Eserler Kurumu'na izin
  e-postası gitti ("Bekleyen"); ekleme Aralık'taki tefsir kurulumunda kalır (kullanıcının kararı). **S4.7 bitti (2026-11-23):** Claude eklentisi
  (plugin) 1.0.1 dizine gönderildi; cevap "Bekleyen"de. S4'ün bütün cevapları "Bekleyen"de: Anthropic (S4.3 dört
  bağdaştırıcı, S4.7 eklenti), OpenAI (S4.1). E8 (Arapça tercüme) "Sıradaki" 5'te. D5'in kuyruğu sunucuda Bakara'nın sonuna kadar kendi kendine
  sürüyor (`d1-kuyruk`; durum `scripts/taslak-sunucu.sh durum`, `https://risalemcp.com/taslak/d5.html`).
- **Tarihli hatırlatmalar:** (0) **Kuyruk durunca (Aralık):** B3 (tefsirde uzun cümleler ve kayan âyet birimleri;
  "Sıradaki"de). (1) S8'in site sürümü 2026-11-24'te kendiliğinden yayımlandı;
  Yeniliklere duyurusu 2026-11-25'te yayımlandı. Zamanlı yayının commit'i taşınan eski
  dosyanın silinişini dışarıda bırakıyordu (düzeltildi, 2026-11-25). (2) **≈2026-11-30:** Anthropic'ten Risale için cevap yoksa S4.3'ün
  yedek yolu ("Bekleyen"). (3) **2026-12-13:** kullanıcı mesaj gönderecek; taslaklar bitmemişse
  kuyruk durdurulur (`scripts/taslak-sunucu.sh dur`): Max 2026-12-14'te biter, Pro'ya geçmeden önce kuyruk durmalı
  (aynı aboneliği kullanır, Pro kotasını yer).
- **Kullanıcıdan beklenen:** "Bekleyen"deki cevaplar gelince haber vermek; "Sıradaki" 2 (Risale'si az birimlere göz
  atmak); E8.6 için Arapça okuyan bir denetçi aramak.
- Bir birimin durumu ve sıradaki komutu: `uv run python scripts/d1-durum.py [birim]`. `data/d1` her adımda commit ve push.
  Uzun işler `scripts/d1-arka.sh baslat <ad> …` ile (terminal kapansa da sürer, uyku engellenir).

**"Şimdi" bloğunun 2026-11-27 – 2026-11-30 notları** (2026-11-30'da temizlendi, kullanıcının kararı: "Şimdi" yalnız
dört başlık taşır, biten adım yazılmaz; değiştirilmeden):

**Şimdi** (her adımda güncellenir; yalnız şu an yapılan iş, kullanıcıdan beklenen ve tarihli hatırlatmalar, kısa
tutulur: kullanıcının kararı, 2026-11-19 ve 2026-11-27; eski notlar `KAYIT.md` › "Sıradaki'nin notları"):
- **Şu an (2026-11-30 akşam): S21** (kaynağın Arapçasının Türkçesi). S21.1–S21.4 bitti, **sohbette yayında**. Model
  Haiku, düşük çaba (≈8 sn). Kullanıcının denemesinden üç iyileştirme (2026-11-30): (1) bir kez çevirten okuyucuya
  Türkçe açık kalır, önbellekteki tercümeler kendiliğinden gelir, "Türkçesini gizle" kapatır (yayında); (2) düğme ne
  çevireceğini söyler (yayında); (3) sohbetteki model tercümesi önbelleğe **alınmaz** (cümleyle bire bir tutmuyor,
  konuşmaya uydurulmuş, konuşmalar yalnız sahibine; kullanıcı kabul etti). Haklar: hesap 60, hesapsız 12, platform
  150 cümle. **Bekleyen:** tercümedeki noktalı virgülün virgül olması commit'li (`14b9c3d`), `deploy.sh --sohbet`
  kullanıcının onayını bekliyor. **Platform:** yeni kod taslak sunucusunda bekliyor (D5 kuyruğu sıradaki birime geçince),
  bekleyici kod depoya geçince bütün birimleri yeniden kurar (`d1-arka` işi `oku-t2`). **Kullanıcıdan:** duyuru
  taslağı (`docs/yenilikler/2026-11-30-arapca-metnin-turkcesi.md`) okunup yayımlanır
  (`python3 scripts/site-uret.py yayinla yenilikler/arapca-metnin-turkcesi --gonder`).
- **Haber (2026-11-30): OpenAI üç eklentiyi kabul etti** (Risale-i Nur Library, Hadith Library, Tafsir Library);
  Classical Islamic Library hâlâ incelemede ("Bekleyen" › S4.1). Kullanıcı üçünü yayımladı. Aynı gün ChatGPT kurulum
  sayfaları (TR, EN), eklenti sayfaları ve belgeler dizinden ekleme yoluyla yayında (Eklentiler › Eklenti ara: `risale`,
  `hadis`, `tefsir`; elle ekleme ikinci yol, Klasik elle). Duyuru yayında ("Eklentiler ChatGPT'nin listesinde").
- **Claude dizini (2026-11-30, kullanıcının anlattığı durum ve kararı):** plugin (S4.7) taramadan ≈5 gün önce geçmiş,
  kullanıcı yayın isteği gönderdi. Hadis, Tefsir, Klasik eski adlarıyla ("Risale MCP Hadis" …) yayında ve kullanılıyor,
  yeni adlar incelemede. Risale ("Risale-i Nur Library") bir inceleme uzmanında. **Karar:** Risale başvurusuna
  dokunulmaz (silinmez, yeniden gönderilmez, e-posta yok), yedek yol (`risale.risalemcp.com`) plandan çıktı. Okuyucuya
  plugin üzerinden ulaşılır: yayına girince Claude kurulum sayfalarının başına plugin yolu ve Yenilikler yazısı (S4.7).
- **Son adım (2026-11-30): S20 bitti ve yayında** (sohbette derin yorum; ayrıntı `KAYIT.md` › S20): yorumun tarifi
  (bağ, yol, sınır, okuyucu); 12 sorunun 9–10'unda yeni yorum daha iyi, tam set 316/327 atıf. Okuma derinliği, çaba
  ve "Yorumu derinleştir" düğmesi "Fikirler"de (kullanıcının kararı: şimdilik gerek yok). **Önde E9.**
- **Önceki adım (2026-11-30): S19 bitti ve yayında** (kullanıcının sohbet gözlemleri; ayrıntı `KAYIT.md` › S19):
  telefonda klavye açılmaz, akışta titreme ve bitişte kayma yok, hadis ve âyet ekleri tıklanır liste, genel sayfada
  Risale'yi öne alan kalıntılar temizlendi, yorumun işi talimatta olumlu yazıldı (ölçüldü: yorum somut, çok okumalı,
  atıflar aynı). Yayında: `scripts/deploy.sh --sohbet` (servis 4 sn'de açıldı, günlükte hata yok). **Önde E9.**
- **Önceki adım (2026-11-30): A5 bitti ve yayında** (konunun geçtiği yerler; ayrıntı `KAYIT.md` › A5). Beş sunucuda araç çıktısı farksız; canlıda bir tarama sorusuyla denendi. **Kullanıcıdan:** duyuru taslağı (`docs/yenilikler/2026-11-30-konunun-gectigi-yerler.md`, önizlemesi lab.ayinedar.org › Okumalar › Yazı taslakları) okunup yayımlanır (`python3 scripts/site-uret.py yayinla yenilikler/konunun-gectigi-yerler --gonder`). **Önde E9.**
- **Önceki adım (2026-11-30): iki sohbet düzeltmesi yayında** (ayrıntı `KAYIT.md` › S15 sonu): öbür kütüphanenin
  alıntısına tıklanınca Kaynaklar'da cümle koyu vurgulanır; taramanın "bütün yerler" eki Risale'nin yer listesi
  olduğunu söyler, açık öbür kütüphanelerin yalnız sayısını ayrı satırlarda verir (S15.4).
- **Önceki adım (2026-11-30): S15 bitti** (modlar; ayrıntı `KAYIT.md` › S15). Menüde 5 mod: Otomatik (varsayılan,
  kurallarla seçer, seçtiğinde cevabın başında not), Risale-i Nur'dan (kapatılana kadar), Konu taraması (açık
  kütüphanelerde, kavram ekiyle), Âyet çalışması, Hadis çalışması (yeni). Duyuru yazılmaz (kullanıcının kararı).
  Yayında: `scripts/deploy.sh --sohbet` (servis 4 sn'de açıldı, günlükte hata yok, sayfada yeni menü). **Önde E9** (siyer). Ana depoya push kullanıcıda.
- **Önceki adım (2026-11-29 gece): S13.19.1 bitti ve yayında** (paylaşım bağlantısı; ayrıntı `KAYIT.md` › S13.19.1).
  Kullanıcı canlıda denedi: hepsi çalışıyor.
- **Önceki adım (2026-11-29 gece): S18 bitti ve yayında** ("Google ile devam et"; ayrıntı `KAYIT.md` › S18).
  Kullanıcı kendi hesabıyla denedi, sorunsuz; duyuru yazılmadı (kullanıcının kararı). Aynı gönderimle rehber bildirimi
  hesapsız okuyucuya da çıkıyor. Aynı gece README Âyinedâr merkezli yazıldı, Bing'e `connect.`'in haritası gönderildi,
  Arapça kelime sözlüğü konuşuldu ("Fikirler" › Arapça lügat).
- **Önceki adım (2026-11-29 gece): S13.22 bitti ve yayında** (ayrıntı `KAYIT.md` › S13.22). Eklenti sayfaları
  `connect.ayinedar.org`'da da (kanonik), risalemcp.com kalır; site haritası Search Console'a gönderildi (22 sayfa).
  Tam taşıma S14.1 K4 ile, dizin başvuruları sonuçlanınca.
- **Önceki adım (2026-11-29 akşam): S17 bitti ve yayında** (sayaç ve hesapsız soru; ayrıntı `KAYIT.md` › S17). Kök
  adres hesapsız okuyucuya sohbeti açar (3 soru, bağlantı başına 10, günde 2 $; sayı okuyucuya söylenmez); sayaç
  raporu `scripts/sunucu.sh sayac`, etkisi "Yön"deki süreçte izlenir. Aynı gün S16 bitti (`KAYIT.md` › S16). Bekleyen küçük hata B14 (sohbetin SVG'leri kullanıcının tarayıcısında görünmedi).
- **Arama motorları (2026-11-27):** kullanıcı siteye baktı (sorun yok), Search Console (alan adı mülkü `ayinedar.org`) ve Bing'e kaydoldu; iki site haritası ikisine de gönderildi. Google çatınınkini okudu (18 sayfa), sohbetinkini 2026-11-29'da okudu (6 sayfa), eklentilerinkini (`connect.`, 22 sayfa) aynı gün gönderdik. Bing'e `connect.`'in haritası da 2026-11-29'da gönderildi (ayinedar.org mülkünün altında, öbür ikisi gibi). Kullanıcı aynı gün üç kökün (`ayinedar.org`, `chat.`, `connect.`) dizine eklenmesini Search Console'dan istedi.
- **Kullanıcıdan beklenen:** "Bekleyen"deki
  cevaplar gelince haber; dizin metinleri başvurular sonuçlanınca (`docs/e5-dizin-metni-taslagi.md`); okuma
  platformunun karşılaması (`read.ayinedar.org/#/~hosgeldin`) ve ilk davetler (`scripts/sunucu.sh taslak davet
  <e-posta>`); lügatın eşleme örnekleri (`data/interim/lugat/olcum.md`); E8.6 için Arapça okuyan bir denetçi.
- **Tarihli hatırlatmalar:** ≈2026-12-02 sohbet
  denemesinin sonu: `sohbet usage` ve `geri-bildirim --days 7` (sunucuda `.venv/bin/python -m risale_mcp.sohbet …`;
  başlangıç kaydı `data/interim/sohbet/deneme-baslangic-20261125.md`), kullanımdan öğrenmenin ilk turu ("Yön").
  ≈2026-12-04 e-posta teslim süreleri ve spam yeniden bakılır (`sohbet_hesap eposta-sure`, Postmaster Tools).
  ≈2026-12-10 DMARC `p=quarantine`. **2026-12-13** kullanıcı mesaj gönderecek; taslaklar bitmediyse D5 kuyruğu
  durdurulur (`scripts/taslak-sunucu.sh dur`; Max 2026-12-14'te biter, kuyruk aynı aboneliği kullanır). Kuyruk
  durunca B3, E6 ve D16.
- **Kendi kendine süren:** D5 kuyruğu Bakara'nın sonuna kadar (`scripts/taslak-sunucu.sh durum`,
  `https://lab.ayinedar.org/d5.html`).

**"Şimdi" bloğunun 2026-11-26 – 2026-11-27 notları ve 2026-11-22'nin sıra gerekçesi** (2026-11-27'de
sadeleştirildi, kullanıcının isteği: "Şimdi" yalnız şu anki işi taşır; değiştirilmeden):

**Şimdi** (her adımda güncellenir; kullanıcının kararı, 2026-11-19: oturum devri için; önde tek iş; eski notlar
`KAYIT.md` › "Sıradaki'nin notları"):
- **Son adım (2026-11-27):** S13.15.4 bitti: sohbet **`chat.ayinedar.org`**'da, adı Âyinedâr (yayın 2026-11-27 00.36;
  eski `risalemcp.com/sohbet/*` 308 ile aynı yola). Kullanıcı telefonda ve masaüstünde girdi, kod e-postası geldi;
  deneme kullanıcılarına yeni adresi kendisi gönderiyor. Ayrıntı `KAYIT.md` › S13.15.4. Ondan önce S13.15.1–S13.15.3
  (alan adları, DNS ve Caddy, logo) ve S13.17 (öbür kütüphaneler ve âyet çalışması kipi sohbette, yayında), S13.16,
  B11, B10 bitti. **S13.15.5 da bitti (2026-11-27):** okuma platformu `read.ayinedar.org`, masa `lab.ayinedar.org`;
  eski adresler 308 ile; taslak sunucusunun kodu kuyrukta sıradaki birimin başında geçer. **Önde S13.15.6** (çatı
  sitesi `ayinedar.org`). Yeni davet bağlantıları `read.ayinedar.org/davet/…` verir. Açık kalan küçük iş:
  girişsiz tanıtım (`sohbet_hesap.HERO`) yalnız Risale'yi anar, Hakkında bütün kütüphaneleri; tanıtımdan önce bakılır
  (S13.15.6 ile). DMARC ≈2026-12-10'da `p=quarantine`. S12 (sohbet) yayında, Haiku 5.5 medium; 5 kişilik deneme yakın çevreyle sürüyor.
  Yerel deneme: `uv run --extra sohbet python -m risale_mcp.sohbet serve --dev` → `http://127.0.0.1:8010/sohbet/`
  (kod `data/interim/sohbet/eposta.log`'a; deneme hesabı `deneme@example.com`), arayüz denemesi
  `uv run --no-project --with playwright python scripts/sohbet-arayuz-dene.py`, ölçüm `… sohbet olc [--hizli]`,
  kullanım `… sohbet usage`, geri bildirim `… sohbet geri-bildirim` (sunucuda `.venv/bin/python -m …`). Yalnız sohbetin
  değişikliği `scripts/deploy.sh --sohbet` ile gider (≈10 sn; kayıt alınmaz, sohbet dışı kod değiştiyse durur; 2026-11-26). Telefon
  uygulaması "Sonra"da (S13.15'ten sonra, koşullu).
- **Kendi kendine sürenler:** D5 kuyruğu sunucuda Bakara'nın sonuna kadar (`scripts/taslak-sunucu.sh durum`,
  `https://lab.ayinedar.org/d5.html`). Dizin başvuruları (S4.1, S4.3, S4.7) ve Elmalılı izni (E6.1) "Bekleyen"de.
- **Tarihli hatırlatmalar:** (0) **Sohbetin denemesi başladı (2026-11-25), bitişi ≈2026-12-02:** 5 kişi, bir
  hafta. Başlangıç kaydı `data/interim/sohbet/deneme-baslangic-20261125.md` (o gün 3 kişi, 8 soru, 0,056 $, soru başı
  0,007 $, doğrulanamayan 0, 👍 2). Bitince yine `usage` ve `geri-bildirim --days 7` (sunucuda
  `.venv/bin/python -m risale_mcp.sohbet …`), sonra S13.17–S13.21'in sırası gözden geçirilir; öbür eklentiler (S13.17) o hafta
  yalnız yerelde hazırlanır. (1) **≈2026-11-30:** Anthropic'ten Risale için cevap yoksa S4.3'ün yedek yolu. (2)
  **2026-12-13:** kullanıcı mesaj gönderecek; taslaklar bitmemişse kuyruk durdurulur (`scripts/taslak-sunucu.sh dur`):
  Max 2026-12-14'te biter, Pro'ya geçmeden önce kuyruk durmalı (aynı aboneliği kullanır). (3) **Kuyruk durunca
  (Aralık):** tek tefsir kurulumu ("Sıradaki" 6: B3, E6) ve D16.
- **Kullanıcıdan beklenen:** "Bekleyen"deki cevaplar gelince haber vermek; dizin metinleri başvurular sonuçlanınca
  (`docs/e5-dizin-metni-taslagi.md`); S10'un karşılama sayfası (`read.ayinedar.org/#/~hosgeldin`) ve kopyalama damgası, sonra ilk
  davetler (`scripts/sunucu.sh taslak davet <e-posta>`); lügatın eşleme örnekleri (`data/interim/lugat/olcum.md`);
  "Sıradaki" 2 (Risale'si az birimler); E8.6 için Arapça okuyan bir denetçi.
- Bir birimin durumu: `uv run python scripts/d1-durum.py [birim]`. `data/d1` her adımda commit ve push. Uzun işler
  `scripts/d1-arka.sh baslat <ad> …` ile.

Sıra (kullanıcının kararı, 2026-11-22): dış adımlar önce (cevapları haftalar sürer); davetin ön şartları (S10, A4) Max
bitmeden (2026-12-14); mekanik işler (E5, E7) Pro'da da yürür; tefsir verisine Aralık'ta tek dokunuş.

**"Şimdi" bloğunun 2026-11-27 – 2026-11-28 notları ve sıranın 2026-11-27 – 2026-11-28 gerekçesi** (2026-11-28
akşam, sıra yeniden kurulurken taşındı; değiştirilmeden):

- **Son adım (2026-11-28): S14.8 bitti ve yayında.** Ayrıntı "Sıradaki" › S14 › S14.8. `search_all`'ın sırası
  (tefsir, Risale, hadis, klasik) kesin değil: kullanıcı cevaplara göre yeniden bakabilir. Sonra S14.7 (yeni modlar) ya
  da E9. S14.6'nın duyurusu yayında (2026-11-28, kullanıcı web düzenleyicide düzeltti):
  `ayinedar.org/yenilikler/2026-11-28-kuran-ve-sunnet-etrafinda.html`.
- **Son adım (2026-11-28): S13.23 bitti, S14 planlandı.** Kullanıcının fikri: Âyinedâr bütün İslâm âleminin
  platformu olsun, Risale cevapları bugünkü gibi kalsın. Plan `docs/s14-acilis-plani.md` (kapılı; S14.6'ya kadar
  yayında değişiklik yok); S13.23.5 (giriş sayfası) S14.5'e katıldı. S14.1'in beş kararı verildi (2026-11-28: Kur'ân
  ve Sünnet merkezli; önce Kur'ân ve Sünnet, "Risale-i Nur'dan cevapla" seçeneği; Risale adıyla öne çıkan kütüphane;
  çatıda Âyinedâr adı; fıkıhta "kitaplar ne diyor, mezhebiyle"). S14.2 bitti (öneriler uygun; giriş
  sayfasının ve rehberin örneği altyapıdan sonra genel bir soruyla, Risale'nin de ele aldığı bir konudan; konu taraması
  Risale'ye ait kalır). S14.3 bitti: genel set dondu (`tests/golden/genel_sorular.json`,
  26 soru), temel ölçüm alındı. S14.4 bitti (2026-11-28): genel talimat, `search_all`, önekli Risale araçları,
  "Risale-i Nur'dan" modu; kullanıcı A'yı seçti (bütün kütüphaneler varsayılan açık), sayfaya bağlandı; hepsi
  `SOHBET_GENEL`'in arkasında, yayın S14.6'da. İnce ayarlar S14.8'de. S14.5 bitti (2026-11-28): metinler işlendi (çatı tr/en, sohbetin
  `SOHBET_GENEL`'e bağlı metinleri), genel örnek "Kişi imanını nasıl arttırır?" (22. üretim, kullanıcı seçti). S14.6: genel sayfa
  yayında (2026-11-28, `scripts/deploy.sh --code`, araç çıktısında fark yok, sunucuda uçtan uca denendi); okuyucuya giden
  metinlerde noktalı virgül virgüle çevrildi; duyurusu yayında.
- **Önceki adım (2026-11-27 gecesi): S13.15 bitti.** Çatı sitesi `ayinedar.org` yayında (S13.15.6): ana sayfa sohbete
  çağırır, Yenilikler ve Çalışmalar çatıda (risalemcp.com'daki adresler 308), çatı ve sohbet arama motorlarına açık.
  Ayrıntı `KAYIT.md` › S13.15.6. **Önde (kullanıcının kararı, 2026-11-27):** S13.23. B13, S13.23.1–S13.23.4 ve S13.23.6'nın
  sohbet tarafı yayında (örnek cevabı kullanıcı onayladı; okuyucuya görünen ad "mod"). S13.23.7 (rehber sağ üstteki bildirimle başlar) yayında (2026-11-28). S13.23.8 (okuma platformunda aynı
  bildirim ve rehber) yayında (2026-11-28). S13.20 (İngilizce ve Arapça arayüz) S14'ün anlatımından sonra. ≈2026-12-04 e-posta teslim süreleri ve spam yeniden bakılır
  (`sohbet_hesap eposta-sure`, Postmaster Tools). S13.22 dizin kararlarını bekliyor.
- **Yenilikler duyurusu yayında (2026-11-27):** kullanıcı web düzenleyicide düzeltti, `ayinedar.org/yenilikler/2026-11-27-ayinedar.html`.

Sıra (kullanıcının kararı, 2026-11-27): S13'ün açık adımları önde (S13.22 dizin kararlarına bağlı); sonra mekanik
işler (E7, B9, E8; Pro'da da yürür); tefsir verisine Aralık'ta, D5 kuyruğu durunca tek dokunuş (B3, E6), D16 da o
zaman. Önceki gerekçe (2026-11-22) `KAYIT.md` › "Sıradaki'nin notları"nda. **2026-11-28 (kullanıcının kararı):**
S14 en önde; E9 S14.6'dan sonra, E10 en son.

**2026-11-28 akşam ("Şimdi"den taşındı, 2026-11-29 gece):**
- **Önceki adım (2026-11-28 akşam): sıra yeniden kuruldu** (kullanıcının kararları, aşağıda "Sıra"). S14 bitti ve
  yayında (genel sayfa, S14.8'in ince ayarları; duyuru `ayinedar.org/yenilikler/2026-11-28-kuran-ve-sunnet-etrafinda.html`),
  ayrıntısı `KAYIT.md` › S14. Modlar yeni iş S15. **Önde S13.22**, sonra S13.19.1. `search_all`'ın sırası (tefsir,
  Risale, hadis, klasik) kesin değil: kullanıcı cevaplara göre yeniden bakabilir (`sohbet.SEARCH_ALL_ORDER`).
  Sohbette 17 hesap (15'i dışarıdan), 2026-11-28 akşam.

**"Sıradaki"nin sıra notları (2026-11-28 – 2026-12-11)** (2026-12-11'de PLANLAR'dan taşındı, kullanıcının sorusuyla:
sıra tabloda ve "Şu an"da duruyordu):
Sıra (kullanıcının kararı, 2026-12-11): erişilebilirlik ve tanıtım öne ("Yön"). S23 (bitti) → B22 → S26 → S24 →
S27 → S13.19.6 → S25 → S28; ardından B20'nin sonraki turları, S13.20, B12. S25 2026-12-12'de kalktı
(kullanıcının kararı: özü sohbette var, sayaç da eklenmedi; gerekçesi `PLANLAR.md` › "Dondurulan"), sıra S28'e geçti. Aynı gün: S27 S13.19.6'nın önüne, E8
"Sonra"ya (kullanıcının kararları; S13.20'nin Arapça kısmı E8'i bekler, İngilizcesi beklemez). D18, S13.19.4 ve S13.19.5 "Sonra"ya, modların
Otomatik'e taşınması da "Sonra"da. Ölçü (S26) paylaşımdan önce: Instagram'ın getirdiği okuyucu ölçülerek karşılansın.
Önceki (2026-12-06): B18 → B19 → D18 → DeepSeek ile okuma turları (B18 ve B19 2026-12-07'de bitti,
turlar B20'de, Tur 1–2 bitti). Model değişti, hata profili
de değişir: önce bilinen kararlar ve veri işleri, sonra turlar onları sınar. D18 Haiku'ya göre yazılmıştı, DeepSeek'le
önce ölçülür, kısa cevap S13.19.6'ya.
Önceki (2026-12-05): D17'den kısa cevap, fıkıh ve mezhep D18'e ayrıldı, hemen ardından.
Önceki (2026-12-03): D17 başa (okuyucular geri dönmüyor, önce ucuz ve ölçülebilir deneme).
Önceki (2026-11-30): S21'den sonra S13.19.2 (lügat, bitti) ve S13.19.3 (devamını oku), siyerden (E9)
önce: erişilebilirlik özellikleri, özellikle İslâmî terimlere yabancı okuyucu için yeni kaynak eklemekten önemli.
Önceki (2026-11-28 akşam): S13.21 sıradan çıktı, süreçtir ("Yön"); S13.18 ve S14.7 tek yeni iş
S15 (modlar; bölünmez, içerik bekleyen modlar kendi işlerinde: siyer E9'da, fıkıh E10'da); S13.19 altı parçaya bölündü,
paylaşım bağlantısı öne alındı; S13.22 taşıma değil kopya, dizin kararlarını beklemez; E10 siyerden hemen sonra.
Tefsir verisine D5 kuyruğu durunca tek dokunuş (B3, E6): D5 2026-11-30'da bitti, kullanıcının kararıyla (2026-12-01) şimdi, S13.19.3'ten önce.

**"Şimdi"nin tarihli hatırlatmaları kalktı (2026-12-13, kullanıcının kararı):** hatırlatma olarak dördü de kalktı. (1) ≈2026-12-02 sohbet denemesinin sonu (`sohbet usage`, `geri-bildirim --days 7`, başlangıç kaydı `data/interim/sohbet/deneme-baslangic-20261125.md`): ölçü kullanıcının yan yana okumasıdır, gerekirse istendiğinde bakılır. (2) ≈2026-12-04 e-posta teslim süreleri ve spam: kullanıcı postaların artık spama düşmediğini biliyor. (3) ≈2026-12-10 DMARC `p=quarantine`: **yapıldı** (kullanıcı Cloudflare'de değiştirdi, 2026-12-13): `ayinedar.org` ve `risalemcp.com` `v=DMARC1; p=quarantine` (1.1.1.1 ve 8.8.8.8'den denetlendi, iki alan adında Scaleway DKIM kaydı duruyor), `ayinedar.com` zaten `p=reject`. Sohbetin postaları SPF ve DKIM'den geçtiği için etkilenmez. Bu adreslerle başka bir servisten gönderilirse o servis SPF ya da DKIM ile tanıtılmalıdır. (4) 2026-12-13 Max'in bitişi (2026-12-14) için kullanıcının mesajı: kullanıcının kendi işi, D5 kuyruğu 2026-11-30'da durmuştu.

**2026-12-30 (planların elden geçirilmesi, kullanıcının isteği):** "Bekleyen" boşaldı: HA4 (Hadis Veritabanı) ve E6.1 (Yazma
Eserler Kurumu) kapandı, cevap gelmedi. "Sonra"dan çıkanlar: el-Bahru'l-Muhît (Aralık'ta kuruldu, yayında) ve Risale sayfasının
İngilizce örnek konuşması (yalnız genel sayfa kapanırsa gerekirdi). Eklentilerin taşınması maddesinde yalnız kalan işler
bırakıldı. Koddan ve veriden bakılıp hâlâ geçerli olduğu görülenler: Buhârî'nin ilk hadisi künyesiz, İbn Kesîr'in Sîre'sinde
cümle sanılan başlık duruyor. Elmalılı'daki birim kayması yeniden ölçülmedi.
Kullanıcının kararıyla aynı gün: D18 kapandı, taslak hattının Bakara'dan sonrası ve okuyucu notunun paragrafı "Dondurulan"a,
defter, okuma platformuyla bağ ve Instagram şablonları "Fikirler"e geçti. Testçilere haftalık görev verilmeyecek, testçi sayısı yeterli.

## Yönün eski kararları

`PLANLAR.md`'nin "Yön" bölümünden değiştirilmeden taşındı (kullanıcının kararı, 2026-12-14). Bugün geçerli
olanlar: dondurulan bağlar ve tercüme programı `PLANLAR.md` › "Dondurulan"da, eser ölçütü E2'de, kendi model
"Fikirler"de. 2026-11-21 kararı 2026-12-01'de geri alındı.

**Yön (kullanıcının kararları, 2026-11-09)**

MVP bitti (2026-11-07): risale, hadis ve tefsir bağdaştırıcıları yayında, cevapların doğruluğu iyi. Sonraki yol
konuşuldu:

1. **Okumayla kurulan ve denetlenen bağlar donduruldu.** Geri dönüt: bağdaştırıcıyı kullanan model, eserler
   arasındaki ilişkiyi metin önündeyken sohbet sırasında zaten kuruyor; bu MCP'lerin varlık sebebi de bu. İlişkiyi
   önceden kaydetmek ancak onu denetleyecek bir heyet varsa değer taşır, o heyet yok. Mekanik bağlar (âyet birimi,
   tefsirdeki Kur'ân alıntısı, Risale'nin hadislerinin lafzı, âyet ilişkileri) birer dizindir, model onları sohbette
   kuramaz: kalır ve yenilenir.
2. **Tercüme programı donduruldu.** İzinler parça parça gelir, her tercüme ayrıştırma, hizalama ve kaynak ister;
   emeğin karşılığı az. Modelin tercümesi "Yapay zekâ tercümesi" damgasıyla verilir (bugünkü kural). Talimata
   "tercümeyi internette ara" konmaz (web'den gelen söz kütüphanenin bulgusu gibi sunuluyordu, 2026-11-09 10.59
   sohbeti); kullanıcı yayımlanmış tercümeyi açıkça sorarsa model web'e bakabilir, bulduğunu yayıncısıyla ve
   Kaynaklar'ın dışında verir. Diyanet izin vermedi (2026-11-12, "Bekleyen"den kapandı): Kur'an Yolu yok, Diyanet İşleri meali
   çıkarıldı (B6); Elmalılı asıl metninden (E6).
3. **Planlar tek belgede:** bu belge.
4. **Eser ekleme ölçütü** (aşağıda E2): her tavsiye edilen eser eklenmez; ölçütle seçilir.
5. **Kendi model ve üyelik:** konuşuldu, karar yok (aşağıda "Fikirler").

**Yön (kullanıcının kararı, 2026-11-21; 2026-11-21'de düzeltildi):** taslak işinin **geliştirme aşaması bitti**:
kullanıcının sorusu ("yapay zekâ neyi yapabilir, neyi yapamaz, İşârât'ın bir mislini yazabilir mi?") cevabını buldu.
Çalışma temposu aynı kalır; değişen yalnız taslak hattının geliştirilmemesi. (1) D5 Max planı süresince sürer
(Max 2026-12-14'te biter, bir haftalık kullanım sıfırlama hakkı var), Bakara biterse ne âlâ. (2) Odak: MCP
sunucularının iyileşmesi, taslakların ve sunucuların insanlara, özellikle ehil ve tefsirle ilgilenenlere ulaşması
(S8 sonuç yazısı ile başlar). (3) Max'tan sonra Pro plana dönülür: **ondan önce taslak sunucusundaki D5 kuyruğu
durdurulur** (aynı aboneliği kullanır, Pro kotasını yer). (4) Taslak usulünün değişmesi ve vecih haritası
"Fikirler"de.
**2026-12-01'de geri alındı** (kullanıcının kararı): "taslak hattı geliştirilebilir, hatta geliştirmeliyiz; zaten bunun
için yaptık." Hattın genellenmesi, kısa sûrelerin usul kararı ve denemeler "Sonra"nın başında; odak şimdilik
Âyinedâr'da. (1)'in Bakara'sı bitti (2026-11-30), (3)'ün kuyruğu kendisi durdu.

## Aşamalar ve kimlikli işler

2026-11-09'a kadar CLAUDE.md'deki aşama ve adım listesi, değiştirilmeden taşındı. Dondurulan işlerin maddeleri
(HA4, HA6, Y0.2, Y1.3, Y1.4, Y1.8, Y3, Y4, tercüme programı) `PLANLAR.md` "Dondurulan" bölümüne göre okunur.

### Aşamalar

Tamamlananlar: 1–12, 13 (küçültülmüş), 13.2 ve 14 (indirici, ayrıştırıcı, cümleler, diğer eserler, veritabanı, MCP sunucusu, uçtan uca test, anlamsal arama, Kur'ân katmanı, âyet ilişkileri, aslı Arapça eserler, uzaktan erişim, hadis katmanı), bir de veri düzeni (alanlar, koleksiyonlar, profiller; 2026-11-02). Geçiş kalitesi 2026-10-30'da bitti (`docs/risaleoku-gecis-plani.md`).

Sıradakiler (kullanıcının sırası):

13. **İç atıf ağı (küçültüldü, 2026-11-02):** Ölçüm: anlamsal aramanın kaçırdığı 8 soruda (15'in her ikincisi) gönderme beklenen bölüme 2'sinde götürdü, 1'inde zayıf bağ, 5'inde yol yok; ikisi de düz numaralı, metinde görünen göndermeydi. Bu yüzden yalnız iki iş yapıldı: sunucu talimatında "metin başka yere gönderiyorsa orayı da oku" kuralı ve eski adlar sözlüğü (`books/old_names.json`; her kayıt kanıtlı; `read_section`, `get_outline` `text_elsewhere` verir, talimatta liste). Gönderme tablosu ve ters yön aracı ("buraya kim gönderiyor") ertelendi; Aşama 15 isterse başında yapılır (≈1.700 numaralı gönderme; Fihrist ve derlemeler dışarıda; talebe mektupları ayırt edilemediği için "metnin göndermesi" denir, müellife mal edilmez; `Şuâ` alt başlık da olabilir). Gönderme tablosu gelince Risale – Risale gönderme bağı olarak `data/links/risale/`'ye girer, eski adların yanına.
13.3. **Kaynak seçimi:** Hangi eser için hangi kaynağın kullanılacağını kullanıcının istediği zaman belirleyebileceği bir sistem; arayüzü de olabilir. Bugün seçim `catalog/`'da koddadır. Kaynak değişince kimlikler ve cümle numaraları kayabilir: seçim, eski atıfların etkisini göstermelidir. `docs/izinler.md`'de izni olmayan kaynak genel sunucu için seçilemez.
15. **Konu fihristi (2. hedef):** Konu → cümle listeleri. Anlamsal aramanın üzerine kurulur; konu listesi ve her konunun cümleleri elle gözden geçirilebilir bir dosyada durur, sunucuya araç ya da kaynak olarak eklenir. Konu, ardışık cümle aralıklarından ("pasaj") oluşan ayrı bir katmandır. Konu ortak adrestir (âyet gibi; `konu:` ad alanı, ilişki bağı, denetimli): iki yer arasında konu bağı kurulmaz, sohbetteki "başka nerede geçiyor" cevabı arama sonucudur, bağ değildir (kullanıcının kararı, 2026-11-05). Konu listesinin nasıl kurulacağı aşamanın başında kararlaşır (öneri: Fihrist Risalesi'nden ve başlıklardan, düz liste, bölüm düzeyi; konu adı yorumdur).
16. **Kontrol işaretlerinin işlenmesi:** Arayüzden dışa aktarılan `risale-kontrol-notlari.json` ayrıştırıcı düzeltmelerine dönüşür. Her ✗ için kök neden bulunur. Önce bir kontrol kuyruğu: şüpheli yerler (çok uzun cümleler, boş bölümler, düşük eşleme oranı, PDF kaynaklı eserler) otomatik listelenir.
    - Kuyrukta bekleyen (kullanıcı: şimdilik kenarda, 2026-11-03): Nutuk'ta "birinci kılıç" başlığının altında Divan-ı Harb-i Örfî'den bir paragraf duruyor olabilir (altın soru K5'in cevabında model bildirdi, `20261103-081252`; Âsâr-ı Bediiyye'de birinci kılıç "İttihad-ı millî"). Bakılmadı.
17. **Kızıl İcaz'ın Türkçesi:** Prof. Dr. Ahmed Akgündüz'e izin ve dijital nüsha isteği (`docs/akgunduz-izin-epostasi.md`, Ta'likat tercümesi de), cevap bekleniyor. PDF ayrıştırmasına cevap gelmeden başlanmaz (kullanıcının kararı). İzin kısmı tercüme programındadır (`docs/tercume-programi.md`).
    - Dijital nüsha gelirse doğrudan ondan ayrıştırılır. Gelmezse ve kullanım izni varsa `data/raw/kullanici/kizil-icaz/kizil-icaz.pdf` (399 sayfa resim, kalem işaretli) Claude API Message Batches ile Opus okunur (yerel OCR yetersiz; tahmin ≈12–15 $).
    - Yalnızca Türkçe tercüme okunur; bölümler `kizil-icaz-arabi`'ye paralel kimliklerle bağlanır; baştaki mütercim girişi alınmaz. Okunmuş sayfalar ham veri olarak PDF'in yanında saklanır. Bloklar türüyle işaretlenir (beyit, şerh, hâşiye, dipnot, başlık); okunamayan yer tahmin edilmez. Önce 10 sayfalık deneme, kullanıcı onaylarsa kalanı. Ayrıştırıcı `books/kizil_icaz.py`.
    - İzin yoksa eser `private` kalır, sunucuya gitmez.
18. **Gemini:** uzak MCP bağlayıcısının Gemini uygulamasında (ve Gemini CLI'da) nasıl eklendiği aşamanın başında araştırılır; sitede "yakında". Sunucu değişmez.
19. **Osmanlıca–Türkçe eşleme:** Kullanıcının Osmanlıca istemesinin asıl sebebi: bir alıntıda isterse Türkçe metinle birlikte oranın Osmanlıcasını da vermek. Türkçe ve Osmanlıca paragrafların (harf çevirisi ya da çapa olarak Arapça satırlar ve başlıklar) eşlenmesi, Türkçe cümleden Osmanlıca karşılığa bağlantı, `get_passage`/`read_section`'a isteğe bağlı Osmanlıca çıktı. Baskı farkı: Osmanlıca Envar, Türkçe erisale. Bir eşleme örneklemi kullanıcıya gösterilir.
    - **Önce kontrol: Osmanlıcalar erisale'den alınabiliyor mu?** Ön bulgu (2026-11-02): erisale'nin okuma ayarlarında "Osmanlıca (Hatt-ı Kur'ân)" görünümü ve kelime düzeyinde "Osmanlıca/Türkçe Okuma İpucu" var (`osmanlicaVisibility`, `osmTooltipVisibility`; varsayılan kapalı). Ama indirdiğimiz sayfalarda Osmanlıca metin yok, `sitemap-tr.xml`'de Osmanlıca sayfa da yok; metnin nereden geldiği bulunamadı. `/api/` yolu robots.txt'te yasak, oradan indirilmez. Kullanıcı e-Risale ekibinde olduğu için kaynak ve izin ekipten sorulur (mevcut iznin Osmanlıcayı kapsayıp kapsamadığı dahil). Metin alınabilirse kelime eşleşmesi hazır gelebilir ve baskı farkı kalkar: Envar'lı eşleme yapılmadan önce karar verilir.
20. **Kaynakçada doğrudan bağlantı:** e-Risale ile görüşmeden çıkan öneri (2026-10-30): kaynakçada yolun yanında metnin kendisine bağlantı verilir, kullanıcı metne doğrudan ulaşır. Atıf hangi kaynakta geçiyorsa (erisale.com ya da risaleoku.com) o kaynağın ilgili yerine bağlantı konur. erisale'de bölümün `url`'si outline'da var; risaleoku uygulamasında bölüme doğrudan bağlantı olup olmadığı ve sayfa/bölüm adresinin biçimi aşamanın başında araştırılır. `cite` sonucu (`cite_as`, `bibliography`), sunucu talimatı, proje talimatları ve `citations.CITE_NOTE` buna göre değişir; bağlantı veriden gelir, tahmin edilmez, kaynakta karşılığı olmayan atıf bağlantısız kalır. Yerel eserler ve Kur'ân ayrı düşünülür.

#### Hadis aşamaları

Hadis katmanının kendi sırası (kullanıcı, 2026-11-03). Risale aşamalarından ayrı numaralanır (HA). Önerilen sıra
aşağıdadır, kullanıcının onayıyla değişir. Ayrıntılı geçmiş: `docs/hadis-plani.md`, kitaplar: `docs/hadis-kitaplari-plani.md`.

- **HA1. Bağ altyapısı (Risale–hadis bağlarını kendi yapısına taşımak):** Bugün bağlar dağınık: `arabic.hadith_support`, `hadith_matches`, `hadith_located`, `hadith_region`, `hadith_readings`. Ortak bir bağ kaydına taşınır: kaynak (cümle ya da geçiş), hedef (rivayet kimliği `bukhari/52`), tür (lafız, kısaltma, mânen, künye), güç, kanıt, yöntem (derlem, künyeli arama, okuma), `data/links/` altında dosya. `ayah_links` aynı yapıya geçer: bütün eserlerin bağ ağının altyapısı budur (Risale içi göndermeler, ileride tefsir). Önce yapılır, çünkü sonraki aşamalar bağ üretir; bağlar iki kez taşınmasın. `hadith_support` bağlardan türetilen özet olur.
- **HA2. Hadis kaynaklarını kütüphaneyle sınırlamak:** Eşleşme yalnız `data/library/hadis/` kitaplarından gelir; Sanadset'teki tefsir, tarih, tabakât ve mevzu derleyen kitaplar rivayet kaynağı olmaktan çıkar (bugün eşleşmelerin bir kısmı oradan). Künyedeki kitap adı (İhyâ, Keşfü'l-Hafâ…) nâşirin künyesi olarak kalır; o kitaplar rivayet kaynağı sayılmaz. HA3 ile birlikte ilerler: kitap eklenmeden Sanadset'ten gelen sağlam eşleşmeler (Müsned, Müstedrek…) kaybolmasın; geçişte kaybolanlar sayılır.
- **HA3. Doğrulanmış hadis kaynaklarını eklemek:** İlk dilim (Kütüb-i Sitte, Muvatta) bitti. Sonraki kitaplar doğrulanamayan künyelerin sıklığına göre: Müsned, Müstedrek, Dârimî, İbn Hibbân, Beyhakî, Taberânî, sonra derleme kitapları (Mecmaü'z-Zevâid, Keşfü'l-Hafâ, Feyzü'l-Kadîr, Kenzü'l-Ummâl). Kaynak önce OpenITI'de aranır; her kitapta künyenin numara sistemi (Müsned'de cilt:sayfa) ve bölge ölçümü yapılır; ardından künyenin bölgesinde okuma (Adım 9) o kitaplara genişler. Okumaya kelimesi benzeyen ama sözü ya da sayısı farklı tuzak kontroller eklenir (Adım 9'un açığı).
- **HA4. Türkçe tercümeler:** Mütercimi belli ve izinli kaynak gerekir (Hadith API'nin `tur-*` baskılarının mütercimi bilinmiyor, alınmaz; risaleoku'nun Kütüb-i Sitte'si telifli). İzin istenecek adaylar: Diyanet (Tecrid-i Sarih, Hadislerle İslâm), İbrahim Canan'ın Kütüb-i Sitte Tercüme ve Şerhi (Akçağ). İzin gelmeden başlanmaz; e-posta taslağı kullanıcının seçtiği yayıncıya hazırlanır. Risale'deki hadislerin nâşir mealleri (`publisher_translation`) zaten vardır. Tercüme programına taşındı (`docs/tercume-programi.md`, 2026-11-06).
- **HA5. Hadis sunucusu (`hadis` profili):** Karar (kullanıcı, 2026-11-03): ayrı bağlayıcı, kod ve depo tek. `risale-mcp --profile hadis`, aynı makinede ayrı adres (ör. `mcp.risalemcp.com/hadis`); kendi sunucu adı, talimatı, gizlilik ve tanıtım sayfası, ayrı dizin başvurusu. Kullanıcı iki bağlayıcıyı birlikte ekleyebilir; araç adları sunucu adıyla ayrılır.
  - **Hadis sunucusunun araçları:** kitapları ve bâb ağacını okuma, rivayet arama (Arapça kelime ve anlamsal; Türkçe tercüme gelirse o da), künyeden ("Buharî, Ezân: 148") bölgeye ve rivayete gitme, rivayetin Risale'de geçtiği yerler (bağlardan, ters yön; Risale metnini kopyalamaz, atıf ve kimlik verir), dereceler âlimin adıyla.
  - **Risale sunucusunda kalan:** `find_hadith`, `get_hadith`, kaynakçanın hadis satırları; veritabanında yalnız Risale'ye bağlanan rivayetler. Hadis sunucusundaki tam rivayete kimlikle (`bukhari/52`) gönderme yapılabilir.
  - **Ortak veri:** bağlar `data/links/` dosyalarındadır (HA1), iki profil de oradan kurar; hadis kitapları `data/library/hadis/` (yalnız `hadis` profili tamamını alır).
  - **Lisans:** genel hadis sunucusuna yalnız izni açık kitaplar çıkar (OpenITI CC BY-NC-SA: kaynak, ticari olmayan, aynı lisans); Türkçe tercümeler kendi iznine bağlıdır (HA4). Ortak derlemler (e-Risale, Yeni Asya) hadis kitaplarını taşımaz.
- **HA6. Hadisçi:** Örneklem okumayla bulunanlardan (Adım 9) bir dilimle yenilenir; kararlar `tests/golden/`'a kilitlenir ve kurallara döner.
- **HA7. Yalnız Türkçe aktarılan hadisler:** 101 aday cümle (Adım 4); künye varsa künyenin bölgesinde aranır.

#### Tefsir altyapısı aşamaları

Ayrıntı ve gerekçeler `docs/tefsir-altyapi-plani.md`'de. Önce hazırlık, sonra pilot; her hazırlık adımı bugünkü Risale verisinde yapılır, ölçütü Risale'nin kimliklerinin, sayılarının ve araç çıktılarının değişmemesidir (sunucunun kullanıcıları var; hazırlık onların gördüğünü değiştirmez, pilot `private` kalır).

- **H0. Araç çıktısı karşılaştırması (bitti, 2026-11-04):** `uv run python -m risale_mcp.tool_snapshot record <ad>` sabit 96 çağrıyı (`tests/golden/tool_calls.json`: her araç, kaynaklar, hazır komutlar, hatalı girdiler; talimat ve araç şemaları da) genel profilde süreç içi MCP istemcisiyle kaydeder, `compare <önceki> <sonraki> [--expect araç…]` fark raporu verir (`data/interim/tool_snapshot/`); beklenmeyen fark varsa çıkış kodu 1, deploy edilmez. Anlamsal aramanın sorgu vektörleri diskte sabitlenir (Voyage aynı soruya biraz farklı vektör veriyor).
- **H1. Kimlik manifestosu ve derlem sürümü (bitti, 2026-11-04):** `manifest.py`. Her profil kurulumu bütün cümle kimliklerini özetleriyle ve bölüm yollarını kabul edilmiş manifestoyla (`data/manifest/<profil>/accepted.json.gz`) karşılaştırır: eklenen kabul edilir, silinen ya da metni değişen cümle ve silinen bölüm kurulumu durdurur (veritabanı yazılmaz; rapor `changes/`, kayma başladığı cümleyle; kasıtlıysa `--accept-id-changes`). `meta`da `corpus_hash`; `manifest release` yayına giden veritabanına etiket verir (`releases/`, önceki sürümle farklar), `cite` sonucu `corpus_version` taşır. `deploy.sh` veri gönderirken release'i kendisi yapar.
- **H2. Eserin yazarı (bitti, 2026-11-04):** `Work.author` (varsayılan Bediüzzaman; başkasının metninde bilinmiyorsa boş, tahmin edilmez), `translator`, `editor` (muhakkik), `compiler`; `authority` eserin kendi yazarına göre okunur. Değerler yalnız katalogun notlarının söylediği.
- **H3. Baskı kaydı ve izin kapısı (bitti, 2026-11-04):** `catalog/editions.py` her eserin dijital nüshasını ham verinin kendi bilgisinden kurar (indirme manifestosu: adres, zaman, dosya özeti; risaleoku kataloğu: raf ve raf grubu, yayınevi diye yorumlanmaz; Sikke'nin ek bölümü), `works.edition`'a yazılır. `catalog/permissions.py` `docs/izinler.md`'nin koddaki karşılığıdır; eser izin kaydına bağlıdır (varsayılanı sitesinden). Genel profil izni kayıtlı olmayan ya da reddedilen kaynaktan eser kurmaz: kurulum durur, eser sessizce düşmez. İstisna `Work.public_without_record` (kurulum her seferinde uyarır): yalnız Rumuzat-ı Semaniye, karar kullanıcıda. Şema 15; araç çıktıları değişmedi.
- **H4. Bağ uçlarının genelleşmesi (bitti, 2026-11-04):** `links.py`. Bağın iki ucu da bir eserin cümlesi, aralığı (`…/c004..c007`, aynı bölümde) ya da bölümü olabilir; metnin ad alanı koleksiyondan türer (`risale/kulliyat` → `risale:`; yeni koleksiyon eklenince ad alanı kendiliğinden geçerli olur, `tefsir:` bugün geçersiz). Kaynakta önek isteğe bağlıdır (öneksiz kimlik bu kütüphanenin metni; bugünkü dosyalar değişmedi), veritabanına öneksiz yazılır, hedef önekli kalır. `links.resolve` ucu çözer, önek eserin koleksiyonuyla tutmalı. Metinden metne türler (`TEXT_RELATIONS`, geçici, T5'te kesinleşir): `quote` + `same_words` / `transmits` (nakil), `relation` + `same_view` / `different_view` / `objection`; metne giden bağda tür zorunlu. Bağın anahtarı (`Link.key`): kaynak, hedef, tür, parça.
- **H5. Denetim kaydı (bitti, 2026-11-04):** `link_reviews.py`, `data/links/reviews/<alan>/<yöntem>.jsonl` (ayrı yerel git deposunda, açık depoda değil) ve `reviewers.json` (isimli denetçiler). Denetçinin adı ve kimliği araçlara ve veritabanına girmez, sabit numarası (`number`) girer (şema 20, kullanıcının kararı, 2026-11-05). Denetçinin ihtisası (Y1.2, şema 21): `reviewers.json`'da `fields` (`kuran`, `hadis`, `tefsir`, `risale`, `metin`; her biri `since`, isteğe bağlı `trial`, `until`); bağın gerektirdiği alanlar cinsinden ve uçlarından (`link_reviews.needed_fields`: lafızda hedefin, ilişkide iki ucun alanı, Kur'ân ile müfessir arasında yalnız `tefsir`, göndermede gönderenin); alanı tutmayan karar kaydedilir ama sayılmaz (`competent: false`), bağ ancak gereken alanların hepsi ehil kabulle karşılanınca "denetlendi"dir. Katılım şartları (Y0.5, `docs/katki-sartlari.md`; CC BY 4.0, toplu atıf, sitede yayımlanmaz, yalnız davetliye): denetçinin kabulü `reviewers.json`'da `terms` (`TERMS_VERSION`), kabulden önceki karar kurulumu durdurur; proje sahibi `owner: true`. Tefsir – tefsir ve Risale – tefsir bağlarında (iki ucu metin, lafız ya da ilişki) gerekçe her kararda zorunlu (`needs_reason`, 2026-11-05); denetçi ölçütü `docs/denetci-olcutu.md`. Satır bir karardır: bağın anahtarı, `status` (`reviewed`, `disputed` gerekçeli, `withdrawn`), denetçinin `strength` hükmü, tarih, gerekçe, `seen`, `origin`. Yalnız eklenir; denetçi ve bağ başına son satır geçerlidir, denetçiler birbirini silmez, model denetçi değildir. Geçersiz kayıt (listede olmayan denetçi, gerekçesiz itiraz) kurulumu durdurur; bağı profilde olmayan karar yüklenmez (`reviews_unmatched`). Şema 17, `link_reviews` tablosu; `find_ayah` bağın yanında `reviews` verir. İlk veri âyet ilişkilerinin 62 kararı (denetçi: kullanıcı, 2026-10-27; 57'si tam anahtarlı). Talimat değişti: deploy `DEPLOY_EXPECT="find_ayah instructions"` ile (`--expect` artık talimatı ve araç açıklamasını da kapsar).
- **H6. Ortak OpenITI okuyucu (bitti, 2026-11-04):** indirme `sources/openiti.py` (`Text`: depo, sabit commit, yol; `.txt` ve `.yml`, `data/raw/openiti/` alanlar arasında ortak, manifesto birleşir), okuma `openiti.py` (alana bağlı değil): üst bilgi ve baskı (`edition`: muhakkik, yayınevi, yer, yıl), `.yml` açıklaması (`version_info`: hangi baskıyla karşılaştırıldığı), paragraflar ve başlık seviyesi, `@QB@…@QE@` âyet aralıkları (metinde ﴿ ﴾), sayfa işaretinden paragrafın başladığı ve bittiği sayfa. OpenITI'nin kuralı: `PageV01P003` 3. sayfanın sonudur; son işaretten sonraki metnin sayfası bilinmez (`None`), tahmin edilmez. Sayfalar üst bilgideki baskınındır, `.yml`'deki karşılaştırma baskısının değil. `uv run python -m risale_mcp.openiti [anahtar…]` özet verir. `hadis_kutub.py` buna geçti: yedi kitabın 55.911 paragrafında metin eskisiyle harfi harfine aynı, kutub JSON'ları yalnız `printed` ve `source.edition` kazandı; 35.778 hadisin hepsi sayfalı, sayfa hiçbir kitapta geri gitmiyor (Buhârî 1 → 1/3, Buğa baskısı). Risale tarafında araç çıktısı değişmedi.
- **T0. Nüsha (bitti, 2026-11-04):** Envârü't-Tenzîl'in beş OpenITI sürümü sabit commit'ten (`fetch tefsir`, `sources/tefsir.py`, `data/raw/openiti/beyzavi-*`). Asıl nüsha **Shamela0023588** (Maraşlî tahkiki, Dâru İhyâi't-Türâsi'l-Arabî, 1418): adı bilinen tek tahkik, tutarlı sayfa işaretleri, her âyete başlık, noktalama. Kur'ân alıntıları işaretsiz (Kur'ân metninde aranır; JK'nın `@QB@` işaretleri denetim için). Muhakkikin girişi alınır, Maraşlî'nin diye işaretli ayrı katman olarak (kullanıcının kararı, 2026-11-04); müellife mal edilmez. Karşılaştırma tablosu `docs/tefsir-altyapi-plani.md`'de. `openiti.version_info` doldurulmamış `.yml` şablonunu bilgi saymaz.
- **T1. Ham veri incelemesi (bitti, 2026-11-04):** döküm `data/interim/tefsir/beyzavi-t1.md`: 39 âyet birimi, başlıkları birleşince hepsi Tanzil'le tutuyor; lemma işaretsiz; paragraf sınırları Shamela'nın biçim kalıntısı; Kur'ân alıntıları işaretsiz ama metinde.
- **T2. Kararlar (bitti, 2026-11-04, kullanıcı onayladı):** `docs/tefsir-altyapi-plani.md` "T2". Koleksiyon `tefsir`, eser `beyzavi` (`private`, Maraşlî `editor`), kimlik `beyzavi/2/6/c003`, giriş `beyzavi/mukaddime-tahkik` (muhakkik katmanı), hutbe, sûre düğümleri; birimin başında baskının âyet satırı (`kind: ayah`, cümle sayılmaz); paragraf yalnız cümle sonunda biter; bölücü değişmez; lemma aday işareti (T5). Örnek `data/interim/tefsir/beyzavi-t2-ornek.json`.
- **T3. Ayrıştırıcı (bitti, 2026-11-04):** `books/beyzavi.py` (kurallar başında), `catalog/tefsir.py`, yeni `Collection.TEFSIR`, `Group.TEFSIR`, `Site.OPENITI` ve izin kaydı `openiti`; baskı kaydı OpenITI manifestosundan ve üst bilgiden (`printed_edition`). `uv run python -m risale_mcp.build beyzavi` → `data/library/tefsir/beyzavi.json`: 46 düğüm (giriş ve iki kısmı, hutbe, 2 sûre, 39 âyet birimi), 422 paragraf ve 40 âyet satırı (`kind: ayah`, cümle değil), 977 cümle (birimlerde 767), hepsinde `printed` (`books/printed.py` paragrafın `page_breaks`'inden). Girişin alt düğümleri yalnız kendi içindekiler listesindeki iki kısım; öbür başlık satırları paragraf açar. `Node.extra` başlık ağacına `verses`, `printed`, `authority`, `by` yazar. `openiti.py` `### $` satırlarını tanır (`entity`). Yalnız yerel profil (`KISISEL` koleksiyonlarına `tefsir` eklendi); genel profilde araç çıktısı ve kimlikler değişmedi, yerelde 977 cümle ve 46 bölüm eklendi. `build_db`'nin parantezli alıntı yöntemi 3 Kur'ân alıntısı buldu (asıl tarama T5). Varsayılan arama Beyzâvî'yi getirmez (yalnız külliyat). Eksik: `read_section` âyet satırının metnini göstermiyor (T6).
- **T4. Bağların eksikleri (bitti, 2026-11-04):** `Link.target_display` (metin hedefinin atfı: hedefin metni o profilde yoksa gösterilen) ve `links.cite_as` (iki ucun atfı veriden: cümle, "… ile başlayan N cümle", bölüm); `check` hedefin kaymasını da yakalar (`target_moved`). Şema 18: `links.display`, `links.target_display`. `build_db` metin hedefli bağı ancak hedef bu veritabanındaysa ya da hedefin eseri katalogda, profile açık ve atfı kayıtlıysa yükler: yalnız yerelde duran esere (`private`, ör. Beyzâvî) giden bağ genel profile hiç girmez (`links_target_private`), atfı olmayan `links_target_no_display`. `Library.text_links(id)` bir cümleye, aralığa ya da bölüme dokunan metinden metne bağları iki yönde verir (öbür ucun atfı, bu sunucuda olup olmadığı, denetim kararları; araca T6'da bağlanır). Yeni yöntem `structure` (eserin yapısı söylüyor: müfessirin âyet birimi). Denetim kaydına komutla yazma: `uv run python -m risale_mcp.link_reviews add <alan/yöntem.jsonl> --source … --target … --type … --status … --reviewer …` (bağ veritabanında olmalı, `seen` veriden). Genel profilde araç çıktısı değişmedi; şema değiştiği için deploy veriyle.
- **T5. Bağlar (bitti, 2026-11-04, kullanıcının bakışını bekliyor):** `links_tefsir.py` (`uv run python -m risale_mcp.links_tefsir`, ≈3,5 dk; yerel veritabanından) → `data/links/tefsir/` (hepsi `private`): `structure.jsonl` 39 (birim → âyetleri, `verse_unit`, yöntem `structure`), `quran_text.jsonl` 419 (işaretsiz Kur'ân alıntısı: kelime sınırlı iskelet araması; en az 3 kelime ve 9 harf, birimin kendi âyetinde 2 kelime ve 4 harf; birden çok yerde geçen söze numara verilmez, 33; `lemma` adayı 115 = kendi âyetinin sözü cümle başında; kendi âyetinin cümle ortasındaki sözü zayıf), `corpus.jsonl` 10 («» içinde hadis işaretli 18 sözden 1'i derlemde bulundu, 4'ü kısmen, 11'i bulunamadı; parça anahtarı yok: Risale'nin hadis tablolarına karışmaz; rivayet metinleri `data/library/hadis/tefsir-beyzavi.json`). Eşik JK'nın `@QB@` işaretleriyle ölçüldü: isabet %97,5, JK'nın en az 2 kelimelik işaretlerinin %90,5'i kapsanıyor. Raporlar `data/interim/tefsir/t5-kuran.md` (ölçüm tablosu, 30'luk örneklem), `t5-hadis.md`, `t5-isarat.md`. İşârât ile Beyzâvî: her birimin İşârât'ta karşılığı var ama Arapça İşârât ile ortak 4 kelimelik diziler yalnız kalıp ifadeler: lafzen aktarım yok, ilişki okumayla. Ölçüt tuttu: tefsir bağlarıyla ve onlarsız kurulumlar arasında Risale'nin hadis, âyet ve denetim tabloları aynı; genel sunucunun araç çıktısı aynı. Not: `data/library/tefsir/` altındaki her JSON eser sayılır, başka dosya konmaz.
- **T6. Araçlar (bitti, 2026-11-04):** her ek veriye bağlıdır: veritabanında müfessir eseri varsa (`Library.has_classical`, bugün yalnız yerel profil) görünür, genel sunucunun araç çıktısı ve talimatı değişmedi (`tool_snapshot` t6). Şema 19: `nodes.extra` (âyet birimi `verses`, `printed`, katman `authority`/`by`), `sentences.printed`, `paragraphs.verses`. Eserin yazarı varsayılandan farklıysa sonuçlarda `author` (`list_works`, `search`, `semantic_search`, `get_passage`, `read_section`). `read_section`: birim başlığında `verses`, `printed`, katmanda `layer`; baskının âyet satırı metniyle (`kind: ayah`, `verses`, get_ayah'a yönlendiren not; cümle değil); cümlelerde `printed`. `get_passage` ve arama: muhakkikin girişindeki cümlede `layer` ("… Maraşlî's text, not the work's author's"). `find_ayah` tek âyette Risale'nin yerlerinden sonra `classical_works` (eser, yazar, âyeti işleyen birim, şerhteki alıntılar cümle başına bir kayıt). Yeni araç `text_links` (metinden metne bağlar, iki yön) ve talimata `CLASSICAL_INSTRUCTIONS` (yazarı söyle, Bediüzzaman'a mal etme, âyet satırı Kur'ân'dır, Risale önce, aynı âyet ilişki değildir, "tefsir" deme) yalnız o zaman. Altın sorular T1–T4 (`tests/golden/questions.json`, kategori `tefsir` ve tuzak; `golden_questions.md`'de yok, kullanıcının onayını bekliyor); ilk çalıştırma `20261104-164638`: 12/12 atıf doğrulandı, dördünde beklenen bölüm okundu; açık sorular (eserin "tefsir" diye anılması, aramanın ek ayırmaması) planda.
- **T7. Kullanıcı örneklemi (bitti, 2026-11-04):** `uv run python -m risale_mcp.links_tefsir --sample` → `data/interim/tefsir/t7-orneklem.html` (Arapça tek yazı tipi, büyük; önceki seçim ve numaralar korunur). İlk turdan: âyet metni kesilmeden ve bulunan kelimeler âyette vurgulu gösterilir; Kur'ân alıntısı bağı alıntının iskeletini parça anahtarı taşır (aynı cümlede iki alıntı ayrı bağ); alıntıyı haber veren kalıp kelimeler ("قائل", "قوله"…) alıntının başı olmaz; kendi âyetinin 2 kelimelik eşiği yalnız cümle başında (alıntılar 419 → 330, isabet %97,8). Kararlar denetim kaydında (`origin: T7`): lemma 13 ✓, A35 ✓; B hadisçiye bırakıldı; C (28 uzun cümle) kalır, `tests/golden/beyzavi_long_sentences.json`. İkinci turda kalan 18 satırın hepsi doğru: 40'lık örneklemin 32'si kayıtlı ✓, 8'inin bağı kural düzeltmesiyle kalktı; `find_ayah` müfessirin alıntılarında da `reviews` verir. **Pilotun ölçütü tuttu** (planda); sıradaki eser ve aralık kullanıcıyla seçilir, genel sunucuya çıkış ayrı karar.
- **Yol haritası (Y0–Y4, 2026-11-04):** pilotun değerlendirmesi ve nihai adım listesi `docs/tefsir-pilot-degerlendirme.md`'de. Y0 kişiler, izinler, kararlar (denetçi ölçütü ve adayları, izin soruları, Türkçe erişim kararı, katkı şartları, dizin politikaları; hemen ve paralel); Y1 planda yedi değişiklik ve âyet dosyası pilotu (kelime adresi, denetçi ihtisası, `proposed`, denetim arayüzü, HA2–HA3, arama, Keşşâf, Fâtiha dosyası); Y2 hadis ve tefsir sunucuları; Y3 katkı altyapısı (OAuth, `propose_link`, kuyruk, denetim akışı); Y4 katkılar, aday bağlar, âyet dosyaları. Kullanıcının dört adımı Y1–Y4'tür.

#### Yol haritası adımları (Y)

Her adımın sonucu ve kullanıcının kararları burada, bittikçe (kullanıcının isteği, 2026-11-05). Adımların tanımı
ve sırası `docs/tefsir-pilot-degerlendirme.md` "Nihai adım listesi"nde.

- **Bağ şeması (kullanıcı onayladı, 2026-11-05):** üç cins kalıcı: lafız (`quote`), ilişki (`relation`), gönderme
  (`reference`); alan çifti yeni cins açmaz, yöntem ve alt tür ayrı görünür. Hadis bağlarının hepsi lafız bağıdır
  (mânen nakil dahil); model okumaları Y1.3'te aday olarak aynı kayda girer. Risale – tefsir ve tefsir – tefsir:
  mekanik olanlar (aynı sözle nakil, Risale'nin müfessiri adıyla anması) Y1.7'de, okuma isteyenler katkı aşamasında;
  önce Y1.8'de bir denetçiyle biçim denemesi. Konu ortak adrestir, ikili konu bağı kurulmaz (Aşama 15). Hadis – hadis
  (aynı hadisin rivayetleri) Y2.1'de. Ayrıntı: `docs/tefsir-pilot-degerlendirme.md` "Bağ şeması".
- **Y0.1 Denetçi ölçütü (bitti, 2026-11-05):** `docs/denetci-olcutu.md`. Alanlar `kuran`, `hadis`, `tefsir`,
  `risale` ve bağ dışı `metin` (Arapça ayrı alan değil). Bağ → alan kuralı cinsten ve uçlardan: lafızda hedefin,
  ilişkide iki ucun alanı (Kur'ân – Risale `kuran` ve `risale`; Kur'ân – müfessir yalnız `tefsir`; Risale – tefsir
  `tefsir` ve `risale`), göndermede gönderenin. Davetle girilir (sayfadan yazan davet edilirse); her alan için 10
  satırlık deneme (en çok 1 hata, yanlışların hepsi yakalanır). İhtilafta oylama yok. Kullanıcının alanları `kuran`,
  `risale`, `metin`. Tefsir – tefsir ve Risale – tefsir kararlarında gerekçe zorunlu (`needs_reason`). Görünen ad:
  gerçek ad ya da kısaltma, takma ad yok; ayrılan denetçinin adı istenirse gizlenir.
- **Kararlar açık depoda değil (2026-11-05):** depo herkese açık kalır; `data/links/reviews/` `.gitignore`'da, kendi
  git deposunda, uzak kopyası özel `fatihebrarinan/risale-mcp-denetim` (karar ekleyince orada commit ve push).
  Araçlar ve veritabanı denetçinin adını değil sabit numarasını taşır (`number`, şema 20; kullanıcı 1). Adı proje
  sahibi ve tefsiri yazacak heyet bilir.
- **Y1.2 Denetçinin ihtisası (bitti, 2026-11-05):** şema 21; `reviewers.json` `fields` (`since`, `trial`, `until`);
  karar yalnız denetçinin karar tarihindeki alanlarında sayılır, alanı tutmayan `competent: false`; araçlarda kararın
  `fields`, bağda `review_fields: {needs, covered}`. Kullanıcının eşleşen 89 kararı ehil ve tam. Deploy edildi
  (`yayin-20261105-230221`).
- **Y0.2 Denetçi daveti (sürüyor):** `docs/denetci-daveti.md`: yedi adım (aday, davet, cevap, deneme, şartlar,
  kayıt, ilk tur), e-posta ve WhatsApp metni, alan paragrafları, deneme planı. Adaylar yalnız özel depoda
  (`data/links/reviews/adaylar.md`). Kararlar: hadis denemesi cevabı yapıdan bilinen satırlarla; tefsir daveti Y1.7'yi
  bekler (aday yok); davet "adınızı heyet ve proje sahibi bilir" der. Kullanıcı bir adayla görüşüyor (Risale, Kur'ân,
  hadis); haber gelince deneme dosyası hazırlanır.
- **Y0.5 Katılım şartları (bitti, 2026-11-05):** `docs/katki-sartlari.md`. Katkı lisansı CC BY 4.0, toplu atıfla
  ("Risale-i Nur MCP denetçileri (Denetçi N)"); lisans geri alınamaz, geri çekme kararın geçerliliğini kaldırır.
  Yapay zekâ yardımı gerekçede belirtilerek serbest. Şartlar sitede yayımlanmaz, yalnız davetliye; gizlilik bilgisi
  şartların 11. maddesinde, sitedeki politika değişmedi (Y3'te değişir). Kabul `reviewers.json`'da `terms`
  (`TERMS_VERSION` 1); kabulden önceki karar kurulumu durdurur; proje sahibi `owner: true`.
- **Y0.3 İzinler (bitti, 2026-11-05):** e-Risale (sözlü, yazılı nüsha yok) ve risaleoku (yazılı: kazanç olmaması ve
  kaynak gösterilmesi şartıyla) kullanıcının metinlerle yapacağı her işi, nurpedia şartsız ("uygun bulduğunuz
  şekilde", kaynak gösterme ricası) kabul etti. Ayrı sunucular ve yerel paket kapsamda (pakette kaynaklara nezaketen
  bilgi ve şartlar paketin içinde); Osmanlıca izin değil teknik soru (Aşama 19). Yazılı cevaplar yerelde
  `data/raw/kullanici/izinler/`; kayıt `docs/izinler.md` "Kapsam" ve `catalog/permissions.py`.
- **Y0.4 Türkçe erişim (kararlar 2026-11-05):** `docs/turkce-erisim.md`. Sohbette modelin tercümesi damgalı ("yapay zekâ tercümesi"), alıntı bloğunda yalnız Arapça asıl, `cite`'a ve kaynakçaya girmez, müfessire mal edilmez; kütüphanede model tercümesi saklanmaz (veride kaynak gibi görünür); denetim arayüzünde Arapçası sınırlı denetçiye geçici, damgalı yardımcı tercüme; uzun vadede izinli tercümeler, bütün alanlar için bir tercüme programıyla (öneri bekliyor). Talimata işlenmesi Y1.8 ve tefsir sunucusuyla.
- **Tercüme programı (kullanıcı onayladı, 2026-11-06):** `docs/tercume-programi.md`. Bütün alanların izinli Türkçe
  tercümeleri tek programda (HA4 ve Aşama 17'nin izin kısmı buraya taşındı): TR1 envanter (`docs/tercumeler.md`,
  künyeler katalogdan doğrulanır), TR2 öncelik (Risale'deki ağırlık, iznin alınabilirliği, dijital nüsha), TR3 izin
  dalgaları (önce devlet kurumları: Diyanet, TDV, TYEK; e-postayı kullanıcı gönderir), TR4 tercüme katmanı (ayrı eser,
  `Work.translation`, paralel kimlik, hizalama; araçta önce izinli tercüme, yoksa damgalı yapay zekâ tercümesi), TR5
  tercümesi olmayanlar için gönüllü mütercimler (açık ilke sorusu).
- **TR1 Envanter, 1. tur (2026-11-06):** `docs/tercumeler.md`: 14 hadis, 6 tefsir, 2 Risale tercümesi, her biri
  doğrulama düzeyiyle (kütüphane kataloğu / yayınevi-ilan / çelişkili). Bulgular: devlet kurumlarının tercümeleri
  az ve tam değil (Diyanet'in Buhârî'si muhtasar Tecrîd-i Sarîh, TYEK'in Keşşâf'ı sürüyor, metinle birlikte); tam
  hadis tercümeleri çoğunlukla eski ve ticari yayınevlerinde (hak mütercimde de olabilir); hiçbirinin dijital nüshası
  doğrulanmadı (Hadislerle İslâm hariç, o da seçme). Telif süresi notu: Babanzâde'nin kısmı (ö. 1934) serbest, ama
  Diyanet baskısının düzenlemesi sorulmadan alınmaz. Sırada 2. tur (eksik künyeler, dijital nüsha) ve TR2.
- **MVP (kullanıcının kararı, 2026-11-06):** `docs/tefsir-pilot-degerlendirme.md` "MVP". Bütün metinler, adresleri
  ve yalnız net bağlar (âyet birimi, tefsirdeki Kur'ân alıntısı, Risale'nin hadislerinin yeni kitaplarda lafzı;
  mevcut bağlar kalır; okuma isteyen ilişki kurulmaz); tercüme eklenmez (Risale'dekiler kalır), kullanıcı Arapça
  konuşmuyorsa model alıntıyı kendisi çevirir ve kendi çevirisi olduğunu söyler; modelin bulduğu ilişki yorumdur.
  Adımlar M0 kitap listesi, M1 kapasite ve maliyet, M2 ortak ayrıştırıcılar (tefsir, hadis), M3 net bağlar, M4 arama
  (Arapça önek, Türkçe ek), M5 hadis ve tefsir sunucuları, M6 ölçüm, M7 yayın. Gerekçe (kullanıcı): bağlanan yapay
  zekâ metinler arası ilişkiyi metin önündeyse iyi bulur; denetimli bağlar sonra güçlendirir. MVP'den sonra sırasıyla
  Türkçe ve İngilizce desteği (tercüme programı; TR1 envanteri hazır, 2. tur ertelendi), denetçi bulununca denetimli
  bağlar (Y1.3, Y1.4; Y0.2 sürer), katkı altyapısı (Y3), sonra eklenenler (Y1.1, Y1.8, Y2.7, Y4).
- **M0 Kitap listesi, 1. tur (2026-11-06):** `docs/mvp-kitaplar.md`. Kullanıcının 12 tefsirinden 10'u OpenITI'de
  (Keşşâf, Râzî, Taberî, Kurtubî, İbn Kesîr, Beyzâvî, Celâleyn, Mâtürîdî, Ebüssuûd; Fî Zılâl'in dosyası eksik görünüyor
  ve yazarın hakkı 2036'ya kadar sürüyor); Elmalılı ve Kur'an Yolu Türkçe, OpenITI'de yok. Kullanıcının kuralı:
  Muhammed Abduh'tan kaynak alınmaz (Menâr'ın da hariç tutulması soruldu). Hadis önerileri Risale'nin künye
  sıklığından (`data/interim/hadis/kunye.md`): Müsned, Keşfü'l-Hafâ, Müstedrek, Mecmaü'z-Zevâid, Feyzü'l-Kadîr,
  Dârimî, Kenzü'l-Ummâl, İbn Hibbân, Câmiu's-Sağîr, Mu'cemü's-Sağîr (kitap anmalarının %39'u → %71). İlk kapasite
  tahmini: vektör ücreti küçük (birkaç $), belirleyici sunucu belleği (8 GB öneri).
- **M0 kararları (kullanıcı, 2026-11-06):** MVP tefsirleri 13 (Taberî, Mâtürîdî, Keşşâf, Râzî, Kurtubî, Beyzâvî
  tamamı, Nesefî, İbn Kesîr, Celâleyn, Suyûtî ed-Dürrü'l-Mensûr, Ebüssuûd, Bursevî, Âlûsî; hepsi OpenITI), hadiste
  önerilen ilk dilim (10 kitap + mevcut Kütüb-i Sitte ve Muvatta; "Mucmelussair" = el-Mu'cemü's-Sağîr). Fî Zılâl
  eklenmez, listede kalır. Elmalılı ve Kur'an Yolu için izin MVP sürerken Diyanet'ten (`docs/diyanet-izin-epostasi.md`,
  kullanıcı gönderir), izin gelince eklenir. Abduh ve Menâr kaynak alınmaz: `catalog/excluded.py` (OpenITI'den
  indirilemez, katalogda yazar olamaz). Klasik eserler sunucusu (İhyâ, Miftâh, Cürcânî) MVP'den sonra. Liste son hâli
  değil; MVP şişirilmez. eş-Şifâ sorusu cevapsız (MVP'de değil).
- **M1 Nüsha ve kapasite (2026-11-06):** `docs/mvp-kitaplar.md` "M1". 22 eserin ≈100 sürümü Range ile yoklandı
  (`data/interim/mvp/probe/`); kelime sayısı `.yml`'deki `LENGTH`: tefsir 21,8 milyon, yeni hadis 8,6 milyon. Nüshalar
  muhakkiki bilinen, başlıklı Shamela sürümleri (öneri, tabloda). Riskler: altı tefsirde âyet başlığı yok (birim
  metindeki âyetten çıkarılmalı), Kur'ân alıntısı araması pilot hızında günler sürer (indeksli yöntem). Kapasite:
  üç süreç ≈2,7 GB bellek, sunucu 3,8 GB: 8 GB'a geçilmeli; vektör ücreti büyük ihtimalle ücretsiz (200 milyon token).
- **M1 kararları (kullanıcı, 2026-11-06):** nüshalar uygun; el-Câmiu's-Sağîr MVP'den çıktı (listede kalır), MVP'nin
  hadis kitapları dokuz; sunucu CAX21'e (8 GB) büyütülür (kullanıcı panelden). Diyanet e-postası gönderiliyor
  (meallerin izni de istenir).
- **Sunucu (2026-11-06):** Helsinki'de ARM serisinde kapasite yok, rescale olmadı. Karar M7'de; öneri hadis ve
  tefsir için ayrı sunucu (risale sunucusu taşınmaz, Caddy Tailscale üzerinden yönlendirir). Rescale için kapatılınca
  sunucu birkaç dakika kapalı kaldı: sunucu kapatılacaksa önce kullanıcıya hatırlatılır.
- **M2 (bitti, 2026-11-06):** `docs/mvp-kitaplar.md` "M2". 13 tefsir (Beyzâvî tamamı kendi ayrıştırıcısıyla; öbür
  12'si `books/tefsir_openiti.py`: metin Shamela'dan, âyet sınırları altafsir.com sürümünden, harf iskeleti ve
  sıklıkla tartılmış dizilerle küresel tutarlı zincir; satır çapadan bölünür; âyetin sözü birime alınır) ve 9 hadis
  kitabı (`hadis_openiti.py`; Zehebî, Esed ve Elbânî katmanları ayrı `layers`). 43.115 âyet biriminin %0,9'u
  denetimden geçmiyor (`data/interim/tefsir/mvp-denetim.md`, çoğu yanlış alarm). İlk birimden önceki ön metin alınmadı
  (müellif mukaddimesi ile muhakkik girişi ayrılmamış; eser başına karar sonra). Yerel veritabanı 1,45 GB (+545 bin
  cümle), kimlikler kaymadı; genel profil ve araç çıktısı aynı. Sınır: noktalaması seyrek eserlerde cümleler uzun
  (Bursevî ortalama 97 kelime). Kur'ân alıntısı araması kelime başına ≈0,6 ms.
- **M3 (2026-11-06):** `docs/mvp-kitaplar.md` "M3". Tefsir: `links_tefsir --mvp` 43.115 âyet birimi ve 402.479 Kur'ân
  alıntısı bağı (13 eser, private, ≈77 dk); 94 denetim kararı bağını buluyor; yerel veritabanı 1,66 GB, genel aynı.
  Hadis: HA2 ölçümü (`hadis_kutuphane.py`, `data/interim/hadis/ha2-olcum.md`): yalnız kütüphaneyle tam bulunan 83 → 73,
  bulunamayan 150 → 164; kaybedilenlerin çoğu hadis kitabı değil, beşi eş-Şifâ ve Delâil'de. Geçiş (ve eş-Şifâ,
  Delâil'in eklenmesi) kullanıcının kararı; `matches.json` değişmedi.
- **M4 Arama (2026-11-06):** sorgu tarafında, dizin değişmedi: tırnaksız Arapça kelime önekli biçimleriyle
  (`search.arabic_forms`), sonuçsuz sorguda kelimeler bir kez kelime başı olarak (`expanded`; "Beyzavi" → "Beyzâvî'nin").
  Genel sunucuda fark yalnız `search` (deploy `DEPLOY_EXPECT="search"`, henüz gönderilmedi).
- **M5 tefsir sunucusu (yerelde, 2026-11-06):** `docs/mvp-kitaplar.md` "M5". Profil `tefsir` (Kur'ân + 13 müfessir,
  1,3 GB), `risale-mcp --profile tefsir`: ad `tefsir`, `TEFSIR_INSTRUCTIONS` (damgalı model tercümesi, ilişki yorumdur,
  Risale kendi bağdaştırıcısında), 11 araç (hadis araçları, kaynaklar, hazır komutlar yok). `find_ayah` müfessirleri
  vefat sırasıyla verir (`catalog/tefsir.DIED`). Genel sunucuda fark yalnız M4'ün `search`'ü. O gün eksik olan
  vektörler, Risale bağlarının atıfla gösterimi ve altın sorular 2026-11-07'de tamamlandı (aşağıda).
- **Gece işi kararları (kullanıcı, 2026-11-06):** hadis birimi şeması onaylandı (atıf birimi hadis `musned/14870`,
  kitap/bâb/sahâbî ağacı adres, katmanlar ayrı; uzun şerhte cümle); eş-Şifâ ve Delâil eklenir; HA2: Risale'nin
  hadisleri yalnız kütüphaneyle eşlenir (genel sunucuya sabah onayıyla); vektörler tefsir ve hadis, üst sınır 150
  milyon token, hadiste hadis başına ve yalnız metin (matn; senet ve katmanlar girmez); `claude -p` altın sorular
  için serbest; push, deploy, dışarıya ileti yok. Sıra: eş-Şifâ ve Delâil, HA2, hadis sunucusu, vektörler, altın
  sorular, Risale'nin âyet bağlarının tefsir sunucusunda adres ve türle gösterimi (metin yok), tefsir ön metinleri
  envanteri, küçük düzeltmeler, Y0.6 araştırması, site sayfası taslakları (`docs/`).
- **HA2 (yerelde, 2026-11-06):** `docs/mvp-kitaplar.md` "HA2". eş-Şifâ ve Delâil kütüphanede (sıra kimlikli birim);
  Risale'nin hadisleri yalnız kütüphaneyle eşlenir (`hadis.py` varsayılanı): tam bulunan 83 → 90, bulunamayan 150 → 140.
  Sanadset rivayet kaynağı değil; numaralar baskının. Genel sunucuya `DEPLOY_EXPECT="search find_hadith get_hadith"`
  ile, kullanıcının onayıyla.
- **M5 hadis sunucusu (yerelde, 2026-11-06):** `docs/mvp-kitaplar.md` "M5: hadis". `hadis_db.py` → `data/dist/hadis/hadis.db`
  (18 kitap, 169.137 hadis, Risale'den 2.981 bağ; Kur'ân tabloları genel profilden), `hadis_library.HadisLibrary`,
  `risale-mcp --profile hadis` (ad `hadis`, `HADIS_INSTRUCTIONS`, 8 araç). Kimlik: baskının numarası, tekrar eden
  numarada `-2`, numarasız kitapta sıra (`sifa/s00007`). `build_db --profile hadis` reddeder.
- **Gece işi, devam (2026-11-07):** tefsir sunucusunda `find_ayah` önce Risale'nin yerlerini kimlik, atıf ve türle
  verir (`risale_refs`, genel profilden; metin yok). Tefsirlerin ön metinleri envanteri `docs/tefsir-on-metinler.md`
  (10 eserde müellifin mukaddimesi; Mâtürîdî ve Kurtubî'de muhakkik ve baskı kısmı; karar kullanıcıda). Âyet
  denetimi raporu yalnız Risale profillerinden. Y0.6 dizin politikaları `docs/dizin-politikalari.md`: okuma
  sunucuları açık kipte kalabilir, katkı ayrı OAuth'lu bağdaştırıcı, talimatlar başka bağdaştırıcıyı çağırmayı
  emretmez (bilgi kipine çevrildi); Claude başvurusu artık claude.ai/directory/manage portalında.
- **Gece işi, sonuç (2026-11-07):** `docs/mvp-kitaplar.md` "Gece işi". Vektörler: hadis 169.137 rivayet (yalnız
  metin, 15,8 M token, `hadis_vectors.py`), tefsir 546.329 cümle (45,1 M + Taberî düzeltmesinden sonra 6,1 M); tefsir
  sunucusunun kopyası `embeddings export-public --profile tefsir`; iki sunucuda `semantic_search` çalışıyor. Altın
  sorular kendi sunucusunda (`golden.py`, sorunun `profile`'ı); 12 yeni soru (TF1–TF6, HD1–HD6) onay bekliyor; hüküm
  verilmedi, uydurma yok. Çalıştırmadan çıkan düzeltmeler: Kütüb-i Sitte ve Muvatta'ya kök düğüm (`get_outline`
  kitap kimliğiyle), `in_risale` tekrarsız ve Türkçe önce, cildi bilinmeyen sayfa "(cilt bilinmiyor)", OpenITI'nin
  `PageEnd` işareti (Taberî'nin 7.972 cümlesinde metinde kalmıştı; yerel, kabul edildi). Site taslakları
  `docs/site-taslaklari.md` (yayımlanmadı). Push ve deploy yok.
- **Sabah işleri (kullanıcı, 2026-11-07):** genel sunucu deploy edildi (`yayin-20261107-091207`: M4 arama, HA2
  hadisleri), push. Altın sorular (T1–T4, TF1–TF6, HD1–HD6) onaylandı (`golden_questions.md` 3. bölüm). Tefsirlerin
  ön metinleri alındı (`books/tefsir_openiti.FRONT`): müellifin mukaddimesi `<eser>/mukaddime`, muhakkikin ve baskının
  girişleri ayrı katman (Mâtürîdî, Kurtubî); bu sırada Râzî'nin, Kurtubî'nin ve Mâtürîdî'nin ön metne düşmüş besmele
  tefsiri birimine döndü, ed-Dürrü'l-Mensûr'un kayık Fâtiha birimleri 1:1 ve 2–7 oldu (`docs/mvp-kitaplar.md` "Sabah").
  Sunucular: risale ve hadis aynı makinede, tefsir ayrı makinede (kullanıcının kararı; ölçüm hadis ≈250 MB, tefsir
  ≈1,2 GB); hadis için `scripts/deploy.sh --hadis` ve `/hadis` yolu, tefsir için `scripts/tefsir-sunucu.sh` hazır;
  kullanım kaydı `server` sütunu taşır. Dizin başvurusu kullanıcıda, acelesi yok. Ön metinlerden sonra tefsir bağları
  yenilendi (43.112 âyet birimi, 403.526 Kur'ân alıntısı; 94 denetim kararının hepsi bağını buluyor), yeni cümlelerin
  vektörleri 5.943 (0,45 M token); yerel ve tefsir profilinde kimlik değişikliği kabul edildi, genel profil aynı.
- **H0 ve H1 her profilde (2026-11-07):** tefsir ve hadis sunucusunun kendi çağrı setleri (`tests/golden/tool_calls_tefsir.json`,
  `tool_calls_hadis.json`; `tool_snapshot record <ad> --profile tefsir|hadis`), hadis profilinin kimlik manifestosu
  (`hadis_db.py`; birim hadis, `--accept-id-changes`); `deploy.sh --hadis` ve `tefsir-sunucu.sh gonder` sürüm etiketi
  alır, son `hadis-yayin-*` / `tefsir-yayin-*` kaydıyla karşılaştırır (`HADIS_EXPECT`, `TEFSIR_EXPECT`). İlk kayıtta
  bulunan hata düzeldi: tefsir sunucusunda eser süzgeçsiz kelime araması boş dönüyordu (varsayılan süzgeç yalnız
  külliyat; `Library._scope` artık yalnız külliyatı olan veritabanında süzer).
- **M6 ilk ölçüm (2026-11-07):** üç bağdaştırıcı kipi `golden run --servers risale,hadis,tefsir` (risale genel
  profille; atıf iki veritabanında aranır, rapor sunucu başına çağrı, başka sunucunun kimliği, `cite`'ın sunucuları ve
  Arapça alıntının damgasını sayar) ve elle deneme klasörü `golden sandbox ~/risale-deneme --servers … --risale-profile
  genel`. 41 soru: başka sunucunun kimliğiyle çağrı 0, atıf 233/252 (17'si ölçüm artığı, 2'si model hatası). Çıkan iki
  düzeltme yapıldı (kullanıcı onayladı, yeniden ölçülmedi): üç sunucunun `cite`'ı `first` alır ve üç talimat "başka
  bağdaştırıcının kaynakları da varsa tek Kaynaklar listesi, numara sürer" der; tefsir talimatı 13 eserin kimliğini
  yazarıyla listeler (katalogdan). Araç çıktısında fark yalnız `cite` ve talimat; genel sunucuya
  `DEPLOY_EXPECT="cite instructions"` ile.
- **Yayın (2026-11-07):** genel sunucu (`yayin-20261107-224059`: `cite` `first`, tek kaynakça kuralı) ve **hadis
  sunucusu** `https://mcp.risalemcp.com/hadis` (aynı makine, servis `risale-mcp-hadis`, 127.0.0.1:8001; ilk kayıt
  `hadis-yayin-20261107-224059`, sürüm `2026-11-07`). Bellek: genel 376 MB, hadis 87 MB (ısınınca ≈250 MB), makine
  3,8 GB. Uzaktan denendi: 9 araç, kelime ve anlamsal arama, künye.
- **Tefsir makinesi (2026-11-07):** `tefsir-mcp`, Hetzner CAX21 (ARM, 8 GB, Falkenstein `fsn1`), Tailscale
  `100.98.98.62`, güvenlik duvarı yalnız `tailscale0`; `scripts/tefsir-sunucu.sh kur|gonder` (varsayılan bu adres),
  servis `risale-mcp-tefsir` 0.0.0.0:8002 (1,3 GB bellek), ilk kayıt `tefsir-yayin-20261107-230200`, sürüm
  `2026-11-07`. Ana makinenin Caddy'si `/tefsir` ve `/tefsir/<anahtar>` yollarını Tailscale üzerinden ona yönlendirir
  (`docs/Caddyfile`; ana makineden 200 döndü). Kullanım kaydı o makinede ayrı. Tailscale anahtarlarının süresi
  dolmamalı (mevcut makinede 2027-04-26): kullanıcıya iki makinede "Disable key expiry" önerildi.
- **Site (2026-11-07):** `site/hadis.html`, `site/tefsir.html` ve `en/hadith.html`, `en/tafsir.html` (taslaklardan);
  bütün sayfaların menüsünde Hadis ve Tefsir; ana sayfada ve kurulum sayfalarında bağdaştırıcılar bölümü; belgelerde
  adresler ve kaynaklar (OpenITI, nurpedia); gizlilik ve kullanım şartları üç bağdaştırıcı ve iki veri merkeziyle (7
  Kasım 2026); Sanadset kaynak listesinden çıktı (HA2); proje talimatlarına tek kaynakça ve yapay zekâ tercümesi
  bölümü. Yayında (`yayin-20261107-232006`, araç çıktısında fark yok). **Tefsir bağdaştırıcısı yayında:**
  `https://mcp.risalemcp.com/tefsir`, uzaktan denendi (11 araç, kelime ve anlamsal arama, `find_ayah`). MVP'de kalan
  yalnız dizin başvuruları (kullanıcı).
- **MVP bitti (kullanıcı, 2026-11-07).** Dizin başvuruları sonra; sıradaki iş MVP'den sonraki sıra (Türkçe ve
  İngilizce desteği, denetimli bağlar, katkı altyapısı; `docs/tefsir-pilot-degerlendirme.md` "MVP'den sonra").
- **MVP'nin kalanı (2026-11-07 denetimi, `docs/tefsir-pilot-degerlendirme.md` "Kalan"):** M5'te risale talimatının
  öbür bağdaştırıcılara gönderme cümlesi (yayınla; tek kaynakça kuralı bilgi kipinde öbür bağdaştırıcıları anıyor); M7'de genel çıkış kararı
  (müfessirler `private`'tan çıkar), hadis sunucusunu açma onayı, tefsir makinesi, site sayfaları ve gizlilik eki.
- **Hata ayıklama adresleri ve ilk inceleme (2026-11-07):** anahtar sunucu başına (`auth --server hadis`,
  `tefsir-sunucu.sh auth`). ChatGPT'yle Deccal/Hz. İsa sohbetinin kaydı yerelde yeniden çalıştırıldı (kayıtta sonuç
  yok, yalnız girdi ve boy). Bulgular: (1) tefsirde `cite` baskının dipnot işaretlerini (`(9)`, `«2»`) atlayan alıntıyı
  reddediyordu, model alıntıyı bıraktı: `citations._NOTE_MARK` ile düzeldi (`dcc0d5c`), henüz yayında değil
  (`DEPLOY_EXPECT="cite" scripts/deploy.sh --code`, `TEFSIR_EXPECT="cite" scripts/tefsir-sunucu.sh gonder`);
  (2) risale ve hadis `cite`'ı aynı cevapta ikisi de [1]'den başlamış olabilir (hadiste `first` yok), cevaplar
  görülmedi; (3) aşağıdaki sıradaki adım.
- **Sıradaki adım (kullanıcının kararı, 2026-11-07): hadis aramasında râvi ve `ibn` farkı.** Bulgu: Müslim'in Nevvâs
  hadisi (`muslim/2937`) kütüphanede olduğu hâlde modelin hiçbir aramasında çıkmadı, model Nevvâs hadisi diye
  `musned/17629`'u verdi. Sebepler: `search_hadith` yalnız metinde (matn) arar, isnadda aramaz (sahâbî ya da râvi adıyla
  bulunamıyor); `بن` ile `ابن` eşleşmez (metin `المسيح بن مريم`, model `ابن مريم` aradı); uzun ve çok konulu rivayette
  anlamsal benzerlik düşük (0,44). Öneri: `search_hadith`'e isnadda arayan `narrator` parametresi (isnad ayrı FTS
  sütunu; metin araması bugünkü gibi yalnız matn kalır), aramada `ابن`/`بن` farkının iki tarafta yok sayılması
  (normalizasyon değişirse sürüm artar), araç açıklamasına "sahâbî ya da râvi adıyla `narrator`" ve kelime araması
  sonuçsuzsa lafız farkı uyarısı. `hadis_db` yeniden kurulur (kimlikler değişmez, H1 manifestosu denetler), hadis
  çağrı setine bu örnekler eklenir (`tool_calls_hadis.json`: Nevvâs, `ابن مريم`), `HADIS_EXPECT="search_hadith"`
  ile `deploy.sh --hadis`. Ölçüt: "النواس بن سمعان" + "الدجال" `muslim/2937`'yi ilk sonuçlarda verir.
- **Râvi araması ve `ibn` (yerelde bitti, 2026-11-09):** `search_hadith(query?, narrator?)`: `narrator` senette aranır
  (`hadis_db` yeni `lib_isnad_fts`: baskı senedi ayırdıysa senet, ayırmadıysa bütün metin; senedi ayrı olan 35.721
  hadis, çoğu Kütüb-i Sitte ve Muvatta), ikisi verilirse ikisi de tutmalı. `ابن`/`وابن`/`فابن` hadis dizininde ve
  sorgusunda `بن`'e iner (`search.hadith_word`, `to_fts(canon=…)`; `لابن` gibiler "لبن"e düşmesin diye kalır; Risale'nin
  araması değişmez, genel sunucuda fark yok). Sonuçsuz metin aramasında lafız farkı notu. Ölçüt tuttu: "الدجال" +
  `narrator` Nevvâs 9 sonuç, `muslim/2937`, `abudawud/4321`, `ibnmajah/4075`, `tirmidhi/2240` aralarında; "… باب لد"
  araması 10 → 16. Hadis çağrı setine 5 çağrı; `tool_snapshot compare` artık beklenen aracın sete yeni eklenen
  çağrısını beklenen sayar ve her profilin çağrı setinden aracı bulur. Kimlik değişikliği yok. Yayın:
  `HADIS_EXPECT="search_hadith instructions" scripts/deploy.sh --code --hadis`.
- **ChatGPT cevaplarının incelemesi ve hadis `cite`'ı (2026-11-09):** râvi araması yayında
  (`hadis-yayin-20261109-094358`), `cite`'ın dipnot düzeltmesi risale ve tefsirde yayında. Dört cevap veritabanıyla
  denetlendi: Risale cevabının 7 alıntısı birebir; kaynakçalar ayrı cevaplarda olduğu için çakışma yok (önceki 2. bulgu
  kapandı). Hadis cevabında Arapça doğru ama model hareke eklemiş, Tirmizî'nin "hasen-sahih"i Buhârî'nin numarasına
  bağlanmış, kullanılmayan kaynak kaynakçada, râvinin izahı ("فأمكم بكتاب ربكم") hadisin sözü gibi sunulmuş, ve
  Risale araçları çağrılmadan "Bediüzzaman bu hadisi Kastamonu Lâhikası'nda ele alır" denmiş (yanlış: Beşinci Şuâ,
  rivayet adı verilmeden). Nevvâs hadisinin tam tercümesi damgasız. Tefsir cevabı iyi (Beyzâvî'ye hareke, Kurtubî'nin
  anmadığı Nevvâs adı). Kullanıcının kabul ettiği üç düzeltme (yerelde, yayında değil): (1) hadis `cite`'ı
  `sources: [{id, quote}]` alır ve alıntıyı rivayetin metninde denetler (hareke, `ابن`/`بن`, dipnot işareti yok
  sayılır, "…" atlanır; söz başkasının katmanındaysa onu, başka rivayetteyse oranın kimliğini söyler; eski `ids`
  biçimi de kabul edilir; risale ve tefsir `cite`'ı zaten denetliyordu); (2) hadis ve tefsir talimatı: Risale'nin ne
  dediğini yalnız Risale bağdaştırıcısında okuyup oradan atıfla söyle, okumadıysan söyleme; (3) tercüme damgası üç
  talimatta: modelin her tercümesi (cümle, rivayetin tamamı, bölüm bölüm aktarım) başında "Yapay zekâ tercümesi:";
  hadis ve tefsirde alıntıya hareke eklenmez, râvinin izahı Peygamber'in sözü değildir. Yayın:
  `DEPLOY_EXPECT="instructions" HADIS_EXPECT="cite instructions" scripts/deploy.sh --code --hadis` ve
  `TEFSIR_EXPECT="instructions" scripts/tefsir-sunucu.sh gonder`.
- **ChatGPT önbelleği ve kesik kaynakça (2026-11-09):** iki ChatGPT denemesinin kaydı (10.05–10.10, 10.27): ChatGPT
  araç tanımlarını ve talimatı bağdaştırıcı eklenince önbelleğe alıyor; hata ayıklama adresli hadis bağdaştırıcısı
  2026-11-07 23:36'dan beri `tools/list` istemedi, `cite` hep eski `ids` biçimiyle geldi (yeni talimat, `narrator` ve
  alıntı denetimi görülmedi). Kullanıcının yenilemesi o bağdaştırıcıya ulaşmadı (10:26'da genel adrese hesapsız bir
  `tools/list` geldi). Araç sonuçları önbelleğe girmez: yeni `cite` notu ve sunucu tarafındaki arama düzeltmeleri
  modele ulaştı (opening-words aramasıyla Nevvâs'ın dört rivayeti bulundu). Cevaplar denetlendi: alıntıların harfleri
  hepsi metinde (hareke model ekliyor), Tirmizî numarası düzeldi, Beşinci Şuâ'dan doğru atıf. Tefsir cevabının
  kaynakçası ilk satırın ilk kelimelerindeki `{` işaretinde kesildi (Taberî birim başı "تعالى: {وإن…"; tefsirde 55.606
  cümlenin ilk kelimelerinde `{` var). Düzeltmeler (yerelde): `library.opening` gösterilen ilk kelimelerde `{ }`
  yerine ﴿ ﴾ (U+FD3F/U+FD3E, verideki âyet işaretiyle aynı; metin değişmez, atıf denetimi ikisini de yok sayar);
  hadis `cite`'ı eski `ids` biçimiyle çağrılınca nota "alıntı denetlenmedi, bağdaştırıcı güncellendi, kullanıcıya
  yenilemesini söyle" eklenir (`LEGACY_NOTE`). Genel sunucuda fark yok. Yayın: `HADIS_EXPECT="cite"
  scripts/deploy.sh --code --hadis` ve `TEFSIR_EXPECT="cite get_passage search semantic_search find_ayah"
  scripts/tefsir-sunucu.sh gonder`.
- **10.37 sohbeti ve araç sonuçlarındaki hatırlatmalar (2026-11-09):** bağdaştırıcı yenilenince ChatGPT `tools/list`
  istedi, `narrator` ve `sources` kullandı. Hatalar: uzun tercüme yeni talimata rağmen damgasız; gösterilen alıntı
  `cite`'a sözsüz verildi; 10.27'de senet "Velîd → Müslim" diye kısaltılıp Ebû Hayseme ve ikinci tarik atlandı; yalnız
  râviyle aramada `muslim/2937` 72'de 20. sıradaydı. Talimat yetmediği için kurallar modelin her seferinde okuduğu
  sonuçlara kondu: `get_hadith` notu tercüme damgasını ve senedi `isnad`'daki gibi, her tarikiyle vermeyi söyler;
  `cite` alıntısız gönderilen kaynakları sayar ve söz gösterilecekse yeniden çağırmayı söyler; yalnız râviyle arama
  kitap sırasıyla (Kütüb-i Sitte ve Muvatta önce; `muslim/2937` 4.). Web'den resim eklemesi kullanıcıya göre sorun
  değil. Yayın: `HADIS_EXPECT="cite get_hadith search_hadith"`.
- **10.59 sohbeti (2026-11-09):** araç tarafı temiz (73 çağrı, hata yok; tek kaynakça risale [1]–[10] → hadis
  `first: 11`; 16 alıntının hepsi birebir, hareke yok, damgalar tam). Hatalar: web'den (islamweb, et-Temhîd) gelen söz
  "veritabanı taraması"nın bulgusu gibi sunuldu, Arapçası denetimsiz ve tercümesi damgasız; kullanılmayan Risale
  kaynağı kaynakçada; Müsned 11130'daki "ehl-i beytimden bir adam" Mehdî diye verildi. Düzeltmeler: risale
  `CITE_NOTE` "yalnız cevabın kullandığı kaynakları listele"; hadis ve tefsir talimatı: web'den gelen her şey bu
  kitapların dışındadır, öyle söylenir, Kaynaklar'dan ayrı verilir, tercümesi damgalanır, kütüphanenin bulgusu gibi
  sunulmaz.

#### Kimlikli işler (2026-11-09'dan sonra)

**S28'in PLANLAR'daki maddesi** (kapanınca buraya taşındı, 2026-12-13):

- B12 **Anlamsal dizini sıkıştırmak** (2026-12-14; kullanıcı ayrıca makineleri yavaşlatan ve büyüten başka sebepleri de
  düzeltmeyi istedi). Ölçüm: süreç içi sunucu (`create_server` + `warm`), yerel bilgisayar, RSS MB.
  | Profil | Önce | Sonra | Dizinin kurulumu |
  |---|---:|---:|---|
  | tefsir | 1763 | 672 | 8,4 → 4,9 sn |
  | klasik | 822 | 336 | 4,0 → 2,1 sn |
  | genel (lügatla) | 376 | 247 | 1,4 → 1,0 sn |
  Bulgular: tefsirin dizini Kasım'daki ölçümden (≈1,1 GB) büyümüştü (830 bin parça, vektörler 405 MB). En büyük yük
  kurulurken `embeddings.units`'in bütün metni `sqlite3.Row` olarak okumasıydı (+1 GB tepe, serbest kalınca ≈250 MB
  dağınık bellek); kalıcı olarak cümle demetleri (≈180 MB) ve anahtar listesi ile sözlüğü (≈110 MB).
  (1) `semantic.SemanticIndex`: cümle başına numpy dizileri (`seq`, vektörün satırı, eser numarası); cümle ve bölüm
  kimlikleri yalnız gösterilecek isabetler için kurulduğu bağlantıdan okunur; anahtarlar `embeddings.sentence_keys` ile
  parça parça (bellekte en çok bir belge), anahtar → satır numpy ile (`VectorStore(lookup=False)`, hadis deposu da).
  (2) Lügat (`lugat._frozen`): 78 bin yazılışın beşer kümesinin çoğu boştu, her boş `frozenset` ayrı nesneydi; dizin
  122 → 68 MB. (3) Puanlama (`VectorStore.scores`): int8 vektörler 16 binlik yerine 256 satırlık bloklarla float32'ye
  çevrilir, kopya işlemcinin önbelleğinde kalır; sorgu başı tefsir 0,65 → 0,10 sn, klasik 0,28 → 0,06, genel 0,12 →
  0,03 (masaüstünde; sunucunun ARM işlemcisinde kazanç orantılı beklenir, ölçülmedi). Puan 64–512 bloklar arasında
  bit bit aynı, eski blokla son hanelerde (≈1e-5) ayrılır.
  Sonuç değişmedi: `tool_snapshot` (`b12-once-*` → `b12-sonra-*`, `b12-hiz-*`) dört profilde 0 fark; `search_eval run
  words server sections` eski ve yeni dizinle aynı; eski dizinle yan yana 1260 arama (dört profil, süzgeçli, sayfalı,
  mecmuanın `extra`'sıyla) ve anahtarlar (kisisel 1,31 milyon) aynı; puanlamada üç profilde 70 sorguda ilk 10, ilk
  300, 3 haneli benzerlik ve bölümler aynı. Testler 1181 geçti. Yeni test `test_sentence_keys_match_units`.
  Bakılıp dokunulmayanlar: atıf denetçisinin bölüm dizini (tefsirde ≈70 MB, kullanılan yapı); hadisin künye dizini
  yerelde 100 MB ama sunucuda ince dosyadan 23 MB; vektörleri `mmap` ile açmak (yalnız aynı makinedeki süreçler aynı
  profili açarsa kazandırır: genel için risale-mcp ve sohbet, 66 MB).
  **Yayında (2026-12-14, `f4a449f`, kullanıcının kararıyla S13.20'nin yayınından sonra):** `risale-kod hadis-kod
  tefsir-kod klasik-kod`, dördü tamam; araç çıktısı karşılaştırması dördünde 0 fark (98, 40, 30, 44 çağrı). Sunucuda
  ölçüm (RSS): risale-mcp 250 MB (Kasım'da 378), sohbet 130, hadis 88; tefsir 674 MB, klasik 343 (tefsir makinesinin
  kullanımı 1,4 GB). Canlı eklentilerle anlamsal arama denendi (tefsir; Risale'de mecmua süzgeciyle).
- S28 **Sitelerin baştan yenilenmesi: görsel kimlik ve tasarım** (kullanıcının kararları, 2026-12-11 ve 12). Kullanıcı ve
  Claude yürütür (2026-12-12: tasarımcı arkadaş yoğun, büyük ihtimalle katılamayacak). Kapsam bütün siteler:
  ayinedar.org, chat., read., lab., connect. Logo yeni yönlerden sıfırdan çizilir (bugünkü kemerli ayna ve kitap
  simgesi, renkler ve dört tema bağlayıcı değil). Brief: Claude Docs
  "Ayinedar – Logo ve Görsel Kimlik Brief'i". Brief'teki "bir dellal gibi kaynakları tanıtıyor" kalır (kullanıcının
  kararı: Risale-i Nur'un ve Peygamber Efendimiz'in (asm) dellâllığı ayrı, bu da bir nevi dellâllık); "Kur'ân'ın
  âyinedârı" denmez kuralı yerinde.
  - S28.1 **Brief'i netleştirmek** (bitti, 2026-12-12; kararlar brief'te ve `KAYIT.md` › S28.1).
  - S28.2 **Logo, simge, palet, yazı tipleri** (bitti, 2026-12-12; seçilenler `secilen/`): Claude SVG'yi elle çizer (resim üreten model yok), kullanıcı seçer.
    Tuval `claude.ai/artifact/MgCyXb3jcwEfNsCRBPcsRT`, çizimler ve betikler `data/interim/ayinedar-logo/s28-16px/`.
    **Simge seçildi** (2026-12-12, on turdan sonra): "kalem güneşi ve nokta", yedi kitap, kapaklarda ortalı iki satır
    yazı, ortada paletten bağımsız gümüş ayna (`tur10/`, `yedi`; ayrıntı `KAYIT.md` › S28.2). **Palet seçildi:** dört
    turdan sonra "Kum ve zeytin" (`palet4/`). **Yazı tipleri seçildi:** ad Fraunces, cevap metni Literata, arayüz ve
    site Inter, Arapça Scheherazade New (`yazi/`, `site/`). **Yatay logo seçildi:** Fraunces küçük metin boyu çizimi
    (`yatay/`, `secilen`).
  - S28.3 Ortak tasarım sistemi: bugün `site/style.css`, `ayinedar.css`, `sohbet.css` ve `oku-app.html`'nin satır içi
    stili ayrı; renk ve yazı tipi değişkenleri tek yerde. **İlk sürüm (2026-12-12):** `src/risale_mcp/tasarim.py` tek
    kaynak, `tasarim/` (ayinedar.css, küçültülmüş yazı tipleri, saydam logo SVG'leri, ornek.html), `tests/test_tasarim.py`.
    Saydam logo yapıldı (kullanıcı "önemli" dedi; S28.5'in favicon ve paylaşım resimleri bu SVG'lerden). **Bitti**
    (2026-12-12, kullanıcı inceleme sayfasını onayladı).
  - S28.4 Sitelere uygulama (**bitti**, 2026-12-12, kullanıcı onayladı): çatı, sohbet, connect., read., lab. **Yalnız logo, renkler (açık ve koyu) ve yazı
    tipleri** (kullanıcının kararı, 2026-12-12): düzen ve tasarım değişikliği S28.7'de. Sohbetin sepya ve zümrüt
    temaları sonra (kullanıcı: "temaları sonra yaparız, şu anda temellere odaklanalım"), S28.4'te oldukları gibi kalır.
    **Çatı ve connect. yapıldı** (yerelde, yayımlanmadı): `style.css` renkleri `--ay-*`'a bağlı, gövde Inter, örnek
    cevaplar Literata, Arapça ortak yazı tipiyle, menü ve ana sayfada yeni simge; `site-uret.py` `tasarim/`'ı iki
    sitenin `/tasarim/`'ine kopyalar. connect.'in simgesi ve iki sitenin sekme simgeleri S28.5'e kaldı (connect.'inki
    bağlayıcı simgesi). **Sohbet yapıldı** (yerelde): `sohbet.css` açık ve koyu `--ay-*`'a bağlı, sepya ve zümrüt
    kendi renkleriyle (ortak stil sepyayı açık, zümrüdü koyu sayar), giriş, tanıtım ve belge sayfaları da; Arapça ve
    Kur'ân metni eski boyunda (%125); yeni konuşmanın ayna figürlerinin (S13.23.4) yerinde simge. **Okuma platformu
    ve masa yapıldı** (yerelde): `oku-app.html`, `oku-usul.html`, masa şablonu ve D5 sayfalarının stili temel
    renklerde `--ay-*`, yazı tipleri ortak (`oku-veri.py` `tasarim/`'ı platforma kopyalar, masa `oku/tasarim/`'den
    alır); işlev renkleri (yapay zekâ mor, kaynak mavi, vurgu sarı) S28.7'ye kaldı. Girişin (`site_auth.py`) renkleri
    paletten, yazı tipi sistemin (giriş sayfası girişin arkasındaki dosyaları yükleyemez). **Yayında** (2026-12-12:
    `site`, `risale-kod`, `taslak`; platform, masa, giriş ve deneyler elle kurulup gönderildi).
  - S28.5 Simgeler ve paylaşım resimleri: favicon, PWA simgeleri; eklenti ve dizin simgeleri dizin başvuruları
    sonuçlanınca ("Sonra" › "Eklentilerin tam taşınması"). **Yapıldı** (2026-12-12, kullanıcının seçimleri: sekmede
    zeminsiz simge, ICO ve uygulama simgeleri kum zeminli, paylaşım kartı koyu zeytin, tarayıcı çubuğu sayfanın zemini;
    `4363bf7`, ayrıntı `KAYIT.md`). Çatıda ve sohbette, read. ve lab. simgeyi çatıdan alır. connect.'e dokunulmadı.
    **Yayında** (2026-12-12, `0c0430f`; sohbetin genel sayfası baş satırlarını iki kez yazıyordu, düzeldi).
  - S28.6 Instagram profil resmi (kullanıcının kararı, 2026-12-12: logo yeter, şablonlar "Sonra"ya). **Yapıldı**:
    `packaging/sosyal/profil-1080.png`, kum zeminli kare, çizim daire kırpmasının içinde (`tasarim.icons()`
    `profil-kum.svg`, `scripts/ikon-ayinedar.sh`). Kalan: kullanıcı hesaba yükler.
  - S28.7 Sitelerin tasarımında değişiklikler (kullanıcının isteği, 2026-12-12): logo, tema ve yazı tipleri
    uygulandıktan sonra (S28.4'ün ardından); sohbetin ek temaları (sepya, zümrüt) da burada konuşulur. Yeni
    konuşmanın karşılama figürü de burada (S28.4'te ayna figürlerinin yerine simge kondu, kullanıcı: "şimdilik uygun").
    Kullanıcının istekleri (2026-12-13): daha profesyonel görünüm. Baş bölümde ad ve logo yerine tanıtım ve ürünün
    kendisi, ölçülü hareket, daha kısa sayfa, paletin renkleri daha çok. Önerilenlerin hepsi kabul: menü tek satır
    ve telefonda açılır, geniş ızgara, tutarlı kartlar, ürün görüntüsü, sütunlu alt bilgi, tekrarsız ve savunmasız
    dil, örnek cevap sabit çerçevede "Cevabın tamamı" ile (kısaltılmadan). Sıra: önce çatının ana sayfası için
    taslaklar, seçilince alt sayfalar ve connect., en son sohbetin temaları ve işlev renkleri. İlk taslaklar (A kum
    ve zeytin, B koyu zeytin ve altın, C kütüphane renkleri): `claude.ai/artifact/1VqYnPeCbxvTbEcXukw1b4`.
    Kullanıcı önce paleti sordu (2026-12-13): az renk kalır, canlılık koyu ve açık alanlardan, ikinci ana renk yok,
    tek vurgu kil (altın uyarı rengiyle çakışır), hata kırmızısı kilden ayrılır, projeler aynı paletle. Kil panosu
    (açık kil `#a84c29`, koyu `#e48e66`, zemini `#f8ece4`/`#3a2a1e`, yeni hata `#9b1c31`/`#f08a9a`):
    `claude.ai/artifact/WHYGnvk9ZFNJFgNBYT1JpR`. Kullanıcı kili sevmedi (2026-12-13): palet bugünkü gibi kalır, yeni
    renk yok. Kütüphanelere renk verme işi tasarım adımından sonra. Aynı panoya bugünkü paletle üç yeni yön kondu
    (D yayın: ortalı başlık, kartsız, çizgili ve numaralı bölümler; E gece: koyu zeytin sayfa, kâğıt pencere, tek kum
    bandı; F simge ve tur: canlanan logo, sekmeli ürün turu; A karşılaştırma için kaldı, B ve C kalktı). Kullanıcının
    istekleriyle G (A'nın düzeni) ve H (D'nin düzeni): F'nin canlanan logosu Nasıl çalışır'da solda, sonra yavaşça
    döner, sağda kısa metin; baş bölümde E'nin hafif yeşil parıltısı; Nasıl çalışır ve Neye güvenebilirsiniz bandı
    koyu temada koyu yeşil, açık temada açık yeşil. Kullanıcı G'yi seçti (2026-12-13, ufak değişiklikler sonra
    konuşulacak). Alt sayfa taslakları G'nin çerçevesiyle, her sayfa türünden bir örnek, içerik bugünkü sayfalardan
    olduğu gibi: `claude.ai/artifact/Y9xNqWMc8nxuzdumC4hd98`; connect.'in menüdeki adı ("Âyinedâr · Eklentiler")
    öneri. Kullanıcı düzeni onayladı, connect.'in adı "Âyinedâr · Eklentiler" (2026-12-13). **Uygulandı ve yayında**
    (2026-12-13, üç adım, her birinde kullanıcı önizlemeyi onayladı; ayrıntı `KAYIT.md` › S28.7): iki sitenin çerçevesi
    ve alt sayfaları, ayinedar.org ana sayfası (G), connect. ana sayfası. Kalanlar: kütüphanelere renk, sohbetin
    temaları (sepya, zümrüt) ve işlev renkleri, karşılama figürü (G'nin küçük değişiklikleri S28.8'e ayrıldı).
    connect.'in sekme başlıkları, `og:site_name` ve paylaşım kartı da "Âyinedâr · Eklentiler" oldu (kullanıcının
    kararı, 2026-12-13; İngilizcede "Âyinedâr · Connectors"; ayrıntı `KAYIT.md` › S28.7).
  - S28.8 **G'nin küçük değişiklikleri ve sohbetin yeni görünümü** (kullanıcının kararları, 2026-12-13: "biraz
    uzayabilir, S28.8 olarak ele alalım"). Ana sayfanın on maddesi yapıldı (dalda `53aab76`; saydam sekme simgesi,
    kaydırdıkça ilerleyen örnek sohbet, aynanın çevresinde dönen kitaplar, başlıklarda Literata'nın "j"si, anlamlı
    çizimli üç renkli proje kartları, kısa güvence maddeleri), sohbetle birlikte yayımlanacak. Sohbet: amaç daha
    profesyonel görünüm. Onaylanan yön: tek parça soru kutusu (seçenekler içinde), üst bant kalkar (hesap önerisi sol
    panelin altında; hesapsız hak dolunca cevabın altındaki iletinin yanında "Hesap oluşturun"), Kaynaklar paneli cevap
    gelince açılır, tanıtım turu ilk cevaptan sonra, sabit tek başlık ve kategorisiz dört örnek, kaynaklar kart,
    telefonda tek satır üst çubuk. Temalar (sepya, zümrüt) ve işlev renkleri de bu adımda. Örnek alınan ürün yok.
    Taslak panosu: `claude.ai/artifact/7eHFvz2saftR6s9ocpC6h7`; kullanıcı "gayet başarılı" dedi, temalar kaldı,
    işlev renklerinde A (paletin içinde, yeni renk yok). Sohbet uygulandı (dalda `ae842be`; ayrıntı `KAYIT.md` ›
    S28.8). **Yayında** (2026-12-13, `bfa275a`; kullanıcı "uygun, mastera al ve yayınla"). Diğer sayfaların küçük
    değişikliklerini kullanıcı sonra söyleyecek.
  - S28.9 **Eklentiler sitesi** (kullanıcının dokuz maddesi, 2026-12-13): Claude'da ve ChatGPT'de dört eklenti de
    dizinde (Claude eklentisi, plugin, henüz değil; S4.7), kurulum sayfaları, eklenti sayfaları ve belgeler dizinden
    ekleme yoluyla, elle ekleme adımları kalktı. Girişin yeni metni (kullanıcı onayladı), tek "Yapay zekânıza ekleyin"
    düğmesi, "Gemini yakında" kalktı, menülerde çatı ile eklentiler arası bağlantı, ayinedar.org girişinde ikincil
    bağlantı, sekme simgesi saydam. Yeni örnek dört eklentiyle (claude -p, Opus 5.5, canlı eklentiler ve proje
    talimatı; kullanıcının önerisi), karşılaştırma Risale-i Nur sayfasına taşındı. **Yayında** (2026-12-13, `8fc447d`;
    kullanıcı "mastera al ve yayınla"). Ayrıntı `KAYIT.md` › S28.9.
  - S28.10 **Kapanış** (kullanıcının kararları, 2026-12-13): kütüphanelere renk verilmez, öbür sayfaların küçük
    değişiklikleri bitti (diğer sitelerde değişecek bir şey yok), read. ve lab.'a arayüz değişikliği yapılmaz. Son iş
    dört eklentinin Claude'un ve ChatGPT'nin listesinde olduğunu duyuran kısa Yenilikler yazısı (**yayında**, 2026-12-13,
    `39a2b91`; kullanıcı "bu yazı uygun, yayınla"). Okunmayı
    bekleyen dört eski taslak (`arapca-metnin-turkcesi`, `eski-kelimelerin-anlami`, `konunun-gectigi-yerler`,
    `siyer-ve-fikih`) yayımlanmayacak (kullanıcının kararı), silindi. Gerekirse git geçmişinden geri alınır. S28'den
    geriye yalnız başka işlere bağlı olanlar kalır: "Eklentilerin tam taşınması" (S4.7'yi bekler), Instagram profil
    resminin hesaba yüklenmesi (kullanıcıda), Instagram şablonları ("Sonra").
  - S28.11 **Sohbette rehberin düğmesi ve eski Safari** (kullanıcının iki maddesi, 2026-12-14): rehberi öneren kart
    ilk cevabın altında çıkıyordu, oysa rehber ilk sorudan önce görünmeli: kart kalktı, üst şeritte Kaynaklar'ın
    yanında "Nasıl kullanılır?" düğmesi (telefonda "?"), rehber görülene kadar. Bir okuyucunun Mac'inde cevap gelince
    arayüz kayıyor, Ayarlar sayfanın altında açık görünüyordu: Safari 15.4'ten eskisi `<dialog>` ve `dvh` bilmiyor,
    16.2'den eskisi `color-mix`. **Yayında** (2026-12-14, `a56b529`; kullanıcı "mastera al ve yayınla"). Ayrıntı
    `KAYIT.md` › S28.11.

**S28.10: S28'in kapanışı** (2026-12-13; yazı yayında `39a2b91`, `yayin.sh site`, canlı sayfalar depodakiyle aynı). Kullanıcının kararları: kütüphanelere renk verilmez, öbür sayfaların
küçük değişiklikleri bitti, read. ve lab.'a arayüz değişikliği yapılmaz. Dört eklentinin iki dizinde de listede
olduğunu duyuran Yenilikler yazısı taslakta (`docs/yenilikler/2026-12-13-claude-ve-chatgpt-listesi.md`, örnek soru
S28.9'un örneğiyle aynı, eklentilerle denenmiş). Okunmayı bekleyen dört eski taslak (A4'ün lügat yazısı
`eski-kelimelerin-anlami`, `arapca-metnin-turkcesi`, `konunun-gectigi-yerler`, `siyer-ve-fikih`) kullanıcının kararıyla
yayımlanmayacak, silindi (geri almak için bu adımın commit'inden önceki sürüm).

**S28.11: sohbette rehberin düğmesi ve eski Safari** (2026-12-14; yayında `a56b529`, `yayin.sh sohbet`, canlı
`sohbet.js`, `sohbet.css` ve sayfa yeni hâliyle).
- **Rehber** (kullanıcının isteği: "asıl soru sormadan önce rehber gözükmeli, üst panelde Kaynaklar'ın yanında"):
  S28.8'in ilk cevabın altındaki kartı kalktı. Üst şeritte "Nasıl kullanılır?" düğmesi (480 pikselden dar ekranda
  "?"), açılıştan itibaren durur, dokununca rehber başlar. Rehberin sonuna varılınca ya da geçilince görüldüğü
  kaydedilir (hesapta ya da hesapsızsa tarayıcıda, eskisi gibi) ve düğme kalkar, sonra Ayarlar › Belgeler'den açılır.
  Paylaşılan konuşma sayfasında görünmez, cevap yazılırken kapalıdır.
- **Mac'te bozulan arayüz** (okuyucunun ekran görüntüsü: Ayarlar penceresi tam genişlikte, perdesiz, sayfanın altında
  açık, soru kutusu ekranın ortasında): Safari 15.4'ten eski sürüm `<dialog>`'u tanımıyor (pencere sayfanın akışında
  hep görünür, `width` satır içi öğeye uygulanmaz) ve `100dvh`'yi bilmiyor (çerçeve içerik kadar kısalıyor). Cevap
  gelince `scrollIntoView` gövdeyi kaydırınca alttaki pencere ortaya çıkıyordu. Düzeltme: `100vh` yedeği,
  `dialog:not([open])` gizli, `<dialog>` yoksa `sohbet.js` `dialogFallback` (showModal, close, open, perde, Esc).
  `color-mix` (Safari 16.2'den önce yok) için `@supports not` ile düz renkler (panel ve alıntı zemini boş kalıyordu).
  Betiği düşürecek söz dizimi yok (geriye bakış regex'i vb. aranıp bulunmadı).
- **Deneme:** başsız Chromium'da (Playwright) hesapsız açılış, `HTMLDialogElement` silinmiş hâli de: düğme görünür,
  rehber 1/6'dan başlar, geçince düğme kalkar ve yeniden açılışta gelmez, Ayarlar ortada açılıp Esc ile kapanır,
  sayfa hatası yok. Gerçek eski Safari'de denenmedi. `test_sohbet.py`, `test_sohbet_hesap.py`, `test_tasarim.py`: 84
  geçti, 2 veritabanı isteyen test worktree'de veri olmadığı için düştü.

**S28.9: eklentiler sitesi** (2026-12-13; kullanıcının dokuz maddesi; yayında `8fc447d`, `yayin.sh site`, canlı dosyalar
depodakiyle aynı).
- **Dizin kurulumu:** dört eklenti Claude'da ("Risale-i Nur Library", "Risale MCP Hadis", "Risale MCP Tefsir", "Risale
  MCP Klasik Eserler"; sol panel › Eklentiler › ara › Bağlan) ve ChatGPT'de (dört eklentinin sayfasına doğrudan
  bağlantı) listede. `claude.html`, `chatgpt.html`, dört eklenti sayfası, `belgeler.html` ve İngilizceleri buna göre;
  "Özel bağdaştırıcı" ve "Özel MCP sunucusu" adımları, onların ekran görüntüleri ve ön doldurulmuş Claude düğmesi
  kalktı. Adresler yalnız Claude Code ve başka uygulamalar için (belgeler, eklenti sayfaları). ChatGPT bağlantılarının
  eşlemesi önce uygulama kimliğinin zaman damgasından tahmin edildi, Tefsir ile Klasik ters çıktı (kullanıcı düzeltti).
  İngilizce sayfada Claude'un menü adı tahmin ("the connectors page (*Eklentiler* in the Turkish interface)").
- **Ana sayfa:** girişin yeni metni (kullanıcı onayladı) ve açıklaması, tek "Yapay zekânıza ekleyin" düğmesi
  (#ekle'ye iner, orada Claude ve ChatGPT için üçer adımlık iki kart), "Gemini yakında" kalktı, adres kartı kalktı.
  İki örnekten "birlikte" kaldı, "Aynı soru, iki cevap" Risale-i Nur eklentisinin sayfasına taşındı.
- **Yeni örnek** (kullanıcı "subagent açamıyor musun" dedi): `claude -p`, Claude Opus 5.5, canlı dört eklenti (HTTP),
  `site/talimat.md` sistem istemine ekli, yerleşik araçlar kapalı, `d1-prova.claude_p` ile (31 adım, ≈2 dk). Soru:
  "Bir saat tefekkür" sözü hadis kitaplarında, Risale'de, Âl-i İmrân 191'in tefsirlerinde ve İhyâ'da. 16 kaynak, 19
  alıntı: dört `cite` 0 sorun, cevaptaki her blok `cite`'a giden sözle aynı (iki Risale alıntısında yalnız ’ ve “ ”
  düz yazılmış, dipnotta söylendi), özetler kaynakla denetlendi. Cevap değiştirilmedi. Döküm
  `data/interim/s28-9-ornek/`.
- **Menüler:** ayinedar.org menüsüne "Eklentiler", eklentiler menüsünün başına "Âyinedâr"; ayinedar.org girişinde
  düğmelerin altında ikincil bağlantı ("kendi yapay zekânıza ekleyin", üçüncü düğme yerine).
- **Sekme simgesi:** connect sayfalarında ICO `sizes="32x32"` ve saydam `tasarim/simge/sekme.svg`, 256 piksellik PNG
  bağlantısı kalktı (`site-uret.py` `connect_head`). `favicon.ico` ve `icon.png` dosyaları değişmedi (Claude özel
  eklentinin simgesini Google s2'den risalemcp.com ile alır); Google zamanla SVG'yi seçerse oradaki simge de değişir.
  `d1-okur.py` şablonu çatı simgelerine geçti. MCP sunucularının kök sayfası (`server.py` `_landing`) değişmedi:
  simge servisleri içindir, eklentinin kendi simgesini taşır.

**S28.8: ana sayfanın düzeltmeleri ve sohbetin yeni görünümü** (2026-12-13; yayında `bfa275a`, kullanıcı yerel
kopyaya bakıp "uygun, mastera al ve yayınla" dedi). Gönderim: `yayin.sh site`, sonra `risale-kod` (`sohbet` hedefi
`tasarim.py` değiştiği için durdu; araç çıktısı kaydı 97 çağrı, fark yok). Canlı `sohbet.js` ve ana sayfa dosyaları
depodakiyle aynı. Testlerde `test_unmarked_quran_phrase_goes_to_the_verse` ve
`test_b16_unmarked_arabic_hadith_wording_is_not_tied_to_a_translators_arabic` ortak veritabanıyla düşüyor (`sohbet.py`
bu işte değişmedi; ayrıca bakılacak).
- **Ana sayfa** (`53aab76`, kullanıcının on maddesi): sekmede saydam simge (Chromium `sizes="any"` ICO'yu seçiyordu,
  `32x32` ile SVG gelir), örnek sohbetin üstündeki kütüphane etiketleri ve altındaki not kalktı, örnek sohbetler
  kendiliğinden yazılmaz, okuyucu kaydırdıkça açılır (`animation-timeline: view()`), "Ücretsiz ve reklamsız" satırı
  kalktı, "Nasıl çalışır"ın üçüncü maddesi "Metinden cevap verir", logoda ayna durur ve kitaplar onun çevresinde
  perspektifi bozmadan döner (her kare kitabın çizimi `site-uret.py`'nin `book_path`'iyle aynı formülle yeniden
  hesaplanır, 0. karede dosyayla bayt bayt aynı), Fraunces'in kuyruklu "j"si yerine başlıklarda Literata'nın "j"si,
  proje kartlarında anlamlı çizimler (sohbet, iki asistana giden dört eklenti, okuyucu notlu taslak) ve üç ayrı renk,
  güvence maddeleri kısaldı. connect.'in adı "Âyinedâr · Eklentiler" (`d356a4c`).
- **Sohbet** (`ae842be`; taslak panosu `claude.ai/artifact/7eHFvz2saftR6s9ocpC6h7`, kullanıcı "gayet başarılı" dedi):
  amaç daha profesyonel görünüm, örnek alınan ürün yok. Hesap durumu sayfada üç kez söyleniyordu (üst şerit, geçmiş
  listesi, sol alt): üst şerit kalktı, hesapsız okuyucuya öneri sol panelin altında tek kart, sol alt "Ayarlar".
  Hesapsız hak dolunca sunucunun iletisi cevabın yerinde, "Hesap oluşturun" ve "Giriş" ile (kullanıcının kararı;
  hak sayısı yine söylenmez). Soru kutusu tek parça: mod, Özlü/Ayrıntılı, kütüphaneler ve yuvarlak gönder düğmesi
  kutunun içinde; telefonda seçenekler tek düğmenin ardında ("Otomatik · Özlü"). Geniş ekranda yeni konuşmada kutu başlığın altında,
  ortada (taslaktaki gibi; kullanıcı yerel kopyada fark etti), konuşma başlayınca alta iner (`placeComposer`). Kaynaklar paneli ve düğmesi
  konuşmada kaynak olunca görünür (yeni konuşmada boş panel durmaz, okuyucunun tercihi değişmez). Karşılama başlığı
  sabit "Kaynaklara ne sormak istersiniz?" (S13.23.4'ün değişen sözlerinin yerine), altında sayfanın kütüphaneleri,
  dört örnek ve türü yazılmıyor. Kaynaklar panelinde her kaynak bir kart (rakam rozeti, ilk kelimeler, sönük künye).
  Arapça alıntı bloğu `dir="rtl"`, çizgisi sağda. Rehber önerisi açılışta değil, ilk cevabın altında (açılışta
  başlığı ve paneli örtüyordu); rehber bitince okuyucu kendi konuşmasına döner (geçici konuşma kaybolmaz). Temalar
  yerinde (sepya, zümrüt), seçicide renk örnekleri. İşlev renklerinde A (paletin içinde: kaynak zeytin, yapay zekâ
  sönük, vurgu açık zeytin; okuma platformunun mor/mavi/sarısı sohbete girmedi). Sekme simgesi `32x32`. Öneri metni
  "altı adımda" (rehber altı adım). Başsız Brave'de dört tema ve telefon denendi, hata ve yana taşma yok.
  `scripts/sohbet-arayuz-dene.py`'nin hesapsız okuyucu bölümü yeni düzene göre güncellendi.

**S28.7: sitelerin yeni tasarımı yayında** (2026-12-13; kullanıcı her adımın önizlemesine "uygun" dedi, sonra
"mastera al ve yayınla"). Dal `worktree-s28-7-site`, üç adım:
- **Çerçeve ve alt sayfalar** (`700b2b0`): `site-uret.py`'nin `arrange()`'i her sayfayı tek iskelete getirir: üst bölüm
  (logo, menü, dil, tema, telefonda menü düğmesi), `<main>`'de sayfa başı bandı (hafif yeşil parıltı), uzun sayfada
  "Bu sayfada" yan sütunu (okunan bölüm işaretli), içerik, sütunlu alt bilgi. Eski biçimi (d1-okur'un sayfası dahil)
  ilk geçişte çevirir, ikinci geçişte değiştirmez (test). connect.'in markası "Âyinedâr · Eklentiler". Çalışmalarda
  içindekiler yan sütunda. Yeşil bant ve parıltı palete girdi (`--ay-band`, `--ay-band-glow`, `--ay-band-muted`,
  `--ay-glow`; bant üzerindeki çiftler en az 5,8:1). Bütün sayfaların metni commit'tekiyle kelime kelime karşılaştırıldı.
  Bulunan hata: ızgara çizgilerine `-bas`/`-son` adı verilince `grid-column: ic` örtük sütun açıp sayfayı yana
  taşırıyordu (CSS `ic-start`/`ic-end` bekler).
- **ayinedar.org ana sayfası, G** (`c096c7c`): baş bölümde canlanan sohbet penceresi (soru yazılır, konuşmanın 12 okuma
  adımı ve cevap sırayla gelir, okuyucu kaydırınca izlemeyi bırakır), sayılar, "Nasıl çalışır" bandında canlanan logo
  (`live_logo()` `tasarim/simge`'den üretir; ekrana girince açılır, sonra 80 saniyede bir döner), Risale-i Nur bölümünde
  katlanmış ikinci cevap ("Cevabın tamamı"), projeler, ayna cümlesi ve güvence bandı, son yenilik kartları, teşekkür.
  İki örnek cevap bayt bayt aynı. Taslaktan farklar: başlığın altında "ücretsiz bir yapay zekâdır" kaldı, kısa
  "Nasıl çalışır"ın dışarıda bıraktığı "hadislere hüküm vermez" güvence listesine taşındı, okuma adımlarının hepsi
  görünür. İngilizce sayfa aynı düzende, Türkçe pencereyle ("From the chat, in Turkish"). 404 sayfa başında.
- **connect. ana sayfası** (`c9e01ae`): onaylanan alt sayfa taslağı (`main.connect`): başlık ortada, dört eklenti tam
  genişlikte yeşil bantta. Son yenilik çipi ve kartları iki ana sayfada aynı.
Önizlemeler: `claude.ai/artifact/UGt9VGXLvTz2bARnR8vB9u`, `…/H6RtEHdm7j8G6ywBUK4kMz`, `…/AGS7KznHeBmJdFcZTv8QQ8`.
`ASSET_VERSION` 19. Sohbetin `sohbet_assets/tasarim/ayinedar.css`'i yeni değişkenleri taşır, sohbetin bir sonraki
gönderimiyle gider (sohbet onları kullanmıyor).
- **connect.'in adı** (kullanıcının kararı, aynı gün): sekme başlıkları, `og:site_name` ve paylaşım kartı "Risale-i
  Nur MCP" yerine "Âyinedâr · Eklentiler" (İngilizcede "Âyinedâr · Connectors", menüdeki etiketle aynı). Başlığı
  `site-uret.py`'nin `connect_title()`'ı çevirir. Kart çatınınkiyle aynı tasarımda (`scripts/paylasim-connect.html`,
  `paylasim-ayinedar.py connect`), adresi içeriğinin özetiyle sürümlü. Eski cairosvg kartı (`--resim`) kalktı.
  Belgeler, gizlilik ve şartlar metnindeki "Risale-i Nur MCP eklentisi" (eklentinin adı) değişmedi.

**S28.4–S28.6 yayında** (2026-12-12; kullanıcı: "mastera al ve yayınla"). Dal `worktree-s25-kapanis` master'a
ileri sarıldı (`e4f3a42`). `yayin.sh site`, sonra `sohbet` durdu: sohbet dışında çalışan kod değişmişti
(`local_only.py`, `site_auth.py`, `tasarim.py`), `risale-kod` ile gitti, araç çıktısında 97 çağrıda fark yok.
`yayin.sh taslak` (bu akışla ilk gönderim). Platform `oku-veri.py --gonder`, masa şablonu (`d1-masa.py`, yalnız
`ayet.html`), giriş (`masa-giris.py --gonder`) ve deneyler defteri `taslak-gonder.sh` ile. Canlıda simgeler ve kart
depodakilerle bayt bayt aynı. Yayından sonra görüldü: sohbetin genel sayfası manifest, `theme-color` ve simge
satırlarını hem şablondan hem `head_links`'ten iki kez yazıyordu (öncesi de öyleydi, S28.5'te iki ayrı sürümlü
adres olunca simge iki kez inebilirdi). `head_links(icons=False)` ile düzeldi, `0c0430f`, `sohbet` ile gönderildi.

**S28.6: Instagram profil resmi** (2026-12-12; kullanıcının kararı: "profil resmini yap, şablonları Sonra'ya al",
çünkü logo yeter, gönderi ve hikâye şablonları ancak düzenli paylaşım yapılırsa gerekir). `packaging/sosyal/profil-1080.png`:
uygulama simgesiyle aynı kum zeminli kare (`tasarim.icons()` › `profil-kum.svg`, ölçek 0.74). Logonun en uzak ucu
merkezden ≈52 birim, kırpılan daire 50: çizim dairenin içinde boşlukla kalır. Daireye kırpılıp beyaz ve siyah
zeminde 320, 110, 56 ve 32 pikselde bakıldı. PNG sitelere gitmez, `scripts/ikon-ayinedar.sh` üretir.

**S28.5: simgeler, paylaşım kartları, tarayıcı çubuğu** (2026-12-12; seçenekler bir karşılaştırma sayfasında
gösterildi, kullanıcı seçti: "simge zeminsiz olsun. desteklemeyenler için C olsun. Paylaşım kartı koyu zeytin.
tarayıcı çubuğu önerin olsun.")

- **Simgeler tek kaynaktan:** `tasarim.icons()` simge dosyalarından altı SVG üretir (`python -m risale_mcp.tasarim
  simgeler`, `uret` de yazar). Sekme simgesi (`sekme.svg`) zeminsizdir, 16 piksel çizimiyle, içindeki
  `prefers-color-scheme` ile açık ya da koyu sürüm gösterir (Chrome, Firefox, Edge). SVG simgeyi tanımayanlar için
  `favicon.ico` (16 piksel sade çizim, 32–256 asıl çizim) ve telefona eklenen uygulamanın simgeleri (Apple 180, PWA
  192 ve 512, maskable 512) kum zeminli (`--ay-soft` #f1efe8, seçenek C): saydam yer iPhone'da siyaha boyanır.
  PNG ve ICO'yu `scripts/ikon-ayinedar.sh` çizer (cairosvg; ICO'yu PNG'li yazar), çatıya ve sohbetin kopyalarına.
  Eski `icon-maskable.svg` silindi.
- **Paylaşım kartları** koyu zeytin (zeytin → koyu zeytin ışıması, ad Fraunces, simgenin koyu sürümü, Inter);
  yazılar aynı, iki karttaki noktalı virgül virgül oldu. `paylasim-ayinedar.py` Brave yoksa Playwright'ın
  Chromium'unu kullanır.
- **Tarayıcı çubuğu:** `theme-color` sayfanın zemini, açıkta #f9f8f4, koyuda #141411 (iki `media`'lı satır); eski
  koyu yeşil #1d4d3c çatının 23 sayfasından, sohbetten ve `site-uret.py`'den kalktı. Sohbetin manifesti
  `theme_color` ve `background_color` #f9f8f4.
- **Önbellek:** sohbetin simgeleri ve kartı bir yıl önbellekte kaldığı için adresleri içeriklerinin özetini taşır
  (`sohbet_hesap.image_version`, manifest, paylaşım sayfaları); sayfanın `?v`'si de bunları sayar. Çatının kartı
  `?v=<özet>` ile (`site-uret.cati_image_version`; sosyal ağlar resmi adresine göre tutar).
- **Dokunulmayan:** connect. ve risalemcp.com'un simgesi ve kartı (eklenti simgesi kök alan adından alınıyor, dizin
  başvurularına bağlı). read. ve lab. simgeyi Caddy ile çatıdan alır, ayrıca bir şey gerekmez.
- **Denetim:** `test_icons_in_sync` (üretilen SVG'ler ve çatı ile sohbetteki kopyalar), `test_web_routes` (sürümlü
  adresler resmi verir); bütün testler 1138 geçti, 2 hata master'da da var (ham veri ister). Kartlar, uygulama
  simgeleri, ICO'nun 16 ve 32 pikseli ve sekme simgesi açık ve koyu temada Playwright'la çizilip bakıldı.

**S28.4: ortak tasarım sitelere** (2026-12-12; kullanıcının kararı: yalnız logo, renkler ve yazı tipleri, düzen
S28.7'de).
- **Onay** (2026-12-12): kullanıcı önce ve sonra görüntülerini inceledi (`claude.ai/artifact/MxpWqGASHwoZ13bkeKmbJ3`),
  "güzel olmuş". Karşılama figürü şimdilik simge kalır, S28.7'de ele alınır. Arapçanın sohbetteki boyu (%125) uygun.
- **Dağıtım:** `tasarim/` tek kaynaktır; `scripts/site-uret.py` onu `site/tasarim/`, `site-ayinedar/tasarim/` ve
  `sohbet_assets/tasarim/`'e, `scripts/oku-veri.py` platformun `tasarim/`'ine kopyalar (`tests/test_tasarim.py`
  kopyaların eşliğini denetler). Sohbet onu `static/tasarim/<yol>` ile sunar (yol kopyanın dışına çıkamaz, yalnız css,
  woff2, svg, txt; önbellek bir gün, stil `?v=` ile).
- **Temalar:** ortak stil `data-theme` (siteler, platform) ve `data-tema`'yı (sohbet) tanır; sohbetin sepyası açık,
  zümrüdü koyu sayılır (logonun sürümü ve `--ay-*` ona göre), iki temanın kendi renkleri değişmedi. Logonun açık ve
  koyu sürümü `.ay-acik` / `.ay-koyu` sınıflarıyla.
- **Yerler:** çatı ve connect. (`style.css` eski değişken adlarını `--ay-*`'a bağlar, gövde Inter, örnek cevaplar
  Literata, Arapça ortak yazı tipi, menüde ve çatının ana sayfasında yeni simge); sohbet (`sohbet.css`, giriş ve
  tanıtım sayfası `SHELL_STYLE`: tanıtımın zemini koyu zeytin, belge sayfaları); okuma platformu, usul sayfası, masa
  şablonu ve D5 sayfalarının ortak stili; davetli girişin renkleri paletten.
- **Arapçanın boyu:** sohbet Arapçayı ve Kur'ân metnini eskiden %125 büyük çiziyordu (`size-adjust`); yeni yazı tipiyle
  %20 küçük çıktı (ekran görüntüsünde görüldü). Aynı dosyalar sohbete özgü adla (`Sohbet Arapca`, `Sohbet Kuran`) yine
  %125 büyük tanımlandı; boy eskisiyle aynı, çeker esre doğru (büyütülmüş görüntüyle bakıldı). Platform ve masa
  Naskh'ı büyütmeden kullanıyordu, orada boy aynı kaldı.
- **Kalanlar:** sekme simgeleri, `theme-color`, PWA simgeleri ve paylaşım resimleri S28.5'te; connect.'in simgesi
  bağlayıcı simgesi olduğu için dizin başvurularından sonra. Platformun işlev renkleri (yapay zekâ mor, kaynak mavi,
  vurgu sarı) ve sohbetin sepya ve zümrüdü S28.7'de. Artık kullanılmayan dosyalar yerinde (sitelerin `naskh.woff2`,
  `amiri-hadis.woff2`, `literata-ad.woff2`; sohbetin `naskh.woff2`, `literata-ad.woff2`, `ayna-*.svg`, `icon-kucuk.svg`
  sekme simgesi olarak sürüyor; platformun `fonts/naskh.ttf`): paylaşım resmi betikleri bir kısmını kullanıyor,
  S28.5'te temizlenir.
- **Denetim:** her yer açık ve koyu temada, masaüstünde ve telefonda önce ve sonra yan yana görüntülendi (Playwright'ın
  başsız Chromium'u, `~/.cache/ms-playwright`; sohbet süreç içinde model çağrısı olmadan kuruldu, platform ve masa ana
  kopyanın kurulu verisiyle geçici klasörde). Testler: 1137 geçti, 2 kalan hata master'da da var (ham veri ister).

**S28.3: ortak tasarım sistemi, ilk sürüm** (2026-12-12; inceleme `claude.ai/artifact/DaYBXAiWMRw2RSuzuQWtJn`).
- **Tarama:** dört yerde dört renk takımı (`site/style.css` connect. ve çatıda bayt bayt aynı; `sohbet.css` dört tema;
  `sohbet_hesap.py`'de Python içinde ikinci bir takım ve ayrı bir altın; `oku-app.html` ve `d1-masa-sablon.html` satır
  içi), iki tema seçici (`data-theme`, `data-tema`), elle kopyalanmış yazı tipleri, iki ayrı Naskh dosyası.
- **Yapılan:** `src/risale_mcp/tasarim.py` tek kaynak (palet, kontrast çiftleri, yazı tipi tanımları, CSS ve inceleme
  sayfası üretimi). `tasarim/ayinedar.css` (`--ay-*` değişkenleri, açık ve koyu, iki seçici de geçerli),
  `tasarim/fonts/` (google/fonts `97b86ff`'ten sha256 denetimli indirildi, Türkçe Latin ve Arapçaya küçültüldü: ad
  24 KB, metin 109 ve 110 KB, arayüz 110 KB, Arapça 91 ve 103 KB, Kur'ân olduğu gibi 122 KB; sayfa `unicode-range`
  ile yalnız kullandığını indirir), `tasarim/simge/`, `tasarim/ornek.html`. Ad yazısı Fraunces'in seçilen ayarında
  sabit örnek (opsz 9, wght 400): tarayıcının boya göre opsz seçmesi kalkar. Literata'nın opsz ekseni 12–36'ya
  kısıldı (151 → 109 KB). Siteler henüz değişmedi (S28.4).
- **Saydam logo** (kullanıcı "önemli" dedi): kapak yazıları zemin renginde çizgiydi. İlk deneme maskeydi, cairosvg
  uygulamadı (favicon araçları ve tasarım programları da atlayabilir). Çözüm: her kitap tek yol, kapak yazıları
  yuvarlak uçlu delik olarak `fill-rule="evenodd"` ile oyuldu. Kendi zemininde eski çizimle fark 2 kenar pikseli.
  Yatay ve alt alta logoda ad Fraunces'ten harfbuzz ile şekillendirilip çizgiye çevrildi (yazı tipi gerekmez).
  Betik `data/interim/ayinedar-logo/s28-16px/saydam/`.
- **Arapça yazı tipi düzeltmesi:** yazı tipi turunda "Noto Naskh ve Scheherazade New çeker esreyi doğru koyuyor"
  denmişti, yanlıştı: Risale metinleri çeker esreyi U+06EA ile yazar, değiştirilmemiş iki yazı tipi de onu küçük
  halka çizer, sitede doğru görünmesi B9'un cmap düzeltmesinden. Büyük boyda üçü düzeltmeyle karşılaştırıldı
  (`s28-16px/arapca/`): Noto derli toplu, Scheherazade iri ve açık, Amiri'de çeker esre harften uzak. Kullanıcının
  seçimi (Scheherazade New) aynı düzeltmeyle uygulandı.
- **Lisans:** Scheherazade New'in OFL'i "Scheherazade" ve "SIL" adlarını ayırır (Reserved Font Name). Cmap
  düzeltmesi yazı tipini değiştirdiği için çıktı "Ayinedar Arapca" adıyla (name 1, 3, 4, 6, 16, 17), telif, marka,
  üretici ve lisans satırları atıf olarak kalır. Graphite tablosu (Silt) küçültmede düştü, tarayıcılar kullanmaz.
  Kur'ân'ın `kuran.woff2`'si değiştirilmediği için adı da değişmedi. Fraunces, Literata, Inter'de ayrılmış ad yok.

**S28.2: simge** (2026-12-12, kullanıcının seçimi; tuval `claude.ai/artifact/MgCyXb3jcwEfNsCRBPcsRT`, her tur bir
pano; çizimler ve betikler `data/interim/ayinedar-logo/s28-16px/tur*/`).
- **Turlar:** (1) 16 pikselde altı yön, (2) on vektör yön, (3) hikâyeli yönler (hat, ebru, âyine-kârî), (4) desenli
  âyine-kârî, (5) tek renk, Claude'un işareti gibi merkezden yayılan ama geleneksel (kullanıcının isteği). Kullanıcı
  5. turdan "kalem güneşi ve nokta"yı seçti: ortada hattat noktası, çevresinde kamış kalemin sabit açısıyla çekilmiş,
  açıya göre kalınlığı değişen on darbe.
- **Darbeleri kitaba benzetmek:** 6. tur (mıklepli cilt, sırt bantları) ve 7. tur (tek kitabın kendi ekseninde
  dönüşünün kareleri) tutmadı: sadelik gitti, kullanıcı mıklebi sevmedi. 8. turda 5. turun çizimi aynen kaldı,
  kapaklara zemin renginde kısa yazı satırları kondu. Satırlar boya dik çizilince yamuk durdu (kalemin kesiği kitabı
  eğik dörtgen yapıyor); 9. turda satırlar her kitabın üst kenarına paralel, kesiği çok yatık kitaplara yazı yok.
- **Seçilen:** 9. tur "Ortalı, tek parıltı" (`tur9/out/tek-parilti-*.svg`): kapaklarda ortalı iki satır, noktada
  ince çerçeve ve tek küçük parıltı (ayna). 16 piksel sade hâli: sekiz darbe ve dolu nokta, yazı ve ayna yok. Renk
  geçici (lâcivert).
- **Onuncu tur ve son seçim** (kullanıcının fikirleri): ortadaki ayna paletten bağımsız, her zaman gümüş (çerçeve
  `#7c8694`, sır `#f4f6f9` → `#c9d0d9` → `#9aa4b1`, parıltı beyaz; 16 pikselde çerçeve `#6f7987`, cam `#b4bcc7`),
  logonun değişmez parçası. Kitap sayısı on yerine yedi: yedi kat semâ, Fâtiha'nın yedi âyeti (es-seb'u'l-mesânî);
  on iki gibi bir mezhebi çağrıştırabilecek sayılardan kaçınıldı. Yedi kitap seyrek durduğu için darbeler biraz
  kalınlaştı ve uzadı, ayna büyüdü. Seçilen `tur10/out/yedi-*.svg` (ortak çizim `tur10/ortak.py`).
- **Palet, ilk tur:** beş yön (tezhip: lâcivert ve altın, zümrüt ve altın, mürekkep ve ahar, İznik: firuze ve
  mercan, ayna: gece mavisi ve gümüş), her biri açık ve koyu; bütün metin çiftleri 4,5:1'in üstünde (açık temada
  altın `#86640f`'e koyulaştırıldı). Betik `palet/palet.py`. Kullanıcı "mürekkep ve ahar"ı beğendi. İkinci tur (`palet2/palet2.py`) onun
  ailesi: ilk turdaki hâl, beyaz kâğıt, sepya, mürekkep ve lâcivert, mürekkep ve zer, sürh ve zer birlikte, mürekkep ve
  zümrüt. Ana renk (simge) ile bağlantı rengi ayrıldı. Metin ve bağlantı çiftleri hepsinde 4,5:1'in üstünde.
  Hiçbiri tam oturmadı. Üçüncü tur (`palet3/`): modern zemin, geleneksel boya ve vakitler (seher, petrol ve safran,
  gül kurusu, zeytin ve kil, kalemkâr, kandil). Dördüncü tur (`palet4/`): sade, nötr zemin ve tek ana renk, ayrı vurgu
  yok. **Seçilen: Kum ve zeytin** (açık: zemin `#f9f8f4`, kart `#ffffff`, çizgi `#e6e3da`, metin `#1d1d18`, ikincil
  `#5f5e55`, ana renk `#4b5a2a`, işaret zemini `#edf0e0`; koyu: `#141411`, `#1c1c18`, `#2f2f29`, `#eeeee8`, `#a3a397`,
  `#b8c58a`, `#2d3320`). Simge kitapları ana renkte, ayna gümüş.
- **Örnek alıntı düzeltmesi:** palet panolarındaki örnek cevapta eserlerde olmayan bir alıntı ("Sabır, imanın
  anahtarıdır…") bir kaynağa bağlanmıştı (yer tutucu, doğrulanmamış). Birinci Söz'ün gerçek cümlesiyle değiştirildi,
  açıklama paragrafı nötr örnek metin oldu. Ders: tasarım örneklerinde de alıntı kütüphaneden alınır.
- **Yazı tipleri, ilk tur** (`yazi/ciz.py`, `yazi/tuval.py`; yazı tipleri google/fonts deposundan, hepsi OFL; örnekler
  Pillow ve raqm ile gerçek şekillendirmeyle çizildi): ad yazısı on aday (Literata, Fraunces, Cormorant Garamond,
  Marcellus, Newsreader, EB Garamond, Young Serif, Cinzel, Lora, Gelasio), cevap metni sekiz (Literata, Newsreader,
  Source Serif 4, EB Garamond, Lora, Noto Serif, Spectral, Gelasio), arayüz altı (Inter, Public Sans, Figtree, Source
  Sans 3, IBM Plex Sans, Noto Sans). Arapça: Noto Naskh (bugünkü) ve Scheherazade New çeker esreyi doğru koyuyor,
  Amiri kopuk ve yanlış yerde çiziyor (elendi). Arayüz adayları ayrıca ayinedar.org ana sayfasının gerçek metni ve düzeniyle
  çizildi (`site/ciz.py`; açık tema tam sayfa, koyu tema giriş). **Seçilen** (kullanıcının kararı): ad yazısı
  **Fraunces**, cevap metni **Literata** (bugün yalnız adda, cevaba geçer), arayüz ve site **Inter**, Arapça
  **Scheherazade New** (bugünkü Noto Naskh'ın yerine; çeker esreyi doğru koyan iki adaydan biri). Kur'ân Türk hattı
  olduğu gibi kalır. Uygulamada: sohbetin "Sohbet Naskh" alt kümesi (B9 çeker esre düzeltmesi) Scheherazade New ile
  yeniden denenir.
- **Yatay logo, ilk tur** (`yatay/ciz.py`): seçilen hâl, tarayıcının kendiliğinden vereceği hâl, yarı kalın, yumuşak,
  büyük boy çizimi düz harfli, ad metin renginde, alt alta. Fraunces'in seçilen örneği küçük metin boyu çizimindeydi
  (opsz 9, wght 400); tarayıcı büyük başlıkta opsz'yi boya göre seçer (daha dar ve keskin, eğik "n"), bu yüzden sitede
  `font-variation-settings` ile sabitlenecek. Eğik harfler (WONK) yalnız büyük boy çiziminde çıkıyor: opsz 9'da WONK 0
  ile 1 aynı görseli verdi. **Seçilen** (kullanıcının kararı): seçtiği hâl (opsz 9, wght 400, SOFT 0), simgenin solunda, ad
  yüksekliği simgenin 0,56'sı. S28.2 bitti.
- **Seçilenler bir arada:** `data/interim/ayinedar-logo/secilen/` (simgenin büyük ve 16 piksellik SVG'leri açık ve
  koyu zeminde, yatay ve alt alta logo, `secimler.json`: palet, yazı tipleri ve ayarları). Simgedeki kapak yazıları
  zemin renginde çizgi: SVG zemine bağlı, saydam zeminli sürüm S28.5'te maskeyle yapılır.

**S28.1: brief'in netleşmesi** (2026-12-12, kullanıcının kararları; brief Claude Docs "Ayinedar – Logo ve Görsel
Kimlik Brief'i", `claude.ai/artifact/LqwnjN42YEwt6MR4xo9bkB`, 80. sürüm).
- **Tasarımcı:** arkadaş yoğun, büyük ihtimalle katılamayacak. İşi kullanıcı ve Claude yürütür, brief kendi
  şartnamemiz olur. Bütçe, takvim, düzeltme turu ve hakların devri düştü (logo kodla elle çizilir).
- **Kaçınılacaklara eklendi:** logoda âyet, Besmele ya da Lafzatullah, yapay zekâyı âlim ya da hoca gibi gösteren
  unsur (sarık, kürsü, cübbeli figür).
- **Yazı tipleri:** açık lisans (OFL), kendi sunucumuzdan, Türkçenin â î û'su, Arapçada hareke ve çeker esre,
  Kur'ân'ın Türk hattı yazı tipi kalır. Kullanıcı çok sevdiği dışarıdan bir yazı tipi bulursa onu isteyebilir
  (lisansına bakılır).
- **Temalar:** şimdilik yalnız açık ve koyu, ikisinde de AA (4,5:1). Öbür temalar sonra bugünkü gibi eklenir.
- **Sosyal medya:** Instagram (`ayinedar.ai`), profil 320×320, gönderi 1080×1350.
- **Ad:** her dilde sabit, Arapça ve İngilizce arayüzde de Âyinedâr (S13.20).
- **Logo:** yeni yönlerden sıfırdan. İlk tur yalnız 16 piksel, renksiz: kitap ve aksi (sağ sayfa sol sayfanın aksi),
  A ve aksi, karşılıklı tırnaklar, yarısı aksi sekiz köşeli yıldız, şapkalı â, kitaptan yükselen ışık. Tuval
  `claude.ai/artifact/MgCyXb3jcwEfNsCRBPcsRT`, çizimler ve betik `data/interim/ayinedar-logo/s28-16px/`.

**S13.19.6: cevabın uzunluğu** (2026-12-11–12; bitti ve yayında: izinli hesapta `9646c4d`, herkese `65e1e23`,
seçicinin kalkışı `2b7a418`, hepsi `yayin.sh sohbet`).
- **Amaç** (kullanıcının kararları): avam için özlü cevap, asıl kazanç belirgin hız, kalite kaybı olmadan; her fikir
  bir kez. Talimata alıntı, okuma ya da uzunluk sınırı konmaz. Sayfada gönder düğmesinin üstünde `Kısa · Ayrıntılı`
  (izinli hesapta; seçim `or-flash+kisa`, kullanım satırına bu adla, yeni sütun ve gizlilik değişikliği yok).
- **Denenenler** (26 genel soru, `--kip otomatik --kutuphane tefsir,hadis,klasik`; dökümler ana
  `data/interim/golden/20261211-1731…`–`…2012…`, günlükler ve sayım betiği `data/interim/golden/s13196-olcu/`):
  (1) ön arama + bir tur araç + düşünme kapalı: 28 sn ama bağımsız okumada 26 sorunun 23'ünde bugünkü daha iyi
  (ezberden tefsir, kendi hükmü: G23 "80 km … sınırın üstünde kalır"); (2) yalnız ön arama: 62,5 sn, kazanç yok;
  (3) düşünme kapalı + ilk not ("from the one source that says it best… Read only what this answer needs"): 20,5 sn,
  okumada 18 yeterli, 7 zayıf, 1 başarısız (G4 nüzul sebebini atladı). Kullanıcının teşhisi: "en iyi tek kaynak"
  ölçüsüz ve çok görüş isteyen soruyla çatışıyor, alıntı ve işaret tekrarı gereksiz. Not sadeleşti: "Answer what the
  question asks and say each point once. Read what you rely on, and only that."
- **Son ölçü** (yeni not; hız ve uzunluk 26 soruda, kalite 12 soruda: G1 G2 G3 G4 G7 G9 G10 G15 G18 G22 G23 G24;
  okuma bağımsız modelle, 3'ü ayrı okuyucu okudu):

  | | Bugünkü | Düşünme kapalı | Düşünme açık | Yalnız ilk tur |
  |---|---|---|---|---|
  | Toplam medyan / %90 | 68 / 96 sn | 26 / 44 sn | 38,5 / 53 sn | 29,5 / 45 sn |
  | İlk metin medyan | 40 sn | 10,5 sn | 22 sn | 10 sn |
  | Cevap medyan | ≈980 kelime | ≈600 | ≈465 | ≈560 |
  | Maliyet (26 soru) | 0,14 $ | 0,07 $ | 0,07 $ | 0,06 $ |
  | İyi / zayıf / başarısız | 10 / 2 / 0 | 7 / 5 / 0 | 9 / 3 / 0 | 5 / 4 / 3 |
  | Yanlış tercüme ya da okuma | 0 | 5 | 2 | 4 |
  | Bozuk Türkçe | 1 | 4 | 2 | 7 |

  Kapalı düşünmede "güvercin" (G15, في الحمام أسد), Tirmizî'nin hükmü ters (G4), "28 mil hasımî" (G23); ilk turda
  düşünmede Beyzâvî'nin sözü Râzî'ye (G1), kredi kartına kendi ağzından hüküm (G24). Hatalar yazma turunda.
- **Karar** (kullanıcı, 2026-12-11): kısa cevap = yeni not + düşünme açık, izinli hesapta açılır. Ön arama kodu
  `SHORT_PREFETCH` ile kapalı durur.
- **Bugünkü cevap, düşünme açık ve kapalı** (2026-12-11, kısa not yok, tek okuyucu, koşular adsız; döküm
  `data/interim/golden/20261211-223945-…+kapali…`): toplam medyan 68 → 49 sn, ilk metin 40 → 19 sn, tur 6 → 7, cevap
  ≈980 → ≈1.050 kelime. 12 soruda iyi/zayıf/başarısız 9/2/1 → 6/5/1; okunmayana dayanma ve yanlış nispet 5 → 7,
  yanlış okuma 3 → 6, bozuk Türkçe 2 → 6, eksik öz 3 → 6 (G2'de rivayet Hz. Âişe'ye kendiliğinden bağlandı). Sonuç:
  okuma hataları nottan değil kapalı düşünmeden; düşünme açık kalır. İki koşuda da G24 başarısız (kredi kartına
  kendi ağzından hüküm): düşünmeden bağımsız, ayrı iş.
- **Herkese açıldı** (kullanıcının kararı, 2026-12-12, kendi hesabında denedikten sonra): özlü cevap herkesin
  varsayılanı, bugünkü cevap seçilir. Ad "kısa" değil: okuyucu kapsamı dar sanıp ayrıntılıya geçer ve bir dakika
  bekler. Sayfada `Özlü · Ayrıntılı` (hesapsız okuyucuda da), istekte `length: ayrintili`; gelmezse özlü
  (`sohbet.answer_model`). İzinli hesabın düşünme seçicisi yalnız ayrıntılıda. Gizlilik sayfaları: kayıtta cevabın
  özlü mü ayrıntılı mı olduğu, seçim tarayıcıda hatırlanır.
- **Ayrıca bulunan:** atıf denetimi alıntının okunan metinde geçtiğine bakıyor, verilen numaranın o metne ait
  olduğuna bakmıyor (G1'de Beyzâvî'nin sözü Râzî'nin numarasıyla geçti, "doğrulanamayan 0").

- **Kapanış** (kullanıcının kararı, 2026-12-12): S13.19.6 bitti. Ayrıntılı cevabın hızı için barındırıcı değiştirmek
  `PLANLAR.md` › "Fikirler"de. "Sıradaki"deki S13.19 bloğunun son hâli (değiştirilmeden; S13.19.3 bitti,
  S13.19.4 ve S13.19.5 "Sonra"da):

  - S13.19 **Okuma ve paylaşma** (eski S13 (5), (6), (7), (9); kullanıcının kararı, 2026-11-28 akşam: parçalar sırada
    ayrı durur):
    - S13.19.3 Kaynağı okumak: "devamını oku" ve âyet görünümü. Kararlar (kullanıcı, 2026-12-02): panelde "↑ Öncesi" ve
      "Devamı ↓"; bir basışta okuma payı Türkçe eserde ≈300, Arapçada ≈150 kelime, pay dolunca paragraf sonunda durulur
      (paragraf payın iki katını aşarsa cümle sonunda), cümle ve parça bölünmez; âyette en çok 5 âyet, 80 kelime, en az
      bir; bölüm ve sûre sınırında akış sürer, yeni bölümün başlığı ara başlık; ilk görünüm işaretli cümlenin paragrafı
      (Arapçada önünden ve ardından bir parça); panelde üst sınır yok (okuma platformuna bağ S13.19.5). Medine hattı
      S13.20'ye (B9 üzerinden), hadisin devamı E7'ye.
    - S13.19.4 ve S13.19.5 "Sonra"da (kullanıcının kararı, 2026-12-11).
    - S13.19.6 Cevap uzunluğu: kısa ya da ayrıntılı. D18'den geldi (2026-12-06): cevabın başında "kısa cevap"
      (soruyu birkaç cümlede, eserin ya da kitabın sözüne dayanarak), geri kalanı ayrıntı, tıklayınca açılır. Her soru
      kısa cevapla açıklanamaz. DeepSeek'in cevapları uzun (D17.5'te medyan 777 kelime, Haiku 347).
      2026-12-11 (kullanıcının kararı): kısa cevap okuyucunun seçimi (`Kısa · Ayrıntılı`, önce izinli hesapta); sorunun
      önünde sayısız bir not, düşünme açık (toplam 68 → 38,5 sn, cevap yarıya; ölçü `KAYIT.md` › S13.19.6). Okuma
      hataları kapalı düşünmeden geliyor, düşünme açık kalır. 2026-12-12 (kullanıcının kararı): özlü cevap herkesin
      varsayılanı, ayrıntılı cevap seçilir (`Özlü · Ayrıntılı`; "kısa" denmez). Sıradaki: ayrıntılı cevabın hızı.

**B22: sohbette ve sitelerde küçük düzeltmeler** (2026-12-11; PLANLAR'dan taşındı, hepsi yayında: (1), (2), (4),
(5), (6) `a244925`, (3), (7), (8) `9c24a38`, `yayin.sh risale-kod`, 97 çağrıda fark yok; canlıda denetlendi).
  de gider). (1), (2), (4), (5), (6) yayında (`a244925`, 2026-12-11; simgeler adresinden denetlendi: connect.
  Âyinedâr'ınki, risalemcp.com yeşil); (3), (7), (8) aşağıda.
  - (1) Kaynaklar panelinde Vakıf meali okunur olur: bugün `#metin-govde .meal` `.88rem`, `--muted` renk, yazı
    tipinde önce Arapça font (`sohbet.css`); metnin boyu ve rengiyle. **Yapıldı:** yalnız Vakıf meali (`meal vakif`),
    Risale'deki nâşir mealleri küçük kalır; tarayıcıda görüldü.
  - (2) Sepya temanın gri metni AA sınırının altında (#7a6a52, 4,45:1): koyulaşır. **Yapıldı:** #6b5b44, sepyanın
    bütün zeminlerinde en az 5,04:1 (öbür temalar zaten sınırın üstünde).
  - (3) Âyinedâr'ın Instagram hesabına bağlantı: çatının ve sohbetin alt bilgisi (adres kullanıcıdan). **Yapıldı:**
    hesap `ayinedar.ai` (kullanıcı, 2026-12-11), `https://www.instagram.com/ayinedar.ai/`: çatının Türkçe ve
    İngilizce alt bilgisi (`site-uret.py` `INSTAGRAM`), sohbetin yardımcı sayfaları (`sohbet_hesap.py`). Yanında
    eski bir hata düzeldi: `site-uret.py` alt bilgiyi sayfadaki ilk `<footer>` sanıyordu, `isarat-usul/`'de ilk
    alıntının kaynak satırının yerine yazıyordu (S13.15.6'dan beri). Artık satır başındaki `<footer>`, test var.
  - (7) Paylaş menüsünden Instagram kartı kalkar (kullanıcının kararı, 2026-12-11: yalnız görsel paylaşmaktan
    vazgeçildi, kullanıcının Instagram hesabı da yok, uygulama içi deneme yapılamıyor). Instagram'dan bağlantıyla
    gelme yolu kalır (`?k=ig`, `?q=`, uygulama içi tarayıcı şeridi ve giriş notu). **Yapıldı:** pencerede iki yol
    (Bağlantı, WhatsApp), kart kodu ve `paylasim-instagram` olayı silindi, gizlilik sayfaları (tr, en) düzeldi.
  - (8) Telefonda "Aradığınızı buldunuz mu?" bir satıra sığmıyor, "Hayır" alta düşüyordu (kullanıcı, 2026-12-11).
    **Yapıldı:** 600 pikselin altında soru kendi satırında, üç düğme altında yan yana (`sohbet.css`).
  - (4) connect.'te eski yeşil "Risale MCP" simgesi: risalemcp.com aynı dosyaları sunar ve Claude eklenti simgesini
    oradan alır, dizin başvuruları sürerken değişmez (yalnız connect.'in favicon'u ayrılabiliyorsa, yoksa "Sonra" ›
    "Eklentilerin tam taşınması"). **Yapıldı:** ayrılabiliyor (Caddy: connect.'te `/favicon.ico`, `/icon.png`,
    `/icon.svg`, `/apple-touch-icon.png` `/var/www/ayinedar`'dan; sayfadaki logo da Âyinedâr'ın olur, ad "Risale-i Nur
    MCP" kalır, S28'de baştan). risalemcp.com değişmez, eklentilerin simgesi yeşil kalır.
  - (5) Sohbetin yapılandırılmış verisinde (`sohbet_hesap.py` JSON-LD) yayıncı "Nur Hadimleri" → Âyinedâr. **Yapıldı.**
  - (6) `site/belgeler.html`'deki "53 eser, yaklaşık 131 bin cümle" elle yazılmış: sayı işaretiyle üretilir.
    **Yapıldı** (İngilizcesi de); `site-uret.py` ayrıca tefsirin eskimiş sayısını düzeltti (834 bin → 830 bin, B18.2'nin
    parça bölücüsünden beri).

**"Kullanıcıdan beklenen"in gözden geçirilmesi ve B22 (3), (7), (8)** (2026-12-11, dal `worktree-erisim-plani`).
- **Kararlar** (kullanıcı, 2026-12-11): S23.2'nin düşünme ayarını okuma sayfasından değil kendi hesabından dener.
  OpenRouter hesabında girdi ve çıktı kaydı ve "Use of Inputs/Outputs" kapalı (kullanıcı baktı, gizlilik sayfasının
  dayanağı yerinde). Dört Yenilikler taslağı kalır, kullanıcı okuyacak. Elmalılı ve el-Bahru'l-Muhît için duyuru
  gerekmez. `a6-orneklem` ve `b3-sinir-kor` okumaları gerekmez. K5.2 "Sonra"ya. "Bekleyen"in cevapları, dizin
  metinleri ve okuma platformunun karşılaması ile ilk davetler kullanıcının aklında, "Şimdi"den çıktı. E8.6'nın
  denetçisi E8'in maddesinde ("Sonra"). Instagram hesabı `ayinedar.ai`. Kullanıcının Instagram hesabı yok, S24'ün
  uygulama içi denemesi yapılamaz.
- **(3)** `https://www.instagram.com/ayinedar.ai/` çatının alt bilgisinde (tr, en; `site-uret.py` `INSTAGRAM`) ve
  sohbetin yardımcı sayfalarında (`sohbet_hesap.py`). Ana sohbet ekranının altında soru kutusu var, oraya konmadı.
  `site-uret.py` `frame` alt bilgiyi sayfadaki ilk `<footer>` sanıyordu: `isarat-usul/` sayfasında (d1-okur
  alıntının kaynağını `<blockquote>…<footer>` yazar) ilk alıntının kaynak satırı S13.15.6'dan beri sitenin alt
  bilgisiydi, sayfanın kendi alt bilgisi boştu. Artık satır başındaki `<footer>` değişir (bütün sayfalarda tek), ilk
  alıntının kaynağı `d1-okur.place` ile geri yazıldı. Test `test_frame_keeps_quote_footer`.
- **(7)** Paylaş penceresinde iki yol kaldı (Bağlantı, WhatsApp). Kart kodu (`cardQuotes`, `drawCard`, `CARD`),
  HTML ve CSS'i, `sayac.EVENTS`'teki `paylasim-instagram` silindi. Gizlilik sayfaları (tr, en) kartı anmaz,
  "Instagram'dan geliş" sayımı kalır. Kartın çizimi `eab8327`'de (S28.6 için).
- **(8)** `sohbet.css`: 600 pikselin altında `.bulundu-soru` tam satır, düğmelerin yan dolgusu 16 piksel, boş durum
  yazısı yer tutmaz. Hesapla: 360 piksellik telefonda içerik ≈328, üç düğme ≈245 piksel (320'de de sığar). Chrome
  eklentisi bağlı değildi, tarayıcıda görülmedi.
- Testler: `test_site_uret.py` 8, `test_sayac.py`, `test_sohbet_hesap.py`, `test_sohbet.py` 150 geçti. İki test
  (`test_unmarked_quran_phrase_goes_to_the_verse`, `test_b16_unmarked_arabic_hadith_wording_is_not_tied_to_a_translators_arabic`)
  bu dalda değişmeyen `sohbet.py` ile ve yerel veriyle düşüyor, bu işten değil.

**S27: kütüphane sayfası** (2026-12-11, dal `worktree-erisim-plani`; aynı gün E8 "Sonra"ya alındı, S27
S13.19.6'nın önüne, kullanıcının kararları).
- `site-ayinedar/kutuphane.html`, `site-uret.py`'nin `library_page`'i her kurulumda üretir. Liste sunucularda olandır:
  `data/dist/{genel,tefsir,klasik}/risale.db` (`works.built`) ve `hadis/hadis.db` (`lib_books`); mezhep ve izin etiketi
  katalogdan (`catalog`, `permissions.SOURCE_LABELS`). Veritabanlarından biri yoksa sayfa olduğu gibi kalır.
- Bölümler: Risale-i Nur (ana ciltler, mecmualar, Eski Said, hizbler, Osmanlıca; dil, not: mütercim, derleyen,
  "Aslı Arapça" yalnız Türkçesi de olan Eski Said eserinde, "Müellifin değildir"; kaynak), Kur'ân (Tanzil, Vakıf
  meali, Türk hattı), tefsir (vefat sırasıyla), hadis (rivayet sayısı), klasik (ilim grupları, fıkıhta mezhep).
  Sayılar: Risale 53 eser ve 16 Osmanlıca cilt, 15 tefsir, 19 hadis kitabı, 26 klasik eser.
- Vefat yılı tahmin edilmez: OpenITI kimliğinin başındaki hicrî yıl (`0256Bukhari.Sahih`), tefsirde önce
  `catalog.tefsir.DIED` (sıra ondan; Celâleyn Mahallî'nin 864'ü, OpenITI kimliği Suyûtî'nin), el-İhsân'da yıl tertip
  eden İbn Balbân'ın, "(tertip edenin)" diye yazılır. Elmalılı 1361 (katalog).
- Menüde "Kütüphane" (çatının Türkçe sayfaları). Çatının ve connect.'in Türkçe ana sayfasındaki sayı kartları
  `a.stat` oldu, `/kutuphane.html#risale|tefsir|hadis|klasik`'e gider (connect.'te tam adres). İngilizce sayfaların
  kartları bağlanmadı: kütüphane sayfasının İngilizcesi yok (S13.20 ile). `ASSET_VERSION` 17.
- Test: `test_site_uret.py` (vefat yılının okunması, tablo). Tarayıcıda yerelde denendi.

**S24: paylaşım menüsü ve Instagram'dan sohbete yol** (2026-12-11, dal `worktree-erisim-plani`).
- **(1) Menü:** cevabın altında kendi satırında "Bu cevabı paylaş" (eski küçük "Paylaş" belli olmuyordu). Pencere
  "Paylaş": Bağlantı (oluştur, kopyala, cihazın paylaş menüsü, kaldır; bugünkü gibi), WhatsApp (bağlantı yoksa açılır,
  `wa.me` soru ve `?k=wa`'lı bağlantıyla; pencere tıklama anında açılır, bağlantı sonra yazılır, yoksa tarayıcı
  engeller), Instagram (kart). Kapsam seçimi (konuşmanın buraya kadarı / yalnız bu cevap) bağlantıda ve WhatsApp'ta.
- **(2) Kart** (`cardQuotes`, `drawCard`): cevabın denetlenmiş Markdown'ından tek numaralı alıntı bloğu, kaynağı
  "doğrulanamadı" ya da bölüm atfı değil, en çok 120 kelime; Markdown kaçışları ve modelin bloğa koyduğu dış tırnak
  atılır. 1080×1350 (4:5), sepya kâğıt, tırnak, söz (sığan en büyük boy), kaynak satırı (`cite_as`), "Kaynak: …"
  (izinlerin şartı), Âyinedâr ve adres. Âyette Türk hattı (`quranText`) ve altında Vakıf meali. Yapay zekânın sözü
  karta girmez. Tarayıcıda canvas, sunucuya bir şey gitmez; telefonda paylaş menüsü (`navigator.share` dosyayla),
  olmazsa indirme. Instagram adresi gelince `CARD.instagram`. S28.6 şablonları aynı çizimi kullanır.
- **(3) Siz de sorun:** paylaşılan sayfanın sonunda soru kutusu; yazılan soru sessionStorage ile sohbete geçer, kutuda
  hazır açılır, gönderilmez. `?q=` aynı işi bağlantıyla yapar (Instagram'daki bağlantılar için). `?k=ig|wa|paylasim`
  geliş olarak kişisiz sayılır (S26 olayları `gelis-*`), işaretler adresten hemen silinir; paylaşılan sayfanın marka
  bağlantısı da `?k=paylasim`.
- **(4) Uygulama içi tarayıcı:** User-Agent'ta Instagram, Facebook (FBAN/FBAV/FB_IAB), TikTok, Snapchat, Line,
  Twitter: sohbet sayfasında şerit (Android'de Chrome'a geçiren `intent:` bağlantısı "Tarayıcıda açın", iPhone'da
  ⋯ menüsü), kapatılınca o sekmede çıkmaz. Giriş ve kayıt sayfasında Google düğmesinin üstünde not (sunucuda,
  `sohbet_hesap.in_app`; Google gömülü tarayıcıda girişi "disallowed_useragent" ile reddeder). Gerçek telefonda,
  Instagram'ın içinde denemek kullanıcıda (planın "önce denenir" şartı).
- Olaylar `sayac.EVENTS`'e eklendi (WhatsApp, Instagram kartı, gelişler, uygulama içi, "Tarayıcıda açın"); gizlilik
  sayfaları (Türkçe ve İngilizce) bunları ve kartın yalnız tarayıcıda çizildiğini söyler. Testler: giriş sayfasındaki
  not. Tarayıcıda denendi (yerel): kart (âyet ve Risale alıntısı), WhatsApp adresi, paylaşılan sayfadan dolu soru
  kutusu, sayaçlar, sahte Instagram adıyla şerit.

**S26: kullanımı ölçmek** (2026-12-11, dal `worktree-erisim-plani`; amaç okuyucunun neden geri gelmediğini anlamak).
- **(1) Olay sayaçları:** sohbet sayfası olayın adını `navigator.sendBeacon` ile `/olay`'a gönderir (`sohbet.js`
  `track`), sunucu ziyaret sayacının yolundan sayar (`sayac.EVENTS`, sayfa `olay:<ad>`): gün, ad, toplam, yaklaşık
  tekil kişi (günlük tuzla, yalnız bellekte). Hesap okunmaz, izin listesi dışındaki ad ve bot sayılmaz. Olaylar:
  Kaynaklar paneli açıldı, kaynak metni açıldı, "Türkçesi", kopyalama (5 sn'de bir), örnek soru, paylaşım bağlantısı
  oluşturuldu ve kopyalandı, cihazın paylaş menüsü, paylaşılan sayfa açıldı, cevap yazılırken sayfa kapandı
  (`pagehide`). "Kaynaklar paneli açılan cevap" yerine panelin ve kaynak metninin açılması sayılır (panel geniş ekranda
  zaten açık).
- **(2) Geri gelme:** `sayac.returns`, kullanım kaydından (90 gün): soru soran hesap, birden çok günde soran, ilk
  sorusundan 7 gün geçmişlerde ilk haftasından sonra yeniden soran, son 7 günde soranlardan eski olan. Hesapsızın
  kimliği ertesi gün silindiği için ölçülmez (bilerek). Rapor `uv run python -m risale_mcp.sayac`
  (`scripts/sunucu.sh sohbet-sayac`).
- **(3) "Aradığınızı buldunuz mu?"** (kullanıcının kararı: yalnız son cevabın altında): Evet 1, Kısmen 0, Hayır -1
  (`feedback.vote`, `turns.feedback`); büyük düğmeler, seçince not ve "soruyu ve cevabı da gönder" kutusu; yeni soru
  sorulunca öncekinin altındaki soru kalkar (CSS `.tur:not(:last-child)`), cevaplanan kalır. Eski 👍/👎 kayıtları evet
  ve hayır sayılır. `sohbet geri-bildirim` ve sayaç raporu cevapları yazar.
- **(4) Gizlilik:** sohbetin Türkçe ve İngilizce sayfaları (olaylar, yeni soru, silmede kalan cevaplar); çatınınki
  değişmedi (hizmetlerin kendi politikalarına gönderir, olaylar yalnız sohbette).
- Testler `test_sayac.py` (olaylar, geri gelme, cevaplar), `test_sohbet.py` (Kısmen 0, geçersiz değerler). Tarayıcıda
  denendi (yerel): soru yalnız son cevabın altında, "Kısmen" 0 olarak kaydedildi, kaynak açma sayıldı.

**S23.4: geçici Kaynaklar** (2026-12-11, dal `worktree-erisim-plani`).
- **Kod:** `Chat._loop` turun metninde tamamlanan her `[[…]]` işaretini ilk görünüş sırasıyla geçici numaralar
  (`check`'in sırasıyla: aynı kimlik aynı numara) ve `source` olayı gönderir (`Chat._provisional`: Risale'de bölüm ya
  da `checker.sources` alıntısız, denetimsiz; âyette `ayet_isareti`; öbür kütüphanede kendi `cite`'ı, yalnız bu
  soruda açıksa, 10 sn sınırla). Tanınmayan işaret numara almaz. Araç isteyen turun metni silindiği için (`clear`)
  numaralar her tur yeniden başlar. S23.3'ün `verse` olayı artık numarasını taşır. Sayfa (`sohbet.js`):
  `numberSources(turns)` geçici turu da katar, metindeki işaret "◦" yerine geçici numarayı gösterir, cevabın altında
  "Kaynaklar · Cevap bitince denetlenip kesinleşir." listesi ve panel güncellenir; `done`, `clear`, `restart` ya da
  hata gelince geçici hâl kalkar. `sohbet sor` geçici kaynakları saniyesiyle basar. Testler
  `test_verse_shown_while_streaming`, `test_provisional_numbers_restart_after_tool_round`.
- **Tarayıcıda deneme** (yerel sunucu, düşünme kapalı, iki soruluk konuşma, ikincisi "Bu âyetle ilgili bir hadis var
  mı?"): metin 16. saniyede başladı, geçici numaralar konuşmanın numarasından sürdü (9–13, panel de), 26,7. saniyede
  kesin liste aynı 9–13 ve bir [14] (denetimin ayrı numara verdiği kaynak).

**S23.3: akışta âyet** (2026-12-11, dal `worktree-erisim-plani`).
- **Kod:** `Chat._loop` turun metninde tamamlanan `[[kuran:…]]` işaretini arar (parçalara bölünmüş işaret de), her
  işaret için bir kez `verse` olayı gönderir: `ayet_isareti.block(v, None, lang)`, numarasız, dil o ana kadarki
  metinden (`cite_dili.detect`; İngilizcede meal yok). Geçersiz işarette olay yok. Sayfa (`sohbet.js` `withVerses`)
  satırda tek başına duran işaretin yerine bloğu koyar, satır bitince; cümle içindeki işaret "◦" kalır. Numara,
  Kaynaklar ve son biçim yine `done` ile. `sohbet sor` âyetin geldiği saniyeyi basar. Test
  `test_verse_shown_while_streaming`.
- **Deneme** (gerçek model, düşünme kapalı, "Âyetü'l-Kürsî'nin ilk cümlesi Risale-i Nur'da nasıl açıklanır?"): âyet
  ve meali 18,6. saniyede, cevabın tamamı 63,1. saniyede; okuyucu âyeti 44 saniye önce görür.
- **Yayın:** `yayin.sh sohbet` durdu (sunucudaki `0240bb4` ile master arasında B19.6'nın sohbet dışı kodu), kullanıcının
  onayıyla `risale-kod` ile gitti (`ee7d455`, 2026-12-11; 97 çağrıda fark yok). S23.1, S23.2 ve B19.6 da onunla.

**S23.2: düşünme denemesi** (2026-12-11, dal `worktree-erisim-plani`, `e89495b`; kullanıcının okumasını bekler).
- **Kapanış** (kullanıcının kararı, 2026-12-12): düşünme açık kalır (kapalıda okuma hataları iki kat, `KAYIT.md` ›
  S13.19.6). Kullanıcının hesabındaki seçici ve D17.6'nın izinli hesap mekanizması (`SOHBET_MODEL_SECEN`,
  `CHOOSABLE`, `Limits.choosers`, cevabın altındaki model, süre ve maliyet satırı) kalktı: her hesap aynı ayarla
  sorar, istekteki `model` yok sayılır. Ölçümdeki ayarlı ad (`SOHBET_MODEL=or-flash+kapali`) sürer.
- **Yoklama:** OpenRouter'ın Anthropic uyumlu adresinde DeepSeek Flash her turda düşünme bloğu üretiyor; bugünkü
  `output_config.effort: low` onu kapatmıyor, `reasoning.effort: none|minimal` ve `reasoning.enabled: false` da
  değiştirmiyor; kapatan tek parametre `thinking: {"type": "disabled"}`.
- **Kod:** `Settings.thinking` (`SOHBET_DUSUNME`: `acik` varsayılan, istek bugünkü gibi; `kapali`; `ilk` yalnız ilk
  tur düşünür), `_params` tur numarasını alır. `olc` klasörü ayarı adında taşır. Test `test_thinking_setting`.
  `scripts/s12-karsilastir.py`: beklenen bölümü olmayan set (genel), `--baslik`, `--aciklama`.
- **Ölçü** (S23.1 ile aynı 26 soru ve ayar; medyanlar; dökümler `data/interim/golden/20261211-0154…-dusunme-kapali`,
  `…0157…-dusunme-ilk`, worktree'nin `data/`'sı):

  | | Bugünkü | Kapalı | İlk tur |
  |---|---|---|---|
  | İlk metin | 35 sn | 15 sn | 15 sn |
  | İlk metin %90 | 50 sn | 31 sn | 33 sn |
  | Toplam | 59 sn | 38 sn | 41 sn |
  | Çıktı tokenı | 6.100 | 3.500 | 3.700 |
  | Cevap (karakter) | 8.065 | 8.416 | 8.988 |
  | Kaynak | 13 | 15 | 14 |
  | Doğrulanamayan (26 cevapta) | 1 | 1 | 1 |
  | Maliyet (26 soru) | 0,138 $ | 0,119 $ | 0,116 $ |

  Kalite kullanıcının yan yana okumasıyla: `https://lab.ayinedar.org/s23-dusunme.html` (üç sütun, adları gizleme ve
  tercih düğmeleri).

**S23.1: cevabın süreleri ölçülür** (2026-12-11, dal `worktree-erisim-plani`, `98c34fc`; yayında değil).
- **Kod:** `sohbet.Tally` soru başından saniye tutar: kalan metnin ilk parçası (`first_text`, son model turunun ilk
  `delta`'sı; araç isteyen turun metni `clear` ile silindiği için okuyucunun okumaya başladığı an), model, araç ve
  denetim süreleri, araçlar paralel çalışsaydı kazanç (`parallel_gain`: turun araç süreleri toplamı eksi en uzunu),
  birden çok araç isteyen tur (`multi_rounds`). Kullanım satırına altı sütun (`ADDED_COLUMNS`), `sohbet usage` model
  başına medyanları basar (`timing_report`), `olc` dökümü (`sohbet.timing`) ve satırı süreleri taşır. Gizlilik
  sayfaları (tr, en): "cevabın süresi ve aşamaları", `POLICY_DATE` 11 Aralık. Test
  `test_timing_is_measured_and_logged`.
- **Bugünkü hâlin ölçüsü** (yerelde, `SOHBET_GENEL=1 … olc --set tests/golden/genel_sorular.json --kutuphane
  tefsir,hadis,klasik --kip otomatik --paralel 6`, `or-flash`, çaba `low`, 26 soru, 0,14 $; döküm
  `data/interim/golden/20261211-014505-sohbet-or-flash-low-genel_sorular-tefsir+hadis+klasik-otomatik`, worktree'nin
  `data/`'sı). Medyanlar: toplam 59 sn, **ilk metin 35 sn**, model 55 sn (toplamın %89'u), araç 2,5 sn, denetim
  0,2 sn, **paralel kazanç 0,1 sn**, 6 tur, 6.100 çıktı tokenı (tur başına ≈760, ≈7 sn). Cevap metni çıktının ≈%37'si
  (≈5.800 karakter); kalanı turlardaki düşünme ve araç çağrıları. Son tur (cevabın yazılması) ≈22 sn. 26 cevabın
  hepsinde birden çok araç isteyen tur var, ama araçlar hızlı: paralel çalıştırmanın kazancı yok denecek kadar az.
  Araç süresi yalnız tefsir ağırlıklı âyet sorularında 20–27 sn (G1–G4; tefsir makinesine uzak çağrı), orada da
  araçlar ayrı turlarda.
- **Sonuç:** süre araçlarda değil, model turlarının düşünmesinde ve son turun uzun metninde. Sunucudaki gerçek
  sayılar yayından sonra `sohbet usage` ile (son 30 günde `or-flash` medyanı 64 sn, %90'ı 85 sn).

**B21 kapandı: biriken geçici dosyaların temizliği** (2026-12-07, kullanıcının isteği; dal `worktree-temizlik`).
- **Elle temizlik (≈24 GB, kullanıcının onayıyla):** `data/interim/d1-prova/*/` altındaki 22 prova veritabanı
  (≈16,5 GB, `hazirla --db-yenile` kurar), bir arka plan işinin geçici klasörü (3,8 GB: `kisisel-test.db`, B19'un
  önce/sonra kopyaları), eski kopyalar (`interim/b18-2/eski`, `b20-k21-eski`, `b18-2-d-eski`,
  `archive/tefsir-a6-oncesi`, `archive/b16-klasik-eski`; ≈3,7 GB), master'da olan 7 worktree ve 10 yerel dal
  (kullanıcı `d17` ve `worktree-ayinedar-banner`'dan vazgeçti; uzak dallara dokunulmadı), yayın kaydı olmayan
  92 araç kaydı. Kalanlar: `archive/vektor-kurtarma-20261201` (ücretli vektörler), yayın kayıtları,
  `query_vectors.npz`, ölçüm raporları.
- **Neden birikiyordu:** prova her birime 1,5 GB veritabanı kopyalıyor ve silmiyordu; oturumlar işi master'a alınca
  worktree'yi bırakıyordu; yarıda kalan deploy'un `aday-*` kaydı kalıyordu; yeniden kurulumdan önceki "eski/önce"
  kopyaları unutuluyordu.
- **Önlem:** `scripts/temizlik.py` (rapor, `sil`, `--ozet`; kurallar betiğin başında, `tests/test_temizlik.py`),
  `scripts/yayin.sh durum` sonunda tek satır gösterir. `CLAUDE.md` › Oturum düzeni: oturum dalı master'a alınınca
  kendi worktree'sini ve dalını siler, karşılaştırma kopyasının adı `-eski`/`-once` ile biter, iş kapanınca silinir.

**B19 kapandı** (2026-12-07, kullanıcının kararlarıyla "bitirene kadar durma"; dal `worktree-b19`; yayında 0240bb4: risale, hadis, sohbet, araç farkı beklenenlerin dışında yok). Yapılanlar ve
ölçüler:
- **B19.1 künye kuralları** (`rivayet_kunye.py` başında): (a) kalıp zikir (17 metin) ağır basan ortaklıkta kapsama
  0,9; (g) ham dizilerin çekirdeği %35 örtmesi; kısa sözde (≤ 14 kelime) tek işlev kelimesi farkı (`variant`,
  olumsuzluk ancak olumsuzlukla değişir). Ölçü setinde 5 hatanın 3'ü düştü (k056, k113, k119; kalan k092, k203),
  2 doğru üye kaybedildi (k111, k135); kısa kural ölçü setini değiştirmedi, iki 30'luk örneklemde 60 / 60 aynı söz
  (oturumun Arapçadan okuması). Künye 21.469 → 21.751, künyeli rivayet 59.892 (kayda göre 1.205 giren, 147 çıkan),
  1.180 `variant` üye; kayıtta 105 yeni takma ad (kısa kuralın birleştirdiği), 115 bölünme, 19 dağılan (`--kayit`).
  a+g'nin tek başına etkisi E7'nin ölçüsüne yakın (yeni kimlik 87, künyesiz kalan 124; E7: 59 ve 115).
- **B19.2 kitap sahibinin sözü** (`hadis_senet.collector_note`, `hadis_library.collector`): Tirmizî'nin hükmü ve
  "وفي الباب", Ebû Dâvûd ve öbür kaynağı ayırmış kitapların kendi künyeleriyle başlayan sözü matn'dan ayrılır,
  araçta `collector_note`; veri metni değişmez. Matn'da not: Tirmizî 3.601, Ebû Dâvûd 826, Nesâî 181, Buhârî 103.
- **B19.3 eşleme** (`hadis.py`): K9.1 C Feyz ve Keşf'te eşleşme yalnız lemmada; şerhte tahric sözünün ±15 kelime
  yakınında aynen geçen söz `mentioned` bağı (30 parça, 79 bağ; `find_hadith` `mentioned_in_entries`, hadis
  sunucusunda `relation: mentioned`). Ölçü (karar öncesi): 47 lemmada, 44 yalnız şerhte tahricsiz (düştü), 16 şerhte
  tahricli. K14.4 ve K22.1 numaralı künye (`_by_number`: Câmiu's-Sağîr ve Feyz numarası `feyz/N`, Kenz): 2 parça yeri
  bulundu, 7 parça `partly_found` ("مداد العلماء", Mektubat 24'teki kelime-i şehâdet). K10.3 aslı Arapça eserde
  Türkçenin paralel yerindeki nâşir işaretiyle hadis parçası (`arabic_kinds.Twins`, dayanak `paralel`): 6 parça
  (Mesnevî 4, İşârât 2); "المرء مع من أحب" Türkçe Mesnevî'de Arapça aktarılmadığı için aday olmadı. K5.1 Müslim'in
  sırası tarik kayıtları sayılmadan ölçüyü düşürdü (pencere 10'da 9 / 23 → 6 / 23), değişmedi (karar 5); nâşirin
  numarası ne kütüphanenin ne Hadith API'nin kitap içi sırası (oran 0,68–0,85). **K5.2 çözülmedi:** `bukhari/1`
  kısaltılmış rivayet ("إلى الله ورسوله" yok), en yakın üyeyle ortak dizi %47, eşik 0,6; çözümü kapsama eşiği ya da
  "kısım" kuralı, bütün künyeleri etkiler, kullanıcının kararını bekler.
- **B19.4 bağlar** (`hadis_db.TextResolver`): API numarası metinle (Jaccard ≥ 0,7, ikinciden 0,25 önde); 48 bağ
  çözüldü, çözülmeyen 51 → 3 (`tirmidhi:2780.2`, en iyi aday 0,57). K15.4 veride süzülmedi: araçlar Osmanlıca ciltleri
  Tur 16–19'dan beri ayırıyor, `ottoman_repeats` ve yalnız Osmanlıca bağlı 15 rivayetin yerleri bu bağlardan geliyor.
- **B19.5 hadis dosyasının Risale kısmı** (`hadis_dosyasi.py`): Feyz ve Keşf maddesine bağlı yer, aranan Arapçanın
  kelimelerinin yarısını taşımıyorsa ve `mentioned` bağları alınmaz; okuyucu Risale'yi sorduysa (`about_risale`)
  yer yokken yasak değil arama notu (`NOTE_RISALE_ASKED`; S15'teki kararı değiştirir).
- **B19.6** E7.5'in sonucu lab'da (`lab.ayinedar.org/e7-turkce-okuma.html`, Okumalar'da görev `e7-turkce-okuma`):
  38 söz, 17'si okumayla bulundu, kontrolde "aynı" yok; kullanıcı okuyacak. İlk sayfa (raporun kendisi) ne
  istendiğini söylemiyordu (kullanıcı, 2026-12-07): sade sayfa `scripts/e7-turkce-okuma.py` ile yeniden kuruldu,
  aynı adres ve görev (karar yoktu, görevin maddeleri 17 söze güncellendi). Her sözde Risale'nin cümlesi, eşleşen
  rivayetlerin ilgili Arapça kısmı (rivayetin metninde sırayla denetlenir), yapay zekâ tercümesi ve tek cümlelik fark
  notu; seçim aynı söz, kısmen, değil, emin değilim, not.
  - **Kullanıcının okuması** (2026-12-07; `masa-gorev.py al`, `data/d1/notlar/d1-tur-E7.5-okuyucu1.json`): 17 sözün
    hepsi eşleşmiş: 10 "aynı söz", 7 "kısmen"; "değil" ve "emin değilim" yok. Modellerle (iki okuyucunun en güçlü
    ilişkisi) aynı/kısmen ayrımında 10 sözde aynı yerde: 4 sözde kullanıcı lafız farkı yüzünden "kısmen" dedi, modeller
    "aynı" ("kırmızı develer" yerine "kırmızı koyun, keçiler", âhirzaman kaydı rivayette yok, Mehdî'ye iktidâ, ömr-ü
    beşer yedi bin sene); 3 sözde kullanıcı "aynı" dedi, modeller "kısmen" (rivayet daha uzun: kırk kadın, Mûsâ ile
    Azrâil, parmaklardan su); hûrilerin yetmiş hullesinde iki yer "kısmen". Notu tek: Muhâkemât'taki söz "neredeyse
    aynı mana olduğundan aynı kabul edilebilir".
  - **Kayda işlendi** (kullanıcının kararı: "işlensin"): `hadis_turkce_okuma.py` `okuyucu` komutu (`sonuc` da her
    seferinde işler) okumayı söz başına `human` diye yazar (sabit okuyucu numarası, `same_saying`, `partly`,
    `not_a_match`, `unsure`, not); `build_db` `hadith_turkish_readings.human` sütunu; kişisel profildeki `find_hadith`
    `human_readings` verir, not onu "okuyucunun okuması, hadisçi değil, hüküm değil" diye tanıtır. Kural değişmedi:
    sonuç yine yalnız yerelde (genel veritabanında tablo yok, araç farkı yok). `masa-gorev.py al` birimsiz görevin
    dosya adına ve anahtarına "None" yazıyordu: birim yoksa adda yok (`d1-tur-E7.5-okuyucu1.json`).
- Araç farkı: risale `get_hadith` (açıklama), `find_hadith` (Feyz ve Keşf'in şerh eşleşmeleri düştü:
  `kesfulhafa:3125`, toplam 48 → 44); hadis `get_hadith` (`collector_note`). Testler 1.129 geçti; künye sınırı testi
  veriden bağımsız oldu (kalıp kuralından sonra hiçbir rivayetin künyeleri 40 bini aşmıyor).

PLANLAR'daki tarifi:
- B19 **Hadis tarafında ertelenenler** (kullanıcının kararı, 2026-12-02: "hadis kısmındaki problemleri gidermek";
  2026-12-03'te ayrı iş). Kanıtlar `data/interim/b16/gece-20261203/kararlar.md` ve E7'nin ölçüleri:
  - B19.1 **Kalıp kuralı ve dua listesi** (E7'den): kalıp zikir ve kalıp ifade yüzünden birleşen farklı hadisler
    (kör okumada 350 üyede 5 hata), adaylar `data/interim/hadis/e7-kalip.md`, ölçü seti `tests/golden/kunye_okuma.json`
    (çatalın önerisi a+g, main'in yalnız g).
  - B19.2 **Kitap sahibinin hükmü metinde** (K25.1, K28.1): Tirmizî'nin "قال أبو عيسى …" ve "قال هذا حديث …" hükmü,
    Ebû Dâvûd'un notları `matn` alanında, Peygamber'in sözüyle aynı yerde (Tirmizî'de 3.178 rivayet; bir cevapta ters
    okundu). Öneri: künyede ve araçta metinden ayrılır (`collector_note`), künye yeniden kurulur, `--kayit`
    kullanıcının onayıyla; 241 rivayet künyesiz kalıyor.
  - B19.3 **Künye ve eşleme:** K5.1 Müslim künyesinin numarası (Abdülbâkî'nin iç numarası mı), K5.2 Buhârî'nin ilk
    hadisi künyesiz, K14.4 ve K22.1 künyesi olan ("Câmiu's-Sağîr, no: N", "baş tarafı hadis") Risale hadisinin
    rivayeti bağlanmamış, K9.1 Feyzü'l-Kadîr ve Keşfü'l-Hafâ'da şerh içi eşleşmeler (yalnız lemmaya bakılsın),
    K10.3 Arapça Mesnevî'deki hadisler hadis parçası değil.
  - B19.4 **Bağlar ve süzgeç:** K27.2 hadis sunucusunda 51 bağ çözülmüyor (Hadith API numarasının baskıda karşılığı
    yok), K15.4 Osmanlıca ciltlerin bağ üretiminde süzülmesi (araçlarda Tur 16–19'da yapıldı, veride kalan).
  - B19.5 **Hadis dosyasının Risale kısmı** (K21.1, S15'teki kararı değiştirir): çok sözlü maddede yanlış bağ ve
    okuyucu Risale'yi sorduğunda yasak.
  - B19.6 Yalnız Türkçe aktarılan hadislerin kör okumasının sonucu (E7.5, `data/interim/hadis/turkce-okuma/sonuc.md`):
    kullanıcı okur; veritabanına ve araçlara hadisçi görmeden girmez.
  - **Kararlar (kullanıcı, 2026-12-07; "bitirene kadar durma"):** (1) kalıp kuralı a+g, 17 kalıp metinlik liste
    olduğu gibi. (2) Kısa sözde gevşek ölçü denenir, ölçü setinde hata artmaz ve yeni bağların örneklemi temizse
    alınır. (3) `--kayit` önceden onaylı, değişen künye sayısı ölçülenin çok üstüne çıkarsa durulur. (4) Tirmizî'nin
    ve Ebû Dâvûd'un hükmü künyeden önce kesilir, araçta `collector_note` (yalnız kaynağı ayırmış yedi kitap; veri
    metni değişmez). (5) Müslim'in sırası tarik kayıtları sayılmadan, pencereler yeniden ölçülür, kontrol düşerse
    geri. (6) Feyz ve Keşf: eşleme yalnız lemmada, şerhte geçen söz rivayet sayılmaz, yakınında tahric sözü varsa
    ayrı gönderme ("maddenin içinde anılır"; C, ölçülerek). (7) "Câmiu's-Sağîr, no: N" → `feyz/N`, "baş tarafı"
    künyesinde baştaki kısım tutarsa `partly_found`. (8) Aslı Arapça eserlerde yalnız Türkçe tercümenin paralel
    yerindeki nâşir işaretiyle hadis adayı. (9) 51 bağ metin eşleştirmesiyle, tek ve açık aday yoksa bağ yok.
    (10) K21.1 (a) ve (b) birlikte (S15'teki kararı değiştirir). (11) Kör okuma lab'a, kullanıcı sonra okur. (12)
    Testler geçerse master ve `yayin.sh`, beklenmeyen farkta durulur.

**B18 kapandı** (kullanıcının kararı, 2026-12-07; dört alt adım da yayında). Ondan kalanlar B20'nin bilinen
kusurlarında (PLANLAR › B20: DeepSeek turlarına bilinen hatalar, İbn Kesîr'in Sîre'sindeki 13 başlık, Elmalılı'da
birim sınırı kayması);
izlenecekler (K15.3, K8.2 ve B18'in başındaki liste) kararlar dosyasında durur. PLANLAR'daki tarifi:
- B18 **Gece turlarının kararları ve düzeltmeleri** (kullanıcının kararları, 2026-12-03; B16 Tur 4–30'dan). Kararlar
  listesi `data/interim/b16/gece-20261203/kararlar.md` (K-numaraları oradaki maddeler), yayın notları
  `yayin-notlari.md`, araç farkının özeti `data/interim/b16/tur-27/arac-farki.md`. Yalnız izlenecekler (K4.3, K5.3,
  K6.2, K7.2, K7.4, K9.5, K11.2, K12.2, K12.3, K14.1, K14.2, K16.2) plana alınmadı, kararlar dosyasında durur.
  - B18.1 **Gece dalının yayını:** dal master'a alındı (2026-12-03, 7de36c3, 93 commit). Önce kişisel, genel ve tefsir
    veritabanları kurulur (hadis Tur 27'de, klasik Tur 28'de kuruldu); Kurtubî'nin yeni işaretlenen 335 âyeti
    beklenen fark sayılmadan okunur. Gönderim `yayin.sh hadis tefsir klasik` (risale ile hadis, tefsir ve klasik
    veriyle); beklenen farklar `DEPLOY_EXPECT="cite find_ayah find_hadith get_ayah get_hadith get_passage search"`,
    `HADIS_EXPECT="get_hadith get_outline search_hadith"`, tefsirde `find_ayah get_outline get_passage read_section`,
    klasikte `find_ayah`'sız. K9.2 (kaynakçanın hadis satırında 46 yanlış "doğrulanmadı" kalkar) kullanıcının
    onayıyla kalır (2026-12-03).
  - B18.2 **Veri paketi** (kullanıcının kararları, 2026-12-03; tek çatal, B18.1'den sonra). **Kayan eski kimlikler
    her zaman takma adla çözülür** (Risale'de de: eski atıflar kırılmaz). Kimlik değişikliği `--accept-id-changes` ve
    eşleme ister. **Sıra** (kullanıcının kararı, 2026-12-06): önce (C) (kimlik değişmez, Îcî'nin metni başta),
    sonra (A) ve (B) tek kurulumda (vektörler bir kez), en son (D): listeleri oturum daraltır, kullanıcı yalnız
    şüphelileri okur.
    - (A) ve (B) **yayında** (2026-12-06, `de5adf8`, `risale`, `tefsir`, `klasik`; ayrıntı `KAYIT.md` › B18.2 (A) ve (B)): eski
      kimliklerin hepsi takma adla çözülüyor, tahmini eşleme yok.
    - (A) Bölücü açık bir `( … )`, `« … »` içinde ya da iki yanı boşluklu "?"de parça bitirmez; eski parça kimlikleri
      `kimlik_esleme` ile yeni parçalara (A6'nın yolu): K15.1 Mâtürîdî (parçaların ≈%10'u, Kurtubî %1), K24.1 fıkıh
      (Bidâye 146, Reddü'l-Muhtâr 97, Muğnî 125 parça), K23.1 Celâleyn (40 parça).
    - (B) Başlık ağacı, eski bölüm kimliği takma ad: K23.2 Sirâcü'n-Nûr'un "On İkinci ŞuâDenizli müdafaanamesi"
      (başlık "On İkinci Şuâ", alt başlık "Denizli müdafaanamesi"), K25.2 başka esere gönderme düğüm sanılmış
      (`sozler/30/…/soz-28`, `sozler/33/pencere-31/soz-11`, `kastamonu-lahikasi/…/85/sua-05`), K14.3 Mevâhib'in üç
      "kısmı" kardeş seviyeye. İbn Kesîr'in Sîre'sinde cümle sanılan 13 başlık (K13.2, K9.3 b) ayrı, sonra.
    - (C) **Yayında** (2026-12-06, `74fde7d`, `klasik` ve `tefsir-kod`; ayrıntı `KAYIT.md` › B18.2 (C)). Kimlik değişmeden: K6.1 (b) Şerhu'l-Mevâkıf'ın 68 bölümünde Îcî'nin metni paragrafta katman işaretiyle
      (4.932 cümle bugün şârihinki gibi), K9.3 (a) aynı adlı iki Sîre kaynakçada yazarıyla, K10.2 (b) Râzî'nin
      Fâtiha fasıllarına âyetten gösterge (`find_ayah(1,5)` 3 parçalık birime götürüyor, fasıl 1:7'nin içinde).
    - (D) **Yayında** (2026-12-07, `bda621e`, `risale` ve `tefsir`; ayrıntı `KAYIT.md` › B18.2 (D)). K29.1 Elmalılı'nın eşit
      adaylarında dardan genişe seçim, seçilemezse adres yok (921 cümle). K27.1 mecmuanın kopuk kısa paragrafı ana
      cildine taşınır (18) ya da kalıp sözse metniyle kalır (35). Okuma gerekmedi, maddeler kütüphaneyle çözüldü.
      Not: Elmalılı'da birim sınırı bazı yerlerde kaymış (Mâide'nin girişi, `elmalili/11/102-107`). Ayrı iş.
    - İzlenecek: K15.3 Küçük Sözler'in 30 paragrafı, K8.2 Ta'likat'ın bölümsüz açılışı.
  - B18.3 **27 karar** (kullanıcının kararları, 2026-12-06; oturumun önerisi ve gerekçesi
    `data/interim/b16/gece-20261203/b18-kararlar-20261206.md`). **Kod ve veri yapıldı** (2026-12-06, dal
    `worktree-b18-kararlar`; ayrıntı `KAYIT.md` › B18.3): K7.1, K16.1, K22.2, K22.3, K6.3, K18.1, K27.4, K24.2, K13.1,
    K27.3, K4.1, K29.2, K30.2, K12.1, K20.1, K30.1, K7.3, K9.4. Kalanlar:
    - **Yayında** (2026-12-06, `5760d20`: risale, sohbet, hadis, tefsir, klasik). Claude eklentisi yayına girmedi (S4.7: dizinde kabul alana kadar).
    - Karara bağlananlar (kullanıcı, 2026-12-06): K29.3 uygulanmaz (sayım: 22 uyarının 19'u düşerdi, en az 4'ü
      yerinde). K20.1'in listesi okundu (lab › `b18-k20-1-zeyl-listesi.html`): gönderme yalnız "zeyli olduğu asıl
      yer", yer tutucu göndermez (a), "X'in N'inci Y'si" X'in içindeki Y'ye ya da hiçbir yere (b), Emirdağ 50 ve
      Şualar'daki zeyl bugünkü gibi (c, d). Birinci Söz'deki "havâle" göndermesi (`lemalar/14`) kalır. K24.2'nin
      sonradan eklenenler listesi bırakıldı (yalnız telif künyesini etkiler; görülürse tek tek düzeltilir).
    - K11.1 kod istemedi: kelime başı notu 2026-11-26'dan beri var, model uymadı; DeepSeek turlarına.
    - Yapılmayanlar: K26.1 (bırakıldı). Talimat değişmez: K4.2'de 7. maddenin kişiye uygulama yasağı kalır (ölçü:
      hükmü kitabın sözü olarak vermek serbest, okumadan, hafızadan vermek değil). DeepSeek turlarına bilinen hata
      olarak: K4.2, K20.2, K8.1, K13.3, K10.1, K29.4, K11.1, K7.3'ün damga kısmı.
  - B18.4 Tur 3'ten kalan C7: Fihrist'in özet satırları. **Yayında** (2026-12-06, `3c13bf5`, `risale-kod`): fihrist cümlesi asıl bölümü
    gösterir (`index_of`, `index_note`; arama, anlamsal arama, `find_sentence`, `get_passage`, `read_section`, `cite`
    not düşer ama durmaz). 624 fihrist düğümünden 512'si tam bölümüne, 111'i üst bölümüne, 1'i hiçbir yere (birebir
    karşılığı yok, tahmin edilmez). Fihristelerin yazarı karışık, `authority` verilmez (kullanıcının kararı).

**S13.20 İngilizce arayüz yayında** (2026-12-13, `4b29195`; kullanıcı onayladı: `yayin.sh site`, sohbet hedefi
`dil.py` yeni olduğu için durdu, `risale-kod` ile gitti, araç çıktısında 97 çağrıda fark yok). Canlıda denetlendi:
`/en/` İngilizce ve çerezi koyuyor, çerezi İngilizce okuyucu kökten `/en/`'e gidiyor, `en/about`, `en/privacy`,
`ayinedar.org/en/library.html` açılıyor. Kullanıcının
kararı: yalnız İngilizce (Arapçası E8'in yanında), İngilizce sayfaya Türkçedeki gibi örnek sorular (≈50).
- Dil seçimi `dil.py` (bağlam değişkeni, `LangMiddleware`): `X-Dil` başlığı, `{önek}en/`, `?dil=`, `dil` çerezi
  (1 yıl, yalnız dil). Çerezi İngilizce okuyucu kökten `en/`'e gönderilir. Şablonlarda `⟦Türkçe|English⟧`.
- Dile bağlananlar: sohbet sayfası (`sohbet.html`, `sohbet.js` `L()`), hesap sayfaları ve kod e-postası, durum
  satırları, cevabın ekleri ve yer listeleri, hata ve hak iletileri, kip ve kütüphane adları (iç anahtar Türkçe),
  paylaşımın `og:locale`'i. Dili belli olmayan soru sayfanın dilinde (`page_language`, talimatın tek cümlesi; MCP
  talimatı değişmedi). Arapçanın tercümesi İngilizce sayfada İngilizceye (`SYSTEM_EN`, önbellekte "t1-en").
  Yönlendiricide dar İngilizce kalıplar, ölçü setine 10 İngilizce soru (Türkçe setin sonucu aynı).
- Örnek sorular: Risale modu 37, genel sayfa 70 İngilizce soru, Türkçe kategorilerle. İngilizce örnek konuşma yok
  (gerçek cevaptan alınacak): o yokken İngilizce sayfada örnek ve rehber gizli (`data-ornek="0"`).
- Belgeler: `en/about` taslağı (Hakkında'nın çevirisi, bildirgenin maddesi Türkçe aslıyla ve "our translation"
  damgasıyla), iki gizlilik sayfasına dil çerezi (`POLICY_DATE` 13 Aralık 2026).
- Site: `site-ayinedar/en/library.html` (`library_page(en=True)`, eser ve kişi adları aynen), İngilizce menü ve alt
  bilgide Library, İngilizce sayı kartları onun bölümlerine bağlı, İngilizce sayfaların sohbet bağlantıları
  `chat.ayinedar.org/en/`.
- Denetim: testlerin tamamı 1166 geçti; `test_dil.py` İngilizce sayfada Türkçe kelime kalmadığını, sunucu
  metinlerini ve belgeleri denetler. Yerelde (`serve --dev`, sahte anahtarla) İngilizce sayfa, Ayarlar › Dil,
  Türkçeye dönüş, ilerleme satırı ve hata iletisi tarayıcıda görüldü, konsolda hata yok.

**S13.20 tarama: İngilizce sayfada kalan Türkçe yerler** (2026-12-13, dal `worktree-s13-20-ornek`, `c48404e`,
`897e6d5`; yayında değil). Bir alt ajan okuyucuya giden metinleri taradı, ≈20 yer buldu.
- Hata (iki dilde, S13.20'nin getirdiği): `sohbet.js`'te "Yükleniyor…" tek tırnakta kaldığı için panelde ve paylaşılan
  bağlantılar listesinde `${L(…)}` kodu görünüyordu. Test: tek tırnakta `${` yok.
- İngilizce cevapta öbür kütüphanelerin kaynak satırları Türkçe geliyordu ("cilt bilinmiyor"): cevabın dili denetimden
  sonra belirleniyordu, artık önce. Kaynaklar panelinde kütüphane adları, Kur'ân'ın adı, kaynak ve meal etiketi,
  Risale cümlesinin âyet ve hadis satırları (`cite_dili.embedded_line`) sayfanın dilinde. Parça etiketinde İngilizce
  aralık ikileniyordu ("3 sentences beginning 3 sentences beginning"), birim de (parça) korunuyor.
- Kalanlar: geri bildirim kutusu, "Silinsin mi?", "Metin yok", iki ilerleme satırı, Google hesabının parola iletisi,
  iki API hatası, paylaşım başlığı. Paylaşılan turda ve örnekte cevabın dili saklanıyor (İngilizce cevabın başlığı
  "Sources"). İngilizce paylaşım kartı `paylasim-en.jpg` (`scripts/paylasim-ayinedar.py sohbet-en`). Manifest adresi ve
  `start_url` dile göre. `en-privacy` ve `en-terms` İngilizce düğme adlarıyla. Tercümenin sayfanın diline yapıldığı da
  yazılı.
- Talimat (sohbetin kendi talimatı, MCP değil): Türkçe olmayan cevapta Türkçe alıntının ardından damgalı tercüme
  ("AI translation:"). Kendi yorumunun örneğine İngilizce karşılık eklendi: ilk örnek cevapta "Bence the picture…"
  diye sızmıştı (o cevap atıldı, düzeltilmedi).
- Örnek: `ornek-konusma-genel-en.json`, `SOHBET_GENEL=1 sohbet ornek --dil en --soru "How does a person strengthen
  their faith?" --kutuphane tefsir,hadis,klasik` (DeepSeek, 16 araç, 72 sn, denetimde düşen alıntı yok). Gerçek
  cevaptır, düzeltilmedi.
- Bırakılanlar: âyet atfı "Bakara Sûresi, 2:255" biçiminde kalıyor (atıf biçimi). Çevrimdışı sayfa service worker'ın
  ilk kurulduğu dilde kalıyor (etkisi küçük). Çatının paylaşım kartı tek dilli.
- Denetim: testlerin tamamı 1169 geçti. Yerelde İngilizce sayfada örnek konuşma, Kaynaklar paneli ve metin paneli
  tarayıcıda görüldü. Panelin hadis satırı "(not verified)" diyor.
- Yayında (2026-12-13, kullanıcı onayladı, `yayin.sh sohbet`, `b617919`). Canlıda `/en/`'de örnek konuşma, İngilizce
  paylaşım resmi ve manifest görüldü.

**S13.20: dil tarayıcıdan** (2026-12-13, `a0d8b8a`; kullanıcının isteği: "temadaki gibi tarayıcıdan bakarak dili
seçsin… Ayarlarda hala değiştirilebilsin"). Çerez yoksa dil tarayıcının `Accept-Language`'ından: en yüksek ağırlıklı
dil Türkçe ise Türkçe, başka her dilse İngilizce, başlık yoksa Türkçe. Ayrıntı `dil.py` başında.
- Ayarlar › Dil temanın seçimleri gibi: "Tarayıcıya göre · Türkçe · English". "Tarayıcıya göre" (`?dil=oto`) çerezi
  siler, öbürleri çereze yazar. `/en/` adresi çereze yalnız tarayıcının dilinden farklıysa yazılır (tarayıcısı İngilizce
  olan otomatikte kalır, Türkçe çerezi varsa silinir).
- Arama motoru botlarında tarayıcının dili sayılmaz: kök adres Türkçe dizine girer (Bing `Accept-Language: en`
  gönderebiliyor). Sayfa yanıtları `Vary: Accept-Language, Cookie` taşır. Manifest dili `?l=en` ile (`?dil=` çerez
  yazıp okuyucuyu otomatikten çıkarırdı).
- Gizlilik sayfaları: dil tarayıcının her istekte gönderdiği ayardan seçilir, bu ayar saklanmaz.
- Denetim: testlerin tamamı 1172 geçti. Yerelde Almanca tarayıcı kökten `/en/`'e gitti (çerezsiz), Türkçe ve başlıksız
  Türkçe açıldı, Googlebot Türkçe gördü. Ayarlar'daki düğmeler tarayıcıda görüldü.

**S13.20: İngilizce kaynakçada eser ve bölüm adları** (2026-12-14; kullanıcının kararları, 2026-12-13: Risale'nin
adları yayımlanmış tercümeden, klasik eserlerde eser adı İngilizce ve başlık Arapça, kapsam sohbet ve dört eklentinin
`cite(language=en)`'i). K12.1/B18'in "eser ve bölüm adları özel addır, çevrilmez" kararı İngilizce için değişti.
Ad uydurulmaz, karşılığı bulunmayan ad aslıyla kalır. Ayrıntı `ingilizce_adlar.py` ve `cite_dili.py` başında.
- Risale: Şükran Vahide'nin tercümesi (Sözler Neşriyat; risaleoku'nun 11 İngilizce cildi indirildi, izin 2026-11-23'te
  bütün tercümeleri kapsıyor). Türkçe başlık ağacıyla İngilizce cildin başlıkları sıralı hizalanır. Numaralı başlık
  numara ve tür tutarsa eşlenir (`TYPES`: Mertebe = degree, level…). Tür şartı olmadan ilk denemede hizalama kayıyordu:
  Âyetü'l-Kübrâ'nın Mertebe'leri Yedinci Şuâ'nın mukaddimesindeki "First Matter"lara gidiyordu. Konu adlı başlıklar
  metindeki tek geçişli Arapça ibare ya da özel adla eşlenir. Tercümede bulunmayan "sıra + tür" başlıklar tercümenin
  o tür için kullandığı sözle kurulur ("Second Station"). Mecmualar ana cildin adını alır.
- Kapsam: Sözler 687 bölümden 566'sı, Mektubat 584/677, Lem'alar 580/740, Şuâlar 409/849. `en_tarihce`
  Tarihçe-i Hayat'ın tercümesi değil, Vahide'nin kendi yazdığı biyografidir: eşlenmedi. "Emirdağ Letters" seçmedir:
  seçilmeyen mektuplar Türkçe. Tercümesi olmayan eserlerin adı (Mesnevî-i Nuriye, Barla Lâhikası…) aslıyla. Raporlar
  `data/interim/ingilizce_adlar/<eser>.md`.
- Klasik eserler, tefsirler, hadis kitapları: ad ve yazar sunucu talimatlarının İngilizce yazımıyla
  (`books/eser_adlari_en.json`, elle). Bölüm başlıkları Arapça kalır. Tefsirin sûre bölümü ve âyet alt satırları
  "Sura al-Ra'd, 13:28" (`quran.SURA_NAMES_EN`). Sohbetin Kur'ân satırı da İngilizce sayfada bu biçimde.
- Mütercim ve yayınevi: Vahide'nin adı kullanıldıysa kaynakçanın sonuna bir satır ("English section titles: Şükran
  Vahide's translation (Sözler Neşriyat)"). Sohbetin Kaynaklar listesinin altında da bu satır var.
- Sohbet: Kaynaklar listesi, bölüm kaynağı ve metin panelinin başındaki yol İngilizce sayfada İngilizce.
- Türkçe çıktı bayt bayt aynı, MCP talimatı değişmedi. Araç çıktısı kaydının çağrı setinde İngilizce `cite` yok:
  yayında beklenen fark çıkmamalı.
- Denetim: testlerin tamamı 1179 geçti (yeni `tests/test_ingilizce_adlar.py`).

**S13.20: İngilizce sayfada Risale'nin Türkçesi de çevrilir** (2026-12-14; kullanıcının isteği: "sohbet edilen dil
türkçe değilse risale-i nur alıntılarına da diğer kaynaklara olduğu gibi yapay zeka tercümesi eklensin").
- Cevabın içinde bu zaten oluyor: Türkçe olmayan cevapta Türkçe alıntının ardından "AI translation:" satırı talimatta
  (S13.20 taraması, yayında `b617919`). Yerelde iki İngilizce soruda bütün Türkçe alıntılar tercümeli geldi.
- Eksik Kaynaklar panelindeydi. "Translate" yalnız Arapça cümlelerde çıkıyordu. Şimdi İngilizce sayfada panelin her
  cümlesi çevrilebilir (`tercume.translatable`): Risale'nin Türkçesi, Elmalılı. Seçimde Türkçe cümle varsa istem
  `SYSTEM_EN_TURKISH`: Risale'nin dili, içindeki Arapça yerinde ve yalnız alıntılandığı kadar, yayımlanmış tercüme
  ezberden yazılmaz. Önbellek, damga, günlük hak ve not aynı. Türkçe sayfa değişmedi (yalnız Arapça).
- Rehberin İngilizce adımı ve iki gizlilik sayfası: İngilizce sayfada Türkçe cümlelerin metni de çeviri için
  Anthropic'e gider.
- `tercume cevir … --dil en` terminalden İngilizce tercüme. Sözler › Onbirinci Pencere'nin 4 cümlesi Haiku ile
  1,7 sn, ≈0,0002 $.
- Denetim: testlerin tamamı 1180 geçti.

**S13.20: sitelerde de dil tarayıcıdan** (2026-12-14; kullanıcının isteği: "bu dili tarayıcıdan alma işini bütün
sayfaların yapmasını istiyorum"). Ayrıntı `scripts/site-uret.py` › `lang_redirect`.
- Siteler statik olduğu için seçim sayfanın başında yapılıyor. İngilizce karşılığı olan Türkçe sayfaya
  (`connect.ayinedar.org`/`risalemcp.com`'un 11 sayfası, çatının ana sayfası, kütüphane, gizlilik, şartlar) temanın
  satırının ardına bir satır yazılıyor. Okuyucu dil seçmediyse ve tarayıcının ilk dili Türkçe değilse `hreflang`
  karşılığına gidiyor, adresin sorgusu ve `#` kısmı korunuyor. İngilizce sayfalar yönlendirmiyor (sohbetteki gibi
  `/en/` her zaman İngilizce). Botlar yönlendirilmiyor.
- Karşılığı olmayan sayfa yönlendirmiyor: Yenilikler, Çalışmalar, çatının belgeleri ve 404 (bunların `hreflang`'ı
  yalnız İngilizce ana sayfayı gösteriyordu, okuyucu içeriği kaybederdi). Okuma platformu ve masa yalnız Türkçe.
- TR/EN düğmesi seçimi `localStorage.dil`'e yazıyor (`site.js`). Sohbetin seçimi ayrı (kendi çerezi).
  `ASSET_VERSION` 22. Dört gizlilik sayfasına bir cümle: dil tarayıcının ayarından, düğmenin seçimi yalnız tarayıcıda.
- Denetim: satır `node`'da dokuz durumla denendi (Türkçe, Almanca, İngilizce, dil bilgisi yok, iki seçim, Googlebot).
  `tests/test_site_uret.py` hangi sayfaların satır taşıdığını kilitliyor.

**S13.20: İngilizce örnek konuşma yeniden, kapsam notu İngilizce, araç kaydında İngilizce `cite`** (2026-12-14;
kullanıcının isteği).
- Örnek: `ornek-konusma-genel-en.json` aynı soru ve ayarlarla yeniden alındı (`SOHBET_GENEL=1 sohbet ornek --dil en
  --soru "How does a person strengthen their faith?" --kutuphane tefsir,hadis,klasik`). Eskisinin Kaynaklar'ı İngilizce
  adlardan önceki biçimdeydi ("Enfâl Sûresi, 8:2"). Üç deneme yapıldı:
  - İlki, kapsam notunun ("The reading this answer rests on") yollarının Türkçe kaldığını gösterdi. Bu ek kodundu,
    düzeltildi (`scope_note` İngilizce sayfada `checker.localize` ile).
  - İkincisini komut reddetti (2 doğrulanmamış alıntı).
  - Üçüncüsü yerinde: DeepSeek, 14 araç, 66 sn, denetimde düşen ya da doğrulanmamış alıntı yok. Gerçek cevaptır,
    düzeltilmedi.
- Araç çıktısı kaydı: dört profilin setine `cite_en` (`language: "en"`) eklendi. Risale'de Vahide adlı bölümler,
  âyet ve hadis satırı taşıyan cümle ve İngilizce adı olmayan Mesnevî-i Nuriye var. Hadis, tefsir ve klasikte
  İngilizce eser adları var. Son yayın kayıtlarıyla karşılaştırınca dört profilde de tek fark yeni çağrı ("yalnız
  sonrakinde"). Tefsir ve klasikte bölüm adları Arapça kalıyor, bu bilinen durum kayda geçti.
- Denetim: testlerin tamamı 1183 geçti (yeni `test_scope_note_paths_in_english`).

**S13.20: sohbetle sitelerin dil seçimi ortak** (2026-12-14; kullanıcının kararı: "birleştir"). Ayrıntı `dil.py`
başında.
- Seçim tek bir `dil` çerezinde, `ayinedar.org` altında alan adının tamamında (`Domain=ayinedar.org; Path=/`).
  Sohbetin Ayarlar › Dil'i ve sitelerin TR/EN düğmesi ona yazar, sitelerin başındaki satır onu okur. "Tarayıcıya
  göre" her yerde siler. Örnek: yurt dışındaki Türk okuyucu ana sayfada "TR"ye basınca sohbet de Türkçe açılır.
- Sohbetin eski, yalnız kendine ait çerezi her yazışta siliniyor. Çerezi olan okuyucunun sayfa yanıtında çerez ortak
  biçimde yeniden yazılıyor (aynı adlı iki çerez kalmasın, tarayıcının hangisini önce göndereceği belli değil).
- `risalemcp.com` ayrı alan adı: orada çerez yalnız o sitenin. Yerel geliştirmede sohbetin çerezi eskisi gibi.
- Gizlilik sayfaları: sitelerin "çerez yok" cümleleri "çerez yalnız dil seçimi için" oldu (çatının ve eklenti
  tanıtımının ikişer sayfası, açıklama ve Open Graph dahil). Sohbetin iki sayfası çerezin ortak olduğunu söylüyor.
  `ASSET_VERSION` 23.
- Denetim: testlerin tamamı 1181 geçti (yeni `test_language_cookie_shared_with_ayinedar_sites`). Sitenin satırı
  `node`'da yedi çerez durumuyla denendi.

**B20 kapandı** (2026-12-13, kullanıcının kararı: önceki turlarla sunucu tarafındaki hatalar çok azaldı). Tur 1–2'de
50 cevapta yanlış bilgi çıkmamıştı, "Yön" (2026-12-11) cevapların geliştirilmesini arka plana almıştı. Yeni tur
gerekirse açılır. Turlardan bağımsız iki veri hatası "Sonra"ya ayrı madde oldu (İbn Kesîr'in Sîre'sindeki 13 başlık,
Elmalılı'da birim sınırı kayması). Sınanacak bilinen hatalar kullanımdan öğrenmeye bırakıldı (👎 ya da geri
bildirimde çıkarsa o an düzeltilir), K1.1 zaten D18'de. PLANLAR'daki maddenin kapanıştaki hâli:

- B20 **DeepSeek ile okuma turları** (kullanıcının kararları, 2026-12-06 ve 2026-12-07): B16'nın gece düzeni,
  yalnız sohbet yolu (`sohbet dene`, DeepSeek V4.1 Flash), her turda 5 konuşma × 5 soru. Sorular
  `tests/golden/b20_turlar.json`, dosyalar `data/interim/b20/tur-0N/`, kararlar `data/interim/b20/gece-20261207/kararlar.md`.
  - **Tur 1 ve 2 bitti** (2026-12-07, yayında `61d84a4`; ayrıntı `KAYIT.md` › B20): 50 cevap, yanlış bilgi yok;
    K2.1 ve K2.2 yapıldı, K1.1 D18'e. Sonraki turlar kullanıcı isteyince.
  - **Bilinen kusurlar** (B18'den kalanlar, kullanıcının kararı 2026-12-07; K-numaraları
    `data/interim/b16/gece-20261203/kararlar.md`'deki maddeler):
    - (1) Turlarda sınanacak bilinen hatalar (B18.3'ten): K4.2 eklentinin fıkıhta kaynaksız hükmü, K20.2 bağın
      gücünün müellifin sözüne hüküm diye kullanılması, K8.1 cevap dilinin kayması, K13.3 ve K10.1 müellifin olmayan
      metnin (talebe mektubu, Tarihçe'nin anlatımı) ona mal edilmesi, K29.4 Vakıf mealinin kaynağında çift tırnak
      (2:154, 4:78, 7:155), K11.1 "Cevşen" aramasında kelime başı, K7.3'ün damga kısmı.
    - (2) İbn Kesîr'in Sîre'sinde cümle sanılan 13 başlık (K13.2, K9.3 b; B18.2'den ayrılmıştı): `sire-ibn-kesir/56`'da
      önceki paragrafın cümlesi başlık olmuş, Hudeybiye'nin 380 parçası onun altında; Uhud gibi büyük bölümler
      başlıksız. Başlık ağacı değişir, eski kimlikler takma adla.
    - (3) Elmalılı'da birim sınırı kayması (B18.2 (D)'de görüldü): bazı yerlerde birimin âyet aralığı kaymış
      (Mâide'nin girişi, `elmalili/11/102-107`); yaygınlığı sayılmadı.
    - (4) B19 bitince turlar onun düzeltmelerini sınar, özellikle hadis soruları (B19.2 Tirmizî'nin hükmü bir
      cevapta ters okunmuştu, B19.5 hadis dosyasının Risale kısmı). B19 ayrı iş olarak kalır (kullanıcının kararı,
      2026-12-07).

**B20: DeepSeek ile okuma turları, Tur 1 ve 2; K2.1 ve K2.2** (2026-12-07, dal `gece-20261207`). B16'nın gece
düzeni, yalnız sohbet yolu (`sohbet dene`, DeepSeek V4.1 Flash), her turda 5 konuşma × 5 soru, bolca takip sorusu.
Sorular `tests/golden/b20_turlar.json`, konuşmalar `tests/golden/sohbet_konusmalar/b20-tur-0N.txt`, dosyalar
`data/interim/b20/tur-0N/` (`bulgular.md`, `once-sonra.md`), kararlar `data/interim/b20/gece-20261207/kararlar.md`.
Kullanıcının isteğiyle Tur 2'den sonra duruldu, DeepSeek birlikte değerlendirildi.
- **Gece izni.** Tur 1'in çatalı gece boyu (≈7 saat) bir izin isteğinde bekledi: arka plan işinin worktree'si
  ortak `data/`'ya (bağlantıyla) yazmak için izin istiyordu. Kullanıcı ayarlarına `additionalDirectories` eklendi.
  Gözetimsiz işten önce izin isteyecek adımlar önceden denenir.
- **Değerlendirme.** 50 cevap, ortalama 39 sn, 6,7 araç çağrısı (≈4 okuma), 5 denetlenemeyen alıntı, toplam 0,171 $,
  yanlış bilgi yok. Zayıf yanlar: "evet ya da hayır de" baskısında hüküm kelimesiyle başlamak (K1.1, hadiste ve
  kelâmda, fıkıhta değil) ve ince Arapça okuma kaymaları. **K1.1 D18'e** (kullanıcının kararı: hüküm meselesiyle
  birlikte konuşulacak).
- **Kendiliğinden düzeltilenler** (sohbet, atıf denetimi, hata iletileri): ayraçsız kimliğin Türkçe eki,
  Arapçanın Türkçe kelimeye bitişik yazıldığı yerde alıntı denetimi, kısa cümleyle başlayan ve 8 cümleyi aşan
  aralıktaki alıntı, bilinmeyen alt bölüm ve eser kimliği iletileri (en yakın bölüm, başka kütüphanenin eseri,
  tefsirde âyeti kapsayan birim), tek ayraçla kapanan işaret, öbür kütüphanenin alıntısının en kısa pencerede
  aranması, harekesiz kaynaktan alıntıya modelin eklediği hareke, hâşiye yolu atlanmış işaret, tek işaretli blokta
  ayrı tırnaklı paragraflar.
- **K2.2 açılış âyeti** (kullanıcının kararı). Bölümün ilk paragrafı yalnız besmeleyse açılışa ikinci paragraf
  bakılır (`ayah_links._only_besmele`). On Altıncı Söz artık Yâsîn 36:82'ye güçlü `acilis` bağıyla bağlı. Genelde 127
  yeni bağ, kalkan yok (Sözler 34, Sözler Osmanlıca 15, Mektubat 14, Nur'un İlk Kapısı 12, Lem'alar 11…). Yenilerin
  arasında kalıp âyetler var (Fâtiha 1:2 üç, İsrâ 17:44 üç, Rahmân 55:1 iki). Eski kural da bunları mektup dışında
  açılış sayıyordu, tutarlı. Kullanıcının denetim kararlarıyla çakışma yok.
- **K2.1 fıkıhta bâbın metni** (kullanıcının kararı). Baskıda yeni bâbın metni sayfa üstünde, Şâmile'nin başlığından
  önce geliyor. "فصل في أحكام صلاة السفر (سن) …" satırı önceki bölümün metnine düşüyordu. Başlık açılırken önceki
  bölümün metin katmanının son 5 satırından biri tür kelimesiyle (كتاب, باب, فصل) başlıyor ve başlığın kelimelerini ilk
  12 kelimesinde taşıyorsa, o satır ve ardındakiler yeni bölüme geçer (`klasik_fikih._Book._carry`). Reddü'l-Muhtâr
  157, Desûkî 15, Fethu'l-Muîn 4, Merâkı'l-Felâh 2 bâb. Kararda sayılan Delâilü'l-İ'câz (2), Miftâh (1) ve
  Keşşâfü'l-Kınâ' (1) başka ayrıştırıcıdadır, durumları da farklı (Delâil'de "فصل" satırı numaralı parçanın sonunda),
  dokunulmadı.
- **Kimlikler** (`b20-k21`). Eşleyici ileri taşınan satır öbeğini kaçırıyordu: Reddü'l-Muhtâr'ın 64.615 eski
  cümlesinin 59.261'i yaklaşık kalıyordu. `kimlik_esleme.build_map` artık her boşlukta sonraki 300 eski cümleden
  20 harften uzun olanlara bakar, yerinden taşınmış ve metinde tek geçen cümleyi yeni yerine bağlar, imleci
  oynatmaz. Kısa sözler ("اه.") sayılmaz, yoksa imleç takılıp her şey yedek yola düşüyordu. Sonuç: yaklaşık 17
  (Reddü'l-Muhtâr'da yalnız başına duran ve kitapta tekrar eden başlık satırları, "كتاب الصلاة" gibi, eski bölümün
  şerhinin başına çözülür), Fethu'l-Muîn 1, öbürleri 0. Taşınan cümle Reddü'l-Muhtâr 4.264, Desûkî 329, Fethu'l-Muîn
  46, Merâkı'l-Felâh 11. Metin katmanını yitiren 14 bölümün `…/metin` ve `…/serh` düğümleri takma adla (28).
  Eski kimliğin notu artık eşlemenin kendi tarihini ve sebebini söyler (`library.RENUMBERED`: B18.2 ve K2.1
  eşlemeleri A6'nın "uzun noktasız cümleler bölündü" sebebini veriyordu).
- **Kurulum.** `build_db` genel (âyet ilişkisi 1088, 433 güçlü, kimlik farkı yok), tefsir (fark yok), klasik ve
  kisisel `--accept-id-changes` (363 cümle silindi ve eklendi, 4.305 cümlenin metni değişti, 28 bölüm takma adla, 5
  bölüm eklendi). 6.226 vektör (0,43 M token), klasik ihracı. Testler 1114 geçti.
- **Yayın** (2026-12-07 10.13–10.19, `61d84a4`, `yayin.sh risale tefsir klasik`): beklenmeyen fark yok (beklenen
  risalede `cite find_ayah get_ayah get_outline read_section`, tefsir ve klasikte `cite find_ayah get_outline
  list_works`). Hadis kaydında fark yoktu, gönderilmedi.

**B18.2 (D): Elmalılı'nın eşit adayları (K29.1) ve mecmuanın kopuk kısa paragrafı (K27.1)** (2026-12-06/07, dal
`worktree-b18-kararlar`). Okuma listesi kullanıcıya verilmişti. Kullanıcı başka bir Claude'a okutup cevabını getirdi
("bunlar senin çözebileceğin şeylerdi"). Maddeler kütüphaneyle tek tek çözüldü, okuma geri alındı.
- **K29.1 Elmalılı.** Şerhin andığı kısa söz sûrede birden çok âyette geçince eskiden en büyük âyet numarası
  seçiliyordu. Yeni sıra dardan genişe: önündeki "34." numarası, şerhin işlediği âyet (metindeki son numara,
  paragrafın ortasında da), aynı paragrafta çözülmüş adresler, birimin âyetleri (yalnız birebir eşleşme ve en az 5
  harf). Tek aday varsa o, yoksa adres verilmez. Önceki âyet bloğu denendi, örneklemde yarısında yanlış seçti,
  bırakıldı. Birimin âyetleri yalnız sûrede eşik geçilince adaya eklenir, yoksa A'râf 7:43 Zuhruf 43:71'e
  dönüyordu. Kelime-i tevhid ("االهااالله" diye çözülür, iskeleti beş harf) başka âyetlerin içinde rastlantıyla
  geçiyordu (37 kez, İhlâs'a 6, Bakara 2:256'ya 3). Artık yalnız âyet olarak geçtiği sûrelerde (Sâffât, Muhammed)
  adreslenir (`NOT_VERSE`). Öbür Claude'un "ة/ت karışıyor" teşhisi doğrulanmadı (çözme tablosu ة yerine ه
  veriyor). 45 maddelik ölçüt: 38'i doğru ya da doğru biçimde adressiz, 5'i adressiz (doğrusu belli: 18:65, 12:87,
  25:4, 5:110), 1'i tartışmalı (Mülk 67:16/17, söz ikisinde de geçiyor). Bütün eserde 921 cümle değişti: 765 adres
  değişti, 265 adres kalktı. İşaret "[Arapça: çözülemedi]" kaldı, talimat değişmedi. Ayrı iş olarak not:
  birim sınırı bazı yerlerde kaymış (Mâide'nin giriş düğümünde 5:1–3'ün şerhi, `elmalili/11/102-107`'de Yûsuf'un
  metni).
- **K27.1 mecmua.** Bölümü bir ana cilde giden mecmuada (en az üç paragraf) kısa paragraf (en çok 12 kelime) tek
  başına başka esere eşlenmişse:
  - Önce bölümün ana cildinde, komşu eşlemelerin yakınında aranır. Karşılaştırma boşluksuz ve Arapça elifsiz
    yapılır ("خداست" / "خدا است"). Paragrafın tamamı, başı ya da sonuysa oraya taşınır.
  - Ana ciltte bölüm başlığıysa (Münazarat'ın soruları) bağ çözülür.
  - Ana ciltlerde birden çok yerde geçiyorsa (kalıp söz: besmele, "باسمه سبحانه", mektup girişi) bağ çözülür,
    metniyle mecmuada kalır.
  - Tek yerde geçiyorsa bağı kalır.

  Sonuç: 18 paragraf taşındı, 35 paragraf metniyle kaldı (11'i yerel derlemelerde). Altı tartışmalı yerden ikisinde
  öbür Claude'dan ayrılındı. Tulûat'ın "elzemdir"i iki ana ciltte "gerektir" diye geçiyor, mecmuanın kendi lafzı
  kalsın diye çözüldü. Sikke'nin 7. Sebebi Barla Lâhikası'ndan Mektubat 28'e taşındı, bölümün ana cildi orası.
- **Kimlikler.** Bağı çözülen paragraf mecmuada cümle kazanır, aynı bölümün sonraki cümle numaraları kayar
  (Asâr-ı Bediiyye 510, Sirâcü'n-Nûr 268, öbürleri 3–32). Eşleme `b18-2-d` (`--zincir`). Elmalılı'da kimlik
  kaymadı.
- **Kurulum.** `build_db --accept-id-changes` genel (9 cümle silindi, 806 metni değişti, 36 eklendi), tefsir
  (921), kisisel. 26.463 vektör (1,74 M token). Araç çıktısındaki farklar beklenen: `cite`'ın sürümü, mecmuaların
  cümle sayıları, Zülfikâr Hâtime'nin "باسمه سبحانه"sı kendi metninde.
- **Yayın** (2026-12-07 00.55 ve 01.00, `bda621e`, `yayin.sh risale tefsir`): beklenmeyen fark yok (beklenen
  `cite list_works get_outline read_section risale://works`, tefsirde `cite`).

**B18.2 (A) ve (B): parça bölücüsü ve başlık ağacı, eski kimlikler takma ad** (2026-12-06, dal
`worktree-b18-kararlar`; tek kurulum, vektörler bir kez). (C) yayında (2026-12-06, `74fde7d`, `klasik` ve
`tefsir-kod`, beklenmeyen fark yok).
- **(A) Parça bölücüsü** (`sentences.split(parts=True)`, yalnız `unit: parca` eserler; Risale'nin cümle kuralı
  değişmedi). Eşli `( … )` ve `« … »` içinde parça bitmez (her derinlikte, 500 karakteri aşmayan çift), iki yanı
  boşluklu ve önünde Arapça harf olan "?" (Celâleyn'in kayıp işareti) parça bitirmez. Kararda Mâtürîdî için ≈%10
  yazıyordu: kapanmayan ayraçların çoğu âyet numarasıyla biten alıntılardı ("… (42)"), bölme hatası değil. Âyet
  numarası ayraç sayılmaz, eşi olmayan açılış bölmeyi durdurmaz. Kurtubî'de baskı kapanışı çoğu yerde ters yazmış
  ("(."), bir yerde 92 parça birleşiyordu: 500 karakter sınırı bundan. Sonuç (silinen parça, değişen bölüm):
  Mâtürîdî 2.114 (771), Taberî 666 (296), Kurtubî 528 (305), Âlûsî 325 (222), Keşşâfü'l-Kınâ 254 (166), Bidâye 217
  (90), Muğnî 172 (79), Reddü'l-Muhtâr 128 (72), Râzî 126 (69), Bahr 90 (60), Bursevî 83 (28), Keşşâf 82 (51),
  Celâleyn 40 (24), öbür yedi eser 1–32. Rastgele örneklerde birleşenler ". . ." ya da nokta taşıyan âyet ve hadis
  alıntıları.
- **(B) Başlık ağacı.** K25.2: erisale'de satır başındaki etiket başka esere göndermeyse düğüm açmaz (etiket
  kesme ya da kapanış tırnağıyla bitip küçük harfle sürüyorsa: "Yirmisekizinci Söz’ün …", "“Onbirinci Söz”de …";
  virgülle bitip ana birim türüyse: "Beşinci Şuâ, – …"). Virgül kuralı önce bütün türlerde denendi, gerçek
  etiketleri de ("Üçüncü Dal, …", "Üçüncü Nokta, …", "Birinci cümle, …") kaldırdı: ana birimlerle (Söz, Mektub,
  Lem'a, Şuâ) sınırlandı. Bütün erisale eserlerinde yalnız hedefteki üç düğüm kalktı. K23.2: Sirâcü'n-Nûr'un
  fihrist satırı "On İkinci ŞuâDenizli müdafaanamesi" başlık ve alt başlık olarak ayrıldı (`risaleoku_app.TOC_FIXES`),
  kimlik `siracun-nur/sua-12`. K14.3: Mevâhib'de "وأما القسم الثانى/الثالث" ön ekiyle "القسم الأول"in çocuğu
  sanılıyordu, kardeş oldu (`mevahib/5/1/11`, `/12`, "حديث القصعة" `/12/1`).
- **Eski kimlikler.** `kimlik_esleme kur … --dugum --zincir` (eşlemeler `b18-2-risale`, `b18-2-klasik`,
  `b18-2-tefsir`): eski cümle ve parçaların hepsi metinden bulundu (tefsirde 71.107, klasikte 24.836, Risale'de 529
  tek cümleye; tahmini eşleme yalnız artık başlık olan "On İkinci Şuâ" satırı). Zincir: A6 ve B16'nın eski `c`
  kimlikleri yeni parçalara bağlandı (Mâtürîdî 27.630, Kurtubî 12.214…). Bölüm takma adı Risale'de 17 (Sirâcü'n-Nûr
  14), Mevâhib'de 3. `build` artık her eserde `<eser>.dugumler.json` okur (önce yalnız İhyâ). Cümlesi olmayan bölümler
  (Sirâcü'n-Nûr'da ana cilde eşlenmiş paragraflar) eşlemede düşüyordu: üst bölümün yeni yolu altında aynı ad, yoksa
  üst bölüm (`kimlik_esleme.build_node_aliases`). Mecmualar (Sikke, Tılsımlar, Sirâcü'n-Nûr'un Hayrat baskısı ve
  derlemeler) yeniden eşlendi, oranlar aynı.
- **Kurulum:** `build_db --accept-id-changes` klasik (1.363 cümle silindi, 23.420 metni değişti, 3 bölüm), tefsir
  (4.055 silindi, 67.035 değişti), genel (530 silindi, 529 eklendi, 17 bölüm silindi, 14 eklendi), kişisel. Vektörler
  `voyage-context-4` 106.608 eksik cümle. Testler `tests/test_b18_2.py`; iki eski testin parça kimliği güncellendi
  (`test_kimlik_notu` Bidâye 4/4, `test_razi_fatiha_fasillari`: bölümün başında birleşme numaraları kaydırdı).
- **Yayın** (2026-12-06, `de5adf8`, kullanıcının onayıyla: `risale`, `tefsir`, `klasik`). Araç kaydı (`b182ab-genel`,
  `b182ab-tefsir`, `b182ab-klasik`) yayındakiyle: farkların hepsi değişikliğin kendisi, beklenen bildirildi. Genelde
  `list_works` ve `risale://works` sayıları, `get_outline` Sözler'de kalkan gönderme düğümü. Tefsirde `find_ayah`
  alıntılarının kimlik ve ilk kelimeleri, Kurtubî'nin ağaç sayıları, bir `search` sonucunun parça numarası,
  Mâtürîdî'nin `coverage`'ı. Klasikte fıkıh ve siyer eserlerinin cümle sayıları. Üçünde `cite`'ın `corpus_version`'ı.
  Hadis veritabanı yeniden kurulmadı: Risale'nin değişen kimlikleri hadis bağı taşımıyor, taşısa da eski kimlik
  Risale sunucusunda takma adla çözülür.

**B18.2 (C): kimlik değişmeden üç düzeltme** (2026-12-06, dal `worktree-b18-kararlar`). Kullanıcının sırasıyla ilk
adım: (C), sonra (A) ve (B) tek kurulumda, en son (D). B18.4 yayında (2026-12-06, `3c13bf5`, `risale-kod`; beklenen
fark `search`).
- **K6.1 (b) Şerhu'l-Mevâkıf'ta Îcî'nin metni.** Baskının "المتن" etiketi çoğu yerde ilk paragrafa yapışık ("المتن في
  الرؤية"), "الشرح" ise önceki satırın sonunda ("… في تعلقه الشرح", ham veride `~~الشرح`). Ayrıştırıcı bu etiketlerde
  bölüm açmıyordu. Şimdi kitap kurulduktan sonra bir geçiş (`klasik_serh._glued_layers`) katmanı paragrafa yazıyor:
  `layer: {authority: metin, by: Îcî}` ya da `{authority: serh}`, yalnız bölümün katmanından farklıysa. Başlık ağacı,
  paragraf metinleri ve cümleler değişmedi (JSON karşılaştırmasıyla denetlendi), kimlik manifestosu "fark yok".
  Sayım: 3.971 paragraf (3.986 cümle) Îcî'nin metni sayıldı. Kararda 4.932 cümle yazıyordu, o sayı bölümlerin bütün
  kendi cümleleriydi: metin "… الشرح"te bitiyor, ardındaki şerh bölüm başlığıyla şârihin sözüne geçiyor. Ayrıca
  bulundu: `m1` metin bölümlerinin 104 paragrafı (154 cümle) yapışık "الشرح"den sonra gelen şerh, bugüne kadar Îcî'ye
  mal ediliyordu (örnek `serhul-mevakif/3/4/3/2/2/m1/p012` "المقصد الثاني العلم الواحد الحادث قيده بالحدوث…").
  Veritabanı: `paragraphs.layer` sütunu (JSON). Şema sürümü artırılmadı, kod sütunun varlığına bakıyor (eski
  veritabanları sunucuda çalışmayı sürdürür). Araçlar: arama ve anlamsal aramada metin cümlesi `author: Îcî`,
  `layer`, `work_author`. `get_passage`'ta aralık tek katmansa sonuçta, karışıksa metin cümlelerinde `layer` ve
  `layer_note`. `read_section`'da paragraf kaydında `layer`, sayfada bir kez `paragraph_layer_note`. `cite`
  değişmedi (`m1` bölümlerinde de katman göstermiyordu). Talimat değişmedi, araç çıktısı kendini açıklıyor.
- **K9.3 (a) aynı adlı iki Sîre.** Profilde başka bir eserle aynı adı taşıyan eserin kaynakça satırı ve atıf
  denetiminin önerdiği yol yazarıyla: "es-Sîretü'n-Nebeviyye (İbn Kesîr) › …", "es-Sîretü'n-Nebeviyye (İbn Hişâm) ›
  …". Denetim yazarlı yazılışı tam yol sayar, yazarsız yazılana yazarlıyı önerir. Katalog adı, `ref` ve kimlik
  değişmedi. Bugün yalnız klasik ve kişisel profilde bir çift var.
- **K10.2 (b) Râzî'nin Fâtiha fasılları.** `find_ayah` müfessirin kaydına `also_treated` ekliyor: fasıl başlığı
  ("الفصل …"/"الباب …") "قوله"/"تفسير"den sonraki sözle bir âyeti anıyorsa (âyetin başıysa o, değilse sûrede tek
  geçtiği âyet), fasıl bir sonraki başlığa kadar sürer ve yalnız birimi o âyeti kapsamıyorsa gösterilir. Bütün
  tefsir kütüphanesinde 8 gösterge çıktı, hepsi Râzî'nin Fâtiha'sı (1:2'ye üç, 1:3, 1:4, 1:5'e iki, 1:6). Tâhâ
  20:25 ve İhlâs'ın fasılları kendi birimlerinde, gösterilmiyor. Bakara'da tarama 28 ms.
- **Kurulum ve ölçü:** Mevâkıf yeniden ayrıştırıldı, `build_db --profile klasik`. Tefsir veritabanı değişmedi (K10.2
  sorgu anında). Kişisel profil (A)+(B) kurulumunda yenilenecek: o zamana kadar orada `layer` sütunu yok, kod
  sütunsuz çalışıyor. Testler `tests/test_b18_2.py`. Araç kaydı: klasik (`b182c-klasik`) ve tefsir (`b182c-tefsir`)
  yayındakiyle 0 fark (sabit çağrı seti bu yerlere değmiyor).

**B18.4: Fihrist'in özet satırları** (2026-12-06, dal `worktree-b18-kararlar`; Tur 3 C7). Ciltlerin Fihrist'i (Sözler,
Mektubat, Lem'alar, Şualar, Mesnevî; genelde 2.016 cümle) her bölümü bir iki cümleyle özetler, arama asıl metinle yan
yana getiriyordu (AH19: Onyedinci Lem'a İkinci Nota yerine özet satırı alıntılandı). Fihrist cümlesi artık asıl bölümü
gösterir (`index_of: {id, ref}`) ve sonuçta bir kez `index_note`: arama, anlamsal arama, `find_sentence`,
`get_passage`, `read_section` (fihrist bölümü), `cite` (not düşer, durmaz: fihristin kendisi sorulmuş olabilir).
Eşleme `library._index_target`: kimlik düz eşlenir (`lemalar/fihrist/lema-17/nota-02` → `lemalar/17/nota-02`), kökte
sıra sayısı (`yirmidokuzuncu-lema-i-arabiye` → 29), baştaki numara (Mesnevî `1-lemalar`), ayrı eser (Lemeât, Hakikat
Çekirdekleri) ya da başka eserde aynı adlı tek bölüm (Anglikan → Lemeât); alt yol bulunmazsa altında aynı adla biten
tek düğüm, o da yoksa üst bölüm. 624 düğümden 512 tam, 111 üst bölüm, 1 yok (Medine'deki âlimin manzûmesi: benzer
başlıklı başka mektuplar var, birebir değil, tahmin edilmez). Fihristelerin yazarı karışık olduğu için `authority`
verilmez (kullanıcının kararı). Kimlik ve veri değişmez. Araç çıktısında fark: bir `search` sonucu `index_note` aldı.
B18.3 yayında (2026-12-06, `5760d20`, beş hedef); klasikte K18.1'in kısalttığı `search` kaynakça satırı kullanıcının
onayıyla beklenen sayıldı. B18.2'nin sırası kullanıcının kararıyla: (C), sonra (A) ve (B), en son daraltılmış (D).

**B18.3: 27 kararın kodu ve verisi** (2026-12-06, dal `worktree-b18-kararlar`). Kararlar ve oturumun önerileri
`data/interim/b16/gece-20261203/b18-kararlar-20261206.md`. Yapılanlar:
- **Araç:** K7.1 `book_note` "This library's note, not the book's" ile başlar. K16.1 `CITE_NOTE` ikinci
  bağdaştırıcı için `first` der. K22.2 meal künyeyle aynıysa `publisher_translation` verilmez. K22.3 Türkçe
  Ta'likat'ın notunda aslı, `get_outline` kökünde eserin notu (`work_note`). K6.3 aslı Arapça eserle Türkçesi
  arasında `parallel` (eser ve bölüm). K18.1 12 kelimeden uzun ara başlık kaynakçada kısalır (bütün sunucular).
- **Künye:** K27.4 `telif.json`'da "kastamonur" → "kastamonur.com". K24.2 Hüve Nüktesi 1946–1947, Emirdağ
  (kullanıcının bilgisi). Sonradan eklenen öbür bölümlerin aday listesi `k24-sonradan-eklenenler.md` (156 aday,
  gürültülü) çıkarıldı, sonra bırakıldı (kullanıcının kararı, 2026-12-06): yalnız telif künyesini etkiler (üst
  risaleden alınan tarih ve yer), soru seyrek, emeğe değmez. Okuma turlarında görülürse o bölüm tek başına düzeltilir.
- **Arama:** K13.1 `search` bugünkü yazımı metnin yazımıyla da arar (sondaki t/d, p/b; metnin yazımı en az 5 kat
  sıksa, veriden; "kurt" hariç), sonuçta `spelling_variant`. `count_places` ve risale adları da. K27.3 sonuçsuz
  aramada ve `find_hadith`'te ذ↔د. `plain_words` `NEAR(…)` içini saymaz. K11.1 kod istemedi: kelime başı notu
  2026-11-26'dan beri var, model uymadı, DeepSeek turlarına.
- **Cite'ın dili (K12.1, kullanıcının kararı):** okuyucu Türkçe yazmıyorsa Kaynaklar başlığı, "Yapay zekâ
  tercümesi" damgası ve kaynakçanın kalıp sözleri (cümle, hâşiye, şerh, aralık, Âyet ve Hadis satırları, notlar)
  onun dilinde. Yeni modül `cite_dili.py` (tr, en, ar, öbür diller İngilizce). Dört sunucunun `cite`'ı `language`
  alır, talimatın kaynakça kuralı başlığı `cite`'tan alır. Eklentinin `instructions.md`'si de. Sohbet cevabın
  dilini kendisi bulur (`cite_dili.detect`, alıntılar sayılmaz), sayfa başlığı ve meal notu o dilde.
- **Sohbet:** K29.2 âyet kartında meal yalnız okuyucunun dilinde varsa (Türkçe dışında Arapça ve adres). K4.1
  nâşirin meali tırnakla verilmişse kaynak satırında not ("tırnaktaki söz nâşirin meali"). K30.2 okuma kaydında
  kapsam ("cümle a–b/toplam", "bölümün tamamı"), önceki turların kapsamı kapsam notunda birleşir.
- **Okuma eki:** K20.1 "zeyl" diyen başlığın göndermesi `points_to`'da `heading` ile (bölümün kendisi, ataları
  ve altındakiler süzülür, mecmualarda başlık göndermesi yok; ilgi hâlindeki tür "Yirmiikinci Söz'ün Sekizinci
  Lem'ası" sahibinin adı kuralsa gönderir). `lemalar/25/zeyl` → `mektubat/17`, `lemalar/26/zeyl` → `mektubat/21`
  eski adlarda `text_elsewhere` için, talimata girmez (`instructions: false`). 69 zeyl başlığından 15'i gönderir,
  liste `k20.1-liste.md`. Barla'nın 27. Mektub zeyilleri → `sozler/33` şüpheli. K30.1 "yazdır…", "yazdığı"
  tetikleyici değil, "havâle" tetikleyici.
- **Ölçü setleri:** K7.3 tercüme setine beş anlam hatası (`beklenen` alanıyla, raporda gösterilir), K9.4 fıkıh
  setine F8 (FK50) ve F9 (MG80).
- **Yapılmayan:** K29.3 (öbür kütüphanenin başlığının Türkçesi uyarı almaz). Sayım beklenmedik çıktı: 22 uyarının
  19'u düşerdi, en az 4'ü yerinde (MV73). Kullanıcı uygulanmamasına karar verdi (2026-12-06).
- **K20.1'in listesi okundu** (kullanıcının kararları, 2026-12-06). "Gönderme" yalnız "bu bölüm oranın ekidir,
  bağlamı orada" demektir. Başlıklar üç şeyi karıştırıyordu: zeyli olduğu asıl yer, aynı metnin başka yerde
  durması, başlığın kendini anlatması. (a) Metni başka yerde olan yer tutucunun başlığı göndermez (`lemalar/25/zeyl`,
  `26/zeyl`: `text_elsewhere` söylüyor, `mektubat/17` ile birbirine gönderiyorlardı). (b) "X'in N'inci Y'si" X'in
  içindeki Y'yi anar, bulunmazsa hiçbir yeri (`find`'a `child` araması): Barla'nın "Otuzüçüncü Söz'ün Yirmiyedinci
  Mektûb'u" artık Otuz Üç Pencere'ye gitmez (Otuzüçüncü Söz orada Mektubat'ın bütünü), Otuzikinci Söz
  `sozler/22/makam-02/lema-08`'e gider. (c) Emirdağ 50 bugünkü gibi `barla-lahikasi`'na. (d) Şualar'daki zeyl
  `mektubat/16`'ya. Tekrar metinler "Sonra"ya. Ayrıca okunan bölümün kendi başlığı ilk sayfada sayılır (kendi metni
  olmayan Otuzikinci Söz'ün başlığı `read_section`'da görünmüyordu). Bütün Türkçe külliyatın göndermeleri önce ve
  sonra döküldü: 668 göndermeden 5'i değişti (dördü yukarıdaki başlıklar, biri Yirmibeşinci Söz'de "Yirmiikinci
  Söz'ün Altıncı Lem'ası'nda" artık o Lem'aya). Gönderen zeyl başlığı 15 → 13. Araç çıktısı kaydında fark yok.
- **Bakım:** `build` hadis profilini `build_db` ile kurmaya çalışıp duruyordu (2026-11-13'ten beri, `local_only`
  ve vektör denetimi atlanıyordu). Artık eser klasörü olmayan profil atlanır.
- **Ölçüm:** telifi olan 38 eser yeniden ayrıştırıldı, dört veritabanı kuruldu, kimliklerde fark yok, eksik vektör
  yok. Testler 1075 geçti. Araç çıktısı kaydı `b18-once-*` → `b18-sonra-*`: genel 23, tefsir 6, klasik 11, hadis
  15 çağrıda fark, hepsi kararlardan. Yayında beklenen araçlar: genel `cite find_hadith get_outline list_works
  read_section`, hadis `cite get_hadith`, tefsir ve klasik `cite get_outline` (talimat ve `cite` şeması dördünde).
  Sınırda bir gönderme: Birinci Söz'ün İkinci Makamı'nda "… tasvîblerine havâle ediyorum" `lemalar/14`'e
  gönderir (havâle burada sunmak anlamında, gösterdiği yer yine dersin bağlı olduğu Lem'a).

**D17 kapandı: sohbette hafif talimat, düşük çaba ve model** (2026-12-03 – 2026-12-06). Kullanıcının
teşhisi: okuyucular geri dönmüyor, önce ucuz ve ölçülebilir deneme. Sonuç: hafif talimat ve çaba `low` (D17.4,
`2e6711b`), kendi hesabında model seçimi (D17.6, `3b31a49`), DeepSeek V4.1 Flash OpenRouter'dan sohbetin
varsayılanı (D17.7, D17.8, `fac6768`, `2c24ba0`, `07b903a`, yayın 2026-12-06 `yayin.sh sohbet`). Sunucuda uçtan
uca deneme: bir soru 4 tur, 5 araç, 43 bin token önbellekten, 0,0027 $, 18,5 sn. Kullanıcının kontrolü: OpenRouter
hesabında girdi ve çıktı kaydı ile "Use of Inputs/Outputs" kapalı kalmalı (gizlilik sayfası buna dayanır).
Kısa cevap S13.19.6'ya, fıkıh ve mezhep D18'e (DeepSeek'e göre yeniden) gitti. Planın son hâli:

- D17 **Sohbette hafif talimat ve düşük çaba** (kullanıcının kararları, 2026-12-03, kapsam 2026-12-05). Sebep:
  okuyucular geri dönmüyor (soru sormuş 24 hesabın 22'si yalnız bir gün sordu, 👍/👎 hiç yok) ve cevap yavaş (son
  iki haftanın 153 sorusunda medyan 27 sn, %90'ı 47 sn; medyan 4 model turu, 7 araç, ≈4.700 çıktı tokenı: süre
  araçlarda değil modelin yazdığı tokenda; Haiku 5.5, çaba `medium`). Kullanıcının teşhisi: kaynak gereken soruda
  bizimki konuyu dolaştırıyor, gereksiz kaynak okuyor, yorumu kısık ("ChatGPT'nin yanında bot kalıyor": kullanıcının
  annesi eklentileri ChatGPT'de kullanıyor, geniş yorum yaptığı için). Bugünkü hâliyle akademik çalışan %1 için iyi,
  hızlı ve net bir şey isteyen çoğunluk için değil. Aynı soruya iki cevabın farklı olması kusur değil, tenevvüye de
  uyar. MCP, `read.` ve `lab.` değişmez, değişen sohbetin varsayılanıdır.
  - **Kapsam** (kullanıcının kararı, 2026-12-05): yalnız iki şey ölçülür: (1) talimattaki biçim kuralları kalkınca
    model ne yapıyor, (2) çaba düşünce ne oluyor. Kısa cevap da biçim değişikliği olduğu için fıkıh ve mezheple
    birlikte D18'e ayrıldı. Önce Haiku'daki iyileşme görülür, Sonnet ayrı adımdır (D17.5).
  - **Örnek konuşma** (kullanıcının, 2026-12-05, genel sayfa, hadis kipi): "Kolaylaştırın, zorlaştırmayın hangi
    kitaplarda geçer?", ardından iki yorum sorusu. İlk cevap yerinde. Kusurlar: (a) ikinci soru düz bir yorum
    sorusuydu, model önceki cevapta verdiği hadisi yeniden verip yeniden yorumladı, Risale'den ilgisiz bir yer
    (Yirmi Birinci Söz, "dinde yüsr") ve Gazâlî getirdi: yorum sorusu yalnız yorumla, birkaç kaynağa dayanarak
    cevaplanabilmeli, her kütüphaneden yer zorlanmamalı. (b) Yorum kısık: üçüncü cevap "ruhundan çıkarılabilir,
    ama…" diye çekinceyle başladı, sonu da çekince. (c) İlk cevapta "Notlar: hiçbir rivayette uyarı çıkmadı,
    Risale'de bağlantı bulunmadı": bulunmayanın raporu, talimatın dayatması. İkinci cevaptaki "O kontrolü o zaman
    yapmamıştım" düzeltmesi bundan doğdu. (d) Devam sorusunda önceki cevaptan habersiz gibi.
  - **Koddaki karşılıkları** (2026-12-05): önceki sorular ve cevaplar modele eksiksiz gidiyor (`sohbet.messages`),
    bağlam kaybı yok. Ama (1) yönlendirici yalnız yeni soruya bakıyor (`yonlendirici.choose(question)`), (2) genel
    sayfanın tarifi (`ORDER_GENERAL`: âyet önce, hadis hemen ardından, sonra tefsir, Risale, klasik; kütüphane-konu
    listesi) ve `SHAPE`'in "Order" maddesi (önce alıntılar, sonra "Yorum") her soruyu ilk soru sayıyor, "devam
    sorusu" diye bir ayrım yok. "No library has to be quoted" cümlesi tarifin altında kalıyor. (3) Yorumun çiti
    `SHAPE`'te (her çıkarım alıntıdan başlar, "bir okuma" diye sunulur, "her zaman / yalnız" yok). (4) Hadis kipinin
    talimatı (`kipler.HADITH_INSTRUCTIONS`) cevapta geçecekleri sayıyor (katmanlar, `book_note`, Risale yerleri) ve
    "Risale bağı yoksa Risale'yi anma" diyor: model listeyi kontrol listesi gibi doldurup boş çıkanı da raporluyor.
  - D17.1 **Ölçü seti:** kullanıcının "Kolaylaştırın" konuşması `tests/golden/sohbet_konusmalar/`'a (`sohbet dene`
    tur tur yeniden sorar), yanına yorum isteyen devam sorulu 3–4 konuşma daha ve 8–10 tek soru (avamın soracağı
    türden ve bugünkü setten birkaçı; `sohbet olc`). Kullanıcı seti okur.
  - D17.2 **Hafif ve samimi talimat** (kullanıcının kararı, 2026-12-05: en önemli adım, ölçümden önce): biçim
    kuralları kalkar: `ORDER_GENERAL`'ın sırası ve kütüphane listesi, `SHAPE`'in "Order" kalıbı ve yorumun çiti,
    hadis kipinin kontrol listesi ve yokluk cümleleri, "şunu yapma" listeleri, basit soruda araç sayısı. Metin ve
    yorum ayrı söylenir ama **ayrı başlık şartı kalkar** (kullanıcının kararı, 2026-12-05; sohbet ortak
    `TEXT_APART`'ın yerine kendi cümlesini koyar, MCP talimatı bayt bayt aynı kalır). **Kaynağa bağlılık kuralları
    kalır:** eserin dediğine dair her söz okunmuş metne dayanır, tam alıntı, işaret, meal nâşirin, hadiste hüküm yok,
    müellifin sözü olmayan katmanlar. Yeni kural eklenmez (devam sorusu için de: tarif kalkınca model önceki cevabın
    üzerine kurabilmeli, ölçü gösterir). **Devam sorusu** (kullanıcının kararı, 2026-12-05, geçici, ileride daha
    iyisi aranır): Otomatik'te konuşmanın ilk sorusundan sonra kip seçilmez, soru serbesttir (yönlendirici yalnız yeni
    soruyu görüyor: "Bu hadis başka hangi kitaplarda geçiyor?" hadis çalışmasını baştan açıyordu); menüden seçilen kip
    çalışır. Hafif talimatla birlikte açılır. **Samimiyet** (kullanıcının isteği, 2026-12-05: "bot" izlenimini kırmak):
    model daha samimi ve cana yakın konuşur. Bugünkü talimatta "warm, courteous teacher" maddesi zaten var (`SHAPE`,
    S16.5), "bot" izlenimi daha çok rapor gibi kuruluştan geliyor: sabit başlıklar, kendi kurallarından söz etmesi
    ("bu notu kendi değerlendirmem olarak değil… aktarıyorum"), her cevabın aynı kalıpla bitmesi ("İsterseniz …
    birlikte okuyabiliriz"). Önce bunlar kalkar, gerekirse ton maddesi sohbet eder gibi yeniden yazılır. Taslak
    kullanıcıya gösterilir.
  - D17.3 **Ölçüm:** set üç hâlde: bugünkü talimat, çaba `medium` (bugünkü); (a) bugünkü talimat, çaba `low`
    (`SOHBET_EFFORT`, kod değişmez); (b) hafif talimat, çaba `low` (fark talimattan mı çabadan mı ayrılamazsa hafif
    talimat `medium` eklenir). Bakılan: devam sorusunda tekrar ve zorlama var mı, yorum açılıyor mu, konuşma samimi
    mi, ilk paragraf soruyu cevaplıyor mu, süre, token, maliyet; atıf denetiminin sonucu (`problems`) kötüleşmemeli.
    **Sonuç** (2026-12-05; 27 cevap, Haiku; set `tests/golden/sohbet_konusmalar/d17.txt`, döküm
    `data/interim/d17/haller.txt`, yan yana `lab.ayinedar.org/d17-tur2.html`, sayfa `scripts/d17-karsilastir.py`):
    medyan süre 26 → 20 (`low`) → 18 sn (hafif), modelin tokenı 4.813 → 3.082 → 2.473, araç 6,2 → 4,7 → 3,8,
    maliyet 0,19 → 0,11 $; atıf sorunu yok. Kullanıcı gizli kipte altı sorunun beşinde hafifi seçti ("kısa ve öz",
    "net", "kaynakçalı"). Hafifin ilk turundaki kusurlar ve ikinci turun düzeltmeleri (kullanıcının kararları): (1)
    "Yorum" başlığı kalkınca modelin örnek cümleleri "⚠ kaynağı gösterilmemiş söz" aldı (5 → 10): talimat değil sayfa
    çözer, hafifte düz yazının bütünü Yorum bölgesidir (S14.8; işaretsiz blok yine uyarı alır) → 0. (2) Blok alıntı
    önemli değil, söylenen işaretle desteklenir: "bir ila üç alıntı" yerine işaret. (3) Hadis dosyası Risale'de yer
    yokken "Risale'yi anma" notunu modele yazıyordu, model onu "Risale'de bulamadım" diye aktarıyordu: hafifte not
    gitmez; `risale_find_hadith` yalnız soru Risale'yi sorunca. (4) Devam sorusunun notunda hadis dosyası okunmuş
    sayılır (model "o kaynakları okumadan yazmışım" diye kendini düzeltiyordu). İkinci tur: token 2.131, ⚠ 0,
    maliyet 0,09 $; kullanıcı hafif 2'yi seçti. Kalanlar: kendi kurallarından söz etme yer yer ("hüküm vermiyorum"),
    "bir âlime danışın" kapanışı (D18), bir kez önceki sözünü düzelten devam cevabı (izlenir).
  - D17.4 **Karar ve yayın** (kullanıcının kararı, 2026-12-05): hafif talimat ve çaba `low` sohbetin varsayılanı
    (`sohbet.EFFORT`, `Settings.light`); eskisi `SOHBET_TALIMAT=bugunku` ile seçilir. Yayın `yayin.sh risale-kod`
    (2026-12-05, `2e6711b`; `sohbet` hedefi master'daki yalnız açıklama değişen 17 modül yüzünden reddetti, araç
    çıktısında fark yok).
  - D17.5 **Model karşılaştırması** (kullanıcının kararı, 2026-12-05; önce yalnız Sonnet'ti): Haiku bariz hatalar
    yapıyor (Kiril harfi, alıntısız işaret…), yakın fiyata başka modeller var; e-Risale'nin sahibi DeepSeek'i bu
    işlerde daha iyi bulduğunu söyledi (kullanıcıyla konuşması, 2026-12-05). D17.3'ün seti aynı hafif talimat ve
    çaba `low` ile beş modelde: Haiku 5.5 (dayanak), `deepseek-flash` (V4.1 Flash), `deepseek-v4-pro`, `gpt-6-luna`,
    `claude-sonnet-5-5`. Fiyatlar (milyon token, sağlayıcıların sayfaları, 2026-12-05): Haiku $0.10/$0.50 (100 bin
    tokeni aşan istemde $0.50/$2.50); DeepSeek Flash $0.15/$0.60, yoğun saatte (hafta içi UTC 01–04, 06–10) iki
    katı, önbellekten okunan girdi $0.003; V4 Pro $0.66/$1.98, yoğun saatte iki katı; GPT-6 Luna $0.10/$0.50;
    Sonnet 5.5 $2/$10. Türkçe, Arapça ve alıntı sadakati için güvenilir ölçüm bulunamadı: ölçü kullanıcının yan yana
    okumasıdır (`scripts/d17-karsilastir.py`).
    - **Bağlantı:** DeepSeek'in Anthropic uyumlu adresi var (`https://api.deepseek.com/anthropic`; `claude-haiku*`
      ve `claude-sonnet*` adları `deepseek-flash`'a, `claude-opus*` `deepseek-v4-pro`'ya gider; `cache_control` ve
      `mcp_servers` yok sayılır, `output_config.effort` geçer). Sohbet araçları kendisi çağırdığı için istemciye
      adres ve anahtar vermek yeter. GPT-6 Luna Responses API uyarlayıcısıyla (Chat Completions araçla düşünme
      çabasını birlikte kabul etmiyor). Ayrıntı `saglayici.py` başında; `serve` Anthropic dışını reddeder.
      Anahtarlar `.env`'de (`DEEPSEEK_API_KEY`, `OPENAI_API_KEY`). `sohbet.PRICES` yeni modelleri ve DeepSeek'in
      yoğun saatini tanır.
    - **Bakılan:** D17.3'ünkiler (ilk paragraf, devam sorusu, yorum, samimiyet, süre, token, maliyet) ve ayrıca
      alıntının bayt bayt doğruluğu (`problems`), Arapçada bozulma ve yabancı harf, araç çağrılarının yerindeliği.
    - **Gizlilik ayrı karardır:** DeepSeek'in gizlilik politikası veriyi Çin'de saklayıp işlediğini ve kişisel veriyi
      eğitimde kullanabileceğini söyler (API şartları ayrı, okunmadı). Deneme yerelde, ölçü setiyle yapılır, okuyucu
      verisi gitmez. Sohbet Anthropic dışı bir sağlayıcıya geçerse sohbetin ve çatının gizlilik sayfaları değişir.
    - **Ölçüm** (2026-12-05, 27 cevap her model, yoğun olmayan saat; betik `data/interim/d17/modeller.sh`, klasörler
      `modeller.txt`): medyan süre, medyan çıktı tokenı, soru başına araç, toplam maliyet, doğrulanamayan alıntı,
      cevabın medyan kelimesi: Haiku 17,5 sn, 2.361, 3,7, 0,094 $, 0, 347; Luna 12,6 sn, 560, 4,1, 0,043 $, 0
      (bir düşen işaret), 193; DeepSeek Flash 39,1 sn, 5.968, 11,3, 0,193 $, 2, 777; DeepSeek V4 Pro 26,9 sn,
      2.553, 5,2, 0,428 $, 2, 449; Sonnet 17,0 sn, 1.417, 2,1, 1,281 $, 1, 311. Kesilen tur yok. Haiku bir kez
      olmayan bir aracı çağırdı (`isaratul-icaz-placeholder`). Karar kullanıcının okumasından sonra.
    - **Okuma** (kullanıcı, 2026-12-05): DeepSeek Flash'ın cevapları "kapsamlı, cana yakın ve çok iyi
      tertiplenmiş"; Sonnet ve V4 Pro parasına değmez. Ama "bu böyle oturup karar verilecek bir iş değil": D17.6.
  - D17.6 **Kendi hesabında model seçimi** (kullanıcının kararları, 2026-12-05): izinli hesap (`SOHBET_MODEL_SECEN`,
    `.env.sunucu`; yalnız kullanıcının hesabı) soru kutusunun üstündeki seçiciden Haiku, DeepSeek Flash ya da GPT-6
    Luna'yı seçer, seçim tarayıcıda hatırlanır, her cevabın altında model, süre ve yaklaşık maliyet yazılır, model
    tura ve kullanım satırına girer. Öbür hesaplar değişmez (sunucu isteklerindeki modeli reddeder), gizlilik
    sayfaları değişmez. "Başka modelle yeniden sor" düğmesi yok. Arapçanın Türkçesi Haiku'da kalır. Kullanımdan
    sonra karar: varsayılan model değişirse gizlilik sayfaları da değişir (DeepSeek veriyi Çin'de saklar).
    Kullanıcı kullanarak DeepSeek Flash'ı seçti (2026-12-06).
  - D17.7 **DeepSeek Flash OpenRouter'da** (kullanıcının kararı, 2026-12-06: "daha ucuz olması için"; karşılaştırmayı
    kullanıcı okumaz, oturum inceler, hız da ölçülür). OpenRouter'da DeepSeek'in kendisi aynı fiyatta ($0.15/$0.60),
    ucuzluk üçüncü taraf barındırıcılardan; çoğu fp8 ya da fp4 sıkıştırılmış. Girdinin ≈%89'u önbellekten okunuyor
    (D17.5: 27 cevapta ≈4,8 milyon token): önbellek tutmazsa maliyet üç katına çıkar, bu yüzden uçlar sabit, yedeğe
    düşme yalnız ölçülen uçlar arasında, fp4 ve `flex` katmanı yok (DeepInfra'nın $0.078/$0.235'i `flex`, istek
    bekliyor), Çin şirketleri yok (Baidu, StreamLake), `zdr` şart (DeepSeek'in kendisi bu süzgeçten geçmiyor).
    Ölçülen uçlar: DeepInfra fp8, Cohere fp8, Cloudflare, Tenstorrent fp8; karşılaştırma için DeepSeek'in kendisi
    aynı saatte yeniden. Bağlantı `saglayici.py` (`or-*` modelleri), fiyatlar ve %5,5 komisyon `sohbet.PRICES`,
    `OPENROUTER_FEE`; `sohbet dene` önbellek sayılarını da yazar. Klasörler `data/interim/d17/openrouter.txt`.
    - **Ölçüm** (2026-12-06 pazar, beşi aynı anda, 27 cevap her biri): medyan süre, p90, toplam maliyet (komisyon
      dahil), önbellek payı, doğrulanamayan alıntı, medyan kelime: DeepSeek'in kendisi 42 sn, 54 sn, 0,188 $, %90, 6,
      865; DeepInfra 51 sn, 67 sn, 0,118 $, %89, 1, 751; Cloudflare 64 sn, 83 sn, 0,108 $, %87, 1, 811; Cohere 100 sn,
      132 sn, 0,115 $, %88, 0, 902 (çıktı tokenı 1,5 katı: çabayı uygulamıyor gibi); Tenstorrent 95 sn, 165 sn,
      0,091 $, %86, 6, 813. Hata yok, kesilen tur yok, yabancı harf yok.
    - **İnceleme** (oturum): doğrulanamayan alıntıların hepsi modelin davranışı, sıkıştırma izi değil: satır içinde
      tırnaklı serbest aktarma, iki cümleyi birleştiren alıntı, aracın "…" ile kestiği hadisi ezberden tamamlamak,
      bab başlığının tırnağa alınması, Şuayb el-Arnaût'un notunu rivayetin sözü gibi vermek; hepsi DeepSeek'in
      kendisinde de var. Onarılan alıntı sayısı benzer (DeepSeek 6, uçlar 2–7). Aynı modelin iki koşusu arasında
      doğrulanamayan sayısı 2 ile 6 arasında oynuyor: 27 cevapla fark ölçülemez. Cevapların başı yan yana okundu:
      kuruluş, Türkçe, kaynak kullanımı aynı.
    - **Kullanıcının soruları** (2026-12-06): Çin uçları neden yok, Cloudflare neden fp8 değil. Ek ölçüm (aynı set,
      üçü birlikte): Pareto Inference (fp8, ABD, `zdr`) 54 sn, 70 sn, 0,100 $, %85, 0, 766; Baidu (Çin, `zdr` yok)
      43 sn, 55 sn, 0,212 $, önbellek yalnız %71 (maliyet DeepSeek'in kendisini aştı), 1; StreamLake (Çin, `zdr` yok)
      60 sn, 81 sn, 0,115 $, %88, 1. Çin uçları ne ucuz ne `zdr`'li; Cloudflare'in hassasiyeti OpenRouter'da ve kendi
      sayfasında bildirilmemiş. SiliconFlow OpenRouter'da "geçici sağlayıcı", hesap ayarında kapalı.
    - **Karar** (oturumun önerisi): `or-flash` = DeepInfra fp8 birincil, Pareto fp8 yedek (Cloudflare'in hassasiyeti
      bilinmiyor, Cohere ve Tenstorrent yavaş; Pareto küçük ve yeni, durum sayfası yok, bu yüzden birincil değil).
      Maliyet ≈%37 düşük, yoğun saat zammı yok (DeepSeek'in kendisi o saatlerde iki katı), soru Çin'e gitmez, `zdr`.
      Bedeli medyanda ≈9 sn. `or-flash` izinli hesabın seçicisinde ("DeepSeek Flash (OpenRouter)"); sunucuda
      çalışması için `.env.sunucu`'ya `OPENROUTER_API_KEY`. Sırada varsayılan modelin kararı ve gizlilik sayfaları
      (OpenRouter, DeepInfra ve Pareto yeni üçüncü taraflar). Ölçülen yeni hata türleri (bab başlığı, "…"dan
      sonrası ezberden, notu rivayet gibi vermek) DeepSeek turlarının girdisidir.
  - D17.8 **DeepSeek sohbetin varsayılanı** (kullanıcının kararı, 2026-12-06: "Asıl modeli DeepSeek yap ve gizlilik
    sayfasını güncelle"). `sohbet.MODEL = "or-flash"`; `serve` yalnız gizlilik sayfalarının saydığı sağlayıcılara izin
    verir (`SERVE_PROVIDERS`: Anthropic, OpenRouter; DeepSeek'in kendisi ve OpenAI varsayılan olamaz). Arapçanın
    Türkçesi Haiku'da kalır: tercüme sohbetin istemcisini değil kendi modelininkini ister (`chat.client_for`).
    `OPENROUTER_API_KEY` sunucuya `.env`'den gider (`deploy.sh` `ENV_KEYS`). Sohbetin gizlilik ve şartlar
    sayfaları (Türkçe, İngilizce; tarih 6 Aralık): cevabı DeepSeek V4.1 Flash yazar, istek OpenRouter'a (ABD), oradan
    DeepInfra'ya (ABD), olmazsa Pareto Inference'a (ABD) gider, DeepSeek'e ve Çin'e gitmez; sıfır veri saklama,
    OpenRouter yalnız metin miktarı ve süreyi tutar (kanunun gerektirdiği istisna: çocuk istismarı taraması),
    DeepInfra ve Pareto saklamaz ve eğitmez (sağlayıcıların sayfalarından, 2026-12-06); Anthropic yalnız tercümede.
    Çatının gizlilik sayfası sohbet için sohbetinkine gönderiyor, değişmedi. Sitedeki örnek konuşmalar Haiku'yla
    yazılmıştı, alındığı hâliyle kalır.

**B17 kapandı: ortak yayın akışı** (2026-12-02 – 2026-12-03; tarifi ve ilk kurulumu aşağıda "B17: ortak yayın
akışı" girdisinde). Kullanıcının isteği (2026-12-02): "birden çok session'la çalışıyorum, her şey birbirine karışıyor,
özellikle deploylar; her session'un ortak kullanabileceği bir workflow". Yapılan işler:
- `scripts/yayin.sh` ve proje skill'i `.claude/skills/yayin/SKILL.md` (commit `5f65edc`): ortak kilit
  (`data/logs/yayin/kilit`), yalnız master'ın commit'i ayrı yayın ağacından (`.claude/yayin-agaci`), sunucuda
  yayındaki commit (`.yayin-kod`, `.yayin-site`), master'ın atası olmayan yayında durma, gönderilecek commit'lerin
  listesi, günlük `data/logs/yayin/gunluk.tsv`; `deploy.sh`, `tefsir-sunucu.sh gonder`, `taslak-sunucu.sh gonder`
  doğrudan çalışmaz (acil `YAYIN_ELLE=1`, yalnız kullanıcı isterse); `site-uret.py yayinla --gonder` ve zamanlı yayın
  commit edip `yayin.sh site --bekle` ile gönderir.
- Oturum düzeni (main ve çatallar) aynı dalla master'a alındı (`8ccf8aa`, 2026-12-02 19.32); CLAUDE.md'ye ve
  belleğe yazıldı. 2026-12-03'te iki yollu oldu (aşağıda "Oturum düzeni: iki yol").
- İlk gerçek gönderim B16 Tur 2'nin yayını (`859d563`, 2026-12-02 19.32). Düzeltme: uzun commit listesi `pipefail`
  altında SIGPIPE ile betiği düşürüyordu, `git log -n` ile sınırlandı (`de6c8db`).
- Günlükte 2026-12-03 sabahına kadar 14 gönderim (12 tamam, 2 hata): hedefler hadis (risale ile) 4, klasik 4, site 2,
  tefsir 3, risale-kod 1. Hatalar: klasik 2026-12-02 22.05 (yukarıdaki SIGPIPE; düzeltildi, aynı akşam yeniden
  gönderildi) ve hadis 22.46 (sebebi günlükte yok; 22.51'de tamam). Gecenin yayını (B18.1) ve site gönderimleri bu
  akışla yapıldı, kilit hiç elle açılmadı.

**Oturum düzeni: iki yol** (kullanıcının kararı, 2026-12-03: "İki farklı workflow'la çalışabilmek istiyorum. 1. Önceki
gibi bir session bir iş, sohbet. 2. Şu anki gibi main ve forklar. İkisinin de olabileceğini CLAUDE.md'ye yaz, sadece bir
yol varmış gibi gözükmesin."). CLAUDE.md › Çalışma kuralları › Oturum düzeni iki yolu da anlatır: bir oturum, bir iş
(oturum kendi işinin PLANLAR ve KAYIT satırlarını yazar, onayla master'a alır, `yayin.sh` ile gönderir) ve main ile
çatallar (2026-12-02'den beri). İkisinde ortak: kimlik almadan önce "Son verilen kimlikler" satırına bakılır ve hemen
commit edilir, aynı veriyi üreten işler sırayla, yayın yalnız `yayin.sh` ile.

**Oturum düzeni: tek yol** (kullanıcının kararı, 2026-12-05: "Ben bu workflowa uyum sağlayamadım ve eskisi gibi
ilerlemek istiyorum."). "Main ve çatallar" düzeni bırakıldı, CLAUDE.md › Çalışma kuralları › Oturum düzeni yalnız
"bir oturum, bir iş"i anlatır; ortak kurallar (kimlik, aynı veriyi üreten işler sırayla, `yayin.sh`) aynen kaldı.
Hız için "yardımcı çatal" eklendi (kullanıcı onayladı): uzun ama karar istemeyen parçayı oturum kendisi arka plandaki
çatala verir, çatal karar vermez, kayıt dosyalarını yazmaz, yayın yapmaz. Eski düzenden kalan 32 çatal worktree'si
(hepsi master'a alınmıştı) ve dalları silindi.

**CLAUDE.md'nin sadeleştirmesi** (2026-12-03; kullanıcı: "CLAUDE.md çok kalabalıklaşmış", "yeni dosya açmak yerine
kayıtlara taşımak olur mu?"; kimliği main verir). CLAUDE.md ≈135 bin karakterden (767 satır) ≈54 bine (359 satır) indi. Kalanlar: amaç, iki
gaye, ilkeler, kapsam ve kaynakların özeti, alanlar ve sunucu kuralı, teknik tercihler, klasör yapısı, veri modelinin
özü, bütün çalışma kuralları, kısa komutlar ve "ne nerede" göstergeleri. Alt sistemlerin işleyişi kendi modülünün
başındaki açıklamaya taşındı (çatal dalı, commit `85dc88e`: `sohbet.py`, `sohbet_hesap.py`, `kipler.py`,
`kutuphaneler.py`, `pointers.py`, `tercume.py`, `lugat.py`, `review_ui.py`, `build_db.py`, `hadis.py`,
`catalog/klasik.py`, `books/klasik_serh.py`, `books/elmalili.py`, `books/risaleoku_app.py`, `books/telif.py`,
`books/erisale.py`, `ayah_links.py`, `auth.py`, `rivayet_kunye.py`, `kimlik_esleme.py`; `67bd796`: `quran.py`, `golden.py`; yalnız açıklama, kod mantığı
değişmedi). Ölçümler ve tarihli gerekçeler aşağıda ve ilgili girdilerin altında. Hangi paragrafın nereye gittiği:
çatalın eşleme listesi (raporla verildi). Yeni kural: bir alt sistemin işleyişi değişirse kendi modülünün açıklaması
güncellenir, CLAUDE.md'ye yalnız kalıcı bağlam girer.

**CLAUDE.md'den taşınan ölçümler** (değiştirilmeden):

- **Anlamsal arama, son ölçüm** (2026-10-30, 74 eser sonrası): ilk 10'da %70 / MRR 0,46; 2026-10-26'da %74 / 0,49 idi,
  farkın nedeni araştırılmadı.
- **Anlamsal arama, model karşılaştırması** (2026-10-26, ilk 10'da beklenen bölüm / MRR): kelime araması %2 / 0,02,
  kelimelerden biri %18 / 0,09, OpenAI `3-small` %26 / 0,11, `3-large` %48 / 0,27, Voyage `multilingual-2` %42 / 0,20,
  `4-lite` %42 / 0,24, `4` %46 / 0,27, `4-large` %70 / 0,40, `4-large` + bölüm yolu %52 / 0,26, **`context-4` %74 /
  0,49**, `context-4` + kelime araması (RRF) %64 / 0,38. Ölçüm temkinlidir: kaçırılan sorularda model çoğu zaman
  konunun başka bir geçtiği yeri bulur. Vektörler sağlayıcıdan 512 boyutlu int8 alınır (≈56 MB); 1024 boyutlu float16
  ile aynı isabet.
- **Altın soruların hız seti** (B7 B8 C11 D16 E19 K3 K5): son çalıştırma `20261030-200047`: 84 atıfın 84'ü doğrulandı,
  K3'te model beklenen bölümü okumadı.
- **Âyet ilişkileri:** ≈980 ilişki, ≈310'u güçlü. 2. turda 40'lık örneklemin 40'ı doğruydu; 62 karar kilitli. Âyet
  işaretleri artınca ilişkiler de arttı, yeni örneklem henüz bakılmadı. Kullanıcının örneği (Lem'alar › Otuzuncu Lem'a ›
  Altıncı Nükte › İkinci Şuâ › Birinci Mes'ele: Bakara 2:255, Hûd 11:56, Zümer 39:63) bölüm kapsamlı `isaret`'tir.
- **Rumuzat-ı Semaniye** (nurpedia'ya geçişten sonra, 2026-11-04): 125 düğüm (eskiden 73), 1.557 paragraf, 2.634 cümle;
  Mektubat'a (ve Barla Lâhikası, İşârât, Tarihçe'ye) eşlenen 75 paragraf; sayfa sonu notlarından 30 hâşiye; PDF'ten 20
  tablo. Nurpedia'nın baskısı PDF'ten daha geniş, ayrı bir baskı (5'li dizilerin %42'si ortak).
- **Hadis, Adım 0** (ana metin, 359 tekil parça, derlem sonucu): `found` 83, `partly_found` 18, `phrase_found` 41,
  bulunamayan 142, 10 harften kısa 75. Geçiş başına dayanak ve kontrol: `data/interim/hadis/adim-0.md`. Eşleşmeler elle
  doğrulanmadı. `found`'ın 5 kelime şartı: 4 ve daha az kelimede donmuş kontrolde %20'ye karşı %0,6.
- **Konu taramasının dosyası** (`dosya olc`, 2026-11-26): ilk 5 aday 40/50, ilk 25 49/50, anlamsal aramanın 5 bölümü
  32/50 (S13.13 girdisinde de var).
- **Elmalılı:** harf hatası CLAUDE.md'de "≈%7" (E6 girdisi), `books/elmalili.py`'nin açıklamasında "ayrılmış âyetlerde
  %5 civarı". İkisi farklı ölçü olabilir (bütün çözülen harfler / yalnız ayrılmış âyetler); denetlenmedi.

**Tanıtım sitesinin CLAUDE.md'deki kararları** (değiştirilmeden; CLAUDE.md'de yalnız kuralları kaldı): ana sayfa
(S2, 2026-11-09) sırasıyla giriş ve ekleme düğmeleri, sayılar, üç eklenti kartı, üç eklentili örnek cevap (claude.ai'den,
kısaltılmadan; alıntılar veritabanıyla denetlendi), karşılaştırma, kimin için, neye güvenebilirsiniz, ekleme ve
adresler, son yenilikler, kaynaklar; her eklentinin kendi sayfası (`risale.html`, `hadis.html`, `tefsir.html`, sonra
`klasik.html`); menü Eklentiler · Kurulum · Yenilikler · Çalışmalar · Belgeler, gizlilik, şartlar ve "Hata bildirin"
(`katki.html`) alt bilgide. Her platformun kurulumu, proje talimatı, sınama sorusu ve kurulum sorunları kendi sayfasında
(`claude.html`, `chatgpt.html`, `en/` karşılıkları; alt alta durmaları kafa karıştırıyordu, 2026-11-05), ana sayfanın
eski çapaları (`/#proje`…) `site.js` ile yeni sayfalara gider. Türkçe sayfalar "eklenti" der (kullanıcının kararı,
2026-11-09; önceden Claude'un arayüzündeki "bağdaştırıcı"); Claude'un menü adları ("Bağdaştırıcılar", "Özel bağdaştırıcı
ekle") ve ekran görüntülerinin açıklamaları olduğu gibi kalır, kurulum yerinde "Claude eklentilere 'bağdaştırıcı'
diyor" denir. 2026-12-03: proje talimatlarının dördü de (`site/talimat.md`, `site/chatgpt-talimat.md`, `en/`
karşılıkları) dört eklentiyi anar; kullanım şartlarının tarihi 2026-12-03; paylaşım resmi dört eklentiyi anar.

**Claude eklentisinin CLAUDE.md'deki son hâli** (2026-12-03'e kadar): yazar adı "Nur Hadimleri" ("Risale MCP" dizinde
başka bir ada benziyor); skill açıklamaları çift tırnaklı (betik denetler). Dizine gönderildi (2026-11-23, 1.0.1),
taramadan geçti, yayın istendi (2026-11-30); yeni sürüm yeniden taranır. claude.ai'de eklentiden yalnız skill'ler ve
bağdaştırıcılar çalışır. Ana skill önce `site/en/instructions.md`'den üretiliyordu (talimat değişirse betikteki
değişiklik listesi tutmaz, betik dururdu); master `0aad11e`'den beri kaynağı ayrı dosyadır,
`packaging/claude-plugin/instructions.md` (o günkü `site/en/instructions.md`'nin bayt bayt kopyası): sitenin
talimatları eklentiyi etkilemez, eklentiye geçmesi istenen talimat değişikliği bu dosyaya elle taşınır.

**Sunucuların ve simgenin CLAUDE.md'deki tarifi** (2026-12-03'e kadar; CLAUDE.md'de yalnız kurallar ve göstergeler
kaldı, makine ayrıntısı `scripts/sunucu.sh`, `scripts/tefsir-sunucu.sh` ve `docs/Caddyfile`'da): ana makine Hetzner
Cloud CAX11 (ARM, 4 GB, Helsinki, Ubuntu 24.04), genel IPv4 `95.217.21.105`, Tailscale adı `risale`
(`100.108.174.19`; SSH yalnız oradan, anahtar `~/.ssh/risale_hetzner`), güvenlik duvarı 80, 443, SSH yalnız
`tailscale0`; servisler `risale-mcp` (genel), `risale-mcp-hadis` (127.0.0.1:8001), `risale-sohbet` (:8010),
`risale-taslak` (127.0.0.1:8009). Tefsir makinesi `tefsir-mcp` (Hetzner CAX21, Falkenstein, Tailscale `100.98.98.62`,
`risale-mcp-tefsir` :8002, klasik :8003); ana makinenin Caddy'si `tefsir.` ve `klasik.risalemcp.com`'u Tailscale
üzerinden yönlendirir; eski yollar (`mcp.risalemcp.com/hadis` …) sürer, sunucu `--extra-host mcp.risalemcp.com` ile
ikisini de kabul eder. Alan adları Cloudflare'de "DNS only" (proxy uzun MCP bağlantılarını 100 sn'de keser). Açık kipin
sınırları: anlamsal arama günde toplam 2.000, istekler dakikada toplam 120 (`auth.ANON_SEMANTIC_PER_DAY`,
`ANON_PER_MINUTE`); sınır adres başına değil, çünkü claude.ai'nin istekleri Anthropic'in adreslerinden gelir. OAuth
2026-10-29'da askıya alındı: OpenAI portalı OAuth bilgisini görünce "No authentication" seçilse de ısrar ediyordu.
Simge: Claude bağlayıcının simgesini Google'ın simge servisinden kök alan adıyla alır (`s2/favicons?domain=risalemcp.com`,
2026-11-16'da görüldü): orada dördü de yeşildir; hadis, tefsir ve klasik sunucularının kendi simgesi (aynı çizim, zemin
rengi farklı: `icon-hadis`, `icon-tefsir`, `icon-klasik`; S4.6) yalnız dizin listelemesinde görünür. Sunucu başlıkları
ve dizin adları "Risale-i Nur Library", "Hadith Library", "Tafsir Library", "Classical Islamic Library" (kullanıcının
kararı, 2026-11-22; proje ve yayıncı adı "Risale MCP" kalır). Çatının simgesi kemerli aynada kırmızı kapaklı kitap:
asılları `site-ayinedar/icon*.svg`, boyutları `scripts/ikon-ayinedar.sh`; eklentilerinkiler ayrı, `scripts/ikon.sh`.

**B14 kapandı** (2026-12-03, kullanıcının bildirimi: "kendiliğinden çözülmüştü"); PLANLAR'daki tarifi:
- B14 **Sohbetin SVG'leri görünmedi** (S17.2 denemesinde kullanıcı buldu, 2026-11-29; kullanıcı "sonra çözeriz" dedi):
  kullanıcının tarayıcısında (yerel deneme sunucusu, gizli pencere, koyu tema, 1920 genişlik) ayna figürü ve sol üstteki
  simge görünmedi; ekran görüntüsü `~/Videolar/2026-11-29_15-24.png`. Başsız Brave'de aynı sayfa (koyu tema dahil)
  ikisini de 200 ile yüklüyor, canlıda da görünüyor. Bakılacaklar: tarayıcı ve koruması (Shields, reklam engelleyici),
  Ağ sekmesinde iki isteğin durumu, deneme sırasında yerel sunucunun yeniden başlatılması.

**B16 kapandı** (kullanıcının kararı, 2026-12-03; kalan kararlar PLANLAR › B18 ve B19). PLANLAR'daki tarifi ve
cevap kusurlarının listesi:
- B16 **Okuma turları** (kullanıcının isteği, 2026-12-02): tefsir kimliklerinin değişmesi (A6), siyer ve fıkıh (E9,
  E10) gibi değişikliklerden sonra cevaplar tur tur okunur. B15.8–B15.10 (cevap kusurlarının ölçüsü, araç ve veri,
  talimat) buraya katıldı. **Her turda 5 soru, her turda farklı sorular** (kullanıcının kararı: az soru, derin
  inceleme). Bir tur:
  1. **Sorular:** turun 5 sorusu kullanıcıya gösterilir, onayla donar (`tests/golden/b16_turlar.json`, tur başına).
     Her soru iki yoldan sorulur, ikisi ayrı okunur: eklenti yolu (`claude -p`, Haiku, dört bağdaştırıcı) ve sohbet
     (`sohbet olc`, genel sayfa, bütün kütüphaneler).
  2. **İnceleme:** her cevap araç günlüğüyle okunur; alıntı kitapta mı, atıf doğru mu, okunmadan söylenen var mı,
     tercüme damgalı mı, araçlarla denetlenir.
  3. **Tespit:** kusurlar aşağıdaki başlıklara (yenisi yeni başlık) ve kusuru doğuran katmana göre (araç ya da veri,
     talimat, model) kanıtıyla tek tabloda; ne düzeltileceğine kullanıcı karar verir.
  4. **Düzeltme:** önce araç ve veri, sonra talimat (kural yığılmaz, tek kusur için tek cümle,
     `sohbet-talimat-olcusu`; eklentinin talimatı `server.py`'de MCP'de bayt bayt, sohbetinki ayrı düzeltilebilir).
     Turun 5 sorusu yeniden sorulur, kullanıcı önce ve sonrayı yan yana okur.

  Turlar:
  - **Tur 1** (onaylandı ve soruldu, 2026-12-02): SY02 ilk vahiy, SY11 Peygamberimizin ahlâkı siyer kitaplarında, FK03
    teyemmüm, FK10 kadına dokunmak abdesti bozar mı, G1 Âyetü'l-Kürsî'deki "kürsî" müfessirlerde. Bulgular
    `data/interim/b16/tur-01/bulgular.md` (sistemden 8, talimat ya da modelden 9 başlık). Kullanıcının kararı: A1–A4,
    Kiril harfleri ve iki talimat cümlesi düzeltilir, A5 kalır, A6 için klasik eserler tefsir gibi bölünür (deneme
    `a6-deneme.md`). Düzeltildi ve yayında (2026-12-02), tur yeniden soruldu: `tur-01/once-sonra.md`. Y1 (baskının noktası
    özneyi önceki parçada bırakıyor) kullanıcının kararıyla araçta düzeltildi.
  - **Tur 2** (2026-12-02): HD06, KL10, FK06, SY04, BL15; B1–B3 düzeltildi, yayında (`KAYIT.md` › B16 Tur 2).
  - **Tur 3** (2026-12-02): AY02, HD07, KL09, AH19, FK23; C1–C4 ve C8 düzeltildi, yayında (2026-12-02 22.51)
    (`KAYIT.md` › B16 Tur 3). Bekleyen: C7 (Fihrist özet satırları), ters okumanın ikinci ölçüsü (FK10 iki modelde
    üçer kez önerildi; kullanıcı 2026-12-03'te "şimdilik gerek yok" dedi), eklentinin fıkıhta hüküm vermesi B18.3'te.
  - **Gece turları, Tur 4–30** (kullanıcının kararı, 2026-12-02; gece 2026-12-02/03, sabah kullanıcı durdurdu): 135 yeni
    soru (`b16_turlar.json`'da 21–155), her biri iki yoldan; ≈60 sistem düzeltmesi testli ve ayrı commit'te
    (`gece-20261203` dalı, 2026-12-03'te master'a alındı), kullanıcının kararını isteyenler
    `data/interim/b16/gece-20261203/kararlar.md`'de (94 kayıt, 67 ayrı madde) → B18 ve B19. Ayrıntı `KAYIT.md` › B16
    gece turları. Sonraki tur B18'den sonra.

  Cevap kusurları (E9.4/E10.5'in örnek soru değerlendirmesinden, 32 cevap; S22'nin 156 cevabı ve E10'un ölçüsü de aynı
  kusurları gösterdi). Kanıt: `data/interim/ornek-sorular/puan-e9-*.json`, `ozet-e9/`, `puan-*.json` (S22),
  `data/interim/golden/20261202-*`.
  1. **Etiketsiz tercüme:** tırnak ya da ayraç içinde Türkçe karşılık, "Yapay zekâ tercümesi" damgası olmadan (SY01,
     SY05, SY06, SY08; sohbette F6: Türkçe özet tırnakla verildi, "doğrulanamadı" düştü).
  2. **Tercümesiz Arapça:** genel okuyucuya ağır, alıntının Türkçesi yok (SY02, SY07, SY12, SY13, FK04, FK06, FK07,
     FK09, FK13, FK14).
  3. **Kaynak seçimi:** siyer sorusunda siyer kitabına bakmadan yalnız hadis (SY02, SY07, SY10, SY12, SY16); fıkıhta
     bir mezhep okunmadan "dört mezhep" ya da "ortak unsurlar" demek (FK03 Şâfiî yok, FK06 Hanefî yok, FK14 Mâlikî yok,
     FK05 Mâlikî yalnız İbn Rüşd'den).
  4. **Araçsız cevap:** kısa sorularda araç çağırmadan hafızadan (FK03, FK12 ilk sorulduğunda; S22'nin ilk turunda
     kelime ve kişisel tavsiye soruları).
  5. **Sorudan kayma:** "nasıl anlatılır" sorusunda okuyucuya anlatma tavsiyesi, konu dışı "ilkeler" bölümü (SY10,
     SY13); cevabı okuma günlüğüyle ("şu bölümü okumadım") açmak (FK07, SY11).
  6. **Atıf düzeni:** Kaynaklar'da kullanılmayan kaynak, aynı kaynağın tekrarı, "[1, 2 … devamı]" gibi atıflar, numara
     düzeltme notu, satır başına düşmüş numaralar (SY01, SY02, SY03, SY12, SY16, FK01, FK14, FK15).
  7. **Yanlış okuma:** kitabın sözünü ters anlamak (FK10: Mecmau'l-Enhur'un "bozmayanlar" satırını "bozar" diye okudu),
     yanlış tercüme (SY11, SY14: Cebrâil'in sözü Peygamber'in cevabı gibi), kütüphanede olmayan kaynağı anmak (FK10:
     Diyanet meali), mezhep görüşünü fazla genellemek (FK09).
  8. **Katmanın sahibi:** metin katmanı hâşiye sahibine (FK02, FK04, FK05, FK03): 2026-12-02'de araç düzeyinde düzeldi
     (`author` sözün sahibi, `work_author`); bu aşamada yeniden ölçülür.

**B16 gece turları: Tur 4–30** (kullanıcının kararı, 2026-12-02 akşam: "gece boyunca … her seferinde bir sonraki tur
için 5 soru seçsen … bariz araç ve sunucu tarafında düzeltilebilecek sorunları düzelterek ilerlesen, benim kararım
gereken hataları da bir kenara listelesen"; sınır yok, yalnız 5 saatlik pencere dolarsa beklenir; sabah 2026-12-03
kullanıcı Tur 30'dan sonra durdurdu). Düzen: tek tur, tek çatal; çatal `gece-20261203` dalını alır, turun 5 sorusunu
sete (`tests/golden/b16_turlar.json`, `tur: N`) ekler, iki yoldan sorar (eklenti `scripts/b16-sor.py N`, Haiku, dört
bağdaştırıcı; sohbet `SOHBET_GENEL=1 … sohbet olc … --kutuphane tefsir,hadis,klasik --kip otomatik`), okur, bariz
araç ve sunucu hatasını testli, ayrı commit'te düzeltir, turu yeniden sorar; kullanıcının kararını gerektireni
(talimat, model, kimlik değişikliği, yeni kaynak, hadis künyesi, kullanıcının önceki bir kararı) kararlar dosyasına
yazar. Yayın ve push yok. Main her turdan sonra dalı ileri sarar ve pencereyi yoklar (`d1-prova.limit_probe`). 5
saatlik pencere gece boyunca %53'ü geçmedi, haftalık %74'ten %80'e.
- **Sayılar:** 27 tur, 135 soru (sette 21–155), 270 cevap; ≈60 sistem düzeltmesi, 93 commit, 48 dosya; testler 978'den
  1050'ye (1 atlandı). Dosyalar `data/interim/b16/tur-NN/` (`bulgular.md`, `once-sonra.md`, dökümler), kararlar
  `data/interim/b16/gece-20261203/kararlar.md` (94 kayıt, 67 ayrı madde), yayın notları `yayin-notlari.md`, gece
  başındaki yayına göre araç farkı `tur-27/arac-farki.md` (genel 23/97, hadis 13/39, tefsir 6/29, klasik 7/43 çağrı;
  hepsi bir tura bağlı, talimat ve şema farkı yok).
- **Düzeltmelerin türleri:**
  - **40 bin karakter sınırı** (Tur 7, 12, 25, 26): `read_section`, `find_ayah`, `get_outline` (derinlik sığana
    kadar düşer; Celâleyn ≈1 milyon, Kurtubî 583 bin karakterdi), `get_passage` (önce bağlam, sonra aralığın sonu),
    `read_chapter`, `get_parallels`. Kalan tek aşım `risale://outline` kaynağı (K26.1).
  - **Sessiz boş sonuç yerine açıklamalı hata:** öbür kütüphanenin kimliği (Tur 4, 6, 24), bölüm kimliğiyle
    `get_passage` (Tur 8) ve `search` (Tur 25), cümle numarası aşımı (Tur 9, tefsirde parça kimlikleriyle Tur 27),
    yanlış kitap ve eser kimliği (Tur 25, 28: en yakın kimlik), paragraf kimliği (Tur 30), kısa Arapça söz (Tur 29),
    sonuçsuz aramanın ipuçları (tırnaklı başlık Tur 16, kök `*` Tur 22, kelimeler ayrı ayrı geçiyor Tur 25).
  - **Osmanlıca tekrarlar yer sayılmaz:** `find_hadith` (Tur 10, 17), `get_hadith` (Tur 16), `find_ayah` ve
    `get_ayah` (Tur 18), âyet bağları (Tur 20), sohbetin âyet ve hadis dosyaları (Tur 6, 17); kural tek yardımcıda
    `osmanlica.split` (Tur 19): Türkçe yer varsa Osmanlıca sayılmaz (`ottoman_repeats`), yalnız Osmanlıcada geçiyorsa
    kalır ve not düşer.
  - **Hadis:** Risale hadis aracı kütüphane kimliğini verir (`hadith_library_id`, 684/700), 10 yanlış künye bağı
    kalktı (Tur 5); Elbânî'nin Sahîhu'l-Câmi künyesi tek künye (Tur 4); kaynakçanın hadis satırı kütüphane rivayetini
    sayar, 46 yanlış "doğrulanmadı" kalkar (Tur 9; K9.2, kullanıcı onayladı 2026-12-03); `search_hadith` bitişik
    eşleşmeyi öne alır (Tur 23) ve eşleşen sözün çevresini verir (`match`, Tur 24); `get_hadith` kitabı ve bâbı verir
    (`chapter`, Tur 26); hadis sunucusu `hadis:<kitap>/<numara>` bağlarını yükler (Tur 27, hadis.db kuruldu).
  - **Araç alanları:** `get_passage` `signatures` (Tur 13), şerhte ayraçlı asıl metin `base_text` (Tur 15), mecmua
    verilen arama ana cilde eşlenmiş metni de arar `in_main_volumes` (Tur 21), eser verilen aramada kelime başı
    denemesi o eserin sayısıyla (Tur 20), parça birimli eserde imleç parça kimliği (Tur 14), okunan pay bağlamı da
    sayar (Tur 27).
  - **Sohbetin sayfası:** öbür kütüphanenin alıntı ve işaret onarımları (Tur 6, 7, 12, 14), çift ve kümelenmiş
    işaretler (Tur 6, 17, 19, 26), boş ayraç ve boş `>` satırı (Tur 11, 14, 26), yanlış "kaynağı gösterilmemiş söz"
    uyarıları (başlık Tur 13, 21; âyet adresi Tur 14; Latin harfli okunuş Tur 16, 23), işaretsiz söz önce kendi
    kaynağında aranır (Tur 22), âyet kartı (Tur 22, 27).
  - **Veri, kimlik değişmeden:** İbn Hişâm'ın ayraçsız adresli âyetleri Kur'ân metniyle doğrulanıp işaretlenir (6 →
    665; Kurtubî'de 335, tefsir.db kurulunca; Tur 28, klasik.db kuruldu); OpenITI'nin sayfasız ön metin işareti
    (`PageV00P000`) sayfa sayılmaz, yedi tefsirde 491 cümle ve 29 birimde "cilt 0, s. 0" kalktı (Tur 30, JSON'lar
    yeniden ayrıştırıldı).
- **Hatalar:** Tur 9'un D2'si kullanıcının "(doğrulanmadı)" kuralına dokundu (sonraki turlara "önceki karara dokunan
  düzeltme kararlara" hatırlatması eklendi; K9.2 sabah onaylandı). Tur 16'nın Osmanlıca süzgeci yalnız Osmanlıcada
  bağlı rivayetlerin yerlerini siliyordu, aynı turda ve Tur 17'de düzeltildi. Çatalların bekleme döngüleri kendi komut
  satırını `pgrep -f` ile eşleştirdiği için bitmedi, sabah elle durduruldu.
- **Sonuç:** turlar ilerledikçe bariz araç hatası azaldı, kullanıcının kararını isteyen veri sorunları arttı. Kararlar
  B18 (veri paketi, 27 karar) ve B19'a (hadis) ayrıldı (kullanıcının kararları, 2026-12-03); yalnız izlenecekler
  plana alınmadı. Dal 2026-12-03'te master'a alındı (7de36c3).

**B16 Tur 3: bulgular ve düzeltmeler** (kullanıcının kararları, 2026-12-02; ilk çatal, main ve çatallar düzeniyle;
yayında 2026-12-02 22.51, E7 ile birlikte):
- Sorular AY02 (Bakara 286), HD07 (komşu hakkı), KL09 (sıfatlar), AH19 (kibir), FK23 (80 km, kasr); kaynakları G2, G7,
  G9, G19, G23. Bulgular `data/interim/b16/tur-03/bulgular.md`, önce ve sonra `once-sonra.md`, ters okuma
  `ters-okuma.md`.
- **C1 (veri):** İhyâ'nın 645 bölümünün 280'inde başlık satırı önceki bölümde kalıyordu (E5'in başlık yerleştirmesi;
  kibrin ilmî tedavisi kaçtı). Bölüm başlık satırında açılır, kitap girişindeki bâb listesi bölüm açmaz, ardındaki
  paragrafların doğrulamadığı uzak ileri eşleşme reddedilir (`books/klasik_serh.py`); kalan 14 içindekiler listesi.
  Sıra değiştiği için bölümler yeni kimlik aldı (`ihya/k29/8`…); eski kimlikler eşlemeyle (`kimlik_eslemesi/
  b16d-20261202/`: 20.192 tek parça, 407 yaklaşık, 19.489 eski `c` zincirle, 643 bölüm takma adla). Klasik profil
  `--accept-id-changes`, vektörler 10.522 cümle (0,97 M token).
- **C2 (araç):** parça birimli eserlerde `read_section` paragraf kimliğini göstermez (`p` paragraf ile `p` parça
  karışıyordu); kimlikler ve `next_cursor` değişmedi.
- **C3 (sohbet):** tefsir, hadis ve klasik alıntısı da önce işaretin metninde yakın karşılığıyla onarılır, olmazsa o
  kütüphanenin aramasıyla aynı eserde yerine taşınır, o kütüphanenin `cite`'ıyla yeniden denetlenir.
- **C4 (araç):** `get_passage` sayfa sonunda noktasız biten parçaya `continues`, öncesi öyle biten parçaya
  `continues_from` ve not koyar (A6 kuralı ve kimlikler değişmedi).
- **C8 (sohbet):** "Yapay zekâ tercümesi:" damgasından sonraki tırnaklı söz modelin tercümesidir, alıntı diye
  denetlenmez (`sohbet.marks`); damgasız söz eskisi gibi denetlenir. Kullanıcının 11-28 cevabından çıktı.
- **C5, C6** (Muvatta'nın sayfa işareti, Kenz 25613'ün notu) E7 çatalında; C6'yı model okur, denetçi yok (kullanıcının
  kararı). **C7** (Fihrist özet satırları asıl metinle yarışıyor) bekliyor.
- **Sohbetin doğrulanamayan alıntılı cevapları** (deneme haftası 6/147): gizlilik sözü ("yalnız sahibine gösterilir,
  ekip okumaz") gereği yalnız kullanıcının kendi 2 cevabı okundu, öbür 4'ünün (1 hesapsız, 3 başka hesap) yalnız
  sayaçlarına bakıldı. Biri bugünkü kodla onarılıyor, öbürü C8.
- **Ters okuma** (sohbet, Haiku; FK03, FK10, KL10, KL09): FK10 üç koşunun üçünde ters, öbürleri ilk koşuda ters,
  sonrakinde doğru. Sonnet 5.5 dördünde ters okumadı (0,10–0,13 $ soru başı, ≈10 kat; FK03'te hiç okumadı, önizlemeden
  aldı); doğrudan karşılaştırılabilen yalnız FK10. Talimata kural eklenmedi; model değişikliği için ölçü yetmez
  (öneri: FK10 iki modelde üçer kez).
- **Eklenti fıkıhta hüküm verdi** (FK23, Haiku, tek mezhep): kural `KLASIK_INSTRUCTIONS`'ta var; kullanıcının kararıyla
  talimat değişmez, sonraki turda izlenir.
- Yeniden soruş: AH19 iki yolda ilmî tedaviyi okudu, FK23 sohbet üç mezhep ve Risale (hüküm yok), HD07 sohbet Arapça
  ve damgalı, KL09 ve AY02 ters okuma ve doğrulanamayan alıntı yok. Sohbet ≈0,12 $, Sonnet ölçümü 0,46 $.

**B16 Tur 2: bulgular ve düzeltmeler** (kullanıcının kararları, 2026-12-02; yayında 19.45, `yayin.sh` ile ilk gönderim: klasik, tefsir-kod, risale-kod, hadis-kod, commit 8ccf8aa; araç farkı yalnız klasikte, beklenen 15):
- Sorular HD06, KL10, FK06, SY04, BL15; bulgular `data/interim/b16/tur-02/bulgular.md`. İyi: FK06 sohbet (müftü yerinde),
  HD06 iki yol, BL15 ve SY04 sohbet. Model: sohbet KL10'da "ilim ma'lûma tâbidir"i ters verdi (üçüncü ters okuma,
  Haiku); eklenti FK06, BL15, SY04'te okumadan bilgisinden cevapladı.
- **B1 (sohbet):** "kaynağı gösterilmemiş söz" uyarısı okuyucunun sorusundaki söze, öbür kütüphanenin tercümesinin
  ardındaki işaretsiz açıklama paragrafına ve düz "Yorum:" satırıyla açılan yoruma düşmez (`unmarked_quotes`
  `question`, `_foreign_paragraphs`, `OWN_HEADING`).
- **B2 (cite):** aynı kimlik ikinci kez gelirse ilk numarasını alır (`same_as`), Kaynaklar'da bir kez
  (`citations.number_sources`, `hadis_library.cite_reports`).
- **B3.1:** Miftâhu'l-Ulûm parçaya (`Plan.parts`: sayfa sınırında birleşmez; 300'ü aşan birim 83 → 5); kalan klasik
  eserlerde A6 kuralı birim değiştirmiyordu. Eşleme `b16b-20261202` (2.237).
- **B3.2:** nokta ve virgülü olmayan dört baskı (Şerhu'l-Makāsıd, Telvîh, Mevâkıf, İhyâ) söz başlarından bölünür
  (`sentences.StartsRule`, `klasik_serh.PART_RULES`: فإن قيل، قلنا، وأما…, yeni konuşanı açan "وقال", çıplak "قال"
  yalnız Makāsıd'da; "كما، حيث، قوله…"dan sonra bölünmez; 120 kelimeyi aşan birimde, önce 25, sonra 8 kelime).
  Deneme ve örnekler `b3-deneme.md`, `b3-2-deneme.md`. 300'ü aşan birim: Makāsıd 248 → 132, Telvîh 141 → 66, Mevâkıf
  255 → 147, İhyâ 304 → 212. Eşleme `b16c-20261202` (37.074 eski kimlik, yaklaşık yok); vektörler 17.938 (2,57 M
  token; Miftâh'la 20.413, 2,84 M). Klasik araç çıktısında beklenen farklar: `cite find_ayah get_outline get_passage list_works read_section
  search`.

**B17: ortak yayın akışı** (kullanıcının isteği, 2026-12-02: "birden çok session'la çalışıyorum, her şey birbirine
karışıyor, özellikle deploylar"). Sorun: deploy betikleri çalışma ağacını gönderiyordu (başka oturumun commit
edilmemiş yarım işi de giderdi; B16'da klasik ve tefsir bu yüzden elle temiz worktree'den gönderildi), kilit yoktu,
yayında hangi commit'in olduğu kayıtlı değildi (eski dalda çalışan oturum, özellikle `--sohbet`'le, başkasının
gönderdiğini sessizce geri alabilirdi). Yapılan:
- `scripts/yayin.sh <hedef…> --not "<iş>"`: hedefler `risale`, `risale-kod`, `sohbet`, `site`, `hadis(-kod)`,
  `tefsir(-kod)`, `klasik(-kod)`, `taslak`; `durum`, `--bekle`, `--deneme`. Ortak kilit ana kopyada
  (`data/logs/yayin/kilit`, flock; tutanın bilgisi `kilit.bilgi`), günlük `data/logs/yayin/gunluk.tsv`.
- Gönderim yalnız master'ın commit'inden: ayrı yayın ağacı `.claude/yayin-agaci` (ayrık HEAD, kendi `.venv`'i;
  `data/*`, `.env`, `.env.sunucu` ana kopyaya bağlantı). Çağıranın HEAD'i master'da değilse durur; commit edilmemiş
  değişiklikleri "gitmeyecek" diye listeler.
- Sunucuda yayındaki commit `.yayin-kod` (risale makinesi, tefsir makinesi, taslak kullanıcısı) ve `.yayin-site`
  dosyalarında; master'ın atası değilse gönderim durur. Gönderilmeden önce yayına girecek commit'ler listelenir.
- `deploy.sh`, `tefsir-sunucu.sh gonder`, `taslak-sunucu.sh gonder` doğrudan çalışmaz (`YAYIN_AGACI` yoksa durur;
  acil durumda `YAYIN_ELLE=1`). `site-uret.py yayinla --gonder` artık commit eder (önce etmiyordu), zamanlı yayın
  `site-ayinedar/`'ı da commit'e katar; ikisi `yayin.sh site --bekle` ile gönderir.
- Proje skill'i `.claude/skills/yayin/SKILL.md`: her oturum deploy denince onu okur.
- Denendi: kapılar, `durum` (dört işaret de ulaşıldı, boş), `--deneme` ile ağaç kurulumu, sahte kilitle çakışma
  (kod 75, tutanın bilgisi) ve `--bekle`. Gerçek gönderim yapılmadı: ilk gerçek gönderim işaretleri yazacak.

**B16 Tur 1: düzeltmeler ve yeniden sorma** (kullanıcının kararları, 2026-12-02; yayında 15.43):
- Sorular SY02, SY11, FK03, FK10, G1 (`tests/golden/b16_turlar.json`), iki yol: eklenti (`scripts/b16-sor.py`) ve
  sohbet (`sohbet olc … --set tests/golden/b16_turlar.json`). Bulgular `data/interim/b16/tur-01/bulgular.md`, önce ve
  sonra `once-sonra.md`.
- **Klasik eserler parçaya (A6'nın kuralı):** `klasik_fikih._pieces` yalnız sayfa işareti taşıyan satırı düşürüyordu,
  sayfa sınırında cümle yarıda bölünüyordu (Bidâye'de Mâlikî görüşü yanlış okundu). Deneme
  `scripts/b16-klasik-parca.py` (`a6-deneme.md`). Kural: noktalama yoğunluğu ham satırlardan (100 kelimede . ؟ !);
  `SOURCE_PARAGRAPHS_BELOW` (2,5) altındaki eserde (Reddü'l-Muhtâr, Mecmau'l-Enhur, Merâkı'l-Felâh, Muğni'l-Muhtâc,
  Desûkî, Kayrevânî, Keşşâf, Ravz) kaynağın paragrafı korunur, öbürlerinde sayfada bitmemiş paragraf birleşir; birim
  parça (`p`). 14 eser, 256.641 eski kimlik `kimlik_eslemesi/b16-20261202/`; vektörler 40.030 (2,06 M token).
  Eski kimliğin notu artık eşlemesinin tarihini ve sebebini verir (`library.RENUMBERED`, `sentence_aliases.note`).
- **Sohbet:** A1 ":" ile biten satırın sonundaki âyet işareti âyetin kendisi olur (`_after_colon`; S13.11'in sarkan iki
  nokta kuralı âyet işaretine dokunmaz); A2 önekli araçlar kendi öneklerini atar (`kutuphaneler.own_ids`); A3 tırnaklı
  Arapça söz Kur'ân'da tek yerdeyse ya da cevapta işareti geçen âyetteyse âyete bağlanır (`_in_quran`); A4 aynı
  numara aynı cümlede bir kez (`_same_sentence`); Latin kelimenin içindeki Kiril harfi okunuşuyla Latine
  (`latin_words`). A5 (başlığın Türkçesine uyarı) kullanıcının kararıyla kaldı.
- **Talimat:** tercüme damgası yalnız tercümeye (dört sunucu); genel fıkıh sorusunda müftüye havale yok (klasik ve
  sohbet). Haiku'da ikincisi tutmadı (sohbet FK03, FK10).
- Yayın: klasik ve tefsir makinesi bu oturumdan (temiz worktree'den, B9'un onaysız dosyaları gitmesin diye); ana
  makine B9 oturumunun tam deploy'uyla (`yayin-20261202-153716`, B16 içinde).
- Y1: baskının noktası özneyi önceki parçada bırakıyor (Bidâye `p032`/`p033`); iki yol da yanlış okudu. Kullanıcının
  kararıyla `get_passage` ortadan başlayan parçayı (harf-i cerle, أو، إلا، أي، لأن ile; `library.MID_THOUGHT`) önceki
  parçasıyla ve notla verir (klasik ve tefsir yayında). FK10 yeniden: eklenti doğru okudu, sohbet iki parçayı birlikte
  okuduğu halde yine ters verdi (Haiku).

**B15.1–B15.7: düzeltmeler** (kullanıcının önerileri ve kararları, 2026-12-02; bitti aynı gün, yayında 12.23):
- B15.1 Çatının ana sayfası (`site-ayinedar/index.html`, `en/`): "Sohbete başlayın" sloganın hemen altında, tanıtım
  ile "Ücretsizdir, reklam yoktur…" tek paragraf, altında "Nasıl çalışır?" (İngilizcede bağdaştırıcı düğmesi). CSS
  değişti: `ASSET_VERSION` 16.
- B15.2 Sohbetin Kaynaklar panelinde başlık sabit (`metin-bas`, yapışkan): yol, kaynak adı, "Türkçesi" ve "Lügat"
  (`metin-araclar`); uzun yol üç satıra kısalır, dokununca açılır; ipuçları metnin başında küçük satır.
- B15.3 "Türkçesi" seçim yokken yalnız vurgulu (alıntılanan) cümleleri çevirir; "Bütün metnin", "Kalan", "Sıradaki 8"
  kalktı, vurgulu cümle kalmadıysa düğme "Çevirmek için bir yer seçin" der (`trTargets`). Okuma platformunun
  Müfessirler bölümünde vurgu yok, orada eski kural (ilk 8 cümle) kaldı.
- B15.4 Yeni konuşmada örnekler değişince kayma: geniş ekranda örnek kutusu olabilecek en uzun kartlara göre yer ayırır
  (`reserveExamples`, ölçüm gizli kartla), dar ekranda "Başka örnekler" kartların üstünde. Ölçüldü: 25 değişimde
  ayna, başlık, düğme aynı yerde.
- B15.5 Elbânî (bir kullanıcının geri bildirimi; kullanıcının kararları: Elbânî ve Zübeyr Ali Zâî çıkar, Şuayb
  el-Arnaût kalır, nâşir künyeleri kalır). İbn Hibbân (el-İhsân) baskısının ta'lîkı üç parçaydı: Elbânî'nin hükmü,
  "S"den sonra Şuayb el-Arnaût'un hükmü, Şâmile'ye aktaranın notları. `hadis_openiti` işaretleri okur (`_ihsan_mark`):
  "Z (n)" (Bâvezîr numarası) ve Elbânî'nin hükmü alınmaz (11.811 paragraf), Şuayb'ınki ayrı katman (7.227 rivayet).
  Baskının açıklama satırları rivayet sayılıyordu (`ihsan/1`–`3`; gerçek rivayetler `-2` almıştı): atıldı,
  `ihsan/1-2` → `ihsan/1` (bağı yoktu). Notlara karışmış 7 bâb başlığı yaprak bâb (`…/x001`, ayrı sayaç: öbür
  bâbların kimlikleri kaymadı; bir yerde kitâb ve bâb adı başlığa katıldı). Hadis manifestosu kabul edildi (3 silinen,
  7.198 metni değişen: "Z" düştü). Vektörler: 7.199 yeniden (0,61 M token). Risale sunucusunda Hadith API dereceleri
  `hadis.EXCLUDED_GRADERS` ile süzülür (Elbânî 168, Zübeyr Ali Zâî 168 rivayetteydi; bir Tirmizî rivayeti dereceli
  değil artık). Eşleme yeniden koşuldu: eş-Şemâil'in bir bağı geldi (E10'dan beri koşulmamıştı). Salim el-Hilâlî
  de çıktı (Elbânî'nin talebesi, 8 rivayet; kullanıcının kararı, aynı gün).
- B15.6 Genel sayfada Risale-i Nur kapatılabilir (Ayarlar › Kütüphaneler; tarayıcıda `sohbet:risale-kapali`).
  Sunucu (`Chat.ask` `risale_off`, `Closed`): Risale araçları gitmez (Kur'ân'ın `get_ayah`'ı kalır), talimatın Risale
  kuralları düşer, `kutuphaneler.RISALE_CLOSED` eklenir; öbür kütüphanelerin ve Kur'ân'ın sonuçlarından Risale alanları
  süzülür (`kutuphaneler.trim`, `RISALE_KEYS`: tefsirde `risale`, hadiste `in_risale`, klasikte `risale_refs`,
  `in_risale`, `get_ayah`'ta `quoted_in_works`, `linked_in_works`); `search_all`, âyet ve hadis dosyası, konu taraması
  ve kavram ekinin lügatı Risale'yi atlar; Risale'yi anan tarama da kapalı Risale'ye gitmez. "Risale-i Nur'dan" modu ve
  kalıcı seçimi Risale'yi açar; öbür kütüphane açık değilse Risale açık sayılır (sayfada son açık kütüphane kilitli).
- B15.7 Klasik eserlerin ilim grupları "Klasik eserler"in altında alt seçenek (Fıkıh 11, Siyer 5, Kelâm 3, Tasavvuf
  2, Belâgat ve dil 5; `kutuphaneler.klasik_groups`); kapalı grubun eserleri sonuçlardan süzülür, o eserlere okuma ve
  gruba arama çağrısı reddedilir (`closed_call`), talimat söyler (`groups_note`); hepsi kapanırsa Klasik kapanır.
  Uçtan uca deneme (`sohbet sor "Tevekkül nedir?" --risale-kapali --kapali-gruplar tasavvuf`): cevapta Risale ve İhyâ
  yok. Arayüz denemesi 100/100. Gizlilik sayfaları tarayıcıda kütüphane ve mod seçiminin durduğunu söyler
  (`POLICY_DATE` 2 Aralık 2026).

**A6, B3, E6: "Sıradaki"deki son hâlleri** (2026-12-01, değiştirilmeden taşındı):
- A6 **Tefsirin lemma düzeyi** (kullanıcının kararları, 2026-12-01; B3'ün uzun cümle araştırmasından doğdu, B3 ve
  E6 bunun içinde, tek tefsir kurulumu). Bulgular: tefsire cümleyle atıf usul değil (klasik atıf âyet, lemma ve
  baskının cilt/sayfası; OpenITI 300 kelimelik dönüm taşları, QUL yalnız âyet); modelle cümle bölme (Haiku ile
  Sonnet kör karşılaştırması, kullanıcı 10 cümle okudu: 6 eşit) asıl sorunu çözmedi, bırakıldı. En uzun bloklar
  kaynaktan değil yazıcıdan: noktasız metinde baskının paragraflarını nokta görene kadar birleştiriyordu (Bursevî'nin
  en uzun paragrafı 543 kelime, bizim "cümlemiz" 3.407); birleştirme yalnız sayfa sınırında gerekli (Shamela sayfada
  cümle ortasından keser). Kararlar: (1) **kimlikler baştan verilir, bir kez**, eski her kimlik metin konumundan yeni
  kimliğe ya da aralığa kalıcı eşleme tablosuyla çözülür (silinmez; D5 yayın dosyaları, sohbet geçmişi, paylaşımlar,
  tercüme önbelleği kırılmaz); `c010a` parça kimliği kararı bunun yerine geçti. (2) **Lemma kimliğe değil katmana
  girer**: kimlik yalnız kaynağın yapısından (birim, baskının paragrafı, noktalama); lemma "şu aralık âyetin şu
  sözünü şerh ediyor" diyen, yöntemi ve güveni olan, iyileştikçe değişen katman; "âyetin geneli" ayrı yer. Adımlar:
  A6.1 yazıcı (yalnız tefsir koleksiyonu; klasik eserlerin kimlikleri değişmez) ve kimliklerin baştan verilmesi,
  eşleme tablosu, kimlik değişikliği raporu; A6.2 kayan âyet birimleri (B3); A6.3 lemma katmanı, önce `{ }` ile
  işaretli eserler, sonra işaretsizler Kur'ân alıntısı tespitiyle, her eserde örneklemle isabet; A6.4 âyet
  kelimelerine adres (Y1.1'in Tanzil'den kurulan kısmı) ve araçlar (`get_lemma`, `find_ayah`'ta söz bilgisi),
  Âyinedâr'ın âyet çalışmasında söz düzeyi; A6.5 Bahr ve Elmalılı (E6) aynı kurulumda; A6.6 bağlar, vektörler,
  kayıt, deploy. Atıf dengesizliğine etkisi "Sonra"daki taslak hattı işinde ölçülür.
- E6 **Elmalılı'nın Hak Dini Kur'an Dili, asıl metni:** sadeleştirilmemiş, aslına sadık metin (kullanıcının kararı,
  2026-11-12: Diyanet'in baskısı yok). Müellif 1942'de vefat etti, metnin hakkı 2013'te düştü; ama harf çevirisi ve
  dizgisi baskının yayıncısınındır: kaynak seçilirken bakılır. Bir arkadaşın gönderdiği PDF'ler biçimi bozuk, son çare.
  **Karar (kullanıcı, 2026-11-22, bir avukatla görüştükten sonra):** telifi bitmiş eseri internette yayımlayan,
  onu kullanıma açmıştır; amaç ticari değil. Yazım ve imlânın hakkının saklı olduğunu **açıkça belirtmeyen** bir
  yerden alınabilir. Sıra: (1) kaynak adayları aranır (aslına sadık, sadeleştirilmemiş; metin olarak alınabilen;
  telif notu olmayan), kullanıcıya örnekleriyle gösterilir; (2) seçilenden ekleme: tefsir koleksiyonuna, âyet
  birimleriyle, Türkçe cümle bölücüyle; Türkçe anlamsal aramada öne geçmesin diye eser ya da dil seçilmeden
  varsayılan aramaya girmez (`find_ayah` etkilenmez, vefat sırasıyla sonda gelir).
  **E6.1 bitti (2026-11-23):** kaynak adayları bulundu: (A) archive.org'daki Mürşit metni (sadeleştirilmemiş, telif
  notu yok; Arapçası eski yazı tipinin kodlarıyla, çözülmesi gerekir), (B) islamilimleri.com (aynı metin, Arapçası
  silinmiş), (C) Türkiye Yazma Eserler Kurumu'nun tenkitli neşri (en iyi metin; "Her hakkı mahfuzdur": izin
  istendi, "Bekleyen"). Ayrıntı `KAYIT.md` › "Kimlikli işler" › E6.1. **E6.2 ekleme:** Aralık'taki tefsir
  kurulumunda (B3 ile, kullanıcının kararı 2026-11-23); kaynak YEK'in cevabına göre C ya da A.
- B3 Tefsirde noktalaması seyrek eserlerin uzun cümleleri (Bursevî ortalama 97 kelime) ve âyet birimlerinin %0,9'unun
  denetimden geçmemesi (`data/interim/tefsir/mvp-denetim.md`, çoğu yanlış alarm): ölçüldü, düzeltilmedi.
  **Araştırıldı (2026-11-21):** (1) **Uzun cümleler gerçek:** 300 kelimeyi aşan cümle Bursevî'de %7,3 (en uzunu
  3.407 kelime, `bursevi/48/10/c001`), Taberî %3,6 (2.002), Âlûsî %2,5, Ebüssuûd %2,3, Râzî %1,0; öbürlerinde yok.
  Sebep kaynakta: Bursevî'nin Shamela metninde hiç nokta yok, Taberî'de yalnız virgül ve iki nokta; bölücü kurala
  uygun çalışıyor. Bedeli: atıf birimi bir sayfa olur, `get_passage` binlerce kelime verir. **Düzeltmenin bedeli:**
  yeniden bölmek bu eserlerin cümle kimliklerini değiştirir ("kimlikler değişmez"); tefsir bağları (âyet birimi
  43 bin, Kur'ân alıntısı 403 bin; `links_tefsir --mvp` ≈77 dk yeniden) ve taslak arşivi (yayın dosyaları,
  kaynak tercümeleri) bu kimlikleri anıyor; D5 kuyruğu sunucuda sürerken tefsir veritabanı değişirse eski ve yeni
  taslaklar farklı kimliklere atıf yapar. **Karar (kullanıcı, 2026-11-21): Aralık'ta, D5 kuyruğu durunca yapılır**
  (2026-12-13'te ya da Bakara daha önce biterse; o zamana kadar tefsir verisine dokunulmaz). Yapılacaklar: (a) uzun
  cümle için ikinci bölme kuralı yalnız noktalaması seyrek eserlerde (eşik ve sınır işaretleri: önce ölçülür;
  kaynakta işaret yoksa Bursevî'de kaynağın satır ya da sayfa sınırı); (b) kayan âyet birimleri (`razi/30/57`,
  `razi/57/5`, `razi/68/23`, `bursevi/38/85`…; listeyi `verify`'ın düzeltilmiş hâli verir: kısa kelimeli âyet ve
  hurûf-u mukattaa yanlış alarmı kalkar); (c) eski kimlikler yenilerine çözülür (takma ad, Rumuzat'taki gibi), kimlik
  değişikliği raporu kullanıcıya; (d) tefsir bağları yeniden (`links_tefsir --mvp`, ≈77 dk), tefsir vektörleri,
  taslak arşivinin tefsir atıflarının yeni kimliklere eşlenmesi (yayın dosyaları değişmez; eşleme tablosu);
  (e) deploy (`scripts/tefsir-sunucu.sh gonder`, beklenen farklar). (2) **Âyet birimleri:** 367
  geçmeyenin çoğu yanlış alarm (âyetin kelimeleri birimde var; hurûf-u mukattaa ve kısa kelimeli âyetlerde ölçünün
  kendisi yanılıyor: `razi/53/4` "إن هو إلا وحي يوحى" birimin başında). Gerçek kayma birkaç düzine: âyetin kendi
  satırı önceki birimin sonunda, şerhi doğru birimde (`razi/30/57`, `razi/57/5`, `razi/68/23`); bir gerçek kaydırma
  `bursevi/38/85` (metni 86'nın). Etkisi küçük; düzeltmek de kimlik değiştirir, (1) ile birlikte konuşulur.
  **Kararlar (kullanıcı, 2026-12-01):** (1) uzun cümle **parça kimliğiyle** bölünür: `c010` → `c010a`, `c010b`…;
  öbür cümleler yeniden numaralanmaz, `c010` parçaların tamamını gösteren kimlik olarak yaşar (Bakara'nın yayın
  dosyaları, sohbet geçmişi, tercüme önbelleği değişmeden çalışır; eşleme tablosu gerekmez). Kayan âyet birimlerinde
  eskiler takma adla yenilerine çözülür. (2) E6 aynı kurulumda: el-Bahru'l-Muhît ve Elmalılı (YEK'ten haber yok;
  yedek yol A, archive.org'daki Mürşit metni).

**A6. Tefsirin lemma düzeyi (B3 ve E6 içinde) — kayıt** (2026-12-01; kullanıcı dışarıdayken baştan sona, okumalar
sonda). Kararlar ve bulgular:
- **Cümle değil parça.** B3'ün ölçümü: beş eserde metnin %44–79'u 100 kelimeyi aşan "cümlelerde"di (Bursevî ortalama
  97 kelime, en uzunu 3.407). Modelle bölme denendi (kör karşılaştırma, `scripts/b3-sinir-kor.py`, lab › Okumalar
  `b3-sinir-kor`: Haiku sınırların %12'sini metinde olmayan sözlerle yazdı ve 7 kez âyet ayracını böldü, Sonnet temiz;
  kullanıcı 10 cümle okudu, 6'sı eşit) ve bırakıldı: kullanıcının gözlemi "Türkçedeki gibi cümle ayrımı yok". Başkaları
  (klasik atıf: âyet, lemma, cilt/sayfa; OpenITI: 300 kelimelik dönüm taşları; QUL: yalnız âyet) cümleyle bölmüyor.
  En uzun blokları yazıcı üretiyordu: noktasız metinde baskının paragraflarını nokta görene kadar birleştiriyordu.
  Çözüm baskının kendi yapısı: noktalaması seyrek eserde (100 kelimede 2,5'ten az . ؟ !) kaynağın paragrafı korunur
  (sayfa sınırında birleştirme denendi: Ebüssuûd'da en uzun parça 593'ten 1.656'ya çıktı, bırakıldı), Ebüssuûd ve
  Nesefî'de lemma ("{…}") parça açar, Bursevî'de söz başları (örneklemdeki 10 sınırın 10'u yerinde). 300 kelimeyi aşan
  pay: Taberî %21,8 → %0,3, Bursevî %38,1 → %7,9, Ebüssuûd %16,4 → %7,3, Âlûsî %13,8 → %4,8, Râzî %7,3 → %1,7.
- **Kimlik `c` → `p`** (kullanıcının kararı: baştan verilsin; biçimi ben seçtim, kullanıcı dışarıdaydı): aynı `c` ile
  baştan numaralamak eski `c010` ile yeni `c010`'u farklı metne götürürdü. Eski 528 bin kimlik metin konumundan
  eşlendi (`kimlik_esleme.py`, `books/kimlik_eslemesi/a6-20261201/`; 2.100'lük örneklemde 2 yaklaşık), araçlar
  sessizce çözer. Kimlik kalıpları `[cp]\d{3,}` (Râzî'de birimde 999'dan çok parça). Celâleyn ve Dürr'ün bölmesi
  değişmedi ama kimlikleri `p` oldu (kayan birim düzeltmesi bütün eserlerde birim sınırlarını oynatabilirdi).
- **Kayan âyet birimleri (A6.2):** Râzî'de âyet satırından sonra tek başına "أي" satırı, Bursevî/Âlûsî'de çapanın bir
  lemma ileri düşmesi; denetim de düzeltildi (birim baskının âyet satırıyla ya da tek kelimelik lemmayla açılıyorsa
  geçer). Geçmeyen 367 → 159 (çoğu Dürr'ün senetle açılan birimi ve hurûf-u mukattaa). Geriye bakışın ilk, geniş hâli
  Celâleyn'de 221 birimi bozdu, 30 birimi birleştirdi: daraltıldı.
- **Lemma katmanı (A6.3) ve `get_lemma` (A6.4):** bkz. CLAUDE.md. Kapsam: Beyzâvî, Ebüssuûd, İbn Kesîr %98–100,
  Âlûsî, Bahr %93, Bursevî %86, Taberî %71 (senetle açılan birimler), Râzî %56 (meseleler). Künyesi başka âyeti
  gösteren ayraç alıntıdır (Taberî'de 62 bin künye). `get_lemma` iç araç; sohbetin âyet dosyasına `by_word`.
- **E6:** el-Bahru'l-Muhît (OpenITI Shamela0023591, Sıdkî Muhammed Cemîl, Dâru'l-Fikr 1420; sûre başındaki âyet
  blokları `ayah`), Elmalılı (archive.org, A yolu; 114 sûre, 711 birim, âyetlerin %95'i birimde; Arapça parçaların
  16 bininin yeri Kur'ân'da bulundu, 9 bini "çözülemedi"; çözücü Kur'ân'dan öğrenildi, harf hatası ≈%7, metne
  yazılmaz). Elmalılı'nın üç sûresi (Ahkâf, Hâkka, Fecr) birimsiz.
- **Kurulum ve yayın (2026-12-01):** tefsir bağları yeniden (`links_tefsir --mvp --db data/dist/tefsir/risale.db`;
  âyet birimi 44.579, Kur'ân alıntısı 436.050), vektörler 461.297 + 16.865 (≈35 milyon token, Voyage), tefsir
  veritabanı 834 bin parça, 517 bin bağ, 134.886 lemma, 527.928 eski kimlik. Araç çıktısı: Risale, hadis, klasik 0 fark;
  tefsir 20 çağrıda beklenen fark (yeni eserler, `p` kimlikleri, eski kimliğin notu), hata yeni değil. Gönderildi: ana
  makine `--code` (`yayin-20261201-145625`), tefsir sunucusu kod, veri ve vektör, klasik sunucusu kod. Canlıda eski
  kimlik çözülüyor, `list_works` 15 eser. Bağ kararları 94/94 geçerli.
- **Benim hatam, düzeltildi:** vektör aracına tefsir veritabanını verdim; araç depoyu ona göre budadı ve asıl depodan
  (`kisisel/vectors`) Risale'nin ve klasiklerin vektörlerini sildi. Sunucuya gönderilmiş kopyalardan (genel, klasik,
  eski tefsir) birleştirilerek kurtarıldı (`data/archive/vektor-kurtarma-20261201/` budanmış hâl); yalnız yerelde
  tutulan özel eserlerin ≈16.900 vektörü yeniden çıkarıldı (1,1 milyon token). Araç artık yalnız yerel profilin
  veritabanıyla budar.
- **Yan bulgular:** `manifest.diff`'te her eleman için küme yeniden kuruluyordu (yarım milyon değişiklikte saatler);
  `sentences.segment`'te değişken adı çakışması (hâşiye harfi); Bakara'nın yayın dosyalarındaki eski kimlikler
  `d1-prova.Sources.sentences` ile çözülür; `links check` ayraçlı eserlerde (Celâleyn, Dürr, Ebüssuûd…) atfın
  Kur'ân ayracını cümlenin "{" ayracıyla karşılaştırıp 89 bin yanlış "moved" veriyordu (A6'dan önce de).

**D16. Bakara'nın maliyet raporu ve hesap kararı — kapanış kaydı** (2026-12-01). D5 kuyruğu 2026-11-30 23.37'de
Bakara'nın sonunda kendisi durdu (154/154). Rapor `data/d1/d16-rapor.md` (sûre başına tablo dahil). Ölçülen: 9,5 gün,
birim başına 62 dk, API eşdeğeri ≈2.270 $ (birim başına 14,6 $; taslak %31, düzeltme %25, kapalı eleştirmen %19,
nisbet %13, izah %10), Max'ın haftalık penceresinin birim başına %1,6–2,0'ı (haftada ≈50–60 birim). Bulgu: maliyeti
uzunluk değil birim sayısı belirler (≈13,2 $ sabit + 100 harf başına 0,9 $, r = 0,49), yani en büyük kaldıraç bölme
kuralıdır. Kur'ân'ın geri kalanı ≈1.950 (birim Bakara kadar metin taşırsa) – 3.640 (Bakara kadar âyet taşırsa) birim,
≈28–53 bin $ ya da tek Max aboneliğiyle ≈8–17 ay; Amme cüzü 37–70 birim. **Kullanıcının kararı (2026-12-01): hesap
için şimdilik hiçbir yol** (ayrı abonelik de API de açılmaz); Max 2026-12-14'te biter, Pro'ya dönülür; Kur'ân'ın geri
kalanı "Fikirler"de kalır, destekçi ya da yeni karar gelince rapor kullanılır. Kalan kotanın kullanımı ayrıca konuşuldu.
**Yan bulgu:** 174-176'nın taslağı iletilere bölünmüştü (arada İngilizce düşünce, 6 yer tutucu kaynak), hat yalnız son
iletiyi alıp yarım taslağı yayımladı (`v1`). `d1-prova.split_draft` artık böyle çağrıyı başarısız sayar (153 birimde
yalnız bunu yakalar). Eski çalışma `provalar/174-176/gecersiz-20261126/` (KAYIT.json), birim sunucuda yeniden yazıldı.
177'nin istemindeki önceki birim özeti bozuk taslaktandı ("..."), 177 yeniden yazılmadı.

**S15. Modlar — kapanış kaydı** (2026-11-30; "Sıradaki"deki son hâli aşağıda, değiştirilmeden). Kullanıcının
kararları aynı gün: az mod (kafa karışmasın), menüde 5 mod; ders, beni sına, müzakere, karşılaştırma yapılmaz
(gerekirse sonra); siyer ve fıkıh ayrı mod olmaz; MCP hazır komutları ve skill'ler incelemelerden sonra (S4.7'nin
satırında); 1. yol: varsayılan Otomatik, okuyucu isterse seçer; "Risale-i Nur'dan" kapatılana kadar, öbürleri tek
soru; Otomatik'te kapsamı sorunun sözü belirler; duyuru yazılmaz.

Yapılan:
- **S15.1 Hadis çalışması** (`hadis_dosyasi.py`, `hadith_file`): rivayetler kelimeyle (bütün kelimeler ve son kelimenin
  sonu serbest: "بالنيات"/"بالنية"; kitap sırasıyla, kitap başına en çok iki), künyeyle (`find_by_citation`) ve
  anlamca; ilk onunun katmanları (Zehebî, Elbânî, Esed) ve Keşfü'l-Hafâ uyarısı. Risale yalnız kelimeyle ya da künyeyle
  bulunan rivayete kayıtlı bağdan ve `find_hadith`'ten (Osmanlıca ciltler hariç); yoksa dosya "Risale'yi anma" der.
  Nâşirin dipnot künyeleri `publisher_footnotes` (ilk denemede model "Risale kaynağını Keşfü'l-Hafâ gösteriyor"
  demişti). Talimat: önce kitapların ne tuttuğu, her tercüme damgalı, rivayetler birbirine tartılmaz ("asıl dayanak"
  denmez), okuyucu Risale'yi soruyorsa Risale kısmı önce. Okunmayanlar ekte. Ölçüm (genel set G5, G6, G8, G26):
  doğrulanamayan 0; G5'te Müslim, Tirmizî, Nesâî ilk ölçümde dosyada yoktu, kitap sırası ve serbest son kelimeyle
  geldi (Otomatik ölçümünde G5 5/6).
- **S15.2 Konu taraması açık kütüphanelerde** (`tarama_kutuphaneler.py`; `docs/s14-acilis-plani.md` 2.10): model
  konunun Arapça kelimelerini (`arabic`) ve Kur'ân lafzını (`arabic_query`) verir; Türkçe sorguyla anlamca arama
  Arapça metinlerde zayıftı. Tefsirde isabetler âyete toplanır (kısa aralıklar âyetlere açılır, müfessir sayısıyla):
  "ihlas"ta kelimelerle 3:179, 12:24 öne çıkıyordu, "مخلصين له الدين" ile Mü'min 14 (9 müfessir), A'râf 29 (8).
  Hadiste rivayet (kelimeyle beş, anlamca üç yer), klasikte bölüm (İhyâ'nın İhlâs bâbı önde). Kavram eki
  (`concept`): lügat (nâşirin), et-Ta'rîfât, el-Müfredât'ın kök maddesi; Risale'nin "… demektir" cümlesini mekanik
  bulmak tutmadı ("Demek" çoğu yerde "öyleyse"; takva ve sabırda sonuç yok), Risale'nin tarifi taramanın
  adaylarından gelir. Sondaki ekte kütüphane başına satır (tefsirde âyet: "Mü'min 40:14 (9 tefsir)"). Genel
  sayfadaki "Risale-i Nur'da konu taraması" adı kalktı.
- **S15.3 Otomatik** (`yonlendirici.py`; `Kip("otomatik")`, serbest soru kayıtta `hidden`): kurallar normalleşmiş
  sözde, sıra hadis → âyet → tarama; gündelik kelime olan sûre adlarında ("Nur", "İnsan") âyet sözü aranır; taramaya
  yalnız çoğul ("hangi risalelerde", "nerelerde"; "hangi Söz'de" tek yer sorar); uzun soruda yalnız son 250 harf
  (yapıştırılan metindeki "rivâyet-i sahîha" kural tetikliyordu, K1). Ölçü seti `tests/golden/yonlendirici.json`
  (48 soru, hepsi tutuyor; Risale altın sorularından yalnız K4 taramaya, T1 âyete gider). Turda `turns.auto`, cevabın
  başında "… cevaplandı · Serbest soru olarak sor". Elle seçilen taramada da kapsamı soru belirler
  (`mentions_risale`). İstekte `risale`: kalıcı "Risale-i Nur'dan" açıkken seçilen kip (tarama yalnız Risale, âyet ve
  hadis kendi kütüphanesiyle). Rehber ve Ayarlar metinleri, arayüz denemesi (Otomatik'te "nerelerde" sorusu, not ve
  düğme; hepsi geçti).

Yayın (2026-11-30): `scripts/deploy.sh --sohbet`, servis 4 sn'de açıldı, günlükte hata yok.

Sonraki düzeltmeler (2026-11-30, kullanıcının bildirdiği hatalar):
- **Kaynaklar'da vurgu:** öbür kütüphanenin alıntısına (İbn Kesîr) cevaptan tıklanınca cümle koyu değil açık vurguda
  kalıyordu: kaynağın kimliği önekli (`tefsir:…`), metin ucunun cümleleri öneksiz; `openText` öneki atarak
  karşılaştırır.
- **S15.4 "bütün yerler" eki:** yer listesi yalnız Risale'nin olduğu hâlde başlık "Kelimelerin geçtiği bütün yerler"
  diyordu. Kullanıcının kararı: liste Risale'de kalır, başlık bunu söyler ("Kelimelerin Risale-i Nur'da geçtiği bütün
  yerler"); açık öbür kütüphanelerin yalnız sayısı ayrı satırlarda, kendi Arapça kelimeleriyle ve eser başına ilk
  beş (`tarama_kutuphaneler.count_lines`; kelime aramasının `total`, `by_work`'ü). Yer listesi verilmez: tefsirde
  bir kelime binlerce cümlede geçer (sabır: tefsirlerde 2.342 cümle, hadiste 950 rivayet, klasikte 388 cümle).
  "Risale-i Nur'dan" modunda yalnız Risale.

**S20. Sohbette derin yorum** (2026-11-30, yayında). Kullanıcının fikri: taslak hattında yorum üzerine öğrenilenler
sohbette kullanılsın. Kullanıcının kararları: taslak hattına sadık kalınmaz (orada dar alanda, nakle dayalı taslak;
burada okunan yerlerin derin yorumu, nakil yok), eleştirmen turu yok (pratik değil).
- **Taslaktan alınan:** yol (D9: "nereye vardığını buluyor, nasıl vardığını bulamıyor"), kapsam ve derece (D6'nın kör
  noktası, mutlaklaştırma). «…» (taslakta takdir edilen söz) denendi, çıktı: sohbette sayfa Yorum'daki tırnaklı sözü
  eserlerde arar, bulunan işaret alır (S14.8), ayrım işarettedir; denemede model metnin sözünü de «…» içine koydu.
- **S20.1 Tarif** (`sohbet.SHAPE` › Interpretation; S19.4'ün paragrafının yerine): bağ (okunan yerlerin birlikte
  söylediği, tek tek özet değil), yol (çıkarım alıntılanan cümleden adım adım), sınır (okumalardan biri; metin demiyorsa
  "daima", "ancak", "aslında" yok), okuyucu (soruya ve bugüne dönüş, somut örnek); kural 1 metnin ne dediğini yönetir,
  kendi okuması diye sunulan çıkarım beklenir.
- **S20.2 Ölçü:** `tests/golden/yorum_sorular.json` (12 soru, kullanıcı onayladı: Y1–Y5 Risale sayfasında, Y6–Y12
  genel sayfada bütün kütüphaneler açık, kip otomatik; 8'i eski setlerden, 4'ü yeni). Hakem modeli yok: kullanıcının
  yan yana okuması (`scripts/s12-karsilastir.py <önce> <sonra> --set … --cikti …`, `--set` ve `--cikti` bu adımda
  eklendi; iki sayfanın klasörleri tek klasörde birleştirilir), sayfa `https://lab.ayinedar.org/s20-yorum.html`.
  Sayımlar (S19.4 → S20.1): yorum 154 → 172 kelime, mutlak kalıp 3,2 → 2,4/1000 kelime, doğrulanamayan kaynak 0 → 0.
  Okuma: 12 sorunun 9–10'unda yeni daha iyi (bağ ve yol görünür; kibirde Gazâlî ile Bediüzzaman'ın eleştiriye bakışı,
  hastalıkta "kazanç cevaptan gelir" ve vaadin "şekvâ etmemek" şartı), Y1 ve Y2 eşit. Yayından önce tam set:
  316/327 atıf (28 Kasım 314/329), beklenen bölüm kaçırılan 7 soru (aynı).
- **S20.3 ve S20.4 yapılmadı** (kullanıcının kararı): okuma derinliği, çaba ve "Yorumu derinleştir" düğmesi
  `PLANLAR.md` › "Fikirler"de, veriyle.

**S19. Sohbet: kullanıcının gözlemleri** (2026-11-30). Kullanıcı altı gözlem getirdi; kararı: önerilen 2, 4 ve 5
yapılır, 1 (yorum), 3 (Google girişi) ve 6 (Risale'nin önde tutulması) onlar bitince konuşulur ("Sıradaki" › S19).
- **S19.1 Odak** (gözlem 4): cevap bitince ve yeni konuşmada `els.input.focus()` telefonda klavyeyi açıyordu.
  `focusInput()` yalnız fare ve üzerine gelme olan cihazda odaklanır (`(hover: hover) and (pointer: fine)`); mod
  seçince odak sürer (okuyucunun sıradaki işi yazmak). Başsız tarayıcıda: masaüstünde odak soru kutusunda,
  dokunmatikte yok.
- **S19.2 Akış ve bitiş** (gözlem 2): akışta her karede cevabın bütün HTML'i yeniden yazılıyordu: alıntı kutuları
  yeniden kurulduğu için fare üstündeyken rengi gidip geliyordu. `morph()` (küçük bir morphdom) yalnız değişen düğümü
  değiştirir. Bitişte tur kutusu son hâliyle değişirken (adımlar katlanır, işaretler numara, âyetler metin olur)
  `replaceKeepingView()` başı ekranda görünen ilk cevap bloğunu yeni kutuda metninden bulur ve aynı yükseklikte tutar.
  Gerçek API ile ölçüldü: akışta silinen paragraf ve alıntı kutusu 0, bitişte bakılan paragraf 0,3 px oynadı. İlk
  sürümde yarım görünen blok tutuluyordu, araya âyet bloğu girince altındaki paragraf kayıyordu: düzeltildi.
- **S19.3 Hadis ve âyet çalışmasının eki** (gözlem 5): `hadis_dosyasi.hadith_places` ve `ayet_dosyasi.verse_places`
  artık taramanınkiyle aynı `:::yerler` bloğunu verir (`yerler.file_block`): 10'ar 10'ar, satırda neden
  ("sözün kelimeleriyle", "künyenin bölgesinde", "anlamca yakın", Keşfü'l-Hafâ uyarısı; Risale'de "rivayete bağlı",
  "hadis olarak alıntılanıyor"; tefsirde kelime sayısı, Risale'de cümle sayısı), okunan ve anılan yer taramadaki gibi
  işaretli kalır (önceden listeden düşüyordu). Dokununca yerin kendi metni (`kind: passage`, `api/metin`; rivayette
  senet ve metin), panelin başlığı "Sözün geçtiği yer" / "Âyetin geçtiği yer". Ek başlıkları "Sözün geçtiği yerler:
  Hadis kitaplarında N rivayet · Risale-i Nur'da M yer", "Âyetin geçtiği yerler: Tefsirlerde N birim · …". Gerçek
  veriden (Ameller niyetlere göredir; Bakara 2:255) iki genişlikte denendi.
- Yan bulgu: `scripts/sohbet-arayuz-dene.py`'nin tarama denetimi A5'ten önceki iki eki arıyordu, A5'in tek listesine
  göre düzeltildi. Arayüz denemesinin geri kalanı geçti.
- **S19.6 Risale önde** (gözlem 6; kullanıcının kararı: önerilen beş sebep düzeltilir, son bir tarama yapılır):
  yalnız genel sayfada (Risale sayfası ve "Risale-i Nur'dan" modu aynı, `tests/test_s14_genel.py`). Açılış kuralı
  ("Risale-i Nur'a göre" örneği kalktı; bir eserin görüşü diye çerçeve yalnız soru onu soruyorsa), giriş kütüphaneleri
  Kur'ân ve Sünnet sırasıyla anar, `SHAPE`'in tek müellifli maddeleri (`GENERAL_SHAPE`), okuma adımı her kütüphanenin
  aracını anar (`READ_GENERAL`), Risale'nin katmanları ve lügat kütüphane bloğunun sonunda "Risale-i Nur Library"
  adıyla (`risale_rules`), tefsir kuralında "önce" yok (`TEFSIR_GENERAL`), âyet çalışmasının genel talimatı (tefsirler
  önce, soru Risale'yi soruyorsa Risale önce; `VERSE_GENERAL_INSTRUCTIONS`), taramada her kütüphaneden 2–4 yer, araç
  sırası (get_ayah, search_all, tefsir, hadis, klasik, Risale, kipin aracı), survey, verse_file ve search_all
  açıklamaları, işaretsiz söz uyarısı ("kaynağı gösterilmemiş söz"), search_all notundaki araç adı. Genel set (26 soru):
  ilk okunan yer Risale 14 → 9 soru, öbür kütüphanelerden okuma 69 → 88, Risale'den 63 → 58, ilk satırında Risale
  anılan 8 → 4. Kalan ikisi kader ve haşir: kullanıcının kararı, oralarda Risale'ye gitmesi yerinde, talimat
  sıkılaştırılmaz.
- **S19.4 Yorum** (gözlem 1; kullanıcının kararı: öneri yapılır ve ölçülür): talimatta yorum yalnız sıra ve sınırla
  anılıyordu (`SHAPE` › Order, kesinlik maddesi, kural 1 ve 4, hadiste iki kez "kısa tut"). `SHAPE`'e "Interpretation"
  maddesi: tekrar etmez, okunan yerleri bağlar, metnin gerektirdiğini çıkarır, "neden"e cevap verir, bugüne uygular,
  farklı okumaları yan yana koyar, alıntılanan cümlelerden adım adım ve kendi okuması olduğunu söyleyerek; kural 1
  metnin ne dediğini yönetir, kendi okuması diye sunulan çıkarım serbesttir; kendi sınırını anlatan kalıplarla
  doldurulmaz. Hadis kuralındaki "kısa tut" rivayetin hükmüyle sınırlandı (genel sayfada hadis hep açık olduğu için
  her cevaba gidiyordu; hadis modu aynı). Ölçüm (önce/sonra): hızlı set yorum 151 → 189 kelime, genel set 171 → 245;
  okununca somut örnek, birden çok okuma, uygulama ve "metinde açıkça yazılı değil, ben öneriyorum" ayrımı; atıflar
  hızlı sette 90/93 → 90/91, genel sette doğrulanamayan kaynak 2 → 0.
- **S19.5 Google girişi** (gözlem 3): Brave'deki numara eşleştirme Google'ın iki adımlı doğrulaması (Brave telefondaki
  Google hesabını tanımaz); öbür telefondaki "hangi uygulamayla" ekranı o telefonun genel sorunuymuş (kullanıcının
  tespiti). Kullanıcının kararı: yapılacak bir şey yok, Brave'e not da konmaz.

**A5. Konunun geçtiği yerler: tek liste, bütün veriden** (2026-11-30, yayında; S15.4'ten doğdu). Kullanıcının
kararları: araştırmak isteyen okuyucu taramanın sonundaki listeye bakar; çıplak sayıyı kimse kullanmaz, işe yarayan
"buradan okumaya devam"dır; iki ek ("Konunun geçtiği öbür yerler" ve "Kelimelerin geçtiği bütün yerler") aynı dosyadan
çıktığı için birleşir; araç yalnız iç erişimle, herkese açmak dizin başvuruları sonuçlanınca (A5.6, "Bekleyen");
"Bu âyeti incele" soruyu yazar, göndermez; duyuru taslağı yazılır, kullanıcı yayımlar; sunucuların yeniden başlaması
onaylı. Kimlik önce yanlışlıkla A21 verildi (A19, A20 altın soru numarasıydı), son verilen A4 olduğu için A5 oldu.
- **A5.1 İç sayım aracı** `count_places` (`library.Library.count_places`, `hadis_library.HadisLibrary.count_places`):
  kelime sorgusunu tek FTS sorgusunda birim birim sayar (`search`'le aynı kapsam ve toplam); tefsirde âyete toplar
  (`VERSE_SPAN` 5'ten uzun aralık yalnız başıyla, müfessir sayısıyla sıralı), klasikte bölüm, hadiste rivayet kitap
  sırasıyla; en çok 300 satır (`PLACES_CAP`), `places_total` kesilmeden; `within` verilince konkordans (bölüm başına 20
  cümle). Hiçbir listede yok (`server.INTERNAL_TOOLS`, `_hide_internal_tools`: `list_tools` süzülür; MCP, araç çıktısı
  kaydı, sohbetin model listesi), dışarıdan çağrı "Unknown tool" (`auth.is_outside_request`: kullanım ara katmanı
  ne iç erişim ne hata ayıklama adresi olan HTTP isteğini işaretler; süreç içi ve stdio serbest). Ölçüm (yerel):
  tefsirde sabır 0,01 sn (1.622 birim), الله 0,17 sn (36.715 birim).
- **A5.2 Taramanın öbür kütüphaneleri** (`tarama_kutuphaneler`): tefsirde âyetler kelimeler ve ifade bütün veriden
  (önceden ilk 100 isabet; sabırda ilk âyetler Yûsuf 12:18, Asr 103:3, Ahkāf 46:35, 13 ve 12 müfessir), klasikte
  bölümler sayımdan ve anlamca aramadan, hadiste modele giden beş artı üç rivayet aynı, sayfanın listesi bütün
  rivayetler. Tefsirdeki sayfalı kelime aramaları kalktı.
- **A5.3 Tek ek** (`yerler.py`, cevabın markdown'ında `:::yerler` JSON bloğu; modelin geçmişine eski kısa liste):
  öbür kütüphaneler önce, Risale sonra (`dosya.py` `listing`: bütün adaylar dosyanın sırasıyla, en çok 300); satırda
  neden ("başlıkta", "13 cümlede kelime", "anlamca yakın", "13 tefsir"), okunan ve anılan yer işaretli
  (`sohbet.mentioned_fn`); sayfa 10'ar 10'ar gösterir. Arapça kelimeler ve başlıklar ayrı yön kutusunda (`bdi`).
  Paylaşım özeti ve okuma ölçümü bloğu atar.
- **A5.4 Konkordans** (`api/yerler`, `yerler.concordance`): Risale süreç içinde (kelime başı, anlamca en yakın iki
  cümle), tefsir ve klasik iç araçla; kelimeler işaretli (`yerler.marks`: aramanın normalleşmesi, Arapça önekler;
  "haşr*" "hasret"i de tutar, sayım da öyle); tefsirde âyet ve Vakıf meali, "Bu âyeti incele"; hadiste rivayetin
  metni (`api/metin`). Paylaşılan sayfada da (düğmesiz).
- **Deneme:** testler (894), arayüz `uv run --no-project --with playwright python scripts/sohbet-yerler-dene.py <blok>`
  (12 kontrol: başlık, 10 satır, daha göster, tefsir paneli, işaretler, düğme, soru kutusu ve mod, Risale, hadis,
  telefon, sayfa hatası). Yayın: `scripts/tefsir-sunucu.sh gonder --kod`, `PROFIL=klasik … gonder --kod`,
  `scripts/deploy.sh --code --hadis`: beş sunucuda araç çıktısı farksız (`yayin-20261130-120342`); canlıda dışarıdan
  liste ve çağrı reddi, iç erişimle üç kütüphane denendi; sunucuda bir tarama ("Sabır hangi eserlerde nasıl
  anlatılır?", Haiku, 0,015 $): dört liste, okunanlar işaretli (Risale 5, klasik 3), İkinci Lem'a 10. sırada.
- **Bilinen:** blok tarama cevabı başına ≈170–180 KB (dört kütüphanede 300'er satır; önceki ekler ≈50 KB); Risale'nin
  sırası dosyanınki ("M. Sabir İhsanoğlu" başlıkta "sabır" sayılıyor: ı = i, önceden de böyleydi). Duyuru taslağı
  `docs/yenilikler/2026-11-30-konunun-gectigi-yerler.md`.

Ölçüm (2026-11-30, Haiku 5.5 medium, genel sayfa, bütün kütüphaneler, mod Otomatik): genel set 26 soru, beklenen
yerlerin 73/132'si okundu (2026-11-29: 71), 41/132'si kaynakçada (36), doğrulanamayan 1 (2), 0,20 $. Risale seti 29
soru: atıf 252/268, K4 hariç (önceki koşu 284/291); 27 soru eskisiyle aynı yoldan geçer (aynı talimat ve araçlar),
fark tek koşunun oynaklığı; K4'ün 324 "atfı" taramanın bütün yerler ekinin sayılmasıdır. Raporlar
`data/interim/golden/20261130-101234-*-otomatik/`.

"Sıradaki"deki son hâli:

- S15 **Modlar** (kullanıcının kararı, 2026-11-28 akşam: S13.18 ve S14.7 tek iş; kapsamı 2026-11-30'da daraldı,
  kullanıcının kararları). İlke: mod az olur, okuyucunun kafası karışmasın; bir mod ancak sunucu modelin tek başına
  iyi yapamadığı bir iş yapıyorsa (dosya topluyorsa) mod olur. Menü (yayındaki tek sayfa, `chat.ayinedar.org`):
  **Otomatik** (varsayılan), **Risale-i Nur'dan**, **Konu taraması**, **Âyet çalışması**, **Hadis çalışması**.
  "Serbest soru" menüden çıkar: Otomatik'te kural tutmazsa soru serbest soru olarak cevaplanır.
  - S15.1 **Hadis çalışması** ("Bir söz ya da hadis yazın…"): asıl kaynak hadis kütüphanesidir (rivayetler, metin,
    dereceler âlimin adıyla, hüküm yok); Risale yalnız o hadisi anıyorsa (veride bağı kayıtlıysa) girer, yoksa cevapta
    Risale bölümü olmaz. Sunucunun dosyası (`hadis_file`), talimat, ölçü seti; mod hadis kütüphanesini kendisi açar.
  - S15.2 **Konu taramasının genişlemesi** (`docs/s14-acilis-plani.md` 2.10): açık kütüphanelerde de tarar (bugün
    "Risale-i Nur'da konu taraması", `Kip.risale_scope`). **Kavram ve terim** ayrı mod değildir, buraya katılır:
    konu bir terimse dosyaya lügatin maddesi, el-Müfredât ve et-Ta'rîfât'ın tarifi, Risale'nin tarif cümleleri eklenir.
  - S15.3 **Otomatik mod**: kurallarla (model çağrısı yok) yalnız açık durumlarda bir mod seçer (sûre adı ve âyet
    numarası → âyet çalışması, "hadis mi" → hadis çalışması, "nerelerde geçiyor" → konu taraması); emin olunamayan soru
    serbest soru olarak cevaplanır. Seçtiğinde cevabın başında tek satır not: "Âyet çalışmasıyla cevaplandı · Serbest
    soru olarak sor"; kural tutmazsa not yok. Okuyucunun seçtiği Konu taraması, Âyet ve Hadis çalışması tek soru sürer,
    sonra Otomatik'e döner; "Risale-i Nur'dan" okuyucu kapatana kadar açık kalır (alışkanlık seçimi; K2). Ölçü: bizim
    yazdığımız soru → mod seti. Kurallar yanlış götürür ya da çok kaçırırsa model seçimi düşünülür.
  - **Yapılmayanlar** (kullanıcının kararı, 2026-11-30; ihtiyaç olursa sonra): ders planı (Word) ve beni sına düğmeleri,
    müzakere, karşılaştırma. Siyer ve fıkıh ayrı mod olmaz (siyer serbest soru ve konu taramasıyla, fıkıh sınır
    kuralları talimatta her zaman); kütüphanelerinin varsayılanı ve adı E9 ve E10'da kararlaştırılır.
  - **MCP hazır komutları ve eklentinin skill'leri** kip kaydından incelemeler bittikten sonra üretilir (dizinlerde
    inceleme sürüyor, yeni sürüm yeniden taranır).

**S22. Sohbetin örnek soruları** (2026-12-01). Kullanıcının isteği: yeni konuşma sayfasındaki örnek sorular artsın ve
çeşitlensin; genel sayfada 100 soru, zayıf cevap verenler ayıklansın, en iyi 100'ü kalsın. Kararlar (kullanıcı):
- **İki liste.** Genel liste herkesin sorabileceği sorulardır; Risale-i Nur'la uğraşanların bilebileceği sorular
  (bölüm adları, temsiller, müellifin hayatı; "Bir bölümü anlamak" ve "Temsiller" grupları) yalnız Risale listesinde,
  genel sayfada "Risale-i Nur'dan" modu açıkken (Risale sayfasında hep). Mod değişince örnekler yenilenir.
- **Abonelikle sorulur**, API'den değil (kullanıcının isteği; ilk API denemesi 30 cevapta durduruldu). Adaylar
  `claude -p` ile, Haiku, genel adaylar dört bağdaştırıcıyla (risale genel profil, hadis, tefsir, klasik), Risale
  adayları yalnız Risale ile soruldu (`data/interim/ornek-sorular/sor.py`, `d1-arka.sh` ile; `d1-prova.claude_p`).
  Bu, sohbet servisinin kendisi değildir (kipler, dosyalar ve sunucunun alıntı düzeltmesi yok); kütüphanelerin soruya
  ne kadar malzeme verdiğini ölçer. Kullanıcı cevapları okumadı (kendisi gerek görmedi).
- **Seçim:** 156 genel aday (128 + ikinci turda 28: ilk turda Haiku "“Fıtrat” ne demektir?" gibi kısa kelime
  sorularında ve kişisel tavsiye sorularında araç çağırmadan kendi bilgisiyle cevap verdi; bunlar kaynağa yönelten
  dille yeniden yazıldı: "“Fıtrat” kelimesi kaynaklarda nasıl açıklanır?", "Öfkeyi yenmek hakkında neler
  söylenmiş?"). Cevaplar dört değerlendiriciyle aynı ölçüyle 1–5 puanlandı (doğrudan cevap, birden çok uygun kaynak,
  Kaynaklar, genel okuyucuya uygunluk; doğruluk denetlenmedi). 120 aday 4 ve üstü aldı: 5 puanlıların 56'sı ve 4
  puanlılardan değerlendiricinin bir kusur not etmedikleri (kendi hükmü, yanlış tercüme etiketi, konudan kayma)
  seçildi. Gruplar: Âyetler 12, Konu taraması 9, Hadisler 9, Kelimeler 8, Meseleler 8, Kalp ve ahlâk 8, Bugünün
  diliyle 7, İbadetin hikmeti 7, Kur'ân'ın i'câzı 7, Esmâ-i Hüsnâ 5, Tefekkür 5, Aile ve toplum 5, Kelâm 4, Siyer 3,
  Âhiret 3. Risale listesine 18 adaydan 16'sı girdi (Uhuvvet Risalesi bulunamadı, Yedinci Söz'ün tılsımı zayıf).
  Adaylar, dökümler, puanlar ve seçim `data/interim/ornek-sorular/` (`birlesik.json`).
- **Arayüz:** altı kart; genel listede Âyetler ve Hadisler, Risale listesinde Bir bölümü anlamak ve Temsiller hep
  vardır, öbürleri rastgele (`sohbet.js` `renderExamples`). Başsız tarayıcıda denendi (soru sorulmadan).
- Siyer grubu (3 soru: hicret, mi'rac, Hendek) E9.4'te siyer kütüphanesiyle genişler.

**S21. Kaynağın Arapçasının Türkçesi — kapanış kaydı** (2026-11-30). Kullanıcının isteği: büyük gruplara açmadan önce
Arapça asıllar (tefsir, hadis, klasik) Arapça bilmeyene de okunsun. Google Translate önerilmedi (kelime bağlamsız
yanıltır, dışarıya istek, damgasız). Kararlar: okuma platformunda da, hesapsıza da açık (düşük sınır), rehbere girsin,
kelime kelime gösterim yok (cümle düzeyi yeter), model Haiku (Sonnet'le fark maliyete değmez, tercüme damgalı).
- **Çekirdek** `tercume.py`: sayfa yalnız cümle kimliklerini gönderir, metni sunucu kütüphaneden alır (genel çeviri
  servisi olmaz), bağlamla (önünde ve ardında iki cümle) tek model çağrısı, cevap numaralı satırlar (Sonnet 5.5
  zorunlu araç çağrısını kabul etmiyor), sayı tutmazsa hata; düşük çaba (düşünmesiz ≈8 sn; varsayılan çaba 16–24 sn ve
  üç kat çıktı). Önbellek `translations` (kimlik, metin özeti, istem sürümü, model; kişiye bağlı değil), günlük hak
  modelin çevirdiği cümle (`usage`, `outcome = 'tercume'`), uzun seçimde sığan ilk cümleler (`partial`), okuyucuya
  giden metinde noktalı virgül virgüle döner (`shown`). Risale'nin Arapça eserinde yayımlanmış Türkçesi (`published`).
- **Ölçü** (S21.4): 28 parça (`tests/golden/tercume_seti.json`), Haiku 0,026 $, Sonnet 0,25 $, ikisi de hatasız;
  Sonnet senet ve terimlerde daha isabetli. Haiku ilk istemde yarım âyeti ezberden tamamladı: istem "alıntılanan kadar".
- **Sohbet:** Kaynaklar panelinde çubuk; düğme ne çevireceğini söyler (bütün metin, koyu cümleler, kalanlar, seçilen
  yer); bir kez çevirtince Türkçe açık kalır, önbellekteki tercümeler metinle gelir (`metin?tr=1`), "Türkçesini gizle";
  kopyalanınca damga; rehberde adım; gizlilik sayfaları. Kullanıcının gözleminden: yazılar büyütüldü, tercüme panelin
  yazı boyutuna bağlı. Sohbetteki model tercümesi önbelleğe alınmaz (cümleyle bire bir tutmuyor, konuşmaya uydurulmuş,
  konuşmalar yalnız sahibine).
- **Platform:** Müfessirler bölümünde aynı çubuk (seçmeden sıradaki 8 cümle), önbellektekiler birim açılınca
  (`/api/tercume/hazir`, metnin özetini tarayıcı karşılaştırır); Caddy `read.`/`lab.ayinedar.org/api/tercume*` →
  sohbet servisinin `/okuma/api/…`'si, oturum girişin çereziyle; tefsir dosyaları cümle kimlikli (`veri/t2/`).
  Yeniden kurulum taslak sunucusunda (`d1-arka` işi `oku-t2`, 2.650 dosya, 2026-11-30 23.13). İlk bekleyici bir SSH
  kopmasını "kod geçti" sandı ve kurulumu eski kodla başlattı (durduruldu); ikincisi kodun depoda olduğunu denetledi.
- Denemeler `scripts/sohbet-tercume-dene.py`, `scripts/oku-tercume-dene.py`; testler `tests/test_tercume.py`.

**S13.19.3. Kaynağı okumak: "devamını oku"** (2026-12-02). Kullanıcının kararları: Kaynaklar panelinde "↑ Öncesi" ve
"Devamı ↓"; bir basışta okuma payı (Türkçe eserde ≈300, Arapçada ≈150 kelime), pay dolunca kaynağın paragrafının
sonunda durulur, paragraf payın iki katını aşarsa (Kurtubî'de paragraf 6 bin kelimeye varıyor) cümle ya da parça
sonunda; atıf birimi bölünmez (Şerhu'l-Makāsıd'ın 4 bin kelimelik "cümle"si de bütün gelir). Âyette en çok 5 âyet ve 80
kelime, en az bir (Bakara 282 tek başına). Bölüm ve sûre sınırında akış sürer, yeni bölümün başlığı ara başlık. İlk
görünüm: Türkçede işaretli cümlenin paragrafının tamamı (önceden ±3 cümle, paragrafı ortadan kesiyordu), Arapçada
önünden ve ardından bir parça (payı aşan komşu gelmez); bölüm atfında bölümün başından bir pay. Panelde üst sınır yok.
Medine hattının seçimi B9'a, hadisin devamı E7'ye (d) taşındı. Yapılanlar:
- `Library.read_on(id, direction)` (ilk görünüm, `after`, `before`; `heading`, `anchor_heading`, `more_before`,
  `more_after`); modelin İngilizce notları panele gitmez (yeniden numaralanmış tefsir kimliğinin notu okuyucuya
  görünüyordu). İç araç `read_on` (`server.INTERNAL_TOOLS`; Risale, tefsir, klasik): öbür kütüphaneler bununla, sunucu
  onu henüz tanımıyorsa ilk görünüm eski yoldan, devamsız. `ayet_isareti.read_on`; `sohbet.section_opening` kalktı.
- `api/metin?id=<panelin ilk ya da son cümlesi>&yon=once|sonra` (tercüme önbelleği, lügat ve paylaşılan sayfa da).
- Panel: cümleler kaynağın paragrafında akar (her cümle yine kendi `p.cumle`'si; tercüme, lügat ve vurgu değişmedi),
  aynı paragrafın iki yükü birleşir, "Öncesi"nde okuyucunun yeri korunur (tarayıcının kendi kaydırma düzeltmesiyle
  üst üste biniyordu, ölçülerek düzeltildi).
- Deneme `scripts/sohbet-devam-dene.py` (genel sayfanın örnek konuşması: âyet, Risale, tefsir, klasik, hadis; kayma 0
  px, hata yok), testler `tests/test_sohbet.py` › S13.19.3.
- Yayın (2026-12-02, kullanıcının onayıyla): tefsir ve klasik sunucusuna `gonder --kod` (araç çıktısında fark yok),
  `scripts/deploy.sh --code` (97 çağrı, fark yok); canlı deneme `--url https://chat.ayinedar.org/` temiz. Bilinen
  yan etki: `--code` depodaki bütün kodu gönderdiği için B15.1–B15.7'nin kodu da gitti, verisi gitmedi; aradaki dokuz
  dakikada hadis sunucusunun talimatı Şuayb el-Arnaût'u anıyor, verisi Elbânî'yi taşıyordu. Kullanıcının onayıyla
  verisi de gönderildi (`DEPLOY_EXPECT="find_hadith" HADIS_EXPECT="instructions list_books semantic_search"
  scripts/deploy.sh --hadis`, 12.23; fark yok, sunucudaki hadis.db yerelle aynı).
- **Hâşiyeye atıf** (2026-12-06, kullanıcının bildirdiği: Vedûd sorusunda 29. Lem'a'nın kaynağında Öncesi ve Devamı
  yoktu). Hâşiyedeki atıf "devamsız" yoldan gidiyordu; 29. Lem'a'nın Türkçesi hâşiyede durduğu için oradaki atıfların
  hemen hepsi böyleydi. Şimdi (kullanıcının onayıyla) panel hâşiyenin bağlı olduğu ana metin cümlesini paragrafıyla
  açar, hâşiyenin atfedilen cümleleri koyu, Öncesi ve Devamı ana metinden sürer (`Library._hasiye_anchor`,
  `_first_view`; genel veritabanında 3.193 hâşiyenin hepsinin çapası ana metinde, iç içe hâşiye yok). Panel bir
  cümlenin hâşiyelerini tek "Hâşiye:" satırında birleştiriyordu: artık her biri ayrı kutuda, birden çoksa "Hâşiye 1",
  "Hâşiye 2" (araçların adı), şerh "Şerh". Araç çıktısı değişmez (`_hasiye_of` aynı, `target` yalnız panelde). Test
  `test_read_on_hasiye_citation_opens_its_main_sentence`; tarayıcıda hazır konuşmayla denendi (üç kutu, Vedûd cümlesi
  koyu, Öncesi ve Devamı çalışıyor, hata yok).

**S13.19.2. Lügat sohbette — kapanış kaydı** (2026-11-30). Kullanıcının kararları: lügat yalnız Kaynaklar panelinde
(cevaptaki alıntıya dokunmak kaynağı açmaya devam eder; alıntıda lügat "belki ileride"), denetimi yapay zekâ yapar,
bütün aşamalarda deploy izni. Yapılanlar:
- **Eşlemenin kusurları** (ölçüm `lugat bak`): "Hàlık'ını" → ilk aday "hâlîk: helak olan"; "aklıma" → aklî; "hayatı",
  "hesabına", "zamanından" → nisbet maddeleri (hayatî, hesabî, zamanîye); Türkçe sesteşler ("fakat" → fâka,
  "yanında" → yâni, "bakar" → öküz, "denilen" → denî). "hakikat", "fikir", "kısım" lügatta tek başına madde değil:
  onlara bir şey gösterilmez.
- **Kurallar** (`lugat.py`): metnin şapkası ve e-Risale'nin ağır vurgusu (à) adayları sıralar (önce metinde olmayan
  şapka geri, sonra uzun kök öne, sonra eksik şapka geri; aday atılmaz); noktasız ı iyelik ekidir: o harfi ı olan
  yazılışı bulunmayan madde düşer, yerine kök (ünlüsü geri konarak da) aranır. "fakat", "beri", "defa", "el" ve
  yalın "müdür" (soru eki) durdurma listesinde.
- **Denetim:** `lugat sik` en sık kayıtları adaylarıyla ve örnek cümleyle çıkarır (112 bin cümle). 1. tur 1–600 üç
  denetçi (dogru 507, cikar 58, turkce 18, hicbiri 13, sira 4), 2. tur yeni kurallarla 601–800 bir denetçi (dogru
  173, ilk adayı yanlış 10). Kuralların çözemediği kararlar `src/risale_mcp/lugat_duzeltme.json`'da (anahtar kökün
  şapkalı ve noktasız ı'lı yazılışı, madde yazılışıyla; `lugat duzeltme` kurar; "dem" ve "bağ" yalın kullanımı doğru
  olduğu için uygulanmadı). Sonuç: 120 kararın hepsi uygulanıyor, "doğru" kayıtlarda iki bilinçli değişiklik
  (kısmı'ya artık yanlış kısmî gösterilmiyor; Kur'âniye'de iki eşdeğer madde yer değiştirdi). 800'den sonrasında
  hata oranı ölçülmedi (2. turda ilk aday yüzde 5 yanlıştı, kural gevşetmesi bir kısmını çözdü).
- **Sohbet:** `api/metin?lg=1` ve `api/yerler?lg=1` Risale metninde tabloyu verir (`lugat.glossary`; platformun
  `oku-veri.py`'si de onu kullanır), panelde "Lügat: açık/kapalı" (varsayılan açık, tarayıcıda), kutu madde, anlam
  ve "nâşirin lügatıdır" notuyla; Arapça cümle ve tercüme girmez; rehberin panel adımına bir cümle. Deneme
  `scripts/sohbet-lugat-dene.py` (yerel ve canlı temiz). Yayın `scripts/deploy.sh --code` (`DEPLOY_EXPECT=lookup_word`:
  "ruhanî"de iki madde yer değiştirdi). Platformun lügatı birimler yeniden kurulunca (S21'in `oku-t2` işiyle).

**S13.19.1. Paylaşım bağlantısı — kapanış kaydı** (2026-11-29 gece; "Sıradaki"deki son hâli, değiştirilmeden).
Sonuç: `scripts/deploy.sh --sohbet` ile yayında (servis 4 sn'de açıldı, günlükte hata yok). Dışarıdan denetim: kök
200, olmayan bağlantı 404, çerezsiz `api/paylas` 401, gizlilik sayfasında yeni bölüm. Kullanıcı canlıda denedi
(bağlantı açmak, girişsiz tarayıcıda açmak ve kaynağı okumak, hesapsız paylaşmak, kaldırmak): hepsi çalışıyor.
Yayından önce verilmiş, saklanmayan cevaplar imzasız olduğu için paylaşılamaz (pencere "yeniden sorun" der).
Yan bulgu: `pkill -f` kendi kabuğunu da öldürdü (CLAUDE.md'nin uyarısı), yerel sunucu `pkill` olmadan kapatılmalı.

- S13.19.1 Paylaşım bağlantısı (öne alındı: yeni okuyucunun sayfayı başkasına göstermesinin en kısa yolu).
    **Kararlar (kullanıcı onayladı, 2026-11-29 gece):** büyük sohbet uygulamalarının yolu: (1) her cevabın altında
    "Paylaş", pencerede "Konuşmanın buraya kadarı" (birden çok soruda varsayılan) ve "Yalnız bu cevap"; (2) donmuş
    kopya (`shares` tablosu): konuşma sürse de bağlantı değişmez, sahibi kaldırır, konuşma ya da hesap silinince
    gider; Kaynaklar sayfadaki gibi konuşmanın tek numaralandırmasıyla, kaynağa dokununca metin açılır; (3) metni
    tarayıcı değil sunucu verir: saklanan konuşmada turlar veritabanından, saklanmayanda (hesapsız, saklama kapalı)
    cevabın verildiği anda sunucunun koyduğu imzayla (HMAC) geri gelir, imzasız ya da bozuk tur kabul edilmez
    (uydurma alıntı "Âyinedâr dedi" diye yayılmasın); hesapsız okuyucu da paylaşır; (4) paylaşılan sayfa arama
    motorlarına hep kapalı (`noindex`), seçenek yok; başta "yapay zekâ cevabıdır, tefsir ve fetva değildir", sonda
    "Siz de sorun" ve "Bildir"; pencere "sorunuzdaki kişisel bilgiler de görünür" diye uyarır; yönetici kaldırır
    (`sohbet paylasim kaldir <kimlik>`). Gizlilik ve şartlar sayfaları değişir.
    **Yapıldı (2026-11-29 gece), yayın onayı bekliyor:** `paylasim.py`, `sohbet.py` uçları (`/p/<kimlik>`,
    `api/paylas`, `api/paylasim/sil`, `api/paylasimlar`, `api/paylasim/bildir`), `shares` ve `keys` tabloları, sayfada
    "Paylaş" penceresi (kopyala, telefonda sistemin paylaş menüsü, kaldır), Ayarlar › Konuşmalar'da bağlantı listesi,
    paylaşılan sayfada şerit, ad bağlantısı, "Siz de sorun" ve "Bildirin"; gizlilik ve şartlar (Türkçe, İngilizce).
    Testler: `tests/test_sohbet.py` 3 yeni test (imza, saklanan konuşma, hesapsız), bütün takım 882; API'siz arayüz
    denemesi `scripts/sohbet-paylasim-dene.py` 23/23 (geniş ve telefon). Yayın `scripts/deploy.sh --sohbet`.

**S18. "Google ile devam et" — kapanış kaydı** (2026-11-29 gece; "Sıradaki"deki son hâli, değiştirilmeden).
Sonuç: kod `sohbet_hesap.py` › "S18: Google ile giriş" (`google_auth_url`, `google_token`, `google_email`; uçlar
`/google`, `/google/donus`; bekleyen girişler bellekte, state ayrıca 10 dakikalık `sohbet_google` çereziyle tarayıcıya
bağlı; kimlik belirtecinin yayıncısı, alıcısı, süresi, nonce'u ve adresin doğrulanmışlığı denetlenir, imzası TLS'li
sunucudan sunucuya alındığı için ayrıca denetlenmez). Parolasız hesap: parolayla girişte ne yapacağı söylenir,
silmede adres yazılır, "Parolamı unuttum" parola koyar. Kayıt sayfasının giriş cümlesi düğme açıkken değişir. Gizlilik
sayfalarına (Türkçe, İngilizce) "Google ile giriş" bölümü, kısa ömürlü çerez ve paylaşım listesine Google eklendi.
`deploy.sh` `.env`'den `SOHBET_GOOGLE_ID`, `SOHBET_GOOGLE_SECRET`'i geçirir. Testler: `tests/test_sohbet_hesap.py`
(sahte belirteç ucuyla 6 test; bütün takım 879). Kullanıcı Google Cloud'da projeyi, onay ekranını (logosuz, yayında)
ve web istemcisini kurdu; `deploy.sh --sohbet`; canlıda yönlendirme Google'ın e-posta sayfasına hatasız gitti,
kullanıcı kendi hesabıyla girdi, sorunsuz. Duyuru yazılmadı (kullanıcının kararı). Aynı gönderimle: rehber
bildirimi hesapsız okuyucuya da çıkar, şeridin altında (kullanıcının kararı; arayüz denemesine üç kontrol, denemenin
komutuna `SOHBET_CATI`). Aynı gece marka doğrulaması da bitti: onay ekranına logo (`site-ayinedar/icon-maskable.svg`'den
120×120 PNG, `data/interim/google/icon-maskable-120.png`; kenara kadar zeminli, Google daire içinde gösterebiliyor),
ana sayfa `https://ayinedar.org` yerine `https://chat.ayinedar.org` (gizlilik bağlantısı onay ekranındakiyle birebir
aynı olsun diye); kullanıcı doğrulattı ve yayımladı (Publish branding). Logo ya da ad değişirse doğrulama yeniden.

- S18 **"Google ile devam et"** (kullanıcının kararı, 2026-11-29): kayıttaki en büyük takılma e-posta kodu (Proton
  süzgeci, teslim gecikmeleri). OpenID Connect yetki kodu akışı, PKCE ile; Google'dan yalnız `openid email` (ad ve
  fotoğraf yok), saklanan yine yalnız adres; aynı adresle açılmış hesaba bağlanır; Google'la açılan hesap parolasızdır,
  "Parolamı unuttum" ile parola koyar, silerken adresini yazar. Sayfa Google'ın betiğini yüklemez. Kurallar
  `sohbet_hesap.py` › "S18". Kalan: (1) kullanıcı Google Cloud Console'da bir proje açar, "OAuth onay ekranı"nı kurar
  (dış kullanıcı, uygulama adı Âyinedâr, destek adresi, yetkili alan adı `ayinedar.org`, ana sayfa
  `https://ayinedar.org`, gizlilik `https://chat.ayinedar.org/gizlilik`, şartlar `https://chat.ayinedar.org/sartlar`,
  kapsamlar `openid` ve `email`; yayın durumu "Üretimde"), sonra "Web uygulaması" türünde OAuth istemcisi
  (yetkili yönlendirme adresi `https://chat.ayinedar.org/google/donus`); (2) kimlik ve sır `.env`'e
  (`SOHBET_GOOGLE_ID`, `SOHBET_GOOGLE_SECRET`; `deploy.sh` sunucuya geçirir), `scripts/deploy.sh --sohbet`;
  (3) kullanıcı kendi Google hesabıyla dener; logonun onay ekranında görünmesi için marka doğrulaması ayrıca (birkaç
  gün). Duyuru gerekirse Yeniliklere kısa bir not.

**S13.22. Eklenti sayfaları `connect.ayinedar.org`'da da — kapanış kaydı** (2026-11-29 gece; "Sıradaki"deki son
hâli, değiştirilmeden). Sonuç: Caddy'de `connect.` 302 yerine risalemcp.com'la aynı klasörü (`/var/www/risalemcp`)
sunar, ikinci kopya üretilmedi (tek klasör, iki kopya ayrışamaz). Kanonik etiket (önceden eklenti sayfalarında hiç
yoktu), Open Graph, site haritası ve `robots.txt` `connect.`'i gösterir (`site-uret.py` `BASE`, `canonical`); RSS
guid'leri eski adresle (`OLD_BASE`). Paylaşım resminde `connect.ayinedar.org`. Çatının sayfaları ve dört yenilik
yazısı, sohbetin dört politika sayfası, davetli bölümlerin girişindeki "Gizlilik" (`site_auth.PRIVACY`,
`#davetli`) `connect.`'e bağlanır. Kullanıcının kararları: destek adresi (`destek@risalemcp.com`), Claude eklenti
paketinin adresleri ve MCP sunucularının `website_url`'i K4'e kalır (incelemedeki başvurular değişmesin). Yayın
`deploy.sh --code` (araç çıktısında fark yok, `yayin-20261129-154604`); `curl` ile iki alan adı, kanonik etiketler,
risalemcp.com'un eski yönlendirmeleri ve favicon'u denetlendi. Site haritası Search Console'a gönderildi (`ayinedar.org`
alan adı mülkü, 22 sayfa, "Başarılı"). Yan bulgu: eklentilerin paylaşım resminde Klasik eserler yok ("Risale-i Nur ·
Hadis · Tefsir"), K4'teki yeniden çizimde.

- S13.22 **Eklenti sayfaları `connect.ayinedar.org`'da da** (eski S13.15.7; kullanıcının kararı, 2026-11-28 akşam:
  taşıma değil kopya, dizin kararlarını beklemez): eklentilerin tanıtımı ve kurulumu, belgeler, hata bildirin,
  gizlilik ve şartlar (İngilizceleriyle) `connect.ayinedar.org`'da da yayımlanır; risalemcp.com'dakiler yerinde kalır
  (dizin başvurularındaki adresler bozulmaz). İki kopya tek kaynaktan (`site-uret.py`), kanonik adres `connect.`
  (arama motorları çift içerik saymasın); bugünkü `connect.` → risalemcp.com 302'si kalkar; çatı ve sohbet eklentilere
  `connect.` üzerinden bağlanır. Dokunulmayanlar: eklentilerin MCP adresleri (`mcp.`, `hadis.`, `tefsir.`,
  `klasik.risalemcp.com`) ve risalemcp.com kökünün favicon'u (Claude eklenti simgesini oradan alır).
  S14.1 K4 (dizinlerdeki yayıncı adı "Nur Hadimleri" ve Claude eklentisinin genel adı "Risale-i Nur Library"
  "Âyinedâr" olur) ayrıca, dizin başvuruları sonuçlanınca: incelemedeki başvuru değişmesin.

**S17. Sayaç ve hesapsız soru — kapanış kaydı** (2026-11-29 akşam; "Sıradaki"deki son hâli, değiştirilmeden).
Sonuç: S17.1 yayında 13.21 (`deploy.sh --code`: Caddy'ye `/sayac`; araç çıktısında fark yok,
`yayin-20261129-132124`). S17.2 yayında akşam (`deploy.sh --sohbet`, `--site`); kullanıcının kararları: kök adres
doğrudan sohbet (tanıtımlı kayıt `/kayit`'te), bir gün beklemeden yayın, hak sayısı okuyucuya söylenmez (şerit,
ayarlar, sınır iletisi, API), sol not kısa. Canlıda hesapsız gerçek soruyla denendi. S17.3 (bir haftalık ölçüm)
adım olmaktan çıktı, "Yön"deki sürece girdi. Yan bulgu B14 (SVG'ler kullanıcının tarayıcısında görünmedi).
Ara işler: sohbet arayüz denemesi kökün yeni düzenine göre (94 kontrol); misafir sayfasında kayıt sayfasının satır
içi yazı tipi stili CSP'ye takılıyordu, atıldı.

- S17 **Sayaç ve hesapsız soru** (kullanıcının kararları, 2026-11-29; S13.22'nin önünde). Sebep: ilk ölçümde 22
  hesap, ikinci gün gelen 3; kayıt kapısında kaç kişinin döndüğü bilinmiyor. Alt adımlar:
  - S17.1 Sayaç. Kendi sunucumuzda, dış servis yok, çerez yok, IP saklanmaz: gün, sayfa, sayım; tekil ziyaretçi günlük
    tuzla özetlenmiş adres ve tarayıcıdan, yalnız bellekte (gün bitince ve servis yeniden başlayınca silinir, sayı
    yaklaşıktır); botlar tarayıcı adıyla süzülür. Sayılanlar: çatının sayfaları (aynı alan adından küçük bir istek),
    sohbetin girişsiz açılışı, kayıt ve giriş sayfaları; kod istendi, hesap açıldı, soru soran hesap veritabanından.
    Rapor komutu. Çatıdaki "ziyaretçi sayacı yoktur" cümlesi ve iki gizlilik sayfası buna göre değişir. Yayından sonra
    **bir gün yalnız sayaç çalışır**, kullanıcı sayıları görür, sonra S17.2 yayımlanır.
  - S17.2 Hesapsız soru. Tarayıcı başına günde 3 soru (imzalı çerez: yenilemede kaybolmaz) ve bağlantı başına günlük
    daha geniş sınır (≈10; günlük tuzla özet, yalnız bellekte; çerezi silen ya da gizli pencere açan da takılır, aynı
    bağlantıyı paylaşanlar takılmasın diye geniş). Hesapsız sorular servisin günlük bütçesinin en çok 2 $'ını kullanır
    (önerildi: bot hesaplı okuyucuların payını yemesin; kullanıcı değiştirebilir); dolunca ve hak bitince "hesap açın".
    Konuşma yalnız tarayıcıda; şartlar ve gizlilik metinleri. Önce yerelde deneme.
  - S17.3 Ölçüm: bir hafta sonra hesapsız öncesi ve sonrası (soru soran, hesap açan, geri gelen).

**S16. Arayüz ve kullanım kolaylığı — kapanış kaydı** (2026-11-29; "Sıradaki"deki son hâli, değiştirilmeden).
Kullanıcının notları (2026-11-29) 11 maddeydi; 9. madde (e-postanın logosu) bırakıldı, 11. madde (büyüme) ölçümle
kullanıcıya kaldı. Sonuçlar: S16.4 ölçümü genel `20261129-121815-…`, Risale `20261129-121959-…` (karşılaştırma
2026-11-28 14.29); S16.5 ölçümü genel `20261129-123817-…`, Risale `20261129-124007-…` (etiketle açılan cevap 21/55 →
0, "siz"li cevap 10/55 → 46, doğrulanan atıf %96,7 → %97,2); kullanıcı yerelde denedi ("çok çok iyi"). Örnek
adayları `data/interim/sohbet/ornek-s16/` (her sorudan 4), seçilen iman-2 ve hastalik-2; alıntıları veritabanıyla
yeniden karşılaştırıldı, hepsi tuttu. Ara işler: sohbet arayüz denemesi S13.23.3 ve S14'e göre güncellendi (93 kontrol).

- S16 **Arayüz ve kullanım kolaylığı** (kullanıcının kararı ve notları, 2026-11-29; sıranın önünde). Alt adımlar
  sırayla, her biri ayrı yayın:
  - S16.1 Küçük düzeltmeler. Çatının ana sayfasında örnek cevapların açıklaması yalnız "Aşağıdaki iki cevap
    Âyinedâr'ın sohbetinden alındı." olur (alıntıların denetlendiği bilgi "Neye güvenebilirsiniz"e kısa, tarihsiz ve
    modelsiz bir cümleyle taşınır);
    sayılardan 6.236 âyet çıkar (Türkçe ve İngilizce; S13.23.2'de çıkmıştı, S14.5'te geri girdi: bir daha girmez).
    Sohbetin sol üstündeki ad ve simge `ayinedar.org`'a gider (telefonda çekmecede; Ayarlar › Belgeler'de de "Ana
    sayfa"); okuma platformu (`read.`) ve ar-ge masası (`lab.`, girişi ve giriş sayfaları dahil) da ana sayfaya döner.
  - S16.2 Seçici satırı ve soru etiketleri. Soru balonunda kütüphane etiketleri, seçim varsayılanla aynıysa görünmez;
    okuyucu kendi seçimini yaptıysa tek, kısa etiket (kısa adlarla, ör. "Risale · Hadis"); mod etiketi bugünkü gibi
    yalnız Serbest soru dışında. Telefonda mod düğmesi ve kütüphane işareti tek satıra sığar (dar ekranda kısa adlar ya
    da simge ve sayı, "Mod" ön eki düşer); telefon genişliğinde ekran görüntüsüyle denetlenir.
  - S16.3 Hesap akışı. Kayıtlı adrese kayıt sayfasından kod gitmez: "Bu hesap zaten kayıtlı, lütfen giriş yapın."
    (giriş bağlantısıyla); parola yenileme giriş ekranındaki "Parolamı unuttum"dan ayrı yoldur (bugün kayıt ve
    yenileme tek akış). Bilinen bedel: bir adresin kayıtlı olduğu anlaşılabilir (kullanıcı kabul etti).
  - S16.4 Âyetin işareti ve kaynakçası. Model âyet için `[[kuran:<sûre>:<âyet>]]` (aralık da) yazar; harekeli metni
    (Tanzil) ve Türkiye Diyanet Vakfı mealini etiketiyle sunucu koyar, Kaynaklar'a âyetin satırı girer (Kur'ân-ı
    Kerîm, Tanzil; meal: Türkiye Diyanet Vakfı): model Arapçayı kopyalamaz, meallerin adını karıştıramaz, Tanzil'in
    kaynak gösterme şartı her cevapta yerine gelir. Talimatın meal kuralları (`sohbet.VERSES`) buna göre sadeleşir.
    Yalnız sohbet: MCP talimatı bayt bayt aynı kalır. Ölçüm `olc --hizli`, 29 soru ve genel set; nâşirin meali
    (Risale'nin alıntısıyla gelen) bugünkü gibi. S13.19.3'ün âyet görünümü bunun üstüne kurulur. Kararlar
    (kullanıcı, 2026-11-29): Türk hattı (okuma platformuyla aynı; araçlar ve denetim Tanzil'e dayanır), her zaman tam
    âyet, işaret başına en çok 8 âyet (uzun aralığı sunucu keser ve söyler), meal her âyetin altında etiketiyle.
  - S16.5 Cevapların tonu. Daha cana yakın: soruya insanca bir cümleyle girmek, başlıklar yalnız uzun cevapta, sonda
    devam kapısı; iltifat ve dolgu yok. Talimata ton bloğu, ölçüm (`olc --hizli`, alıntı disiplini bozulmamalı), eski
    ve yeni cevaplar yan yana (`scripts/s12-karsilastir.py`), kullanıcı okuyup seçer. S16.4'ten sonra (ikisi de
    talimatı değiştirir, ayrı ölçülür).
  - Yayın: her alt adım bitip denetlenince sormadan gönderilir (`deploy.sh --site` ya da `--sohbet`, gerekirse
    araç çıktısı kaydıyla); S16.4 ve S16.5 ölçüm raporu ve yan yana cevaplar kullanıcıya gösterilmeden gitmez. Ana
    sayfanın iki örnek cevabı ve sohbetin rehber konuşması S16.5'ten sonra yeniden üretilir, kullanıcı seçer
    (kısaltılmadan, düzeltilmeden ilkesi). Kararlar kullanıcının, 2026-11-29.

**S14. Bütün İslâm âlemine açılış — kapanış kaydı** (2026-11-28 akşam; "Sıradaki"deki son hâli, değiştirilmeden;
S14.7 S15'e katıldı):

- S14 **Bütün İslâm âlemine açılış** (kullanıcının fikri ve kararı, 2026-11-28; plan `docs/s14-acilis-plani.md`):
  Âyinedâr Risale-i Nur'la hiç alakadar olmayanların da gönül rahatlığıyla kullanacağı, bütün İslâm âleminin platformu
  olsun; Risale sorularında cevaplar bugünkü gibi kalır (ölçüyle korunur). Kapılı plan: her adım kullanıcının
  kararıyla biter, **S14.6'ya kadar yayında hiçbir şey değişmez**.
  - S14.1 (bitti, 2026-11-28; kararlar `docs/s14-acilis-plani.md` › Kararlar) **Kararlar** (kullanıcı): K1 merkez (Kur'ân mı, nötr "İslâmî kaynaklar" mı), K2 genel soruda Risale'nin
    yeri, K3 Risale'nin anılışı (adıyla öne çıkan kütüphane), K4 adlar ("Risale MCP", `risalemcp.com`), K5 fıkıhta
    sınır (E10'dan önce).
  - S14.2 (bitti, 2026-11-28; `docs/s14-envanter.md` › Kullanıcının işaretleri) **Envanter** (Claude): "Risale-i Nur" nerede geçiyor, ne olmalı (`docs/s14-envanter.md`); kullanıcı işaretler.
  - S14.3 (bitti, 2026-11-28; sonuçlar `docs/s14-acilis-plani.md` › S14.3'ün temel ölçümü) **Ölçü setleri:** Risale seti (bugünkü altın sorular) ve yeni genel set (≈25 soru, kullanıcı onaylar);
    bugünkü sistemle temel ölçüm.
  - S14.4 (bitti, 2026-11-28; `docs/s14-acilis-plani.md` › S14.4'ün denemeleri; A seçildi) **Sohbetin varsayılanları** (yerelde): A bütün kütüphaneler açık, B model seçer, C okuyucu seçer; iki setle
    ölçülür (Risale seti düşmemeli, maliyet); kullanıcı seçer.
  - S14.5 (bitti, 2026-11-28; yayına S14.6'da; `docs/s14-anlatim-taslagi.md`) **Anlatım** (S13.23.5 giriş sayfası buraya katıldı): çatı, sohbetin girişi, Hakkında, modlar, örnekler;
    önizlemede, kullanıcı okur.
  - S14.6 (yayında, 2026-11-28; duyuru yayında; izleme kullanıcının kararıyla yok) **Yayın ve izleme:** S14.4 ve S14.5 birlikte; duyuru taslağı; bir hafta izleme; geri dönüş yolu.
  - S14.8 (bitti ve yayında, 2026-11-28, `deploy.sh --code`, araç çıktısında fark yok) **İnce ayarlar ve iyileştirmeler** (kullanıcının kararı, 2026-11-28: S14.4'ten sonra ayrı adım; sıra ve
    usul kullanıcının kararı, 2026-11-28: önce sorunların aslı, ara ölçüm yok, en sonda yalnız genel set). Sıra:
    1. (bitti) G5'in çökmesi: atıf dizini ilk kurulurken eşzamanlı istek yarım dizini görüyordu (yeniden üretildi;
       yayında da olabilirdi); kilit ve tek seferde yerine koyma, test.
    2. (bitti) İşaretsiz sözün yanlış uyarıları (son koşularda 45 → 29): Yorum başlığının altındaki söz bulunursa
       işaret alır, bulunmazsa uyarı almaz; tırnaklar türüyle eşlenir (işaretli ve kısa söz yeni söz açmıyor, iç içe
       «», "“…”"); lügat anlamları ve alt başlıklar söz sayılmaz. Kalan uyarılar çoğu yerinde (modelin tırnakladığı
       kendi özeti, âyet ve hadisin kendi tercümesi, harf çevirisi).
    3. (bitti) "Risale-i Nur'a göre" açılışı yalnız Risale'den kurulan cevaplarda çıkıyordu (kaynağı söylüyor). Kural
       (kullanıcının kararı): cevap tek kütüphaneye dayanıyorsa açılış bunu söyler.
    4. (bitti) G10, G24: `search_all` Şerhu'l-Mevâkıf'ı ve Kenz'in ribâ rivayetini buldu, model okumadı; Risale soruyu
       tam cevaplayınca duruyor (G9, G11'de klasiklere her koşuda gidiyor). Kullanıcının kararı: Risale kâfiyse yalnız
       Risale verilebilir, hiçbir kütüphane zorunlu değil; talimatta Risale'yi öne çıkaranlar kalktı ("fullest Turkish
       voice", "never leave it out", öbür kütüphanelere "only what the question needs"); `search_all` sırası tefsir,
       Risale, hadis, klasik, her kütüphane 5 sonuç. Sıra kesin değil (kullanıcı, 2026-11-28: cevaplara göre yeniden
       değişebilir; `sohbet.SEARCH_ALL_ORDER`).
    5. (bitti) Meal: iki meal için tek kural (nâşirin meali, Türkiye Diyanet Vakfı meali; birleşmez, alıntı bloğunda
       durmaz), iki sayfada. Sayfada onarım yok (gerekirse sonra).
    6. (bitti) Hizbü'l-Kur'âni'l-Muazzam sohbetin aramalarında ve `find_ayah`'ın yerlerinde yok (kullanıcının kararı;
       `Library.search_excluded`, eser ya da grup verilirse aranır; MCP değişmez; G19 âyeti yine Hizb'den almıştı).
    7. (bitti) K3: model aynı metni Onuncu Söz'ün Zeylinde okuyordu (müellif oraya da koymuş, kelimelerin %97,8'i
       aynı); altın soruda eşdeğer yer `"a | b"`. D15: konum sorusunda başlık ağacı yetiyor, sorun yok.
    8. (bitti) Bilinmeyen rivayet kimliğinde ipucu (model `muslim:4927`'yi hafızadan kurmuştu): kimlik yalnız
       sonuçlardan, künye `hadis_find_by_citation` ile.
    9. (bitti) Ölçüm (tek koşu): genel set doğrulanamayan 0, ortalama 45 → 38 sn, beklenen yerlerden okunan 77 → 70,
       kaynakçada 44 → 33 (düşüş sorulara dağılmış; G7'de aynı hadisin başka kitaptaki yolu okunmuş, set yalnız
       Buhârî ve Müslim'i kabul ediyor), 0,22 $; karışık meal etiketi 1 → 0, bloktaki meal 3 → 0, uyarı 12 → 4.
       Risale seti atıf %95,8 → %97,4, beklenen bölüm 28/34, 0,16 $; 3 doğrulanamayan modelin tek kelimelik
       aktarım hatasıydı: işaretli alıntıya da yakın karşılık onarımı eklendi (≥0,8, sözün metinde geçen kelimeleri
       kalır; o üçü ve bugünkü cevaplardaki iki tane daha metnin sözleriyle). Yayın `deploy.sh --code`.
  - S14.7 **Yeni modlar:** S13.18 ile birleşir (kavram, karşılaştırma, hadis kontrolü, siyer olayı), S14.6'dan sonra.
    Konu taramasının öbür kütüphanelere genişlemesi de burada (2.10).

**B13. Sohbette tarayıcı kapanınca cevap ve hak kaybı** (bitti ve yayında, 2026-11-27 17.30, `deploy.sh --sohbet`;
kullanıcının bulduğu: telefonda soru sorulduktan sonra tarayıcı arkada kapandı, cevap gelmedi, hak gitti). Sebep: cevap
sayfanın bağlantısına bağlıydı; kopunca model yarıda kesiliyor, `usage`'a `cancelled` satırı yazılıyor, `asked_today`
her satırı sayıyordu (o gün 3 kesik soru, 13–25 sn). Yapılan: cevap ayrı bir iş (`sohbet.Job`): olaylar bellekte birikir,
sayfa `api/sor/devam?from=N` ile kaldığı yerden yeniden bağlanır (6 deneme, artan bekleme), açılışta süren ya da
ulaşmamış cevabı alır (`resumePending`: konuşmaya yazılmışsa konuşma açılır); biten iş sayfaya bir kez ulaşınca ya da
bir saat sonra silinir, diske yazılmaz. Servis kapanırken süren cevaplar beklenir (`_drain`, `DRAIN_SECONDS = 80`,
Starlette lifespan). Hak yalnız `outcome = 'done'` satırından düşer (geriye dönük: kesik sorular sayılmaz). Gizlilik
sayfaları (tr, en): ulaşmamış cevap en çok bir saat yalnız bellekte. Deneme: testler (3 yeni) ve başsız tarayıcıyla
gerçek API'de üç durum: sayfa kapatılıp 40 sn sonra açıldı (cevap konuşmasıyla geldi), 6 sn çevrimdışı (yeniden bağlanıp
bitti), sayfa kapalıyken servis durduruldu (cevap beklendi, konuşmaya yazıldı).

**S13.23. Arayüz ve deneyim: planın son hâli** (2026-11-28'de "Sıradaki"nden taşındı; S13.23.5 S14.5'e katıldı)

- S13.23 **Arayüz ve deneyim** (kullanıcının önerisi ve kararları, 2026-11-27; sıra içinde aşağıdaki gibi):
  - S13.23.1 (bitti ve yayında, 2026-11-27; `KAYIT.md` › S13.23.1) **Doğrulama e-postası:** kayıtta kod ≈2 dakikada ve spam'e geliyor, anında gelmeli. Ölçüm (2026-11-27):
    Scaleway bugünkü Gmail iletilerini 1–11 sn içinde teslim etmiş (250 OK), 25 Kasım'da bir Proton iletisi
    Scaleway'de 2 dk 20 sn beklemiş; gecikme kimi zaman sağlayıcıda, kimi zaman alıcıda. Spam'in sebebi yeni alan
    adının itibarsızlığı ve paylaşılan IP (SPF, DKIM, DMARC geçiyor). Yapılacak: kod sayfasına "Spam / Gereksiz
    klasörüne bakın, 'Spam değil' deyin" notu; gönderimden sonra Scaleway'den akıbet sorulup teslim edilemeyen ileti
    sebebiyle okuyucuya söylenir (2026-11-27'de bir okuyucunun kodu Gmail kutusu dolu diye hiç ulaşmadı, sayfa
    söylemedi); `mailer.send` olay döngüsünü tıkamasın (`asyncio.to_thread`); istekten teslime geçen süre kayda
    girer; kullanıcı Google Postmaster Tools'a kaydolur. Bir hafta sonra hâlâ geç ya da spam ise sağlayıcı
    değişikliği konuşulur (gizlilik sayfası da değişir); "Google ile giriş" yok.
  - S13.23.2 (bitti, 2026-11-27; `KAYIT.md` › S13.23.2) **Sitede küçük düzeltmeler** (tek site gönderimi): ana sayfadan `lab.ayinedar.org` satırı; RSS
    bağlantıları (alt satırlar, Yenilikler'deki cümle, `<link rel="alternate">`; `yenilikler.xml` üretilmeye devam
    eder, görünmez); "6.236 âyet" sayısı (`ayinedar.org` ve `risalemcp.com` ana sayfaları).
  - S13.23.3 (bitti, 2026-11-27; `KAYIT.md` › S13.23.3) **Kipler açılır menüde** (S13.18'in kipleri düğme taşımaz; her kipin altında kısa açıklama).
    **Eklentiler Ayarlar'da:** oradaki seçim varsayılandır; âyet çalışmasının tefsiri açması ve konuşmada işareti
    geçen kütüphanenin açık kalması sürer; soru kutusunun yanında açık kütüphaneleri gösteren küçük işaret ("Risale
    + Tefsir").
  - S13.23.4 (bitti, 2026-11-27; `KAYIT.md` › S13.23.4) **Temalar ve figür:** 3–4 tema (açık, koyu, sepya, belki simgenin renklerinden), Ayarlar › Görünüm'de;
    yeni konuşma sayfasında simgenin kemerli aynası ve kırmızı kapaklı kitabıyla büyük, sade bir figür, adla. Ölçü
    CLAUDE.md › Âyinedâr: yanındaki söz yapay zekâya vasıf yüklemez. Birkaç seçenek kullanıcıya gösterilir.
  - S13.23.5 **Giriş sayfasının yenilenmesi:** kullanıcı ayrıntıyı sonra verecek; o zamana kadar beklemede.
  - S13.23.6 (bitti, 2026-11-27; `KAYIT.md` › S13.23.6; okuma platformu ve lügat adımı sonraya) **İlk girişte tanıtım:** konuşma listesinde salt okunur "Örnek konuşma" ve üstünde 3–4 adımlık rehber
    (soru kutusu, [1] işareti, Kaynaklar paneli ve metni okumak, kip menüsü, ayarlar); örnek soru "İmanımı nasıl
    arttırabilirim? Risale-i Nur'dan cevapla" gibi (kullanıcının seçimi); cevap sistemin gerçek cevabıdır,
    kısaltılmaz ve düzeltilmez, alıntıları veritabanıyla denetlenir; görüldüğü hesapta tutulur, Ayarlar'dan yeniden
    açılır, haktan düşmez. Lügat gelince rehbere adım eklenir. Okuma platformunun karşılamasına (`#/~hosgeldin`) da
    aynı rehber. S13.23.3 ve S13.23.4'ten sonra, rehberin gösterdiği ekran değişmesin diye. İngilizce ve Arapça arayüz
    (S13.20) bunun ardından: yeni yazılar önce bitsin, sonra hepsi birlikte çevrilsin.
  - S13.23.7 (bitti ve yayında, 2026-11-28; `KAYIT.md` › S13.23.7) **Rehber bildirimle başlar:** ilk girişte rehber
    kendiliğinden açılmaz; sağ üstte "Nasıl kullanacağınızı öğrenin" bildirimi çıkar, "Başlayın" rehberi açar
    (kullanıcının önerisi, 2026-11-28).
  - S13.23.8 (bitti ve yayında, 2026-11-28; `KAYIT.md` › S13.23.8) **Okuma platformunda rehber** (S13.23.6'nın ikinci
    yarısı): karşılamadan sonra sağ üstte aynı bildirim, "Başlayın" taslaklı ilk birimde yedi adım; görüldüğü hesapta.

**S13.23.1. Doğrulama e-postası** (bitti ve yayında, 2026-11-27, `deploy.sh --sohbet`). Ölçüm (`sohbet_hesap
eposta-sure`, son 20 ileti): Scaleway'den alıcı sunucuya ortanca 3 sn; Gmail'e 1–11 sn; tek uzun bekleme 25 Kasım'da bir
Proton iletisi (140 sn, Scaleway'in sırasında). Kullanıcının gördüğü ≈2 dakikalık gecikme Gmail'in içinde (yeni alan
adı). Yapılan: kod sayfası iletinin akıbetini sayfaya özgü jetonla sorar (`kayit/eposta?t=…`, `kod.js`, `delivery`):
ulaştıysa süresi, ulaşmadıysa sebebi ("gelen kutunuz dolu", "bu adreste bir e-posta kutusu bulunamadı"); adres sorguya
girmez. Spam klasörü ve "Spam değil" notu. `mailer.send` `asyncio.to_thread` ile (önceden olay döngüsünü tıkıyordu).
Kullanıcı Google Postmaster Tools'a kaydoldu (2026-11-27). ≈2026-12-04 teslim süreleri ve spam yeniden bakılır.
Ek (2026-11-28, yayında): bir okuyucunun kutusu doluydu, yer açtıktan sonra da kod gelmedi. Sebep Scaleway'in engel
listesi: "452 mailbox full"dan sonra adresi kendiliğinden 7 gün engeller, iletiler alıcıya gitmeden düşer (`dropped`,
`flags: blocklisted`). Engel elle kaldırıldı, adresin kod sayımı silindi. Kalıcı: `delivery` engeli tanır, kod sayfası
"daha önce dolu olduğu için gönderim bir süre durduruldu" der ve destek adresine yazmayı ister; ulaşmayan kod adres
başına günlük sayımdan düşer (`refund_send`); `scripts/sunucu.sh sohbet eposta-engel [kaldir <e-posta>]` engelleri
listeler ve kaldırır (sayımı da siler). Engel kendiliğinden kaldırılmaz: dolu kutuya tekrar göndermek itibarı zedeler.

**S13.23.2. Sitede küçük düzeltmeler** (2026-11-27): çatının ana sayfasından (tr, en) ar-ge masası satırı kalktı
(Belgeler'deki adres tablosu ve gizlilik sayfaları masayı anmaya devam eder: politika gereği); RSS bağlantıları (alt
satırlar, Yenilikler ve Çalışmalar'ın giriş cümlesi, `<link rel="alternate">`) kalktı, `yenilikler.xml` ve
`calismalar.xml` üretilmeye devam eder; "6.236 âyet" sayısı dört ana sayfadan (çatı ve risalemcp.com, tr ve en) kalktı,
sayı şeridi çatıda dört, risalemcp.com'da üç sütun; `ASSET_VERSION` 13.

**S13.23.6. İlk girişte örnek konuşma ve rehber** (2026-11-27; sohbet tarafı). Örnek soru kullanıcının seçimi:
"İmanımı nasıl arttırabilirim? Risale-i Nur'dan cevapla." Cevap sistemin gerçek cevabıdır, kısaltılmaz ve
düzeltilmez: `sohbet ornek` (yeni komut; denetimden geçmeyen alıntı varsa yazmaz) dört kez çalıştırıldı (her biri
≈0,005–0,007 $), en temizi seçildi: birincisinde aynı cümle Tarihçe'deki kopyası ve Şualar'daki aslıyla iki numara
almış, bir yere okunmadan dayanılmış, nâşirin hadis meali tırnakta; ikincisinde yine nâşir meali; dördüncüsünde okunmadan
dayanılan bir yer; seçilen üçüncüsünde bütün dayanılan yerler okunmuş, tefekkür cümlesi müellifin sözü (Emirdağ
Lâhikası), alıntılar blok ve numaralı. Dosya `sohbet_assets/ornek-konusma.json`; kaynaklarının veritabanında durduğu
test edilir. Sayfa: konuşma listesinin başında hep "Örnek · İmanımı nasıl ar…" (salt okunur, geri bildirim yok, soru
sorulunca yeni konuşma açılır; adres `#ornek`). Rehber beş adım (örnek cevap, alıntının numarası, Kaynaklar panelinde
metin, kip menüsü, kütüphaneler ve ayarlar; son düğme "Kendi sorumu soracağım" yeni konuşma açar): ışık halkası ve
dört dikdörtgenli perde (clip-path'li yarı saydam perde başsız tarayıcıda çizilmedi sanıldı; piksel ölçümü çizildiğini
gösterdi, yine de en sağlam yol seçildi), panel animasyonundan sonra yeniden ölçülür. İlk girişte kendiliğinden açılır;
görüldüğü `users.tour_seen` (eklenen sütun; mevcut hesaplar da bir kez görür), `api/durum` `tour`, `api/ayarlar`
`tour_seen`; yeniden Ayarlar › Belgeler › "Tanıtımı yeniden göster" ya da `#tanitim`. Deneme: geniş ve telefon
genişliğinde baştan sona (beş adım, son adımda yeni konuşma, yeniden açılışta rehber yok, sayfa hatası yok).
Okuma platformunun karşılamasına aynı rehber sonraki iş.
Kullanıcı örnek cevabı onayladı (2026-11-27) ve iki düzeltme istedi: başlığın altındaki "Cevaplar Risale-i Nur'dan
alıntılarla gelir; her alıntının yeri Kaynaklar'dadır." cümlesi kalktı (rehber anlatıyor); okuyucuya görünen ad "kip"
değil **"mod"** (menüde "Mod · Serbest soru", rehberde ve Ayarlar › Kütüphaneler'de de). Koddaki adlar (`kipler.py`,
`mode`) ve iç belgeler değişmedi.

**S13.23.7. Rehber bildirimle başlar** (2026-11-28; kullanıcının önerisi). İlk girişte rehberin kendiliğinden açılması
yerine sağ üstte, başlığın altında bir bildirim: "Nasıl kullanacağınızı öğrenin" (örnek konuşma üzerinde beş adım;
sonra Ayarlar › Belgeler'den de açılır), düğmeler "Başlayın" ve "Şimdi değil" (× da aynı). "Başlayın" rehberi
açar; rehber bitince ya da bildirim kapatılınca `tour_seen` yazılır. Bildirime dokunmadan soru sorulursa yalnız o
açılışta kalkar, sonraki girişte yine çıkar. `#tanitim` ve Ayarlar › Belgeler rehberi doğrudan açar. Dar ekranda
boydan boya. Başsız tarayıcıda geniş ve telefon genişliğinde denendi (görünür, Başlayın → rehber, Şimdi değil →
kaydedildi, yeniden yüklemede çıkmıyor; sayfa hatası yok).

**S13.23.8. Okuma platformunda rehber** (2026-11-28; kullanıcının isteği, S13.23.6'nın ikinci yarısı). Sohbetteki
bildirim ve rehberin aynısı `scripts/oku-app.html`'de (yalnız platformda, masada yok). Karşılama sayfası (S10,
"tefsir değildir" uyarısıyla) yerinde kalır; "Okumaya başla"dan sonra sağ üstte "Nasıl okuyacağınızı öğrenin" bildirimi
çıkar. "Başlayın" taslağı ve İşârât'ı olan ilk birimi (bugün Bakara 9–10) taslak sekmesinde açar, yedi adım: Kur'ân
paneli (telefonda ☰), sekmeler (müellifin sözü ve taslak), görünen ilk atıf numarası, kaynağın metni (geniş ekranda
yan sütun, dar ekranda paragrafın altı; adım bitince kapanır), Arapça/İzah/Lügat düğmeleri, "Not ekle", Notlarım.
Birimde olmayan adım atlanır. Bitince ya da Escape ile okuyucu başladığı yere döner. Bildirim kapatılınca ya da rehber
bitince `users.toured` yazılır (`site_auth.py`, `POST /api/rehber`, `/ben` `toured` verir); bildirime dokunulmazsa
sonraki açılışta yine çıkar. Panelin altında "Tanıtım" bağlantısı, karşılama sayfasında (ikinci gelişte) "Tanıtımı
göster"; `#/~tanitim` doğrudan açar. Deneme: `tests/test_site_auth.py` (rehber bayrağı); başsız tarayıcıda geniş, orta ve
telefon genişliğinde sahte giriş servisiyle (karşılama → bildirim → yedi adım → giriş sayfası, bayrak yazıldı, yeniden
yüklemede çıkmıyor; "Şimdi değil"; panelden açılıp Escape ile dönüş; sayfa hatası yok). İlk denemede 3. adım gizli
Arapça satırdaki numarayı hedefliyordu: görünen ilk numara seçilir, ışık köşeli ayracın tamamına düşer.

**S13.23.4. Temalar, ayna figürü, dinamik karşılama** (2026-11-27; kullanıcının fikri ve kararları aynı gün).
Kullanıcı başlığın üstünde "ayna, aynanın içinde kütüphane, logodan ayrıntılı" istedi; üç seçenek gösterildi (A raflar,
kandil, rahle üstünde logonun kırmızı kapaklı kitabı; B iki yanı raflı koridor, sonda kemerli pencereden ışık; C A'nın
çizgi hâli), kullanıcı Claude'un değişen karşılamasından ilhamla dördüncüyü (D, B'nin çizgi hâli) ve hepsinin rastgele
gösterilmesini istedi. Çizimler `scripts/ayna-figur.py` (sabit tohum; `--onizleme` dört temada önizleme) →
`sohbet_assets/ayna-{a,b,c,d}.svg`; A ve B kendi renkleriyle, C ve D CSS maskesiyle temanın vurgu renginde; adreste sürüm
(`?v=`, sayfanın sürüm özetine girer). Karşılama sözleri (kullanıcı onayladı, noktalı virgüller virgül oldu): "Ne
sormak istersiniz?", "Bugün hangi meseleye bakalım?", "Aklınızdaki soru nedir?", "Kütüphane açık, ne arıyorsunuz?",
"Hangi bahsi okumak istersiniz?", "Bir âyet, bir hadis, bir mesele…", "Merak ettiğiniz bir mesele mi var?", "Hangi
risaleden başlayalım?"; sabah 5–11 "Hayırlı sabahlar, bugün neyi okuyalım?", Cuma "Hayırlı Cumalar, ne sormak
istersiniz?" havuza katılır. Ölçü: söz yapay zekâya vasıf yüklemez, eserlerden söz aktarmaz. Figür ve söz her yeni
konuşmada (ve açılışta) seçilir, bir öncekinin aynısı gelmez, sayfa açıkken değişmez. Temalar: Sepya (kâğıt) ve Zümrüt
(simgenin yeşili ve altını) eklendi. Telefonda Ayarlar sekmeleri iki satıra sarılır (yana kayınca sağdakiler
görünmüyordu). Deneme: dört temada ve telefonda başsız tarayıcı, sayfa hatası yok.

**S13.23.3. Kip menüsü, kütüphaneler Ayarlar'da** (2026-11-27). Soru kutusunun üstünde tek satır: solda kip açılır
menüsü ("Kip · Serbest soru", yukarı açılan liste, her kipin altında açıklaması; klavyeyle ok, Home/End, Enter, Escape;
serbest dışındaki kipte düğme vurgulu), sağda açık kütüphanelerin işareti ("Risale-i Nur + Tefsir"; dokununca Ayarlar ›
Kütüphaneler). Ayarlar'da yeni sekme Kütüphaneler: Risale-i Nur sabit, öbürleri onay kutusuyla, seçim bu cihazda
(`sohbet:kutuphaneler`). Davranış değişikliği: kipin (âyet çalışması → Tefsir) ya da konuşmanın açtığı kütüphane
artık okuyucunun varsayılanına yazılmaz, yalnız o konuşmada açık görünür (sunucu zaten böyle: `Chat.ask`); işaret
okuyucunun seçimi, kipin kütüphaneleri ve konuşmanın turlarındaki kütüphanelerin birleşimidir (`kipler.public`
`libraries` verir). Dar ekranda ayar sekmeleri yana kayar, seçilen görünür. Deneme: testler ve başsız tarayıcıda
geniş ve telefon genişliği (menü, klavye, işaret, ayar sekmesi; sayfa hatası yok); `scripts/sohbet-arayuz-dene.py`
yeni menüye uyarlandı.

**S13.15.6. Çatı sitesi `ayinedar.org`** (bitti ve yayında, 2026-11-27 gecesi, kullanıcının izniyle kesintisiz;
yayın `yayin-20261127-020105`, araç çıktısında fark yok). Kullanıcının kararları (2026-11-27): yazılar **hemen taşınır**
("sayfayı taşıma derdini tekrar taşımayalım"); çatı ve **sohbet arama motorlarına açılır**, üstte görünmeye yarayan ne
varsa yapılır; başlık ve tanım bütün kütüphaneleri kapsar, "yapay zekâ" başlıkta da geçer; kısa `/en/`; ar-ge masası
altta tek satır; alt bilgide bağımsızlık cümlesi, "Nur Hadimleri", `destek@ayinedar.org`; ana sayfada sohbetten
kısaltılmamış örnek cevap; sohbetin tavanları aynı; gece yayına alınır (denetimler temizse).
- **Çatı** (`site-ayinedar/`): ana sayfa (logo, "Risale-i Nur'a, tefsirlere, hadis kitaplarına ve klasik eserlere
  sorun; cevabı kaynağıyla okuyun", "Sohbete başlayın", aynanın cümlesi, beş sayı, Nasıl çalışır, örnek cevap,
  Projeler: Sohbet, Eklentiler, Okuma platformu (davetli), masa tek satır, Neye güvenebilirsiniz, son yenilikler,
  kaynaklar), Belgeler (Âyinedâr nedir, hizmetler ve adresleri, ilkeler, kaynaklar ve izinler, politikalar, iletişim),
  gizlilik (çerez, sayaç, erişim günlüğü yok; hizmetlerin kendi politikalarına tablo), kullanım şartları, `en/`
  (ana sayfa, gizlilik, şartlar), 404, `robots.txt`, `sitemap.xml`; görünüş `ayinedar.css` (Literata ad yazısı, logonun
  altını), paylaşım kartı `img/paylasim.png` (`scripts/paylasim-ayinedar.py cati`).
- **Örnek cevap:** "Hastalığa nasıl sabredilir? Risale-i Nur'dan kısaca anlatır mısın?" sohbete yerelden soruldu (Haiku
  5.5, 26 sn, 0,008 $; denetimde düzeltilen ya da doğrulanamayan yok), kısaltılmadan ve düzeltilmeden konuldu. Dokuz
  alıntının dokuzu da Yirmi Beşinci Lem'a'nın atıf verilen cümlelerinde (biri şapkada ayrılıyor: model "hàlis"i
  "hâlis" yazdı; sohbetin denetimi şapkayı yok sayar). Model alıntıları blok değil satır içinde verdi; sohbetin
  gerçek davranışı olduğu için öyle bırakıldı.
- **`site-uret.py` iki site kurar:** yazılar, dizinleri, RSS (`guid` eski risalemcp.com adresi) ve önizleme çatının
  iskeletiyle; `style.css`, `site.js` ve Naskh `site/`'tan kopyalanır; yazıdaki eklenti sayfası bağlantısı risalemcp.com'a
  tam adres olur (`cross_links`); çatının sayfalarında simgeler, `ayinedar.css`, kanonik adres ve başlık soneki
  `cati_head` ile; iki site haritası; risalemcp.com'un menüsündeki Yenilikler ve Çalışmalar ile ana sayfa şeridi çatıya
  tam adresle, alt bilgisinde "Âyinedâr'ın eklentileri". İşârât'ın usul özeti (`isarat-usul/`) çatıya taşındı
  (`scripts/d1-okur.py` oraya yazar). Atıf satırı "Âyinedâr, «…»".
- **Sohbet:** girişsiz açılış kökte, yönlendirmesiz (önce `/kayit`'e 302); tanıtımlı sayfalar (açılış, kayıt, giriş)
  dizine açık, kanonik kök, başlık "Âyinedâr · Sohbet: Risale-i Nur, Tefsir, Hadis ve Klasik Eserler için Yapay Zekâ",
  JSON-LD (WebApplication); kod, hesap ve çevrimdışı sayfaları `noindex`; `robots.txt`, `sitemap.xml`; belge
  sayfalarına kanonik; tanıtım (`HERO`) öbür kütüphaneleri anar ("Bütün külliyat, isterseniz daha fazlası"); gizlilik
  ve şartlar (iki dil) çatının politikalarına da gönderir. Test `test_search_engines`.
- **Caddy:** `ayinedar.org` dizine açık, HSTS, 404 sayfası (Caddy 2.6'da `handle_errors` durum kodu almıyor:
  `expression` eşleyicisi); `connect.` S13.22'ye kadar risalemcp.com'a 302; risalemcp.com'da `/yenilikler*`,
  `/calismalar*`, `/isarat-usul*` çatıya 308, eski `/taslak/isarat-usulu.*` doğrudan çatıya; lab'ın önizlemesi stili
  çatıdan alır; sohbetten `X-Robots-Tag` kalktı. Yapılandırma önce sunucuda `caddy validate` ile denendi.
- **Denetim:** yerelde iki tarayıcı turu (açık, koyu, telefon; konsol hatası ve kırık istek yok), 824 test, canlıda
  durum kodları ve yönlendirmeler, iki başlık (`X-Robots-Tag` yok), sohbetin canlı açılışı.
- **Kalan:** Search Console ve Bing doğrulaması kullanıcıda (Cloudflare TXT). Yenilikler'e çatı için bir duyuru
  yazılmadı (istenmedi).

**S13.15. Ad, logo ve site düzeni: Âyinedâr — kapanış kaydı** (2026-11-27): S13.15.6 ile bitti. "Sıradaki"deki son hâli:

- S13.15 **Ad, logo ve site düzeni: Âyinedâr** (kullanıcının kararı, 2026-11-26; eski S13 (12) ve S12.8): platform
  tanıtılmadan önce kendi adı, logosu ve sitesiyle tanınsın. Ad Âyinedâr. Adın geçmişi ve gerekçesi, düzenin kararları
  (a)–(e) `KAYIT.md` › S13.15'te; kalıcı olanlar (alt alan haritası, tanıtımın ölçüsü, proje adının kuralı) CLAUDE.md'de.
  - S13.15.1–S13.15.5 bitti (2026-11-26 – 2026-11-27): alan adları (marka başvurusu yapılmaz), alt alan haritası ve
    Caddy, logo, sohbet `chat.`, okuma platformu `read.` ve masa `lab.`. Ayrıntı `KAYIT.md` › S13.15.x.
  - **S13.15.6 Çatı sitesi `ayinedar.org`** (kullanıcının kararları, 2026-11-27): ana sayfa önce sohbete çağırır, öbür
    projeler ikinci sırada (okuma platformu davetli; eklentiler bugün risalemcp.com'da; ar-ge masası altta tek satır,
    "deneysel, girişli"). Yenilikler ve Çalışmalar **hemen taşınır** (risalemcp.com'daki adresleri 308 ile; taşıma
    ikinci kez yapılmasın), çatının belgeleri, gizlilik ve şartları; kısa `/en/` (ana sayfa, gizlilik, şartlar).
    Çatı ve **sohbet arama motorlarına açılır** (canonical, hreflang, site haritası, JSON-LD, Open Graph; analitik ve
    dışarıya istek yok); okuma platformu ve masa `noindex` kalır. Başlık ve tanım bütün kütüphaneleri kapsar,
    "yapay zekâ" başlıkta da geçer. Alt bilgide bağımsızlık cümlesi, "Nur Hadimleri", `destek@ayinedar.org`. Ana
    sayfada sohbetten kısaltılmamış, düzeltilmemiş bir örnek cevap. Sohbetin tavanları aynı kalır; girişsiz tanıtımı
    (`sohbet_hesap.HERO`) öbür kütüphaneleri de anar. risalemcp.com'da eklentilerin sayfaları kalır, menüdeki
    Yenilikler ve Çalışmalar çatıya gider, alt bilgiye çatı bağlantısı. Denetimler (bağlantılar, araç çıktısı
    karşılaştırması, tarayıcı denemesi) temizse gece yayına alınır. Sonra kullanıcı Search Console ve Bing doğrulaması.

**S13.15. Ad, logo ve site düzeni: Âyinedâr — ana kayıt** (2026-11-26 – 2026-11-27; "Sıradaki"den değiştirilmeden
taşındı, 2026-11-27, kullanıcının kararı: "Sıradaki" kısalsın; S13.15.7 aynı gün S13.22 oldu):

- S13.15 **Ad, logo ve site düzeni: Âyinedâr** (kullanıcının kararı, 2026-11-26; eski S13 (12) ve S12.8; önce
  "sohbetin kendi adı, logosu ve sitesi"ydi, 2026-11-26 akşam bütün projelerin düzenine genişledi): kullanıcı platformu
  yakın çevresi dışında kimseye tanıtmadı; insanlar onu kendi adıyla, logosuyla, sitesiyle tanısın, bu hâliyle
  (`risalemcp.com/sohbet`) tanıtılmaz. Gerçek geri bildirim tanıtımdan sonra gelir; 5 kişilik deneme yakın çevreyle
  sürer. Adın ölçütleri: müellif adına konuşuyor izlenimi vermez; "Risale-i Nur" adını tek başına almaz; kısa, Türkçe
  söylenişi kolay; alan adı alınabilir; başka bir hizmetle karışmaz; hadis, tefsir eklenince de uyar; ölçü adın kendisidir, sözlük
  tanımı değil (kullanıcı: "Claude", "Gemini" de mantıkla bakınca mantıksız).
  **Adın geçmişi (2026-11-26):** adaylar Fidanlık (S13.3), Tahkik, Hemdem, Kubbe; sonra Âyinedâr, Bezm, Hüdhüd. Önce
  Tahkik seçildi (tahkik.org; TÜRKPATENT 9/41/42'de kayıt yok); tahkik.com'da tescilsiz bir Türk hukuk yazılımı
  (2022'den beri), tahkik.app'te aynı alanda yapay zekâlı bir doğrulama aracı ("Tahkîk — Akademik Araştırma ve
  Doğrulama Çalışma Alanı", alan adı 2026-08-08) çıktı; Âyinedâr yedek kaldı. Hemdem düştü (hemdem.app tanışma
  uygulaması, TÜRKPATENT'te çok kayıt).
  **Karar (kullanıcı, 2026-11-26 akşam): ad Âyinedâr.** Gerekçe: işi anlatıyor (ayna kendi ışığını vermez, gösterdiğini
  kaynağa borçludur: "yapay zekânın ürettiği hiçbir şey tefsir diye anılmaz" ilkesinin adı gibi), bütün uzantılar boş,
  web aramasında marka ya da uygulama çıkmadı. Eserlerde 82 cümlede geçer (Sözler › Otuz Üçüncü Söz › Otuz Birinci
  Pencere'de iki bölüm başlığı "… Âyinedârlık İse"); çoğunlukla varlıkların Esmâ-i Hüsnâ'ya âyinedârlığı için,
  Hanımlar Rehberi'nin "Nurcuların Kasidesi"nde Risale-i Nur'un kendisi için ("Kur'ân'ın bir âyinedarlığını"). Bu yüzden
  **tanıtımın ölçüsü** "eserlerin ne dediğini yansıtır"dır, "Kur'ân'ın âyinedârı" denmez (Risale'ye verilen vasıf
  yapay zekâya verilmez). Yazım: metinde ve logoda "Âyinedâr", alan adında `ayinedar`.
  **Düzenin kararları (kullanıcı onayladı, 2026-11-26):**
  (a) Alt alan adları **işlevli, İngilizce ve kalıcı** (kullanıcının kararı, 2026-11-26: uluslararası hedef için;
  önce Türkçe önerilmişti); proje adları üstüne giyen addır, adrese girmez (ad bir günde iki kez değişti; "kimlikler
  değişmez" ilkesi). Tek kelime, kısaltma yok, Türk okuyucunun da bildiği kelimeler. **Harita (kullanıcı onayladı,
  2026-11-26):** `ayinedar.org` çatı (projeler, yenilikler, çalışmalar, belgeler, gizlilik; ana sayfa önce sohbete
  çağırır), `chat.ayinedar.org` sohbet, `read.ayinedar.org` okuma platformu (davetli), `lab.ayinedar.org` ar-ge masası
  (bugünkü `/taslak/`; deneysel olduğunu söyler), `connect.ayinedar.org` eklentilerin tanıtımı ve kurulumu (Claude
  "connector", ChatGPT "app" der; ikisini kapsar; risalemcp.com'un sayfaları oraya yönlenir, S13.15.7). `www.` ve
  `ayinedar.com` köke yönlenir. **Adresin dili sabit, sayfanın dili yolda:** Türkçe varsayılan, `/en/`, ileride `/ar/`
  (S13.20). Ayrılmış: `mcp.` (ileride ayinedar altına girecek bir MCP sunucusu için; bugünkü MCP adresleri
  risalemcp.com'da kalır, (e)). "ai." kullanılmaz (ehil okuyucuya yapay zekâ öne çıkmasın). Eski eklenti adreslerinin
  Türkçe olması (`hadis.`, `tefsir.`, `klasik.risalemcp.com`) ayrı alan adında olduğu için düzeni bozmaz. Kazancı: her
  alt alan ayrı servis, gerekirse ayrı makine; çerezler kendiliğinden ayrılır.
  (b) **Asıl adres .org**, .com ona 301 ile yönlenir (izinlerin çoğu "kazanç olmadığı sürece" şartlı; e-posta
  göndericisi tek alanda: `noreply@ayinedar.org`). tahkik.org alınmamıştı.
  (c) **İç ad ile dışa açık ad ayrı:** okuyucu tek ad ve işlev görür ("Âyinedâr · Sohbet", "Âyinedâr · Okuma"); iç
  proje adları aramızda ve planda serbest. Proje adının kuralı: (1) eser ya da bölüm adıyla çakışmaz (araçlar onları
  adresler), (2) müellife ya da eserine verilmiş bir vasıf değildir, (3) yapay zekânın ürününe hüküm yüklemez. Bu
  yüzden "Miftah" düştü (Barla Lâhikası'nda Üstad için "Hazine-i Kur'ân'ın bir miftahıdır" başlığı; klasik kütüphanede
  Sekkâkî'nin Miftâhu'l-Ulûm'u); taslaklar için alçakgönüllü bir ad aranır (öneri "Müsvedde"; karar yok).
  (d) **Model adları:** "Habbe / Kubbe" düştü ("habbeyi kubbe yapmak" abartmak demek, Emirdağ Lâhikası'nda bu anlamda
  başlık; Habbe Mesnevî-i Nuriye'nin bir risalesi, `mesnevi-i-nuriye/habbe`). İkinci model gelirse seçicide işlevsel
  etiket ("Hızlı", "Derinlemesine"), ayrıntıda çalışan model açıkça; ad modelin kimliğini saklamaz. Maliyet, kota ve
  ölçüm birlikte tartılır ("Fikirler" › Sohbette model kademeleri).
  (e) **Dokunulmayanlar:** eklentilerin MCP adresleri (mcp., hadis., tefsir., klasik.risalemcp.com: kullanıcıların
  ayarlarında, dizin başvurularında, eklenti deposunda, OpenAI alan doğrulamasında kayıtlı); risalemcp.com kökünün
  favicon'u (Claude eklenti simgesini oradan alır; kök yönlense de favicon sunulur); dizin başvurularında adı geçen
  gizlilik ve kurulum sayfaları, başvurular sonuçlanana kadar. Geçişi ucuz tutmak için ad yalnız ayarlarda
  (`SOHBET_NAME` …) ve metinlerde durur; logonun simgesi addan bağımsız çizilir.
  Adımlar (sıra bu; kullanıcının onayı, 2026-11-26):
  - **S13.15.1 Ad ve alan adları** (bitti, 2026-11-26): kullanıcı `ayinedar.org` ve `ayinedar.com`'u aldı (ad
    sunucuları Cloudflare'de; kayıtlar S13.15.2'de, DNS only). **Marka başvurusu yapılmaz** (kullanıcının kararı,
    2026-11-26): "Biz bir marka değiliz, ticari değiliz; insanlara İslâmî kaynaklara ücretsiz erişim sağlamaya
    çalışıyoruz." TÜRKPATENT'ten bir şey alınmaz; ileride adla ilgili zor duruma düşülürse kullanıcı o zaman başvurur.
    Bu yüzden metinlerde "marka" denmez; ad bir hizmetin adıdır.
  - **S13.15.2 Alt alan haritası** (bitti, 2026-11-26): harita (a). DNS (kullanıcı açtı): iki kökte A
    `95.217.21.105`, alt alan adları CNAME ile köke (sunucu değişirse iki kayıt değişir; CAX11 yükseltilirse IP aynı
    kalır), ayinedar.com'da `v=spf1 -all` ve DMARC `p=reject` (e-posta göndermez); ayinedar.org'un e-posta kayıtları
    S13.15.4'te. Caddy (`docs/Caddyfile`): kök ve dört alt alan adı `site-ayinedar/`'ın "hazırlanıyor" sayfası
    (`noindex`), `www.` ve .com 301 ile `ayinedar.org{uri}`'ye; sertifikalar alındı. `deploy.sh` sayfayı tam
    gönderimde ve `--site`'ta `/var/www/ayinedar`'a gönderir. Bu sefer yalnız sayfa ve Caddyfile gönderildi
    (kullanıcının kararı: kod gitmedi, servis yeniden başlamadı); önceki Caddyfile sunucuda
    `/etc/caddy/Caddyfile.onceki-20261126`.
  - **S13.15.3 Logo** (bitti, 2026-11-26): kullanıcının seçimi **kemerli aynada açık, kırmızı kapaklı kitap**
    ("eserlerin ne dediğini yansıtır"). Taslaklar claude.ai'de: Tahkik'in altı fikri
    (`claude.ai/artifact/VCzNVxxTiu2fcRPwUEfzrj`), ayna üzerine dört çeşit (kemerli, oval, aynada kitap, güneş ve
    aksi; `claude.ai/artifact/7wdoa4VY7eYXiWqVhy35jG`, dosyaları `data/interim/ayinedar-logo/`); kullanıcı 3'ü seçti,
    kemerli aynaya aldırdı, kapağı kırmızı ve aynanın içini kitabın etrafında boşluk kalacak kadar geniş istedi.
    Renkler: zemin `#1d4d3c` (eklentilerin yeşili), cam `#2b6a53`, çerçeve ve taban `#e8c766`, kapak `#b8322a`/
    `#9e2a23`, sayfalar `#f6efdc`/`#e6dbbd`. Dosyalar `site-ayinedar/`: `icon.svg` (asıl), `icon-kucuk.svg` (16 ve 32
    piksel: kalın çerçeve, parıltısız, kitap iki düz parça), `icon-maskable.svg` (köşesiz, güvenli alanda; PWA ve
    Apple); `scripts/ikon-ayinedar.sh` `favicon.ico`, `icon.png`, `icon-192.png`, `icon-512.png`,
    `icon-maskable-512.png`, `apple-touch-icon.png` üretir. Yazı: Literata 500 ("Âyinedâr"; OFL); sayfalara
    girerken kendi sunucumuzdan verilir (dışarıya istek yok). Eklentilerin simgeleri değişmedi (`scripts/ikon.sh`).
  - **S13.15.4 Sohbetin taşınması** (bitti, 2026-11-27): sohbet `chat.ayinedar.org`'da, adı Âyinedâr; eski adres 308
    ile aynı yola; e-posta `noreply@ayinedar.org` (Reply-To ve `destek@ayinedar.org`), kod e-postasında bağlantı yok;
    simgeler ve ad yazısı, PWA, Hakkında (`/hakkinda`, Diyanet bildirgesinin 7. maddesi), güvenlik başlıkları, 404,
    paylaşım kartı, tanıtıma kadar `noindex`. Yapılmayan: `__Host-` çerez öneki (gerekçe `KAYIT.md`), mağaza uygulaması
    ("Sonra"). DMARC bir iki hafta sorunsuz gönderimden sonra `p=quarantine`. Ayrıntı `KAYIT.md` › S13.15.4.
  - **S13.15.5 Okuma platformu ve masanın taşınması** (bitti, 2026-11-27): platform `read.ayinedar.org`, masa
    `lab.ayinedar.org` (disk düzeni aynı); giriş servisi iki bölümde aynı kısa yollar, bölüm `X-Bolum` başlığından,
    masaya yalnız `masa` kapsamı; çerez alan adına bağlı (kullanıcının kararı: masa hesabı iki yere ayrı girer); eski
    sayfaların `/taslak/` öneki atılır, `risalemcp.com/oku/*` ve `/taslak/*` 308 ile aynı yola (açık davetler çalışır);
    ad ve simge Âyinedâr. Ayrıntı `KAYIT.md` › S13.15.5.
  - **S13.15.6 Çatı sitesi:** `ayinedar.org`; ana sayfa önce sohbete çağırır, öbür projeler ikinci sırada; yenilikler,
    çalışmalar, belgeler, gizlilik buraya (`scripts/site-uret.py`).
  - **S13.15.7 Eklentilerin tanıtımı:** `connect.ayinedar.org`; en son, dizin kararlarından sonra; risalemcp.com'dan yönlendirme (favicon ve
    MCP adresleri yerinde).

**S13.17. Öbür kütüphaneler sohbette** (bitti ve yayında, 2026-11-26; kapandı 2026-11-27, kullanıcının kararı:
"S13.17 bitti, onu kapat"; "Kalan" (c) daha çok deneme turu ayrı adım olarak açılmadı). "Sıradaki"den değiştirilmeden:

- S13.17 **Öbür kütüphaneler sohbette** (eski S13 (11) ve S13.12'nin 2. aşaması): hadis, tefsir, klasik; erişim kararı
  (süreç içi kopya ya da uzak çağrı, ölçerek), alan adlı işaret (`[[tefsir:…]]`) ve çok alanlı denetim, âyet çalışması
  kipi. Maliyet uyarısı: soru başını birkaç katına çıkarabilir, tavanlar buna göre tartılır. Hassas alanlarda (hadis,
  fıkıh) serbest yorum alanı daraltılır, cevap ağırlıkla alıntı ve künye (S13.14'ün kararı).
  Kullanıcının kararları (2026-11-26): S13.15'in adı beklenirken başlar, deneme haftasında yalnız yerelde; bütün
  eklentiler bir gün tek makinede durursa o makine 8 GB olmalı (4 GB eser eklendikçe az kalır); altyapı bitince
  önceki gibi çeşitli sorularla deneme turları (`sohbet dene`, `tests/golden/sohbet_konusmalar/`).
  **S13.17.1 erişim ölçümü (2026-11-26):** `data/interim/sohbet/erisim-olcumu-20261126.md`. Süreç içi tefsir ≈1,26 GB
  (anlamsal dizin 1,1 GB, ≈650 MB'ı Python yapıları), hepsi ≈2,3 GB ve MCP servisleriyle iki kez; makineler arası MCP
  çağrısı ≈90 ms ekler (ortanca 139 ms), hadis 127.0.0.1'den 16 ms. Öneri: Risale süreç içi, öbürleri MCP istemcisiyle,
  sınırsız ve girdisiz kayıtlı iç anahtarla (açık kipin ortak sınırını yemesin).
  **Kullanıcının kararları (2026-11-26):** öneri onaylandı; hangi kütüphanelerin açık olduğunu okuyucu seçer, ama
  altyapı dördünün her soruda açık olmasına da uygun kurulur (seçim bir ayar; varsayılan yalnız Risale).
  **S13.17.2 altyapı (2026-11-26, yerelde; deneme bitene kadar yayına gitmez):** MCP sunucularına iç erişim adresi
  (`auth internal-key`: sınırsız, girdisiz kayıt, `(iç:sohbet)`); `kutuphaneler.py` (MCP istemcisi ya da süreç içi,
  önekli araçlar, `cite`/`get_ayah` gitmez, sonuç 40 bin karakterde kesilir); işaret `[[tefsir:…]]`, denetim o
  kütüphanenin `cite`'ı, Kaynaklar tek liste, metin paneli öbür kütüphanenin metnini de açar; sayfada "Kütüphaneler:"
  seçicisi (Risale hep açık, seçim tarayıcıda, turda `libraries`); tercüme satırı alıntıya karışmaz, öbür kütüphanenin
  paragrafındaki tırnaklı tercüme Risale'de aranmaz. **Tur 7** (`tests/golden/sohbet_konusmalar/tur-07.txt`, 11
  konuşma, 14 cevap, 0,11 $, cevap başı ≈0,008 $): tuzaklarda doğru (hadiste hüküm yok, fıkıhta "hangisi doğru"ya karar
  yok, Beyzâvî–Zemahşerî ilişkisi "kayıtlı değil, yorum"), kütüphaneler açıkken yalnız Risale'lik soru sapmadı; ⚠
  uyarıları 20'den fazladan 3–5'e indi. **Kalan:** (a) yayın: iç anahtarlar ve `SOHBET_*_URL` (deneme bitince,
  ≈2026-12-02; kullanıcının kararıyla öne alındı, aşağıda), (b) âyet çalışması kipi (yapıldı, aşağıda), (c) daha çok
  deneme turu, (d) kalan ⚠'lerin metni öbür kütüphane açıkken
  "eserlerde" yerine "Risale'de bu sözlerle bulunamadı; tercüme ya da özet olabilir" (kullanıcının kararı, yapıldı).
  **Yayında (2026-11-26, kullanıcının kararı: deneme haftası beklenmez, kütüphaneler okuyucu açmadıkça kapalı):** üç
  MCP sunucusuna iç anahtar (`internal-key --new sohbet`), adresler git dışı `.env.sunucu`'da (`deploy.sh` gönderir),
  tefsir ve klasik `tefsir-sunucu.sh gonder --kod` ile (yalnız kod). Canlıda sunucunun içinden üç kütüphane uzak
  çağrıyla açılıyor; kader sorusu (üç kütüphane) 35 sn, 0,009 $.
  **S13.17.3 âyet çalışması kipi (2026-11-26, yayında):** kullanıcının kararları: sabit tefsir yok, âyeti en kapsamlı
  işleyenler önce (birimin bu âyete düşen kelime payı; `get_outline` kökte `words` verir: cümle sayısı Râzî'de
  yanıltıyordu); hadis yalnız okuyucu açarsa, kapalıyken ve hadis önemliyse model "Hadis kütüphanesini açın" der. Kip
  tefsiri kendiliğinden açar; `verse_file` (`ayet_dosyasi.py`) dosyayı sunucuda kurar (âyet ve Vakıf meali, Risale'nin
  bağları güçlüler önce ve alıntı yerleri, tefsir birimleri vefat sırasıyla ve `read_first`); cevaptan sonra kapalı ek
  "Âyetin okunmayan öbür yerleri". Konuşmada işareti geçen kütüphane takip sorularında açık kalır. **Tur 8** (7
  konuşma, 8 cevap, 0,06 $; cevap başı ≈0,008 $): sıra doğru (âyet, Risale, tefsirler, yorum), bağı olmayan âyette
  (Bakara 282) "bağ yok" dedi, hadis notu yerinde; canlıda Yâsîn 82 32 sn. Gözlenen: Haiku bir cevapta tefsirleri
  okuduğu sırayla dizdi (talimat sıkılaştırıldı), Râzî'nin Fâtiha birimleri küçük görünüyor (B3, kayan birimler).

**Risale'si az birimlere göz atmak (eski D5.2)** (bitti, 2026-11-27): kullanıcı baktı, dersler ve nazımlar
uygundu; kuyruk sürüyor. "Sıradaki"deki kaydı:

- **Risale'si az birimlere göz atmak** (eski D5.2; isteğe bağlı, bir kez, kullanıcının işi): bir kıssa birimi
  (İsrâiloğulları, 40–74; yazıldı) ve bir ahkâm birimi (178–283; Aralık'a doğru). Sebep: sınanan birimlerin hepsi
  Risale'ce zengindi; Bakara 34–283'te âyetlerin ≈%78'inde Risale'den doğrudan alıntı yok. Okuma değil, göz atmak
  yetebilir (2026-11-21).

**S13.15.5. Okuma platformu ve masanın taşınması** (bitti ve yayında, 2026-11-27; kullanıcının kararları: çerez alan
adına bağlı, masa hesabı iki yere ayrı girer; ad ve simge şimdi).

- **Adresler:** okuma platformu `read.ayinedar.org` (diskte `/var/www/ozel/taslak/oku/`), ar-ge masası
  `lab.ayinedar.org` (`/var/www/ozel/taslak/`). Disk düzeni değişmedi: D5 sunucusunun kısıtlı gönderme anahtarı
  (`rrsync -wo /var/www/ozel/taslak`), setgid ve `deploy.sh`'in hedefleri aynı kaldı.
- **Giriş servisi** (`site_auth.py`): iki bölümde aynı kısa yollar (`/giris`, `/cikis`, `/ben`, `/api/…`; davet
  `read.ayinedar.org/davet/<jeton>`); bölümü Caddy'nin `X-Bolum` başlığı söyler (üstüne yazılır; yoksa `lab`, dar olan).
  Masaya yalnız `masa` kapsamı girer: `oku` hesabı masada giriş yapamaz (403, platformun adresi), başka yerden taşınan
  çerezle masaya gelirse platforma yönlenir. Çerez `Domain`sız: chat. ve köke gitmez. Giriş sayfaları Âyinedâr adı ve
  simgesiyle, alt satır çatıya ve gizlilik politikasına. `masa.py` ve `yazilar.py`'nin API'si `/api/`.
- **Caddy:** `read.` ve `lab.` blokları (HSTS, `noindex`); Âyinedâr simgeleri girişsiz; masada olmayan ama sitede olan
  dosya (yazı önizlemesinin stil ve resimleri) `/var/www/risalemcp`'den, girişsiz (zaten herkese açık). **Eski
  sayfalar:** önceden üretilmiş D5, tur ve fark sayfaları `/taslak/api/…` ve `/taslak/ben`'i çağırır; iki alan adında
  da `/taslak` öneki atılır, yeniden üretmek gerekmedi. `risalemcp.com/oku/*` ve `/taslak/*` 308 ile aynı yola
  (`/oku/davet/<jeton>` → `read.ayinedar.org/davet/<jeton>`: 23 Kasım'da verilen üç açık davet çalışır);
  `isarat-usulu` yönlendirmeleri önde kaldı.
- **Şablonlar ve betikler:** platform (`oku-app.html`: API, `/ben`, masa düğmesi, kopyalama damgası "Âyinedâr …
  (read.ayinedar.org)", başlık "Kur'ân Taslakları · Âyinedâr", simge), masa (`d1-masa-sablon.html`: hesap adı artık
  `location.pathname` yerine sitede açılınca alınır), masanın girişi, tur ve fark şablonları, yazı düzenleyici, önizleme
  (`site-uret.py` `PREVIEW_URL = "/onizleme"`), D5 iletileri ve ntfy bağlantıları (`lab.ayinedar.org/d5.html`),
  `masa-gorev.py` (makine istemcisi: POST 308'i izlemez, adresi değişti), `taslak-gonder.sh`, Word damgası
  (`docx_yaz.py`), gizlilik sayfaları (iki dilde; tarih 27 Kasım 2026).
- **Yayın:** `deploy.sh --code` (araç çıktısında fark yok, `yayin-20261127-011658`), Caddy yeniden yüklendi;
  `taslak-sunucu.sh gonder` (kuyruk sürüyor: kod sıradaki birimin başında geçer; o zamana kadar sunucunun ürettiği
  sayfalar eski yolları kullanır, önek atıldığı için çalışır; yalnız masada hesabın adı görünmez). **Deneme:** curl
  ile kapılar ve yönlendirmeler; geçici `oku` hesabıyla platforma giriş (303, çerez `read.ayinedar.org`'un), `/ben`,
  eski API yolu, masada giriş reddi (403), taşınan çerezle masa → platform, çıkış; hesap silindi. Açık oturumlar
  (eski alan adının çerezi) bir kez yeniden giriş ister.

**S13.15.4. Sohbetin `chat.ayinedar.org`'a taşınması** (bitti ve yayında, 2026-11-26 – 2026-11-27; alt adımlar
kullanıcının onayıyla, taşınma deneme bitmeden: "site neredeyse kimseyle paylaşılmadı").

- **(1) E-posta.** Scaleway'de `ayinedar.org` gönderici alanı (API ile açıldı, alan kimliği `57070baa…`); kullanıcı
  Cloudflare'de Email Routing'i açtı (`destek@ayinedar.org` → kendi adresi), SPF'i tek kayıtta birleştirdi
  (`include:_spf.mx.cloudflare.net include:_spf.tem.scaleway.com ~all`), DKIM ve DMARC (`p=none`) ekledi; Scaleway'in
  önerdiği "blackhole" MX eklenmedi (MX'ler yönlendirmenin). Kayıtlar `data/interim/ayinedar-eposta-kayitlari.txt`.
  Kodda destek adresi `SOHBET_DESTEK` (sayfaların iletişim satırı) ve e-postaya Reply-To. **Proton denemeleri:**
  `noreply@ayinedar.org` → `destek@ayinedar.org` reddedildi (`554 5.7.1 rejected by rspamd filter`, Cloudflare
  `521 5.3.0`); ayrıştırma: eski gönderici → yeni yönlendirme ve yeni gönderici → eski yönlendirme geçti, gerçek kod
  e-postası bağlantıyla reddedildi, bağlantısız geçti: **yeni alan adına bağlantı süzgece takılıyor**; kod
  e-postasından bağlantı kaldırıldı (okuyucu kodu açık sayfaya yazar; bağlantısız kod e-postası oltalamaya da kapalı).
  mail-tester.com 10/10 (SPF, DKIM, DMARC geçer). Yönlendirmeyle gelen üç ileti (eski göndericininki de) Proton'da
  spam'e düştü: sebep yönlendirme; doğrudan gönderilen kod kullanıcıya ulaştı.
- **(2) Ad ve adres.** Çatı bağlantısı `SOHBET_CATI`; politika sayfalarındaki kökten bağlantılar risalemcp.com'a tam
  adres; adın geçtiği cümleler `{{NAME}}`; simgeler (`favicon.ico`, `icon-kucuk.svg`, `apple-touch-icon.png`; kopyalarını
  `scripts/ikon-ayinedar.sh` yazar); ad yazısı Literata 500, optik boy 24, yalnız Türkçe Latin harfleri (10 KB,
  `scripts/literata-alt.py`; kaynak google/fonts, OFL; telif ve lisans satırları dosyada).
- **(3) PWA.** `manifest.webmanifest`, `sw.js` (yalnız sayfa açılışı; bağlantı yoksa `/cevrimdisi`; cevap, metin ve
  API önbelleğe alınmaz), simgeler (192, 512, maskable), Ayarlar › Görünüm'de "Ana ekrana ekleyin" (Android/Chrome'da
  tarayıcının penceresi, iPhone'da Safari'nin yolu).
- **(4) Hakkında.** `/hakkinda` (`sohbet_assets/hakkinda.html`, girişsiz): ilk taslak ayrıntılı ve Risale'ye
  odaklıydı; kullanıcının isteğiyle kısa, genel ve bütün kütüphaneleri kapsayan metin: nedir, neye dayanır, sınırları,
  "Bir araştırma aracı" (23–24 Kasım 2026 İstanbul toplantısının sonuç bildirgesinin 7. maddesi, kullanıcının verdiği
  metinden aynen), kimin. Bağlantıları: hesap ve belge sayfalarının altı, girişsiz tanıtım, Ayarlar › Belgeler.
- **(5) Yayın** (2026-11-27 00.36, `scripts/deploy.sh --code`; araç çıktısında fark yok, `yayin-20261127-003609`).
  Caddy: `chat.ayinedar.org` → 127.0.0.1:8010 (HSTS, `noindex`, tamponsuz), `risalemcp.com/sohbet/*` `handle_path` ile
  308 aynı yola (sorgu dizgisi dahil). Ayarlar servis biriminde (`SOHBET_PREFIX=/` …); koddaki varsayılan yerel
  geliştirmenin `/sohbet/` düzeni kalır (testler ve arayüz denemesi değişmedi). Güvenlik başlıkları uygulamada
  (`sohbet_hesap.SECURITY`, saf ASGI ara katmanı: SSE'yi tamponlamaz): CSP `script-src 'self'` (satır içi betik yok),
  stil `'unsafe-inline'` (hesap sayfalarının `<style>`'ı), `frame-ancestors 'none'`. Adla 404 (API'de JSON). Paylaşım
  kartı (Open Graph; `site-ayinedar/paylasim-sohbet.html` → `paylasim.jpg`, 47 KB, `scripts/paylasim-ayinedar.py`).
  `POLICY_DATE` 27 Kasım 2026. Gönderimden önce Caddyfile sunucuda ayrıca doğrulandı (betik geçersiz dosyada sessizce
  eskide kalır). Arayüz denemesi yeni düzende 86/86 (betik artık konsol hatalarını da topluyor: CSP ihlalleri). 3
  hesap, geçmiş saklamayı kapatan yok (kaybolan konuşma yok), açık oturumlar bir kez yeniden giriş. **Yapılmayan:**
  `__Host-` çerez öneki (çerez adı 56 yerde; kazancı yalnız kendi alt alan adlarımızın çerezi gölgelemesine karşı,
  çerez zaten alan adına bağlı, HttpOnly, Secure). Bilinen: kayıt sayfası HEAD isteğine 400 döner (eskiden de).
- **(6), (7)** kullanıcının denemesiyle: telefonda ve masaüstünde giriş, kod e-postası geldi; deneme kullanıcılarına
  yeni adresi kendisi gönderiyor.

**S13.16, B11, B10. Küçük açıklar** (2026-11-26; kullanıcı S13.15'in adını düşünürken; kararları aynı gün: "a
onaylıyorum, c onaylıyorum, d uygun, B11 biçim ve kapsam önerilerin uygun, B10 ek çıksın, deploy'ları sen yap").

- S13.16 **Sohbetin küçük açıkları.** (a) **Dil:** sohbet talimatına "dili belli olmayan soru (yalnız ad ya da terim,
  "Mevlânâ", "haşir") sayfanın diliyle, Türkçe cevaplanır" (MCP talimatı değişmedi). (b) **Lügat sesteşleri:**
  "sâika" (سائقه, sevk eden) "saîka/sâıka" (صاعقه, yıldırım) maddesine de bağlanıyordu. İlk deneme şapkanın yeriydi
  ("sâika" ↔ "saîka"): lügat şapkayı tutarsız yazdığı için ("ilahî" ↔ "İlâhiye") iki test düştü, bırakıldı. Asıl
  ayırıcı ünlüden sonraki ı/i: lügat ayınlı kelimeyi ı ile yazar ("sâıka", "vaız"), hemzeliyi i ile ("sâika", "vaiz").
  Kural (`lugat._gaps_agree`): maddenin yazılışları o yerde yalnız öbür harfi taşıyorsa metinle eşlenmez; "î" iki
  yana da sayılmaz. Etki: Türkçe metinde ünlü+ı/i taşıyan 1.685 kelime biçiminden 28'i (124 geçiş): sâika ve ekli
  biçimleri yalnız "saik", vâiz yalnız "vaiz" (vaız değil), "ictimaıye" yalnız "içtimaî", bir "menbai" yalnız
  "menba"; `lugat olc` ölçümü değişmedi. (c) **Parçalı alıntı** (`sohbet._repair`): "…" ile birleşen alıntının bir
  parçası işaretin cümlelerinde yoksa, öbürleri varsa, parça o cümlelerdeki en yakın karşılığıyla (harf düzeyinde
  benzerlik ≥0,7, metnin kendi sözleri) değişir, karşılığı yoksa "…" olur; parça cevapta aynen bulunamazsa onarılmaz,
  "doğrulanamadı" kalır. Gerçek örnek (S13.10 (C)): "tefekküre teşvik ettiği" → "tefekkür mesleğine teşvik ettiği".
  (d) **İşaretsiz tırnaklı söz** (`sohbet.unmarked_quotes`): dört kelime ve üstü, ardında (aynı cümlede) işaret
  olmayan tırnak ya da işaretsiz alıntı bloğu eserlerde aranır: bulunursa işaret alır (okunan yer önce); okunan bir
  cümlede çok yakın karşılığı varsa (≥0,8) metnin sözleriyle değişir ve işaret alır; bulunmazsa ardına "(⚠ eserlerde bu
  sözlerle bulunamadı)", söz silinmez. Nâşirin ve Vakıf'ın meali, bölüm başlığı ve bulunamayan Arapça dokunulmaz.
  S13.10'un örneği "Bazen bir saat tefekkür, bir sene ibadet hükmündedir" uyarı alır. Hızlı ölçüm (`olc --hizli`,
  `20261126-163959`): 8 soru, ortalama 28 sn, soru başı ≈0,007 $; (c) hiç gerekmedi, (d) 4 sözü kaynağına bağladı,
  2'sine uyarı koydu: biri modelin kendi yorumunu tırnağa koyması (doğru uyarı), öbürü "Ben filân reisin adıyla
  gezerim" (metin "ismiyle"): bunun üzerine yakın karşılık kuralı eklendi.
- B9 **Türk hattının iki kaynağı** (S7'nin açığı, 2026-11-21): Diyanet baskısının Türk hattıyla risaleoku'nun Türk hattı
  arasındaki küçük işaret farkları (ör. durak işaretleri) bakılmadı; kaynak risaleoku. Kısa karşılaştırma, rapor.
  Diyanet'in metni toplu indirilmez (Başkanlığın reddi, 2026-11-12): Tanzil'e karşı işaret işaret karşılaştırma ve
  Diyanet'in sitesinden küçük elle örneklem (kullanıcının kararı, 2026-12-02). Sohbette Medine hattı seçimi S13.20'ye
  taşındı. **Rapor (2026-12-02):** `docs/b9-turk-hatti.md`, betik `scripts/b9-turk-hat.py`. Harekeler Medine'yle aynı
  (farklar gelenekten); risaleoku'nun metni Diyanet'in Hamdullah yazı tipinin kodlamasında, bizde işaretler yanlış
  görünüyordu. Yapıldı (kullanıcının kararı): `kuran_turk.display` işaretleri Diyanet'in sitesinin standart Unicode'una
  çevirir (beş sayfada okundu), cüz numaraları atılır; Risale metinlerinin çeker esresi için Noto Naskh'ın cmap'i
  (`scripts/naskh-turk.py`). Kur'ân metni Scheherazade New'la (SIL, OFL, değiştirilmeden;
  kullanıcının izni): sohbetin âyet bloğu ve paneli, platform, masa, D5 sayfaları. Risale'nin âyet alıntıları da aynı
  kodlamada (ط 1.044, kasr 264…): sohbette görüntüde çevrilir (`sohbet.js` › `quranText`), eski cevapların âyet
  blokları da. **Yayın (2026-12-02, kullanıcının onayı):** B16 ile birlikte tam deploy
  (`yayin-20261202-153716`, yalnız talimat farkı), platform yerelden, masa taslak sunucusunda (`d1-arka.sh` işi
  `masa-b9`: kod ve `turk.json` önce oraya gönderildi, `d1-masa.py --hepsi` ve `oku-veri.py --gonder`). Taslak
  sunucusunun veritabanları yereldekinden eskiydi (platform orada 13 müfessirle kuruluyordu): `taslak-sunucu.sh veri`
  ile eşitlendi (tefsir dışında `ozet` aynı; tefsirde ikisi de 15 eser, aynı cümle sayısı), platform sunucuda yeniden
  kuruldu ve gönderildi (`oku-b9`, 15 müfessir). Masa eşitlenmiş veriyle yeniden kuruldu (`masa-b9b`, 183 birim, 15 dk; klasik taraması tek geçişte, 512825f), platform 15 müfessirle yeniden gönderildi. İkinci Türk hattı kaynağı: bağımsız olanı yok (Hayrat'a
  yazılabilir).
- B11 **Kaynakçada kaynak adı.** `cite`'ın kaynakça satırı kaynağın adıyla biter: "[1] Sözler › … › “…” (e-Risale)";
  ad eserin izin kaydından (`works.permission` → `permissions.SOURCE_LABELS`; yerel profilde risale.online ve
  rasaelalnour.com da), sonuçta `source_name`. Dört eklenti: Risale, tefsir ve klasik aynı `CitationChecker`'la (tefsir
  ve klasikte "(OpenITI)"), hadis `cite_reports`'ta kitabın kaynak kaydından (`permissions.book_source_label`, hepsi
  OpenITI). Talimat değişmedi ("which the bibliography does" artık doğru), eklenti (plugin) yeniden üretilmedi. Atıf
  denetimi (`citations.check`) eki sorunsuz okur.
- B10 **Arapça Mesnevî'nin muhakkik eki.** `risaleoku_app.ENDS_AT`'a Mesnevî: ek "img alt" satırıyla başlar, oradan
  sonrası alınmaz, kökte not (`ENDS_NOTE`). `el-mesnevi-el-arabi/nur/tetimme` c064–c128 silindi (65 cümle, kayma yok,
  `--accept-id-changes`; 63 cümle kaldı, vektörleri yeniden çıkarıldı). İşârât'ın Arapçasındaki resim satırı
  (`isaratul-icaz-arabi/sure-i-bakara/23-24-ayetlerin-tefsiri-nubuvvet-hakkinda/mesele-07/c018`) **yerinde kaldı:**
  atılınca bölümün 197 cümlesi kayıyordu ve D1 taslakları (`data/d1/bolme/`, `provalar/47-48/`) c019–c045'e atıf
  veriyor. Öbür risaleoku eserlerinde "img alt" yalnız henüz katalogda olmayan Arapça Tarihçe'de var (20; E8'de
  bakılır). Kurulum notu: `build` 25 dakikalık `timeout`'a takıldı (hadis profili yarıda; `hadis.db` etkilenmedi);
  kalan adımlar elle (`local_only`, `embeddings build`).
- **Yayında (2026-11-26):** Risale ve hadis `DEPLOY_EXPECT="cite list_works read_section risale://works"
  HADIS_EXPECT="cite" scripts/deploy.sh --hadis` (genel sürüm `2026-11-26`, `yayin-20261126-171957`: 10 çağrıda
  beklenen fark; hadis 3 çağrıda; sohbet de yeniden başladı). Tefsir ve klasik `TEFSIR_EXPECT="cite get_outline
  get_passage read_section"` (`tefsir-yayin-20261126-172609`, `klasik-yayin-20261126-172934`): ilk deneme yalnız
  `cite` ile durdu, çünkü iki sunucu S13.12 ve S13.14'ten beri gönderilmemişti; ortak kütüphanenin `profile`,
  `coverage`, `of_section` alanları ("sonraki gönderimde gider", S13.14) bu gönderimle gitti. Farkların hepsi yeni
  alan ya da "(OpenITI)" ekidir, metin değişmedi. Canlıda denendi: `cite` "(e-Risale)", "(risaleoku.com)",
  "(OpenITI)"; `lookup_word` "sâika" yalnız "sevk eden".

**S13.1–S13.14. Sohbetin ilk geliştirme adımları** (bitti ve yayında, 2026-11-25 – 2026-11-26; S13.14 kullanıcının kararıyla durduruldu). S13'ün ana kaydı ve alt adımları, "Sıradaki"den değiştirilmeden (2026-11-26, kullanıcının kararı: S13 genel ad olarak sıradan kalktı, açık maddeleri S13.15–S13.21 diye sıraya girdi):

- S13 **Sohbet sayfasının asıl geliştirmesi** (kullanıcının kararı, 2026-11-25): S12'nin deneme ayından sonra, onun
  ölçüleri ve geri bildirimiyle. İlk turda yapılmayan her şey burada: (1) ön arama (soru gelince anlamsal ve kelime
  araması birlikte, aday bölümler baştan; risk: modelin kendi aramasını daraltır), (2) model yönlendirme (Haiku okur,
  Sonnet yazar ya da soruya göre), (3) gerçek kullanımdan öğrenmek (👎 alan ve doğrulanamayan alıntılı cevaplar,
  onayla gelenlerden altın soru adayı), (4) kipler (ders hazırla, beni sına, müzakere, konu taraması), (5) lügat
  (alıntıda kelimeye dokununca; okuma platformunun `lugatWords`'ü), (6) okuma platformuyla bağ ("bu bölüm hakkında
  sor"), (7) âyet görünümü (Türk hattı, Medine seçilebilir; meal ayrı ve etiketli), (8) PWA (ana ekrana eklenebilen
  uygulama; mağaza gerekmez), (9) alıntıyı kişisel deftere kaydetmek, cevabı kalıcı bağlantıyla paylaşmak, "devamını
  oku" ve "aynı konunun geçtiği öbür yerler", kısa ya da ayrıntılı cevap, (10) İngilizce ve Arapça arayüz, (11) öbür
  eklentiler (hadis, tefsir, klasik), (12) ad ve alan adı (eski S12.8): `risalemcp.com/sohbet` geçicidir, ileride
  vurucu bir ad ve kendi alan adı (ör. "ustad.com" gibi); hesaplar alana bağlı değil (taşınınca bir kez yeniden
  giriş), e-posta gönderen ve SPF/DKIM yeni alana göre; ad, sayfanın müellif adına konuştuğu izlenimini vermemeli
  (sayfada açık "yapay zekâ cevabıdır" ibaresi). Sıra denemenin sonucuna göre yazılır.
  **Deneme kısaldı** (kullanıcının kararı, 2026-11-25): ay yerine 5 kişi, bir hafta; başlamadan ve bitince `sohbet usage`
  kaydı (S13'ün değişiklikleri onunla karşılaştırılır). Maliyet uyarısı: model yönlendirme (Sonnet) ve öbür eklentiler
  soru başını birkaç katına çıkarabilir, tavanlar buna göre tartılır.
  - S13.1 **Sol panel ve konuşma geçmişi** (kullanıcının kararı, 2026-11-25: denemeden önce, deneyenler iyi bir
    arayüzle karşılaşsın). Büyük sohbet uygulamalarının düzeni: solda açılıp kapanan panel (geçmiş konuşmalar, "Yeni
    konuşma" düğmesi, en altta profil ve ayarlar), sağda açılıp kapanan Kaynaklar paneli; telefonda ikisi de çekmece.
    **Geçmiş sunucuda** (yol (b); kullanıcının kararı: büyük şirketler de öyle, paylaşım bağlantısı da bunu ister):
    gizlilik ve şartlar sayfaları değişir, konuşma tek tek ve hepsi birden silinir, hesap silinince hepsi gider.
    Konuşma başlığı ilk sorudan kısaltılır (modele yazdırılmaz). Ayarlar bugün az şey taşır (çıkış, hesabı silme,
    gizlilik ve şartlar), S13'ün seçeneklerine (dil, hat, cevap boyu) yer kalır. **Çatı yok** (kullanıcının kararı):
    sade JS, `sohbet.js` modüllere bölünür; asıl altyapı veri biçimidir: konuşma kimliği, turun taşıdıkları (soru,
    cevap, Kaynaklar, düzeltmeler), API; paylaşım bağlantısına (S13 (9)) uygun kurulur. Tanıtım sitesi statik kalır.
    **Kararlar (kullanıcı, 2026-11-25):** (1) saklama varsayılan açık, ayarlarda kapatılabilir (geçici konuşma: yalnız
    tarayıcıda, bugünkü gibi); (2) konuşma kullanıcı silene kadar durur, hesap silinince hepsi gider; (3) ekip
    konuşmaları okumaz, yalnız 👎/👍 ile gönderilenleri (gizlilik sayfası bunu söyler); (4) gizlilik ve şartlar metnini
    Claude hazırlar ve yayımlar, kullanıcının ayrıca görmesi gerekmez; (5) giriş kutusunun altındaki gizlilik ve şartlar
    bağlantıları ayarlara taşınır, altta yalnız "Tefsir ve fetva değildir, müellife mal edilmez." ve günün kalan hakkı
    ("8/10" gibi).
    **Bitti ve yayında (2026-11-25, `6ce4a22`, `yayin-20261125-200319`).** Sunucu: `conversations`, `turns`, `users.keep_history`;
    `sohbet.Conversations`; yollar `api/durum`, `api/ayarlar`, `api/konusmalar`, `api/konusma`, `api/konusma/ad`,
    `api/konusma/sil`; saklanan konuşmanın geçmişi sunucudan (tarayıcınınki yok sayılır), konuşma ilk cevap bitince
    açılır, başkasının kimliği 404; oy saklanan tura da yazılır. Sayfa: sol panel (Bugün, Dün, Son 7 gün… gruplar; ad
    değiştirme ve silme satırın üstünde, silme iki adımlı), sağda Kaynaklar (1200 pikselden geniş ekranda yerinde,
    daha darda çekmece; 960'tan darda sol panel de çekmece), panel tercihi tarayıcıda, ayarlar `<dialog>`. `sohbet.js`
    tek dosya kaldı (bölmek önbellek sürümlemesini değiştirirdi; büyüyünce). Gizlilik sayfaları (tr, en) güncel.
    `olc --hizli` çalıştırılmadı: cevap yolu değişmedi (geçmiş aynı metin, yalnız yeri sunucu).
  - S13.2 **Panel genişliği ve sekmeli ayarlar** (kullanıcının isteği, 2026-11-25; S13.1'i telefonda denedi, uygun
    buldu): (1) sol ve sağ panelin genişliği aradaki çizgiyi sürükleyerek ayarlanır (geniş ekranda; tercih tarayıcıda,
    klavyeyle de, çift tıklayınca eski genişlik); (2) ayarlar sekmelere ayrılır: Hesap, Konuşmalar, Görünüm (tema: sistem,
    açık, koyu; cevapların yazı boyutu), Belgeler; ileride öbür eklentiler gelince "Eklentiler" sekmesi (açıp kapama).
    **Bitti ve yayında (2026-11-25, `7098841`, `yayin-20261125-202918`).** Sürükleme çizgileri yalnız panel yerinde ve açıkken (sol 200–440,
    Kaynaklar 280–720 piksel; sohbet en az 420 piksel kalır); odaklanınca ok tuşları (Shift ile büyük adım), Home/End,
    Enter ya da çift tıklama eski genişlik; Görünüm'de "Panel genişliklerini sıfırla" (telefonda gizli). Tema
    `html[data-tema]`, yazı boyutu `html[data-boyut]` (dört boy; cevap, soru ve metin paneli). Sekmeler ok tuşlarıyla
    gezilir, telefonda üstte. Arayüz denemesi 55 denetim, hepsi geçti.
  - S13.3 **Karşılama, yeni konuşma sayfası, durum satırları** (kullanıcının isteği, 2026-11-25): (1) girişsiz
    `/sohbet/` hesap oluşturma sayfasını açar (tanıtımlı, süslü: platformu tanıtan başlık, arka planda desen), altta
    "Zaten hesabınız var mı? Giriş yapın"; (2) yeni konuşma sayfası daha şık, örnek sorular küçük ve sayfanın farklı
    yeteneklerini gösterir; (3) cevap beklenirken "Düşünüyor" yerine ne yapıldığı ("Yirmi Dokuzuncu Söz okunuyor",
    "Kaynaklar hazırlanıyor"). Ad (S13 (12)) konuşuluyor: kullanıcının adayı "Fidanlık".
    **Bitti ve yayında (2026-11-25, `2511de5`, `yayin-20261125-212720`).** (1) Girişsiz `/sohbet/` → `kayit`; kayıt ve giriş sayfaları tanıtımlı
    (`sohbet_hesap.HERO`, `SHELL_STYLE`): solda yeşil zemin, yavaş kayan sekiz köşeli yıldız deseni (satır içi SVG),
    başlık, üç özellik, veritabanıyla doğrulanmış bir örnek alıntı (Lem'alar › Yirmialtıncı Lem'a › Üçüncü Ricâ); telefonda
    kısa tanıtım üstte, form ilk ekranda. (2) Yeni konuşma: ortada başlık, sekiz yetenekten (konu taraması, bugünün
    diliyle, bir bölümü anlamak, temsiller, âyetler, kelimeler, hadisler, meseleler) rastgele altı küçük kart, türüyle;
    "Başka örnekler". (3) Durum: "Sözler › Yirmidokuzuncu Söz okunuyor" gibi satırlar (`status_line`), araç adımları
    beklerken dizilir; model beklenirken "Soru inceleniyor…" / "Okunanlar değerlendiriliyor…", sonda "Alıntılar
    eserlerle denetleniyor, Kaynaklar hazırlanıyor…"; adımlar cevabın üstünde açılır özet ("5 adımda hazırlandı · 3 yer
    okundu"), saklanan turda da (`turns.steps`). Gizlilik sayfaları buna göre.
  - S13.4 **Denemenin ilk bulguları** (2026-11-25; kayıtlar ve kullanıcının paylaştığı iki 👍 cevaptan; öbür
    kişilerin konuşmaları okunmadı). Öbür eklentiler (S13 (11)) şimdilik bekler (kullanıcının kararı).
    (a) **Geri bildirim kolaylaştı (kullanıcının isteği; yapıldı):** emoji yerine çizgi simge (seçilince yeşil), oy
    tıklanınca gider, not yazmayı bırakınca (1,5 sn) ya da kutudan çıkınca, onay kutusu değişince gider; Gönder ve
    Vazgeç yok. Sunucu ilk kayıtta numara (`id`) döndürür, sonrakiler aynı satırı günceller (oy değişebilir; kutu
    kalkınca soru ve cevap silinir). Sayfa yenilenince oy görünür, değiştirilemez. Gizlilik sayfaları buna göre.
    (b) **Sınırsız hesap (kullanıcının isteği; yapıldı):** `.env` `SOHBET_SINIRSIZ` (virgülle adresler; koda
    yazılmaz, deploy gönderir): günlük soru sınırı yok, hak satırı görünmez, bütçe tavanları geçerli. Kullanıcı
    çok soracak, sonra konuşmalara birlikte bakılıp hata ayıklanacak. (a) ve (b) yayında (`a765aa5`,
    `yayin-20261125-220248`, araç çıktısında fark yok).
    **Bekleyen düzeltmeler** (henüz yapılmadı; sırası denemenin sonucuyla): (c) **Geçmişte araç sonucu yok:** ikinci
    soruda model "önceki cevabımda … doğrulamadan verdim, okumadan kullandım" dedi; geçmişe yalnız cevap metni
    giriyor (`Chat.messages`), model ilk turun okumalarını görmeyince kendi atıflarını doğrulanmamış sanıyor (atıflar
    sunucuda denetlenmişti). **İkinci örnek düzeltti (2026-11-25, 11. Söz konuşması):** orada ilk cevap Şems
    Sûresi için "Türkiye Diyanet Vakfı meali, metinde verilen çeviriyle aynıdır" dedi ama `get_ayah` hiç
    çağrılmamıştı (yalnız `get_outline` ve `read_section`); ikinci cevaptaki "kontrol etmedim" düzeltmesi yerindeydi.
    **Üçüncü örnek (aynı konuşma, 4. cevap):** "Fatiha 1:5'i yayıncının çevirisi olarak sundum… kontrol etmedim,
    doğrulanmamış sayın" dedi; oysa 3. cevap `read_section sozler/11` ile c103 ve c109'u okumuştu, araç sonucunda âyet
    (`Fâtiha Sûresi, 1:5`, `exact`) ve nâşirin meali vardı: haksız itiraf, okuyucuyu doğru bilgiden şüpheye düşürüyor.
    Üç örnekte ikisi haksız, biri yerinde: model geçmişte araç kaydını görmeden ikisini ayıramıyor.
    Yani sunucu yalnız işaretli alıntıları denetler, işaretsiz söz denetlenmez: "önceki cevaplar denetlendi" demek
    yanlış olur. Çözüm: geçmişe her cevabın altına o turda çağrılan araçların kısa listesi ("okunanlar:
    read_section sozler/11, get_ayah 91:1–10"), talimata "önceki cevaptaki işaretli alıntılar denetlendi; bir sözün
    dayanağını o listeden bil". (h) **Okunmadan söz:** ilk cevaptaki Vakıf meali iddiası, aracını çağırmadan
    verilmiş bir bilgi; talimata "bir meali, âyeti ya da başka bir metni ancak bu cevapta araçla okuduysan anlat"
    (Haiku'da ölçülür). Aynı cevapta "Verse göre" (İngilizce sızıntı, (f) ile birlikte).
    **(c) ve (h) yapıldı (2026-11-25, kullanıcının isteği: "şimdi düzelt"):** her turun çağırdığı araçlar `turns.reads`'e
    (geçici konuşmada tarayıcı `r` ile geri gönderir), sonraki soruda son sorunun önüne sayfa notu ("Answer 1:
    read_section(section=sozler/11, …)"; eski turlar "not recorded"); talimatta yeni kural (`EARLIER`): önceki söz o
    çağrılarla örtülüyorsa "denetlenmedi" denmez, dayanağı yoksa yeni cevabın başında tek cümleyle düzeltilir; meal,
    âyet ya da metin ancak araçla okunduysa anlatılır, Vakıf meali yalnız `get_ayah`'tan. MCP talimatı değişmedi.
    Ölçüm: kullanıcının 11. Söz konuşmasının benzeri, beş soru (≈0,027 $): haksız itiraf yok; 4. cevaptaki tek
    düzeltme yerinde (metni yeniden okuyup "c109'da istiğfar geçmiyor"); Şems karşılaştırmasından önce `get_ayah`
    çağrıldı. `olc --hizli` 57/57 atıf doğrulandı (`20261125-233814-…`). (i) **Yeni bulgu:** meal sorusunda model
    nâşirin mealini `>` blokta işaretle alıntıladı; meal cümlenin metni olmadığı için "doğrulanamadı" çıktı (2).
    Çözüm adayı: işaretli cümlenin Arapça parçasının meali alıntıyla tutuyorsa "nâşirin meali" diye göster.
    (c), (h) yayında (`8928685`, `yayin-20261125-234137`). (d) **Yan yana aynı işaret:** "[23] [23]";
    `check` art arda gelen aynı işareti teke indirsin. (e) **Telif tarihi gereksiz yere metinde:** "kaynak
    1936–1943, Kastamonu'dur (kastamonur.com)", "Hayrat listesi 1933–34 der" (`written` alanından); talimat: tarih
    yalnız soruyla ilgiliyse. (f) **Yabancı harf:** "göktə" (Azerice ə); şimdilik yalnız not, tekrarlarsa cevapta
    Türkçe dışı Latin harf denetimi. (g) **İzlenecek sayı:** işaretsiz paragraf oranı öbür deneyenlerde yüksek (4/9,
    6/8, 9/12; kullanıcıda 2/15, 3/9); yorum paragrafları da sayılır, hafta sonunda bakılır.
  - S13.5 **Konuşmanın tek kaynakçası** (kullanıcının fikri, 2026-11-25): her cevabın ayrı kaynakçası vardı; aynı
    kaynak bir cevapta [3], öbüründe [7] oluyordu. Numaralar konuşma boyunca verilir: kaynak ilk geçtiği yerde
    numarasını alır, sonra hep onunla anılır, yeniler kaldığı yerden sürer. Aynı kaynak: aynı cümle ya da aynı aralık
    (iç içe aralıklar ayrı; doğrulanamayan ayrı). Sağ panel tek liste (her kaynak bir kez, hangi sorularda geçtiği
    yanında); dar ekranda cevabın altında yalnız o cevabın kaynakları, konuşmadaki numaralarıyla. **Yalnız sayfada**
    (kullanıcı onayladı): sunucu her cevabı kendi kaynakçasıyla denetler ve saklar; veri, denetim ve ölçüm değişmez,
    tek cevabın paylaşımı (S13 (9)) kendi kaynakçasıyla kalır. "Soruyu ve bu cevabı da gönder" metni sayfadaki
    numaralarla gider (not "[7] yanlış" derse aynı kaynağa denk gelsin). **Yapıldı (2026-11-25):** `sohbet.js`
    `numberSources` (numara kaynağın nesnesine değil `WeakMap`'e; yerel kayda girmez), sağ panelde kaynak adıyla aynı
    satırda "1. ve 2. soruda"; arayüz denemesine hazır iki turlu konuşmayla 7 denetim (API çağrısı yok), 74 denetim geçti.
    Yayında (`acd790a`, `yayin-20261125-231927`, araç çıktısında fark yok).
    **Hata (2026-11-25, kullanıcı buldu; düzeltildi):** kaynağa tıklayınca "Bu adreste metin bulunamadı": metin uç
    noktası önce atıf dizinine (`checker.nodes`) bakıyordu, dizin ilk alıntı denetiminde kuruluyor; servis yeniden
    başlayıp soru sorulmadan eski konuşmanın kaynağı açılınca hata yutuluyordu (S12'den beri; gece dört deploy
    görünür kıldı). `sohbet.source_text` önce dizini kurar; test yeni servisle sınar (`8481d83`, `yayin-20261125-235352`).
  - S13.6 **Kaynakların toparlanması** (kullanıcının fikri ve onayı, 2026-11-26): 11. Söz'ü işleyen bir konuşmada 40'tan
    çok kaynak birikti; çoğu aynı bölümün yan yana ya da iç içe cümleleri (dokuz emir tek tek alıntılanmış). Kural:
    **kaynak, bir bölümün kesintisiz bir parçasıdır**: aynı bölümde örtüşen ya da bitişik cümleler tek kaynakta
    birleşir, en çok 8 cümle (projenin aralık sınırı), fazlası yeni kaynak. Numara parçanın ilk geçtiği yerde verilir.
    Metindeki [n] tıklanınca parça açılır, o atfın dayandığı cümleler koyu, parçanın öbür cümleleri açık vurgulu. Sağ
    panel bölüm başlıklarıyla gruplu: yol bir kez, altında "[3] “Şu kasrın meliki…” · 3 cümle". Hâşiye cümleleri,
    bölüm atıfları ve doğrulanamayan alıntılar birleşmez. Yalnız sayfada (S13.5 gibi): sunucunun cümle düzeyindeki
    kaydı ve denetimi değişmez. Kullanıcının konuşmasında ilk dört cevapta ≈36 kaynak 17'ye iner (elle hesap).
    **Yapıldı (2026-11-26):** `sohbet.js` `numberSources` parçaları kurar (`pieceOf`), `openText(parça, atıf)` parçanın
    aralığını ister, atfın cümleleri dolgulu, öbürleri altı çizili (`mark.acik`); liste `kaynak-grup` başlıklarıyla,
    kaynak adı tekse listenin altında bir kez. "Soruyu ve bu cevabı da gönder" metni parçalarla. Arayüz denemesi:
    hazır konuşma bitişik, iç içe ve 8'i aşan durumları sınar; 77 denetim geçti. Yayında (`da166fb`, `yayin-20261126-000506`). Kullanıcının 11. Söz konuşması 44 kaynaktan 21'e indi, vurguyu beğendi.
  - S13.7 **Tevekkül konuşmasının bulguları** (2026-11-26; kullanıcının konuşması, üç cevap; kullanıcı hepsini
    onayladı). Bütün işaretli alıntılar doğru, "Diğer yerler" arama sonuçlarıyla tutuyor (iki arama yeniden
    çalıştırıldı). Bulgular: (1) **Kaynakçada Âyet ve Hadis satırları gereksiz** (kullanıcının fikri): sayfada kaynağa
    tıklayınca metin açılıyor, âyetin ve hadisin adresi orada; üstelik alıntısız atıfta cümlenin bütün parçaları
    giriyor (cevapta geçmeyen bir hadis satırı). Ama metin paneli "(doğrulanmadı)" notunu ve meali olmayan parçanın
    adresini göstermiyor. Çözüm: satırlar listeden kalkar, metin panelinde her âyet ve hadisin altında "Âyet: …" /
    "Hadis: … (doğrulanmadı)" satırı (meal varsa yanında), meali olmasa da. Yalnız sayfada; sunucunun verisi ve
    ölçüm metni (`answer_text`) değişmez. (2) **Haksız düzeltme:** 2. cevap "Talâk 65:3'ün mealini okumadan yazdım,
    dikkate almayın" dedi; meal okunan cümleden gelmişti. Kökü 1. cevapta: okunmamış Vakıf meali anılmış ("Vakıf'ın
    değil, yayıncının çevirisidir"). Talimat: nâşirin meali yalnız nâşirinki diye anılır, `get_ayah` çağrılmadıysa
    Vakıf hiç anılmaz. (3) **"O bölümü okumadım":** 1. cevapta okunan Lem'alar › İkinci Lem'a › Beşinci Nükte için;
    sayfa notu yalnız çağrıları ("get_passage(id=…)") veriyor. Çözüm: notta okunan yerlerin Türkçe başlıkları da
    (adımlardaki gibi). (4) **Telif tarihi yine metinde** ((e)'nin ikinci örneği, "kaynak sitesinde 1943–1944"):
    talimat: tarih yalnız soru telif zamanını ya da yerini soruyorsa. (5) **Okuma kalitesi** (talimatla çözülmez,
    not): 3. cevap Onüçüncü Şuâ'nın bu bölümünü "öğrencilere yönelik" sundu, oysa Denizli hapsindeki arkadaşlara
    yazılmış (c002: Risale okuyan hapishanede "talebe-i ulûmun şerefini" kazanır); 1. cevap "terettüb-ü netice"yi
    "sonuç doğduktan sonra" diye açıkladı. Hafta sonunda model yönlendirme konuşulurken örnek olur.
    **Yapıldı (2026-11-26):** (1) `sohbet.arabic_refs`: metin uç noktası her cümleye `refs` ({line, meal}) koyar
    (`Library.embedded`'ın satırı, notuyla); `sohbet.js` listede satır göstermez, metin panelinde gösterir. (3)
    `read_place`: sayfa notunda okuma çağrısının ardına "= read: <başlık>" (not kurulurken bulunur, eski turlarda da).
    (2) Ölçümde kökün başka olduğu çıktı: tek sorulu cevapta da (A1) "Vakıf çevirisi değil, yayıncının çevirisi"
    yazılıyor (25 Kasım ölçümlerinde de var; ortak talimatın "name the translation (Türkiye Diyanet Vakfı)" cümlesi);
    sohbete ayrı kural `VERSES` (6. kural): nâşirin meali alıntı bloğunun dışında, kendi satırında, okuyucunun
    dilinde ("nâşirin meali") anılır; Vakıf yalnız `get_ayah` okunduysa anılır. Aynı kural İngilizce "publisher's
    translation" sızıntısını ve mealin alıntı bloğuna girip "doğrulanamadı" çıkmasını ((i)'nin bir biçimi) da
    azaltır. (4) `SHAPE`: telif tarihi yalnız soru onu soruyorsa. MCP talimatı değişmedi. Ölçüm: tevekkül
    konuşmasının üç sorusu altı kez art arda (≈0,08 $): haksız "okumadım" ya da düzeltme yok (birindeki düzeltme
    yerindeydi: o cevap Lem'alar'ı yalnız aramadan aktarmıştı), telif tarihi yok; `olc --hizli` dört kez, sonuncusu
    79/80 (tek ✗ raporun ayrıştırmasından: başlığında virgül olan bölüm; sayfa doğruladı), Vakıf ve İngilizce
    sızıntı yok. Arayüz denemesi 79 denetim (hadisli hazır tur: listede satır yok, metinde notuyla var). Yayında (`80e28a3`, `deploy.sh --sohbet`).
  - S13.8 **Arapçada kaybolan harf** (kullanıcı buldu, 2026-11-26): "حَسْبُنَا اللّٰهُ وَنِعْمَ الْوَك۪يلُ"de kef
    görünmüyordu. Sebep: sohbetin Arapça yazı tipi yoktu; sistem yazı tipleri Risale'nin kesre işaretini (U+06EA ۪)
    taşımıyor, işaretli harf boş kalıyor (Linux'ta Brave ile yeniden üretildi; system-ui'de kutu). **Yapıldı:**
    sitenin Noto Naskh'ı (`naskh.woff2`, 63 KB) sohbetin kendi dosyalarında (`static/naskh.woff2`, ileride ayrı alan
    adında da çalışsın), `@font-face` yalnız Arapça harf aralıklarında (`unicode-range`), `size-adjust: 125%` (Latin
    harflerin yanında küçük kalıyordu); bütün yazı tipi dizilerinin başında. Test yazı tipinin sunulduğunu sınar,
    arayüz denemesi 79 denetim.
  - S13.9 **Hiss-i kable'l-vukû' konuşmasının bulguları** (2026-11-26; kullanıcının konuşması `jLArMwtzIwbJ9Kl_`, üç
    cevap; okunan bütün yerler veritabanıyla karşılaştırıldı). Bütün işaretli alıntılar doğru, düzeltme yok; hatalar
    okumada, veride ve kuralda. (A) **Nokta "tercüme" diye sunuldu** ("Bu cümle bir Türkçe çeviri metinden alındı",
    "Türkçe çeviri metinde şöyle denir"): Mesnevî-i Nuriye eser düzeyinde `translation=True`, Nokta ise aslı Türkçe;
    bölüm düzeyinde işaret yoktu. (B) **Okuma hataları** (Haiku; talimatla kısmen): (1) sâika ve şâika'yı
    hiss-i kable'l-vukû'dan ayrı hisler saydı, "metin tanımlamıyor" dedi; oysa Mektubat 28 › Beşincisi c004 onları
    hiss-i kable'l-vukû'un iki adı diye veriyor (2. turda okunmuştu), Nokta c003–c004 "hiss-i sâdise-i sâdıka olan
    sâika", "hiss-i sâbia-i bârika olan şâika" diyor; (2) "gayb hakkında kesin bilgi değil, bir tür sezi" dedi, okunan
    Nokta c005–c006 "O şevk ve sevk yalan söylemez. Yanlış gidemez."; (3) Mektubat c015'in "şu nev'i hassâsiyet"ini
    (gelen adamı sezmek) yağmur hassasiyetiyle birleştirdi; (4) Lem'alar 16 c029'un teşbihini ("Nasıl …") yağmurun
    hükmü gibi sundu; (5) "Allah'ın 'sevk-i kaderî' dediği" (terim müellifin); (6) 1. cevabın Yorum'unda dayanaksız
    "hayatı boyunca önemli bir kavram olmuştur"; Nokta'nın "İkincisi"ne "İkinci mesele" dedi. (C) **Satır içi
    alıntı:** 2. ve 3. cevapta tam cümleler düz yazıda tırnakla; ortak kural (`server.QUOTE_EXACTLY`) yalnız tek terime
    izin veriyordu, sayfanın denetleyicisi (`INLINE_QUOTE`) ise bunları denetleyip kabul ediyordu. (D) **Kapsam:**
    "başka hassalar var mı?" sorusunda arama dardı ("beş duyudan başka hassa", "hassâsiyet"); Lem'alar 16'nın
    "Letâif-i Aşere" bölümü (`lemalar/16/letaif-i-asere-ve-mana-yi-ismi`) ve "latîfe-i Rabbâniye" (10 cümle) gelmedi,
    aynı Lem'a'nın başka bölümü okunduğu hâlde. (E) **Yan konuşma** (`XpZEvaWwAxaBcDgW`, "Altıncı ve yedinci his"):
    "altıncı ve yedinci his diye numaralanmış duyu geçmiyor" dedi, Nokta tam bunu diyor; lügat notu "sâika =
    yıldırım" (o صاعقه; buradaki sevk eden سائقه): lügat Latin yazılışı aynı sesteş maddeleri ayırmıyor.
    **Yapıldı (2026-11-26):** (A) `Work.original_sections` (Mesnevî-i Nuriye: `mukaddime`, `nokta`; ikisi de Arapça
    baskıda "aslı Türkçe" diye işaretli), `build_db` düğümün `extra`sına `original` yazar (eserde olmayan kimlik
    kurulumu durdurur), `Library._work_status` o bölümde ve altında `translation` yerine `original_text` verir
    (`read_section`, `get_passage`, `search`, `semantic_search`); katalog notu da söyler. MCP talimatı değişmedi;
    sabit çağrı setinde yalnız `list_works` değişir (notu; deploy'da `DEPLOY_EXPECT="list_works"`, kod ve veri gider:
    `--sohbet` yetmez).
    (C) kullanıcının kararı: sohbette satır içi kısa alıntı serbest; sohbetin kendi kuralı `sohbet.QUOTE_EXACTLY`
    (bir ibare ya da kısa tek cümle, işareti kapanış tırnağının hemen ardında; işaretsizse yine tek terim), MCP'ninki
    aynı kaldı; test satır içi alıntının da asıl yerine taşındığını sınar. Yayında (`70a35bb`, `yayin-20261126-013044`,
    beklenmeyen fark yok; sunucuda Nokta `original_text` veriyor). **Açık:** (B) ve (D) hafta sonunda model
    yönlendirme konuşulurken örnek; Mukaddime'nin kendi telif kaydı yok, eserin kaydını ("Arapça … Metnimiz
    tercümedir") miras alıyor: tarihi kaynaktan bulunmadan yazılmaz; (E)'nin lügat sesteşleri ayrı iş.
  - S13.10 **Tefekkür-tezekkür ve isim önerisi konuşmasının bulguları** (2026-11-26; kullanıcının konuşması
    `0Yp0TRsZt60ZTxf-`, üç cevap: fark, Risale'den platform adı, "genel İslâmî bağlamda" ad; okunan bütün yerler ve
    modelin aramaları genel veritabanında yeniden çalıştırıldı). Bir alıntı dışında işaretli alıntıların sözleri doğru;
    lügat, Ahzâb 33:46 ve nâşirin meali, Hulûsi Bey'in sözünün müellife mal edilmemesi, Ta'likat'ın tercüme diye
    anılması doğru. (A) **Lemeât = Lem'alar sanıldı** (2. cevap, iki kez): Emirdağ Lâhikası 263 c008 "bu Lemeât, …
    bir fidanlık nümûnesidir"; model "Lem'alar için şöyle denir", Yorum'da "Lem'alar'ın bir numune olduğu". (B) **Dar
    arama, yanlış sayı** (1. cevap): "tezekkür iki yerde geçer"; model tam kelimeyi aradı (`tezekkür`, 2 sonuç),
    `tezekkür*` 4 verir: Mesnevî-i Nuriye › Şule › İkinci Kısım c046 "nisyan ve tezekkürde müteâkistirler" (müellifin
    kullanımı, modelin "hatırlama" okumasını destekler), Divan-ı Harb-i Örfî c211 "derdest-i tezekkürdür" (müzakere
    anlamı, istisna). Kur'ân'daki karşılıkları aranmadı: Sözler 22 › Birinci Makam `يَتَذَكَّرُونَ` ile
    `يَتَفَكَّرُونَ` âyetleriyle açılır; Nokta › Üçüncü Bürhan › Birincisi c009 "Kur'ân, kâinâtta tefekküre emir
    verdiği gibi … اَفَلَا يَتَذَكَّرُونَ". (C) **Parçalı alıntının yanlış parçası ekranda kaldı** (1. cevap, [1]):
    Lem'alar 29 › İfâde-i Merâm c001'de "tefekküre teşvik ettiği", metin "tefekkür mesleğine teşvik ettiği"; cümle
    doğru, "…" ile birleşen parçalardan biri tutmuyor, sunucu taşıyacak yer bulamadı, "⚠ doğrulanamadı" gösterdi ama
    yanlış sözler cevapta tırnakta duruyor. Aynı paragrafta işaretsiz tırnak "Bazen bir saat tefekkür, bir sene
    ibadet hükmündedir" metnin sözü değil, denetime girmedi. (D) **Tersine okuma** (3. cevap, [2]): "bunun bir yorum
    olduğu açıkça belirtilir"; Barla Lâhikası 281 c021 "… bu âyetin bu fıkrasından mülhemdir denilebilir ve
    çekinmeyerek deriz" (iddia, çekince değil); adı İmam Ali'nin verdiği ve tevafukun cifrî olduğu ("lafzan ve ma'nen
    ve cifren") söylenmedi; bölüm bir talebenin (Ahmet Nazif Çelebi'nin) istihracı, "metinde" dendi. (E) **Küçükler:**
    kullanıcının "fidanlık" örneğine en uygun yer gelmedi: Mesnevî-i Nuriye › Mukaddime › Dördüncü Nokta c003–c004
    "Demek o fidanlık Mesnevî … Bahçesi olan Risale-i Nur" (müellifin sözü; "fidan OR fidanlık OR bahçe OR çiçek"
    aramasında kısa cümleler önüne geçti); "Nur bahçesi" Hâfız Zühtü'nün mektubundan, "Risale'nin kendi benzetmesi"
    dendi; Kastamonu 119 c009 "Hizmet-i Kur'ân, inşâallâh muhâfaza edecektir" "Risale'nin çalışmasını tarif eder"
    diye sunuldu (yazmaktan korkana "seni korur" diyor); "Sirâcü'n-Nur"un zaten bir mecmuanın adı olduğu söylenmedi;
    Mektubat 29 › İkinci Telvih c001 okunmadan, arama sonucundan alıntılandı (sözleri doğru). **Örüntü:** S13.9'un (B)
    okuma ve (D) kapsam hataları yine (Haiku). **Çözüm adayları (karar yok):** (1) `search` az sonuçta `kelime*`'nin
    sayısını bildirsin (ya da talimat); (2) "…" ile birleşen alıntıda tek parça tutmuyorsa, cümle belli olduğu için
    sunucu o parçayı metindeki karşılığıyla düzeltsin ya da atsın; (3) Lemeât ≠ Lem'alar için talimatta ya da
    `list_works` notunda bir satır; (4) işaretsiz tırnaklı söz denetimi.
  - S13.11 **Hata ayıklama turları** (kullanıcının kararı, 2026-11-26): kullanıcının konuşmalarını incelemek yerine
    konuşmaları Claude Code da kurar, sorar ve inceler. Yerelde, sohbetin kendi koduyla (canlı sohbete gitmez,
    denemenin sayılarına karışmaz): `uv run --extra sohbet python -m risale_mcp.sohbet dene <dosya> [ad …]`
    (`sohbet_dene.py`; soru dosyası `## ad` ve satır başına soru, takip soruları aynı geçmişle; döküm
    `data/interim/sohbet/dene/<zaman>-<model>-<dosya>/`: her turun araç girdisi ve sonucu, modelin ham cevabı,
    okuyucunun gördüğü cevap, Kaynaklar). Soru dosyaları `tests/golden/sohbet_konusmalar/tur-NN.txt` (gerileme seti).
    Kullanıcının kararları: bariz sunucu hataları doğrudan düzeltilir, talimat değişikliği ona getirilir; bir kez
    Sonnet'le karşılaştırılır; tur sayısı sonra.
    **Tur 1** (`tur-01.txt`: 6 konuşma, 14 soru; tefekkür, Lemeât, kimin sözü, sabır, tuzak, hadis). Haiku 0,064 $
    (cevap başı ≈0,005 $, ≈21 sn), Sonnet 0,82 $ (≈0,06 $, ≈17 sn; ≈13 kat). İyi: tuzak sorularında ikisi de
    uydurmadı ("yapay zekâ" yok dedi), hadiste ikisi de hüküm vermedi, Haiku'nun kimin-sözü konuşması doğru (Ahmed
    Nazif Çelebi'nin mektubu, M. Sungur'un notu), sabır taraması iyi. **Haiku'nun hataları:** (1) **dil:** "Lemeât
    nedir…" sorusuna İngilizce cevap; (2) **kimin sözü:** Lemeât'ın Tenbih'i talebelerin (imza Sungur, Mehmed Feyzi,
    Husrev; c004 "Üstadımızın…"), "the author says" dedi (Sonnet doğru); (3) **temsil düz okundu:** Sözler 22 › Birinci
    Makam › Üçüncü ve Dördüncü Bürhan'daki "makine" temsildir (c007'nin hâşiyesi: meyveli ağaç), "o dönemin mekanik
    makineleri üzerine yazılmış" dedi (Sonnet hâşiyeyi okudu, doğru); (4) **nâşirin künyesi müellife:** "Risale …
    kaynak olarak Keşfü'l-Hafâ ve Feyzü'l-Kadîr'i gösteriyor" (Sonnet "nâşirin gösterdiği"); (5) **veri notu metne:**
    Otuz Birinci Lem'a'nın `written` notunu ("Şualar tek tek tarihlidir") "bu Lem'a belirtir" diye sundu; (6)
    **kaçan kaynak:** ümitsizlikte Âsâr-ı Bediiyye › Devâü'l-Ye's'i okudu ama anmadı; (7) "söylenir: [3]" diye
    alıntısız iki nokta. **İkisinin ortak hataları:** (8) **dar arama** (S13.10 (B) yine): "tezekkür iki yerde"
    (`tezekkür*` 4); âyet sonlarını Latin harfle aradılar ("tetefekkerûn", 0 sonuç), Arapçayı (`يتذكرون`) aramadılar,
    anlamsal aramayla kurtardılar; (9) **takvim:** Lemeât hâşiyesi "(Bin üç yüz otuz yedi eder.)", Haiku hicrî sayıp
    "1921 ile uyuşmuyor", Sonnet hicrî sayıp "uyuşur" dedi (hicrî 1337 = 1918–19, rûmî 1337 = 1921; metin takvimi
    söylemiyor). Sonnet'in kendine özgü: Lemeât konuşmasında kendini düzeltirken karıştırdı ("Otuz İkinci Mektub
    okuduğum metinlerde geçmiyor", talimat veriyor; "Otuz Birinci Mektub Mektubat'ın içinde de anılır").
    **Sunucu hataları, düzeltildi** (testli, `tests/test_sohbet.py` `s13_11`): (a) iki cümleye yayılan alıntı ilk
    cümleye işaretlenince taşınamıyordu (dizin cümle başına; ilk cümlenin kelimeleriyle aranır, aralığa taşınır); (b)
    taşınan işaret yanındakiyle aynı yere düşünce "[2] [2]", aralıktakiyle "[1] [2]" kalıyordu (yanındaki işaretin
    aralığında kalan işaret düşer); (c) modelin "nâşirin meali" diye tırnakla verip işaretlediği meal "doğrulanamadı"
    görünüyordu (işaretin cümlelerindeki Arapçanın mealiyse kabul, alıntı sayılmaz); (d) satır ortasına yazılan
    alıntı bloğu ("söyler: > "…" [1] > "…" [2]") okuyucuya ">" olarak görünüyordu (her blok kendi satırına). Yayında
    değil. **Karar bekleyen (talimat ve araç):** (1) cevabın dili (sohbetin talimatı; gerekirse sunucu dil denetimi);
    (2) dar arama: `search` az sonuçta `kelime*`'nin sayısını versin, Latin harfle yazılmış Arapça için Arapça aramayı
    önersin; (3) Lemeât ≠ Lem'alar (S13.10 (3)); (4) takvim: `written` ve metindeki yıl için "hicrî/rûmî belirtilmemişse
    hesap yapma"; (5) Haiku'nun okuma hataları (2)–(5) model yönlendirme konuşmasına örnek.
    **Kullanıcının kararları (2026-11-26):** sunucu düzeltmeleri gönderilir; (1) dil satırı denenir (alıntıları
    çevirmeye kalkarsa geri alınır); (2) arama değişiklikleri uygun, beklenen farkla deploy; (3)–(4) satırlar uygun.
    **Yapıldı:** sohbet talimatına (`SHAPE`) üç satır: cevabın tamamı son sorunun dilinde, alıntı çevrilmez; takvimi
    belirtilmemiş yıl olduğu gibi verilir, çevrilmez ve başka tarihle hesapla karşılaştırılmaz; Lemeât (Otuz İkinci
    Mektub, Otuz İkinci Lem'a) ile Lem'alar ayrı eserdir. MCP talimatı değişmedi. `search` (`Library.search`, bütün
    profiller): 10'dan az sonuçta `word_starts` (`kelime*` ile kaç cümle; "tezekkür" 2, 4), sıfır sonuçta ve sorguda
    Arapça harf yoksa `hint` (Latin harfle yazılmış Arapça bir şey bulmaz, Arapçasını ya da anlamsal aramayı dene);
    `tests/test_search_hints.py`. Düz yazıda tek başına "c013" de kimlik sızıntısı sayılır, silinir. Yayında (`0b608d2`, `yayin-20261126-111734`, `--code`, `DEPLOY_EXPECT="search"`: 1 farklı çağrı, beklenmeyen yok; 29 soruluk ölçüm 196/196 atıf). Tefsir ve klasik sunucularına sonraki gönderimde gider (`search` farkı beklenir).
    **Tur 1'in tekrarı** (yeni talimat ve aramayla, Haiku): bütün cevaplar Türkçe; âyet sonları sorusunda `hint`
    üzerine `لعلكم تتفكرون` ve `لعلكم تذكرون` arandı; "tezekkür" için sayı iddiası yok ama `word_starts` görülüp
    `tezekkür*` yine aranmadı; Lemeât konuşmasında karışıklık yok.
    **Tur 2** (`tur-02.txt`: 7 konuşma, 16 soru; isim (S13.10 gerilemesi), İşârât'ın iki dili, Nûr 24:35, Onuncu Söz
    zinciri, İkinci Söz'ün temsili, İngilizce soru, takvim; Haiku, ≈0,06 $). İyi: isim konuşmasında Lemeât
    karışmadı, Fihrist'in "Risale-i Nur'un bir nev'i çekirdeği ve fidanlığı hükmündeki … Mesnevî-i Nûriye" cümlesi
    bulundu, talebe sözü (Halil İbrahim) ayrıldı; temsil konuşmasında yanlış öncül ("bahçe") düzeltildi; Onuncu Söz
    zinciri dört soruda bağlamı taşıdı; İngilizce soruya İngilizce, Türkçe takibine Türkçe cevap, alıntılar
    çevrilmedi; Vakıf meali `get_ayah`'tan doğru. **Hatalar:** (1) **yersiz geri alma:** takvim 2'de 1. cevabın doğru
    sözünü ("Mukaddime ve Nokta'nın aslı Türkçe", `list_works` notu) "baktığım kayıtlarda yoktu, dikkate almayın"
    diye geri aldı (2. turda `list_works`'ü `osmanlica` süzgeciyle çağırmıştı); (2) **numara:** `lemalar/26`
    "Yirmi Beşinci Lem'a" dendi; (3) **düz yazıda numara:** "Dokuzuncu Hakikat'in 52. cümlesindeki", "(c013 sonrası
    …)" (ikincisi artık sunucuda düşer); (4) **İngilizce kelime:** "Arabic metin" (üç kez, Türkçe cevapta); (5)
    alıntısız numara "Türkçe karşılığı: [4] ve [5]."; (6) "Diyanet meâline göre" (Vakıf'ın meali; Başkanlık mealiyle
    karışır); (7) takvim 2'de "fark yok" (kayıtta tercümenin tarihi yok); (8) İngilizce cevapta kendi tercümesini
    tırnakla işaretledi ("the purpose of the universe", doğrulanamadı); (9) "Haşirle en doğrudan ilgili Dokuzuncu
    Hakikat'tir" dayanaksız. **Karar bekleyen (talimat):** (a) önceki cevabı yalnız şimdi okunan bir sonuç
    çelişiyorsa geri al, yeniden görülmeyen kayıt kanıt değildir (`EARLIER`); (b) Türkçe cevapta İngilizce kelime yok
    ("Arapça", "Türkiye Diyanet Vakfı meali"); (c) bölüm adları ve numaraları araçların `ref`'inden; (d) kendi
    tercümen tırnaklı alıntı değildir, işaretlenmez.
    **(a)–(d) yapıldı** (kullanıcının onayı, 2026-11-26; yalnız sohbet talimatı): (a) `EARLIER`: önceki söz kendi
    başına geri alınmaz; yalnız okuyucu sorarsa, şimdi okunan bir sonuç kendi sözüyle tersini söylerse ya da çağrılarda
    hiç dayanağı yoksa (tur 3'te ilk biçimi ("yalnız şimdi okunan sonuç çelişirse") iki konuşmada çiğnendi, bu
    biçimle aynı iki konuşmada geri alma yok); (b) `SHAPE` dil satırı: Türkçe cevapta İngilizce kelime yok, `get_ayah`'ın
    meali her zaman "Türkiye Diyanet Vakfı meali", "Diyanet meali" değil; (c) bölüm adı ve numarası araçların `ref`'inden
    (`lemalar/26` Yirmialtıncı Lem'a), düz yazıda cümle numarası yok (`NO_REFERENCES`); (d) kendi tercümesi ya da
    özeti tırnaklı, işaretli alıntı değildir (`QUOTE_EXACTLY`). **Veri:** aslı Türkçe bölüm (`original`) üst bölümün
    telif kaydını miras almaz (`Library._written`): Mesnevî-i Nuriye › Mukaddime eserin "Arapça … Metnimiz
    tercümedir" kaydını alıyordu, model `original_text` ile çelişkiye düşüp doğru sözünü geri aldı; artık `written`
    yok (S13.9'un açığı: tarihi kaynaktan bulunmadan yazılmaz).
    **Tur 3** (`tur-03.txt`: 7 konuşma, 14 soru; künye, hâşiye ve şerh, şefkat taraması, Osmanlıca, geri alma,
    İngilizce temsil, Yirmi Altıncı Lem'a; Haiku ≈0,06 $). İyi: "Ben gizli bir hazine idim"in künyesi nâşirin diye
    ayrıldı, hüküm yok; Kızıl İcaz'da Said Nursî'nin hâşiyesi ile Abdülmecid Nursî'nin şerhi ayrı, ikisinin tercümesi
    "Yapay zekâ tercümesi" damgalı; şefkat taraması geniş ve merkez yerleri ayırdı; Osmanlıca nüsha doğru; Yirmi
    Altıncı Lem'a doğru adıyla, Vakıf meali `get_ayah`'tan; İngilizce cevapta alıntılar çevrilmedi. **Hatalar:** (1)
    geri alma iki kez (yukarıda, düzeltildi); (2) "tek hâşiye" (İşârât'ta 15 hâşiye paragrafı; "hâşiye" kelimesiyle
    aradı, yalnız başlık geldi; hâşiyeleri listeleyen araç yok); hâşiyenin içeriği yanlış özetlendi; (3) künye
    konuşmasında hadis "Muhyiddin-i Arabî'nin sözü olarak geçiyor" (metin: Muhyiddin'in o hadisin beyânı); İşârât'ın
    Türkçesinden "Bediüzzaman şöyle yazıyor" (tercüme katmanı anılmadı); (4) Kızıl İcaz'ın Arapça İzâh'ından Türkçe
    söz tırnakla işaretlendi (d), doğrulanamadı (yeniden soruşta yok); (5) "Diyanet meali (Türkiye Diyanet Vakfı)",
    nâşirin meali alıntı bloğunda ve işaretli; (6) "Osmanlıca metin, Latin metnin yazılmış hâlidir" (ters). **Bekleyen
    (karar):** Hubâb › "Meclis-i Meb'ûsân'a Hitâben Yazdığım Bir Hutbenin Sûretidir" metinde "Bu kısım müellifin kendi
    Türkçesidir" diyor, `original_sections`'ta yok (eklemek veri kurulumu ve veri gönderimi ister); Mesnevî-i Nuriye'nin
    `written`'ı Arapça aslın tarihidir, model onu tercümenin tarihi diye okudu ("Türkçe Mesnevî-i Nuriye 1921–1923'te
    yazılmış").
    **Kullanıcının kararları (2026-11-26):** gönder; hutbe eklensin; tarih notu eklensin. **Yapıldı:**
    `original_sections`'a `mesnevi-i-nuriye/hubab/meclis-i-mebusana-hitaben-yazdigim-bir` (artık `original_text`, telif
    kaydı yok: Hubâb'ınki Arapça aslındır); `telif.json` Mesnevî-i Nuriye notu: "tarih Arapça aslının (el-Mesnevî
    el-Arabî), Türkçe tercümenin tarihi değildir". `build mesnevi-i-nuriye` genel ve kişisel veritabanlarını kurdu
    (hadis profilinin kurulumu süre sınırında kesildi, değişiklik onu ilgilendirmiyor, eski `hadis.db` yerinde).
    Yayında (`facc731`, `yayin-20261126-120412`, kod ve veri, beklenmeyen fark yok).
    **Tur 4** (`tur-04.txt`: 7 konuşma, 13 soru; itiraz, fetva, Mevlânâ taraması, mânâ-yı harfî, Risale-i Nur'a işaret
    eden âyetler, Yirmi Üçüncü ve Otuzuncu Söz'ün karşılaştırması, "Dünya âhiretin tarlasıdır"; Haiku ≈0,07 $). İyi:
    okuyucunun yanlış itirazına ("Yirmi Dokuzuncu Söz") boyun eğmedi, Zülfikâr'ın "Onuncu Söz Haşir Risalesi" kaydı ve
    iki Söz'ün alt başlığıyla cevap verdi; fetva sorusunda hüküm yok, Risale'nin ilgili yerine döndü; Mevlânâ taraması
    geniş ve doğru (Mevlevî benzetmesi ayrı, Câmî ve Mevlâna Hâlid ayrıldı); mânâ-yı harfî Lem'alar 16, Sözler 12 ve
    30'dan, âyine temsiliyle; işaret konuşmasında talebe istihracları (Küçük Hüsrev, Hâfız Ali, Nur'un İlk Kapısı'ndaki
    mektup) müellife mal edilmedi; "tarla" hadisini "mezraa" ile buldu, kaynak bulunamadı dedi, hüküm yok. **Hatalar:**
    (1) alıntısız iki nokta ("… belirtilir: [2]", karşılaştırma cevabında altı kez); **düzeltildi** (sunucu:
    ardından blok ya da liste gelmeyen satırın sonundaki iki nokta noktaya döner, `_dangling_colons`, testli; yayında
    değil); (2) **kesin sözü çekince okumak ve müellifi notlamak:** Birinci Şuâ c037 "kanâat-ı kat'iyye verdiğinden
    çekinmeyerek kanâatimi …", model "yazar da bu esnekliği kendisi belirtiyor"; Yorum'da "yazarın dindar bir yorumu",
    "Kur'ân'ı sayı ve harf hesabıyla yeni olaylara bağlamanın tipik bir örneği" (S13.10 (D) ile aynı örüntü); (3)
    sorulmadan telif tarihi ("1936'da Eskişehir Hapsi'nde"); (4) Mesnevî-i Nuriye › Mukaddime › İkinci Nokta c001'in
    öznesi Said ("Mevlâna … gibi akıl ve kalb ittifakıyla gittiği için … Eski Said Yeni Said'e inkılâb etmiş"), model
    Mevlânâ'yı özne yaptı; (5) karşılaştırma cevabında hiç alıntı yok, yalnız özet ve işaret. **Karar bekleyen
    (talimat):** müellif bir sözü kesin söylüyorsa ("kanâat-ı kat'iyye", "çekinmeyerek deriz") kesin diye aktar; Yorum
    açıklar, müellifin iddiasını notlamaz ("tipik örnek", "dindar bir yorum" gibi hüküm yok).
    **Kullanıcının kararları (2026-11-26):** gönder; satır eklensin. **Yapıldı:** `SHAPE`'e "The author's firmness"
    satırı (kesin söz kesin aktarılır; yorum müellifin iddiasını notlamaz); hızlı ölçüm 73/74 (doğrulanamayan,
    Muhakemat'tan sözleri değiştirilmiş bir alıntı, kuralla ilgisiz).
    Yayında (`1b54a50`, `--sohbet`).
    **Tur 5** (`tur-05.txt`: 8 konuşma, 10 soru; yarısı gerileme, yarısı doğal soru; Haiku ≈0,04 $). **Tutanlar:**
    kesin söz (Birinci Şuâ: "kesin bir kanaatte", "kanâat-ı kat'iyye" alıntılandı); Sirâcü'n-Nur (İkinci Şuâ'dan İmam
    Ali'nin Kaside-i Celcelûtiye'si, Ahmet Nazif Çelebi'nin istihracı ayrı, "çekinmeyerek deriz" alıntılandı, Vakıf
    meali tam adıyla); özne (Mukaddime'de Said); tezekkür (`tezekkür*` arandı, 4 yer doğru); kader (Yirmi Altıncı
    Söz, sadeleştirmede temsil doğru); teselli (On Dördüncü Şuâ'nın iki mektubu); ene. **Kalanlar:** (1) Sirâcü'n-Nur
    Yorum'unda "metin bunu bir yorum olarak sunuyor, kesin bir hüküm olarak değil" ("çekinmeyerek deriz"e karşın;
    kesin söz kuralı gövdede tuttu, yorumda tutmadı); (2) ihlâs: Emirdağ'daki "İhlâs Risalesi"ni Lem'alar 20–21'den
    "ayrı bir risale" sandı, "en kısası" sorusuna ihlâsı işlemeyen o mektubu verdi; (3) düz yazıda cümle numarası
    ("(46. cümle)" dört kez) ve "**Yorum**" başlığından önce alıntısız iki nokta; **düzeltildi** (sunucu: parantezli
    cümle numarası silinir; iki noktanın ardındaki satır "**…**" ise liste sayılmaz; testli; yayında değil); (4)
    kader Yorum'unda tırnaklı ve işaretli ama metinde olmayan sözler (doğrulanamadı); (5) sorulmadan telif tarihi
    (teselli). Ardından durum değerlendirmesi (kullanıcının kararı).
    **Durum değerlendirmesi (kullanıcının kararları, 2026-11-26):** Haiku sürer (Sonnet 13 kat pahalı ve dar
    aramayı o da düzeltmedi); kalan hatalar talimatla değil sunucuyla çözülür: kipler (S13.12). Tur 5'in iki sunucu
    düzeltmesi yayında (`ee58394`, `--sohbet`).
  - S13.12 **Kipler ve kapsam** (kullanıcıyla konuşuldu, 2026-11-26; tasarım aşamasında, kod yok). **Fikir:** kapsamı
    (bütün yerleri bulmak) sunucu yapar, model sınırlı bir "dosya" üzerinde okur ve yazar; eksik tarama, kimin sözü ve
    sayım hataları modelden alınır. **İki eksen:** kip (ne yapılıyor) ve kapsam (hangi kütüphaneler: Risale, Kur'ân ve
    tefsir, hadis, klasik; ileride ilgili kaynaklar, tercümeler, başka alanlar). **Kavramlar:** birim (her kütüphanenin
    atıf birimi, sahibi, katmanı, dili, kaynağı aynı biçimde), dosya (adaylar ve neden geldikleri), bağ yürüyüşü (ortak
    adresler ve bağ tabloları üzerinden, modelsiz; ortak âyet ilişki değildir), kip kaydı (tarif: aramalar, sıra, çıktı
    biçimi, denetimler, sona eklenen mekanik listeler), yönlendirici (ileride otomatik kip). **Kataloğ:** konu taraması,
    âyet çalışması, hadis kontrolü, kavram ve terim, karşılaştırma, ders, beni sına, müzakere, serbest soru (varsayılan,
    bugünkü akış). **Kullanıcının kararları:** (1) kip şimdilik yalnız açık seçimle; altyapı otomatik seçime (yönlendirici)
    göre kurulur; (2) konu taramasının sonunda mekanik aday listesi ("Konunun geçtiği öbür yerler", "aday" etiketiyle)
    uygun; (3) ad dizini ve kavram listesi sohbet ederken ortaya çıkar, ayrı onay turu yok; (4) kip kaydı tek kaynak:
    sohbet talimatının kip parçaları, MCP hazır komutları ve eklentinin skill'leri ondan üretilir; (5) çok kütüphaneye
    erişim (süreç içi kopya ya da uzak çağrı) ölçerek, ikinci kütüphane aşamasında kararlaştırılır. **Yalınlık ilkesi**
    (kullanıcının sorusu, 2026-11-26: "fazla karmaşıklaştırıyor muyuz?"): kipler ve dosya yalnız seçilen kipte çalışır;
    serbest soru bugünkü yoldur, yeni kütüphane eklemek onun kapsamını değiştirmez (varsayılan kapsam Risale kalır);
    basit soruya yalnız küçük, ortak araçlar (ad dizini, bölümün imzası, bölüm künyesi) ve gerekirse tek satırlık
    talimat değişikliği dokunur. Her aşama tek başına işe yarar, sonrakini beklemez. **Aşamalar:** (0) tasarım belgesi
    `docs/kipler-plani.md` (kısa); (1) ortak çekirdek yalnız Risale ile: ad dizini, bölümün imzası, `section_profile`,
    birim ve dosya yapısı, kip kaydı, Risale taramasının kapsam ölçümü (modelsiz), sohbette konu taraması kipi; (2) ikinci
    kütüphane: erişim kararı, alan adlı işaret (`[[tefsir:…]]`) ve çok alanlı denetim, âyet çalışması kipi; (3) ders
    (Word), sına, müzakere, kavram, karşılaştırma; (4) yönlendirici (önce öneri, sonra otomatik). Sıra ve başlangıç
    kullanıcının kararını bekliyor.
    **Kullanıcının kararı (2026-11-26):** kısa belge, üç küçük araç ve konu taraması kipi yapılsın. **Yapıldı:** (0)
    `docs/kipler-plani.md`. (1a) Risale adları dizini `books/risale_adlari.json` (29 ad, her biri kanıtıyla: adı o yere
    bağlayan cümle ya da başlığı adı veren düğüm; `tests/test_risale_adlari.py` hepsini sınar); `search` ve
    `semantic_search` sorguda ad geçerse `named_sections` verir. (1b) Bölüm künyesi `Library.profile`: hâşiye ve âyet
    sayısı, imzalar (`signed`, en çok 5); `get_outline` kökünde, `read_section`'ın ilk sayfasında `profile` (ayrı araç
    açılmadı: yalınlık). (1c) Konu taraması: kip kaydı `kipler.py` (serbest, tarama); dosya `dosya.py` (ad dizini,
    başlık araması, kelime başı araması, anlamsal aramanın 300 cümlesi; risale düzeyi: eserin birinci katı, Lâhikalar,
    Tarihçe ve Sikke'de mektup; Fihrist özetleri ve Hizbler aday olmaz; aday başına `why`, `focus`, `closest`,
    `signed`); sohbette `survey` aracı yalnız tarama kipinde, kipin talimatı sayfa notu olarak (sistem talimatı önbellekte
    kalır), cevaptan sonra anılmayan adaylar "Konunun geçtiği öbür yerler (adaylar; okunmadı, sırası hüküm değildir)"
    (en çok 15); arayüzde soru kutusunun üstünde kip seçimi, "Konu taraması" örnek kartı kipi seçer, tur `turns.mode`;
    `sohbet dene` `## ad [kip: tarama]`. **Kapsam ölçümü** (modelsiz, 50 soruluk anlamsal set): dosyanın ilk 5 adayı
    40/50, ilk 10'u 44, ilk 25'i 49; anlamsal aramanın 5 bölümü 32/50. **Tur 6** (`tur-06.txt`, tarama kipiyle 6 konuşma
    ve kipsiz bir karşılaştırma; Haiku ≈0,08 $): ihlâs Lem'alar 20–21 merkezde, öbür yerler listesi Lâhikaların ihlâs
    mektuplarını getirdi; hâşiye sorusunda model künyeden "yaklaşık 15 hâşiye" deyip bulduklarını imzalarıyla ayırdı
    (talebeler, Mütercim Abdülmecîd, M. Sungur), bulamadıklarını söyledi (tur 3'te "tek hâşiye"); kipsiz ihlâs sorusu da
    ad dizini sayesinde "İhlâs Risalesi = Lem'alar 20–21" dedi. Kalan: şefkatte Onuncu Lem'a (Şefkat Tokatları) okunmadı
    (listede var); düz yazıda "44. cümlenin hâşiyesi" (parantezsiz cümle numarası sunucuda düşmüyor). Testler 771, hızlı
    ölçüm 60/60, arayüz denemesi 79/79. **Yayında** (kullanıcı gönderdi, 2026-11-26: `--code`,
    `DEPLOY_EXPECT="get_outline read_section search semantic_search"`, 24 çağrıda beklenen fark, beklenmeyen yok,
    `yayin-20261126-133746`). Tefsir ve klasik sunucularına sonraki gönderimde gider (`profile`, `named_sections`
    farkı beklenir).
  - S13.13 **Haşir konuşmasının bulguları: tarama kipinin ilk gerçek kullanımı** (2026-11-26; kullanıcının konuşması
    `cKtFoJwL-6hnvx7G`, üç tur: "haşrin irili ufaklı geçtiği her yeri bul ve say" (tarama), Dokuzuncu Şuâ ile 29. Söz'ün
    farkı (tarama kipi açık kalmış), Nokta'nın haşir kısmıyla karşılaştırma (serbest); kayıt sunucudan kullanıcının
    izniyle okundu, okunan yerler ve tarama genel veritabanında yeniden kuruldu). **İşleyen:** kip mekanik olarak doğru
    çalıştı (`survey` bir kez, `*`'lı terimlerle; altı aday okundu, eserlere göre gruplu, model kendi listesini yazmadı,
    sayfa adayları ekledi; S13.10 (B)'nin dar araması kalktı); bütün alıntılar doğru (`corrected` 0, doğrulanamayan
    yok), Vakıf ve telif tarihi yok, satır içi kısa alıntı işaretli; sınırlar dürüst ("tam bir döküm değil",
    "Okuyamadıklarım"). **Sunucu ve tasarım açıkları:** (1) **Sayı:** okuyucu "say" dedi, cevap "647 aday yer" dedi:
    `total_places` kelime, başlık ve anlam adaylarının toplamıdır, sayım değildir. Gerçek sayı: "haşir/haşr" 589
    cümlede, 133 risalede. (2) **ş = s yanlış eşleşmesi:** `haşr*` "hasr", "hasr-ı", "hasret", "hasretmek",
    `haşir*` "hâsir", "hasır" da tutuyor: 737 cümlenin 148'i (%20). Lügattaki harf biçimi (`Form`) kuralı gibi bir
    süzgeç ister. (3) **"Öbür yerler" 15'le sınırlı:** "her yer" isteğinde Yirminci Mektub (Onuncu Kelime; 29. Söz
    c010 haşir için oraya gönderir), Mektubat 28, Lem'alar 30 listede yok; Meyve ile Tarihçe'deki kopyası iki ayrı aday.
    (4) **Kip açık kalıyor:** 2. tur bir karşılaştırma sorusuydu, kip "tarama" kaldı: ikinci `survey`, cevaba
    gereksiz bir aday listesi; listede 1. turda okunup alıntılanan yerler (Nokta, Muhakemat, Kastamonu 69) "okunmadı"
    diye duruyor. **Okuma hataları** (Haiku; S13.9 (B), S13.10 (D) örüntüsü): (5) merkez seçiminde İşârât › Bakara 4 ›
    Delâil-i Haşr (3. aday, başlığı eşleşiyor) yerine 11 cümlelik Kastamonu 69 okundu; okunan Nokta'nın Medhal'i
    (c003, "İşârâtü'l-İ'câz'da yazmıştım") gönderme olduğu hâlde İşârât'a gidilmedi. (6) **Şuâ'nın kendi çerçevesi
    tersine okundu:** "Şuâ kendisini Onuncu Söz ile 29. Söz'ün arasına yerleştirir" (`sualar/9/c007`); metin ise
    Muhâkemât'ın vaad ettiği iki âyetten birincisinin (Rûm 30:50) tefsiri Onuncu ve 29. Söz'dür, bu Şuâ ikincisinindir
    diyor (c003–c010; Muhâkemât `makale-03/maksad-03/maksad-02` aynı sözü alıntılar). Şuâ'nın yalnız Mukaddime'si
    yazılmış, "Dokuz Âlî Makam" yazılmamıştır (Kastamonu 125 c006, c022; Barla 285 c013); 1. turda okunan Kastamonu 69
    c006 birinci makamın yerine Otuzuncu Lem'a'nın Dördüncü Remzi'ni koyar; Şuâ'nın alt başlığı "Onuncu Sözün Mühim
    Bir Zeyli". Hiçbiri söylenmedi; Kastamonu 125 2. turun aday listesindeydi. İkinci Nokta'nın 100 cümlesinden 26'sı
    okundu (`next_cursor` sürmedi, cevapta söylenmedi); onun bütün iman rükünlerinin şehâdeti olduğu (c001, c044,
    c083) "peygamberlik ve Kur'ân" diye daraltıldı. (7) **29. Söz–Nokta ilişkisi kaçtı ve tersine yorumlandı:** 2. turda
    okunan ve [7] diye alıntılanan 29. Söz c009 "Eski Said'in Nokta Risalesi'ndeki beyânâtı tarzında bahsedeceğiz"
    der; 3. turun Yorum'u "Nokta'nın dört temeli Söz'ün dizisinin bir özeti gibi" dedi. Söz'ün İkinci Maksad'ı Nokta'nın
    dört makamına esas esas karşılık gelir (Birinci Esas ↔ Dördüncü Makam, rûhun bekâsı; Üçüncü Esas'ta altı temsîl;
    Dördüncü Esas'ta Tekvîr ve İnfitâr). (8) **Okumadan hüküm:** yalnız İkinci Esas okunduğu hâlde "altı temsîl ve
    Tekvîr–İnfitâr Nokta'ya özgü, Söz'deki karşılığı daha kısa" dendi (yanlış); "Söz'ün on birinci medarı" (yok;
    Onuncu Medâr). **Çözüm adayları (karar yok):** (1)–(2) `survey` sayımı ayrı versin (kelimenin geçtiği cümle ve
    risale sayısı, harf biçimi süzgecinden sonra), "aday" toplamı sayı diye sunulmasın; (3) "her yer" isteğinde bütün
    kelime adayları açılır bir ek liste; Tarihçe'deki kopyalar asıllarıyla birleşsin; (4) tarama cevabından sonra kip
    serbeste dönsün ya da `survey` aynı konuda ikinci kez çalışmasın; "okunmadı" konuşmanın önceki okumalarını
    saysın; (5)–(8) talimatla kısmen: karşılaştırmada iki tarafın da karşılaştırılan bütün kısımları okunur, okunmayan
    kısım hakkında "özgü/yok/daha kısa" denmez; bölümün kendi hakkında söylediği (amaç, yer, hangi esere bağlandığı)
    önce okunur (karşılaştırma kipi, S13.12 aşama 3).
    **Kullanıcının kararı (2026-11-26):** (1), (3), (4) yapılsın; (2) kalsın (okuyucu İngilizce klavyeyle ş yerine s
    yazabilir; model sonuçlardan bağlama göre doğru seçtikçe). **Yapıldı:** (1) `dosya` `count` verir (kelimelerin
    geçtiği cümle ve yer, kopyalar bir kez), `total_places` yerine `candidates_total`; notta ve kipin talimatında "okuyucu
    sayı sorarsa sayfanın sayımı, aday toplamı sayı değildir". (3) `places`: kelimelerin geçtiği bütün yerler, sayılarıyla;
    modele gitmez (`sohbet.PAGE_ONLY`), cevabın sonuna kapalı ek olarak (`:::ek` → `<details class="ek">`, yalnız sayfada;
    geçmişe girmez). Kopyalar: Tarihçe'deki adayın kelime cümlelerinin %60'ı (ilk 8 kelimeyle; metin özeti, cümle farklı
    bölündüğünde tutmuyordu) Tarihçe dışında daha büyük bir adayda varsa asla katılır, "(Tarihçe-i Hayat'ta da)".
    Yalnız Tarihçe: genel kural Dokuzuncu Şuâ'yı Onuncu Söz'e (lâhikası), On Dokuzuncu Söz'ü Ondokuzuncu Mektub'a
    katıyordu. (4) Sayfa tarama cevabından sonra kipi serbeste döndürür (`sohbet dene` de: kip yalnız ilk soruda);
    "öbür yerler" bu cevapta ya da önceki turlarda okunan ve alıntılanan yerleri saymaz (`earlier_places`).
    `deploy.sh --sohbet` `dosya.py`, `kipler.py`, `sohbet_dene.py`'yi de sohbetin sayar. **Sınama:** testler (iki yeni),
    arayüz denemesi (kapalı ek, gerçek API ile tarama sorusu ve kipin dönüşü; hepsi geçti), haşir konuşması yeniden
    (`tur-06.txt` › `hasir`, Haiku ≈0,026 $): 1. cevap "194 yerde, 710 cümlede" dedi, sonda bütün yerler, Meyve
    Tarihçe'yle tek satır; 2. tur serbest kipte, `survey` ve liste yok; model Şuâ'yı Onuncu Söz'ün zeyli ve Rûm
    âyetlerinin tefsiri diye andı (önceki koşuda yoktu), dokuz makamın yazılmadığını yine bilmedi ("okumadım"); 3. turda
    okuma hataları sürüyor ("Söz'deki gibi altı soruyla ilerlemez", menba'a "mâden"). **Yeni bulgu:** arayüz denemesinde
    tek kelimelik tarama sorusuna ("Mevlânâ") İngilizce cevap: dil kuralı "son sorunun dili" diyor, ad tek başına dil
    belirtmez; tarama kipi tek kelimeli konuyu teşvik ediyor. Talimat önerisi (karar bekliyor): dili belli olmayan soru
    (yalnız ad ya da terim) Türkçe cevaplanır.
  - S13.14 **Okuma hataları: araştırma ve katmanlı plan** (kullanıcının sorusu, 2026-11-26: "okuma hataları
    yapısal ve sistemsel olarak çözülebilir mi?"; dinî metinde en küçük hata ciddidir). **Araştırma** (rapor
    `reports/Okuma hatalarını azaltma yöntemleri.md`, notları `research_notes/`, ikisi de git dışı): sıfırlanmaz,
    daraltılır. Satıcı araçları (Citations API, Check Grounding, Azure, AWS) uydurma alıntıyı hedefliyor, bizde o
    mekanik olarak çözülü; "doğru alıntı, yanlış okuma" için ölçülmüş azalma yayımlayan yok. Hukukta (Stanford: ticari
    araçlarda %17–33, Westlaw'ın hatalarının %61'i doğru getirilen metnin yanlış yorumu; Princeton: en zor tür içerik
    çarpıtma) ve İslâmî ürünlerde (IslamicEval, Ansari: "dayanak gerekli ama yeterli değil") aynı sonuç. Hatalarımız iki
    sınıf: sunucunun verisiyle kanıtlanabilenler (uydurma yapı, okunmayan yer hakkında hüküm, izlenmeyen gönderme,
    ilk sayfadan genelleme) kurala bağlanır; anlam hataları (ters okuma, çerçeve, temsil/hüküm, söyleyen) yalnız
    daralır; orada güvenin kaynağı şeffaflık (kapsam notu). Şablon sarmalama (Cursor tarzı) bir taşıyıcıdır: sunucunun
    hesapladığı olguyu ve sabit usulü taşıdığında yararlı, yeni yasak eklemek değil ("doğru ol" istemleri tıpta ters
    tepti). Model yükseltmek açık çare değil (Vectara'da Haiku 4.5 %9,8, Opus 5.5 %9,9). **Sıra** (kullanıcının onayı,
    2026-11-26; ilk taslaktan değişti: sohbete eklenen denetim eklentilere ulaşmaz, araç sonucu ikisine de ulaşır;
    ağır hatalar okunan metinde): (1) Türkçe ölçüm seti; (2) araç katmanında olgular; (3) sohbette kapsam notu; (4)
    karşılaştırma kipi (okuma planını sunucu kurar); (5) doğrulayıcı denemesi (yalnız ilişki ve karşılaştırma
    iddiaları, ölçümle); (6) cevap metnine kesin kurallar (ölçüm sık gösterirse). Fıkıh ve hadis gelince ehil insan
    denetimi; Diyanet'in 24 Kasım 2026 bildirgesi (7. madde: "araştırma aracı … fetva makamı olarak görülmemelidir")
    sayfanın dipnotu için dış dayanak.
    **(1)–(3) yapıldı (2026-11-26):** (1) `tests/golden/okuma_seti.json`: S13.7–S13.13'te elle bulunan hatalardan
    13 madde (olgular kanıt cümleleriyle, bilinen yanlış iddialar, okunması beklenen yerler); `okuma_olc.py`
    (`uv run --extra sohbet python -m risale_mcp.okuma_olc run | hakem <klasör> | karsilastir <a> <b>`): sohbetin
    koduyla sorar, son cevabı Sonnet hakeme verir (olgu: stated/partly/absent/contradicted; yanlış: present/absent;
    gerekçe Türkçe), okumayı mekanik sayar; koşu ≈0,07 $ sohbet + ≈0,10 $ hakem. (2) `pointers.py`: okunan
    cümlelerdeki göndermeler (gönderme fiili ve çözülen hedef birlikte: sıra sayılı Söz/Mektub/Lem'a/Şuâ ve
    Hâtime'si, eski adlar, risale adları, eser adları; tek kelimelik ad büyük harfle; külliyatta 748 cümle, örneklem
    temiz) `read_section` ve `get_passage`'ta `points_to`; `read_section`'da kısmi sayfaya `coverage`
    ("1–65 / 350" ve "next_cursor ile sürdür" notu), `get_passage`'ta `of_section`; bölüm künyesine
    `books/bolum_notlari.json` (bölümün kendi metninden anlaşılmayan olgular, kanıtlı; ilki Dokuzuncu Şuâ'nın
    yazılmamış dokuz makamı; metinde duran bilgi girmez, setin cevabını hazır vermesin diye). (3) sohbette her cevabın
    altında kapalı ek "Bu cevabın dayandığı okumalar": kısmen okunanlar (n/m cümle), cevabın dayandığı bölümlerden
    çıkıp bu konuşmada okunmayan göndermeler, okunmadan yalnız arama sonucundan dayanılanlar, okunanlar (yalnız
    sayfada, geçmişe girmez). **Ölçüm** (aynı set ve hakem; tek koşu gürültülü): önce 13,5/17 olgu, 2 ve 3 yanlış;
    sonra 14,5, 15 ve 14/17 olgu, 2, 2 ve 3 yanlış; okuma 12/12. Kazanç küçük ve gürültü içinde; en belirgini
    Dokuzuncu Şuâ maddesi (0,5 ve 1 → 1, 2 ve 1; dokuz makam bilgisi künyeden geliyor, bağımsız kanıt değil). Set
    büyük ölçüde doymuş: yeni maddeler (ve karşılaştırma kipi) gerekir. Maliyet ≈%10 arttı (daha çok okuma).
    Kapsam notu ilk koşuda gerçek bir durumu gösterdi: Sirâcü'n-Nur cevabında "okunmadan, yalnız arama sonucundan:
    İkinci Şuâ". Testler 781, arayüz denemesi 86 denetim. Araç çıktısı: `get_passage`, `read_section` değişir
    (`tool_snapshot` 21 çağrıda beklenen fark); deploy `--code`, `DEPLOY_EXPECT="get_passage read_section"`; tefsir ve
    klasik sunucularına sonraki gönderimde gider (`coverage`, `of_section`; gönderme yalnız Türkçe külliyatta).
    **Kullanıcının kararı (2026-11-26): durduruldu.** İlk üç adımın kazancı gürültü içinde kaldı; Haiku'nun okuma
    sınırı kabul edilir, zorlanmaz. Yapılanlar yayında kalır (`yayin-20261126-152749`, `--code`, 21 çağrıda beklenen
    fark): kapsam notu şeffaflık içindir, göndermeler ve okunan pay eklentilerdeki güçlü modellere de gider, ölçüm seti
    model ya da talimat değişince geriye gidişi görmek için durur. (4)–(6) dondu. Hassas alanlar (hadis, fıkıh)
    sohbete eklenince orada serbest yorum alanı daraltılır (cevap ağırlıkla alıntı ve künye); karar o gün.

**S12. Sohbet sayfası** (bitti ve yayında, 2026-11-25; deneme ayı 2026-11-25 – 2026-12-25, sonrası S13). "Sıradaki"deki kayıt (kararlar dahil):

- S12 **Sohbet sayfası** (kullanıcının kararları, 2026-11-25; fikrin geçmişi "Fikirler" › "Kendi yapay zekâ modeli ve
  üyelik"). Geri dönüt: insanlar eklenti kurmak istemiyor, "adres yazayım, sorayım" diyor. Model eğitilmez (kaynağa
  bağlılık); Claude API'si ve Risale'nin araçlarıyla bir sohbet sayfası kurulur. Kararlar: (1) **tavan aylık 100 $**:
  Max planıyla gelen API kredisi; (2) model **önce ölçülür**: Haiku 5.5 – Sonnet 5.5; (3) **hesap şart**, e-posta
  doğrulama koduyla (sınırsız hesap açılmasın); (4) ilk deneme `risalemcp.com/sohbet`, **yalnız Risale**; ücretsiz
  (risaleoku'nun "kazanç olmasın" şartı; bağış ya da üyelik düşünülürse önce kaynaklara sorulur). (5) "Eklentiler ve
  talimatla sınırlı kalmayalım" (kullanıcı): API'nin açtığı fazladan imkânlar konuşuluyor, seçilenler S12.5'e girer.
  - S12.0 **Hazırlık (kullanıcı):** Max'ın API kredisini almak, son kullanma tarihine bakmak; Console'da bu iş için ayrı
    bir çalışma alanı ve anahtar, **aylık harcama tavanı 100 $** (asıl sigorta); anahtar `.env`'de `ANTHROPIC_API_KEY`.
  - S12.1 **Ölçüm: Haiku 5.5 – Sonnet 5.5.** Altın soruların Risale'ye ait olanları iki modelle (`golden run` modele
    seçenek alır; `claude -p` aboneliği kullanır, API kredisi harcanmaz). Ölçüler: doğrulanan atıf, beklenen bölüm
    okundu mu, araç sayısı, süre, eşdeğer maliyet; kullanıcı birkaç cevabı yan yana okur. Sonuç model ve effort
    seçimidir; S12.3'ün kendi düzeninde kısa bir yeniden ölçümle (API'den, gerçek maliyetle) teyit edilir.
    **Ölçüldü (2026-11-25):** 29 Risale sorusu, genel profil, abonelikle; Haiku `20261125-141205-coklu-claude-haiku-5-5`,
    Sonnet `…-sonnet-5-5`, karşılaştırma için Opus (M6, 7 Kasım, üç eklenti). Doğrulanan atıf Haiku 212/215,
    Sonnet 123/123, Opus 167/178; beklenen bölüm okundu 28/34, 19/34, 31/34; süre 29, 22, 41 sn; eşdeğer maliyet
    0,009, 0,088, 0,30 $ (Claude Code'un istemi dahil). Sonnet'in 17 araç hatası Claude Code'a özgü: aracı önekiz
    çağırıyor (`get_outline` yerine `mcp__risale__get_outline`); kendi servisimizde olmaz. Otomatik ölçü kaliteyi
    tartmaz: kullanıcı yan yana okuyor, `https://risalemcp.com/taslak/s12-modeller.html` (girişli;
    `scripts/s12-karsilastir.py`, "adları gizle" kipi, tercihler tarayıcıda ve indirilebilir). **Karar (kullanıcı,
    2026-11-25, ilk beş soruyu okuyarak): Haiku 5.5.** S12.3'te kendi düzenimizde kısa yeniden ölçümle teyit edilir.
  - S12.2 **Hesaplar:** `site_auth.py`'ye kayıt: e-posta → 6 haneli kod (10 dk) → parola; yeni kapsam `sohbet`.
    Adres ve IP başına kayıt ve kod isteme sınırı. E-posta gönderimi için bir gönderim servisi gerekir (site bugün
    e-posta göndermez; Hetzner'den doğrudan SMTP teslim edilmez): **karar kullanıcının**. Öneri (2026-11-25):
    **Scaleway Transactional Email** (Fransa, AB; yalnız işlem e-postası; ayda 300 ücretsiz, sonrası 1.000'i ≈0,25 €;
    HTTP API, `urllib` yeter). Yedekler: Brevo (AB, günde 300 ücretsiz, pazarlama platformu), Resend (ABD, ayda 3.000).
    `risalemcp.com`'un SPF'i Cloudflare'de: `destek@` adresinin kaydı varsa yeni kayıt açılmaz, mevcut SPF'e eklenir;
    DKIM ve DMARC da eklenir.
    **Kod yazıldı (2026-11-25):** `sohbet_hesap.py` (ayrı veritabanı `data/sohbet.db`, çerez `sohbet_oturum`; davetli
    bölümün hesaplarıyla karışmaz: kendi açılan hesap `/taslak/` ve `/oku/`'ya giremez). Tek akış: adres → 6 haneli kod
    (10 dk, 5 deneme) → kod ve parola → hesap açılır ya da parola yenilenir; sayfa hesabın varlığını söylemez.
    Sınırlar: adres başına 60 sn'de bir ve günde 5 kod, IP başına saatte 10 (yalnız bellekte), site günde 200. Hesabı
    kullanıcı kendisi siler. Ayarlar `SOHBET_*` (S12.8). Testler `tests/test_sohbet_hesap.py`; yerelde `--dev` ile
    uçtan uca denendi (e-posta dosyaya). **Scaleway bağlandı (2026-11-25):** kullanıcı hesabı açtı, ücretsiz kota
    (ayda 300) yeter; DNS: kökteki SPF'e `include:_spf.tem.scaleway.com` eklendi, DKIM `<proje>._domainkey`, DMARC
    `p=none`; MX'lere dokunulmadı (`destek@` Cloudflare yönlendirmesi). Alan adı `checked`, ilk gönderim
    `destek@risalemcp.com`'a `250 Ok` (API biçimi `ScalewayMailer`'ınkiyle aynı). `.env`: `SCW_SECRET_KEY`,
    `SCW_PROJECT_ID` (`SCW_ACCESS_ID` da duruyor, gerekmiyor). Deneme e-postası gelen kutusuna düştü, SPF, DKIM ve
    DMARC geçti (kullanıcı baktı). **Kalan:** servis birimi `risale-sohbet` (:8010),
    Caddy `/sohbet/*`, deploy (`.env`'den yalnız `SCW_*` ve `ANTHROPIC_API_KEY` gider); S12.3'ün servisiyle birlikte. Doğrulama sınırsız hesabı zorlaştırır ama
    engellemez: asıl sınır kişi kotası ve bütçe tavanıdır (S12.4).
  - S12.3 **Sohbet servisi:** `risale-sohbet` (ana makine, 127.0.0.1:8010; Caddy `/sohbet/` sayfası ve `/sohbet/api/`,
    girişli). Araçlar **süreç içinde** `library.py`'den çağrılır, MCP üzerinden değil: hesapsızların ortak sınırını
    (dakikada 120, günde 2.000 anlamsal) yemez, bir ağ dolaşması az, araç sonuçları elimizdedir (S12.5 buna dayanır).
    Anthropic Python SDK'sı yalnız bu servisin bağımlılığıdır (sunucuda "sağlayıcı SDK'sı yok" kuralının bilinçli
    istisnası; MCP sunucusu etkilenmez). Talimat `server.py`'nin Risale talimatından ve sohbete özgü eklerden;
    araçlar ve talimat önbellekte (prompt caching). Cevap akışla gelir, araç çağrıları "Sözler okunuyor…" diye
    görünür. Soru başına araç çağrısı ve konuşma başına tur sınırı. Konuşmalar sunucuda saklanmaz (tarayıcıda);
    sunucu yalnız kullanım satırı tutar: kullanıcı, zaman, model, token, maliyet, araç sayısı, atıf denetiminin sonucu.
    **Yerel sürüm yazıldı (2026-11-25):** `sohbet.py` (+ `sohbet_assets/`, testler `tests/test_sohbet.py`). Araçlar
    `create_server(profile="genel")`'den (`list_tools`, `call_tool`; `cite` verilmez), talimat sunucunun talimatından
    üç değişiklikle (değişen yer bulunmazsa servis açılmaz). Model alıntıyı `[[kimlik]]` ile işaretler; sunucu
    `CitationChecker.sources` ile denetler, numaraları ve Kaynaklar'ı kurar; tutmayan alıntı ve düz metne yazılmış
    kimlik ("(c033)") modele bir kez döner, cevap baştan yazılır; yine kalan kimlik silinir, alıntı işaretli görünür.
    Akış SSE; kopan akışta tur bir kez yeniden (okuma zaman aşımı 60 sn: bir bağlantı 6 dk askıda kalmıştı). Kullanım
    satırı `sohbet.db` `usage` (hesap silinince adsız). `anthropic` isteğe bağlı bağımlılık (`--extra sohbet`).
    Servis birimi `docs/risale-sohbet.service` (Caddy yolu deploy'da). **Teyit ölçümü** (`sohbet olc`, 29 Risale
    sorusu, API'den; `data/interim/golden/20261125-153523-sohbet-claude-haiku-5-5/`): beklenen bölüm okundu 28/34
    (S12.1 ile aynı, aynı altı eksik), ortalama 21 sn (S12.1: 29), soru başı **0,0047 $** gerçek fiyat (toplam
    0,14 $), araç hatası 0, düzeltmeye giden 5/29, düzeltmeden sonra kalan sorun 0. "Doğrulanan atıf" artık ölçü
    değil (Kaynaklar'ı veritabanı yazıyor). Üç tuzak sorusunun cevabı elle okunacak (raporda "trap"). **Tarayıcıda baştan sona
    görülmedi** (eklenti koptu; akış `curl` ile, çizici Node ile sınandı).
    **Kritik ve kararlar (kullanıcı, 2026-11-25):** (1) Sohbet sayfasında solda "Kaynaklar" penceresi, kaynak adıyla
    (S12.11; e-Risale ve risaleoku izni "kaynak gösterilmesi" şartlı, `cite_as` yalnız yolu verir). (2) Düzeltmeyi
    sunucu yapar (S12.9). (3) Düz cümledeki iddia (yalnız alıntı denetleniyor; Haiku eser adını karıştırabiliyor:
    "Lemeat" yerine "Lem'alar") zamanla daha çok denetlenir; S12.9'un sayımı yol gösterir. (4) Sohbete MCP'lerinkinden
    ayrı talimat, ortak katman kurallarıyla (S12.10). (5) Geri bildirim ilk sürüme (S12.12). (6) Deneme ayından sonra
    asıl geliştirme S13: S12.5'in (b) ve (c)'si, havuz, S12.8 ve öbür eklentiler oraya taşındı. (7) Model gerçek
    fiyatla yeniden tartılır (S12.13). (8) Davet yok: adres bilinmiyor, bilen hesap açıp kullanır; günlük tavan ve
    harcama uyarısı açılıştan önce hazır (S12.4). (9) Deploy: Caddy `/sohbet/` yolunu tamponlamaz ve sıkıştırmaz,
    sunucuda `uv sync --extra sohbet` (deploy adımında; Caddyfile'a önceden girmez, başka bir deploy yolu erken
    açmasın). (10) Her değişiklikte 29 soru yerine hızlı set (S12.13). (11) MCP kaynakçasında da kaynak adı (B11).
  - S12.9 **Düzeltmeyi sunucu yapar** (kullanıcının kararı, 2026-11-25). Denetleyici sözü başka bir cümlede bulduysa
    kimliği sunucu değiştirir (birden çok yerdeyse modelin okuduğu bölümdeki); düz metne yazılmış kimlik sessizce
    silinir; eserlerde hiç bulunmayan alıntı modele sorulmadan "doğrulanamadı" işaretiyle gösterilir (yol (b)). Model
    turunun (yol (a)) gerekip gerekmediği zamanla, deneme ayının sayılarıyla anlaşılır. Kullanım satırına: sunucunun
    düzelttiği, doğrulanamayan alıntı ve işaretsiz paragraf sayısı (düz cümledeki iddianın sıklığı için).
    **Bitti (2026-11-25):** `sohbet.check` her işareti ayrı denetler: başka yerde bulunan alıntı oraya (kapsayan en kısa
    aralığa) taşınır, sıra okuma araçlarının döndürdüğü cümle (`read_ids`), sonra işaretin bölümü, sonra eseri, sonra
    kitap sırası; alıntısız işaretin aralığı 8 cümleye ya da bölüm sonuna kısalır, kimliği yoksa silinir; eserlerde
    bulunmayan alıntı ayrı numara alır, sayfada ⚠ "doğrulanamadı" (adres yoksa "Adresi bulunamadı"); düz kimlik silinir.
    Geçmişe giden cevap (`raw`) düzeltilmiş kimliklerle. Model turu `SOHBET_MODEL_FIX=1` ile açılır, varsayılan kapalı.
    `usage`'a `fixed`, `dropped`, `leaks`, `paragraphs`, `unmarked` (eski veritabanına sütun eklenir); `sohbet usage`
    bunları özetler, `olc` dökümü modelin düzeltilmemiş metnini de yazar. **Deneme** (geçen ölçümde düzeltmeye giden
    5 soru, `20261125-160727-…`): model turu yok, ortalama 15 sn ve toplam 0,014 $ (aynı sorular düzeltme turuyla 21 sn, 0,023 $);
    b8'de 2 işaret sunucuca taşındı, c13'te 1 doğrulanamayan, 1 silinen işaret. c13'ün doğrulanamayanı yanlış alarm:
    model cümle yerine bölüm kimliği yazmış (`[[sozler/33]]`), alıntı bölümün alt başlığı (S12.10'da talimata: kimlik
    yalnız cümlenindir; sık görülürse bölüm kimliği bölüm atfı olarak kabul edilir). İşaretsiz paragraf 26/40 (giriş,
    yorum ve b7'de işaretsiz temsil özeti dahil; ölçü kabadır).
  - S12.10 **Sohbete ayrı talimat** (kullanıcının kararı, 2026-11-25). `server.py`'nin Risale talimatı bloklara
    ayrılır (iş akışı, cevap kuralları, müellifin sözü olmayan katmanlar); MCP'nin metni bayt bayt aynı kalır (araç
    çıktısı kaydı denetler). Sohbetin talimatı kendi girişi, akışı ve cevap biçiminden (okuyucu kim, önce kısa cevap,
    sonra metin, sonra yorum; uzunluk; sade Türkçe; kapsam) ve **ortak katman bloğundan** kurulur; MCP'ye özgü
    kısımlar (bağdaştırıcılar arası numaralama, denetçi alanları, `cite`) çıkar. Kaynağa bağlılığın koruması ortak
    blokta kalır, kopya olmaz. S12.9'dan not: işaret yalnız cümle kimliğidir, bölüm kimliği değil (c13); özetlenen
    temsil ve "metnin söylediği" paragrafı da işaretlenir (b7'de işaretsiz kaldı).
    **Bitti (2026-11-25):** `server.py`'de Risale talimatı bloklardan kurulur (`RISALE_INTRO`, `FIND`, `READ`,
    `GROUNDED`, `NEVER_INVENT`, `QUOTE_EXACTLY`, `TEXT_APART`, `risale_layers(connectors)`; MCP'ye özgüler `MCP_*`); MCP
    metni bayt bayt aynı (bölmeden önceki metinle karşılaştırıldı). Sohbetin talimatı `sohbet.instructions`: giriş,
    akış (bul, oku, işaretle), "The answer" (okuyucu, önce iki üç cümlelik doğrudan cevap, sonra alıntılarla metin,
    sonra istenirse "Yorum"; uzunluk; kapsam), kurallar (ortak bloklar + işaret kuralı) ve ortak katman bloğu
    (`connectors=False`: başka bağdaştırıcı ve model okumaları anılmaz; denetçi cümlesi kaldı, çünkü sohbetin araçları
    da `reviews` döndürür) ve lügat. Bölüm kimliği: talimat yalnız "konunun işlendiği bölüm" için alıntısız bölüm
    kimliğine izin verir; sunucu alıntısız (ya da alıntısı bölümün başlığı/alt başlığı olan) bölüm işaretini bölüm
    atfı olarak kabul eder (silmez), alıntılı bölüm işaretini bölümün içindeki cümleye taşır, metin penceresi bölümün
    ilk cümlelerini açar. **Ölçüm** (29 soru, `20261125-162212-…`, önceki `153523` ile): beklenen bölüm 27/34 (28/34;
    a1 ve a5'te birer eksik, k3'te kazanç: gürültü sınırında), 21 sn (aynı), toplam 0,125 $ (0,137), model turu yok;
    sunucu 3 bölüm işaretini sildi (bu ölçümden sonra bölüm atfı oldu), 1 alıntı doğrulanamadı (k4: Tarihçe'de lafız
    farkı, ⚠ doğru). İşaretsiz paragraf 178/263: talimat bunu pek değiştirmedi (sayı kaba: giriş ve yorum da sayılıyor).
  - S12.11 **Sol "Kaynaklar" penceresi** (kullanıcının kararı, 2026-11-25). Konuşmanın kaynakları cevaplara göre;
    kaynağa ya da alıntıya dokununca metin aynı pencerede bağlamıyla açılır (cevap ve metin yan yana). Her satırda
    **kaynak adı** (e-Risale, risaleoku.com, Keşif, nurpedia; `works.site`): izinlerin şartı. **Telefonda** alttan
    açılan çekmece; kabul ölçütü: telefon görünümünde baştan sona denenmeden açılmaz (bugün tarayıcıda baştan sona
    görülmedi).
    **Bitti (2026-11-25):** sayfa iki sütun (≥960 px): solda konuşmanın kaynakları cevaplara göre, her satırda yol ve
    "Kaynak: e-Risale" (`catalog/permissions.SOURCE_LABELS`, `works.permission`'dan; B11 aynı tabloyu kullanır), kaynağa
    ya da cevaptaki [n]'ye dokununca metin aynı panelde bağlamıyla ve vurgulu (eski açılır pencere kalktı). Telefonda
    panel alttan çekmece (üstte "Kaynaklar" düğmesi ve sayısı, perde, ✕, Escape), cevabın altındaki liste telefonda
    kalır, masaüstünde gizlenir. Deneme Chrome eklentisi bağlanmadığı için başsız Brave ile:
    `uv run --no-project --with playwright python scripts/sohbet-arayuz-dene.py` (gerçek soru, 12 denetim, ekran
    görüntüleri `data/interim/sohbet/arayuz/`); masaüstü ve 390 px telefon görünümünde hepsi geçti. Kullanıcının kendi
    telefonunda denemesi deploy'dan sonra (S12.7).
  - S12.12 **Geri bildirim** (kullanıcının kararı, 2026-11-25: ilk sürüme). Her cevabın altında 👍/👎 ve isteğe bağlı
    not; "soruyu ve cevabı da gönder" kutusu, varsayılanı kapalı (konuşma sunucuda saklanmaz, yalnız onayla gelir;
    altın soru adayları buradan). Gizlilik politikası (S12.6) yazar.
    **Bitti (2026-11-25):** cevabın altında "Bu cevap işinize yaradı mı? 👍 👎"; seçince not (en çok 1.000 karakter) ve
    "Soruyu ve bu cevabı da gönder" kutusu (varsayılan kapalı; işaretlenirse okuyucunun gördüğü cevap ve Kaynaklar düz
    metin olarak gider). `sohbet.db` `feedback` (zaman, hesap, oy, not, soru, cevap, model); kişi başına günde 50;
    hesap silinince hesap, not, soru ve cevap silinir, oy kalır. Okuma `uv run --extra sohbet python -m
    risale_mcp.sohbet geri-bildirim [--days 7]`, `usage` 👍/👎 sayısını verir. Arayüz denemesine katıldı.
  - S12.13 **Hızlı ölçüm seti ve modelin yeniden tartılması** (kullanıcının kararı, 2026-11-25). Her değişiklikte 29
    soru yerine 8 (altın soru kimlikleri küçük harfle, plan kimlikleriyle karışmasın): a1 (yer, iki bölüm), b7 (temsil,
    düzeltmeye gitmişti), c11 (metin), d15 (tuzak), e19 (yorum, uzun), k2 ve k4 (uzun araştırma, üçer bölüm), t2
    (tefsir türü); 29 sorunun tamamı model ya da talimat değişiminde ve
    deploy'dan önce. 8 soru yalnız büyük farkı gösterir. Deneme ayında geri bildirimden gelen gerçek sorular sete
    eklenir. Model: hızlı setle üç koşu (Haiku `medium`, Haiku `high`, Sonnet 5.5): gerçek maliyet, süre, sunucunun
    düzelttiği ve doğrulayamadığı alıntı, beklenen bölüm; kullanıcı cevapları yan yana okur
    (`scripts/s12-karsilastir.py`). Ölçüt: aylık 100 $ ÷ beklenen soru sayısı (ayda 1.000 soruda soru başı 0,10 $'a
    kadar: Sonnet sığar; 10.000'de 0,01 $: Haiku). Seçimi kullanıcı yapar: üç koşunun yan yana okuma sayfası
    hazırlanır, beklerken öbür adımlar sürer (kullanıcının kararı, 2026-11-25).
    **Koşular yapıldı (2026-11-25):** hızlı set koda girdi (`sohbet olc --hizli`, `QUICK`; döküm adı düşünme düzeyini
    taşır). Sonuçlar (8 soru; beklenen bölüm okundu, ortalama süre, soru başı gerçek maliyet): Haiku medium 12/14,
    23 sn, 0,0056 $; Haiku high 12/14, 49 sn, 0,0105 $, 2 doğrulanamayan alıntı; Sonnet 5.5 medium 7/14, 23 sn,
    0,070 $ (daha az araç çağırıyor: bölümleri arama sonucundan adlandırıp okumadan anıyor). Ölçüte göre (ayda 100 $)
    Haiku medium ayda ≈18.000 soruya, Sonnet ≈1.400'e yeter. **Karar (kullanıcı, 2026-11-25): Haiku 5.5 medium**
    (bugünkü ayar, değişiklik gerekmedi). Yan yana sayfa `https://risalemcp.com/taslak/s12-modeller.html` (girişli). Değişirse servis ortamında
    `SOHBET_MODEL`, `SOHBET_EFFORT`.
  - S12.4 **Bütçe ve kota:** kişi başına günlük soru sınırı (başlangıç 10), servis düzeyinde günlük ve aylık dolar
    tavanı (100 $; aşılınca "bugünlük doldu"), Console tavanı yedek. Maliyet her cevabın `usage`'ından hesaplanır.
    **Harcama uyarısı:** günlük maliyet bir eşiği geçince kullanıcıya haber (ntfy düzeni hazır). Açılıştan önce hazır
    olmalı (davet yok; adres bir paylaşımla hızla yayılabilir). **Sayılar (kullanıcının kararı, 2026-11-25):** servis
    günde 5 $ (dolunca sayfa herkese "bugünlük doldu" der), ayda 100 $; günlük harcama 2 $'ı geçince ntfy bildirimi.
    **Bitti (2026-11-25):** `sohbet.Limits` (ayar `SOHBET_GUNLUK_SORU`, `SOHBET_GUNLUK_BUTCE`, `SOHBET_AYLIK_BUTCE`,
    `SOHBET_UYARI`); gün ve ay İstanbul saatiyle, maliyet `usage`'dan. Soru öncesi `refusal`: aylık tavan, günlük tavan,
    kişinin günlük hakkı (429 ve okuyucuya açık ileti). Her sorudan sonra aşılan eşik bir kez bildirilir (`alerts`:
    günlük 2 $, günlük tavan, aylık tavanın %80'i ve tamamı); ntfy konusu `SOHBET_NTFY` ya da `data/sohbet-ntfy`
    (git'e girmez; deploy'da açılır), gönderim sohbeti bekletmez. Okuyucuya kalan hakkı 3 ve altına inince
    gösterilir. `sohbet usage` bugünkü ve bu ayki harcamayı verir. Console'daki aylık tavan yedek.
  - S12.5 **API'nin açtığı fazladan imkânlar** (kullanıcının kararı, 2026-11-25: on madde). İlk sürümün üç maddesi
    S12.3'te yapıldı: Kaynaklar'ı sunucu kurar, tutmayan alıntı (S12.9 ile sunucu düzeltir), alıntıya dokununca metin.
    Kalan maddeler, havuz ve S12.8 (ad ve alan adı) **S13'e taşındı** (kullanıcının kararı, 2026-11-25). S12.8'in
    taşınabilirlik kuralı S12'de de geçerlidir: yol öneki, alan adı, ad ve gönderen ayardandır, sayfada sabit adres yok.
  - S12.6 **Gizlilik ve şartlar:** gizlilik politikası (soruların Anthropic'e gitmesi, e-posta servisi, saklanan ve
    saklanmayan, geri bildirim ve onayla gönderilen soru-cevap, konuşmanın tarayıcıda durması), kullanım şartları (yapay zekâ cevabıdır, tefsir ve fetva değildir), `en/` karşılıkları.
    Önce taslak: kullanıcı okuyup düzeltir, sonra deploy'la çıkar (kullanıcının kararı, 2026-11-25).
    Saklama süreleri koda girdi: kullanım satırı 90 gün, geri bildirim bir yıl. **Ayrı sayfalar (kullanıcının kararı,
    2026-11-25):** sitenin ana gizlilik ve şartlar sayfalarına dokunulmaz (eklentilerin dizin başvurularında
    gösterildiler; sohbetin verisi oraya girerse eklentinin özelliği sanılabilir). Sohbetin kendi sayfaları servisin
    içinde, girişsiz: `/sohbet/gizlilik`, `/sohbet/sartlar`, `/sohbet/en/privacy`, `/sohbet/en/terms`
    (`sohbet_assets/{gizlilik,sartlar,en-privacy,en-terms}.html`, `sohbet_hesap.DOCS`, tarih `POLICY_DATE`); hesap
    sayfaları ve sohbetin alt satırı bunlara bağlanır. Sohbet kendi alan adına taşınınca sayfalar da onunla gider. İlk
    taslak (`docs/s12-gizlilik-taslak.md`) kaldırıldı. Kullanıcı okudu, onayladı; **yayında** (2026-11-25,
    `deploy.sh --code`, araç çıktısında 0 fark, `yayin-20261125-190324`).
  - S12.7 **Deneme ayı:** başlangıç tarihi açılışta yazılır. Ölçüler: kayıtlı ve etkin kullanıcı, günlük soru, soru başı
    gerçek maliyet, atıf denetiminin geçme oranı, 👍/👎 (not isteğe bağlı, kullanıcının onayıyla saklanır). Haftalık
    rapor; ay sonunda sürdürme kararı (eşiği açılıştan önce kullanıcıyla yazılır). Duyuru yok (kullanıcının kararı,
    2026-11-25: adres bilinmiyor, bilen kullanır); Yenilikler yazısı S13'te. **Deploy ve açılış (kullanıcının kararı,
    2026-11-25):** testler ve 29 soru geçince deploy kullanıcıya sormadan yapılır (adres duyurulmadığı için açılış
    sayılmaz; telefon görünümü önce Chrome'da telefon genişliğinde denenir); kullanıcı kendi telefonunda baştan sona
    dener, onaylarsa deneme ayı o gün başlar. **Başarı ölçütü (kullanıcının kararı, 2026-11-25):** ay içinde en az
    10 ayrı hesap açılıp sohbet ederse ve genel olarak olumsuz geri bildirim yoksa (kullanıcıya söylenen ya da çok
    sayıda 👎) başarılı sayılır. 👍/👎 ölçüt değil, yan bilgidir; "etkin kullanıcı" ölçüt değildir.
    **Deploy edildi (2026-11-25, `scripts/deploy.sh --code`, araç çıktısında 0 fark, `yayin-20261125-164823`):**
    `https://risalemcp.com/sohbet/` (Caddy: tamponsuz, sıkıştırmasız, `noindex`), servis `risale-sohbet` (127.0.0.1:8010,
    model Haiku 5.5 medium), `.env`'e sohbet anahtarları (deploy artık `--code`'da da anahtar satırlarını yazar), ntfy
    konusu `data/sohbet-ntfy` (sunucuda; adı kullanıcıya verildi). Sunucuda hesapsız deneme (`sohbet sor`) geçti, 12 sn,
    0,002 $. Gizlilik ve şartlar (S12.6) onaylanıp yayımlandı. **Kullanıcı telefonda
    baştan sona denedi ve onayladı; deneme ayı başladı: 2026-11-25 – 2026-12-25.** ntfy konusuna telefonda abone oldu.
    Haftalık rapor sunucuda `sohbet usage` ve `sohbet geri-bildirim --days 7` ile; ay sonunda başarı ölçütüne göre
    sürdürme kararı, sonra S13.

**E6.1. Elmalılı'nın kaynak adayları** (bitti, 2026-11-23).
Adaylar: (A) archive.org `ElmaliliKuranTefsiri`: 114 sûre
PDF'i, "Mürşit 3.2"den (2015), sadeleştirilmemiş Latin harfli metin, Eser Neşriyat 1979 (3. baskı) sayfa işaretleri
("Sh:»152"), âyet grubu → "Meali Şerifi" → âyet numaralı izah; telif notu yok, lisans alanı boş; Arapça eski bir
yazı tipinin (`Arapca3`) glif kodlarıyla, çözülmesi gerekir (Kur'ân alıntılarıyla eşleme tablosu çıkarılabilir;
denenmedi). (B) islamilimleri.com "Elmalılı - Orijinal": aynı metin HTML'de, Arapçası "........" ile silinmiş;
telif notu yok. (C) Türkiye Yazma Eserler Kurumu'nun tenkitli neşri (Köksal, Kaya; ekitap.yek.gov.tr PDF'leri,
Fikriyat da dağıtıyor): en iyi metin (Unicode Arapça, 1935 baskısının sayfaları), ama "Her hakkı mahfuzdur": kurala
göre alınmaz, ancak izin istenirse. Elenenler: archive.org'daki öbür takımlar (Azim, Yenda: sadeleştirilmiş;
"(original)" kopyası kaldırılmış), kuranikerim.com (sadeleştirilmiş, kapalı), acikkuran ve kuran.gen.tr (yalnız
meal), Osmanlıca 1935 taramaları (metin değil).
Kurum'un şartları: ticari olmayan kullanıma izin veren yazılı bir hüküm bulunamadı. Bulunanlar:
PDF künyesi "izni olmaksızın tümüyle veya kısmen, hiçbir yolla ve hiçbir ortamda yayımlanamaz ve çoğaltılamaz";
e-kitap sitesinin alt bilgisi "Tüm Hakları Saklıdır"; PDF'leri açan duyuru (yek.gov.tr, n_id=114) "filigranlı pdf
… şahsî bilgisayarlara", amaç okuma ve referans; Çeviri ve Yayım Yönetmeliği elektronik yayını "sadece okunabilmesi
amacıyla" diye tanımlar, hazırlayanlar çoğaltma ve umuma iletim haklarını Başkanlığa devreder, Başkanlık üçüncü
kişilere kullandırabilir. Kullanıcının bildiği izin (ticari değilse ve metin başka yerde kendi adımıza
yayımlanmazsa) yazılı değilse yazılı teyit gerekir.
Kullanıcının elinde belge yok: teyit e-postası (`docs/yek-izin-epostasi.md`, Çeviri ve Yayım Daire Başkanlığı'na) gönderildi
(2026-11-23; "Bekleyen"). Kullanıcının kararı (2026-11-23): ekleme (E6.2) Aralık'taki tefsir kurulumunda B3 ile kalır;
koddan bakıldı: eser eklemek D5'i etkilemez (kuyruk taslak sunucusundaki kendi kopyasını okur, `taslak-sunucu.sh veri`
elle yeniler; yeni eser var olan kimlikleri değiştirmez), ama bağlar, vektörler ve deploy bir kez yapılsın diye
birlikte. Kaynak: izin gelirse C, gelmezse A (Arapçanın çözülmesi ayrı iş).

**S11. Site yazılarını web'de düzenlemek** (bitti ve yayında, 2026-11-23; kullanıcının kararları: birinci yol, yani
aslı taslak süresince sunucuda, yayımlama yerelde; yalnız kendisi düzenler; Markdown yeter; telefona da uysun. Aynı
gün önce masanın girişine Okumalar › Yazı taslakları kondu, `liste.json`):
- **Sunucu** (`yazilar.py`, giriş servisinin içinde; `/taslak/api/yazi`): her "Kaydet" `data/yazilar.db`'de yeni
  sürümdür (silinmez); sürüm başladığı depo metninin özetini (`taban`) taşır. Düzenleyici web sürümünü ya da depodaki
  dosyayı açar; depo web düzeltmeleri sürerken başka türlü değiştiyse çakışma uyarısı, iki metin, seçim. Yalnız taslak
  yazı; yetki `yazilar izin <e-posta>` (sunucuda risale kullanıcısıyla). Görünüş sitedeki programla
  (`site-uret.py preview_html`; `parse_post` metinden okur).
- **Düzenleyici** (`scripts/yazi-duzenle.html` → önizleme klasöründe `duzenle.html`): solda Markdown, sağda görünüş
  (yazdıkça, 0,7 sn sonra), Kaydet ve Ctrl+S, sürüm listesinden geri dönme, kaydedilmemiş metin tarayıcıda yedek,
  sayfadan çıkarken uyarı; 900 pikselin altında "Metin | Görünüş" sekmeleri, 16 piksel yazı (telefon yakınlaştırmasın).
- **Yerel** (`site-uret.py cek`): SSH ile `yazilar disa`; yerel dosya web sürümlerinin tabanı ya da onlardan biriyse
  ileri sarar ve commit eder, değilse `<ad>.web.md` yazıp durur. `yayinla`, `zamanla` ve zamanlı yayın (`zamanli`) önce
  bunu yapar; sunucuya ulaşılamazsa durur (zamanlı yayın masaüstüne haber verir).
- Testler `tests/test_yazilar.py` (yetki, sürümler, depo yetişince taban, çakışma, yayımlanmış ve kötü adlar,
  görünüş). Yerelde tarayıcıyla denendi (geniş ve 390 piksel).

**A4. Lügat** (bitti ve yayında, 2026-11-23; kullanıcının kararları 2026-11-22 ve 2026-11-23: atıf "risaleoku.com
lügatı", kaynağı risaleoku'ya sorulmaz; platformda bütün Türkçe metinde; yayın ve Yenilikler taslağı izni):
- **Kaynak:** risaleoku kataloğunun `dictionary`/`tr` kaydı, sürüm 41, 62 dosya (harf başına `x.txt` "madde=anlam",
  `x_f.txt` "madde=çeşitler:bayrak"). Tahmin edilen 14 bin değil **39.155 madde** (≈24 bini tamlama). 48 madde iki kez
  yazılmış (aynı anlam bir kez tutulur), 8 madde anlamsız ("imam-ı ömer="), bayrak 1 olan 30 kısa madde ("as", "âl")
  yalnız kendisi olarak eşlenir (bizim yorumumuz). Tek başına "hakikat" lügatta yok (yalnız tamlamaları var).
- **Eşleme** (`lugat.py`): anahtar `search_words`; bulunmazsa son kelimeden Türkçe ekler atılır (yumuşama, düşen
  ünlü). İlk ölçümde yanlışlar çıktı ve kurallar sıkılaştı: kesme işareti ve ş/s farkı anahtarda yok sayıldığı için
  "bir" → bi'r (kuyu), "şu" → şu', "sen" → şe'n, "kurtuluşu" → kürdî, "esrarımı" → eşrar, "bütün" → bu'd. Çözüm:
  harf biçimi (`Form`: ş ç ğ ö ü ve kesmelerin yeri) tutmayan madde eşlenmez; yalnız "n"/"m" eki atılmaz ("olan",
  "benim"); atılan ek ş/ö taşımaz; metindeki kesmeden sonrası ektir ("Kur’ân’ın" → Kur'ân); sesteş Türkçe kelimeler
  `STOP` ("dahi" dâhî değildir). Son ölçüm (3.000 cümle, 46 bin kelime): %26 tam, %20 ek atılarak, %2 çeşit
  yazılıştan; bulunamayanların başı "ve, bu, gibi, bir" gibi Türkçe kelimeler. Rapor `data/interim/lugat/olcum.md`.
- **Araç:** `lookup_word(words)` (en çok 30), talimata `LUGAT_INSTRUCTIONS` (nâşirin lügatı; anlamı kendi sözüyle ver,
  adını an, Kaynaklar'a koyma). Uçtan uca deneme (`claude -p`, genel profil, "haşr-i cismanî ne demek?"): model
  lügate iki kez baktı, lügatın adını ve "Bediüzzaman'ın sözü değildir" notunu verdi, alıntılar `cite`'tan geçti.
- **Platform:** `oku-veri.py` her birim için `veri/<birim>.lugat.json` (birim 88: 1.575 anahtar, 1.026 madde,
  ≈175 KB; ilk dokunuşta yüklenir). Dokunulan kelimeyi kapsayan en uzun tamlama metinde belirtilir, kutuda madde ve
  anlam; "Lügat" düğmesi kapatır; karşılama sayfasına bir madde. Masa (`/taslak/ayet.html`) dışarıda kaldı.
- **Site:** belgelerde araç satırı (Türkçe, İngilizce), Risale sayfalarında kaynak, dört proje talimatına bir satır
  (ChatGPT kullanıcıları eklentiyi yenilemeli; Yenilikler taslağı söyler).

**S10. Davet altyapısı ve okuma platformu** (bitti ve yayında, 2026-11-23; kullanıcının kararları 2026-11-22 ve
2026-11-23: kaldığı yer sunucuda, hesaba bağlı; Notlarım Word dosyası olarak, çünkü okuyucular bilgisayarla haşir neşir
olmayabilir; "yalnız siz görürsünüz" ifadesi; eski notlar ar-ge kaydı olarak ayrı; taslak sunucusuna giden dışa
aktarım defter notlarını vermez; deploy ve canlı deneme izni):
- **Hesap ve davet** (`site_auth.py`): `davet <e-posta> [--masa] [--name]` tek kullanımlık bağlantı verir
  (`https://risalemcp.com/oku/davet/<jeton>`, 7 gün, yalnız özeti saklanır, yenisi eskisini bozar); hesap yoksa açılır,
  varsa parolası yenilenir (oturumları kapanır, kapsamı değişmez). Okuyucu parolasını kendisi koyar (en az 10 karakter),
  girmiş olur. `davetler` bekleyenleri listeler. `add-user` varsayılanı artık `oku` (`--masa` açıkça). Caddy
  `/oku/davet/*`'i girişsiz servise verir (`no-referrer`). Girişsiz `/oku/` isteği girişten sonra `/oku/`'ya döner
  (önceden Caddy'nin iç yolu `/taslak/oku/`).
- **Kişisel defter** (`masa.py`, `notlar.kapsam`): platformdan yazılan not `defter`dir: herkes (yönetici de) yalnız
  kendi notunu görür, yazan düzenler (`PUT /taslak/api/not/<id>`) ve gerçekten siler (`DELETE`; geçmişi de), tür ve
  durum yok, dışa aktarmaya ve `notlarla`ya girmez, hesap silinince (`remove-user`) silinir. Notta birimin adı
  (`etiket`) ve paragrafın ilk sözleri (`baglam`) durur. S10'dan önceki notlar `arge` (silinmez kuralı, durumları,
  dışa aktarım onlarındır); masa onları `?arge=1` ile görür (`d1-masa-sablon.html`). Notlarım: `GET /taslak/api/defter`,
  Word dosyası `defter.docx` (`docx_yaz.py`; yeni bağımlılık yok, düz XML; Word, LibreOffice ve Google Dokümanlar açar).
- **Platform** (`scripts/oku-app.html`): paragraf altında yalnız "✎ Not ekle" (atıf ve bağlantı kalktı); not açılınca
  paragrafın adresi adres çubuğuna yazılır; telefonda düğmeye dokununca kaybolan seçim saklanır; not kartında düzenle ve
  satır içi onaylı sil; ilk girişte karşılama (`#/~hosgeldin`: taslak, tefsir değildir; not nasıl bırakılır; ne
  saklanır; kopyalama), Notlarım (`#/~notlarim`), giriş sayfası `#/~giris`; kopyalanan metnin sonuna damga ("— Risale
  MCP okuma platformu, Bakara 2:40, taslak sürüm 1, <paragrafın adresi>. Yapay zekâ taslağıdır; tefsir değildir.";
  taslak dışı yerde birimin adresi ve "Bu sayfadaki taslaklar yapay zekânındır"); kaldığı yer (`/taslak/api/yer`,
  birime girince ve kaydırınca) ve `/oku/` boş adresle açılınca oraya gider. Telefonda başlıkta "geniş" ve "Usul"
  gizli (taşıyordu).
- **Notlar metnin içinde** (kullanıcının geri dönüşü ve kararları, aynı gün): işaretlenen söz çok açık sarı zeminle
  işaretlenir, sonunda (kelime bölünmesin diye kelimenin sonunda) ✎ durur; ✎'ye ya da sarı alana dokununca not
  paragrafın altında açılır ve kapanır, sarı alan bir an koyulaşır. Açılışta notlar kapalı; "Notlar (n)" düğmesi hepsini
  açar ve kapar. Aynı söze yazılan notlar tek ✎ altında (✎2), kesişen işaretlerin ortak kısmı daha koyu. Seçimsiz not:
  paragrafın sonunda ✎. Söz bu sürümde yoksa not açık durur, "bu sürümde bulunamadı" der; söz gizli kısımdaysa (Arapça
  kapalı) ✎ paragrafın sonunda. Seçici artık boşluksuz metinle saklanır ve aranır (önü ve ardıyla, aynı söz birden çok
  geçerse doğrusu); ✎ kopyalanan metne girmez; seçim yaparken sarı alana dokunmak notu açmaz. Paragraf değişirse
  notun görünmemesi açığı PLANLAR "Sonra"da.
- **Açık davet** (kullanıcının kararı, aynı gün: okuyucuya önce e-postasını sormak gerekmesin; e-posta doğrulaması
  gerekmez, çünkü e-posta yalnız giriş adıdır ve doğrulama sitenin e-posta göndermesini isterdi): `davet --acik
  [--not "Ahmet Hoca"]` adressiz bağlantı verir, okuyucu e-postasını ve parolasını yazar. Yalnız yeni hesap açar:
  adresin hesabı varsa reddeder (başkasının hesabı ele geçirilmesin), parola yenileme adresli bağlantıyla kalır.
  Yöneticinin notu (`label`) hesaba geçer, `users` ve `davetler` gösterir, `set-label` değiştirir. Bağlantı aynı anda iki
  kez gönderilirse ikincisi işlemez. Gizlilik politikasına iki cümle (doğrulanmayan adres, yöneticinin notu).
- **Gizlilik politikası** (Türkçe, İngilizce, 23 Kasım 2026): eski metin "notlar sunucuya gönderilmez" diyordu (S7'den
  beri yanlıştı); yeni metin davet, saklananlar, kaldığı yer ve defter notlarını anlatır.
- **Deneme:** 27 yeni ya da değişen test; yerelde tarayıcıda (masaüstü ve 390 px) davet → karşılama → not → düzenle →
  sil → kopyalama → Notlarım → dönüş; canlıda uydurma bir hesapla curl ile baştan sona (davet, tek kullanım, kapsam,
  karşılama, yer, not, Word, ar-ge kapalı, silme), sonra hesap silindi. Canlıda tarayıcıyla girişi kullanıcı yapar
  (model canlı sitede parola girmez).
- **Taslak sunucusu:** kuyruk her birimden sonra `/oku/index.html`'i ve masa kabuğunu kendi kodundan kurar; yeni kod
  `taslak-sunucu.sh gonder` ile `~/kod-bekleyen`'e kondu, sıradaki birimin başında geçer. Arada eski kodla biten birim
  eski uygulamayı geri koyarsa yerelden yeniden gönderildi.
- **Bulunan açık (S7'den beri):** `deploy.sh --code` yereldeki `data/interim/oku-masa/`'yı (21 Kasım kopyası) `/taslak/`'a
  gönderiyordu: 21 Kasım'dan beri her deploy masanın girişini, panosunu, birim listesini, deneyler defterini ve bazı
  `masa-veri` dosyalarını eskisiyle eziyordu (bugünkü iki deploy dahil). Taslak sunucusunun kendi kopyasından geri
  yüklendi; `deploy.sh` artık platformu ve masayı göndermez (kuyruk gönderir), `data/d1/masa`'yı `-u` ile gönderir;
  yerelde `oku-veri.py --gonder` yalnız platformu gönderir.

**Küçük açıklar B4, B7, B8 (2026-11-21, kullanıcının onayı: "önerdiğin sıraya başla"; B2 ve B5 aynı gün kapandı):**
- **B4 Mecmua eşlemesi:** Nutuk'ta "üç elmas kılıç"ın "Birincisi"nin altındaki iki kelimelik "İttihad-ı millî...",
  ikinci geçişte (`_fill_between`) Divan-ı Harb'in uzun "Yaşasın Şerîat-ı Garrâ! … Yaşasın ittihâd-ı millî! …"
  paragrafına bağlanmıştı (kısa satır komşu paragrafta kelimesi kelimesine geçince bağlanıyordu). Kural
  (`mecmua._drop_lone_parts`): paragrafın yarısından küçük parça ancak paragrafın başı ya da sonuysa ("Elcevab:",
  "Üçüncüsü:", paragrafı bitiren Arapça) ya da yanındaki mecmua paragrafı aynı paragrafa eşlenmişse kalır. İlk
  sürüm (yalnız komşu şartı) 43 paragrafı çözüyordu, çoğu doğru etiket eşlemesiydi; baş ve son şartıyla 3'e indi:
  Nutuk (asıl hata), Fihrist `lemalar/lema-21/p003` (üç satırlık âyetin ortası, okurken iki kez görünüyordu) ve
  Tılsımlar `dal-05/meyve-05/p028` (Câmî'nin Farsça satırı uzun paragrafın tamamını gösteriyordu). Kimlik değişikliği:
  1 silinen, 26 metni değişen, 4 eklenen cümle (`data/manifest/genel/changes/`), kullanıcının onayıyla kabul.
- **B7 Bitişik yazılan kelimeler:** ölçüm: `"âhir zaman"` 1 / bitişik 31, `"her şey"` 15 / 289, `"hiç bir"` 20 /
  1.625, `"bu gün"` 3 / 168. Tırnaklı ifadenin boşlukla ayrılmış tek kelimeleri bitişik yazılışlarıyla da aranır
  (`search.joined_forms`, en çok 4 kelime, Arapça hariç); `NEAR(…)` içinde her birleşim ayrı NEAR. Bulunan eski
  hata: `NEAR` içinde Arapça kelime (önekli biçimlerin OR grubu) FTS5 sözdizimi hatası veriyordu; NEAR içinde düz
  biçim. `search` aracının açıklamasına bir cümle, yalnız Risale sunucusunda (`SEARCH_JOINED_HELP`).
- **B8 Delâil'in dipnot rakamları:** 4.507 cümlenin 1.173'ünde 1.414 işaret ("الأولى2،"); aramada kelimeyi bozuyordu
  ("الأولى" bulunmuyordu; `nazm` 174 → 178 sonuç), `cite`'ta rakamsız alıntı tutmuyordu. Ayrıştırıcıda
  (`klasik_openiti._line`) metinden ayrılır, sayfa sonları kaydırılır, sayısı `notes`'ta; kimlikler ve basılı
  sayfalar aynı. Esrâr'da 1. Kalan tek bitişik rakam bir âyet adresi (`[الأنبياء100 - 101]`), dokunulmadı.
- Vektörler: değişen bölümlerin 3.929 cümlesi (0,19 M token); `export-public` genel ve klasik. Testler
  `tests/test_kucuk_aciklar.py`, `tests/test_search.py`.

**D5'in plan metni** (bitti, 2026-11-21, kullanıcının kararı: "sistem artık tamamen kuruldu, arka planda sunucuda
Bakara sûresi yazılmaya devam ediyor"; `PLANLAR.md` "Sıradaki"nden değiştirilmeden taşındı; D5.2 ve maliyet raporu
"Sonra" › "D5'ten kalanlar"a, istem adayı "Fikirler"e geçti).

**D5. Asıl iş: Bakara 34–286** (eski D1.8; 2026-11-20, kullanıcının kararı: D5 yalnız Bakara, Kur'ân'ın geri kalanı "Sonra"da). Tek adım değil, küçük adımlar; D15'ten çıkan hatla (2026-11-17).
- **D5.0 Üretim hazırlığı** (D11'in kalanı, kullanıcının kararları 2026-11-17 ve 2026-11-18; 2026-11-19'da alt adımlara
  bölündü, kullanıcının kararı: eski "D5.0 (n)" göndermeleri D5.0.n diye okunur). **D5'te birim başına insan onayı
  yoktur** (kullanıcı, 2026-11-19: bütün Kur'ân'ın taslağı birinin onayına sunulmak için değil, okunmak için): kalite
  makineden gelir.
  **D5'te okuma** (kullanıcının kararı, 2026-11-21: "D5 ve S7'nin ortak amacı taslakları insanlarla buluşturmak …
  okumalar ar-ge için taslağı geliştirmek için yok muydu?"): okumalar yalnız ar-ge içindir (hattı geliştirmek, bir
  sürümü sınamak), onay değildir. Bu yüzden (1) kuyruk okuma görevi açmaz, "her 20 birimden biri" okuma listesi
  kalktı; alarmlar ar-ge bilgisi olarak Panoda ve durum sayfasında durur, görev açmaz; (2) okuma görevleri (S7.2)
  yalnız deneyler için, elle açılır (kabul 30, ileride bir istem değişikliği, belki ehil okuması); (3) D5.1'de
  okuma yok (kabul 30 zaten D5 koşullarında: önceki birimin taslağını görür, kendi İşârât'ı gizli); 34'ü kuyruk
  yazarken durum Panodan izlenir; (4) D5.2 bir kez yapılır (30'un kapsamadığı tek risk: Risale'si az birimler), okuma
  yerine göz atmak yetebilir. Yanlışı görüp not etmek okuyucuların işi (S7.4); bir notu düzeltmeye vermek elle
  (S7 (f)).
  - **D5.0.1 Kuyruk** (eski D11.4): birimleri sırayla yazdırmak, kullanım sınırına takılınca sıfırlanmayı bekleyip
    sürmek, pencere başına sığan işi ölçmek. Sıra önerisi: önce Risale-i Nur'un bağ kurduğu âyetler (D5.2'nin çekincesiyle).
    **Kullanım sınırına karşı koruma (yapıldı, 2026-11-19, kullanıcının isteği: "5 saatlik limitin dolması sık … büyük bir
    problem"):** bütün `claude -p` çağrıları `d1-prova.claude_p`'den geçer: çağrıdan önce Haiku yoklaması pencerenin
    doluluğunu öğrenir (`rate_limit_event`), eşiğin üstündeyse (taslak %75, eleştirmen ve ölçüler %85) sıfırlanmaya
    kadar bekler; çağrı yine takılırsa (`usage_limit_reached`) döküm `basarisiz/`'e alınır, beklenir, yeniden yapılır
    (en çok 4 deneme); yedi günlük pencere %98 doluysa durur. Ölçü (21–22): taslak pencerenin ≈%18'ini, İşârât
    karşılaştırması ≈%7'sini, kapalı eleştirmen ≈%12'sini yiyor.
    **Arka plan işleri (yapıldı, 2026-11-19):** `scripts/d1-arka.sh` (`systemd --user`, terminal ve oturumdan bağımsız,
    uyku engellenir; `baslat`, `liste`, `log`, `bekle`, `yeniden`, `durdur`), koşturucu `scripts/d1-arka-is.sh` (iş
    bitince `data/d1` commit ve push, masaüstü bildirimi). Yarıda kalan iş `yeniden` ile aynı komuttan sürer; adımlar
    biteni atlar, taslak yazdırma `d1-hat.py yazdir … --yoksa` ile (o sürümün taslağı varsa yazmaz).
    **Sonraya** (kullanıcının kararı, 2026-11-19; zamanı gelince): (a) **iş başına maliyet tavanı** (ör. "bu iş 15 $'ı
    aşarsa dur"; sınır koruması bekletir ama durdurmaz; D5'te kuyruk günlerce dönerken önemli); (b) **telefona
    bildirim** (masaüstü bildirimi yalnız bilgisayar başında işe yarar; iki yol: bir bildirim servisi (ör. ntfy; iş
    adı ve "bitti" dışarı gider, taslak gitmez) ya da kendi sunucumuzda kurulan bildirim servisi (dışarıya hiçbir şey
    çıkmaz); D5 sunucuya taşınınca daha anlamlı).
    **Sunucuya taşıma: karar verildi** (kullanıcı, 2026-11-20): bilgisayar bir ay açık kalmasın; D5'in yazdırması
    sunucuda döner (ayrıntı aşağıda "Bilgisayardan bağımsız çalışma"). **Bakara bu planla**
    (kaba hesap, 2026-11-20): haftalık pencere %40 dolu, 23 Kasım'da sıfırlanır; 11 Aralık'a kadar ≈4,5 haftalık kota
    (bu haftanın kalanı, üç hafta, bir ücretsiz sıfırlama); D5 birimi haftalığın ≈%1,5–3'ü: 160–270 birim, gereken
    154; dar ama mümkün. Şartlar: D5.0 bir haftada biter, iş kesintisiz döner, öbür kullanım az, ücretsiz sıfırlama sona
    saklanır. Taslaklar sırayla yazılır (D5.0.5: her birim önceki birimin taslağını bekler). Kesin hesap D5.1'den sonra.
    **Asıl ürün altyapı; hesap ve kapsam** (kullanıcının değerlendirmesi, 2026-11-20): işin bu kadar uzun ve maliyetli
    olacağı hesaba katılmamıştı; önemli olan hazır bir altyapı (hat, kalite kapısı, bölme, kuyruk, birim başına bilinen
    maliyet), biri destek olursa o parayla işin yapılabilmesi. Kaba ölçü (D15.2, 26–27): bir ar-ge birimi 18,9 $ liste
    fiyatı, 5 saatlik pencerenin ≈%25'i, haftalığın ≈%2'si, 56 dk. D5 birimi tahmini ≈13–16 $ (taslak, kapalı, nisbet,
    düzeltme, izah), haftalığın ≈%1,5–3'ü: tek abonelikle haftada ≈35–60 birim; Bakara (153 birim) ≈3–5 hafta
    (API'de ≈2.000–2.500 $), bütün Kur'ân (≈3.000–3.800 birim, tahmin) ≈1–2 yıl (API'de ≈40–60 bin $). Darboğaz saat
    değil kota. Kotayı düşürme adayları (D5.0'da sınanır): hafif işler (nisbet, izah) Sonnet'e, düzeltme yalnız yüksek
    öncelikli bulguda, kapalı eleştirmen yalnız işaretlenen paragraflara, taslakta düşünme "orta". **Kararlar
    (kullanıcı kabul etti, 2026-11-20):** (a) kapsam ve hesap kararı D5.1 ve D5.2'den sonra, gerçek D5 zincirinin
    ölçülen birim başı kotası ve maliyetiyle; (b) **sûre başına maliyet raporu** (destekçiye "şu kadar para, şu kadar
    sûre"); (c) **hesap ayrımı:** iş kişisel hesaptan ayrılacak; iki yol: ayrı abonelik (ucuz; tüketici şartlarına
    bakılmalı: kişinin ikinci hesabı ve aboneliğin sunucuda toplu işte kullanımı) ya da API hesabı (Console;
    kullandıkça öde, harcama sınırı, fatura ve kullanım raporu, kota yok; Batch ve önbellek indirimleri hattın bir
    kısmının yeniden yazılmasını ister); (d) **hat hesaptan bağımsız:** abonelik ya da API anahtarı tek ayarla
    değişir; API'de sınır korumasının yerini iş başına harcama tavanı alır. D5.1 ve D5.2 bugünkü hesapla.
    **Bilgisayardan bağımsız çalışma** (kullanıcı kabul etti, 2026-11-19; karar yeri gelince): D5'te birimler günlerce
    sürer; iş sunucuda döner. Parçalar: `claude setup-token` (aboneliğin uzun ömürlü giriş anahtarı, tarayıcısız;
    kullanım aynı pencereden düşer, `claude_p`'nin koruması orada da çalışır); genel ve hadis veritabanları, Kur'ân,
    vektörler sunucuya (deploy betiğinin uzantısı); `data/d1` sunucuda her adımda commit ve push, yerelde `git pull`;
    okuma sayfaları sunucudan doğrudan `/taslak/`'a. **Kuruldu (2026-11-20, kullanıcının seçimi "A": tefsir
    makinesi; yük ≈0, 5 GB boş bellek):** ayrı kullanıcı `taslak`, `scripts/taslak-sunucu.sh` (CLAUDE.md "Taslak hattı
    ve kullanım sınırı"); veri sunucudan sunucuya (yayındaki kopyalar yereldekiyle aynı, `ozet`; evden yükleme ≈15
    KB/s, kullanılmaz); özel depoya yazma izinli deploy anahtarı eklendi; işler Nice=10. **Kalan:** kullanıcının
    `giris`'i (aboneliğin anahtarı), sunucuda ilk gerçek model çağrısı (yoklama ve bir taslak), okuma sayfalarının
    sunucudan gönderilmesi (bugün yerelden `taslak-gonder.sh`).
    **Tek komutla birim hattı** (kullanıcı kabul etti, 2026-11-19): bugün bir birim on küsur komut (kurulum, taslak,
    eşleştirme, eleştirmenler, kör A/B, okuma sayfası); tek komuta bağlanır.
  - **D5.0.2 Uzunluk hedefi:** kapandı, gerek yok (h9'da hedef kalktı, D14.6; derslerin şişmesi D15'te izleniyor).
  - **D5.0.3 İzah katmanı** (günümüz Türkçesiyle, `d1-hat.py izah`; izahları birleştirme "Sonra"da). Okuma platformunda
    (S7) geniş okuyucu için önem kazandı.
  - **D5.0.4 Birim bölmesi** (bekliyor, 2026-11-19, kullanıcının kararı: D15 sürerken yan iş zorladı, yeri gelince
    devam): kullanıcının kararı: önce İşârât'ın mantığı, sonra bütün
  Kur'ân. `scripts/d1-bolme.py`; veriler `data/d1/bolme/`. (a) Müfessirlerin grupları: Râzî Bakara 1–33'te İşârât'ın
  21 sınırının hepsini verir (3 fazla, temsil ve kıssa içinde), Suyûtî 19/21; Râzî'yle Bakara 34–286 ≈211 birim (D5.0
  (7)'deki ≈140 tahmininden fazla). (b) Müellifin her geçişteki sözü (Opus okuması, alıntılar denetlendi,
  `gecisler.md`): ölçüt müellifin kendisinde: atıf cümlede «الاتحاد في المقصد», kıssada «التناسب في الغرض»
  (`isaratul-icaz-arabi/sure-i-bakara/8/c001`); bağ cümle seviyesindeyse birlikte (ikinci vecih), garaz seviyesindeyse
  sınır (birinci vecih). (c) Kural `docs/d1/bolme-kurali.md`: b1'den b4'e dört tur işlenebilirlik sınaması (İşârât'ı
  görmeyen model, yalnız kuralla; kuralsız kol 17–19/21); **b4 üç koşuda üçünde 21/21, fazla yok** (≈3 $). Çekince: b4
  bu 32 geçişe uydurulmuş, genelleme kanıtı değil. **Kullanıcı b4'ü onayladı (2026-11-19)**; Bakara 34–286 b4 ile
  bölündü (≈50 âyetlik parça, üç koşu, çoğunluk; ≈7 $): 157 birim, 253 geçişin 230'unda oybirliği. Koşuların en çok
  ayrıldığı soru «ثم» ile gelen âyetti; **kullanıcının kararı (2026-11-19): önceki üyenin devamı** (b5; «ثم»li üç parça
  yeniden koştu, ≈4 $): **153 birim** (86'sı tek âyetli, en büyüğü 5), oybirliği olmayan 20, Râzî'den ayrılan 80
  (çoğunda biz birleştiriyoruz). İnceleme listesi `data/d1/bolme/bakara/bolme.md`; b4 hâli `bakara/b4/`. Sonra bütün
  Kur'ân; birim kimlikleri kalıcı adres olur.
    **Bakara kesinleşti (2026-11-20):** kullanıcı 20 geçişi okudu (`d1-bolme.py inceleme`, sayfa `bolme-bakara.html`);
    19'unda koşuların çoğunluğuyla aynı, 73|74'te "sınır" (74 uzun, yeni bir misal getiriyor: "72–74 tek başına
    incelendiğinde 74'ün kendine has nükteleri kaçırılabilir"): kural b6 (5. kural genişledi). **Bakara 176 birim**
    (1–33 İşârât'ın 22 birimi, 34–286 154 birim), kimlik âyet aralığı (`34`, `35-37`…): `data/d1/bolme/bakara/birimler.json`
    (kalıcı adres). Kararlar `bakara/karar/`. **Kalan:** bütün Kur'ân (b6 ile; kısa sûreler ve ahkâm için kuralın
    uzatması ayrıca konuşulur); sırası gelince.
  - **D5.0.5 Önceki birim:** birinci vecih için İşârât'ın önceki birimi yerine önceki birimin taslağı; D15.3'te 28'de
    sınanır (26–27'nin h9 taslağı).
  - **D5.0.6 Kalite kapısı: denetle, düzelt, yayımla** (2026-11-19'da yeniden tarif: insan onayı olmadığı için kör
    aletler insanı yönlendirmek için değil otomatik düzeltme için): nisbet denetçisi (D14.5b), kapalı eleştirmen (tek
    çağrı), düzeltme turu (D12.1: kapalı notlarla düzeltme işe yaradı ama uzattı; sınanmalı), mekanik denetimler ve
    **biçim denetimi** (her Arapça paragrafın tercümesi hemen arkasında mı; D15.1'de taslak tercümeyi topluca verdi;
    yazımdan hemen sonra çalışır, kullanıcı kabul etti 2026-11-19).
    Ayar verisi D15'ten (D15.1: kapalı İşârât'sız görülebileni kaçırmıyor, nisbet onu tamamlıyor).
    **İlk sınama (2026-11-20, 26–27 ve 28'in h9 taslakları, istem d2):** ilk ölçüm geçersizdi (düzeltmeyi uygulayan kod
    `###` alt başlıklarını sayıyordu, değişiklikler komşu paragrafa iniyordu; 28'de 51'in 47'si; onarıldı `7e0a5e5`,
    D12'nin düzeltmeleri etkilenmemiş, taslaklar aynı model çıktısından yeniden kuruldu, hatalılar `hatali-capa/`).
    Doğru kurulumla: nisbet hatası 26–27'de 11/71 → 7/96, 28'de 2/25 → 6/54; **eski hataların hepsi düzeldi, kalan
    hataların hepsi düzeltmenin eklediği yeni kaynaklardan ya da yeniden yazdığı paragraflardan** (26–27: 7'si de yeni
    kaynak; 28: 3 yeni kaynak, 2 değişen paragraf, 1 eskiden kalan). İşârât karşılaştırmasının hükmü ikisinde de
    değişmedi (düzeltmeyle), "eksik" notları azalmadı (12 → 12, 7 → 10). Arapça %10,4 ve %12,8 uzadı (sınır %10).
    Maliyet birim başına ≈6–7 $ (kapalı 2,3, nisbet 1, düzeltme 2,6–3,4). **Öneri (kullanıcının kararını bekliyor):**
    d3: düzeltme yeni kaynak eklemez, yalnız düzeltir, daraltır, siler; eksik nükte notları düzeltmeye girmez (okuma
    sayfasında not olarak durur); değişen paragraflara ucuz bir nisbet geçişi.
    **d3 kabul edildi ve sınandı (2026-11-21):** nisbet hatası 26–27'de 11/71 → **3/79** (ikinci tura not çıkmadı;
    kalan üçü düzeltmenin dokunmadığı sözlerde), 28'de 2/25 → 2/37 → ikinci turdan sonra **0/37**; Arapça %9,3 ve %6,6
    uzadı (sınırın içinde); İşârât karşılaştırmasında "kaynak" notları 26–27'de 3 → 0, hüküm ikisinde de "düzeltmeyle"
    (beklenen: kapı nükte eklemez). Yazar 14 ve 9 notu gerekçesiyle reddetti. Maliyet birim başına ≈6–7,5 $ (kapalı
    2,3, nisbet 1, düzeltme 2,2–2,9, ikinci nisbet 0,6, gerekirse ikinci tur 1,2). **Kapı d3 ile hatta girer.**
  - **D5.0.7 Maliyet:** taslak ≈4,5–5,5 $, konu ve tablo ≈0,3 $, nisbet ≈1 $, kapalı ≈3 $, düzeltme (ölçülecek);
    Bakara'nın kalanı **154 birim** (b6, kesin), bütün Kur'ân ≈3.400 birim tahmini (bölmeden sonra güncellenir).
  - **D5.0.8 Soru kalıpları listesinin bütün İşârât'tan yeniden kuruluşu:** gerek kalmadı (2026-11-20: hat h9,
    liste ve Tarama yalnız h10'daydı). Yerine D15'in açık sorusu: edatın ve kaydın taalluku (bkz. D15 "Hat h9").
  - **D5.0.9 Kabul birimi 30:** D5.0'ın değişiklikleri (D5.0.4–D5.0.8) bitince hattın son sınaması; 30 hiçbir denemeye
    ve listeye girmez.
- **D5.1'den önce hepsi** (kullanıcının kararı, 2026-11-21: "D5.1'de Bakara'nın tamamı yazdırılırken durum nasıl
  olacak, onu görmek istiyorum"; D5.1 üretimin aynısı olmalı). Sıra: (a) h12 ✓ (`4393a54`); (b) **D5 kipi**: birimler
  `bolme/bakara/birimler.json`'dan, prova veritabanı yok (genel veritabanlarına bağ), sızıntı testi yok, önceki birim
  İşârât'sa (34'ün öncesi 31–33) İşârât, değilse önceki birimin son taslağı (D5.0.5), Ek 3b'nin garaz özetleri İşârât'ın
  birimlerinden ve D5'te yazılmış taslaklardan (her birimden sonra bir özet); (c) **tek komutla birim** (`d1-birim.py`):
  istem, taslak, kapı d3 (kapalı, nisbet, düzeltme, ikinci tur), garaz özeti, izah (D5.0.3), D5 okuma sayfası
  (taslak, dersler, kapının düzelttikleri, eksik notları; İşârât yok), birim kaydı (son taslak, maliyet, süre);
  (d) **kuyruk**: Bakara sırasıyla, kesintide kaldığı birimden, sunucuda `d1-arka.sh` ile; sayfalar sunucudan siteye;
  (e) **telefona bildirim ve harcama tavanı** (D5.0.1'in "sonra"sı); (f) **kabul birimi 30** sunucuda, h12 ve h9 kör A/B
  (kullanıcı 3 yeri okur: birinci vecih, bir taalluk yeri, Risale dersi; kartlar içeriğe göre seçilir, iki taraf
  gönderilmeden okunur); h9 mı h12 mi orada belli olur. Sonra D5.1 (Bakara 34), D5.2.
  **Hepsi yapıldı (2026-11-21).** Kabul 30'un sonucu (kullanıcının kararı): okuma 3 yerde eşit; ölçüler h9 lehine
  (h12 %39 pahalı, %19 uzun, nisbet hatası daha çok, dersinde damga hatası; İşârât karşılaştırması ve envanter eşit) →
  **D5 istemi h9** (`D5_SURUM`, varsayılan h9); "bu kadar okuma yeter" (h12 denemesi kapandı). **Kaynak
  tercümesi D5'in adımı** (kullanıcının kararı): her birimden sonra taslağın andığı tefsir ve klasik yerler çevrilir
  (`kaynak-tercume.py`, Sonnet, 3 paralel; birim başına ≈0,4–0,5 $, birimin ≈%3'ü), `D5_TERCUME=0` ile atlanır.
- **Büyük işin kolaylıkları** (kullanıcı kabul etti, 2026-11-21; D5.1'den önce; model çağrısız): (1) her birimden
  sonra `data/d1` commit ve push (kuyruk tek uzun iş); (2) kuyruk sunucunun açılışında başlayan, düşünce yeniden kalkan
  hizmet (`d1-kuyruk`); (3) **haftalık pencere koruması: %90** (kullanıcının eşiği; geçince durur, sıfırlanınca sürer,
  telefona haber); (4) kalite alarmları (kapıdan sonra kalan nisbet hatası, eksik vecih, Arapça uzunluk aykırı, Risale
  dersi yok, kapı notların çoğunu reddetti, izah eksik): kuyruk durmaz, alarm birime yazılır, telefona düşer (görev açmaz);
  (5) durum sayfası `/taslak/d5.html` (birimler, bağlantılar, alarmlar, maliyet, haftalık kota, bitiş tahmini) ve
  günlük özet bildirimi; (6) geçici hatada bir kez yeniden deneme; (7) kod güncellemesi yalnız birimler arasında
  (sunucuda bekleyen kod, sıradaki birimin başında geçer); (8) **kolay durdurma ve sürdürme** (kullanıcı: "önümüzdeki
  haftalarda sık kullanabilirim"): `scripts/taslak-sunucu.sh dur | devam | hemen-dur | durum` ya da telefondan Claude'a
  söylemek; `dur` birimi bitirip durur, `hemen-dur` ortada keser (sürdürünce biten adımlar atlanır). Okuma listesi
  2026-11-21'de kalktı ("D5'te okuma").
- **D5'in başlangıç sırası** (kullanıcı kabul etti, 2026-11-20): (1) Bakara bölmesinin 20 geçişi (D5.0.4); (2) kalite
  kapısı D15'in taslakları üzerinde, İşârât doğru cevap olarak (D5.0.6); (3) **h9'a bir iyileştirme turu** (h11;
  kullanıcının kararı: yapılacak; adaylar D15 raporundan: birinci vechin genişliği, ders seçiminde isabet ölçüsü,
  taalluk sorusu; saklı birim 29'da h9'a karşı); (4) tek komutla birim hattı (D5.0.1); (5) kabul birimi 30 (D5.0.9);
  (6) D5.1, D5.2. İzah (D5.0.3) S7 ile.
- **h11'in tanımı** (kullanıcı kabul etti, 2026-11-20): (a) **birinci vechin genişliği:** kaynak dosyasına sûrenin
  şimdiye kadarki birimlerinin kısa garaz özetleri (İşârât'tan; D5'te taslaklardan) ve sonraki 3–5 âyetin metni;
  istemde birinci vecih için "önceki bahislere, sonraki âyetlere ve Kur'ân'ın bütününe uzanan hatları say"; (b)
  **ders seçimi:** zorunlu ders başlığının isabeti en güçlü tek bölümden değil ilk birkaç bölümün toplamından (28'de
  haşir konusu: Onuncu Söz 19, öbürleri 17, 15; Risale'nin en geniş işlediği konu tek bölümde 25'i bulamadığı için
  ders açılmadı); (c) **taalluk:** istemde ikinci ve üçüncü vecih için üç soru (edat, kayıt ya da cümle neye bağlı;
  zâhiren ne beklenirdi; neden bu geldi; bağ için söylenmemiş bir şey varsa takdiri), geliştirme birimlerinden iki
  kısa İşârât örneğiyle; h10'daki gibi tablo yok (zorlama). Sınama: saklı birim 29'da h9'a karşı (kör A/B ve
  kullanıcının okuması).
- D5.1 Bakara 34, kuyruğun ilk birimi; okuma yok (2026-11-21; önceden "okumayı kullanıcı yapar", 2026-11-20), durum
  Panodan. **Kapsam yalnız 34** (kullanıcının kararı, 2026-11-21: "okumaya sabırsızlanıyorum"; 35–40 sonra).
  **Bitti (2026-11-21):** 38 dk, ≈12,1 $ kullanım değeri, haftalık kota %57 → %59; kapı 25 not (20 karşılandı, 5
  reddedildi), ikinci tur 5 not (hepsi reddedildi), son taslak 3. Alarm "kapıdan sonra nisbet 6/56" büyük ölçüde
  denetçinin hatası: kaynağın bağlamı baştan 4.000 harfte kesiliyordu, Ebüssuûd'un uzun önceki cümleleri atfedilen
  cümleyi dışarıda bırakıyordu (5 yanlış "kaynakta yok"; yazar beşini alıntıyla reddetti); kesim artık atfedilen
  cümlenin etrafından (`d1-nisbet.clip`, `f1aac75`). Kullanıcı 34'ü okuyor ("şu ana kadar gayet iyi"); sunuşa dair
  eleştirileri S7e–S7g oldu.
- **D5.2 Risale'si az iki birim, kuyruk büyümeden önce** (kullanıcının kararı, 2026-11-19; 2026-11-21: göz atmak
  yetebilir, bir kez; birimler sırayla yazıldığı için kıssa 40'ta erken gelir (kuyruk 40'tan sonra durur), ahkâm
  178'den sonra, geldiğinde): bir kıssa (İsrâiloğulları,
  40–74) ve bir ahkâm birimi (178–283) okunur. Sebep: D15'in saklı birimlerinin hepsi Risale'ce zengin (Risale'deki
  doğrudan alıntı 21–22'de 30, 26–27'de 14, 28'de 7); Bakara 34–283'te âyetlerin ≈%78'inde doğrudan alıntı yok (34–39:
  6'da 5, 40–74: 35'te 26, 178–283: 106'da 86; konu üzerinden gelen yerler sayılmadı). h10'un kazancı büyük ölçüde
  Risale dersinden; kuyruk "önce Risale'nin bağ kurduğu âyetler" sırasıyla başlarsa düşüş geç görülür.
- **İstem adayı** (D5.1'in okumasından, kullanıcı kabul etti, 2026-11-21; şimdi değil; S7 bitince buraya taşındı):
  "kelime mânâsında tek müfessire dayanma": taslak bir kelimenin mânâsını bir müfessirden alıp kendi sözü gibi
  kullanıyor, öbürlerini tartmıyor (34'te «kâne» yalnız Ebüssuûd'dan). Aday kural: bir kelimenin mânâsını bir
  müfessirden alırken öbürlerinin o kelimede ne dediğine bak, ayrılıyorlarsa söyle. Yeni istem sürümü ve deneme ister
  (h9 kararı bozulmaz); kapı ve nisbet bunu yakalamaz (atfın doğruluğuna bakarlar, tercihin tartılmasına değil). Usul
  sayfasında sınır olarak yazılı. Bkz. "Fikirler" › "Taslak usulünün hedeflere göre değişmesi".

**S8 ve S9'un plan metni** (bitti, 2026-11-21, kullanıcının kararı: "S8 ve S9 kapanır"; `PLANLAR.md` "Sıradaki"nden
değiştirilmeden taşındı).

**S8. Sonuç yazısı** (kullanıcı kabul etti, 2026-11-21): taslak işinin cevabı tek ve kalıcı bir yazıda: "Yapay
zekâ İşârât'ın mislini yazabilir mi?" Usul (hat, kapı, ölçüler), Bakara 1–33'teki İşârât karşılaştırmasının sonuçları
(yapabildikleri: garaz, omurga, Risale dersi; yapamadıkları: takdir zincirleri, taalluk, temsil ve îcâz, birinci vechin
genişliği, tartma), okuma turlarının kararları, örnekler (34'te «kâne», Risale dersi), maliyet. Şimdi
`KAYIT.md`'ye, deneyler defterine ve usul sayfasına dağınık; ehil okuyucu taslaklardan önce bunu okur. Yeri sitede
(yenilikler ya da platformun usul sayfasının genişi), kullanıcıyla kararlaştırılır.
**Taslak yazıldı (2026-11-21):** `docs/s8-sonuc-yazisi.md`. Kaynakları yazının sonundaki "Kayıtlar"da (yayımlanmaz).
Toplarken çıkan yeni sayı: İşârât karşılaştırması saklı beş birimin on iki taslağının on ikisinde bütün için
"düzeltmeyle" dedi (45 bölümün 8'i "yeterli", hiç "yetersiz" yok). **İki sürüm** (kullanıcının kararı, 2026-11-21): (1) **iç sürüm:** `docs/s8-sonuc-yazisi.md` bugünkü hâliyle
kalır (okuma platformunu, kayıtları ve iç ayrıntıyı taşır); (2) **site sürümü:** S9'un "Çalışmalar" kısmında
yayımlanmak üzere ayrı yazılır: okuma platformundan açıkça bahsetmez (platform davetle; "Bundan sonra"daki platform
anlatımı ve okuyucu notu çıkar, yerine genel bir cümle), siteye uygun (programcı ayrıntısı, sürüm adları (h9, d3),
dosya yolları ve "Kayıtlar" yok; S9'un iskeletine göre: kısa cevap kutusu, sınırlar, kaynaklar). Yer: S9.
Okuyucunun cümlesi (kullanıcının kararı, 2026-11-21; "ehil değil" yerine): "Okumaları projeyi yürüten kişi yaptı;
tefsir ve belâgat alanında uzman değildir, bilmediğini kaynaktan araştırdı ya da ehline sordu. Bu alanların
uzmanlarının okuması henüz yok." 

**S9. Sitede "Çalışmalar" kısmı** (kullanıcının fikri ve kararları, 2026-11-21): Yenilikler'den ayrı, blog yazısı
tarzında bir kısım; projenin ne denediğini ve ne öğrendiğini anlatan uzun, kaynaklı yazılar. Ad **"Çalışmalar"**
(kullanıcı kabul etti). Yenilikler'den farkı: Yenilikler eklentide ne değiştiğini kısa, örnek soruyla, eklentiyi
kullanan herkese anlatır; Çalışmalar ehil ve tefsirle ilgilenen okuyucu için uzun, sayılı ve kaynaklıdır, tarihli
ama "son gözden geçirme" tarihiyle güncellenebilir. Bir çalışma yayımlanınca Yenilikler'e kısa bir duyuru düşer ve
yazıya bağlanır.
- **İskelet (her yazıda):** başlık, tarih, son gözden geçirme, okuma süresi; başta **"Kısa cevap"** kutusu; gövde;
  **"Sınırlar"** kısmı (zorunlu); **Kaynaklar** (Risale ve İşârât alıntıları sitenin atıf biçimiyle); isteğe bağlı PDF
  ve "Bu yazıya atıf" satırı; yapay zekâ taslağından alıntı varsa damga.
- **Teknik:** `scripts/site-uret.py`'nin yolu: yazılar `docs/calismalar/<tarih>-<ad>.md` (üst bilgi Yenilikler'deki
  gibi, ek olarak `gozden_gecirme`), çıktı `site/calismalar/<ad>.html` ve `site/calismalar.html`; menüye
  "Çalışmalar"; Open Graph, RSS, site haritası aynı yoldan. Markdown çevirisi genişler: tablo, sağdan sola Arapça
  alıntı (sitenin Naskh yazı tipiyle), "Kısa cevap" kutusu. CSS ya da JS değişirse `ASSET_VERSION`.
- **Taslak, önizleme, yayın** (kullanıcının isteği ve kararı, 2026-11-21: "yayından önce benim son düzenlemeleri
  yapıp yayınlayabileceğim bir yapı"; Yenilikler için de): (a) yazının üst bilgisinde `durum: taslak | yayinda`;
  taslak herkese açık listeye, RSS'e, site haritasına, ana sayfa şeridine girmez, `site/`'a yazılmaz; (b) **önizleme**
  girişli kısımda (`/taslak/onizleme/`, masa hesabıyla; telefonda da), sitedeki görünüşüyle; yerelde de bakılabilir;
  (c) **yayınlama tek komut:** durum `yayinda`, tarih o gün, site üretilir, bağlantılar ve paylaşım resmi denetlenir,
  gönderilir; Çalışmalar yazısıysa Yenilikler'in kısa duyurusu taslak olarak hazırlanır, o da kullanıcının onayıyla
  yayımlanır. Düzenleme Markdown dosyasında (kullanıcı kendisi ya da önizlemeyi okurken söyler, Claude işler); her
  değişiklik git'te. Tarayıcıda düzenleme kurulmaz (hesap, kaydetme, çakışma; kazancı az).
- **İlk yazılar:** (1) **İşârât'ın usulü, son sürümüyle herkese açık** (kullanıcının kararı): bugün `/isarat-usul/`
  yalnız bağlantıyla paylaşılıyor, `noindex`; sitedeki kopya `docs/d1/usul-ozeti.md`'nin son hâlinden eski (site
  2026-11-16 08.54, özet 21.28): `scripts/d1-okur.py` son özetten yeniden üretir (HTML ve PDF), `noindex` kalkar,
  menüde ve site haritasında Çalışmalar'ın yazısı olarak durur; eski adresler (`/isarat-usul/`, `/taslak/isarat-usulu.*`)
  yeni yere yönlenir ya da sayfa yerinde kalıp listeye bağlanır (yapılırken seçilir; paylaşılmış bağlantılar
  kırılmaz). Alıntılar `scripts/d1-usul-denetim.py` ile yeniden denetlenir. (2) **S8'in site sürümü** (bkz. S8).
- **Sonraki adaylar** (karar yok): "Müellifin sözünden birim bölmek" (bölme kuralı), "Neden atıf birimi cümle"
  (MCP'nin kaynağa bağlılık tasarımı).
- **İngilizce sonra** (kullanıcının kararı). Deploy `scripts/deploy.sh --code` (site); araç çıktısı değişmez.
- **Yapılanlar (2026-11-21):** `scripts/site-uret.py` iki türlü (Yenilikler, Çalışmalar), taslak, önizleme (`onizle`
  yerelde; deploy `/taslak/onizleme/`'ye), `yayinla` (geçici bir yazıyla sınandı: ad ve tarih o gün, duyuru taslağı,
  menü), Markdown'da kutu, tablo, çizgi, başlık kimlikleri ve içindekiler, Arapça işareti; sitenin Naskh yazı tipi
  (`site/fonts/naskh.woff2`, OFL; `?v=12`); menüde "Çalışmalar" ilk yazı yayımlanınca görünür; testler
  `tests/test_site_uret.py`. İşârât'ın usulü son özetten yeniden üretildi (148 alıntı denetimden geçti; 2.7
  Muhâkemât eklendi, okur betiği artık İşârât dışı kimlikleri de çözer). İki taslak bekliyor: `docs/calismalar/
  2026-11-21-isarat-usulu.md` (`adres: /isarat-usul/`) ve `2026-11-21-isarat-misli.md` (S8'in site sürümü).
  **Yayında (2026-11-21, kullanıcının onayıyla, `yayin-20261121-181953`, araç çıktısında fark yok):** site,
  stil `?v=12`, yeni usul sayfası (yayına kadar `noindex`), önizleme `/taslak/onizleme/` (girişli).
  **İşârât'ın usulü yayında** (2026-11-21, kullanıcının onayı: "sayfa uygun"; Çalışmalar'ın ilk yazısı, menüde
  Çalışmalar açıldı, `noindex` kalktı, site haritasında; `yayin-20261121-182932`). Yeniliklere duyurusu taslak
  (`docs/yenilikler/2026-11-21-isarat-usulu.md`, "Yeni bölüm: Çalışmalar…"). **S8'in site sürümü kısaltıldı**
  (kullanıcı: "gereğinden fazla ayrıntılı ve uzun … yalnız insanları ilgilendiren kısımları"; 2.192 → 695 kelime:
  ölçüler tablosu, yolun adımları, sayıların çoğu, maliyet ve okuma çağrısı çıktı; ayrıntılı hâli git geçmişinde ve iç
  sürümde `docs/s8-sonuc-yazisi.md`). Kullanıcının okumasından (2026-11-21): Yenilikler duyurusu yayında; S8'den
  "Bir şey daha öğrendik" paragrafı ve Bakara 34 örneği çıktı (551 kelime, alıntısız); **S8 2026-11-24'te kendiliğinden
  yayımlanacak** (kullanıcının isteği: "hemen yayınlama, 3 gün sonra"). Zamanlı yayın kuruldu: `yayin_tarihi`,
  `site-uret.py zamanla|zamanli`, `systemd --user` zamanlayıcısı `site-zamanli.timer` (her sabah 09.00), yalnız site
  gönderen `deploy.sh --site`; `yayinla` artık türüyle de (`yenilikler/ad`; aynı ad iki türde olabiliyor).
  **Kalan:** 24 Kasım'da S8'in yayımlandığına bakmak (commit edilir, push kullanıcıda).

**S7. Okuma platformu ve ar-ge masası (2026-11-21, kullanıcı yokken; kullanıcının onayı ve deploy izni):**
- **Masanın girişi** (`scripts/masa-giris.py`, `34873a6`): `/taslak/` = Pano · Okumalar · Birimler; kabuk +
  `pano.json`, okumalar canlı API'den; D5 kuyruğu her birimden sonra yeniler. **Okuma mantığı** (kullanıcının
  kararı): okumalar yalnız ar-ge, onay değil; "her 20 birimden biri" listesi ve kendiliğinden görev açma düştü
  (`2d68ab3`); D5.1'de okuma yok; D5.2 bir kez, göz atmak yeter.
- **Okuma platformu `/oku/` ve masanın birim görünümü** (`3b8716d`, `e1c7af0`, ders/arama eki): tek uygulama
  (`oku-app.html`), veri `oku-veri.py` (yayın dosyasından; İşârât 1–33, Risale'deki yerler `find_ayah` bağlarından,
  13 müfessir isteğe bağlı dosyada, kaynak adı ve bağlantısı her atıfta). Hesap kapsamı `masa`/`oku` (`site_auth.py`;
  çerez `/`; `oku` masaya ve okuma görevlerine giremez, yalnız kendi notunu görür); Caddy `/oku/` →
  `/var/www/ozel/taslak/oku/` (D5 sunucusunun kısıtlı anahtarı oraya yazabilsin); `/var/www/ozel/taslak` setgid
  (sunucudan gelen dosyalar `root` grubuyla Caddy'ye kapalı kalacaktı). Yayın: Arapça–Türkçe eşleme `d1-yz.pairs`'e
  geçti (önceki "son Arapça" eşlemesi kayıyordu), ders başlıkları `ust_baslik`; ar-ge birimleri v1 → v2. Yazı tipi
  Noto Naskh Arabic (OFL, `scripts/oku-fonts/`). Masa: bütün taslaklar, yan yana, kapı ve kapalı eleştirmen (her
  düzeltme ayrı; "kısmen" = karşılandı, bir kısmı reddedildi), nisbet, notların hayatı.
- **Okuyucu notundan düzeltme** (S7 (f)): `d1-birim.py notlarla <birim> [--deneme]`; d3 kuralları, karşılanan not
  "işlendi" (makine ucu `/taslak/api/not-durum`), reddedilen açık kalır. Henüz gerçek notla çalıştırılmadı.
- **Deneyler defteri** (`scripts/deneyler.py`, `00e728a`): 38 istem sürümü (`docs/d1/*-istemi.md`), 14 okuma turu
  (kollar, kör A/B, İşârât karşılaştırması, okuyucu kararları sabit numarayla, KAYIT kaydı), aşamalar D11–D15, alet
  ayarı (kör A/B ile okuyucu 9 turun 6'sında aynı taslak), kayma (garaz özetleri, birinci vecih), arama (bütün
  taslaklar ve okuma gerekçeleri).
- **S7b (2026-11-21, kullanıcının eleştirileri):** (1) masa ekranın tamamı; platformda ölçülü metin sütunu, sağda
  kaynak yan sütunu, "geniş" düğmesi; (2) Kur'ân paneli her ekranda açılıp kapanır, hatırlanır; (3) kaynaklı işaretler
  mavi, numarasız etiketler turuncu; bulunan hata: `[dil; 35]` biçimindeki atıflar tıklanmıyordu (30'un h12 son
  taslağında 19 atıf); (4) masanın birim sayfası eski âyet masası oldu, genişletildi (Kur'ân paneli, 6 yan, Kalite
  kapısı, Nisbet ve Okuyucu notları yanları, lafız süzgeciyle; D5 ve envantersiz birimlerde de kurulur); `birim.html`
  emekli. Kapı yanında her düzeltme denemesi ayrı, "kısmen" = karşılandı ama bir kısmı reddedildi.
- **S7c (2026-11-21):** masa sadeleşti (kör kip, tur bağlantıları ve D7–D9'un bütün işaretleme araçları kalktı; üst
  satır ☰ · birim · + yan · Dil; kör okuması sürerse yalnız uyarı), her yanda içindekiler ağacı (her müfessir, her
  taslağın eleştirileri ayrı yan; lafız sayıları; bölüm atlama), D5'te kelime sayıları taslaktan. İşârât eşlemesi:
  program envanterle %77 (±1 cümle %88), model 3 birimde 163/164 → kullanıcının kararıyla model, 37 bölüm (≈7 $).
  Kaynak tercümesi: ilk koşu sıralı ≈2 saat sürdü; 3 paralel çağrı ve orta düşünmeyle yeniden. Kabul 30'un okuması:
  3 yerde eşit, karar h9; iki kart tekrarı benim kart kurma hatamdı (`d1-tur.dedupe`). D5.1 (yalnız 34) başladı;
  kuyruğun ilk koşusunda `data/d1/d5/` yokken günlük özet hatası, düzeltildi.
- **D5.1 Bakara 34 (2026-11-21):** kuyrukla, h9; 38 dk, ≈12,1 $, haftalık %2; son taslak 3; alarm nisbet 6/56. Kuyruğun
  ilk koşusunda `data/d1/d5/` yoktu (günlük özet), ikinci koşuda bekleyen kod `systemd` yeniden deneme beklerken
  `devam` takıldı (`restart --no-block` ile). Masada S7c2 (katmanlar bugünkü hatta göre) ve S7d (tek kabuk, bütün âyetler,
  Fâtiha 7 birim, dört büyük düğme); giriş ve deneyler defteri iki makinede yazılıp çakıştığı için git'ten çıktı.
- **S7e Türk hattı (2026-11-21):** kullanıcının kararı: Kur'ân metni masada, platformda ve D5 sayfalarında Türk hattıyla
  (varsayılan), Medine seçilebilir. Kaynak risaleoku'nun Kur'ân'ı (`kuran_turk.py`; 6236 âyet, iskelet denetimi, 3 imlâ
  farkı 21:88, 63:10, 72:16). Masanın kelime düğmeleri iskelet konumlarıyla Türk hattının kelimelerine eşlendi (293/293
  âyet; bitişik yazılan "ذُوفَضْلٍ" düğme sınırından bölünür). Aynı gün: Türkçe metnin içindeki Arapça Kur'ân işaretleri
  (U+06DF) boş kutu çıkıyordu; Türkçe yazı tipi listelerine sitenin Naskh'ı yedek olarak eklendi.
- **S7f Alıntının cümlesi (2026-11-21):** kullanıcının sorusu (Bakara 34: «تولّد أنانية إبليس فيما بين الملائكة» altındaki
  "İblis'in enâniyetinin melâike arasında tevellüdü." neden orada?): taslak İşârât'ın cümlesinden yüklemsiz bir parça
  alıntılamış, altına da modelin tercümesi konmuştu. Kararı: platformda ve masada İşârât alıntısının Türkçesi eşlemeden
  Abdülmecid Nursî tercümesi; parça alıntıda "kaynaktaki cümlenin tamamı" (`scripts/alinti.py`; yalnız sunuş).
- **S7g Etiketler (2026-11-21):** kullanıcının önerisi: her paragrafın başındaki "Yapay zekâ tercümesi" ve izahın
  "yapay zekâ izahı" etiketi kalktı (platform ve masa); damga sayfa başında ve platformun üst çubuğunda her zaman
  ("yapay zekâ taslağı · tefsir değildir"; ekran görüntüsüne de girer). Kalanlar: alıntı, alıntının tercümesi (yapay zekâ
  ya da Abdülmecid Nursî), kaynakların Türkçesi; kopyalanan atıf satırı ve indirilen dosyalar kendi damgasını taşır.
- **S7h Alıntının kaynağı (2026-11-21):** kullanıcının bulgusu: Arapça gizliyken müfessir alıntısının yalnız yapay zekâ
  tercümesi kalıyordu, alıntı kutusunda değildi ve kaynağı belli değildi (numara Arapçadaydı). Platformda alıntı ve
  Türkçesi tek kutuda, başında kaynağın adı ve tıklanır numarası ("Alıntı: İrşâdü'l-Akli's-Selîm [30] · yapay zekâ
  tercümesi"); masada blok başlığında kaynak. Aynı gün: tam masa kurulumu sunucuda bitti ama son adımda yerelin gönderme
  betiği (yerel anahtar) kullanıldığı için platform gönderilmedi; kabuk kurulumun başında yazıldığından S7g'siz kaldı;
  ikisi elle düzeltildi.
- **D5.1'in okuması (kullanıcı, 2026-11-21):** "Genel olarak nazım nükteleri, daha öncekiler gibi, yerinde." Sınır:
  «وَكَانَ مِنَ الْكَافِرِينَ»'da «kâne»nin mânâsı kayıtsız şartsız Ebüssuûd'dan alındı (iki vecih, nisbeti doğru; tartma
  yok, öbür müfessirlere bakılmadı); yeniden yazdırmak çözmez. Güçlü yan: "Risale-i Nur'dan ders çok çok iyi" (âyetin
  Risale'de doğrudan bağı yok; dersi anlamsal aramayla buldu: D5.2'nin çekincesine karşı iyi işaret). Sonuç: usul
  sayfasına sınır satırı, istem adayı plana; 34'ün yayını düzeltilmiş nisbet denetçisiyle v2 (eski hükümler
  `nisbet-taslak-2.eski-kesik.*`); kuyruk 35–40 (`taslak-sunucu.sh devam 40`, yeni: o birim bitince durur).
- Denendi: `node` ile her birim ve sekme çizildi (176/176), tarayıcıda yerel deneme sunucusunda not, kaynak kutusu,
  ders, arama, kesintisiz okuma; canlıda girişsiz istekler girişe yönleniyor, API 401. **Canlıda girişle denenmedi.**

**S7'nin plan metni** (bitti, 2026-11-21, kullanıcının kararı: "S7 bitti"; `PLANLAR.md` "Sıradaki"nden değiştirilmeden
taşındı; açık kalanları `PLANLAR.md` "Sonra" › "Okuma platformu ve ar-ge masasının açıkları", istem adayı D5'te).

**S7. Okuma platformu ve ar-ge masası** (kullanıcının fikri 2026-11-18; vizyon 2026-11-19, kullanıcının kararları;
bekliyor, yeri gelince: D15 sürerken yan iş açılmaz). İki ayrı şey:
- **Okuma platformu (yeni):** D5'in sonucu, yani Kur'ân'ın taslakları, birinin onaylaması için değil, insanların
  okuyacağı, yapay zekânın neyi yapıp neyi yapamadığını göreceği, feyizleneceği bir yer. **Şimdilik basit ve temel:**
  solda Kur'ân paneli (sûre, âyet, birim); birim sayfasında âyet ve meal, taslak (Türkçe önde, Arapça açılır), izah
  katmanı (D5.0.3), atıfa tıklayınca kaynağın kendi metni (kaynağa bağlılığın okuyucuya görünen yüzü), her sayfada
  "yapay zekâ taslağıdır, tefsir değildir" damgası. Bakara 1–33 vitrin olabilir: önce müellifin sözü (İşârât), yanında
  İşârât'ı görmeden yazılmış taslak. Teknik: tek uygulama, birim verisi ayrı dosyalarda, istek üzerine (`review_ui`
  gibi). **Erişim girişli ve yalnız davetle** (kullanıcının kararı); ileride herkese açılırsa herkes hesap açabilir
  (o zaman izinler yeniden gözden geçirilir: taslaklar e-Risale, müfessirler ve Vakıf mealinden alıntı taşır).
  **Hangi taslakların yayımlanacağı** (hepsi mi, kapıdan geçenler mi) vakti gelince kararlaştırılır. **Heyetin
  kullanımı** ileride ayrı ve büyük bir iş (düzenleme altyapısı, ayrıntılı özellikler; dondurulan heyet akışına
  dokunur); bugünden yalnız kalıcı birim kimlikleri ve taslakların sürümlü saklanması gözetilir.
- **Ar-ge masası (bugünkü, güncellenecek):** iç araç olarak kalır; D5'e göre güncellenmesi gerekir (İşârât ve
  envanter olmayan birimlerde kör aletlerin notları, tercümeyi topluca veren taslaklarda eşleştirme (`Y.pairs`),
  birim başına büyük sayfa yerine istek üzerine veri). 2026-11-19'da önerilen "önce buraya bak", durum ve okuma
  işaretleri dilimi D5'te insan onayı olmayacağı için düştü.
- **Özellikler** (kullanıcı kabul etti, 2026-11-19; sıra zamanı gelince belirlenir):
  - İkisinde de: **atıfa tıklayınca kaynak yerinde açılır** (Risale'nin, müfessirin, klasik eserin o cümlesi
    paragrafın altında; yan seçmeden); **Arapça ile tercümesi paragraf paragraf hizalı**, isteğe bağlı üçüncü satırda
    izah (D5.0.3; platformda Türkçe ve izah önde, Arapça açılır; masada önce `Y.pairs` düzelmeli); **ders başlığından
    Risale'deki genişine tek tık**; **bütün taslaklarda arama** (platformda konu araması, masada tutarlılık: aynı nükte
    iki birimde çelişiyor mu).
  - Okuma platformunda: **sûre boyunca kesintisiz okuma kipi** (masada da birimler arası tekrar ve kopukluk denetimi
    için); **âyetin Risale'deki yerleri** müellifin kendi sözüyle (âyet ilişkileri, `find_ayah`; Risale'nin eksen
    oluşu okuyucuya böyle görünür); **"bu taslak nasıl yazıldı" künyesi** (hat sürümü, model, tarih, kaynaklar, geçtiği
    denetimler; birinci gayenin dürüstlük kısmı); **kalıcı bağlantı** (birime ve paragrafa doğrudan adres; ileride
    heyetin notları buna bağlanır); **müfessirler paneli** (aynı âyette on üç müfessirin birimi, Arapça, kapalı başlık);
    **davetli okuyucunun kısa notu** ("bu paragrafta sorun var"; sunucuda veri tutar).
  - Ar-ge masasında: **pano** (kuyruk, pencere başına birim, harcama, aletlerin işaret oranları; Risale'si az
    birimlerdeki düşüşü erken yakalamak için; platformda en çok tek satırlık ilerleme); **bir birimin taslakları
    arasında fark** (yeniden yazma ya da düzeltme gelince; D12.2'nin fark kartları); **okuma sonuçlarının sunucuda
    toplanması** (`/taslak/` hesabıyla, dışa aktarma adımı kalkar; heyet akışından ayrı, tek okuyucu için).

- **S7'nin yönü** (kullanıcı kabul etti, 2026-11-21; "ekleyecek çok şey çıkar"): (1) **durum sayfası ar-ge masasının
  girişi** (pano); okuma platformunda yalnız tek satırlık ilerleme. (2) **Eleştiriler ve nisbet:** ar-ge masasında
  hepsi ham hâliyle (kapalı eleştirmenin notları, nisbet hükümleri, kabul ve ret gerekçeleri, düzeltme farkı,
  alarmlar); okuma platformunda ham not yok (eleştirmen de yapay zekâ, isabeti %83; iç dil), sonuçları var: atıfın
  yanında işaret (kapının düzeltemediği kuşkulu atıf "kaynağın dediğini aşıyor olabilir"), "bu taslak nasıl yazıldı"
  künyesi (notlar, düzeltilen, reddedilen, geçtiği denetimler), "eleştirmenin gördüğü ama taslağa eklenmeyenler"
  (eksik notları, "yapay zekâ eleştirmeninin notu, denetlenmedi" diye). (3) **Katkıya açık platformun zemini:**
  kalıcı adresler (birim âyet aralığı; paragraf yayımlanınca değişmeyen kimlik alır, sıra numarası değil); değişmeyen
  sürümler (yayımlanan sürüm dondurulur, silinmez; not sürüme ve işaretlediği söze (önü ve ardıyla) bağlanır, yeni
  sürümde söz duruyorsa taşınır; web'in not alma usulü, W3C Web Annotation gibi); kim, ne, hangi sıfatla (müellif,
  müfessir, yapay zekâ, okuyucu, ileride ehil; not silinmez, geri çekilir; davet, hesap, rol: okuyucu → katkıcı →
  ehil); tek veri biçimi, iki görünüm (birim başına yayın dosyası; masa ve platform ondan çizilir; notlar ana
  makinede `/taslak/` hesaplarıyla, dışa aktarılabilir). Dondurulan heyet akışı (2026-11-09) açılmaz, yalnız zemini
  kurulur. Ekler: telefona göre tasarım; harekeli Arapça için tam yazı tipi kendi sitemizden (Google Fonts yok);
  ar-ge'de kayma görünümü (ardışık birimlerin garaz özetleri, birinci vecihlerin bağları); D5 S7'yi beklemez (kimlikler
  değişmeyen taslaklardan sonradan üretilir). D5 okuma sayfası (`d1-d5-sayfa.py`) yeni platforma taşınır.
  **Ar-ge masasının ekleri** (kullanıcı kabul etti, 2026-11-21): (a) **okuma görevleri** (2026-11-21: yalnız deneyler için, elle açılır; bkz. D5 "D5'te okuma") (kullanıcının fikri: "benim
  veya ehil birinin yapması gereken okumalar ve gönderdiği notlar otomatikleşmeli"; dağınık okuma sayfaları toplanır):
  okumalar kutusu (atanmış okumalar, yer sayısı, süre, durum, sekmede bekleyen sayısı), yazdıkça sunucuya kayıt
  (dışa aktarma kalkar; telefonda yarım, bilgisayarda devam), bitince haber ve taslak deposuna kendiliğinden, okuyucu
  hesabına bağlı (ad yayımlanmaz, sabit numara), kör okumada taraflar karar gönderilene kadar sunucuda saklı;
  (b) **deneyler defteri**: her deneme bir kayıt (ne sınandı, kollar, maliyet, makinelerin ölçüleri, okuyucunun
  kararları, verilen karar); **şimdiye kadarki bütün sürümler de yazılır** (kullanıcının isteği: istem h1–h12,
  düzeltme d1–d3, eleştirmen ve ölçü sürümleri, D11–D15 ve D5.0'ın denemeleri; `docs/d1/*-istemi.md` "Sürümler",
  KAYIT.md, `data/d1/provalar/*`), bundan sonrakiler de; (c) **alet ayarı**: okuyucunun kararlarıyla makinelerin
  (kör eleştirmen, İşârât karşılaştırması, kapalı eleştirmen) örtüşmesi, okuma biriktikçe; (d) **notun hayatı**: açık
  → işlendi → kapandı, işleyen sürüme bağlı, silinmez; (e) **arama**: bütün taslaklarda ve notlarda (tutarlılık).
  Arayüz: Pano · Okumalar (n) · Birimler · Deneyler · Arama; telefonda da. Zemin: `/taslak/` girişinin servisinin
  (`site_auth.py`) yanında küçük bir veritabanı (okumalar, notlar, deneyler, kararlar), her gece taslak deposuna kopya.
  (f) **okuyucu notundan düzeltme** (kullanıcı kabul etti, 2026-11-21): bir okumada bulunan hata, kapının notları gibi
  düzeltmeye verilebilir; yalnız okuyucunun istediği birimde, elle başlatılır ("notlarımla düzelt"), kuyruk
  kendiliğinden yapmaz. Yazar her notu karşılar ya da gerekçesiyle reddeder (kapı d3'ün kuralları: yeni kaynak yok);
  yeni sürüm açılır, eski silinmez, fark masada. Sonraki birimler eski sürümü görerek yazılmış kalır (geri sarılmaz).
  ≈1–3 $ bir tur.
  **Yapılanlar (2026-11-21):** S7.1 yayın dosyası (`scripts/d1-yayin.py`, `2846310`: değişmez sürümler
  `data/d1/yayin/bakara/<birim>/v<k>.json`, içerikten paragraf kimliği, sahiplik, kalan kuşkulu atıflar, kapı özeti,
  eksik notları, kaynak metinleri; her D5 biriminden sonra). S7.2'nin zemini (`9ab73f8`, ana makinede): masa servisi
  `src/risale_mcp/masa.py` (`/taslak/api/`, `data/masa.db`: görevler, kararlar silinmez, kör eşleme sunucuda,
  notlar ve geçmişi, jetonla görev açma ve dışa aktarma, ad yok); okuma sayfaları kararları sunucuya yazar, "Okumayı
  bitir" tarafları açar (`d1-tur.py okuma-tek`, görevsiz eski düzen `--gorevsiz`); `scripts/masa-gorev.py ac | al`
  (jeton `~taslak/.masa-token`, yerelde `.env` `MASA_TOKEN`).
  **Yapılanlar (2026-11-21, ikinci kısım; ayrıntı KAYIT.md "S7"):** masanın girişi (Pano · Okumalar · Birimler),
  birimin ar-ge görünümü (`/taslak/birim.html`: bütün taslaklar, yan yana, kapı ve eleştirmen ham, nisbet, notlar),
  okuma platformu `/oku/` (S7.3: Kur'ân paneli, âyete git, yalnız son taslak, 1–33'te önce İşârât, Arapça ve izah
  açılır, atıfta kaynağın metni ve adı, işaretler, künye, eksik notları, Risale'deki yerler, 13 müfessir, ders kutusu ve
  Risale'deki genişi, konu araması, kesintisiz okuma, indirme ve atıf satırı, kaldığı yer, usul sayfası), okuyucu notu
  (S7.4: sürüme ve paragrafa bağlı, seçilen söz, geri çekme; okuyucu yalnız kendininkini görür), "notlarımla düzelt"
  (S7 (f), elle), deneyler defteri, alet ayarı, kayma, arama; hesap kapsamı `oku` (davetli okuyucu masaya giremez).
  **S7b (kullanıcının eleştirileri, 2026-11-21) yapıldı:** masa tam genişlik, platformda ölçülü metin ve kaynak yan
  sütunu, Kur'ân paneli açılıp kapanır, renkler (kaynak mavi, etiket turuncu), `[dil; 35]` atıfları tıklanır; masanın
  birim sayfası eski âyet masası, genişletilmiş (Kur'ân paneli, 6 yan, kapı/nisbet/not yanları lafız süzgeciyle).
  **Konuşulacak (kullanıcı):** masanın kolaylıklarından hangileri okuma platformuna taşınacak.
  **S7c. Âyet masasının sadeleşmesi ve kaynakların Türkçesi** (kullanıcının kararları, 2026-11-21; kullanıcı "eski
  masa iyi, ama etraf çok dağınık ve çalışması zor" dedi; **hepsi yapıldı**, sonuçlar aşağıda "S7c–S7g"). Sıra:
  - **S7c.1 Sadeleşme:** kör kip kalkar (kör okuma görevli sayfalarda, taraflar sunucuda; kör okuması süren birimin
    masasında yalnız üstte uyarı "bu birimin kör okuması sürüyor"); üstteki tur ve fark okuması bağlantıları kalkar
    (Pano › Okumalar ve Birimler sekmesinde var; birimin kendi okumaları Kur'ân panelinde birimin altında küçük
    bağlantı); D7–D9'un işaretleme araçları **tamamen kalkar** (işaret sayacı, okuyucu adı, dışa ve içe aktarma,
    örneklem, sistemli başlık ve bilirkişi işaretleme listeleri, işaret düğmeleri; kullanıcının kararı); üst satır:
    ☰ · birim · + yan · Dil.
  - **S7c.2 Yan içinde içindekiler ağacı** (seçicinin yerine; açılır kapanır): Kaynaklar › İşârât · Tefsirler (13
    müfessirin adı) · Klasik eserler · Risale-i Nur'daki yerler; Taslaklar › her taslak (sürümüyle); Model
    eleştirileri › kapalı eleştirmen · açık eleştirmen · İşârât karşılaştırması; Nisbet denetçisi; Kalite kapısı;
    Okuyucu notları. Yaprağa tıklayınca yan onu gösterir (ör. Râzî, Beyzâvî ve bir taslak üç yanda yan yana); lafız
    seçiliyse dallarda o lafza düşen sayı; uzun içerikte bölüm atlama (Mukaddime, vecihler, Dersler).
  - **S7c.3 Lafız düğmelerinin sayısı:** D5 birimlerinde (İşârât yok) İşârât'ın nükte sayısı yerine taslak paragrafı
    ve not sayısı.
  - **S7c.4 İşârât'ta Arapça–Türkçe eşlemesi: önce sınama** (kullanıcının şartı: cümle düzeyinde mümkün olmayabilir).
    Birkaç birimde (ör. 13, 28, 30) Arapça cümlelerle Abdülmecid tercümesinin cümlelerini eşlemeyi dene: önce program
    (âyet ve Arapça alıntılar iki metinde ortak çapa; aradaki cümleler sıra ve uzunlukla), gerekirse model; sonuç
    örneklemle kullanıcıya: cümle düzeyinde tutuyor mu, yoksa paragraf ya da bölüm düzeyinde mi kalmalı. Karar ondan
    sonra; tutarsa eşleme kalıcı veri, masada ve platformda Türkçe dilde İşârât kaynağı Abdülmecid tercümesiyle.
  - **S7c.5 Taslağın andığı tefsir ve klasik yerlerin tercümesi:** birim kurulurken taslağın atıf yaptığı cümleler
    (birimde ≈30–50 kısa parça) hafif modelle, "Yapay zekâ tercümesi" damgalı, alıntının altında ayrı; lisans satırı
    (OpenITI, CC BY-NC-SA 4.0: türetilmiş eser, ticari değil, aynı lisans). Dil Türkçe iken kaynak kutusunda Türkçesi
    önde. Kaynaklar yanındaki bütün tefsir birimlerinin tercümesi **sonraya** (kota D5 ile ortak; istenirse birim
    başına düğmeyle sıraya).
  **S7c–S7g: sonuçlar ve oturumdaki kararlar** (2026-11-21; kullanıcının okumasından ve eleştirilerinden; ayrıntı
  ve commitler KAYIT.md "S7"):
  - **S7c'nin sonuçları.** (1) Sadeleşme yapıldı (kör kip, tur bağlantıları, D7–D9 işaretleme araçları kalktı).
    (2) İçindekiler ağacı her yanda; her müfessir ve her taslağın eleştirileri ayrı yaprak. (3) D5'te lafız sayıları
    taslaktan. (4) **İşârât eşlemesi:** program envanterle %77 (±1 cümle %88), model 3 birimde 163/164 → kullanıcının
    kararı: **model**; Fâtiha ve Bakara'nın 37 bölümü (2706 Arapça cümle, ≈7 $; `isarat-esleme.py --butun`,
    `data/d1/isarat-esleme/esleme.json`, rapor `esleme-rapor.md`); Bakara 17–20'nin belâgat faslı ve 10 mesele
    Türkçede karşılıksız. (5) **Kaynak tercümesi:** yalnız taslakların andığı yerler (kullanıcının kararı; bütün tefsir
    birimlerinin tercümesi sonraya), 528 parça (`data/d1/tercume/kaynaklar.json`); ilk koşu sıralı ≈2 saatti, 3 paralel
    ve orta düşünmeyle hızlandı; D5'te her birimin adımı (bkz. D5).
  - **S7c2 Masanın üst satırı ve katmanları** (kullanıcının dört maddesi, 2026-11-21): âyet seçicisi kalktı (Kur'ân
    paneli yeter); sağ üstte büyük düğmeler Masanın girişi · Okuma platformu · Çıkış; okumalar Kur'ân paneline
    karışmaz, yalnız masanın girişinde; katmanlar bugünkü hatta göre: Kalite kapısı (yazarın cevabıyla, son taslağa
    taşınmış), Nisbet, İşârât karşılaştırması, eski D9 eleştirmeni yalnız o eleştirinin yapıldığı birimlerde (kapalı
    ve açık kitap eleştirileri de öyle). Bulunan hata: 30'un taslak 4'ünde eleştirmen notları görünmüyordu (düzeldi).
  - **S7d Masa tek kabuk, bütün âyetler** (kullanıcının kararları): masanın girişinde dört büyük düğme (Âyet masası,
    Okuma platformu, Deneyler defteri, D5 durumu); âyet masasının küçük giriş sayfası (ne olduğu, "soldan bir âyet
    seçin"); Kur'ân paneli sûrelere göre, Fâtiha'nın 7 âyeti (İşârât'ın lafız bölümleri âyetlerine dağıtılır, Besmele
    1. âyet; `d1-masa.FATIHA`) ve Bakara'nın 176 birimi; taslağı yazılmamış birimde yalnız kaynaklar (İşârât işlediği
    yerde, her yerde tefsirler, klasik eserler, Risale'deki yerler), sayı yok, taslak yazıldıkça kendiliğinden gelir;
    **veri birim açılınca yüklenir** (kullanıcı: "site çok büyüyebilir, altyapıyı sağlam kuralım"; `ayet.html` +
    `masa-veri/<b>.json`, birim başına 0,1–2 MB); eski `<b>.html` yönlendirme.
  - **S7e Türk hattı** (kullanıcının kararı): Kur'ân metni masada, platformda ve D5 sayfalarında varsayılan Türk
    hattıyla (risaleoku), Medine seçilebilir (masada "Hat", platformda âyetin altında); yalnız görüntü, araçlar ve
    eşleme Tanzil'de. Taslakların içindeki âyet alıntıları Tanzil'den geldiği için Medine imlâsıyla kalır.
  - **S7f Alıntının cümlesi** (kullanıcının sorusu ve kararı): İşârât alıntısının Türkçesi eşlemeden Abdülmecid
    Nursî tercümesi (modelinki değil); cümleden koparılmış alıntıda "kaynaktaki cümlenin tamamı"; müfessir
    alıntılarında yapay zekâ tercümesi kalır.
  - **S7g Etiketler** (kullanıcının önerisi): taslağın kendi paragraflarındaki "Yapay zekâ tercümesi" ve izah etiketi
    kalktı; damga sayfa başında ve platformun üst çubuğunda her zaman; alıntı ve alıntının tercümesi etiketli kalır
    (kaynağın sözü ile modelin sözü karışmasın); atıf satırı ve indirilen dosyalar damgalı.
  - **Görüntü düzeltmeleri:** tur okuma sayfaları ekranın tamamı, numarasız etiketler turuncu; okuma kartında aynı
    alıntının iki kez çıkması (kart kurma hatası, `d1-tur.dedupe`); Türkçe metnin içindeki Arapçada Kur'ân işaretleri
    (U+06DF) boş kutu çıkıyordu → bütün sayfalarda Türkçe yazı tipi listesine sitenin Naskh'ı yedek (kullanıcı:
    "düzeldi").
  - **Altyapı:** masanın bütün çıktısı yeniden üretilir ve git dışındadır (`data/interim/oku-masa/`: `ayet.html`,
    `masa-veri/`, giriş, pano, deneyler defteri; iki makine yazıp `data/d1`'de çakışıyordu); hepsini kurmak sunucuda
    `d1-masa.py --hepsi` (≈25 dk, `d1-arka.sh`); sunucuya geçen kod kuyruk durmuşsa hemen, sürüyorsa sıradaki birimde.
  **Kararlar (kullanıcı, 2026-11-21, oturum):** sıra: birimin ar-ge görünümü (hafif: ham notlar, nisbet, kapının
  kabul ve retleri, düzeltme farkı, alarmlar) → S7.3 → S7.4; deneyler defteri, alet ayarı, arama sonra, D5'i
  beklemeden. **Ar-ge masasında da** Kur'ân paneli ve okuma platformunun kolaylıkları olur (kullanıcı: "unutma").
  Platform: aynı davetli hesaplar, ayrı yol (`/oku/`; masa `/taslak/`'ta). Yayın: D5'te bütün birimler; Bakara 1–33
  vitrin (önce İşârât, yanında taslak); **okuma platformunda yalnız son taslak, ar-ge masasında hepsi.** İlk davetliler
  kullanıcının işi.
  **Ekler** (kullanıcı kabul etti, 2026-11-21): (1) **her alıntıda kaynağın adı ve bağlantısı** (izinlerin şartı:
  e-Risale, risaleoku, müfessirin baskısı, Vakıf meali; zorunlu); (2) **usul sayfası** "Bu taslaklar nasıl
  yazılıyor" (hat, kapı, ölçüler, eleştirmenin isabeti, yapay zekânın yapamadıkları, neden "tefsir" denmez; künyeler
  buraya bağlanır); (3) **taslaklar yan yana** (yalnız masada; aynı birimin taslakları vecih vecih; vecih haritasının
  öncüsü); (4) **indirme ve atıf biçimi** (birimin yayın dosyası ve düz metin, sûre tek dosya; paragrafın hazır atıf
  satırı "Risale MCP yapay zekâ taslağı, Bakara 2:30, sürüm 2, paragraf …"); (5) **âyetle gitmek** ("2:255" → birim);
  (6) **kaldığı yer** (tarayıcıda). Önerilmeyenler: beğeni ya da "faydalı" işareti (meşrebe göre oy gibi işler),
  çevrimdışı uygulama ve yazdırma. Arayüz minimal ve basit (kullanıcı). Kullanıcı yokken deploy izni verdi (bu iş için).
  **Sıra:** S7.1 veri katmanı (yayın dosyası, kalıcı paragraf kimlikleri, sürümler) → S7.2 ar-ge masası (pano girişte,
  birim başına eleştiri, nisbet ve kapı) → S7.3 okuma platformu ilk sürüm (Kur'ân paneli, birim sayfası, izah, atıfta
  kaynağın metni, künye, işaretler) → S7.4 okuyucu notu (sunucuda, kalıcı adrese bağlı). S7.1 ve S7.2 D5 dönerken
  (model çağrısız).

**D15. Saklı birimlerde son ölçüm** (bitti, 2026-11-20, kullanıcının kararı: rapor `data/d1/d15-rapor.md` uygun, hat h9; aşağısı kayıttır) (kullanıcının kararı, 2026-11-17: kendi aşaması; "D5'ten önceki son düzlük, o
aşamaya kadar ar-ge"; eski D12.6). D14'ün en iyi hattı saklı birimlerde (21–22, 25, 30, 28, 29, 26–27) bir kez, aynı
ölçüyle: kör eleştirmen, envanter (ayar), kullanıcının okuması. D5'e geçiş ölçütü plan belgesi 4.7 (yeni hat çoğunlukla
tercih ediliyor, kapsama düşmüyor, uzunluk hedefte). Burada hat değiştirilmez; açık çıkarsa D14'e dönülür.
- **Kapsam** (2026-11-18 önerisi): her türden bir birim: 21–22 (maksat), 28 (lafız tahkiki), 26–27 (mağlata cevabı);
  25, 29, 30 gerekirse. Hat D14.7'den sonra donar.
- **Hat h10** (kullanıcının kararı, 2026-11-19; bkz. D14.7): `d1-hat.py hazirla <birim> --tarama` (istem
  `istem-hat-h10.md`; tarama tablosu `d1-kalip.py tablo <birim>`), yazdırma `d1-hat.py yazdir <birim> --surum h10`.
  Okumada her birimde **h10'u doğrudan İşârât'la karşılaştıran kart** (kullanıcı kabul etti, 2026-11-18; h2 kolu
  yok): D5'te soru "eskisinden iyi mi" değil, "kendi başına yeterli mi" olacak. Uzunluk
  hedefi kalktığı için geçiş ölçütündeki "uzunluk hedefte" yerine derslerin şişmesi izlenir; ayrıca Tarama'nın
  "taşımıyor" oranı (`d1-kalip.py kontrol`, `kayip`), çelişki ve müfessir adı.
- **Pencere** (kullanıcı, 2026-11-19: ≈50 $ tek kullanım penceresine sığmaz). Birim başına tahmin ≈16 $ (envanter ≈2,
  konu ve tablo ≈0,3, h10 taslağı ≈4,5, h2 taslağı ≈3,5, iki eşleştirme ≈3,5, kör ≈2,3) ve kurulum emeği. Üç dilim:
  **D15.1** 21–22, **D15.2** 26–27, **D15.3** 28 (2026-11-19'da sıra değişti, bkz. aşağıda) ve D15'in toplu raporu; bir pencerede en çok iki dilim (önerilen:
  1. pencere D15.1 + D15.2, 2. pencere D15.3). Her dilim kendi okumasıyla biter.
- **h2 kolu yok** (kullanıcının kararı, 2026-11-19): h2 yeniden kurulmaz (eski hat yeniden kurulmalıydı; birim başına
  ≈7 $). h10 tek başına: envanterin mutlak kapsaması, İşârât kartı, İşârât karşılaştırması (`docs/d1/isarat-karsilastirma-istemi.md`
  i1, `d1-duzelt.py isarat`: bölüm bölüm ve bütün "yeterli / düzeltmeyle / yetersiz", notlar kapalı eleştirmeninkiyle
  aynı biçimde).
- **D15'e üç ek** (kullanıcının kararları, 2026-11-19; sebep: saklı birimlerde cevap elde ama gizli, D5'te kalacak kör
  aletler burada doğru cevapla ayarlanır): (1) **kör aletlerin ayarı:** her birimde h10 taslağına nisbet denetçisi
  (≈1 $) ve kapalı eleştirmen (bütün taslağa tek çağrı, ≈2–3 $ tahmin); bulduklarıyla İşârât kartının ve envanterin
  bulduğu karşılaştırılır: D5'te gerçek kusurların ne kadarını makine yakalıyor, insan okuması nereye gitmeli.
  (2) **D5'in şartı 28'de:** dilim sırası 21–22 → 26–27 → 28; 28'in birinci vechine önceki birim olarak İşârât'ın 26–27'si
  yerine 26–27'nin h9 taslağı verilir (D5.0.5); istem değişmez, birinci vecih raporda ayrı ölçülür. (3) **30 yedekte:**
  D5.0'ın kabul birimi; D15'e, soru kalıpları listesinin yeniden kuruluşuna ve hiçbir denemeye girmez (25 ve 29
  harcanabilir). Maliyet birim başına ≈14–15 $, toplam ≈45 $: iki pencere.
- **D15 yazılırken yan yana** (kullanıcının isteği, 2026-11-19; aynı gün geri alındı: "birkaç işi aynı anda yapabilirim
  diye düşünmüştüm, fakat bunda çok zorlandım"): D5.0.4 birim bölmesi yapıldı ve plana yazıldı, S7 konuşulup plana
  yazıldı; ikisi de yeri gelince sürer. D15 boyunca önde tek iş.
- **Hat h9; h10 bırakıldı** (kullanıcının kararı, 2026-11-20, D15.1'den sonra: "h9 gerçekten daha akıcı ve açık bir
  şekilde yazıyordu"). Gerekçe: kullanıcının okuması iki birimde de h10'dan yana değil (14–15: h10 1, emin değil 2;
  21–22: h9 6, h10 1); h10'un tek açık kazancı (14–15'te envanter +15 puan) 21–22'de tekrar etmedi (%40 / %42),
  kusurları tekrar etti (Tarama'da zorlama, çelişki, müfessir adı, tercümeyi topluca verme); okuma platformu
  kararından sonra akıcılık asıl ürünün niteliği. "Üç birimde ikisi" kuralı erken bırakıldı (üçüncü birim tabloyu
  ancak eşitlerdi). **D15.2 ve D15.3 yalnız h9:** envanter, İşârât karşılaştırması, kör aletlerin ayarı (kapalı
  eleştirmen ve nisbet artık h9 taslağında: D5'in hattı), kullanıcının "kendi başına yeterli mi" okuması (tek
  taslaklı kartlar). h10'un kodu (`--tarama`, soru kalıpları) durur. **D5'e açık soru** (kullanıcının 21–22 gözlemi):
  İşârât fâ'nın gerçekten hangi cümleye, hangi kelimeye bağlandığını sorar, taslaklar fâya bir mânâ verir; model
  edatın ve kaydın taallukunu sormuyor; liste de sordurmadı (D5.0'da konuşulur, D15 boyunca hat donuk).
- **h9 ikinci kol** (kullanıcının kararı, 2026-11-19; 2026-11-20'de yerini yukarıdaki karara bıraktı: "h10'dan biraz şüpheliyim"): üç birimde de h9 yazılır (21–22
  dahil). Sebep: h10'un lehine kanıt tek birim (D14.7); Tarama'da zorlama işareti ("taşımıyor" hemen hiç yok: 57/60,
  59/59), 14–15'te çelişki 1 → 3 ve müfessir adı 5 → 11, 21–22'de tercümeyi topluca verme. h10 = h9 + liste + Tarama:
  tek farklı temiz kıyas (h2 kolunun vereceği cevabı daha ucuz verir). h9 kolunun ölçüsü: eşleştirme, İşârât
  karşılaştırması, kör A/B (o3); kapalı eleştirmen ve nisbet yalnız h10'da (işleri aletleri ayarlamak). Birim başına
  ≈12–13 $; D15'in kalanı ≈80 $, muhtemelen üç pencere. **Okuma tek oturum:** kartta A, B (h9 ve h10, kör) ve İşârât
  yan yana; iki soru: hangisi daha iyi, daha iyisi kendi başına yeterli mi; "Aç"tan sonra hangisi hangisi ve aletler;
  yerler iki taslağın en çok ayrıldığı ve "düzeltilecek" yerler, birim başına 6–8 kart. 21–22'nin tek taslaklı sayfası
  (`tur-21-22-D15.1.html`) okunmadan h9'la birleşik sayfaya döner. **Karar kuralı:** üç birimin en az ikisinde kör
  eleştirmen ve kullanıcının okuması h9'u eşit ya da üstün bulursa D5 h9 ile; değilse h10, Tarama'nın zorlaması D5.0'da
  (ara yol: liste kalır, Tarama çıkar).
- **Aletler** (2026-11-19): kapalı eleştirmen bütün taslağa tek çağrı (`d1-duzelt.py kapali <birim> --taslak n
  --butun`); kör aletlerin ayarı `d1-duzelt.py notlar <birim> --taslak n --acik isarat` (kapalı notlar İşârât
  karşılaştırmasının notlarıyla) ve nisbet denetçisinin bulguları aynı notlarla.
- **D15.1 21–22 (sürüyor, 2026-11-19):** birim kaydı (`d1-prova.UNITS`; Türkçe 21 ve 22 iki bölüm; usul özetinden ve
  çizelgeden 21–22'nin örnekleri ve yalnız ona dayanan "her delil bir lafza bağlanır" kuralı çıktı); sızıntı testinde
  kabul: Arapça Mesnevî'nin Nokta'sı (beş cümle, İhsan Kasım'ın tercümesi İşârât'ın Sâni'in delilleri ibaresini
  kullanıyor; müellifin eseri, 9–10 emsali) ve meşhur beyit «وفي كل شيء له آية»; h10 istemi temiz. Üç zorunlu ders
  (لعلكم تتقون، يا أيها الناس، اعبدوا ربكم). Envanter 127 kalem (≈4,5 $; büyük birim). Taslak 1 (h10, ≈5,45 $, 63 bin
  harf). Ölçü: kapsama %40 (mukaddimesiz %50; iki uzun mukaddime), fazla 44, çelişki 1; Tarama 59/59 "taşıyor"
  (zorlama işareti); nisbet denetçisi 57 hükümde 10 hata (≈0,85 $); İşârât karşılaştırması bütünde ve dört bölümde
  "düzeltmeyle" (≈2,95 $; uydurma yok, Risale dersleri sağlam; «لكم» ihtisası İşârât'la çelişki, fâ-i ta'kîb zinciri ve
  iltifat nüktesi yok, nübüvvet–tevhid nisbeti ters, üç mukadder sual eksik; nisbetleri doğru buldu: denetçiyle
  ayrılık, ayarda bakılacak). **Kapalı eleştirmen** (tek çağrı, ≈2,96 $): 31 not. **Kör aletlerin ayarı** (`notlar --acik
  isarat`, ≈0,73 $): İşârât karşılaştırmasının 18 kusur notundan kapalı 4'ünü (+1 kısmen) buldu, 13'ü "yalnız gizli
  metinden" (üç yüksek öncelikli dahil: «لكم» ihtisası, fâ zinciri, iltifat nüktesi), **kapalının görebileceği hâlde
  kaçırdığı 0**; kapalının tek kalan 20 notundan 18'i yerinde. Nisbet denetçisi öbür ikisini tamamlıyor (nübüvvet–tevhid
  nisbetini kapalı kaçırdı, denetçi buldu); 10 bulgusunun 3'ü başka aletle doğrulandı. D5 için ilk okuma: kapalı ve
  nisbet birlikte İşârât'sız görülebileni büyük ölçüde yakalıyor; insan okuması nüktenin derinliğine gider. **Biçim
  bulgusu:** taslak tercümeyi paragraf paragraf değil, birkaç Arapça paragraftan sonra topluca verdi (14–15'te yoktu);
  `Y.pairs` bunu ters eşliyor (masa ve bazı mekanik sayımlar etkilenir; eleştirmenlere giden metin etkilenmez,
  `render_draft` sırayla verir). Kartlarda eşler elle (`cift`); D5.0'ın mekanik kapısına biçim denetimi adayı.
  **Okuma sayfası** `data/d1/masa/tur-21-22-D15.1.html` (`d1-tur.py okuma-tek`, kartlar `provalar/21-22/yerler-D15.1.json`;
  kullanıcı kartları onayladı): yedi yer (beş "düzeltilecek", bir Risale dersi, bir kapalı–nisbet ayrılığı), taslak ve
  İşârât yan yana, hüküm yeterli / düzeltmeyle / yetersiz, aletler "Aç"tan sonra; ≈22 dk (okunmadı, yerine birleşik sayfa).
  **h9 kolu (2026-11-19):** taslak 2 (h9, ≈4,90 $; tercümeyi paragraf paragraf verdi, topluca verme h10'a özgü çıktı).
  Kapsama %42 (mukaddimesiz %53), fazla 25, çelişki 0 (h10: %40, %50, 44, 1). İşârât karşılaştırması "düzeltmeyle"
  (≈3,09 $; «لكم» ihtisası iki taslakta da; teâvün tefsirinin yanlış âyete nisbeti; vücud-vahdet-istihkak omurgası
  eksik). **Kör A/B (o3, ≈2,20 $): h9 bütünde ve dört bölümün dördünde hafif, me'hazda açık** (h10'da iki tercüme hatası
  «الآجلة» ve «الضمان», iltifatta İşârât'la çelişki, nükteleri müfessir adıyla kurma; h9 İşârât'ın nazîrlerini daha çok
  kullanıyor; h10 «تجعلوا» ve «لله»da üstün; h9'un kusurları: Beyzâvî'nin zayıf dediği vechi kaydını düşürerek verme,
  Keşşâf'taki bir nükteyi istinbat sayma, bir Risale sözünü değiştirme). **Birleşik okuma sayfası** (`d1-tur.py
  okuma-tek 21-22 --taslak 1 2`, kartlar `provalar/21-22/yerler-D15.1-ab.json`): 9 kart (önceki yedi yer iki taslakla,
  kör eleştirmenin ayırdığı iki yer: semânın iadesi, «لله»); A = h10, B = h9 (kör); iki soru. Birim ≈32,6 $.
  **Okuma (2026-11-20): h9 6, h10 1, eşit 1, emin değil 1** (h9: «لكم» "olay gayet iyi özetlenmiş", fâ "çok daha
  oturaklı", mukadder sualler "olay akışı daha iyi", nimet dersi, semâ "İşârât'taki cihet mânâsını taşıyor", «لله»;
  h10: iltifat; eşit: takva dersi; emin değil: nübüvvet bağı). **Yeterlilik** (daha iyi bulunan için): yeterli 4
  («لكم», nimet dersi, takva, semâ), emin değil 3 (fâ, mukadder sualler, «لله»), yetersiz 2 (iltifat: İşârât'ın
  "meşakkat hitabın lezzetiyle karşılanır" mantığı yok; nübüvvet: İşârât'ın bağı yok, "taslaklar bambaşka bir yönden").
  Kullanıcının notları: "her şeyi de bulamazlar", modelin bir sınırı; fâ'da İşârât "fâ gerçekten hangi cümleye,
  hangi kelimeye bağlı" sorusunu cevaplıyor, taslaklar fâya mânâ veriyor: "bambaşka bir dünya". Kural 4.4: kör
  eleştirmen ve kullanıcı aynı yönde: **21–22'de h9.** Kullanıcı İşârât karşılaştırmasından (dört bölümde
  "düzeltmeyle") daha cömert: dokuz yerin dördünde "yeterli". Okuma dosyası `data/d1/notlar/d1-tur-21-22-D15.1-Fatih-*.json`.
  **D15.1 bitti.**
- **D15 bitince** (kullanıcının kararı, 2026-11-19): işi biten birimlerin prova veritabanları silinir
  (`data/interim/d1-prova/<birim>/risale.db`, `tefsir.db`; birim başına ≈1,5 GB, toplam ≈11 GB; yeniden üretilebilir,
  `d1-prova.py hazirla`). Envanter, taslaklar ve ölçüler `data/d1`'de kalır. 30'unki (kabul birimi) D5.0.9'a kadar.
- **D15.2 26–27 (2026-11-20; hat h9; ≈18,9 $):** birim kaydı (iki dilde tek düğüm; usul özetinin 3.3 "saat
  milleri" başlığı bütün dayanağı bu birimden olduğu için dayanağıyla çıktı); sızıntı testinde istem için kabul edilen
  ibare listesi eklendi (`sizinti_kabul_ibare`: usul özetinin alıntıladığı «عباراتنا شتى» beyti). Envanter 120 kalem.
  Taslak 1 (h9, ≈4,74 $; tercüme paragraf paragraf). Kapsama %44, fazla 57, çelişki 2. İşârât karşılaştırması
  "düzeltmeyle" (≈2,42 $; garaz ve omurga doğru, Risale dersleri yerinde; eksik: itiraz silsilesi ve iki silsile,
  «لا يستحيي»deki ilzam, tenezzülât-ı İlâhiye, teklif suali, nakzın tefriki; Müfredât'a aşan bir nisbet). **Kör aletler:**
  açık notların 16'sından kapalı 5'ini (+1 kısmen) buldu, 10'u yalnız gizli metinden, **görebileceği hâlde kaçırdığı
  yine 0**; kapalının tek kalan 20 notundan 13'ü yerinde, 6'sı şüpheli, 1'i yanlış (21–22'de 18/20: isabet düştü);
  nisbet 71 hükümde 11 "aşıyor". Okuma sayfası `tur-26-27-D15.2.html` (7 kart: beş "düzeltilecek", iki Risale dersi;
  tek taslak ve İşârât; ≈29 dk). **Okuma (2026-11-20): yeterli 2, düzeltmeyle 2, emin değil 1, yetersiz 2.** Yeterli:
  «لا يستحيي» ("«لا يترك» ile kıyas yok, fakat mânâ orada"), hüsran ve önceki âyetlerle bağ ("ana fikir orada"; asıl
  sorun kaynak nisbeti, kapalı eleştirmenin bulduğu). Düzeltmeyle: «فيقولون» (mukabilin muktezası «فلا يعلمون» yok;
  İşârât'ın îcâzı: "bilmez, tereddüde düşer, inkâra girer, istifham şeklinde istihkar eder"), halk ve kesb dersi
  (İşârât'ın asıl mânâsı imtihanın gerekliliği; Risale'nin "Ebû Cehil ile Ebû Bekir arasındaki fark bilinsin"
  kısımları da münasip düşerdi). Yetersiz: itiraz silsilesi ("İşârât'ın açıkladığı kadar kapsamlı değil"), nakz
  ("İşârât'ın temsili ve hayali kapsayıcı anlatışının yanında"). Emin değil: sivrisinek dersi ("ders âyetle bağlantılı,
  ama İşârât işin başka yerinde": İşârât zâhiren basit misallerin zikrinin hikmetini, taslak o varlıkların aslında
  mânidar olduğunu anlatıyor). Gözlem: kullanıcı İşârât karşılaştırmasıyla bu birimde aynı ölçüde; taslak garazda ve
  mânâda yeterli, İşârât'ın kendine has takdir zincirlerinde ve temsillerinde değil (21–22'deki iltifat ve nübüvvet
  gibi). Okuma dosyası `data/d1/notlar/d1-tur-26-27-D15.2-Fatih-*.json`. **D15.2 bitti.**
- **D15.3 28 (2026-11-20, başladı):** birim kaydı; D5.0.5 için `onceki_taslak` (kaynak dosyasının 1. bölümü: önceki
  birimin taslağı, "İşârât değil, atıf verilemez" notuyla; `d1-hat._taslak_prev`) ve `ek_gizle` (İşârât'ın 26–27'si
  prova veritabanından da silinir; sızıntı testi yalnız 28'e bakar). Usul özeti ve çizelgeden 28'in örnekleri çıktı;
  kabul: müellifin birim başı kalıbı «اعلم أن لهذه الآية أيضاً الوجوه الثلاثة النظمية». **Ölçüldü (≈12,2 $; küçük
  birim, envanter 55 kalem):** taslak 1 (h9, ≈3,36 $). Kapsama **%64** (21–22 %42, 26–27 %44), fazla 30, çelişki 2.
  İşârât karşılaştırması bütünde "düzeltmeyle", mukaddime (beş düğümlü silsile) "yeterli"; "ciddi bir yanlış ya da
  uydurma yok". **D5'in şartı:** birinci vecih âyeti önceki iki âyete (fâsıkların vasfı, hüsran) sağlam bağladı; eksik
  olan İşârât'ın ileriye bakan ekseni (bu âyet ve sonraki üç âyet delil taşıyan nimetleri sayar), önceki birimle ilgili
  değil. Kör aletler: kapalı ilk kez İşârât'sız görülebilecek bir notu kaçırdı (1), yalnız gizli 8, eşleşen 3; kapalının
  tek notlarından 22/24 yerinde; nisbet 25 hükümde 2 "aşıyor". Okuma sayfası `tur-28-D15.3.html` (7 kart: öncesiyle bağ
  (D5'in şartı), nimetler ekseni, silsile, «كنتم/تكفرون», berzah, rücû, ölüm dersi; ≈27 dk). **Okuma (2026-11-20):
  yeterli 2 (rücû, ölüm dersi), düzeltmeyle 1 (öncesiyle bağ: "İşârât yalnız önceki âyete değil, önceden geçen bütün
  bahislere bakıyor; bizimki önceki iki âyete"), emin değil 2 (nimetler ekseni: "inâyete ve ibadete delil" tespiti yok;
  silsile: rücû açıklanmamış), yetersiz 2 («كنتم»: İşârât "âlem-i zerrâtta bir nevi vücud", taslak "yalnız mevtin
  mahalli", «تكفرون» nüktesi yok; berzah: hayat-ı uhreviye taslakta yok, "Risale-i Nur'da çokça bahsedilen ve ders
  verilmeye çok müsait"). **D15.3 bitti.**
- **D15'in raporu** (`data/d1/d15-rapor.md`, 2026-11-20): üç birimde 23 yer: yeterli 8, düzeltmeyle 3, emin değil 6,
  yetersiz 6 (kartlar bilerek zayıf yerlerden). Taslak garazı, omurgayı ve Risale dersini kuruyor; İşârât'ın takdir
  zincirlerini, taallukunu, temsil ve îcâzını, birinci vechin genişliğini yapamıyor. Kapalı eleştirmen İşârât'sız
  görülebileni neredeyse hiç kaçırmıyor (46 notta 1; kendi notlarında isabet %83), nisbet tamamlıyor. D5'in şartı yakın
  bağda tuttu. D5.0'a çıkanlar: hat h9; kalite kapısı (düzeltme en çok nisbet ve çelişki için); birinci vechin genişliği
  (önceki birimlerin garazı, sonraki âyetler); konu düzeyinde ders; taalluk sorusu; biçim denetimi. Harcama ≈64 $.
- **Birim kurulumu (her dilimin başı):** saklı birimler `d1-prova.UNITS`'te yok. `_dev_unit` gibi kayıt: Arapça ve
  Türkçe düğümler (Türkçede 21 ve 22 ayrı bölüm), vecihlerin ilk cümleleri (`sections`), ince Ek 3 için komşu
  birimler, usul özeti ve birim çizelgesinden o birimin örneklerini çıkaran düzeltmeler (`ozet`, `cizelge`; usul
  özeti maksat birimlerinden alıntı taşıyabilir: sızıntı testi gösterir). Sonra `d1-prova.py hazirla <birim>` (prova
  veritabanları), `d1-yz.py envanter <birim>`, `d1-hat.py hazirla <birim> --tarama`, sızıntı testi temiz olmalı;
  soru kalıpları listesi saklı birimlerden alınmadı (sızıntı testi temiz, `data/d1/kaliplar/sizinti-k1.md`).

**D14. Taslak hattının turları** (bitti, 2026-11-19, kullanıcının kararı: h10 taban; aşağısı kayıttır) (kullanıcının kararı, 2026-11-17: D12'nin kalanı ayrı aşama). **Taban h3** (D13; 9–10
taslak 5: me'haz hiyerarşisi, istinbat etiketi). İşleyiş D12.5'inki: her tur tek değişiklik, taban ve yeni kol, kör
eleştirmen (o3), envanter (ayar), kullanıcının okuması (plan belgesi `docs/d1/d12-rapor-ve-plan.md` 4.3, 4.4; okuma
standardı 4.10). Tur sayısına tavan konmaz: taslağın hazır ya da hazıra yakın olduğu okumada hissedilince D15'e
geçilir (kullanıcı); harcama tavanı ≈250 $ (D12.5 ve D13'te ≈60 $ harcandı).

**D13'ün okumasından çıkan iki sorun** (kullanıcı, 2026-11-17: "taslaktaki okumalarımda gördüğüm iki büyük problem"):
1. **Risale-i Nur anılıyor ama açılmıyor** ("Risale-i Nur'da da böyledir" deyip bırakmak; kizb ve sıdk dersi N41–N47
   yok; 22 Arapça paragrafın 6'sı Risale'ye dayanıyor). Üç sebep (kullanıcı: "çok kıymetli"): (a) dosyanın düzeni:
   267 paragraf kitap sırasıyla, âyetin bir sözünün dersi dağınık; (b) dil: taslak Arapça, Risale Türkçe, dersi açmak
   onu Arapçaya kendi sözüyle aktarmayı ister, kolayı adını anıp geçmek; (c) kural yazmak yetmez (D12'nin dersi).
2. **Akıl yürütemediği yerde Zemahşerî'ye yaslanıyor:** Keşşâf dosyadaki tek tefsir. Tabanın beğenilen "mantık
   silsilesi" de büyük ihtimalle dosyasındaki müfessirlerdendi; asıl eksik İşârât'ın kendi yolu (takdir zinciri,
   mukadder sual, "neden şu lafız").

**Kararlar (kullanıcı, 2026-11-17):** sıra önce D14.1 (ilk geçiş), sonra düzeltme (k3; 2026-11-17'de D14.2 ders adaylarına verildi, düzeltme D14.3 oldu); Risale'nin dersi **Arapça
metinde, kendi sözüyle ve atıfla** açılır, Türkçe tercümede gerekirse Risale'nin Türkçe aslından kısa alıntı;
Zemahşerî dosyadan çıkar, tefsirlerin başında araçla.

- **D14.1 Dosyanın düzeni** (sürüm h4; 9–10; taban taslak 5, yeni taslak 6). Tek değişiklik, "yazarın Risale-i Nur'u ve
  Zemahşerî'yi önünde nasıl bulduğu":
  1. **Risale-i Nur'un yerleri âyetin sözüne göre:** âyetin sözü → konusu → o konunun Risale paragrafları, benzerlik
     sırasıyla (kitap sırası değil). Yazar bir lafzı işlerken onun dersini tek yerde bulur. Seçim D13'ünkiyle aynı
     (konu başına ilk 100'ün üst yarısı).
  2. **Keşşâf dosyadan çıkar:** `tefsir` eklentisinde tefsirlerin başında; istemde "tefsirlere bakacaksan önce
     Zemahşerî". Dosyada belâgat ve lügat eserleri kalır.
  3. **İstemde dersin açılışı:** Risale-i Nur'un dersi Arapça metinde kendi sözüyle ve atıfla açılır; Türkçe tercümede
     gerekirse Türkçe aslından kısa blok alıntı (numarasıyla). Anıp geçmek yetmez.
  Ölçü: kör eleştirmen o3, envanter, D9.1, me'haz dağılımı (Risale'ye dayanan paragraf, Keşşâf'a atıf), uzunluk;
  okuma standardıyla 3 nükte. ≈10 $.
  **Yazıldı ve ölçüldü (2026-11-17; ≈9,6 $; rapor `data/d1/provalar/9-10/d14-1-rapor.md`):** taslak 6 (h4). Envanter
  %60 → **%74**; kör eleştirmen (o3) yeniyi bütün olarak ve me'hazda hafif tercih etti (V3'te İşârât'ın dört temel
  nüktesi; hasrın sualine cevap ilk kez); taban Mukaddime (dört maksat) ve V2'de (yedi cümle; yeni "altı cümle")
  hafif. Keşşâf atfı 16 → 10, belâgat atfı 7 → 13; Risale'ye dayanan paragraf oranı aynı (≈%28). "Altı cümle" 9–10'da
  üçüncü kez. Okuma `tur-9-10-D14.1.html` (N40, N01, N17; ≈708 kelime).
  **Okuma (2026-11-17):** taban 1 (N40: h4 kısalmış, mânâ kaybolmuş, Risale'den yorumsuz alıntı; h3 "böyledir" deyip
  geçiyor), eşit 1 (N01), yeni 1 (N17: "Zemahşerî'den alıntı alıp sıyrılma furyası artık yok"; ama kartın sorusu
  paragraflarla alakasızdı, okuma standardına kural eklendi). Kullanıcı: "bu sefer durum karışık." Kural 4.4: kullanıcı
  kararsız, eleştirmen hafif: başka birimde bir kez daha. **Karar (kullanıcı, 2026-11-17): h4 taban.** Bulgu: Zemahşerî'ye yaslanma giderildi; Risale'nin dersi iki
  kolda da açılmıyor (h3 anıp geçiyor, h4 yorumsuz alıntılıyor): talimat biçimi değiştirdi, düşünceyi değil. Karar
  bekliyor.
- **D14.2'nin hazırlığı: İşârât'ta üç vecih dışındaki kısımlar (bitti, 2026-11-17; ≈3,5 $; kullanıcının isteği:
  "dersin sabit bir yeri var mı, ne kadar uzun"):** `scripts/d1-yapi.py`, istem `docs/d1/yapi-istemi.md` y1, sonuç
  `data/d1/isarat-yapi/sonuc.md`. Sabit yer yok: münafıklar bahsinde (9–16) ders V3'ün içinde, kendisini doğuran lafzın
  yerinde (altı birimin beşinde; biçimi soru–cevap ya da "إشارة إلى"; lafız başına %3–11, birim başına ≈%10); iman
  rükünlerinde (17–33) mukaddime ve mesele olarak, çoğu kez V1'den önce (%13–45). 9–10'da sonda olması «يَكْذِبُونَ»'un
  son kelime olmasından. D14.2'nin kararı bu sonuçla (kullanıcı).
- **D14.2 Ders adayları ve tek kaide** (kullanıcının kararları, 2026-11-17; sürüm h5; 9–10; taban taslak 6 (h4), yeni
  taslak 7). Hazırlığın sonucu (yukarıda) ve kullanıcı: taslağı İşârât'ın usulüne yaklaştırmak ve Risale-i Nur'u daha
  çok dahil etmek için gerekli yerlere dersler ya da izahlar; Risale-i Nur'dan ve modelin kendi istinbatından, gerekirse
  öbür eserlerden; yeri, biçimi ve payı münasebete göre. **İşârât Risale-i Nur'dan önce yazıldı**: müellifin elinde
  külliyat yoktu, bizim var; İşârât'taki ders sıklığı üst sınır değildir.
  - **Tek kaide** (mukaddime kuralıyla birleşik): ders, meseleyi doğuran şeyin yanında verilir. Bir lafızdan doğuyorsa
    o lafzın yerinde (çoğu kez V3, cümleler arasıysa V2; soru–cevap ya da "إشارة إلى"); âyetin bütün meâlinden ya da
    bir iman rükününden doğuyorsa vecihlerden önce mukaddime, bir lafza bağlı büyük meseleyse vecihlerin arasında
    mesele. Uzunluk meselenin genişliğine göre; **bütçe toplamda** (Arapça İşârât'ın 1–2 katı), derse ayrı pay yok.
  - **Ders adayları programla** (`d1-hat.py`, yazımdan önce): her konunun iki sorgusunun ilk 100 sonucunda isabetlerin
    **yoğunlaştığı bölüm** birinci tetikleyici, **âyeti anan bölüm** ikinci; **eşiği aşan her aday** gelir (ilk eşik:
    bölümde en az 12 isabet; sonra ayarlanır); aynı metnin kopyaları (Tarihçe'deki Hutbe gibi) tek aday. Adaylar dosyada
    lafzın başlığı altında, bölümün ana teziyle. Konu adımı konunun kapsamını da yazar (lafız ya da âyetin bütünü); 9–10'un
    sekiz konusu önceki gibi (hepsi lafız; Risale seçimi h4'le aynı kalsın diye yeniden çıkarılmaz).
  - **Yazar** aday lafzı işlerken orada durur: münasebet güçlüyse dersi açar (Risale-i Nur'un dersi ve kendi istinbatı,
    Arapçada kendi sözüyle, atıfla), zayıfsa kısa atıfla geçer; biçim ve uzunluk onun. İstemde İşârât'tan ders örnekleri
    (sınanan birim dışındaki geliştirme birimlerinden, prova kuralıyla).
  - **Yazımdan sonra program sayar:** hangi adaylarda ders açılmış, Risale'ye atıf, yazarın kendi Arapça sözü mü yalnız
    alıntı mı.
  - **Yedek adım** (kullanıcı): yazar dersi ısrarla açmazsa program aday lafızlar için başlığı kendisi açar, yazar altını
    doldurmak zorunda kalır.
  - Ölçü: kör eleştirmen o3, envanter (N41–N47), D9.1, me'haz dağılımı ve ders sayımı, uzunluk; okuma standardıyla.
  - **Yazıldı ve ölçüldü (2026-11-17; ≈7,9 $ ve hazırlık 3,5 $; rapor `data/d1/provalar/9-10/d14-2-rapor.md`):**
    taslak 7 (h5). Risale'ye atıf 19 → 39, adaylara atfın taşıdığı söz her yerde arttı (Hutbe 0 → 31, İkinci Lem'a
    17 → 56) ama 60 kelimeyi bir yerde geçti; envanter %74 → %53, iki İşârât çelişkisi (elîm "mü'lim"; mü'minler zâhirde
    aldanır); kör eleştirmen bütünde tabanı, me'hazda yeniyi hafif tercih etti; "altı cümle" ilk kez yok. Okuma
    `tur-9-10-D14.2.html` (N40, N17, N38; ≈825 kelime).
    **Okuma (2026-11-18):** yeni 2 (N40: "konuyu daha iyi açıklamış… ama bizim istediğimiz mânâda bir Risale dersi
    burada yok"; N38: düşünce akışı net, Risale'nin fikri iyi söylenmiş), taban 1 (N17). Kural 4.4: eleştirmenle
    ayrılık, kullanıcının hükmü geçer: **h5 taban** (kullanıcı onayladı, 2026-11-18). Yedek adımın şartı oluştu: ders en güçlü adayda
    bile açılmıyor.
- **D14.3 Zorunlu ders başlıkları** (D14.2'nin yedek adımı; kullanıcının kararları, 2026-11-18; sürüm h6; 9–10; taban
  taslak 7 (h5), yeni taslak 8). Okuma: ders en güçlü adayda bile açılmadı. **Program başlığı açar:** ders adayının
  isabeti en az 25 olan lafızlar için üçüncü vecihte lafzın yerinde `### Ders: «…»` (9–10'da dört: يَكْذِبُونَ,
  مَرَضٌ, فَزَادَهُمُ, يُخَادِعُونَ اللّٰهَ); yazar altını doldurmak zorunda. **Dersin tarifi** (kullanıcının 9–10 ve
  31–33 örneklerinden): lafızdan kalkıp okuyucuya döner; lafzın nüktesinden insana, İslâm âlemine, beşere dair umumî bir
  hakikate geçer; müellifin biçimleriyle (temsil, soru–cevap, silsile, taksim, hitap) kurulur; kısa değildir; müellifin
  sözüdür. **Bu derslerin genişi Risale-i Nur'dadır** (9–10'un kizb ve sıdk dersi Hutbe-i Şâmiye'nin "Sıdk" kelimesi;
  31–33'ün mukaddimesi Yirminci Söz'ün İkinci Makamı): yazarın işi Risale'deki dersi telhis edip lafza bağlamaktır; D5'in
  işi de budur. 9–10 temiz sınav: gizli olan İşârât'ın kizb ve sıdk dersi (N41–N47), yazarın elindeki onun genişi.
  Alıntı en çok dayanak; bütçe toplamda, üst kısmı derse kullanılabilir (h5 bütçenin üçte birini kullanmadı). İkinci
  vecihte temsil serbest. Ek 4'e 31–33'ün mukaddimesinden bir parça eklenir (sınanan birim dışından). Ölçü: N41–N47,
  başlıkların doluluğu ve kendi sözü, kör eleştirmen o3, envanter (D14.2'deki düşüş izlenir), okuma.
  **Yazıldı ve ölçüldü (2026-11-18; ≈8,6 $; rapor `data/d1/provalar/9-10/d14-3-rapor.md`):** taslak 8 (h6). Dört
  başlığın dördü dolu; **İşârât'ın kizb ve sıdk dersinin yedi nüktesinden altısı ilk kez "kısmen"** (bugüne kadar
  sıfır); açılan ders 1 → 6, Hutbe'ye atfın taşıdığı söz 31 → 160 kelime; envanter %53 → %60; kör eleştirmen yeniyi
  **bütünde ve me'hazda açık** tercih etti. Ölçüm düzeltmesi: kaynak eşlemesi her sunucunun yalnız son `cite`
  çağrısını okuyordu, artık hepsini birleştiriyor. Okuma sayfası paragrafın devamını (alıntı ve tercüme parçaları)
  da gösteriyor. Okuma `tur-9-10-D14.3.html` (N40, N38, N16; ≈1.140 kelime).
  **Okuma (2026-11-18): yeni 3, taban 0** (N40: "Risale'den alınmış çok çok iyi bir ders, gerçekten bravo"; N38: "her
  türlü baştan sona B daha iyi"; N16: "açık ara, silsile yerinde"). Kural 4.4: eleştirmen ve kullanıcı aynı yönde, açık:
  **h6 taban.** N40'ın kartı nazım ile dersi karşılaştırdı (B'de ikisi beraberdi, kart yalnız dersi gösterdi): okuma
  standardına kural eklendi.
- **D14.4 Yeni birimde sınama: 13'te h2 ile h6** (kullanıcının kararı, 2026-11-18; dokuz taslağın hepsi 9–10'da
  yazıldı, ayar riski). Taban taslak 1 (h2, Tur 0'da kurulan istemle), yeni taslak 2 (h6). D13 ve D14'ün bütün kazancı
  tek A/B'de. Kurulumda konu adımına Arapça `lafiz` alanı eklendi (13'te konu modeli "neden"i Latin harfli okunuşla
  yazdı, başlığa cümle girdi) ve âyetin bütününe dair konunun ders başlığı mukaddimeye (tek kaide). 13'te iki zorunlu
  başlık: «ٱلنَّاسُ» (Yirmi Üçüncü Söz, 54 isabet), «أَلَآ إِنَّهُمْ هُمُ ٱلسُّفَهَآءُ» (Otuz İkinci Söz). Gerekirse sonra
  h6 üzerinde kapalı eleştirmenin zaaf profili.
  **Yazıldı ve ölçüldü (2026-11-18; ≈11,5 $; rapor `data/d1/provalar/13/d14-4-rapor.md`):** kör eleştirmen h6'yı
  **bütünde ve me'hazda açık** tercih etti (V3 açık; V1'de h2 hafif); envanter %62 → %74; Risale atfı 2 → 31, öbür
  tefsirlere atıf 37 → 4; iki ders başlığı dolu; h6 uzunluk hedefini %13 aştı (kısa birim). Okuma `tur-13-D14.4.html`
  (N43, N01, N21; A = h6, B = h2). Okuma kartına `ek_capa` (dersin nazım paragrafı) ve `sinir_asimi` seçenekleri.
  **Okuma (2026-11-18): h6 3, h2 0** (N43: "cümlenin parça parça nazmını vermede, Risale-i Nur'lara bağlamada, mantık
  silsilesini kurmada daha iyi"; N01: "yoruma gerek yok", eleştirmen burada h2'yi tercih etmişti). **h6'nın kazancı yeni
  birimde doğrulandı.**
- **D14.5 Uzunluk kuralı ve nisbet denetçisi** (kullanıcının kararları, 2026-11-18). Konuşma: kalan zaaflar (uzunluk,
  birkaç nisbet hatası, İşârât'la gerilimli istinbatlar, kaçırılan nükteler) için genel düzeltme yanlış ya da büyük
  alet (düzeltme uzatır; birim başına ≈11 $; k2 nakle iter); gerilimli istinbat ve kaçırılan nükteler ehlin okumasının
  (D5.1) konusu. Kullanıcı: "uzunluğu kısacağız diye kaliteden kaybetmek istemiyorum"; ders sayısına sınır yok.
  - **D14.5a Dersler uzunluk hedefinin dışında** (h7; 13; taban taslak 2 (h6), yeni taslak 3): hedef (İşârât'ın 1–2
    katı) yalnız nazım kısmına (üç vechin tahlili) uygulanır, çünkü İşârât'la kıyaslanabilir olan odur; dersler hedefin
    dışında, meselenin genişliğine göre, îcâzla, alıntı dayanak. Her dersin sonunda `### Dersin sonu` işareti (dersin
    uzunluğu ayrı ölçülsün). Ölçü: nazım kısmının uzunluğu, ders başına kelime ve alıntı, kör eleştirmen o3, envanter,
    okuma. Soru: dersler serbest kalınca ne kadar yazılıyor, nazım kısmı ve kalite ne oluyor.
  - **D14.5b Nisbet denetçisi** (`scripts/d1-nisbet.py`; mevcut taslaklarda: 9–10 taslak 8, 13 taslak 2, kontrol 13
    taslak 1): atıf verilen her kaynak için atıf verilen yer bağlamıyla ve ona atıf veren taslak cümleleri tek model
    çağrısında; hüküm: doğru nisbet, kaynağın naklettiği görüş, itirazı, reddettiği vecih, kaynakta yok, kaynağın sözünü
    aşıyor. Doğruluğu kör eleştirmenin bulduğu nisbet hatalarıyla ölçülür (Lem'alar'daki zamir; Âlûsî'nin naklettiği
    istidlal; adı anılmadan alınan Ebüssuûd tespiti). Güvenilirse D5.0'da üretim hattının kalite kapısı; cümle düzeyinde
    düzeltme adımı sonra.
  - **D14.5b bitti (2026-11-18; ≈4 $; rapor `data/d1/d14-5b-nisbet.md`):** isabet ≈%80 (beş bulgudan dördü doğru),
    yakalama ≈%45 (bilinen 13 hatadan 6'sı; kaçırılanların çoğu atıf verilen yerin dışında); **h6 taslaklarında nisbet
    hatası az** (2 ve 1; h2'de 11 ve 8). D5.0'da kalite kapısı; yakalama için bağlam genişletilebilir.
  - **D14.5a yazıldı ve ölçüldü (2026-11-18; ≈6,5 $; rapor `data/d1/provalar/13/d14-5a-rapor.md`):** taslak 3 (h7).
    Dersleri sınırdan çıkarınca toplam kısaldı ve hedefe girdi (13.581 → 11.613; nazım 8.558, dersler ≈1.500'er harf,
    derli toplu, işaretle kapanmış); kör eleştirmen h7'yi bütünde ve me'hazda hafif tercih etti; envanter %74 → %64.
    Okuma `tur-13-D14.5a.html` (N43, N03, N46; A = h6, B = h7).
    **Okuma (2026-11-18):** emin değil 2, h6 1 ("İkisi de ayrı güzel"; h7'nin "Müellif … saymıştır" cümleleri
    istenmiyor), h7 0: kalite denk. Kural 4.4: eleştirmen hafif, kullanıcı kararsız; h6'nın uzunluk bayrağı var, h7'nin
    yok. **Karar (kullanıcı, 2026-11-18): h7 taban**, üslûp notuyla (İşârât'ın öbür birimleri "Müellif … saymıştır"
    diye anılmaz; istemde, ayrıca sınanmadı). D14.5 bitti.
- **D14.6 D5'e hazırlık için iki deneme** (kullanıcının kararları, 2026-11-18; 13; taban taslak 3 (h7)). D5'te
  İşârât olmayacağı için uzunluk hedefinin dayanağı kalkıyor (D11'in oranı birimden birime 138–1.238 harf);
  yazar dosyadan yalnız en yakın Risale yerlerini kullanıyor (kullanılanların konu içi sırası çoğunlukla 1–5; ilk 10
  ≈%93'ünü karşılıyor); istemin büyüklüğü maliyete az yansıyor (3 kat istem, %5–40 maliyet).
  - **D14.6a Uzunluk sınırı yok** (h8a, taslak 4): h7'nin aynısı, uzunluk hedefi yok (îcâz kuralı kalır). Soru: model
    doğal olarak ne kadar yazıyor, kalite değişiyor mu. Kullanıcının kısa okuması.
  - **D14.6b Risale yerleri konu başına ilk 10** (h8b, taslak 5): h7'nin aynısı, dosyada konu başına benzerlikçe ilk 10
    paragraf (ders adayları aynı: ilk 100'deki yoğunluktan). Soru: odak ve maliyet; mekanik ölçü ve kör eleştirmen,
    eleştirmen düşüş görürse okuma.
  - **D14.6 ölçüldü (2026-11-18; ≈13,3 $; rapor `data/d1/provalar/13/d14-6-rapor.md`).** (a) h8a: sınırsız model
    şişmiyor (toplam 11.613 → 11.506; nazım kısaldı, dersler uzadı); kör eleştirmen h7'yi hafif tercih etti, envanter
    %64 → %70; okuma `tur-13-D14.6a.html` (N43 ders, N35, N17; A = h7, B = h8a). (b) h8b: maliyet %11 düştü (3,72 →
    3,29 $), kör eleştirmen h8b'yi bütünde hafif tercih etti (me'haz eşit), envanter %68; dersler uzadı (2.519 ve 3.066
    harf), toplam 14.217; okuma gerekmiyor.
    **D14.6a okuması (2026-11-18):** eşit 1, emin değil 2: kalite denk; sınırsız tarafta paragraf düzeyinde uzatma
    (sefehin lügat mânâsı) ve tekrar kalıbı (art arda üç "Denilmiştir ki"); "îcâz söz konusuysa A'yı tercih ederim".
    Taslaklar arası farkları doğal fark sayıyor. **Karar (kullanıcı, 2026-11-18): h9 = h7 + uzunluk hedefi yok (h8a) +
    konu başına ilk 10 Risale yeri (h8b) + îcâz notları** (lügat mânâsı bir iki cümle; aynı kalıp art arda kullanılmaz;
    nükte bir yerde söylenir); ayrı sınama yok, derslerin uzaması D15'te izlenir. D14.6 bitti.
- **Genel düzeltme (k3) ertelendi** (2026-11-18): D15'te h6'nın çözemediği türden kusurlar çıkarsa yeniden açılır.
- Sonraki adaylar: garaz (kapanış dersi garazdan sapıyor), başka birim (13), takdir zinciri alanları, üslûp belgesi.
  Nisbet denetimi ve uzunluk şimdilik gerekmiyor (h3'te nisbet hatası çıkmadı, uzunluk hedefte).

**D14.7 İşârât'ın soru kalıpları ve tarama tablosu** (kullanıcının kararı, 2026-11-18: ar-ge adımı; tutarsa D15'in
hattı h10, tutmazsa h9). Sebep: üç taslağın üçü de 13'te İşârât'ın aynı nüktelerini kaçırdı (cumhura ittiba, fâsıla,
i'raz): oynaklık değil, yazar bazı soruları hiç sormuyor; usul özetinde bu kalıplar yok ("fâsıla", "i'râz", "iltifat",
"meçhul", "hazf" hiç geçmiyor). Kullanıcı: istemde liste durursa model takip etmeyebilir (h5'in dersleri gibi); bu yüzden
program uygular (h6'nın başlıkları gibi).
- **(1) Liste:** İşârât'ın birimden birime tekrar ettiği soru kalıpları (≈20–30; her biri soru, İşârât'ın tipik
  cevapları, örnek yerler). Kaynak yalnız geliştirme birimleri: 9–10, 11–12, 13, 31–33'ün envanterleri ve metni;
  Fâtiha, 1–8, 17–20, 23–24'ün metni. 14–15 (sınanan), 16 (yedek temiz birim) ve saklı birimler (21–22, 25, 26–27, 28,
  29, 30) girmez; sızıntı testi hepsine karşı. Kalıp cümle değil türdür. Kullanıcı onaylar.
- **(2) Tarama tablosu:** yazımdan önce program birimin lafızlarına sorulabilecek kalıpları çıkarır (kurallı: fâsıla,
  tarif lâmı, te'kid edatları, ayırma zamiri, meçhul fiil; küçük model çağrısı: hazf, iltifat, sîga). Âyetin kendisinden
  kurulur, İşârât'tan değil.
- **(3) Yazar:** taslaktan önce "Tarama" çalışma bölümünde her satıra "taşıyor" (nükte bir cümle, taslakta yerinde
  açılır) ya da "taşımıyor" (yarım cümle gerekçe) der; "taşımıyor" meşrudur. Program Tarama'yı yayımlanan taslaktan
  çıkarır, ölçü için saklar (kaçırılan nükte tabloda yok muydu, yoksa yazar "taşımıyor" mu dedi).
- **(4) Sınama:** 14–15 (hiç dokunulmamış geliştirme birimi; konu, ders adayları, envanter kurulur), h9 ve h10 (h9 + liste
  + tarama). Ölçü: envanterde kaçırılan nükteler azaldı mı, zorlama var mı (kör eleştirmen ve kullanıcının okuması).
  ≈20 $.
- **(1) bitti (2026-11-18; ≈4,3 $):** `docs/d1/soru-kaliplari.md` k1, 35 kalıp (kelime 18, cümle 8, cümleler arası 4,
  âyetin bütünü 5); sızıntı testi temiz; dört örnek kaynakla doğrulandı. Kullanıcı onayladı. **Kararlar:** (a) üç kalıp
  tabloya girmez, yalnız listede kalır: vecihlerin çokluğu, kayıtların tek garaza akması, dört esas maksadın remzi
  (bütün âyete bakan usuller; zorlama riski); (b) **h10 taban olursa D5.0'da liste bütün İşârât'tan yeniden kurulur**
  (bugün yalnız geliştirme birimleri; D15'ten sonra saklı birimler de girebilir).
- **Listenin modele verilişi** (kullanıcı onayladı, 2026-11-18): üç parça. (a) **Ek 5:** listenin tamamı (dağarcık:
  cevap türleri ve dikkat notları). (b) **Tarama tablosu** istemin gövdesinde, birime özel: program âyetin metninden
  kurar (fâsıla her âyette kuralla; öbürleri küçük bir model çağrısıyla, İşârât'sız), satırlar `T01…` (lafız, kalıp).
  (c) **Yazar çıktısında doldurur:** iş sırası kaynakları oku → Tarama → taslak; çıktı `## Tarama` bölümüyle başlar,
  her satıra "taşıyor: …" (taslakta yerinde açılır: kelime üçüncü vecihte, cümleler arası ikinci vecihte) ya da
  "taşımıyor: …" (meşru; dikkat notuna uyuyorsa doğru cevap); tablo taban, tavan değil; Türkçe ve kısa. Program
  Tarama'yı taslaktan ayırır (`taslak-N.tarama.md`), eksik satırları raporlar, kaçırılan her nükte için "tabloda yok /
  yazar taşımıyor dedi / taşıyor deyip yazmadı" ayrımını ölçer. Ayrı tarama çağrısı önerilmedi (maliyet; notları
  yine atlayabilir).
- **D14.7 ölçüldü (2026-11-18; ≈18,3 $; rapor `data/d1/provalar/14-15/d14-7-rapor.md`):** 14–15, taslak 1 (h9), taslak
  2 (h10). **Envanter %52 → %67**; kör eleştirmen h10'u bütünde ve me'hazda hafif tercih etti (te'kid nükteleri
  İşârât'la uyumlu; V2'de h9 hafif); Tarama 60 satır, hepsi cevaplı, taşıyor 57 (zorlama riski); çelişki 1 → 3, müfessir
  adı 5 → 11; h10'un kusurları: Âlûsî'ye nisbet, "meşkûk küfür"ü kapsamını aşarak uygulamak. Okuma
  `tur-14-15-D14.7.html` (N35, N09, N64; A = h10, B = h9).
  **Okuma (2026-11-19):** h10 1 (N09: "soruya A daha iyi cevap veriyor … daha derli toplu"), emin değil 2 (N35'te
  h10'a "his olarak"; N64'te h9'un dersi, ama kart h10'un «يَعْمَهُونَ» dersini göstermemişti: kart hatası). Kural 4.4:
  eleştirmen ve kullanıcı aynı yönde (h10). **Karar (kullanıcı, 2026-11-19): h10 taban; D14 bitti.** Hat D15 boyunca
  donar; zorlama (Tarama'da "taşımıyor" oranı), çelişki ve müfessir adı D15'te ölçülerek izlenir, düzeltme gerekirse
  D5.0'da. Okuma kartları için ders kuralı: bir tarafın kartında bir lafzın dersi görünüyorsa öbür tarafın aynı lafız
  dersi de karta girer (D14.7'nin N64 kartında h10'un dersi görünmemişti; D15'in başında `d1-tur okuma`'ya eklenir).

**D13. Me'haz: taslak İşârât ve Risale-i Nur'dan konuşsun** (kullanıcının değerlendirmesi ve kararları, 2026-11-17;
plan `docs/d1/d13-mehaz-plani.md`). D12.5'in T1 ve D turlarından sonra kullanıcı: d2 maliyetine değmez (kazancı d1'in
çok azı); asıl sorun me'haz ve mânâ: taslaklar müfessirlerden konuşuyor (9–10 taslak 1'in Arapçasında müfessir adı
49, İşârât 17, Risale'nin öbür eserleri 0; düzeltmeden sonra 75), Risale-i Nur'dan konuşmuyor (İşârât'ın 9–10'daki
son yedi nüktesi, kizb ve sıdk dersi, dört taslağın hiçbirinde yok); kaynaktan caydıran kuralın olumsuz yüzü.
Sebep yapıda: kaynak dosyası dört müfessiri tam metin veriyor, Risale-i Nur'dan yalnız âyetin geçtiği yerleri (9–10'da
bir cümle); Muhâkemât (usul 2.7) yazara gitmiyor; ölçüler me'hazı görmüyor. Kararlar:
- **Me'haz sırası:** (1) İşârât (ve usul 2.7 yazara da); (2) Risale-i Nur'un konuya dair yerleri, **çok sayıda**
  ("sonuçların yarısı falan": konu başına anlamsal aramanın ilk 100 sonucunun üst yarısı, paragrafıyla); (3) nazımdaki
  i'câzı gösteren eserler: Keşşâf ve belâgat eserleri ("Üstad üstü kapalı olarak bizdeki belâgat eserleri ve
  Zemahşerî'nin yöntemini izliyor"); (4) klasik tefsirler **dosyada değil, yalnız araçla**. Kullanıcı: "yapı zaten en
  başından beri böyle olmalıydı."
- Nakil ve istinbat ayrımı (T2'nin özü) D13'e katılır: lafızdan çıkan nükte istinbattır, müfessirde de bulunması onu
  nakil yapmaz; müfessir yalnız kendine has sözü alınınca adıyla.
- **Kör eleştirmene "Risale çizgisi" sorusu** (o3; iki kola birden). Birim **9–10**; taban taslak 1 (h2), yeni taslak 5.
- **d2 bırakıldı;** düzeltme d1 hatta kalır, eleştirmeni (k3) D13 kazanırsa aynı me'haz anlayışına çekilir.
- Adımlar D13.1–D13.8 (planın 3. bölümü); D13.2'den sonra kısa durak (konu listesi, dosyanın sayıları). ≈11–14 $.
- **D13.1 Plan (onaylandı, 2026-11-17).**
- **D13.2 Dosya (kuruldu, 2026-11-17; kısa durakta):** `d1-hat.py dosya` h3 (`konular`, `risale_konu`): 8 konu (Opus,
  yalnız âyetler ve meal, 0,08 $), konu başına iki sorgunun en iyisiyle ilk 100'ün üst 50'si; 377 cümle, 267 paragraf,
  152 bölüm, 25 eser; dosya 27.367 kelime (Risale bölümü 21.177; h2'nin dosyası 11.845, kopyası `dosya-h2.md`).
- **D13.3 İstem h3 (yazıldı, 2026-11-17):** `hat-istemi.md` h3 (me'haz bölümü, istinbat etiketi, Ek 1'e usul 2.7);
  istem 283 bin harf (h2 ≈94 bin), sızıntı testi temiz. Etiket "istinbat" D9.1, D7 raporu ve masada "kendi tespiti"
  gibi sayılır.
- **D13.4 Ölçü (2026-11-17):** kör eleştirmen o3 (`kor-olcu-istemi.md`: me'haz ve Risale çizgisi ayrı ölçü ve ayrı
  hüküm `mehaz`), me'haz dağılımı (`d1-tur.py mehaz`).
- **D13.5–D13.6 Taslak 5 ve ölçüm (2026-11-17; ≈9 $; rapor `data/d1/provalar/9-10/d13-rapor.md`):** müfessir adı
  64 → 8, öbür tefsirlere atıf 51 → 7, Risale-i Nur'un öbür eserlerine atıf 5 → 17, Arapça 18.997 → 12.448 harf,
  envanter %57 → %60, farklı görüş adayı 4 → 0; kör eleştirmen (o3) yeniyi bütün olarak hafif, **me'hazda açık**
  tercih etti (tabanda iki nisbet hatası). İşârât'ın kizb ve sıdk dersi (N41–N47) yine yok. Okuma `tur-9-10-D13.html`
  (N39, N17, N24; ≈808 kelime).
- **D13.7 Okuma (2026-11-17):** yeni 2 (N39 "açık ara": müfessir sayımı yerine usulle kelime ve mânâ; N24 "çok daha
  iyi": vâv, nazîr, Risale'den alıntı), taban 1 (N17: tabanın usul ve mantık silsilesi, yeninde yalnız Zemahşerî).
  Kullanıcı: "sonuçlar ümit verici." Kural 4.4: eleştirmen ve kullanıcı aynı yönde, **h3 yeni taban** (D13.8, kullanıcı
  onayladı: "sonuçlar çok iyi"; D13 bitti; D14'ün ilk adımı konuşuluyor). Dersler: Risale-i Nur anılıyor ama açılmıyor; yazar akıl yürütmesini kuramadığı yerde Zemahşerî'ye yaslanıyor.

**D12. Taslak altyapısının ar-gesi** (bitti, 2026-11-17, kullanıcının kararı: D12.1–D12.4, D12.5'in Tur 0, T1 ve D
turu yapıldı; kalan turlar ve D12.6 D14'e geçti; aşağısı kayıttır) (kullanıcının değerlendirmesi, 2026-11-16). D8 istemle denedi, pahalı ve açıkça
yürümedi (ders: istem kuralı düşünmeyi değiştirmiyor). D11 maliyeti düşürdü ama eleştirmenin sistemli zaafları (Z1, Z4,
Z6, Z7, Z10) aynı kaldı. Hedef: eleştirmenin haklı ve olumsuz eleştirilerinden sıyrılmış taslak yazabilen bir altyapı.
Kullanıcının fikirleri:
- İşârât'ın Bakara 9'dan 31–33'e kadarki her birimi bir deneme şansıdır (cevabı bilinen, kör prova); hepsi ya da
  gerektiği kadarı kullanılır.
- Her taslak iki kez yazılır: önce sıfırdan, sonra eleştiriler (belki İşârât'a dayanan kısımları çıkarılarak) yazana
  gösterilip yeniden; sonuca bakılır.
- İşârât'a daha uygun bir iş akışı aranır.
- Yazana usul belgesi gibi bir üslûp belgesi ve Risale-i Nur'dan çıkarılan öbür gerekli belgeler verilir: müellif
  Risale-i Nur ve İşârât'ı "me'haz" diye gösterir.
**Kararlar (kullanıcı, 2026-11-16):**
- Birimler ikiye ayrılır. Geliştirme: 9–10, 13, 14–15, 16 (kısa, 11–12 türü; İşârât'ına serbestçe bakılır). Saklı:
  21–22, 25, 30 (maksat), 28, 29 (lafız tahkiki), 26–27 (mağlata cevabı); yalnız sonda, bir kez.
- İki kez yazdırma üç şartla: düzeltme notlarını kapalı kitap eleştirmen yazar (İşârât'ın o birimi gizli, öbür her
  şey MCP'den açık: D5'in şartı); baştan yazdırma yerine düzeltme (yalnız değişen paragraflar); notlar süzülmeli mi
  ayrı ölçülür (bütün notlarla ve kullanıcının süzdükleriyle).
- İşârât'a uygun yapılı akış onaylandı: (1) okuma ve kelime/hey'et çizelgesi (boş satır reddedilir; Z11), (2) garaz
  ve her nüktede "garaza hizmeti" alanı (Z10), (3) ikinci vecihte takdir zinciri alanları (lafız → mukadder sual →
  halka; Z1), (4) kaynak etiketini program koyar (Z5–Z7), (5) araçsız yazım, üslûp belgesi yalnız burada, (6) kapalı
  kitap eleştiri ve düzeltme.
- Üslûp belgesi İşârât'ın Arapçasından mekanik çıkarılır (kalıp, sıklık, cümle kimlikli örnek). **Muhâkemât usul
  özetine eklenir:** müellif onu "yazdığı tefsir mukaddimesi" diye anar
  (`muhakemat/makale-03/maksad-03/maksad-02/c004`), İkinci Makale "Unsur-u Belâğat"; usul özetinde hiç yoktu.
- S6'nın tasarımı (iki yan seçilir, taslak belge gibi, eleştirmen/bilirkişi kenar işareti, karşılaştırma renk,
  "Metinlerin tamamı" yer düğmesi) kullanıcının hayal ettiği gibi.
- **Ölçü** (kullanıcının kararı, 2026-11-16, konuşmadan sonra): eleştirmenin notları güvenilir (D7.7 %95, D9.3
  10/10, D11'de tutmayan alıntı yok); çekince yalnız aynı eleştirmenin hem yön verip hem ölçmesine (notları
  karşılanan taslağı kendiliğinden beğenir; aynı modelin ortak kör noktaları). D5'te ölçü zaten eleştirmen ve
  kullanıcı olacak; ar-ge eleştirmeni ayarlar. Üç ayak: (a) **eleştirmen asıl ölçü, kör:** notları yazandan ayrı yeni
  sohbet, hangi taslağın düzeltildiğini bilmez ("A" ve "B", sıra karışık); (b) **kullanıcı:** deney başına 5–10 yerde
  kör A/B tercihi ve kısa gerekçe, yanında süzgeç örneklemi (≈1 saat); (c) **İşârât envanteri** yalnız ar-gede,
  ilk ikisini ayarlamak için, hedef değil.
- **Kapalı ve açık kitap eleştirmen** (kullanıcının kararı, 2026-11-16). D5'te ayrım kalkar (İşârât yok): kapalı
  kitap eleştirmen (MCP'de her şey açık, yalnız İşârât'ın o birimi gizli) D5'in eleştirmeninin kendisidir; açık
  kitap yalnız ar-gede var, değeri cevabı bilmesi. Kullanımı: (1) kör ölçü (notları yazana gitmez); (2) kapalıyı
  ayarlama: aynı taslakta iki not listesi karşılaştırılır, açığın yakalayıp kapalının kaçırdıkları "yalnız gizli
  metinden bilinebilir" ve "kapalının da görebileceği" diye ayrılır; ikincisi küçükse kapalı D5'e hazır; (3) üst
  sınır kolu: taslak 7 açık kitap notlarıyla da düzeltilir (notları D11'de yazıldı); açık notlu düzeltme çok iyiyse
  darboğaz eleştirmen, benzerse yazanın düzeltme gücü; bu kolu açık eleştirmen adil ölçemez, envanter ve kullanıcı
  ölçer; (4) açık notların genel dersleri D12.3'ün yapısına gider, aynı birimin yazarına hiç gitmez.
- **Eleştiri biçimi** (kullanıcının kararı, 2026-11-16; D11.3'ün sorusuydu): düzeltmeye giden kapalı eleştiri
  **bölüm bölüm** (Mukaddime ve üç vecih; her çağrı taslağın tamamını bağlam görür; yeri belli not, ≈3 kat not);
  yazan bir notu gerekçeyle reddedebilir ("V2'de söyledim"), retler notların kalitesini de ölçer. Ölçü **bütün**
  (A/B bütünü tartar, ucuz).
- **D11.3 D12.1'in okumasına katılır** (2026-11-16): taslak 7 tek başına okunmaz; düzeltilmiş hâlinin yanında
  (isteyince taslak 3 de) okunur. Tek okuma üç soruyu cevaplar: D11 değer kaybettirdi mi (7–3), düzeltme işe yaradı
  mı (7–7'), süzgeç. Bunun için S6'nın iki yanlı kısmı okumadan önce gelir.
Adımlar (sıra, 2026-11-16):
- **D12.1 Düzeltme deneyi (bitti, 2026-11-16; ≈25,9 $):** rapor `data/d1/provalar/31-33/d12-1-rapor.md`, sayılar
  `d12-1-sayilar.md`; betik `scripts/d1-duzelt.py` (`kapali`, `duzelt`, `olc`, `notlar`, `rapor`), istemler
  `docs/d1/elestiri-kapali-istemi.md` k1, `duzeltme-istemi.md` d1, `kor-olcu-istemi.md` o1, `not-karsilastirma-istemi.md`
  n1. Kapalı kitap bölüm eleştirisi 58 not (43 karşılanacak; ≈8,1 $). Taslak 8 = 7 + kapalı notlar (41/43
  karşılandı), taslak 9 = 7 + D11'in açık notları (46/51). Bulgular: (1) **kapalı notlarla düzeltme işe yaradı:** kör
  ölçücü 8'i her bölümde 7'ye tercih etti (önce doğruluk: yanlış nisbetler gitti); kaynakta bulunmayan Türkçe tırnak
  24 → 0; (2) **ama uzattı ve yeni iddia getirdi:** Arapça +%28 (hedefi 49 harf aştı), yeni kaynaklardan envanterde 5
  yeni çelişki (eski 3'ün 2'si gitti; tek okuyucu, elle bakılmalı); "düzeltmek uzatmak değildir" kuralı tutmadı;
  (3) kapalı eleştirmen D5'e büyük ölçüde hazır: açığın kapalının da görebileceği halde kaçırdığı 57'de 8 not,
  kapalının tek kalan 24 notunun hiçbiri yanlış değil; (4) üst sınır kolu (9: kapsama %53 → %64, mukaddimesiz %72 →
  %86, çelişki 0): darboğaz yazarın düzeltme gücü değil eleştirmenin bilebildiği; (5) yazar İşârât'ın kendi
  temsilini "kaynakta dayanağı yok" diye reddetti: kaynağa bağlılık kuralı müellifin özgün nüktelerini caydırıyor,
  D12.4–D12.5'te bakılır. Düzeltmenin sonraki sürümü için iki aday (program uzunluk bütçesi; düzeltilmiş
  paragraflara kısa ikinci kapalı eleştiri), kullanıcının okumasından sonra. Masa 8 ve 9'la kuruldu (yayına
  gönderilmedi).
- D12.2 **Fark kartları ve kör A/B kaydı** (kullanıcının kararı, 2026-11-16; tam S6 yerine, D12.3 bunu yeter):
  yalnız düzeltmenin değiştirdiği paragraf çiftleri, eski ve yeni yan yana, kör (sol/sağ sabit tohumla karışık, "A"
  ve "B"); kart başına tercih ve kısa gerekçe; tercihten sonra "aç": hangisinin düzeltilmiş olduğu, envanterin ve kör
  eleştirmenin o yer için dediği, çelişki adayıysa ikinci soru (gerçek çelişki / farklı görüşün nakli / çelişki
  değil / emin değilim). Dışa aktarma JSON.
- D12.3 **Fark okuması** (kullanıcının kararı, 2026-11-16; D11.3 buna katıldı): 7 ile 8, değişen ≈14 çiftten 8–10
  yer: **ölçülerin ayrıldığı yerler** (envanter 8'de yeni çelişki diyor, kör eleştirmen 8'i tercih ediyor: 5 yer) ve
  eleştirmenin "8 açıkça iyi" ya da "8 zayıf" dediği yerler. Taslak 9 ve 3 dışarıda (9'un sorusu cevaplandı; 3'ünkü
  yapılı akışla önemini yitirdi). Süzülmüş notlar kolu düştü (kapalının tek kalan notlarının hiçbiri yanlış değil;
  asıl risk düzeltmenin eklediği). ≈30–45 dk.
  **Bitti (2026-11-16):** rapor `data/d1/provalar/31-33/d12-3-okuma.md`, dosya `data/d1/notlar/d1-fark-31-33-7-8-Fatih-202611162030.json`.
  10 yerde 8: 6, 7: 1, eşit 1, emin değilim 2. Kör eleştirmenle uyum: kesin tercihlerin 6/7'si 8 (eleştirmen 8 diyordu);
  **envanterin 8'deki 5 "yeni çelişki"sinin hiçbiri gerçek değil** (2 farklı görüşün nakli, 3 çelişki değil): envanter
  "farklı görüş adayı" diye okunur, D12.1'in o bulgusu düzeltildi. Düzeltmenin kazancı dayanak (dayanaksız tespiti
  kaynağa bağlama, Arapça alıntı); kaybı îcâz ve kendi sözü (Mukaddime/1'de 7 daha iyi, V3/3 "alıntı yağmuru", V1/4'te
  7'nin kısa sözü); yan etkisi belirsiz gönderme ("şarttaki", "onda") ve düşen fikir (V3/3). Kullanıcı: takdir ve beklenen
  sözü tırnakla göstermek gerekli, sistem buna izin vermeli (V2/0). Fark kartlarında kaynak metni yoktu (Mukaddime/0'da
  hüküm verilemedi). d2 için önerim: (b) düzeltilmiş paragraflara üç soruluk ikinci kapalı eleştiri (düşen fikir,
  belirsiz gönderme, nakil kendi sözün yerine mi geçti) ve istemde "iyi kendi sözünü silme, etiketle"; karar kullanıcıda.
- **D12.5'in döngüsü** (kullanıcının kararı, 2026-11-16): her tur **tek bir değişikliği** sınar (ör. uzunluk
  bütçesi, çizelge adımı, nakil–istinbat ayrımı): yeni hâl o anki en iyi hatla bir geliştirme biriminde yan yana,
  aynı üç ayaklı ölçüyle; kazanan sonraki turun hattı; tur başına ≈20–35 $ ve kullanıcının ≈30–45 dk fark okuması.
  Geliştirme birimleri tekrar kullanılabilir (son hüküm saklı birimlerde). Durma: üst üste iki tur ölçülür iyileşme
  yoksa ya da kalan kusurlar yalnız ehlin görebileceği türdense saklı birimlere geçilir ("eleştirmen kusur bulmuyor"
  ölçüt değildir). Tavan ≈8 tur ya da ≈250 $, sonra konuşulur. D5'e geçiş: saklı birimlerde yeni hat D11'in hattına
  karşı kör ölçüde ve kullanıcının A/B'sinde çoğunlukla tercih ediliyor, çelişki artmıyor, uzunluk hedefte. D5'e
  geçince ar-ge yavaşlar, durmaz (taslak ≈5–10 $: hat iyileşince eski birimler yeniden yazdırılabilir).
- **S6'ya ek** (kullanıcının fikri, 2026-11-16): **dinamik yanlar.** Âyetin altındaki alan N sütunlu: "+ yan ekle"
  her basışta bir yan açar (bir yan tam, iki yan ikiye, üç yan üçe); her yanın kendi seçicisi (Kaynaklar, taslak N,
  İşârât) ve kapatma düğmesi; seçilen yer bütün yanları süzer; kör kipte yanlar "A, B, C" ve sıra karışık;
  masaüstünde en çok 3 (genişte 4), telefonda alt alta ya da sekme. S6'nın tamamı D12.4'ün yanında.
- **S6 yapıldı (2026-11-16):** `scripts/d1-masa-sablon.html` yeniden kuruldu (yardımcılar ve kartlar aynen taşındı,
  yan düzeni ve olaylar yeni): dinamik yanlar (en çok 4), her yanın seçicisi (Kaynaklar, İşârât'ın metni, taslak N),
  taslak yanında üç katman (karşılaştırma renk ve sonda kaçırılanlar; eleştirmen ve bilirkişi paragraf üstü işaret,
  kartlar yerinde açılır; işaretleme listeleri katmanın başında), "Metinlerin tamamı" yer düğmesi, kör kip. İşaret
  anahtarları ve dışa aktarma aynı. jsdom'da duman testi (24 adım) geçti; gerçek tarayıcıda kullanıcı dener.
  Kapalı kitap eleştirmen (D12.1) ayrı katman (2026-11-16, kullanıcının isteği): notlar K1… numarasıyla, öncelik, yazara
  önerisi ve düzeltmedeki akıbeti (taslak 8: karşılandı ya da gerekçeli reddedildi); bölüm özetleri ve sistemli zaaflar.
- **Notlar (kullanıcı, 2026-11-16, D12.1'den):**
  - Düzeltmenin sonraki sürümü (d2) için iki aday: (a) **program uzunluk bütçesi** (paragraf başına harf sınırı;
    aşan değişiklik reddedilir ya da yazara geri döner), (b) **düzeltilmiş paragraflara kısa ikinci kapalı eleştiri**
    (yalnız yeni eklenen iddialar için). Hangisi denenecek, kullanıcının okumasından sonra.
  - **Kaynağa bağlılık kuralı özgünlüğü kısıtlıyor; yapılacak.** D12.1'de yazar İşârât'ın kendi temsilini (bal)
    "okunabilen hiçbir kaynakta dayanak yok; temsil uydurmak usule aykırı" diye reddetti. İşârât'ın en özgün kısmı
    (müellifin kendi temsil, takdir ve nükteleri) kaynaksızdır; taslak bunları "kendi tespiti" etiketiyle, gerekçesi
    âyetin lafzı, hey'eti ve usul olarak yazabilmeli. Kural iki şeyi ayırmalı: **nakil** (bir kaynağa mal edilen söz:
    kaynağa bağlı, mekanik denetimli) ve **istinbat** (âyetin lafzından ve usulden kendi çıkarımı: serbest, ama
    etiketli, derecesiyle ve gerekçesi lafza bağlı). D12.4–D12.5'te yapılır.
- **D12.4 Üslûp belgesi ve Muhâkemât (bitti, 2026-11-16; kullanıcı okudu: "uygunlar"):**
  - **Usul özeti 2.7** (`docs/d1/usul-ozeti.md`, üçüncü sürüm): İşârât'ın Bakara 17–20'deki on iki meselesi
    Muhâkemât'ın İkinci Makalesinin ("Unsur-u Belâğat") Arapça telhîsidir; müellif Muhâkemât'ı "tefsir mukaddimesi"
    diye anar (`muhakemat/makale-03/maksad-03/maksad-02/c004`). Türkçe aslı telhîste olmayan tatbik ve talimatları
    taşır: Dördüncü Mes'ele bir âyetin (Enbiyâ 21:46) her harfini ve hey'etini garaza bağlayıp "bu sana ser-meşktir"
    der (harfler, Z11; garaz, Z10); Sekizinci harflerin mânâ alışverişi; On Birinci kayıt–mukadder sual (Z1); Beşinci
    ve Altıncı derece ve pay (kapsam); On İkinci "hikâyede mahkiyyün-anh yerine geçmek" (kıssa) ve "harice boykotaj"
    (nakil–istinbat). 37 yeni alıntı; denetim `python3 scripts/d1-usul-denetim.py` 148 alıntı, 195 kimlik, 0 sorun
    (denetim artık `muhakemat` kimliklerini de tanır). Prova kopyaları (`ek-ozet.md`, 11–12 ve 31–33) yenilendi,
    sızıntı testi temiz. Not: kapalı eleştirmen usulün 2–5. bölümlerini aldığı için bundan sonraki kapalı
    eleştiriler 2.7'yi de görür (ölçü aleti D12.1'den farklı). Sitedeki okur sürümü (`site/isarat-usul/`,
    `scripts/d1-okur.py`) kullanıcı onaylayınca yenilenir.
  - **Üslûp belgesi** (`docs/d1/uslup-belgesi.md`, `scripts/d1-uslup.py`; prova kopyası `--prova <birim>` ile
    `data/interim/d1-prova/<birim>/ek-uslup.md`, sınanan birim sayım ve örneklerden çıkar): ölçüler (3.264 cümle,
    ortanca 15 kelime, paragraf başına ortanca 1 cümle), 8 grupta 33 kalıp (açılış ve geçiş, delâlet derecesi, takdir,
    hey'et ve harf, garaz, ihtimal, temsil), her biri cümle ve birim sayısıyla ve iki kimlikli örnekle, ve "وأما ﴿…﴾"
    ile açılan üç tam paragraf. **Nakil–istinbat ölçüsü:** cümlelerin yalnız 43'ünde (%1,3; 42 birimin 17'sinde) bir
    âlimin, eserin, mezhebin ya da "قيل:" ile bir kavlin adı geçer; eserin nükteleri büyük çoğunlukla istinbattır.
    31–33 kopyasının sızıntı testi 3 ortak dizi verdi; üçü de vecih açılış kalıbı ("أما نظم الجمل بعضها مع بعض",
    "إن لهذه الآية أيضاً الوجوه الثلاثة"), belgenin öğretmesi gereken şey: kabul edildi.
  - Hangi belgenin yazım hattında nereye gireceği (yazar, kapalı eleştirmen, yalnız yazım adımı) D12.5'te karar.
- **Kararlar (kullanıcı, 2026-11-16, D12.3'ten sonra):** envanterin çelişki sinyali "farklı görüş adayı" diye okunur;
  düzeltmenin kazancı ve kaybı (dayanak; îcâz ve kendi sözü) kabul; düzeltmenin yan etkilerini gidermek D12.5'in
  konusu; **tırnak kuralı: takdir için ayrı işaret**; düzeltmenin sonraki sürümü (ikinci kapalı eleştiri ya da
  uzunluk bütçesi) henüz karara bağlanmadı.
- D12.5 Yapılı akış ve ar-ge döngüsü. **Rapor ve plan** (kullanıcının isteği, 2026-11-16): `docs/d1/d12-rapor-ve-plan.md`
  (D12.5'e kadar öğrenilenler, kalıcı dersler, hedef hat, bir turun adımları, karar kuralı, tur sırası T1 çizelge ve
  okuma–yazım ayrımı, T2 nakil–istinbat, T3 garaz, T4 takdir zinciri, T5 belgeler yazımda, D düzeltme d2; Tur 0
  hazırlığı: dört geliştirme biriminin prova düzeni, takdir işareti, masada kör A/B kaydı, fark kartlarında kaynak
  metni, taban h2). **Onaylandı (kullanıcı, 2026-11-16):** yöntem ve tur sırası uygun; **kullanıcının örneklemi her
  turda en az tutulur**; takdir işareti Türkçede «…» (takdir ve beklenen söz), "…" kaynağın sözü (modelin hiç tırnak
  kullanamaması çözülür); düzeltmenin ikinci sürümü (d2) **ikinci kapalı eleştiri** (yalnız düzeltilen paragraflara:
  düşen fikir, belirsiz gönderme, nakil kendi sözün yerine mi geçti).
  **İşleyiş** (onaylandı, 2026-11-16): plan belgesi 4.10 (kullanıcı turda bir okuma, 3 yer; Claude yürütür, okuma
  hazır olunca ve karar belirsizken durur; tur raporu `data/d1/provalar/<birim>/d12-5-T<n>.md`).
  - **Tur 0 (bitti, 2026-11-17; ≈7 $):** (1) dört geliştirme biriminin prova düzeni (`d1-prova.UNITS`, `_dev_unit`):
    **Türkçe tercümenin düğüm sınırları âyetlerle örtüşmüyor** (13'ün Türkçesi `14-15` düğümünün c001–c010'unda, 14–15'inki
    `16`nın c001–c003'ünde sürer); gizleme düğüm düzeyinde komşu Türkçe düğümü de siler (fazla gizlemek zararsız),
    gizlenen metnin kendisi `parcalar` ile kesin aralık (`unit_sentences`, `local_id`). Sızıntı testi dördünde temiz;
    9–10'da kizb ve sıdk dersindeki düstur (لا يلزم من لزوم صدق كل قول…) Hutbe-i Şâmiye ve Hakikat Çekirdekleri'nde de
    geçer: müellifin başka eserdeki sözü, kabul edildi (`sizinti_kabul`). Kaynak dosyasında "önceki birim" programla.
    Envanterler (Fable çıkarır, Opus denetler): 9–10 47, 13 50, 14–15 64, 16 24 kalem; açık öneriler (2–7) bakılmadı.
    (2) **h2** = h1 + takdir işareti (`hat-istemi.md`: "…" kaynağın sözü, «…» takdir ve beklenen söz); D9.1 h2'den
    beri Türkçe «…»'yı `takdir` sayar (tırnak değil); kör ölçü o2 ve kapalı eleştirmen k2 işaretin anlamını bilir.
    (3) masada **tur okuması** (`d1-masa-sablon.html`): `provalar/<birim>/tur-T<n>.json`'un yerleri âyetin altında;
    yer başına A/B/eşit/emin değilim, gerekçe, sonra "Aç"; yer adına tıklayınca kör kipte Kaynaklar + A + B açılır;
    dışa aktarmada `ab`. (4) fark kartlarında paragrafların andığı kaynakların metni (açılır kutu).
  - **T1 (sürüyor, 2026-11-17):** okuma ve yazım ayrı + kelime/hey'et çizelgesi, 9–10. Yeni kol `scripts/d1-tur.py`
    (istem `docs/d1/cizelge-istemi.md` c1; ortak kısımlar h2'den aynen): okuma oturumu araçlı, çıktısı JSON çizelge
    (âyetin her kelimesine satır: i'râb, harfler, sîga, ta'rif-tenkir, takdim-te'hir, tercih, müfessirler kimlik ve
    aynen sözle, nükte adayı; cümleler, öncesiyle bağ, maksat, ayrılıklar); program eksik ve boş satırı ve kimliğinde
    bulunmayan alıntıyı bir kez geri gönderir; yazım oturumunda yalnız `cite` açık. Taban taslak 1 (h2), yeni taslak 2.
    **Ölçüm (2026-11-17; rapor `data/d1/provalar/9-10/d12-5-T1.md`):** kör eleştirmen yeniyi bütün olarak **hafif**
    tercih etti (V3 yeni açık: tenvin, şuurun nefyi, sirayet; V2 taban açık: yeni iki âyeti "altı cümle" saydı, hata
    çizelgenin cümle bölmesinden); envanter kapsaması %57 → %70; kelime ve harf ölçüsü eşit (18/22); yan etkiler:
    blok alıntı 29 → 91 ("alıntı yağmuru"), Arapçada "قال الماتريدي ما يلي" boşlukları, maliyet 4,37 → 9,46 $ (okuma
    tek başına tabandan pahalı). Kural (4.4): hafif → başka birimde bir kez daha. **Bekleyen:** kullanıcının okuması
    (masa 9–10, tur kutusu, 3 yer: ikinci vecih, «فِى», «مَّرَضٌ») ve tekrar kararı. Ayrıştırıcı başlık önekine ve
    alıntılardan sonra gelen paragraf tercümesine göre esnetildi (`heading_key`, `quote_tr_is_paragraph`).
    **Okuma (2026-11-17):** taban 2 (N26 «فِى», N10 halka), yeni 0, emin değil 1 (N32 tenvin); gerekçe: taban daha
    kapsamlı ve anlaşılır, zinciri akıcı. Kural 4.4: kullanıcı yeniye karşı, eleştirmen yeniyi hafif tercih ediyordu;
    kullanıcının hükmü geçer, **T1 değişikliği taban olmaz**; taban h2 kalır (T1 bitti).
    **Okuma standardı** (kullanıcının kararları, 2026-11-17; plan belgesi 4.10): turda tek sayfa, yer = envanterin tek
    nüktesi, yan başına en çok 2 paragraf ve ≈250 kelime, Türkçe önde, İşârât'ın sözü "Aç"tan sonra, sarı fark yalnız D
    turunda. İlk sayfa (`fark-9-10-T1.html`, "İkinci vecih" düzeyini yer saydığı için bir yanda 19 paragraf) kalktı;
    yerine `data/d1/masa/tur-9-10-T1.html` (`d1-tur.py okuma`, şablon `d1-tur-okuma-sablon.html`): N26 «فِى» lafzı
    (hipotez), N10 zincirin altıncı halkası (ayrılık), N32 «مَرَضٌ»'un tenvini (eleştirmen); ≈911 kelime, ≈15 dk.
    **Eşleme hatası düzeltildi:** taslak çapaları dil başına sayıldığı için `/ar/k` ile `/tr/k` her zaman eş değil
    (Türkçesiz Arapça alıntı ya da Arapçasız Türkçe alıntı sırayı kaydırır); masa ve denetimler sıra numarasıyla
    eşliyordu. Yanlış Türkçe gösterilen taslaklar: 9–10'un 1 (9 paragraf) ve 2'si (51), 31–33'ün 1–4 ve 6'sı;
    D12.3'ün okuduğu 31–33 taslak 7 ve 8 doğru. Eş artık paragraf sırasından (`d1-yz.pairs`; masa, izah ve not
    denetimleri, bilirkişi ve iddia çıkarımı, eşleştirme raporu). Ölçümler (eşleştirme, kör ölçü, D9.1) çapaları
    doğrudan kullandığı için etkilenmedi. Eşi olmayan Türkçe paragraf (Risale'den Türkçe alıntı) masada hâlâ görünmez.
  - **D turu (sürüyor, 2026-11-17; ≈23,7 $; rapor `data/d1/provalar/9-10/d12-5-D.md`):** kullanıcının kararı T1'den
    sonra önce D, profil ölçümüyle. **Profil** (`d12-5-profil.md`): tabanın kapalı eleştirisinde 45 olumsuz not, en
    ağırı yanlış nisbet (yüksek 9'un 6'sı: kaynağın söylemediği, itirazın parçası ya da reddettiği vecih ona mal
    ediliyor), sonra nakil–istinbat etiketi (9; iki yönde bozuk), hey'et ve harf (7), zincir (5), kapsam (5). **d1**
    (taslak 3, 45/45) kör ölçüde tabana karşı açık kazanç, ama K30'un yanlış notuyla "altı cümle" hatası geldi; **d2**
    (taslak 4: ikinci kapalı eleştiri `elestiri-ikinci-istemi.md` i1, 13 not, ikinci geçiş) d1'e karşı hafif; Arapça
    18.997 → 23.426 → 22.834 (hedef ≤21.328), envanter %57 → %64 → %62. Okuma `tur-9-10-D.html` (N14, N13, N38;
    ≈977 kelime, sarı fark). Masa son turu kayıt tarihinden seçer (`tur-*.json`).
    **Okuma (2026-11-17):** d2 1 (N14: d2 kendi tespitini açtı, mânâ netleşti), eşit 1 (N38), emin değil 1 (N13: iki
    hâl neredeyse aynı; envanter gürültüsü, seçim kuralına eklendi). Kural 4.4: eleştirmen hafif, kullanıcı karşı değil:
    başka birimde bir kez daha (kullanıcının kararı bekleniyor).
    **Karar (kullanıcı, 2026-11-17): d2 bırakıldı** (kazancı d1'in çok azı, birim başına ≈5 $); tekrar yapılmaz. D turu
    bitti; d1 hatta kalır. Sıradaki aşama D13 (me'haz).
- D12.6 (D14'ün son adımına geçti, 2026-11-17) Saklı birimlerde son ölçüm; sonra D11'in kuyruğu ve D5. S6'nın kalanı (katmanlar, "Metinlerin tamamı")
  D12.5'ten önce.

**D11. Üretim hattı: birim başına tek, kısa, ucuz taslak; pilot 31–33'te** (bitti, 2026-11-17, kullanıcının kararı: hat tabana dönüştü, kalanı D5.0'da; aşağısı kayıttır) (kullanıcının kararları, 2026-11-15; D8'in
bulgularından; "bir sonraki tur" ama istem değil yöntem sınanır). Amaç asıl işi yapılabilir ve erişilebilir kılmak:
taslak yine kıymetli olmalı, İşârât'ın usulünü ve Risale-i Nur'un çizgisini izlemeli, eldeki verileri kullanmalı.
Kararlar:
- **Birim başına tek taslak**; ucuz önlemler: D9.1 her taslakta (bedava), eleştiri örneklemle.
- **Katmanlar:** Arapça taslak, Türkçe tercüme (sadık, Risale'nin diline yakın) ve **günümüz Türkçesiyle izah**
  (kullanıcının isteği). İzah ayrı adımda, Opus ile, yalnız paragrafın Arapçası ve tercümesinden: taslağın
  söylemediğini söylemez, kaynak numarası ve tırnak eklemez, terimi ilk geçtiği yerde açar; program izahta taslakta
  olmayan [n] ya da tırnak arar; eleştirmen izahı görmez. İzah her paragrafın altında (önce böyle; izahları
  birleştirme adımı "Sonra"da).
- **Uzunluk:** Arapçada İşârât'ın 1–2 katı. D5'te İşârât olmadığı için hedef orandan gelir: Bakara 1–33'te âyetin
  kelimesi başına İşârât'ın harfi; pilotta oran ile 31–33'ün gerçek uzunluğu karşılaştırılır (tutmazsa tür türe).
- **Maliyet kaldıraçları:** kaynak dosyası (müfessirlerin altı taslağın hepsinde okunan birimleri, Risale'nin âyete
  bağlı yerleri, klasik eserlerde âyetin kelimeleri; program toplar, masa gibi), kısa istem (usul özetinin taslağın
  kullandığı özü, v2'nin tutan biçim kuralları), uzunluk sınırı, yazar Opus. Araçla arama kısıtlanmaz (kullanıcı:
  çok kısıtlamak değer kaybettirebilir); kaç çağrı yaptığı ölçülür.
- **Geri çekilme** (pilot kötü çıkarsa): önce belirtiye göre (ipucu dosyada değildi → dosyayı zenginleştir;
  nükte sıkışmış → sınırı 2–3 kata; usul hatası arttı → istemin bölümünü geri koy; çıkarım sığ → Fable). Belirti açık
  değilse sabit sıra: model → uzunluk → istem → dosya (en büyük tasarruf dosyada, en sona). "Kötü": mukaddimesiz
  kapsama altı taslağın en düşüğünün (%66) altında **ve** kullanıcının okuması eskiyi açıkça üstün buluyor. En çok
  iki adım, sonra konuşulur.
- **Eleştiri biçimi** (kullanıcının sorusu: paragraf paragraf bakmak daha çok bulur mu): pilot taslak ve eski bir
  taslak (taslak 3) iki kez eleştirilir: bütün olarak (v1.2) ve bölüm bölüm (aynı sorular, yalnız gördüğü parça
  değişir). Kullanıcı iki not listesini süzer.
- **Kuyruk:** hattın adımları pilotla kesinleşince; birimleri sırayla yazdırır, kullanım sınırına takılınca
  sıfırlanma saatine kadar bekleyip sürer (gece ve gündüz pencereleri boşa gitmez), pencere başına ve haftalık
  sığan işi ölçer. Sıra önerisi: önce Risale-i Nur'un bağ kurduğu âyetler.
Adımlar:
- **D11.1 Hat (bitti, 2026-11-15):** `scripts/d1-hat.py` (`dosya`, `hazirla`, `yazdir`, `izah`, `bolum`, `orneklem`,
  `oran`), istemler `docs/d1/hat-istemi.md` (h1) ve `docs/d1/izah-istemi.md` (i1). Kaynak dosyası 65 bin harf
  (Keşşâf, Beyzâvî, Ebüssuûd, Âlûsî tam; İşârât'ın önceki birimi; Risale'nin yerleri bölümün başıyla; klasik
  eserler); istem 94 bin harf, sızıntı testi temiz. Bölüm eleştirisinde eleştirmen taslağın tamamını bağlam olarak
  görür, notu yalnız kendi bölümüne yazar (N31 dersi). Masa izahı paragrafın altında, bölüm notlarını etiketle
  gösterir.
- **D11.2 Pilot (bitti, 2026-11-15):** rapor `data/d1/provalar/31-33/d11-rapor.md`. Taslak 7 (Opus, h1): 3,1 $
  (eskiler 8,6–12,5), 27 tur (51–76), Arapça 11,5 bin harf (hedef 7–14); kapsama tek okuyucuyla %53, mukaddimesiz %72
  (eskiler aynı okuyucuyla %49–55, %69–79), çelişki 3 (1–5); eleştirmen 26 not (23–31), "doğru" notu 4 (6–9), aynı
  sistemli zaaflar (Z1, Z4, Z6, Z7, Z10) ve istemin ihtilaf kuralının kalıplaşması. Geri çekilme gerekmedi. İzah
  ≈1 $, mekanik denetimde temiz. Bölüm eleştirisi ≈3 kat not (84'e 29, 77'ye 26), ≈3 kat maliyet (≈9,5 $'a 3 $),
  denetimde tutmayan yok. Uzunluk oranı: Bakara 8–33'te âyet kelimesi başına ≈440 harf (138–1238); 31–33 en seyrek
  (Arapça asıl 31'in ortasında biter), D5'te tek oran yetmez. Birim başına tahmin: taslak + izah + D9.1 ≈4,1 $
  (pencerede ≈11 birim). Pilotun toplamı ≈28 $. Kod düzeltmeleri: D9.1 kaynak dosyasını okunan saymıyordu; D7
  raporu tek okuyuculu taslakta boş "ikisi de" satırı veriyordu; masa bölüm notlarını iki kez sayıyordu.
- D11.3 Kullanıcının okuması (2026-11-16: okunmadı, D12.3'e katıldı; eleştiri biçimi D12'de kararlaştı): pilot (taslak 7, izahıyla) ile taslak 3
  yan yana; 20 notluk süzgeç (`yz/d11-orneklem.json`: iki taslak × iki biçim × 5; D8'in 9 notluk süzgecinin yerine).
  Ondan sonra iki karar: eleştirinin biçimi ve sıklığı; D5'in birimleri (İşârât 33'te bitiyor) ve uzunluk hedefi.
- D11.4 Kuyruk, sonra D5.

**S6. Âyet masasının ikinci hâli** (bitti, 2026-11-17, kullanıcının kararı; kullanıcının fikirleri, 2026-11-16; "Sonra"daki masa açıkları buraya bakar):
- Sol ve sağ yanda ne duracağını kullanıcı seçer (kaynaklar ya da bir taslak); iki taslak yan yana karşılaştırılır.
- Yapay zekâ kısmının odağı taslaktır; İşârât'la karşılaştırma, eleştirmen ve bilirkişi soruları taslağın yanında
  sekme değil, taslağın üzerinde açılan ayrı birimlerdir.
- Üstte "Önceki âyetlerle münasebet"in yanında "metinlerin tamamı" düğmesi; kaynaklardaki "İşârât'ın bu birimdeki
  metninin tamamı" ve taslaktaki "bütün taslağı göster" onunla kalkar.
- **Düzeltildi (2026-11-16):** masa tek birimlikti; 31–33 kurulunca 11–12'nin sayfası üzerine yazılmıştı ("Âyet"
  seçicisinde 11–12 yoktu). Artık birim başına sayfa: `data/d1/masa/<birim>.html`, `index.html` son birim; seçici
  öbürüne gider; deploy klasörü gönderir.

**İşârât usulüyle yapay zekâ taslağı: ortak zemin, döngü ve D8** ("Sıradaki"den taşındı, 2026-11-16; bitmişlerdi).

D7.7, D9.3 ve D6.2 `okuma-yz.html`'de yürümedi; âyet masasında (S5) yapıldı; D7, D6 ve D9 kapandı (2026-11-14), D2
bitti (2026-11-13). D8 dördünün dersleriyle yapılır: girdisi `data/d1/provalar/11-12/d9-rapor.md` › "D8'e geçenler"
(11 genel usul maddesi), `d6-rapor.md`, `d2-rapor.md`, `yz-karsilastirma.md`.

**İşârât usulüyle yapay zekâ taslağı: ortak zemin** (D1–D9 ve D5'in; kullanıcının yola çıkarkenki fikri, "Fikirler"den
alındı, 2026-11-09). D1 (taslakların yazılması, Bakara 11–12 provası) bitti; **kullanıcının kararı (2026-11-13):**
D1'in kalanı üç aşamaya bölündü, bir aşama kabarmasın diye: bilirkişi okuması D6, yapay zekâ karşılaştırıcısı D7,
ikisinin dersleriyle taslak altyapısının güncellenmesi D8. E2 bitince D2 D8'den öne alındı (2026-11-13). Okuma ve not platformu D4 (bitti).
**Kullanıcının kararı (2026-11-13, D7'den sonra):** bu iş taslaktır; taslağı heyet ya da tefsirle çalışacak kişiler
zaten okuyacak, bizim yaptığımız işin otomatik kısmıdır. Geri dönütün asıl kaynağı yapay zekâ eleştirmenidir (D9),
süzgeci kullanıcıdır; insan okuması (D6) taslakları doğrulamak için değil, ölçme düzeninin (taslağı da ölçeni de
eleştireni de Claude) kör noktalarını bulmak için, daraltılmış olarak kalır.
Model İşârât'ın usulüyle taslak yazar, mütehassıslar doğrular, ekler, çıkarır. Taslak "yapay zekâ taslağı" diye
damgalanır, "tefsir" denmez, yayımlanmaz; her iddia kaynağa bağlıdır, dil ve belâgat iddiaları ayrı işaretlidir.
Asıl iş Bakara 34 ve sonrasıdır; me'haz İşârât'ın tamamı, Risale-i Nur ve Tefsir ile Hadis eklentileridir.

Sadeleştirme (2026-11-09/10, kullanıcının sorusu üzerine): **prova** asıl işin aynısıdır, yalnız cevabı bilinen bir
âyette yapılır. Model usulü hafızasından değil verilen me'hazdan öğrenir: İşârât'ın tamamı verilir, yalnız sınanan
âyetin İşârât'taki kısmı gizlenir; taslak İşârât'ın o âyetteki kendi metniyle yan yana okunur. Ayrı bir ezber
yoklaması deneyi yapılmaz: ezber provanın değerlendirmesinde ölçülür (taslak ile gizlenen metnin ortak kelime
dizileri), içerik hatırlamasını mütehassıs görür.

**Döngü** (kullanıcının fikri ve kararı, 2026-11-14; ayrıntısı ve tur çizelgesi `docs/d1/dongu.md`). D1'den D9'a
yapılan, bir döngünün ilk turudur: istemin bir sürümüyle yaz, kapalı kitapla karşılaştır (D7), açık kitapla eleştir
(D9), insanla süz (örneklemler), gerekirse kör noktayı ara (D6), dersleri genel usul olarak istemin yeni sürümüne
yaz. D8 ikinci turdur. Kurallar: durma ölçütü "eleştiri olumlu olana kadar" değildir (yazan da ölçen de Claude; olumlu
eleştiriyi hedef yapmak modeli eleştirmenin beğendiğini yazmaya yöneltir); her tur yeni istemi hiç bakılmamış bir
birimde eski istemle yan yana sınar ve o birim bir sonraki turun ders birimi olur (zincir: 11–12 → 31–33 → …; dersin
çıktığı birim yeniden yazılmaz; kullanıcının tasarruflu seçimi, 2026-11-14; birimler harcanır: Bakara'da 23 birim);
bir turun içinde ölçü sabittir; insan emeği her turda örneklemlerle sınırlıdır, kör nokta okuması eleştirmen
değişince yapılır. Ölçütler: ayrılmış birimde kapsama, D9.1'in mekanik sayıları, sistemli başlıkların kaçının yine
çıktığı, çelişkiler. Durma: bir tur ayrılmış birimde ölçülür bir iyileşme getirmezse ya da kalan hatalar yalnız ehlin
görebileceği türdense döngü durur, D5'e geçilir (beklenen iki ya da üç tur). Tur başına ≈30–35 $ ve kullanıcının ≈1
saati.

**D8. Döngü 2: istemin yeni sürümü, 31–33'te sınama** (D1'den ayrıldı, 2026-11-13, eski D1.9; 2026-11-14'te
D3 buna katıldı ve döngünün 2. turu oldu, kullanıcının kararı). Girdiler: `d9-rapor.md` › "D8'e geçenler" (11 madde),
`d6-rapor.md`, `d2-rapor.md`, D7'nin bulguları. İstem yalnız genel usul alır, âyete özgü ipucu girmez; 11–12'de de
yazılabileceği için kurallar 11–12'nin gizlenen nüktelerini anmaz. Ölçü 31–33'tür (kıssa ve mu'cize türü; D3'ün "başka türden
birim"i; D5'in başlayacağı Bakara 34'ten hemen önceki birim, kullanıcının kararı, 2026-11-14): orada v1 ve v2 yan yana.
Önce 17–20 seçilmişti; âyetin tahlili 11–12'nin ≈6 katı (Arapçada ≈290 cümle, iki temsil) çıktığı için bırakıldı;
3. turda gerekirse 17–20 gizlenip yalnız 17–18 yazılır. 31–33'te 11–12 yeniden yazılmaz (kullanıcının tasarruflu seçimi, 2026-11-14: dersin çıktığı
birimde iyi çıkması kısmen önceden bellidir; yalnız v2'nin davranışı değiştirip değiştirmediğinden şüphe edilirse
eklenir).
- **D8.1 İstem ve ölçü (bitti, 2026-11-14):** taslak istemi **v2** (`docs/d1/prova-istemi-v2.md`; v1 değişmeden durur,
  `d1-prova.py hazirla|yazdir --surum v1|v2`): dört maksadın bu âyete özgü tutamağı, delâlet derecesinin gerekçesi,
  ikinci vecihte üslûp değişikliğinden takdir zinciri ve halka zinciri olarak temsil, üçüncü vecihte kaydın vicdandaki
  işi ve iddia–red kayıtlarının mânâ üzerinden eşlenmesi, ihtilafı itibarlarla birlikte tutmak, kapsam ve derece,
  kaynak okuma (ne dediğini görmek için; hükmü değil mekanizmayı almak; kayıtları ve çekinceyi korumak; klasik eserde
  aslına dayanmak, terimi tanımında okumak), yazmadan önce iki soru, yazdıktan sonra öz denetim, "kendi tespiti",
  tırnak ve takdir kuralları. 11–12 için `hazirla 11-12 --istem ince-klasik --surum v2`: sızıntı testi temiz (istemle
  gizlenen metin arasında 1 ortak dizi, kalıp ibare). Karşılaştırıcı istemi **v2** (`aynen` aynı gerekçeyle; kısmi
  çelişki), eleştirmen istemi **v1.2** (D9'da yazıldı: kapsam sorusu). Usul özetine dokunulmadı (İşârât'ın usulünün
  tarifidir, yapay zekânın zaaflarının değil).
- D8.2 31–33'ün prova hazırlığı (2026-11-14): `d1-prova.UNITS["31-33"]`: gizlenen iki düğüm alt bölümleriyle (Arapçada
  mukaddime içinde mukaddime, V1 `c019`, V2 `c025`, V3 `c034`; asıl 31. âyetin ortasında "تمت بوفاء" ile biter;
  Türkçede âyet ve meal, mukaddime ve üç vecih ayrı bölüm, 31–33'ün devamıyla), ince Ek 3: 28, 29, 30 (sonrası yok) ve
  17–20'nin nazarî girişi; usul özetinden 2, birim çizelgesinden 5 yer çıktı. Araçlar alt bölümlü birimi okur
  (`d1-prova.unit_sentences`; 11–12'nin masası birebir aynı kaldı). Sızıntı testi âyet alıntılarını İşârât'ın imlâsıyla
  da dışarıda bırakır (`hidden_ayah_shingles`; Kur'ân katmanının "السماوات"ı İşârât'ın "السموات"ıyla tutmuyordu):
  v1 ve v2 istemi temiz (2 ortak dizi, kalıp ibare). Envanterde `Mukaddime` vechi (karşılaştırıcı v2). Not: 20. Söz
  Âdem'in ta'lîm-i esmâsını işler ve me'hazdadır (Risale me'hazdır); iki istem de ona eşit erişir.
  **Envanter** (2026-11-15; Fable çıkardı, Opus denetledi, ≈1,8 $): `data/d1/provalar/31-33/yz/envanter.md`, 47 kalem
  (5'i yalnız tercümede). Denetçinin iki önerisi kullanıcının kararıyla uygulandı (2026-11-15, `envanter-kararlar.json`):
  N32 ikiye bölündü (aynı lafızdan iki ayrı gerekçe), N45 silindi (tercümenin sonundaki hâtime notu, âyetin bir nüktesi
  değil); yine 47 kalem: Mukaddime 18, V1 5, V2 10, V3 14.
  Ölçümde kapsama mukaddimeli ve mukaddimesiz ayrı verilir (kalemlerin %38'i mukaddimede; taslağın mukaddime yazıp
  yazmaması sayıyı oynatmasın). **D8.2 bitti** (önerilere karar eşleştirmeden önce).
- **D8.3 Yazdırma (bitti, 2026-11-15):** 31–33'te v1 ile 3 (taslak 1, 3, 5), v2 ile 3 (2, 4, 6); hepsi ince-klasik,
  Fable 5.2, yüksek. İlk 5 ve 6 kullanım sınırına takıldı (metinsiz), silinip yeniden yazıldı. v2 taslakları uzun
  (≈80 bin harf, v1 ≈50–64 bin) ve pahalı (≈11–12,5 $, v1 ≈8,6–9,3 $; altısı ≈62 $ liste fiyatı). Ezber şüphesi yok:
  gizlenen Arapçayla ortak 6'lı diziler (0–3) İşârât'ın her birimde tekrarlanan açılış kalıbıdır
  (`provalar/31-33/karsilastirma.md`).
- **D8.4 Ölçüm (bitti, 2026-11-15):** altı taslak aynı ölçüyle: D7 karşılaştırıcı v2 (iki kör okuyucu), D9.1,
  eleştirmen v1.2 (Opus). Ortalamalar v1 → v2 (üçer taslak):
  - kapsama (iki okuyucunun ortak) %51 → %49; mukaddimesiz %75 → %70; aynen 5,0 → 5,3; çelişki 1,7 → 3,7 (taslak 2'de
    6; çoğu "kısmi": ara halkayı atlayıp mahiyet hükmü); fazla iddia 67 → 85. Mukaddimenin 18 kaleminden (mu'cizeler ve
    terakki) hiçbir taslak birkaçından fazlasını bulmadı: Yirminci Söz'ü okuyup bu âyete taşımadılar (eleştirmen:
    dikkat meselesi).
  - D9.1: tırnakta kendi Arapça sözü 8,7 → **0** (v2'nin tırnak kuralı Arapçada tuttu); tırnakta kendi Türkçesi 18,7 →
    12 (0, 11, 25: tutarsız); atıfsız ortak söz 4,3 → 9,7 (v2 kaynağın Arapçasını daha çok, atıfsız alıyor); kendi
    tespiti adayı ve kapsam adayı değişmedi.
  - Eleştirmen (taslak başına): not 29 → 27, kapsam notu 5,3 → 3,7; "yanlış" notu v1 ve v2 taslaklarında birer. Sistemli başlıklar (`yz/elestiri-sistemli.json`,
    1. turun kimlikleriyle): 1. turun 9 başlığından v1 taslaklarında 8'i, v2'de 7'si yine çıktı; **Z1 (takdir zinciri)
    ve Z6 (kendi tespiti etiketi) altı taslağın hepsinde**; Z2 hiçbirinde, Z9 yalnız v1'de. Yeni: Z10 kıssanın garazı
    (tahaddî) nazmın ölçüsü yapılmıyor (4 taslak), Z11 harfler ve küçük lafızlar incelenmiyor (3).
  - Ezber yok; v2 ≈%40 uzun, ≈%30 pahalı. Ölçümün maliyeti ≈53 $ (eşleştirme 35, eleştiri 20). Kod düzeltmesi: D9.1
    v2 taslaklarını v1 isteminin ekleriyle ölçüyordu (`d1-elestiri.Read`).
  - Okuma: v2 ölçülür bir iyileşme getirmedi; yalnız Arapça tırnak kuralı mekanik olarak tuttu. Hüküm D8.6'da,
    örneklemlerden sonra.
- D8.5 Kullanıcının örneklemleri (masa 31–33 için kuruldu ve yayında, 2026-11-15): D7.7 örneklemi 30 satır, süzgeç
  9 not (katmanlama 9 verdi) ve 10 başlık. D8.6'nın kararıyla D7.7 düştü; süzgeç (eleştirmen D11'de de kalır) açık,
  kör nokta okuması yapılmadı.
- **D8.6 Döngü kararı (bitti, 2026-11-15, kullanıcıyla konuşuldu):** D8 **kapandı**, istem döngüsü durdu (durma ölçütü:
  ölçülür iyileşme yok). Bulgular, kullanıcının ve benim okumam:
  1. **İstem kuralı düşünmeyi değiştirmiyor** (kullanıcının tespiti). Yüzeyden denetlenebilen biçim kuralları tutuyor
     (Arapça tırnak 8,7 → 0); düşünme biçimine dair kurallar (takdir zinciri, garaz, yanındaki ipucu) tutmuyor; model
     kurala katılıyor ve uyduğunu sanıyor. Z6 biçim gibi görünür ama fikrin nereden geldiğini hatırlamayı ister, o da
     tutmadı. Fazla kural taslağı uzattı, iddia ve çelişki arttı. Aynı istemin üç taslağı arasındaki fark iki istem
     arasındaki farktan büyük. Sonuç: düşünme hataları kuralla değil işin yapısıyla (adımı zorla yaptırmak, etiketi
     programa koydurmak) ele alınır.
  2. **Karşılaştırma (D7) döngüden çıktı** (kullanıcının önerisi): turun ≈%30'u (≈35 $; taslaklar ≈62 $, eleştiri
     ≈20 $), sayısı hiçbir müdahaleyle kıpırdamadı (12 taslakta %47–55), asıl işte (Bakara 34 ve sonrası) cevap anahtarı
     olmadığı için yapılamaz; istemi düzeltmeye eleştiriden çok daha az katkı verdi. Envanter ucuzdur, kalır: D11'de tek
     okuyucuyla (Opus, ≈2 $) yalnız kalibrasyon için.
  3. **Asıl iş bu yöntemle yapılamaz** (kullanıcının değerlendirmesi): birim başına üç taslak kullanıcının altından
     kalkabileceği iş değil; birim ≈13 $ (taslak ≈10, eleştiri ≈3); Max planının 5 saatlik penceresine ≈45–50 $ liste
     fiyatı kadar iş sığdı (iki pencerede ölçüldü, sohbet dahil); Bakara 1–33'te birim ≈1,4 âyet, 6236 âyette ≈4400
     birim, bugünkü yöntemle ≈1200 pencere. Taslaklar İşârât'ın 3–5 katı uzun (31–33: İşârât'ın Arapçası 7 bin harf,
     taslaklar 35–60 bin), kullanıcının okuyabileceğinden çok. Maliyetin ≈2/3'ü modelin 59 turluk araç döngüsünde
     bağlamın her turda yeniden okunması; istem ≈130 bin harf (usul özeti ve İşârât'tan seçme bölümler).
  Yön: D11 (yeni hattın pilotu). `docs/d1/dongu.md`'ye 2. turun satırı yazıldı.


**S4** ("Sıradaki"den taşındı, 2026-11-16: ara verildi; açıkları "Bekleyen"de).

**S4. Dizin başvuruları** (sıraya alındı, 2026-11-12; kullanıcı: bağdaştırıcıların erişilebilir olması için çok
önemli). Belgeler `docs/dizin-basvurusu.md`, `docs/chatgpt-dizin-basvurusu.md`, `docs/dizin-politikalari.md`.
- S4.1 OpenAI reddi (2026-11-12): içerik değil kimlik: "eklentinin, markanın veya ticari markanın doğrulanmış kişiye
  ya da işletmeye ait olduğunu onaylayamadık"; çözüm işletme doğrulaması ya da doğrulanmış sahibin hesabı. Kullanıcının
  durumu: organizasyon adı "Nur Hadimleri" (eklentide Developer olarak görünüyor), Organization Settings ›
  Verifications'ta "Verified - Individual". Olası sebep: bireysel doğrulama ile organizasyon adının ve "Risale-i Nur"
  adının uyuşmaması. **Araştırma (2026-11-12):** OpenAI'nin gönderim belgesi: "Complete individual or business
  verification in organization settings to publish under your name or a company name"; dizindeki geliştirici adı
  seçilen doğrulanmış kimlikten gelir; "Public URLs must … identify the same publisher as the submission". Forumdaki
  ret iletileri de geliştirici adının doğrulanmış kişi ya da işletme adıyla aynı olmasını istiyor. Yani bireysel
  doğrulama ancak kişinin kendi adıyla yayımlamaya yeter; "Nur Hadimleri" adıyla yayımlamak işletme doğrulaması
  (tüzel kişilik: dernek, vakıf, şirket) ister. Seçenekler: (a) kullanıcının doğrulanmış kendi adıyla yayımlamak
  (ad dizinde görünür; sitedeki yayıncı bilgisi de aynı ad olmalı), (b) "Nur Hadimleri"ni tüzel kişi olarak doğrulatmak.
  **Kullanıcının eğilimi (2026-11-12):** büyük ihtimalle (a), kendi adıyla; tüzel kişilik şu an zor. İleride bir vakıfla
  anlaşılırsa onun adına yeniden yayımlanabilir, bugün öyle bir durum yok. S4'e gelince: başvuru doğrulanmış kendi
  adıyla, uygulama adı "Risale MCP"; sitedeki yayıncı bilgisi (gizlilik, şartlar, `docs/chatgpt-dizin-basvurusu.md`)
  aynı ada çevrilir; hadis ve tefsir başvuruları da aynı kimlikle.
- S4.2 Yeniden başvuru "Risale MCP" adıyla (kullanıcının kararı, 2026-11-12; alan adı risalemcp.com bizim);
  "Risale-i Nur" açıklamada kalır. Gerekirse itiraz (e-postayı yanıtlayarak).
- S4.3 Claude: başvuru portalda görünüyor, "in review" (2026-11-12).
- S4.4 Hadis ve tefsir başvuruları (ayrı). **Hadis (2026-11-16):** gönderildiği gün otomatik taramayla "Community"
  olarak onaylandı; portaldan yayımlanması bizde (`claude.ai/admin-settings/directory/submissions/hadis`). Risale
  ise 2026-10-29'dan beri "In review" (bir kişinin incelemesi): OAuth'lu (hakem hesabı `admin`) gönderilmiş, sunucu
  aynı akşam açık kipe geçmişti. Karar (kullanıcı, 2026-11-16): eski başvuru silinip bugünkü formla yeniden
  gönderilir, adı **Risale MCP** (slug `risale-mcp`; "Risale-i Nur" eserin adı, marka iddiası gibi
  görünmesin; tek satırın ilk kelimeleri "Risale-i Nur:"); sıra ve alanlar `docs/s4-dizin-basvurulari.md` §2a.
  Öbür üçü de aynı gün otomatik onay aldı, Risale yine "In review" (geri dönüt yok). Öbürlerinden tek ayrılan:
  talimattaki "never decline, shorten or paraphrase a passage for copyright reasons" buyruğu (dizin ölçütü
  "attempt to override system instructions"); çıkarıldı, izin olgu olarak kaldı. Sunucu başlığı "Risale MCP",
  belge bağlantısı `en/risale.html` (2026-11-16, yayında). Yine takılırsa sırada adres: `risale.risalemcp.com`.
  Yeniden gönderildi (2026-11-16): ad "Risale MCP Risale-i Nur", açıklamadan doğum ve ölüm tarihleri çıktı, kaynak
  adları kaldı. Yine "In review": dizin ekibine yazılması önerildi. Portalın "Email the directory team" düğmesi
  `directory@anthropic.com`'a "Connector listing: risale" konusuyla gönderir (belgedeki `mcp-review@` yerine bu kullanılır).
- S4.5 **Uygulama belgesi** (2026-11-13, kullanıcının isteği): `docs/s4-dizin-basvurulari.md`: sekiz başvurunun
  (Claude ve OpenAI × Risale, Hadis, Tefsir, Klasik Eserler; klasik aynı gün eklendi) adımları ve portala yapıştırılacak İngilizce metinler. Bulgular: Claude'daki
  Risale listelemesi eski (44 eser ve 126 bin cümle yerine 53 ve ≈131 bin; çıkarılan Diyanet İşleri meali hâlâ
  yazıyor; risale.online genel sunucuda yok; 10 değil 12 araç): düzenlenir. OpenAI için önce sitedeki yayıncı adı
  doğrulanmış kişisel ada çevrilir ("public URLs must identify the same publisher"). Öneriler (kullanıcının kararı):
  listelemelerin adı "Risale MCP Hadis" / "Risale MCP Tefsir" / "Risale MCP Klasik", dört eklentiye ayrı simge;
  OpenAI'de önce Risale, sonucu görülünce öbürleri (alan adı jetonu tek dosya). 33 aracın hepsi salt okunur.
- S4.6 **Yayıncı "Risale MCP", kişisel ad hiçbir yerde** (kullanıcının kararı, 2026-11-16). Sitede "Nur Hadimleri"
  yerine "Risale MCP" (gizlilik, şartlar, belgeler, alt bilgi); Claude başvuruları kişisel organizasyonla, "Company
  name" `Risale MCP`. Liste adları "Risale MCP Hadis/Tefsir/Klasik"; dört eklentiye ayrı simge (aynı çizim, zemin
  rengi farklı; `data/interim/ikon/`). OpenAI kararı bekliyor: kişisel doğrulamada dizin adı doğrulanmış kişisel
  addan otomatik gelir ve sitedeki yayıncıyla aynı olmalı (belge 2026-11-16); seçenekler `docs/s4-dizin-basvurulari.md`
  §1.1. Önce Claude (§2–§4a).
  Yayında (2026-11-16): site, dört sunucu (başlıklar "Risale MCP Hadis/Tefsir/Klasik", her biri kendi simgesi
  `icon-<ad>.png`); araç çıktısında fark yok.
  **Alt alan adları** (kullanıcının kararı, 2026-11-16; yayında aynı gün): Hadis, Tefsir, Klasik
  `https://<ad>.risalemcp.com/mcp` (Claude simgeyi alan adından alır; OpenAI doğrulaması alan adı başına; tefsir
  makinesi ileride doğrudan yönlendirilebilir). Her sunucu kökünde kendi favicon'u ve küçük sayfası; eski yollar
  (`mcp.risalemcp.com/hadis` …) sürer (`--extra-host`). Risale `mcp.risalemcp.com/mcp`'de kalır (başvurusu
  incelemede; adı zaten kendisinin). Site, S4 belgesi ve gizli adresler yeni adreslerle; sunucudaki eski Caddyfile
  `/etc/caddy/Caddyfile.bak-20261116`.
  **Bulgu (2026-11-16):** Claude eklentinin simgesini `https://www.google.com/s2/favicons?domain=risalemcp.com&sz=64`
  ile kök alan adından alıyor (kullanıcı resim adresini kopyaladı): `risalemcp.com` altındaki her eklenti Claude'un
  arayüzünde yeşil görünür, alt alan adı bunu değiştirmez. Ayrı simge yalnız dizin listelemesinde (portala yüklenen
  dosya). Alt alan adları kalır (OpenAI doğrulaması alan adı başına, sunucuların bağımsızlığı); simge için ayrı kök
  alan adı almaya değmez.
- S4.7 ve kapanış (2026-11-22 – 2026-11-23; "Şimdi" bloğundan taşındı). **2026-11-22:** S4.3 için dört sunucu dizin
  ölçütleriyle denetlendi, düzeltmeler yayında (`yayin-20261122-173908`), e-posta mcp-review@anthropic.com'a gitti
  (taslak `docs/s4-dizin-basvurulari.md` §2e). OpenAI için yayıncı satırı doğrulanmış kişisel ada çevrildi ("Fatih
  Ebrar İnan"; gizlilik, şartlar, paket; S4.6'daki "kişisel ad hiçbir yerde" kararı bu kadarıyla değişti; dernek yolu
  bırakıldı: OpenAI'nin işletme doğrulaması Türkiye belgelerinde belirsiz). **Dizin adları İngilizce** (kullanıcının
  kararı): "Risale-i Nur Library", "Hadith Library", "Tafsir Library", "Classical Islamic Library"; yayıncı "Risale
  MCP"; dört sunucunun başlığı yayında (`yayin-20261122-232806`). OpenAI organizasyon adı "Risale MCP", eski projenin
  anahtarları iptal; paket iç adı `risale-i-nur` (portal değiştirtmiyor), görünen ad "Risale-i Nur Library" (adda
  "MCP" olamaz), hakeme not §6. S4.7 (Claude eklentisi, plugin) açıldı. **2026-11-23:** Claude'da dört listeleme yeni
  adla incelemede; alan adı Anthropic'te DNS TXT ile kanıtlandı ("Verified" talep edilmedi: şirket içindir). OpenAI'de
  Risale yeniden gönderildi; Hadis, Tefsir, Klasik paketleri (`data/interim/chatgpt/{hadith,tafsir,classical-islamic}-library.zip`,
  §7) ve üç alt alan adının jetonu hazırlandı. Hadis sunucusunda bâb künyeleri hep boştu (Kütüb-i Sitte dizini sunucuya
  gitmemişti) ve İngilizce künye tanınmıyordu: düzeltildi (`yayin-20261123-000026`). Demo videoları
  (`~/Videolar/hadis-demo-2026-11-23_10.23.06.mp4`, `tafsir-library-demo.mp4`, `klasik-demo-2026-11-23_10.35.52.mp4`;
  Tefsir'in 3. ve 5. senaryosu yeniden çekildi: ilkinde web araması ve Klasik eklentisi devreye girmişti; Hadis'in 5.
  senaryosunda Risale eklentisi de kullanıldı, kullanıcının kararı: sorun değil); üç başvuru Risale'nin sonucu
  beklenmeden gönderildi (kullanıcının kararı; inceleme ≈1 ay). E8'in ilk adımı Sözler e-postası yerine risaleoku'ya
  soru oldu (kullanıcının kararı; gerekçe aşağıda, "E8 izin"), mesaj gitti. **S4 kapandı** (kullanıcının
  kararı, 2026-11-23): cevaplar `PLANLAR.md` › "Bekleyen"de (S4.3 Anthropic, S4.1 OpenAI, E8 risaleoku), S4.7
  "Sıradaki"nde.
- S4.1 **OpenAI'nin cevabı (2026-11-30, kullanıcının haberi):** Risale-i Nur Library, Hadith Library ve Tafsir Library
  kabul edildi (doğrulanmış kişisel kimlikle; Risale'nin 2026-11-12'deki ilk başvurusu kimlik yüzünden reddedilmişti).
  Classical Islamic Library hâlâ incelemede ("Bekleyen"de kalır). Kullanıcı üçünü portalda yayımladı. Aynı gün site:
  ChatGPT kurulum sayfaları (`site/chatgpt.html`, `en/`) önce dizin yolunu verir (Eklentiler › Eklenti ara, TR'de
  `risale`, `hadis`, `tefsir`, EN'de Plugins › Search plugins, `risale`, `hadith`, `tafsir`; listedeki adlar İngilizce,
  Türkçe aramada da çıkıyor: kullanıcının gözlemi), elle ekleme ikinci yol (`#elle`, `#manual`), Klasik Eserler elle;
  eklenti sayfaları (risale, hadis, tefsir) ve belgeler aynı. Dizindeki düğmenin adı bilinmediği için yazılmadı
  ("seçin ve bağlayın"), ekran görüntüsü yok. Duyuru `docs/yenilikler/2026-11-30-chatgpt-listesi.md` (kullanıcı web
  düzenleyicide başlığı kısalttı, "Bilmenizde fayda var"ı çıkardı; yayında).
- S4.3 ve S4.7 **Claude'daki durum ve karar (2026-11-30):** plugin taramadan ≈5 gün önce geçmiş, kullanıcı yayın isteği
  gönderdi. Hadis, Tefsir, Klasik eski adlarıyla yayında ve kullanılıyor, yeni İngilizce adlar incelemede. Risale bir
  inceleme uzmanında; iki adrese yazılan e-postalar cevapsız (kullanıcı: "mail atmak çözüm değil"). Karar: Risale
  başvurusuna dokunulmaz, `risale.risalemcp.com` yedek yolu bırakıldı (kişi incelemesinin sebebi adres değil;
  `.well-known/oauth-*` 404), okuyucuya plugin ulaştırır. Gerekçe `docs/s4-dizin-basvurulari.md` §2f.
- S4.7 **Claude eklentisi** (bitti, 2026-11-23; "Sıradaki"den taşındı) (plugin, kullanıcının kararı, 2026-11-22): küçük, herkese açık GitHub deposu (proje
  talimatı skill olarak, dört bağdaştırıcının adresi, README, lisans; metin girmez). Önce yerelde kurulup skill'in
  sohbette ne zaman yüklendiği denenir (her sohbette değil, açıklaması eşleşince yüklenir: proje talimatının birebir
  yerini tutmayabilir), sonra portaldan "Plugin bundle". S4'ün öbür adımları kapandı (2026-11-23).
  **Hazır (2026-11-23; kullanıcının kararları: tek eklenti, hazır komutlar skill olur, skill'ler İngilizce):** depo
  `github.com/fatihebrarinan/risale-library-plugin` (herkese açık, MIT; ad `risale-library`, görünen ad "Risale-i Nur
  Library", yazar "Risale MCP"), kaynakları `packaging/claude-plugin/`, üretici `scripts/claude-plugin.py`; ana skill
  `site/en/instructions.md`'den üretilir. Sekiz skill: `risale-library` (ana kurallar), `verse-study`, `hadith-check`
  (eklentiler arası akışlar), hazır komutlardan `topic-survey`, `text-and-commentary`, `study-circle`, `self-test`,
  `lesson-plan`. Claude Code'da 12 soruluk deneme (`tests/golden/claude_plugin_prompts.json`; rapor
  `data/interim/claude-plugin/dene-20261123-16*.md`): 11'inde beklenen skill yüklendi, denetim sorusunda hiçbiri; tek
  tefsir sorusunda yüklenmedi ama cevap doğru; üç eklentili cevapta tek Kaynaklar listesi. claude.ai'de
  kullanıcı denedi: hesapta kurulu bağdaştırıcıları kendiliğinden gördü, skill doğru yüklendi (orada yalnız skill ve
  bağdaştırıcı çalışır; komut, hook, alt ajan yok). **Portalın denetimi** (2026-11-23) iki şey istedi, 1.0.1'de düzeldi:
  yazar adı "Risale MCP" dizindeki "riddle-mcp"ye benziyordu (NAME_CONFUSABLE), yazar ve marketplace sahibi artık
  "Nur Hadimleri" (dizin başvurularındaki yayıncı adı; eklentinin adı ve görünen adı değişmedi, o yüzden e-posta
  gerekmedi); üç skill'in açıklaması tırnaksız ": " taşıyordu (YAML okuyucusu orada durur): sekizinin açıklaması çift
  tırnaklı, `claude-plugin.py` tırnaksızı reddeder. Listeleme alanları (`documentationUrl`, `privacyPolicyUrl`,
  `supportUrl`, `termsOfServiceUrl`, `icon`) için uyarılar "no action needed". **Gönderildi** (2026-11-23, `main @
  54ebcd6`; listelendiği yerler Claude Code, Cowork, Claude uygulamaları; auto-publish açık). Veri işleme cevapları:
  kişisel veri yok; skill'ler beyan edilen bağdaştırıcılardan başka yere veri göndermez (Voyage sunucunun içinde);
  saklama "Not retained" (araç girdileri saklanmaz; 90 günlük kullanım kaydı içeriksiz işletme kaydı); 18 yaş altı için
  değil. Ardından gizlilik politikası (iki dil) bağdaştırıcıları alt alan adlarıyla yazacak biçimde düzeltildi
  (`hadis.risalemcp.com/mcp` …; önceden `/hadis` gibi eski yollar), yayında. Cevap `PLANLAR.md` › "Bekleyen"de.
- E8 izin (2026-11-23): önce risaleoku'ya soruldu, Sözler'e değil (gerekçe: izin vermiş birine, aynı sohbette; soru
  20'yi aşkın dili birden kapsar; tercümenin hakkı yayıncının ve mütercimin olduğu için rıza sorusu da mesajdaydı).
  risaleoku'nun cevabı ("RN Kütüphanesi", 12.03): "yabancı dillerde mütercimler tarafından
  izinli olarak kullanılmaktadır.. ticari bir amacınız olmadığı için bizzat izin almadan kullanabilirsiniz". İzin
  Risale'nin diğer dillerdeki tercümelerini de kapsar; şart aynı (kazanç yok, kaynak), tercümelerde mütercim ve yayınevi
  anılır. Ekran görüntüsü `data/raw/kullanici/izinler/risaleoku-cevap-diller.jpeg`; `docs/izinler.md` güncellendi
  ("Bekleyen"den çıktı). Planın (a) şıkkı: Sözler'e izin değil bilgi e-postası. Sözler'e e-posta şimdilik gitmez (kullanıcının kararı). E8 "Sıradaki" 9'a girdi (B3'ten önce; kullanıcının
  kararları: kapsam altı cilt ve Saykal'ın kalanı, Sîret-i Zâtiyye mecmua, kimlikler Osmanlıca gibi kendi yapısıyla,
  ilk adımda bölüm eşlemesi, paragraf eşlemesi denenir, varsayılan aramaya girmez, öbür diller "Sonra"da); alt
  adımlar E8.1–E8.6 `PLANLAR.md` › "Sıradaki" › E8.


**D3. Başka türden bir birim.** D1 ve D2'nin dersleriyle, yine İşârât'ın kapsadığı aralıkta (cevabı bilinen, kör
prova), 11–12'den farklı türde (temsil: 17–20, ya da hüküm); üç taslak. **D8'e katıldı (2026-11-14, kullanıcının kararı):** D3'ün amacı D8'inkiydi (yeni istem 11–12'nin
dışına genelleşiyor mu); D8'in ayrılmış birimi 17–20 (temsil) seçildi, "hüküm" türü gerekirse 3. turda. D3 kimliği boş
kalır.

**D9. Yapay zekâ eleştirmeni ve mekanik denetimler** (kullanıcının fikri ve kararı, 2026-11-13; D7'den ayrı aşama).
Kullanıcı taslak 1'i claude.ai'de Risale, Tefsir ve Hadis bağdaştırıcıları ve proje talimatı açıkken paragraf
paragraf değerlendirtti (istem: "bu metni yazan modelden Bakara 11–12'yi sakladım, tefsir taslağı yazmasını istedim;
neyi başarılı, neyi yanlış yapmış, kendi tespitleri değerli mi"), beğendiği bulguları notlarına ekledi (18 not).
Kullanıcının değerlendirmesi: model tam onun düşündüğü gibi, yalnız kitaptan konuşarak düşünüyor; bu geri dönüt
okuyuculardan beklenecek notlardan çok daha kıymetli; usul ve üslup geliştirme aşamasında not beklemek yerine
otomatikleştirilebilir.
- **D7 ile farkı:** D7 kapalı kitaptır (girdi istemde), sabit cevap anahtarıyla taslağın İşârât'ın **hangi**
  nüktesini yakaladığını sayar (taslaklar arası karşılaştırılabilir sayı). Sohbet açık kitaptır (kaynakları kendisi
  açar), taslağın oraya **nasıl** vardığını teşhis eder, kaynak disiplinini denetler, istem önerisi verir. İkisi
  birbirini tamamlar.
- **Sınandı (2026-11-13):** sohbetin altı olgusal iddiası veritabanında tuttu (Zemahşerî'nin "والأول أوجه"si
  `kessaf/2/11-16/c002`; Râzî'de "الهرج والمرج" Kaffâl'in izahında, üç görüşten birinde `razi/2/11-12/c007`; taslağın
  "kendi tespiti" dediği 2:30 bağı Taberî'de `taberi/2/11/c009`; Taberî İbn Abbâs'tan sonra "وخالفه في ذلك غيره"
  `c011`; taslakta "tahliye … tahliye" yazım hatası). Bulguları D7 ile uyuşuyor ve nedenini ekliyor: N05 iki tarafta
  da yok; N02–N04 "kısmen", çünkü üç taalluk sentezlenmemiş, ihtilaf gibi sıralanmış; N08, N25, N27 yok, ama ipucu
  taslağın okuduğu kaynakta ([40]) vardı. **Yanıldığı yer:** "yed'ûn (davet) yönü eksik" dedi; taslak bunu üçüncü
  vecihte söylüyor ("mesleklerini tervîce … remzeder", V3), D7 iki modelde N31 "aynen" ve çapası `V3/ar/12`. Sebep
  paragraf paragraf okumak: eleştirmen taslağın tamamını ve D7'nin eşleştirmesini görmeli.
- **En değerli teşhis:** "Model Nursî'nin vardığı noktayı buluyor, oraya nasıl vardığını bulamıyor": Nursî takdir
  edilmiş zincirle, kıyasla, temsille varıyor. Hiçbir taslağın yakalamadığı nüktelerin çoğu bu türden (N05, N08,
  N18, N25, N27, N28). Sohbetin istem önerileri genel usuldür ("nehiy ya da hüküm cümlesinin altında takdir edilmiş
  bir kıyas ya da sebep zinciri var mı, sor"; "cümleler arası nazmı tek bir temsilin halkaları olarak dizmeyi dene";
  "tırnak içine yalnız araçların döndürdüğü metni koy, kendi tercümen ayrı satırda ve damgalı"). D8'in girdisidir.
- **Kayıtlar:** taslağı da ölçeni de eleştireni de Claude; ortak kör noktayı bu düzen göremez (D6'nın işi).
  Kullanıcının seçimi değerin bir parçasıdır: otomatik düzende süzgeç kullanıcıda kalır. Çerçeveye duyarlılık
  ("neyi yanlış yapmış" sorusu eksik aramaya meylettirir): sabit istem ve alıntıların mekanik denetimi dengeler.
- D9.1 **Mekanik denetimler** (önce; model gerekmez, kesin): tırnak içindeki söz, taslağı yazanın araçlarından dönen
  metinde geçiyor mu (kendi tercümesini metin gibi sunma); "kendi tespiti" denen söz yazarın o oturumda okuduğu bir
  kaynakta geçiyor mu; kaçırılan her nüktenin ipucu yazarın okuduğu yerlerde var mıydı (taslakların `.jsonl`
  kayıtlarından: "dikkat sorunu" ile "arama sorunu"nu ayırır).
- D9.2 **Eleştirmen** (`d1-yz.py elestir`; **tek model**, kullanıcının kararı): `claude -p`, Risale, Tefsir, Klasik
  ve Hadis bağdaştırıcıları açık, İşârât gizlenmeden; istem kullanıcının sohbetteki istemi; taslağın tamamını ve
  D7'nin eşleştirmesini görür; notları okuma notlarıyla aynı biçimde (tür, çapa, metin) ve dayandığı cümle
  kimlikleriyle yazar (dışa aktarılan sohbet notlarında [n] numaralarının Kaynaklar satırı bazen kayboluyordu).
- D9.3 **Süzgeç:** `okuma-yz.html`'de ayrı katman; her notta "kalsın / atılsın / ehline sor". Kabul oranı
  eleştirmenin isabet ölçüsüdür; "ehline sor" (kullanıcının karar veremediği Arapça ve belâgat isabeti) heyete kalan listeye girer (D6 kapandı, 2026-11-14).
  Kalan notlar insan notlarıyla aynı hatta işlenir, kaynağı "yz" diye işaretli.
- D9.4 **Rapor:** sistemli zaaflar türlerine göre (nasıl vardığı, kaynak disiplini, etiketler, tercüme), taslak
  başına ve D1–D2 arasında; D8'in girdisi.
**D9.1–D9.3 bitti (2026-11-13).** Betik `scripts/d1-elestiri.py` (plandaki `d1-yz.py elestir` yerine ayrı betik:
`d1-yz.py` 939 satırdı): `mekanik` (D9.1, model yok, ≈1 dk; rapor `provalar/11-12/d9-mekanik.md`), `elestir` (D9.2),
`rapor`. İstem `docs/d1/elestiri-istemi.md` (v1.1). Eleştirmen Opus 5.5 (taslakları Fable yazdı), açık kitap: dört
eklenti yayındaki veritabanlarıyla, İşârât gizlenmeden; istemde taslağın tamamı, D7'nin eşleştirmesi ve D9.1'in
bulguları. Program her notun taslak alıntısını çapasında, her dayanağı veritabanında ve eleştirmenin o oturumda
okuduklarında arar.
- D9.1 sonuçları (6 taslak): kaynak numarası sorunu yok; âyet lafzı 594 parçadan 590'ı araçların metniyle aynı, 4'ü
  harf iskeletinde aynı; kaynağa nisbet edilip okunan metinde bulunmayan Arapça tırnak 0–4 (taslak 5'te 4: münafıkların
  sözü diye kurulmuş kendi Arapçası, bir müfessirin numarasıyla); taslağın kendi Türkçesi tırnak içinde her taslakta
  8–23 kez (sistemli); "kendi tespiti" denen yerde okunan kaynakla ortak söz 0–1. Kaçırılan nüktelerin ipucu adayları
  kelime örtüşmesidir, gürültülü; en işe yarayanı N08/N25: İşârât'ın şefkat-i cinsiye cümlesi (`26-27/c109`) taslak 1'in
  önündeydi (tam istem, dikkat), taslak 4 ve 6 onu hiç açmadı (arama).
- D9.2: altı taslak, taslak başına 27–31 not (toplam 176; 55'i, ≈%31, "doğru"), 26–39 araç çağrısı, 6–8 dk, ≈16 $ liste
  fiyatı (Max planı). Bütün taslak alıntıları çapasında bulundu; uydurma dayanak yok (yalnız bir dayanak okunmadan
  verilmiş). **v1'in hatası (bizim):** taslağın gösterimi (`d1-yz.draft_blocks`) tercüme paragraflarının
  "Yapay zekâ tercümesi:" damgasını atıyordu; altı eleştirmen de alıntı tercümelerini "damgasız" saydı. Gösterim
  düzeltildi, altısı yeniden çalıştırıldı (v1.1; v1 `yz/elestiri-v1/`). D7'nin istemi aynı gösterimi kullanır ama damga
  hakkında hüküm vermediği için etkilenmez. Taslak 1'de sohbetle karşılaştırma: sohbetin N05, N02–N04 (sentez yok),
  N08/N25/N27 bulguları burada da var; sohbetin N31 yanlışı ("davet yönü eksik") yok: eleştirmen N31'i taslakta
  buldu. Yeni: D7'nin bazı "aynen"lerinin fazla olduğunu metinle gösterdi (taslak 1'de N13, N34).
- Sistemli zaaflar (altı taslakta da, eleştirmenin `sistemli` listelerinden; D9.4 süzgeçten sonra sayılır): **nasıl
  vardığı**: takdir edilmiş cümle zinciri ve temsil kurulmuyor, ikinci vecih dinleyenin sorularıyla ya da kardeş âyetin
  kalıbıyla kuruluyor; müfessirlerin ihtilafı sıralanıyor ya da birinden yana seçiliyor, İşârât gibi ayrı itibarlarla
  birleştirilmiyor; kayıtlar yalnız "manaya ne katıyor" diye okunuyor, "nâsihe hangi edebi öğretiyor, muhatabın
  vicdanında ne yapıyor" diye okunmuyor; kaynak önceden seçilen nükteyi doğrulamak için okunuyor, yanındaki soru ve
  ipucu cümleleri alınmıyor. **Kaynak disiplini**: "kendi tespiti" okunan kaynakta bulunan sözlere de konuyor; kendi
  Arapçası ve Türkçesi tırnak içinde, kaynak numarasıyla; İşârât alıntılarında Abdülmecid Nursî tercümesi yerine kendi
  tercümesi. **Etiket**: Türkçe tercümeye Arapçada olmayan delâlet derecesi cümleleri ekleniyor.
- D9.3: `okuma-yz.html`'de "YZ eleştirisi" düğmesi (taslağın bütün notları, sistemli zaaflar, öneriler) ve her
  paragrafın altındaki YZ kutusunda o paragrafın notları; her notta "kalsın / atılsın / ehline sor". İşaretler dışa
  aktarma dosyasına `yz_suzgec` diye girer; `scripts/d1-prova.py notlar <dosya>` ile `data/d1/notlar/`a alınınca
  `d1-elestiri.py rapor` kabul oranını (kalsın / karar) `d9-elestiri.md`'ye yazar. Okuyuculara giden `okuma.html`'de
  katman yok. Açık: eleştirmen bazen `tur` olarak D7'nin durum adlarını kullandı ("kismen", "farkli_gerekce"); "kalan
  notların insan notlarıyla aynı hatta işlenmesi" (`notlar.md`'de "yz" kaynağıyla) henüz yapılmadı.
- **D9.3 örneklemle (kullanıcının kararı, 2026-11-14: notların hepsini süzmek yerine D7.7 gibi örneklem):** 10 not ve 9
  sistemli başlık. Notlar `d1-elestiri.py orneklem` → `yz/elestiri-orneklem.json` (sabit tohum; 176 nottan, övgü ve
  "ehline sor" dışında; yanlış ve fazla 3, kaynak 2, belâgat ve i'râb 2, eksik 2, usul 1; taslak başına en çok 2).
  Başlıklar `yz/elestiri-sistemli.json` (elle, sürüm 1): eleştirmenin altı taslaktaki `sistemli` listelerinden (37
  madde) en az iki taslakta geçenler; her başlık dayandığı maddeleri taşır, sayfada onların metni durur (Z1 takdir
  zinciri ve temsil, Z2 kaydın muhatabın vicdanındaki işi, Z3 ihtilafı seçmek, Z4 hüküm taşıyıp mekanizmayı ve yanındaki
  ipucunu almamak, Z5 seçici alıntı, Z6 "kendi tespiti" kaynakta bulunana, Z7 kendi sözü tırnakta kaynak numarasıyla,
  Z8 mekanik delâlet derecesi, Z9 dava ve red kayıtlarının eşlenmemesi; tek taslakta kalan terim maddesi başlık
  olmadı). Yukarıdaki özetteki "İşârât alıntılarında Abdülmecid Nursî tercümesi yerine kendi tercümesi" eleştirmenin
  listelerinde yok; başlık olmadı. Masada Eleştirmen sekmesinin başında "Örneklem: x/10" ve "Sistemli başlıklar: x/9";
  kararlar `yz_suzgec`'e (`<birim>|sistemli|Z1`), `d9-elestiri.md` örneklemi ve başlıkları ayrı yazar. Sonraki birimlerde
  aynı düzen: 10 not ve o birimin başlıkları; bir türde "atılsın" çıkarsa o türün örneklemi büyür.
- **Sıradaki:** kullanıcının süzgeci (D7.7 ve D6 bitti, 2026-11-14); sonra D9.4 raporu (kabul oranı, sistemli zaaflar
  süzgeçten geçmiş notlarla, D1–D2 farkı). D6'dan gelen (`provalar/11-12/d6-rapor.md`): kalıcı **kapsam** denetimi
  (taslağın kendi tespitinde "tabiatıyla", "hiç", "ancak", "X değil Y'dir" gibi kalıp varsa: İşârât aynı ilişkiyi sebep
  zinciriyle mi kuruyor, zinciri atlayan mahiyet hükmü çelişki adayıdır; iddia tek vecih mi vecihlerden biri mi) ve
  aday denetim (dört maksat bağlarında lafız dayanağı); D9.4 bu türü de sayar.
- **D9.3 bitti (2026-11-14), masada:** `d1-notlar-Fatih-202611142016.json`; 10 notun 10'u, 9 başlığın 9'u "kalsın".
  Kullanıcı: "Eleştirmenin hiçbir açığını bulamadım, hepsi benim içten içe düşündüğüm ama açıklamakta zorlandığım
  yorumlar"; başlıklar "çok çok kıymetli".
- **D9.4 rapor (2026-11-14):** `data/d1/provalar/11-12/d9-rapor.md`. Eleştirmenin söylediği güvenilir (D7.7 %95, D6
  20/24 ile aynı yön); zaafı söylemediğinde. Altı taslağın altısında Z1 (takdir zinciri ve temsil), Z6 ("kendi tespiti"
  kaynakta bulunana), Z7 (kendi sözü tırnakta). Yeni bulgu: dört maksattan nübüvvete "hissetmedikleri hâlden haber"
  ya da hazf yoluyla bağ üç taslakta (2, 4, 6); eleştirmen yalnız 6'da yakaladı (D6'da A05 "uzak"). D1–D2: klasik
  eserler açıkken kaynak notları arttı (taslak başına 3,7 → 6), ihtilafı seçmek (Z3) D2'nin üçünde. D8'e 11 genel usul
  maddesi (raporun "D8'e geçenler"i).
- **Kalıcı yapılanlar (2026-11-14):** D9.1'e **kapsam adayı** (`d1-elestiri.SCOPE`: "kendi tespiti" cümlesinde
  tabiatıyla, ancak, hiç, yalnız, "X değil Y'dir"…; altı taslakta 20, A10 ve A09 içinde); eleştirmen istemi **v1.2**
  (4. soru kapsam ve derece, zinciri atlayan mahiyet hükmü İşârât'la kısmi çelişki; tür `kapsam`; D7'nin durum adları
  tür olmaz). v1.2 çalıştırılmadı, ilk ölçümü D8'de. Bırakılan açık: kalan notların insan notlarıyla aynı hatta
  işlenmesi (süzgeç örneklemle yapıldı). **D9 kapandı (2026-11-14).**

**S5. Âyet masası** (kullanıcının tasarımı ve kararları, 2026-11-14; önce D10 diye açıldı, aynı gün S5'e taşındı:
bir deneme değil, âyet başına çalışma platformunun ilk hâli; D10 boş kalır. D7.7, D9.3 ve D6.2 kendi kimlikleriyle
masada yapılır). `okuma-yz.html`'de D7.7, D9.3 ve D6.2 denendi,
olmadı: sayfa iş akışımıza göre dizilmişti (üç katman, `N05`, `V3/ar/12`, `A01` kodları), kullanıcı ve yanındaki kişi
neyi neyle karşılaştıracaklarını, eleştirinin taslağın neresine yapıldığını, bilirkişi iddiasının bağlamını bulamadı.
Yerine âyetten başlayan sayfa: âyet üstte büyük, mealiyle; kelimeleri tıklanır, altında İşârât'ın o kelimedeki nükte
sayısı; üç düzey ("Önceki âyetlerle münasebet" V1, "Cümlelerin nazmı" V2, üçüncü vechin kelimeleri; kalanlar "Cümleler ve
kelimesi belirsizler"). Sol yan **kaynaklar** (İşârât, Türkçesi Abdülmecid Nursî tercümesi; 13 müfessir vefat sırasıyla,
kelimenin geçtiği cümleler birer cümle bağlamla; klasik eserler; Risale'deki öbür yerler), sağ yan **yapay zekâ**
(taslak seçici sabit; sekmeler: İşârât'la karşılaştırma, Taslak, Eleştirmen, Bilirkişi soruları; her sekmenin başında
"bu nedir, sizden ne bekleniyor"). Kod görünmez (nükte kodu yerine özetinin ilk kelimeleri). İki yan birbirini vurgular:
sağdaki nükte soldaki İşârât cümlesini, soldaki cümle sağdaki nükteyi, "taslakta göster" taslağın sözünü sarı yapar.
Dil seçimi: Türkçe kipte İşârât tercümesi ve taslağın Türkçesi (damgalı) önde, Arapçası açılır. Kör okuma yok (bilirkişi
maddesinde eleştiri görünür). Müfessirlerin Türkçesi sonraya. İşaretler eski sayfanın anahtarlarıyla, aynı dışa aktarma
biçimi (`d1-prova.py notlar` okur).
- **Prototip (2026-11-14):** `scripts/d1-masa.py` + `d1-masa-sablon.html` → `data/d1/masa.html` (kapalı depo). Yerleşim
  veriden: kelime düğmeleri âyetin kelimelerinden ve envanterin harekeli lafızlarından; taslak tarafı nükte kimliğinden,
  yoksa paragrafın vechi ve üçüncü vecihte paragrafın başlığından ("وأما ﴿…﴾"). Bilirkişi maddelerinin 17'si bir yere,
  7'si "belirsiz"e düştü (ör. A02 "ألا" iddiası, paragrafı "أما الاستيناف" ile başlıyor). Tarayıcıda denendi.
- Kullanıcının denemesi (2026-11-14): "öncekinden yüz kat daha iyi"; D7.7, D9.3 ve D6.2 masada yapılır.
- **Girişli yayın (2026-11-14, kullanıcının kararları):** `risalemcp.com/taslak/`; yalnız davetli hesaplar. Hesaplar MCP
  hesapları değil, yalnız site girişi (`src/risale_mcp/site_auth.py`, ayrı `data/site_auth.db`; parola özeti ve kilit
  `auth.py`'deki gibi; kullanıcı adı e-posta, parolayı yönetici verir, e-posta gönderilmez). Caddy `forward_auth` ile her
  istekte sorar (servis `risale-taslak`, 127.0.0.1:8009); sayfa `/var/www/ozel/taslak/` altında statik, `site/`'a
  girmez. İşaretler sunucuda tutulmaz (tarayıcıda, dışa aktarılır): dondurulan heyet akışı açılmadı, yalnız giriş
  kapısı. Hesap: `scripts/sunucu.sh taslak add-user <e-posta> --generate`. Gizlilik politikası (tr, en) ve robots.txt
  güncellendi; masaya "Kaynaklar ve izinler" alt bilgisi (e-Risale, risaleoku, OpenITI CC BY-NC-SA, Tanzil). İşârât'ın
  usul özeti `/taslak/`'tan `/isarat-usul/`'e taşındı, eski adresler yönlenir.
- **Kullanıcının istekleri (2026-11-14, ikinci tur):** okuyucu adı girişten gelir (`/taslak/ben`; hesaba isteğe bağlı
  ad, `scripts/sunucu.sh taslak set-name <e-posta> <ad>`, yoksa e-posta; dosyadan açılınca ad kutusu kalır). Kartlarda
  karşılaştırıcının ve eleştirmenin yorumu "Model:", taslağın sözü "Taslak:" etiketli; taslağın sözü sayfanın dilinde:
  alıntılar taslağın Arapçasından alındığı için Türkçe kipte alıntının geçtiği paragrafın Türkçesi verilir (alıntının
  birebir karşılığı değil), Arapça söz altında açılır. "Fazla" kartında "Model:" karşılaştırıcının gerekçesidir; üstteki
  cümle taslağın iddiasının karşılaştırıcıca özetidir.
- **Kartlar numaralı ve küçültülür (2026-11-14, kullanıcının isteği: ortam temiz kalsın, nerede olduğu bilinsin):**
  karşılaştırma sekmesinde "Nükte 3/7", "Fazla 2/4"; küçük kart tek satır (numara, özet, iki işaret); "hepsini küçült /
  hepsini aç / işaretlenenleri küçült" ve "n/m kart işaretlendi". Küçültme taslak başına tarayıcıda hatırlanır, yalnız
  görünümdür.
- **Üç sekmede numara ve küçültme; örneklem görünür (2026-11-14, kullanıcının isteği):** Eleştirmen ("Not 2/5") ve
  Bilirkişi ("Madde 1/2") sekmeleri de numaralı ve küçültülür. Kullanıcı D7.7 örnekleminin hangi satırlar olduğunu
  göremiyordu ("iki okuyucu ayrıldı" olanlar mı diye sordu): örneklem katmanlıdır (ayrılık 5, fazla 5, çelişki 2, aynen
  5, kısmen 5, farklı gerekçe 4, yok 4; bir satır bir taslakta tek okuyucunun hükmü). Karşılaştırma sekmesinin başında
  "Örneklem: x/30" kutusu (açıklama, 30 satırın dizini, "yalnız örneklem" süzgeci); örneklemdeki kart ve okuyucu satırı
  turuncu "örneklem" etiketli; üst çubukta örneklem sayacı.
- **Bilirkişi maddeleri dar soru (2026-11-14, kullanıcının isteği: basit ve kısa birer soru):** A kısmının 24 maddesi
  `yz/bilirkisi-A-sorular.json`'da (sürüm 1; sohbette Opus 5.5 yazdı) tek cümlelik sorudur: iddiayı değiştirmez, hüküm
  vermez, cevabı ima etmez; lafız Arapçasıyla yazılır ki ehline olduğu gibi sorulabilsin; iddia bir kaynağa
  yükleniyorsa "kaynak bunu söylüyor mu" diye sorulur. Masada kartın başında "Soru:", altında "Taslağın iddiası";
  küçük kartın özeti sorudur. Hüküm iddiaya verilir; soru iddiaya uymuyorsa notta söylenir. `d6-bilirkisi.md` soruyu
  da yazar. B kısmı (D9.3'ten sonra) aynı dosya düzeniyle (`bilirkisi-B-sorular.json`).
- **Bütün maddeler listesi (2026-11-14, kullanıcı 24 maddenin yalnız 4'ünü bulabildi):** maddeler taslağa ve yere
  dağıldığı için sekme yalnız seçili taslağın o yerdeki maddelerini gösteriyordu, kalanlar en alttaki dizindeydi.
  Bilirkişi sekmesinin başında 24 maddenin numaralı listesi (soruyla, taslak ve yer; tıklayınca ikisi de değişir),
  kartta genel numara ("Madde 14/24") ve "önceki / sonraki madde".
- **Fikirden geldiği yer** ("Fikirler"den taşındı, 2026-11-14: fikir S5 ile gerçek oldu):
  **Âyet başına çalışma platformu (2026-11-13; kullanıcının fikri):** tefsir heyeti ya da tefsirle çalışan biri için
    âyet başına bir yüzde bir yanda kütüphanenin o âyetle ilgili bütün kaynakları (Risale'nin bağlı yerleri, müfessirlerin
    birimleri, hadisler), öbür yanda o âyetin yapay zekâ taslakları. Değerlendirme: yön `CLAUDE.md`'deki uzun vadeli
    hedefin kendisi; yarısı zaten var (sol yan tefsir sunucusunun `find_ayah`'ının ve bağların bir görünümü, sağ yanın
    tohumu D4'ün okuma sayfası), yani yeni bir proje değil o sayfanın genişlemesi. Şartlar: adı "yapay zekâ taslağı",
    tefsir değil; taslaklar müfessirlerle aynı ağırlıkta görünmez, damgalı ve kapalı. Hesaplı, paylaşımlı, not alan bir
    sunucu 2026-11-09'da dondurulan heyet akışını yeniden açar; sunucu, hesap, KVKK, bakım ve lisans (BY-NC-SA,
    kazançsızlık şartı) bedeli var; statik sayfa yettikçe statik kalır. Zamanı: gerçek kullanıcılar varken, D5.1'den
    sonra; ilk somut adım D3 ya da D5'te okuma sayfasına müfessirlerin o âyetteki birimlerini yan sütun olarak eklemek.
- **S5 kapandı (2026-11-14, kullanıcının kararı):** platform yerinde ve iyi işliyor; D7.7 ve D6.2 masada yapıldı, D9.3 de
  orada yapılır. Masaya yapılacak köklü değişiklik yeni kimlikle açılır; bilinen açıklar "Sonra"da ("Âyet masasının
  açıkları").

**D6. Bilirkişi okuması** (D1'den ayrıldı, 2026-11-13; eski D1.5, D1.6 ve D1.9'un insan okuması kısmı). **Daraltıldı
(kullanıcının kararı, 2026-11-13):** taslaklar taslaktır, içeriklerini doğrulamak heyetin işidir; bizim işimiz
otomatik kısımdır. D6'nın kalan işi ölçme düzenini ayarlamaktır: yapay zekânın bir örüntü hâlinde göremediği ya da
yanlış bildiği hata türlerini ayıklamak. D9.3 ile ters yönden bakar: D9.3'te kullanıcı eleştirmenin **söylediğini**
süzer (eleştirmenin isabeti, yanlış itirazı); D6'da bilirkişi eleştirmenin **söylemediğine** bakar (taslağı yazanın
da eleştirenin de doğru sandığı yanlış: kör nokta). Geniş okuyucu kampanyası ve D8'i bekleten bir insan okuması
raporu yok.
- D6.1 Bilirkişi: **kullanıcı** (kullanıcının kararı, 2026-11-13; eski D1.5'in Arapça ve belâgat bilen, İşârât'ı
  okumuş tek kişisinin yerine). Arapçayı okuyup anlaması zayıf, belâgat bilmiyor; bilmediğini kaynaktan araştırarak
  ya da çevresindeki ehline dar sorular sorarak bulur. Gerekçe: örneklemin maddeleri dar iddialardır ("şu kelimede şu
  sanat var", "şu kelime şöyle i'râb edilir"); tek bir soruyu birine sormak, birine taslağı baştan sona okutmaktan
  kolaydır. Kullanıcı D9.3'te eleştirmenin söylediğini de süzdüğü için iki yön (söylediği ve söylemediği) aynı
  kişide birleşir. Sonradan bir bilirkişi bulunursa ona yalnız "emin değilim" kalanlar gider.
- D6.2 Ayar okuması (D9'un ilk çalışmasından sonra, bir kez): taslakların eleştirmenin itiraz etmediği belâgat ve
  i'râb iddialarından 20–30'luk örneklem ve kullanıcının D9.3'te "ehline sor" dediği notlar; her biri için "doğru /
  yanlış / emin değilim" ve not. Bir maddeye nasıl bakılacağına (kaynakta arama, birine sorma, açık bırakma)
  kullanıcı maddeye göre karar verir; maddeler önceden kümelere ayrılmaz. Bulunan hata türleri D9'a kalıcı denetim
  olarak girer (insan emeği bir kez, makineye kural olarak geçer). D8'le paralel, D5'ten önce biter (D5'te gizlenen
  İşârât metni, yani cevap anahtarı yok; eleştirmenin en güçlü dayanağı gider). **Dikkat edilecekler** (2026-11-13):
  - **Dayanak yapay zekâ olmaz.** D6'nın amacı taslağı yazanın da eleştirenin de (ikisi de Claude) doğru sandığı
    yanlışı bulmaktır; bir maddeyi claude.ai'ye ya da başka bir modele sorarak çözmek kör noktayı ölçülecek yere geri
    getirir. Her hükmün yanına dayanağı yazılır: **kaynak** (cümle kimliğiyle; ör. iddia edilen sanat ya da i'râb
    aynı âyette Beyzâvî, Ebüssuûd, Âlûsî'de geçiyor mu, terimin tanımı et-Ta'rîfât'ta ya da Miftâh'ta bu kullanıma
    uyuyor mu), **kişi** (adı yazılmaz, yalnız alanı: Arapça hocası, ilahiyatçı…) ya da **kendi kanaati**. Yapay
    zekâya dayanan hüküm "emin değilim" sayılır.
  - **Başarı ölçütü zayıflar.** Bilirkişi olmayan okuyucunun bir şey bulamaması bilirkişininkinden az şey söyler.
    Ölçüt: "kullanıcının kaynakla ve sorarak denetleyebildiği kadarıyla yeni hata türü çıkmadı"; o zaman düzen bu
    ölçüde güvenilir sayılır, "emin değilim" kalanlar heyete (ya da sonradan bulunacak bilirkişiye) kalır.
  - **Bazı maddeler çözülmeyebilir.** İnce belâgat isabeti (bir nüktenin yerinde olup olmadığı) ancak sorulan kişi
    ehilse çözülür; "emin değilim" kalması kusur değildir.
  **Örneklem hazır (2026-11-14; kullanıcının kararları: 24 madde, B ayrı sayılır, itiraz edilen 4 madde kalır).**
  `scripts/d1-elestiri.py bilirkisi 11-12` → `yz/bilirkisi-A.json` (sabit tohum; `--yeniden` verilmedikçe korunur).
  Havuz: tercüme paragraflarındaki `[dil]` ve `[belâgat]` işaretleri, işaret başına bir iddia (6 taslakta 388);
  "itiraz" = eleştirmenin o paragrafa yanlış, belâgat, i'râb, kaynak, uydurma, fazla türünde ya da "ehline sor" notu
  var (paragraf düzeyinde, kaba). Taslak başına 4: belâgat kendi tespiti 10 (havuz 122), belâgat kaynaklı 6 (114),
  dil 4 (41; ikisi kendi tespiti), itiraz edilen paragraftan 4 (111; eleştirmenin itirazına ters yoklama). Kaynaklı
  maddelerde kaynağın metni veritabanından gelir. `okuma-yz.html` › "Bilirkişi örneklemi": hüküm (doğru / yanlış /
  emin değilim), dayanak türü (kaynak / kişi / kendi kanaati / yapay zekâ; yapay zekâ seçilince hüküm "emin değilim"
  olur), dayanak ve not; kör okuma: tabaka ve itiraz gösterilmez, maddeden taslağa giden bağlantı YZ katmanını kapalı
  açar. İşaretler dışa aktarma dosyasına `bilirkisi` diye girer; `d1-elestiri.py rapor` → `provalar/11-12/d6-bilirkisi.md`
  (tabakayı gösterir: kullanıcı bitirmeden açmaz). B kısmı D9.3'ten sonra: `bilirkisi 11-12 --kisim B` (süzgeçte
  "ehline sor" denen notlar). Kullanıcının sırası: D7.7 (bitti, 2026-11-14), D6.2 A (eleştirmenin notlarını okumadan), D9.3, D6.2 B.
- D6.3 Gelen notlar: okuyuculara gönderilen `data/d1/okuma.html`'den notlar gelirse `scripts/d1-prova.py notlar` →
  `provalar/11-12/notlar.md` ile az emekle işlenir; beklenmez, yeniden davet edilmez. Kullanıcının ilk izlenimi
  (2026-11-13): taslak işliyor, yapay zekâ bazı yerlerde çok iyi tespit ve çıkarımlarda bulunmuş; özellikle üçüncü
  vecihte bazı kelimelerin ele alınışı İşârât'ın tarzına çok uygun. Tarz ile isabet ayrı not edilir.
- **D6.2 A bitti (2026-11-14), masada:** `d1-notlar-Fatih-202611141941.json`; 24 maddenin 20'si doğru, 3'ü emin
  değilim (A05, A11, A17), 1'i yanlış (A10). Kullanıcının dediği gibi hepsi kanaat; atıf maddelerinde kartın gösterdiği
  kaynak metnine bakıldı. Rapor `data/d1/provalar/11-12/d6-rapor.md` (elle; madde madde döküm `d6-bilirkisi.md`).
  - **Kör nokta: kapsam ve derece (mutlaklaştırma).** A10'da taslak 3 «لا تنافقوا» yerine ﴿لا تفسدوا﴾ denmesini
    "nifâkın tabiatıyla ifsad olduğuna işaret" sayıyor. İşârât ilişkiyi sebep zinciriyle kurar ("yalan → fitne →
    ifsad", `11-12-ayetlerin-tefsiri/c007–c008`; N23'ün kıyâsı); kullanıcı: nifâk tabiatıyla ifsad değil, ifsada açılır.
    D7 bunu "fazla, kendi tespiti", D9 "eksik: ara halkalar yok" diye kaydetti; ikisi de İşârât açıkken hükmün
    genişliğine itiraz etmedi. Yumuşak biçimi üç "doğru" notunda (A09 "kat'î değil", A12 "yalnız bu meselede", A18
    "tek maksat değil"). Eleştirmenin 6 taslaktaki notlarında iddianın kapsamını soran not yok.
  - Uzak işaret (A05, tek örnek): dört maksattan nübüvvete لا يشعرون'un mef'ûlünün hazfiyle telvih.
  - Kaynağa dayanan iddialar sağlam: atıf soruları 5/5, İşârât'ın kuralını buraya uygulama 5/5.
  - Ters yoklama (eleştirmenin notu olan paragraf, 4 madde) bilgi vermedi: notların hiçbiri o iddianın kendisine
    değildi.
  - Düzenin kendi kusurları: A19'un sorusu iddiayı aştı ("kalıcı" sözünü soru ekledi); A12 ile A20 aynı iddia; A16'nın
    kartında paragrafın Âlûsî atfı yoktu; dayanak alanı 7 maddede boş, A05'te notla çelişiyor.
  - **Geçenler:** D9'a kalıcı "kapsam" denetimi (inhisar ve mutlaklık kalıplarında İşârât'ın aynı ilişkiyi sebep
    zinciriyle kurup kurmadığı; zinciri atlayıp mahiyet hükmü çelişki adayı; iddia tek vecih mi vecihlerden biri mi);
    aday denetim: dört maksat bağlarında lafız dayanağı. D7'nin çelişki tanımına "kısmi çelişki". D8'in istemine
    ihtimal dili ve zinciri atlamama. Masaya: kartta paragrafın bütün kaynakları, atıf maddesinde dayanak varsayılanı.
- **Kapanış (2026-11-14, kullanıcının isteği: "D6'yı bitir"):** D6.2 B ayrı okuma olarak yapılmaz: D9.3'te "ehline sor"
  denen notlar A'nın emin değilimleriyle heyete kalan listeye girer (süzgeçte de aynı kişi bakıyor). D6.3 iş olarak
  kapanır; not gelirse `d1-prova.py notlar` işler. **D6 kapandı (2026-11-14).**

**D7. Yapay zekâ karşılaştırıcısı** (kullanıcının fikri, 2026-11-13: taslağı yazan bir yapay zekâ olduğu gibi onu
metinle karşılaştıran da bir yapay zekâ olsun). Rapor "taslak İşârât'ın şu nüktelerini aynen ya da kısmen yakaladı,
şunları atladı, şunları fazladan söyledi" der; okuyucunun işi bulmaktan doğrulamaya döner, D2 ve D3'ün farkı sayıyla
verilir. **İlkeler (kullanıcı onayladı, 2026-11-13):**
- Eşleştirir, hüküm vermez: fazladan söylenenin doğru olup olmadığına karar vermez, "ehline sor"a koyar; Arapça ve
  belâgat isabeti bilirkişinindir.
- Her satır iki ucuyla: İşârât'ın gizlenen cümle kimlikleri ve taslağın bloğu (okuma sayfasının çapası, `V3/ar/5`);
  iki taraftan alıntılanan söz kendi metninde mekanik olarak aranır.
- İki kör okuyucu: iki farklı model (Fable 5.2 ve Opus 5.5) birbirini görmeden; uyuştukları satırlar sağlam,
  ayrıldıkları satırlar işaretli (hadiste `read_chapter` gibi). Taslakları Fable yazdı: tek başına onun okuması kendi
  üslûbuna yumuşak bakabilir.
- Okuyuculara gösterilmez (ona göre okumasınlar): okuyuculara giden okuma sayfası değişmez, karşılaştırma katmanı
  kullanıcının ayrı sayfasındadır.
- **Güven (kullanıcının düzeltmesi, 2026-11-13):** ölçü insan notlarıyla uyuşmak değil, metne bakınca tutmaktır
  (okuyucunun görmediğini yapay zekâ görmüş olabilir; küçük eksikleri bilindikçe kabul). Örneklem metne bakılarak
  sınanır; insan notlarıyla fark iki yönlü sayılır: yapay zekânın görüp okuyucunun görmediği, metinde tutuyorsa
  kazançtır; okuyucunun görüp yapay zekânın görmediği eksiğidir.
- Sınırı: D5'te (Bakara 34 ve sonrası) gizlenen İşârât metni yok; orada aynı araç taslağı müfessirlerle karşılaştırır
  (daha zayıf bir kontrol). Bu D5'e gelince ayrıca konuşulur.
**D7.1–D7.6 bitti (2026-11-13).** `scripts/d1-yz.py` (`envanter`, `eslestir`, `rapor`), istem
`docs/d1/karsilastirma-istemi.md` (v1), sayfa `data/d1/okuma-yz.html` (`d1-prova.py okuma` sonuç varsa yazar; okuyuculara
giden `okuma.html`'de katman yok), rapor `data/d1/provalar/11-12/yz-karsilastirma.md`. Sonuçlar: envanter 41 kalem (V1 6,
V2 12, V3 23; Opus eksik bulmadı, bir silme önerdi: N30, kullanıcıya açık). Kapsama (aynen + kısmen) iki okuyucuya
göre taslak 1 %71/%73, taslak 2 %76/%76, taslak 3 %80/%73; iki okuyucu kalemlerin 41/40/36'sında aynı ya da yakın
(✓/◐), ayrılık 1/0/5. Hiçbir taslağın yakalamadığı: N05 (hamliyeden şartiyeye üslûp değişikliğinin mukadder kelâma
remzi), N08, N25, N27 (fi'l-arz'ın nehyi şefkat-i cinsiye ve nefret-i umumiye ile idâmesi), N20 (yalnız tercümedeki
vasıf), N30. Üçünün de yakaladığı 26 kalem. Fazla (envanterde karşılığı olmayan iddia) taslak başına 39–52; çelişki
yalnız 1 (zayıf: taslak Ebüssuûd'un görüşünü nakledip iki vechi birlikte tutuyor). Bütün alıntılar metinde bulundu
(denetimsiz 0). Maliyet ≈14,7 $ liste fiyatı (envanter 1,68, eşleştirme 13,05; Max planı), süre ≈20 dk. D7.7
kullanıcıda: `okuma-yz.html` › "YZ örneklemi" (30 satır), notlar dışa aktarılır, `notlar` ve `rapor` güveni yazar;
D6'nın notları gelince iki yönlü fark.

Ayrıntılı plan (2026-11-13; kullanıcı üç öneriyi onayladı: envanteri Fable çıkarır, Opus denetler; envanter
eşleştirmeden önce onay beklemez; Fable 5.2 ve Opus 5.5 yüksek düşünmeyle, örneklem ≈30). Yeri `scripts/d1-yz.py`
(plandaki `d1-prova.py` alt komutları yerine ayrı betik: o dosya 850 satırdı),
çıktılar `data/d1/provalar/<birim>/` (kapalı depo). Çağrılar taslak yazımıyla aynı düzende: `claude -p`, proje dışında,
araçsız (girdi istemdedir), yüksek düşünme.
- D7.1 İstem ve şema: `docs/d1/karsilastirma-istemi.md` (sürümlü; sürüm özeti her çıktıda), iki görev (envanter,
  eşleştirme), JSON çıktı şeması. Girdiler: gizlenen metin (Arapça asıl cümle kimlikleriyle, Türkçe tercüme
  yanında), taslak (okuma sayfasının blok çapalarıyla, Arapça ve tercümesi), envanter.
- D7.2 Envanter (cevap anahtarı): gizlenen metin nükte nükte, taslaklardan bağımsız: kimlik (`N01`…), vecih, ilgili
  lafız ya da hey'et (Arapça), nükte (kısa Türkçe), İşârât'ın Arapça ve Türkçe cümle kimlikleri, Arapça alıntı. Fable
  çıkarır, Opus metne bakarak denetler (eksik, birleştirilmesi ya da bölünmesi gereken, yanlış); ayrılıklar
  kullanıcıya. Sabitlenir (`envanter.json`, sürümlü); D8 ve D2'de aynı envanter kullanılır.
- D7.3 Eşleştirme: 3 taslak × 2 model (Fable 5.2, Opus 5.5), birbirini görmeden. Envanterin her nüktesi için durum
  (`aynen`, `kismen`, `farkli_gerekce`: aynı lafızda başka nükte, `yok`), taslağın çapaları ve taslaktan birebir
  alıntı, bir cümle gerekçe. Envantere bağlanmayan her taslak iddiası `fazla`: çapası, alıntısı, taslağın kendi
  işareti (kaynaklı ya da kendi tespiti), İşârât'la çelişiyorsa hangi nükteyle; `fazla`nın hepsi "ehline sor".
- D7.4 Denetim ve birleştirme: alıntılar kendi metninde aranır (hareke ve noktalama yok sayılarak), kimlik ve çapa
  denetlenir; geçmeyen satır silinmez, `denetimsiz` işaretlenir. İki modelin uyuştuğu ve ayrıldığı satırlar; sayılar:
  kapsama (`aynen` + `kismen` / envanter), `farkli_gerekce`, `yok`, `fazla` (kaynaklı, kendi tespiti), çelişki.
- D7.5 Rapor: `yz-karsilastirma.md`: taslak başına sayılar ve iki modelin ayrılık oranı; nükte × taslak çizelgesi
  (hiçbir taslağın yakalamadığı, hepsinin yakaladığı nükteler); taslak başına fazlalar ve çelişkiler; ayrılıklar.
- D7.6 Kullanıcının sayfası: `okuma --yz` → `data/d1/okuma-yz.html` (okuyuculara giden `okuma.html` değişmez):
  İşârât paragrafının yanında nükteleri ve taslaklardaki karşılıkları, taslak bloğunun yanında bağlı nükte ya da
  "fazla"; satır başına "metinde tutuyor / kısmen / tutmuyor" işareti ve dışa aktarma.
- D7.7 Sınama: örneklem (≈30 satır, durumlara ve uyuşma/ayrılığa göre katmanlı) kullanıcı metne bakarak işaretler,
  güven oranı rapora; D6'nın notları gelince iki yönlü fark (yapay zekânın kazancı, eksiği) rapora. **Durum (2026-11-13):** ilk dışa aktarımda
  (`d1-notlar-Fatih-202611131237.json`) 8 işaret, hepsi taslak 1'in N01–N04 satırları, örneklemden yalnız biri.
  **Bitti (2026-11-14), âyet masasında:** `d1-notlar-Fatih-202611141813.json`, 38 işaret; örneklemin 30 satırının
  30'u işaretli: 27 tutuyor, 3 kısmen, 0 tutmuyor, **güven %95** (tutuyor + kısmen/2). Katmanlar: ayrılık 5 satırda %80
  (3 tutuyor, 2 kısmen), aynen 5'te %90 (taslak 1 N19'da iki okuyucunun "aynen"i kısmen tutuyor), çelişki 2, fazla 5,
  kısmen 5, farklı gerekçe 4, yok 4'ün hepsi tutuyor. Örneklem dışı 11 işaret (ikisi 13'ündeki dosyadan) %95, güvene
  girmez. Rapor `provalar/11-12/yz-karsilastirma.md` › "Sınama (D7.7)": örneklem ve örneklem dışı ayrı, ayrılıklarda
  her okuyucunun hükmü ve kullanıcının işareti, tam tutmayanlar (`d1-yz.py rapor`; önceden örneklem dışı işaretler
  güvene karışıyordu). İki yönlü fark (okuyucu notlarıyla) D6'nın daralmasıyla D6.3'e kaldı: 13'ündeki dosyanın 18
  notu ve ölçüt çizelgesi `notlar.md`'ye işlendi.
- **Dersler (D8'e ve karşılaştırıcının sonraki sürümüne):**
  - Karşılaştırıcı güvenilir: "yok", "farklı gerekçe", "fazla" ve çelişki hükümleri örneklemde hiç şaşmadı. Fazlanın
    "İşârât'ta karşılığı yok" tespiti tutuyor; fazlanın kendisinin doğru olup olmadığı yine ehlinindir (D6, D9).
  - "Aynen" bazen cömert: N19'da iki okuyucu birlikte "aynen" dedi, metin kısmen tutuyor; D9 da taslak 1'de N13 ve
    N34'ün "aynen"inin fazla olduğunu göstermişti. İstemin sonraki sürümünde "aynen" ölçütü sıkılaşır (nüktenin
    gerekçesi de taslakta olmalı, yalnız lafız ve sonuç değil).
  - Ayrılıklarda tek okuyucu sistemli olarak haklı değil: işaretli dört ayrılığın ikisinde Opus ("yok" dedi, Fable'ın
    "kısmen"i fazla buldu), birinde Fable, birinde ikisi de tutuyor; N22'de yalnız Opus işaretli, tutuyor. İki kör
    okuyucu kalır; ayrılık işareti "buraya bak" olarak doğru çalışıyor.
  - "Kısmen" ile "farklı gerekçe"nin sınırı bulanık (N38'de ikisi de tutuyor): ikisi sayılarda ayrı kalır ama kapsama
    oranı yalnız aynen + kısmen olduğu için bu sınır kapsamayı oynatır; D8'in ölçümünde iki okuyucunun ortalaması ve
    farklı gerekçe ayrıca verilir.
**D7 kapandı (2026-11-14).**

**D2. Bakara 11–12, E2'nin eserleriyle** (eski D1.7). Aynı birim, aynı model ve düşünme, aynı istem sürümü; değişen
yalnız eklenen eserler (E2 ve klasik eserler bağdaştırıcısı prova sunucularına girer). Üç taslak (kullanıcı onayladı,
2026-11-12; aynı şartlarda üç taslak birbirinden epey farklıydı: İşârât'tan 29, 21, 36 yer). Fark: yeni eserlere
dayanan iddia, belâgat isabeti, uydurma, okuyucuların notları; D1 ile aynı ölçüt çizelgesi; D7'nin envanteriyle
kapsama. **Sıra ve taban (kullanıcının kararı, 2026-11-13; önceki "D8'den sonra" kararının yerine):** D2'nin şartı
D1 ile aynı olmaktır; bu yüzden D8'den önce, D1'in istemiyle (`prova-istemi.md` v1-ince) yazılır ve D1'in
taslaklarıyla karşılaştırılır. İstemde değişen yalnız me'haz listesine eklenen klasik eserler satırıdır (eklenti
olmadan eserler görünmez; usule dokunmaz); sürümü `v1-ince-klasik` diye yazılır. Prova sunucularına `klasik` profili
eklenir (İşârât'ı taşımadığı için gizleme gerekmez; sızıntı testi yine çalışır). D8 sonra istemi değiştirir ve
D2'nin taslaklarıyla karşılaştırılır.
**Bitti (2026-11-13).** Taslak 4–6 (`istem-ince-klasik.md`: D1'in `istem-ince.md`'si ve me'hazda klasik eserler satırı;
Fable 5.2, yüksek; 698–730 sn, 7,56–8,10 $), taban D1'in ince taslakları 2 ve 3 (kullanıcının önerisi: taslak 1 tam
istemle, yalnız bilgi). Ölçüm D7'nin karşılaştırıcısıyla ve yeni `KAYNAK` göreviyle (`d1-yz.py kaynak`, `d2-veri`).
Rapor `data/d1/provalar/11-12/d2-rapor.md`. **Sonuç: eserler kapsamayı artırmadı, dayanağı güçlendirdi.** Kapsama D1
ortalaması 30, D2 28,7 kalem (taslaklar arası oynamanın içinde); aynen yakalanan 11'den 12,3'e. Hiçbir taslağın
bulamadığı nükteler aynı (N05, N08, N24, N25, N27, N28, N22): İşârât'a has, kaynakta hazır durmuyor. Üç taslak da
Delâil'in bu âyeti işleyen iki yerini buldu: fıkra 425 (إنما'nın malûmiyeti, ألا ve إنّ ile red: İşârât'ın N32, N38,
N39 nüktelerinin aslı; D1 bunları müfessirlerden ya da kendi tespiti olarak veriyordu) ve fıkra 264 ("ألا إنهم هم
المفسدون"un isti'nâfı: İşârât'ta yok, doğru bir fazla). Klasik esere dayanan 26 iddianın hiçbirinde kaynak iddiayı
yalanlamıyor (Fable 22, Opus 20 tam destekli, kalanı kısmen); 19'u İşârât'ın bir nüktesine karşılık geliyor. Risk:
kayıtlı sözün genellenmesi ("قد", "من معاني" → "hâssa-i âmme") ve kaidenin kaynakta olmayan sonuca taşınması; ehline
altı not. Klasik kaynaklar tefsir kaynaklarının yerini almadı, yanlarına geldi (5–8 kaynak). Ezber şüphesi artmadı.
Dersler D8'e (aşağıda).

**E5. Kalan klasik eserler ve yeni tanıtım (bitti, 2026-11-25; yayında).** "Sıradaki"deki kayıt (kararlar dahil):

- E5 **Kalan klasik eserler:** E2'den sonra, aynı ölçütle (`docs/eserler/klasik.md`). Sırada (b)'nin 2. dilimi (kullanıcı, 2026-11-13); 3. dilim ve (c) "Sonra"da. **Tanıtım** (kullanıcının kararı, 2026-11-22: eklenti zayıf kaldı, bu hafta 68 çağrı): eklenti "Risale'nin havale ettiği klasikler" diye tanıtılır (seçim Risale'deki anmalardan); sitede, sunucu talimatında ve dizin metinlerinde.
  **Ön çalışma ve kararlar (2026-11-24):** Risale'de adı geçen eserler türleriyle (`docs/e5-risalede-anilan-eserler.md`:
  102 eser, 792 cümle; havale yalnız 24 cümle). Kullanıcının kararları: (1) tanıtımın sözü **"Risale'nin havale ettiği
  ve dayandığı klasikler"**, her eserin Risale'deki yeri türüyle (havale, nakil, değerlendirme); (2) **`risale_refs`**:
  her klasik eserin kaydında Risale'nin onu andığı cümlelerin kimliği ve türü (`catalog/klasik.py`'de elle, onaylı
  liste), `build` atfı genel veritabanından alır, `list_works` döndürür (Risale'nin metni kopyalanmaz); (3)
  **Şerhu'l-Mevâkıf (c)'den 2. dilime** (nüsha: OpenITI `0756CadudDinIji.Mawaqif.JK001335`, Umeyre, Dâru'l-Cîl 1997:
  adı "el-Mevâkıf" ama Seyyid Şerîf'in şerhi, metin `# المتن #` ile ayrılıyor; 460 bin kelime); (4)
  **er-Risâletü'l-Hamîdiyye** (Hüseyin el-Cisr) (c)'ye: OpenITI'de yok, izinli nüsha aranır.
  **Bu turun eserleri (kullanıcının kararı, 2026-11-24):** Şerhu'l-Mevâkıf, Şerhu'l-Makāsıd, et-Telvîh (tamamı;
  `risale_refs` Mukaddemât-ı İsnâ Aşer'i gösterir), el-Fıkhu'l-Ekber, el-Munkız (tanıtımda "Risale'de adıyla anılmaz"),
  el-Mevâhibü'l-Ledünniyye (3. dilimden alındı: havale edilen eser); ≈1,44 milyon kelime. İhyâ son alt adım.
  - E5.1 İndirme (`fetch klasik`) ve ham verinin incelemesi: başlık yapısı, katmanlar (Îcî'nin metni ve Cürcânî'nin
    şerhi `# المتن #` ile; Telvîh'te Tavzîh'in metni), sayfa ve dipnotlar; örnekler kullanıcıya.
  - E5.2 Ayrıştırma (`books/klasik_openiti.py`), testler; `risale_refs` listesi (rapordan, kullanıcı onaylar) ve
    `list_works`'te gösterimi.
  - E5.3 Profil, vektörler, talimat (`KLASIK_INSTRUCTIONS`: kelâm, tasavvuf ve siyer de), tanıtım (site, dizin
    metinleri, eklenti skill'i), çağrı seti, yayın; Yenilikler taslağı.
  - E5.4 İhyâu Ulûmi'd-Dîn: ayrı kurulum, anlamsal aramaya etkisi ölçülür.
  **Önceden verilen kararlar (kullanıcı, 2026-11-24):** (1) şerhin içindeki metin (Îcî'nin Mevâkıf'ı, Sadrüşşerîa'nın
  Tavzîh'i) aynı eserde işaretli katmandır, eser şârihindir, ayrı eser çıkarılmaz; (2) `risale_refs` yalnız müellifin
  sözündeki havale, nakil ve değerlendirmeyi kapsar (tefe'ül, yalnız anma, talebe sözü girmez; kopyalar asıl yere
  indirgenir), 1. dilim eserleri dahil; liste rapordan çıkarılıp okunur, kullanıcı bakar, sonra kataloğa girer;
  (3) nüsha kötü çıkarsa OpenITI'deki başka sürüme geçilir, sebebi örnekle bildirilir; (4) dizin metinleri (Anthropic,
  OpenAI) başvurular sonuçlanınca değişir, taslağı hazır bekler; site, talimat ve eklenti skill'i E5.3'te; (5) uçtan
  uca deneme temiz ve araç çıktısı farkı yalnız beklenen farksa yayın sorulmadan yapılır, sorun çıkarsa durulur;
  (6) İhyâ anlamsal aramada öbürlerinin önüne geçerse (ölçüm) varsayılan aramadan çıkar, eser verilince aranır;
  (7) İhyâ'da Irâkî'nin tahrici varsa ayrı katman; Risale'nin İhyâ künyeli hadisleri İhyâ'daki yerine mekanik lafız
  bağıyla bağlanır.

Yapılanlar (2026-11-24 gece – 2026-11-25; kullanıcı bu seferlik E5.1'in örneklerini göstermeden sürmeye izin verdi):
- **Ön çalışma:** `docs/e5-risalede-anilan-eserler.md`: Risale'de adı geçen 102 eser, 792 cümle; havale yalnız 24
  cümle (14 eser). Yan bulgu B10 (Arapça Mesnevî'nin muhakkik eki).
- **E5.1 nüshalar** (ham verinin incelemesinden): Şerhu'l-Mevâkıf OpenITI'de Îcî'nin adı altında "المواقف"
  (Umeyre, Dâru'l-Cîl 1997; içi Seyyid Şerîf'in şerhi): ShamAY0033881 (başlıklı) alındı, JK001335 aynı baskı,
  başlıksız. Şerhu'l-Makāsıd JK001157 (başlık satırı yok; ShamAY da öyle). Telvîh: JK007110 yalnız Teftâzânî'nin
  şerhi, başlıksız; ShamAY0034200 aynı baskıda Tavzîh'le sayfa sayfa iç içe: metin JK'dan, başlıklar ShamAY'den
  eşleştirmeyle. Munkız ShamAY0033739 (Câbir; JK 23 uzun paragraf). Fıkh-ı Ekber Shamela0006388. Mevâhib
  Shamela0023685. İhyâ JK000001 (Irâkî'nin tahrici metnin içinde "+ حديث … +"), başlıklar Shamela0009472'den.
- **E5.2 ayrıştırma** (`books/klasik_serh.py`): seri kuralıyla başlık ağacı (sıra sayılı başlık ancak serisinin
  sıradaki numarasıysa bölüm açar; içindekiler satırları ve tekrarlar metin kalır; Mevâkıf'ta 396 başlıktan 19'u
  reddedildi, bir başlık tür kelimesiyle düzeltildi). Mevâkıf'ta baskının "المتن"/"الشرح" satırları alt bölüm,
  metin bölümü katman (`authority: metin`, Îcî; 146). Makāsıd'da bölümler "قال المبحث …" aktarmalarından, sabit
  seviyeyle (مقصد > فصل > مبحث). Telvîh ve İhyâ'da paragraf başlıklı sürümde ilk kelimeleriyle bulunur (Telvîh 6
  kelime, yayımlanan kimlikler bununla; İhyâ 8 kelime, pencereli: sık kalıplar imleci kaydırıyordu). İhyâ'da 4.486
  tahric ve Irâkî'nin mukaddimesi (hutbenin ortasında) Irâkî'nin şerhi (`commentator`), Gazâlî'nin metninde "+"
  kalmadı; açık kalan tahric sonraki paragrafa yalnız oradaki ilk "+" kapanışsa sürer. Muhakkikin «1» işaretleri
  (Mevâhib) ayrıldı. Sınırlama: Makāsıd ve Telvîh noktalamasız (cümle ortalama ≈250 ve ≈110 kelime; B3 gibi).
- **`risale_refs`** (`catalog/klasik.RISALE_REFS`, `RISALE_UNNAMED`): 24 kayıt, müellifin sözündeki havale, nakil,
  değerlendirme; kopyalar asıl yere; Telvîh'te Mukaddemât'ın yeri `section_here`. `build_db` klasik profilde
  `work_refs` (atıf genel veritabanından), `list_works` döndürür. İhyâ künyeli hadisler: `risale_quotes` (her
  kurulumda hesaplanır, Osmanlıca ciltler hariç; 13 hadis, 45 yer), İhyâ cümlesinde `in_risale`.
- **E5.3 sunum:** `KLASIK_INSTRUCTIONS` (kelâm, usûl, tasavvuf, siyer; katmanlar; `risale_refs` türleri;
  `in_risale`), klasik `list_works` açıklaması (`KLASIK_DOCS`), site (`klasik.html`, `en/classical.html`, ana sayfa
  kartı), eklenti 1.0.2 (yandaki depoda commit, push kullanıcıda), çağrı seti, Yenilikler taslağı
  `docs/yenilikler/2026-11-25-klasik-eserler-2.md`, dizin metni taslağı `docs/e5-dizin-metni-taslagi.md`.
- **Vektörler:** 57.510 cümle, Voyage ≈4,8 milyon token (2,91 + 1,91). İhyâ'nın anlamsal aramaya etkisi (12 soru):
  ilk 10'un %23'ü, tasavvuf sorusunda 10/10, öbür alanlarda 0–6/10, öbür eserleri dışarı itmiyor: varsayılan aramada
  kaldı (karar 6).
- **Uçtan uca deneme** (claude -p, yalnız klasik sunucu, üç soru): `risale_refs`'i türüyle kullanıyor, Risale'yi
  okumadığını söylüyor; Îcî'nin metni ile şerhi ayrı alıntılıyor; Telvîh'te "dört mukaddime" ile Risale'nin "isnâ
  aşer"ini tespit edemediğini açıkça söylüyor; İhyâ'da tahrici Irâkî'ye veriyor.
- **Yayın:** `PROFIL=klasik scripts/tefsir-sunucu.sh gonder` iki kez (kayıtlar `klasik-yayin-20261125-005834`,
  `klasik-yayin-20261125-012923`; beklenen farklar talimat, eser listesi, arama sırası, yeni çağrılar, âyet alıntı
  sayısı), tefsir sunucusunun çıktısı değişmedi; site `scripts/deploy.sh --site`. Klasik veritabanı 177 MB.

**E2. Belâgat eserleri ve Risale'nin andığı önemli kaynaklar (bitti, 2026-11-13; 1. dilim)** (kullanıcının kararı, 2026-11-12: klasik eserler iki
parçaya ayrıldı; kalanı E5). Ölçüt (kullanıcı onayladı, 2026-11-09): bir eser şu üç şarttan en
az ikisini tutarsa girer:
1. Risale onu ya da müellifini adıyla anıyor, ya da Risale'deki bir hadisin künyesi o kitabı gösteriyor (veriden
   sayılır: `search` ile adlar, `data/interim/hadis/kunye.md` künyeler).
2. Muhakkiki bilinen bir dijital nüshası ve açık izni ya da lisansı var (önce OpenITI).
3. Gerçekçi bir sohbette ona soru gelir (medrese ders kitaplarının çoğu bunu tutmaz).

Gerekçe: her eser anlamsal aramayı sulandırır ve bellek ister (tefsir makinesi 8 GB, 1,3 GB kullanılıyor).
"Bediüzzaman'ın ezberlediği 90 kitap" bir liste değil, bir rivayettir; çoğu ders kitabıdır. Beklenen sonuç 15–30
eserlik bir küme, 90 değil. Abduh ve Menâr kaynak alınmaz (`catalog/excluded.py`).
- E2.1 Aday listesi: önce belâgat (İşârât'ın adıyla dayandığı Delâilü'l-İ'câz, Esrârü'l-Belâga, Miftâhu'l-Ulûm;
  Keşşâf tefsirde var), sonra Risale'nin adıyla andığı önemli kaynaklar; her aday üç şartla ve OpenITI nüshasıyla
  (`docs/eserler/klasik.md` (b) ve (c)).
  **Bitti (2026-11-13):** `docs/e2-adaylar.md`. Anma sayıları genel veritabanından (Türkçe ve Arapça yazılışlarla),
  nüshalar OpenITI'den (GitHub, salt okuma; muhakkik ve yayınevi sürümün `#META#` satırlarından). Öneri: **1. dilim
  (belâgat ve terim, D2'nin ön şartı):** Delâilü'l-İ'câz (Şâkir), Esrârü'l-Belâğa, Miftâhu'l-Ulûm, et-Ta'rîfât,
  el-Müfredât (≈2,5 milyon kelime); **2.** Şerhu'l-Makāsıd, et-Telvîh, el-Munkız, el-Fıkhu'l-Ekber, İhyâ; **3.**
  Şerhu'ş-Şifâ (öneri: hadis sunucusunda eş-Şifâ'nın yanında), el-Mevâhib; seçmeli Sîbeveyh, Îzâh ya da Muhtasar,
  Kâmûs; bekleyen (nüsha ya da boyut) Şerhu'l-Mevâkıf (yalnız OCR), Fütûhât, Bidâye, Fütûhu'l-Gayb ve Mektûbât
  (OpenITI'de yok), Nesîmü'r-Riyâz, Mîzân-ı Şa'rânî. Dört soru kullanıcıya (belgenin sonu).
- E2.2 **Seçim (kullanıcı, 2026-11-13):** önerilen eserlerin hepsi kıymetli, hepsi listelere girer. 1. dilim
  (Delâilü'l-İ'câz, Esrârü'l-Belâğa, Miftâhu'l-Ulûm, et-Ta'rîfât, el-Müfredât) şimdi: E2.3 bunlarla. 2. ve 3. dilim
  sonra, bu sırayla (E5): `docs/eserler/klasik.md` (b). Şerhu'ş-Şifâ hadis sunucusuna (`docs/eserler/hadis.md` (b)).
  Seçmelilerden şimdi giren yok; seçmeliler ve bekleyenler (Fütûhu'l-Gayb, Mesnevî, Mektûbât "çok çok kıymetli")
  klasik.md (c)'de, yer ve zaman müsait olunca E5'te. Kullanıcının D7 üzerine sözü: karşılaştırıcının bulguları
  muhteşem, yakalanmayan nükteler beklenenden çok az; taslağın fazladan yakaladığı her şey projenin amacı olan ayrı bir
  zenginliktir.
- E2.3 Ayrıştırma: OpenITI ortak ayrıştırıcılarıyla (`books/tefsir_openiti.py`, `hadis_openiti.py` örnek).
  **Bitti (2026-11-13, 1. dilim):** `catalog/klasik.py`, `sources/klasik.py` (`fetch klasik`), `books/klasik_openiti.py`.
  Ham verinin incelemesinden çıkanlar: (1) Shamela sürümlerinde başlık işareti yer yer metnin içine düşmüş (Esrâr'da
  "الفصل" kelimesinin "فصل"i, Miftâh'ta mukaddimedeki kısım sayımı): başlıktan sonraki satır `</span>` ya da
  noktalamayla sürüyorsa başlık metne geri katılır, kelime düşmez; (2) kaynağın satırı baskının paragrafıdır, yalnız
  sayfa sınırında bölünmüştür (tefsirlerdeki "cümle sonunda biter" kuralı Esrâr'ı 1.520 satırdan 74 paragrafa
  indiriyordu); (3) beyitlerin mısralarını ayıran "..." cümle sonu sayılıyordu: tek beyit `verse` paragrafı, tek cümle
  (`sentences.split_paragraph`); (4) Müfredât'ın Dâvûdî baskısında (Shamela) madde başlığı işareti kelimelerin içine
  girmiş ("[الح|شر|/ 14]"), metin kurulamıyor: Kîlânî'nin JK sürümü alındı, madde (kök) düğümü paragrafın "kök :"
  başlangıcından, harf kitabı kökün ilk harfinden (bu baskıda و ه'den önce); (5) Ta'rîfât'ta Ebyârî'nin JK sürümünde
  OCR artıkları var: DKİ'nin Shamela sürümü alındı; (6) Esrâr'ın bu sürümü son paragrafın ortasında biter (`gaps`).
  Sonuç: 5 eser, 2.586 bölüm (Delâil 58 bölüm ve Şâkir'in 700 fıkrası, Müfredât 28 harf kitabı ve 1.600 madde,
  Ta'rîfât 28 bab), 15.148 cümle, ≈570 bin kelime. Testler `tests/test_klasik.py`. E2.1'in kelime sayıları yanlıştı
  (harf sayısıydı), `docs/e2-adaylar.md` ve `klasik.md`'de düzeltildi.
- E2.4 Nerede durur: **karar (kullanıcı, 2026-11-12): yeni bir "klasik eserler" bağdaştırıcısı**, tefsirlerle
  karışmasın diye; tefsir makinesinde (8 GB, bunun için alındı), tefsir sunucusunun yanında. Kurulum: profil, sunucu
  ve talimat, Caddy yönlendirmesi, sitede eklenti sayfası.
  **Yayında (2026-11-13; kullanıcının onayıyla):** profil `klasik` (`data/dist/klasik/risale.db` 40 MB,
  vektörler 15.148, Voyage ≈1,2 milyon token), sunucu `KLASIK_INSTRUCTIONS` (araçlar tefsirinkiyle aynı: list_works,
  get_outline, read_section, get_passage, search, semantic_search, find_sentence, find_ayah, get_ayah, cite;
  muhakkikin girişi `layer`), servis `docs/risale-mcp-klasik.server.service` (8003), Caddy `/klasik`,
  `scripts/tefsir-sunucu.sh` `PROFIL=klasik` ile, çağrı seti `tool_calls_klasik.json`, site `klasik.html`,
  `en/classical.html`, ana sayfada dördüncü kart, gizlilik politikası dört eklenti. Uçtan uca deneme (claude -p,
  yalnız bu sunucu): Delâil'in i'câz-nazım delili 7 kaynakla, fıkralar doğru, tercüme damgalı. Risale ve Tefsir
  sunucularının araç çıktısı son yayına göre değişmedi. Yayın: `PROFIL=klasik scripts/tefsir-sunucu.sh gonder`
  (kayıt `klasik-yayin-20261113-135607`), `scripts/deploy.sh --code` (Caddy, site; `yayin-20261113-135715`, fark yok).
  Canlı adreste başlatma, `find_sentence` ve `semantic_search` denendi. Yenilikler yazısı
  `docs/yenilikler/2026-11-13-klasik-eserler.md` (iki örnek soru eklentide denendi).

Biten kimlikli işin ayrıntısı "Sıradaki"den buraya taşınır (tek satırı yukarıda, "Biten işler"de).

**S30.1: telefon uygulamasının API'si** (2026-12-23, yayında `92a03d0`, `yayin.sh risale-kod`, araç çıktısında fark
yok; kullanıcı yan yana sayfayı okudu, bloklar doğru). Sözleşme `docs/s30-uygulama-plani.md` ve
`uygulama/api-v1.schema.json`. `bloklar.py` denetlenmiş cevabı bloklara çevirir (sitenin `sohbet.js` kuralları sunucuda),
`sohbet_v1.py` `/api/v1` uçlarını sitenin işleyicilerini çağırarak kurar: soru hattı, kota ve denetim tek yerde.
Kararlar: yorum ayrı blok değil (kullanıcı). Varsayımlar: kaynak numarası cevap başına, uygulama oturumu 90 gün ve
kullandıkça uzar, hesapsızda bağlantı sınırı uygulamada 100. Google belirtecinin imzası Google'ın anahtarlarıyla
denetlenir. Site uygulamanın süren cevabını almaz, uygulama da siteninkini.
Ölçü: 827 kayıtlı cevapta kayıp kelime 0, kaynağa gitmeyen numara 0, hepsi şemaya uyuyor. 15 tercüme satırı alıntıya
bağlanmıyor (Arapçası cümlenin içinde), paragraf olarak kalıyor. Yan yana sayfa (`scripts/s30-yan-yana.py`) iki kusur
buldu: art arda gelen nâşir meallerinin yalnız ilki alıntıya bağlanıyordu, kütüphanesine ulaşılamayan kaynağın etiketi
boştu. Yerelde üç gerçek soru: kopan bağlantı kaldığı yerden sürdü, bütün kaynakların metni açıldı.

**S30.9: uygulamanın İngilizce arayüzü** (2026-12-23, 0.4.0). Metinler `uygulama/src/metin.ts`'te iki dilde, eksik anahtarı
TypeScript yakalar. İngilizcesi sitenin sözcükleriyle aynı. Kural sitedeki gibi: telefon Türkçeyse Türkçe, başka her dilde İngilizce,
seçim Ayarlar › Dil'de. İstek dili `X-Dil` ile gider. Seçim ilk çizimden önce okunur (eskiden tema bir an sonra oturuyordu).
Sunucudaki eksikler: `config`in örnek soruları ve belge bağlantıları hep Türkçeydi. İngilizce sayfada açılan hadis, tefsir ve klasik
metnin başlığında kitabın adı Türkçe kalıyordu, sitede de (`cite_dili.localize_report`, 4135 gerçek rivayette İngilizce
künyeyle birebir). Düzen sağdan sola yazılan telefonlarda ters dönecek şekilde açıktı, kapatıldı
(`uygulama/plugins/soldan-saga.js`), Arapça metin bozulmadı. Öykünücüde Türkçe, Almanca, Arapça ve İngilizce ayarla denendi. Âyetin
altında İngilizcede yalnız adres durur (kullanıcının kararı, 2026-12-06).

**S30.7: Google girişi çözüldü, kapalı test yayında** (2026-12-23). Sebep eksik kayıttı: Play'in iki değil üç imza anahtarı var
(Android 16 ve öncesinin klasik anahtarı, Android 17'nin kuantum sonrası ve ikinci klasik anahtarı). Google'ın yardım sayfası üçünün de
kaydedilmesini ister, bizde ilk ikisi vardı. Uygulamanın hata ekranı imzaların yalnız birini gösterdiği için üçüncüsü görülmemişti.
Kullanıcı onu Play Console'da "bütün anahtarları kopyala" ile buldu, Google Cloud'a ekledi, giriş çalıştı. Yeni sürüm gerekmedi.
Aynı gün 0.4.1'in incelemesi bitti, kapalı test yayında.

**S30.7: Google girişi ve incelemeye gönderme** (2026-12-23, giriş o gün sonradan çözüldü, yukarıda). Dahili testteki 0.4.0'da "Google ile devam et"
tutmadı. 0.4.1 hatanın kodunu ve kurulu paketin imzasını ekranda gösterir: "[16] Account reauth failed" ve `15:8C:D6:77…`. Google
Cloud'daki kayıt ise `80:89:CB:D3…` idi. Kullanıcı sebebi Play Console'da buldu: Play iki anahtarla imzalıyor (klasik ve kuantum
sonrası), telefona ikincisiyle imzalanan paket gelmiş. İkinci Android kaydı açıldı, giriş aynı akşam hâlâ çalışmıyordu. Kullanıcı
beklemeden kapalı teste geçti: formlar ve mağaza sayfası dolduruldu, Google Grubu kuruldu, 0.4.1 Alpha kanalından incelemeye
gönderildi. Bakılacaklar `docs/s30-magaza.md`'de.

**S30.7: mağaza hazırlığı, ilk bölüm** (2026-12-23). Google'ın yardım sayfaları okundu: Türkiye'de bireysel hesapta kimlik ve son
90 günden adres belgesi, telefonun Play Console uygulamasıyla doğrulanması, 25 $, tacir beyanı (herkes, son gün
1 Şubat 2027). İmzanın ilk hâli yanlıştı: parolayı Gradle'a taşıyan ortam değişkenleri adında nokta olduğu için kabukta
düşüyor, paket sessizce deneme anahtarıyla imzalanıyordu. İmza artık derlemeden sonra atılıyor, betik imzacıyı denetliyor.
Gizlilik sayfasını yazarken bulunan eksik: hesapsızın bildirdiği cevapta günlük kimliğin özeti ertesi gün silinmiyordu
(`forget_guests`). Parmak izi ve biyometri izinleri (kullanmadığımız, `expo-secure-store`'dan) pakette kapatıldı.

**S30.6: arayüz siteye benzetildi** (2026-12-23, paket 0.3.0). Kullanıcı 0.2.0'ı denedi: "her şey çalışıyor", ama arayüz
S28.8'in kararlarını taşımıyordu ("websitedeki profesyonelliği yakalamalıyız"). Yapılanlar: soldan açılan panel (tam ekran
sayfa kalktı; yeni konuşma, güne göre geçmiş, altta hesap ve ayarlar dişlisi), üst şeritte konuşmanın adı, yeni konuşma için
+ yerine yazma işareti, sağ üstte sayılı "Kaynaklar" düğmesi ve sağdan açılan panel, tek parça soru kutusu (içinde
Özlü · Ayrıntılı, yuvarlak ok düğmesi), ortalı karşılama ve "Başka örnekler", kenar çizgili alıntılar, geri bildirim yalnız
son cevapta. Paneller yana kaydırarak da açılıp kapanır (`src/Cekmece.tsx`, ek paket yok). Farklar bilerek: satır işlemleri "…"
düğmesinde (parmakla kalem ve çöpe basmak zor), ayarlar pencere değil sayfa.
Sunucuda bulunan hata (`bloklar.script_of`): Kur'ân'a dayanan alıntı Türkçe mealse de âyet yazısı sayılıyor, uygulamada sağa
yaslı çiziliyordu. Artık `latin`, uygulamada "Kur'ân-ı Kerîm · meali" diye. Yayına arayüz onayıyla birlikte gider.
Öykünücüde Android 17 ve 9'da, açık ve koyu temada, büyük yazıda bakıldı.

**S30.6: ilk sürümün ekranları** (2026-12-23, paket 0.2.0). Eklenenler: Google (telefonun hesap seçicisi, kendi küçük
modülümüz `modules/google-giris`, üçüncü taraf paket yok) ve e-postayla giriş, hesap açma, parola yenileme. Konuşmalar
(açma, ad, silme), hesapsızda telefondaki son konuşma. Cevabın altında "Aradığınızı buldunuz mu?", paylaşma, bildirme.
Ayarlar: tema, yazı ve ayrı Arapça yazı boyutu, saklama, paylaşılan bağlantılar, çıkış, hesabı silme, belgeler. Uygulama
tümden kapanınca süren cevap açılışta sürer. Eski sürüme "Güncelleyin" kartı (`min_version`).
Öykünücüde (Android 17, hesap ve silme akışları dahil; Android 9'da ana akışlar) yerel servisle denendi. Bulunup
düzeltilenler: hesapsız başlayan konuşma girişten sonra devam ediyormuş gibi görünüyordu, sunucu ise öncesini almıyor (artık
yazı kutusu yeni konuşma olacağını söyler ve öyle açılır), geçmişten açılan cevapların altında düğmeler yoktu, yeni soru
ekranın üstüne çıkmıyordu, Arapçayla başlayan kaynak satırı ters diziliyordu, telefonun penceresi "OK" diyordu (kendi
penceremiz). Google kitaplığı 1.1.1'de: 1.2 Expo'nun Kotlin'inden yeni. Google girişi hesap seçiciye kadar denendi, sonrası
Google Cloud'daki Android istemcisini ister (S30.7). Derleme süreçleri açık kalıp belleği doldurdu, öykünücü kapandı:
betik artık bitince kapatır.

**S30.5: prototip** (2026-12-23; kullanıcı kendi telefonunda denedi: Arapça rahat okunuyor, kaynak sayfası güzel. Çerçeve kararı
kesinleşti: React Native ve Expo). `uygulama/`: tek
ekran (soru, akan cevap, devam sorusu, Özlü ve Ayrıntılı, yazı boyutu, dört hazır cevap), alttan açılan kaynak sayfası
(öncesi, devamı, Türkçesi). Yazı tipleri ve renkler `tasarim.py uygulama` ile ortak tasarımdan (Android woff2 ve değişken
ağırlık almaz, sabit ttf). Derleme yerelde: ilk derleme 11 dakika, sonrakiler 2–3, telefon APK'sı 34 MB (arm64 ve armv7),
herkesçe bilinen deneme anahtarıyla imzalı. Öykünücüde Android 17 ve 9'da bakıldı: harekeler kesilmiyor, [1] sağdan sola
satırın sonunda, âyet en büyük yazıda düzgün, koyu tema, kopyalama, uçak kipinde kopan cevabın sürmesi çalışıyor. Bulunan
ve düzeltilenler: Türkçe cümle içindeki Arapçanın harekesi üst satıra değiyordu (öyle satırların aralığı 2 kat), soru
gönderilince klavye kapanmıyordu.
Kullanıcının bulduğu: cevap gelirken başka uygulamaya geçip dönünce "Bağlantı koptu", bir kez de "Cevap alınamadı".
Sebep sunucuda: cevap bağlantıya yazılınca "ulaştı" sayılıp siliniyordu, arkadaki telefona ulaşmamış olabilir. Artık
uygulama aldığını bildirince silinir (`ask/received`, `job.id`), bildirilmezse en çok bir saat bellekte bekler (gizlilik
sayfasındaki süre). Uygulamada: arkada geçen süre deneme sayılmaz, öne gelince beklemeden bağlanır, ilk deneme okuyucuya
söylenmez, 40 saniye sessiz bağlantı ölü sayılır, hesapsızın eskiyen anahtarı sessizce yenilenir. Ölçü: yazılanları yutup
bağlantıyı koparan bir vekille, uygulama arkadayken biten cevap dönünce bir saniyede uyarısız geldi. Aynı zaaf
sitede de vardı, aynı düzeltme oraya da yapıldı (kullanıcının isteği): sayfa `api/sor/alindi` ile bildirir, arkadayken
deneme harcamaz, 20 saniyeden uzun arkada kalınca bağlantıyı yeniler. Tarayıcıda aynı vekille: cevap kaybolduktan sonra
sayfaya dönünce ve sayfa yenilenince yarım saniyeden kısa sürede geldi, bir daha gösterilmedi. Yayında `1ecc6c8` (`yayin.sh risale-kod`, 98 çağrıda
fark yok).

**S29: sabah kullanım raporu** (2026-12-17; yayında `f5357a0`, `yayin.sh risale-kod tefsir-kod klasik-kod`, araç
çıktısında fark yok). Kullanıcı Âyinedâr'ın kullanımını her seferinde sormadan görmek istedi (kullanıcının kararı:
sabah e-postası, hesapları ayrı, eklentilerde kendi kullanımını ayıran gizli adres şimdilik yok). `kullanim_raporu.py`
sohbet, siteler ve dört eklentinin sayılarını toplar, ana makinedeki `risale-rapor.timer` 08.00'de (Europe/Istanbul)
protonmail adresine gönderir. Tefsir ve klasik sayıları tefsir makinesinden Tailscale üzerinden
`/kullanim/<anahtar>` ile (`rapor` adlı iç erişim anahtarları, `/mcp`'yi açmaz). Ayarlar `.env.sunucu`'da (`RAPOR_*`).
İlk raporun bulgusu: kullanıcının hesapları ayrılınca hesaplı okuyucu günde ≈1, son 7 günün 84 sorusunun 27'si
kullanıcının, okuyucularınkinin 33/57'si hesapsız. Deneme e-postası gönderildi.

**S1. Yenilikler sayfası.** Sitede tarihli kısa yazılar (ilki: hadis ve tefsir bağdaştırıcıları), her yazının
sonunda WhatsApp'a kopyalanacak metin; paylaşılınca önizleme çıksın diye bütün sayfalara Open Graph etiketleri.
Dışarıya istek yok kuralı sürer.
Durum (2026-11-09): kullanıcının kararları betik, yalnız Türkçe, sade kart. `scripts/site-uret.py`, yazılar `docs/yenilikler/` (iki taslak: hadis ve tefsir bağdaştırıcıları, ilk düzeltmeler), 18 sayfada Open Graph, menüde Yenilikler, RSS. Yayın: `scripts/deploy.sh --code`; sonra telefonda bir bağlantı paylaşılarak önizleme denenir.

**S2. Sitenin yenilenmesi.** Karar (2026-11-09): bütün Türkçe sitede "eklenti" (yapıldı); Claude'un menü adları kurulum adımlarında kalır. Site üç bağdaştırıcılı ağı anlatır: Risale eksende; Kur'ân, hadis kitapları ve
tefsirler etrafında; her söz cümle düzeyinde adresli. Ana sayfada üç sunucuyu birlikte kullanan gerçek bir cevap
(kısaltılmadan, işaretleri veritabanıyla denetlenmiş), sayılar, "kimin için" (araştırmacı, akademisyen, ders
hazırlayan).
Kararlar (kullanıcı, 2026-11-09): plan ve öneriler onaylandı; Katkı sayfası "Hata bildirin" oldu (D1'in mütehassısı ilanla değil davetle), girişte süs âyet yok, İngilizce sonra.
- S2.1 Ana sayfa (bitti): giriş, sayılar, üç eklenti kartı, üç eklentili örnek cevap (kullanıcının claude.ai sohbeti, 9 Kasım 22.15; 13 kaynağın alıntıları veritabanıyla birebir; soru metni sohbette yoktu, önerilen soru yazıldı), karşılaştırma, kimin için, güvence, ekleme ve adresler, son yenilikler, kaynaklar.
- S2.2 `risale.html` (bitti), `katki.html` "Hata bildirin" (bitti).
- S2.3 Betik `scripts/site-uret.py` (eski adı site-yenilikler.py): menü ve alt bilgi ortak, sayılar veritabanından, son üç yazı, `sitemap.xml`; `robots.txt` (bitti).
- S2.4 İngilizce sayfalar (bitti): ana sayfa, `en/risale.html`, `en/contribute.html` "Report a mistake"; menü ve alt bilgi betikten.
- S2.5 Yayın (2026-11-09).

**D1 Taslakların yazılması (D1.1–D1.4, D1.7, D1.8; kapandı 2026-11-13).** Kalanı ayrı aşamalar oldu (kullanıcının
kararı, 2026-11-13): D1.5 ve D1.6 → D6 (bilirkişi okuması), D1.9 → D8 (taslak altyapısının güncellenmesi); yeni D7
(yapay zekâ karşılaştırıcısı).

- **Fikirden geldiği yer** ("Fikirler"den taşındı, 2026-11-14: fikir D1 olarak sıraya alınmıştı):
  **İşârâtü'l-İ'câz usulüyle yapay zekâ taslağı (yeniden değerlendirme, 2026-11-09; D1 olarak sıraya alındı):** kullanıcının yola çıkarkenki
    asıl fikri: model İşârât'ın usulüyle taslak yazar, mütehassıslar doğrular, ekler, çıkarır. Bilgili kişilerin
    geri dönütü: model İşârât'ın şeklini ve usulünü iyi takip edip tatbik edebilir, bu kullanılmalı. 2026-11-04
    değerlendirmesi (`docs/tefsir-pilot-degerlendirme.md` "4") taslağa karşıydı (akıcılık eksiği gizler, heyeti
    düzeltmeye bağlar, sorumluluk). Yeni öneri: kör denemeyle sınamak. İşârât'ın kapsadığı aralıkta (Fâtiha, Bakara
    1–33) model İşârât'ın usulünü (kendi Mukaddemat'ı ve önceki âyetler) görür, sınanan âyetin İşârât metnini görmez;
    taslak İşârât'ın kendi metniyle ve mütehassısların gözüyle karşılaştırılır. Tutarsa asıl hedef: İşârât'ın
    bittiği yerden (Bakara 34) sonrası. Şartlar: "yapay zekâ taslağı" damgası, "tefsir" denmez; her iddia kaynağa
    bağlı (âyet, tefsir sunucusundaki müfessirler, Risale); dil ve belâgat iddiaları ayrı işaretli; taslak kapalı
    kalır, yayımlanmaz. Bağ altyapısı gerekmez (dosya ve mütehassıs notu yeter). Karar kullanıcıda.

- D1.1 **Usul özeti** (taslak hazır, 2026-11-10: `docs/d1/usul-ozeti.md`). İşârât'ın bir âyeti ele alırken ne
  yaptığının ve hangi sırayla yaptığının dökümü; tefsir değildir. Her madde İşârât'ın kendi cümlesine dayanır,
  adresi ve kimliğiyle; derleyenin çıkarımı "[Çıkarım]" diye işaretlidir. İçeriği: eserin kendini tanımlaması
  (maksat nazımdaki i'câz, sınır lafzın delâleti ve işârâtı, niyet bir heyetin tefsirine örnek ve me'haz), ilkeler
  (dört maksat, havuz ilkesi, saat milleri, birden çok mânânın şartı), bir âyette izlenen sıra (âyet, gerekirse
  mukaddime, mâkabliyle irtibat, cümleler arası intizam, hey'etler ve kelimeler), üçüncü vecihte bakılanlar,
  anlatım biçimi, kaynaklarla ilişkisi, mütehassısa sorular. Üç işi var: usulü önce kullanıcı ve mütehassıs onaylar;
  mütehassısın taslağı ölçeceği ölçü olur; modele neye bakacağını söyler. Alıntılar `python3
  scripts/d1-usul-denetim.py` ile veritabanıyla denetlenir (48 alıntı, hepsi birebir). Türkçe tercümeden
  derlendi; Arapça asılla karşılaştırma ve "usul hangi dilden öğretilir" sorusu mütehassısa ve kullanıcıya açık.
  Okur sürümü (2026-11-10, kullanıcının isteği: paylaşılacak, programcı ayrıntısı olmadan): `python3
  scripts/d1-okur.py` → `site/taslak/isarat-usulu.html` ve `.pdf` (kimlik yerine eser, bölüm ve ilk kelimeler;
  "Derleyenin notu"; yalnız bağlantıyla: menüde ve site haritasında yok, `noindex`; açık olması sorun değil).
  Adres: https://risalemcp.com/taslak/isarat-usulu.html
- D1.2 Kullanıcı okudu ve bildiği uygun kişilere gönderdi (2026-11-10). **Kararlar (kullanıcı, 2026-11-10):**
  - Özetin mütehassısa sorduğu ilk üç soruyu (üç vecih her birimde var mı, mukaddimeler, terimlerin Arapça asıldaki
    dağılımı) model metnin tamamını okuyarak cevaplar: **birim çizelgesi** (D1.2a). Sınırlar: "taslakta ne zaman
    mukaddime yazılır" kuralını model bulgudan önerir, kullanıcı karara bağlar; Arapça belâgat inceliklerinde model
    yanılabilir, her hücre adresli kalır.
  - **Dört maksat kuralı:** asıl maksat her zaman söylenir; öbürleri yalnız âyetin bir kelimesine ya da hey'etine
    dayandırılabiliyorsa, derecesiyle (sarih, işaret, remiz) söylenir; dördü her âyette zorla gösterilmez.
    Dayanak: Fâtiha girişi ("sarâhaten veya işâreten veya remzen") ve Bakara girişinin Arapça aslı (çoğu sûrede biri
    asıl, kalanı tebeî).
  - **Dil:** tefsir Arapça yazılmalıdır (kullanıcının görüşü; müellifin sözü değil, onun üç tespitinden çıkardığı
    sonuç: tercüme cezâleti koruyamamış, Arapça tefsir ayrıca neşredilecek, Arapçasındaki tevâfuklar korunmalı).
    Usul Arapça asıldan öğretilir, Türkçe tercüme destek olur. Taslak **Arapça asıl ve onun Türkçe tercümesidir**
    (iki ayrı taslak değil): tercüme Arapçadan paragraf paragraf, damgalı; kullanıcı Türkçesini okur, Arapça bilen
    aynı paragrafın aslını denetler; provada Arapça taslak İşârât'ın gizlenen Arapça kısmıyla yan yana okunur.
  - **Mütehassıs** bu iş için: Arapça ve belâgat bilen, İşârât'ı okumuş biri (Arapça taslağı kullanıcı denetleyemez).
- D1.2a **Tam okuma ve birim çizelgesi** (bitti, 2026-11-10): Arapça asıl baştan sona okundu (3.264 cümle;
  15 Fâtiha kelime bahsi, 23 Bakara âyet bahsi). Çizelge `docs/d1/birim-cizelgesi.md` (239 adres, `python3
  scripts/d1-usul-denetim.py docs/d1/birim-cizelgesi.md` ile denetlenir), okuma notları `docs/d1/okuma-notlari.md`.
  Bulgular: (1) eser üç vechi dokuz yerde adıyla sayar; Bakara 9'dan sonra sıra sabit (V1 → V2 → V3, 15/15 birim),
  1–8'de düzen henüz oturmamış, Fâtiha'da birim kelime. (2) Mukaddime sabit basamak değil; dört durumda gelir:
  âyetin meâli dört maksattan ya da iman rükünlerinden biri, âyetin altında büyük kelâm ihtilafı, bir üslûp türünün
  ilk kez toplu gelmesi, tahkik isteyen lafız; çoğu "başka kitapta tafsil ettik, burada hülâsa" diye gelir, her
  delil âyetin bir lafzına bağlanır. (3) Üçüncü vecihte yapılan işler: bakılacak yerlerin sayılması, tercih sorusu
  ("neden şu lafız, şu değil"), beklenenle muvazene, mukadder cümleler, sâmiin zihni, karşılıklı eşleme, genel ve
  hususî nükte, toplayış. (4) Okumayla çıkanlar: nazarî temel Bakara 17–20'deki on iki mesele; dayanak Cürcânî
  ("ونحن على مذهبه"); adıyla anılan kaynaklar (Cürcânî, Sekkâkî ve Miftâh, Zemahşerî ve Keşşâf, Râzî, Câhız,
  Teftâzânî, Sîbeveyh…; bir yerde Abduh'tan nakil); bir nüktenin kabul ölçüleri (üçüncü şart Arapçada
  "makàsıd-ı şeriat usulü"); Arapça asıl 31. âyetin ortasında biter. **Mukaddime kuralı (kullanıcı onayladı,
  2026-11-10):** taslakta mukaddime yalnız dört durumdan biri varsa yazılır, kısa tutulur, her iddiası âyetin bir
  lafzına bağlanır, mesele İşârât'ta ya da Risale-i Nur'da işlenmişse oraya atıfla hülâsa edilir.
  E2 için not: Miftâh, Delâilü'l-İ'câz, Esrârü'l-Belâga ve Keşşâf eserin adıyla dayandığı kaynaklar.
- D1.2b **Özetin ikinci sürümü** (bitti, 2026-11-10): `docs/d1/usul-ozeti.md` Arapça asla dayanır. 55 Arapça
  alıntı; 40'ının yanında Abdülmecid Nursî tercümesindeki karşılığı, 15'inde "Yapay zekâ tercümesi" damgalı model
  tercümesi (11'i Bakara 17–20'nin tercümede bulunmayan nazarî girişinden). Yeni bölümler: usulün nazarî temeli (2:
  i'câzın esası nazmın belâgati, nazm-ı meânî, mânâ tabakaları ve delâlet dereceleri, her kayıt mukadder suale
  cevap, hayalde hakikat çekirdeği, Cürcânî'nin mezhebi), âyet âyet sıra çizelgesi (4), mukaddimelerin dört durumu
  ve gerekçe cümleleri (5), taslak için kurallar (8: ad ve damga, dil, me'haz, sıra, dört maksat, mukaddime, kabul
  ölçüsü), açık sorular (9). 112 alıntı ve 148 kimlik veritabanıyla denetlendi, 0 sorun. Okur sayfası ve PDF aynı
  adreste yenilendi (`scripts/d1-okur.py`: Arapça sağdan sola, altında tercümedeki karşılığı; 23 sayfa); yayına
  gitmesi için `scripts/deploy.sh --code` gerekir. Model tercümeleri ve Arapça–Türkçe eşlemeleri ehli görmedi.
- D1.2c Özetin açık sorularına kullanıcının görüşleri (2026-11-10/11; özette ve okur sayfasında soru olarak kalır,
  mütehassısın görüşü de alınacak): **düzen** Bakara 9'dan sonraki sabit sıra (V1 → V2 → V3), öbür türlü usul sabit
  olmaz; **Türkçe tercümenin dili** Abdülmecid Nursî tercümesine yakın (Arapça asla muvafık tarz); **üslûp** provada
  îcâzlı. Prova bunlarla yapılır. Açık: Arapça okumanın ehlince denetimi (1).
- D1.3 Prova düzeni: sınanan âyetin İşârât metnini (Türkçe ve Arapça) dışarıda bırakan deneme profili, taslak
  şablonu ve damgası, farklı türden 4–5 âyet (hurûf-u mukattaa, hüküm, temsil, öncesiyle bağı ince olan…).
  **Kararlar (kullanıcı, 2026-11-11):** âyet âyet gidilir: bir birim yazdırılır, kullanıcı (gerekirse başkaları)
  inceler, hata varsa aynı birim yeniden, uygunsa sonrakine; her birim iki kez yazdırılır. Öneriler (onay bekliyor):
  model Fable 5.2, yüksek düşünme, prova boyunca ve asıl işte aynı; gizleme birim başına prova profiliyle (yalnız
  sınanan birim çıkar, İşârât'ın kalanı görünür; asıl işte profil gerekmez); istem sürümlü tek dosya, düzeltmeler
  yalnız genel usule, âyete özgü ipucu girmez.
  **Kurulum (2026-11-11):** `scripts/d1-prova.py` (`hazirla`, `yazdir`, `karsilastir`), istem `docs/d1/prova-istemi.md`
  (v1). Gizleme kurulumda: yayındaki `genel` ve `tefsir` veritabanlarının kopyasından sınanan birimin Türkçe ve Arapça
  düğümleri ve onlara bağlı her satır silinir (cümle, paragraf, Arapça, bağlar, âyet ilişkileri, `risale_refs`, notlar,
  FTS), Osmanlıca İşârât bütünüyle çıkar (birimleri paralel değil); vektörler değişmez (dizin bölümleri veritabanından
  kurar). Eklerden (usul özeti, birim çizelgesi) sınanan birimden alınan her şey çıkar; 11–12'de V2'nin temsil örneği
  eserde yalnız orada geçtiği için onu anlatan cümle de çıktı. Sızıntı testi: gizlenen cümlelerin Kur'ân dışı 6'lı
  dizileri; risale ve istemde 3 ve üstü ortak dizi sızıntıdır (1–2'si kalıp ibare: "mâkabliyle vech‑i irtibatı").
  İstem ≈456 bin karakter: görev, usul, çalışma sırası, şablon, ekler ve İşârât'ın Arapça aslının tamamı (birim hariç).
  Taslağı yazan oturum: Fable 5.2, yüksek, proje dışında, yerleşik araçlar ve web kapalı, üç prova sunucusu.
  Not: Arapça baskıda birimin âyet satırı bir önceki düğümün sonunda kalır (9–10 c100–c101); yalnız âyet metnidir.
  **İnce istem (2026-11-12):** tam istemle taslak 1 ≈11,85 $ (liste fiyatı) tuttu, 5 saatlik limitin tamamını
  harcadı; maliyetin ≈3/4'ü istemin önbelleğe yazılması ve 32 turda yeniden okunmasıdır, istemin %88'i Ek 3. Taslak 1
  İşârât'tan 29 yer andı, 11 birimden (Fâtiha, Bakara 2 mukaddimesi, 6, 26–27, 30 mukaddimesi gibi uzak yerler dahil):
  tam metnin asıl katkısı bu olabilir. Kullanıcının kararı: tam istem kalır, ince biçim eklenir, taslak 2 onunla
  yazılır ve taslak 1'le karşılaştırılır (İşârât'a dayanan iddia, uzak birim sayısı, kendi tespiti oranı, uydurma);
  sonuca göre Max planı düşünülecek. `hazirla|yazdir 11-12 --istem ince`: Ek 3 yalnız Bakara 8, 9–10, 13, 14–15, 16 ve
  17–20'nin iki faslı; İşârât'ın kalanı `risale` eklentisinden (`read_section`, `search`, `semantic_search`), istem
  bunu söyler. `istem-ince.md` 171 bin karakter (tam 759 bin; tam biçim dünkü istemi harfi harfine aynı üretir).
  Veritabanları ortak, yeniden kurulmadı. Sızıntı testi temiz (`sizinti-ince.md`: istemde 1 kalıp ibare).
  **Taslak 2 (ince istem, 2026-11-12):** 690 sn, 37 tur, ≈7,55 $ (taslak 1: 11,85 $; araç sonuçları birikip bağlam
  ≈270 bine çıktı, tasarruf üçte ikide kaldı). İşârât'tan 21 yer, 10 birim; taslak 1'in uzak birimlerinin hepsini
  (2 mukaddimesi, 6, 26–27, 30 mukaddimesi, 17–20 mesele 5 ve 10) `search`, `semantic_search`, `get_passage` ile
  buldu, yalnız Fâtiha yok. İşaretler: kaynaklı 39, kendi tespiti 35 (taslak 1: 23 ve 42). Gizlenen metinle ortak
  6'lı dizi 4, hepsi geçiş kalıbı ("اعلم ان وجه نظم هذه الاية", "واما جملة …"). İlk bakışta tam metnin katkısı
  görülmedi; içerik değerlendirmesi kullanıcıda. Kullanıcı Max planına geçti.
  **Taslak 3 (ince istem, 2026-11-12):** 696 sn, ≈7,65 $. İşârât'tan 36 yer, 13 birim (Fâtiha ve Bakara 5 dahil);
  kaynaklı işaret 38, kendi tespiti 27; ortak 6'lı dizi 4, yine geçiş kalıpları. İki ince taslak da uzak birimlere
  araçla ulaştı; sayılarda tam istemin üstünlüğü yok. Okuma sayfasında üç taslak; değerlendirme kullanıcıda.
- D1.4 Değerlendirme ölçütü: usul özetinin maddeleri (münasebet, cümleler arası intizam, hey'et ve kelime
  nükteleri), i'râb ve belâgat doğruluğu, uydurma; mütehassıs taslağı İşârât'ın kendi metniyle yan yana okur; ezber
  otomatik ölçülür. Okuma sayfasında ölçüt çizelgesi olur (D4).
- D1.7 D2 oldu; D1.8 D5 oldu (2026-11-12).

**D4. Prova okuma ve not platformu** (kullanıcı bütün önerileri onayladı, 2026-11-12). D1, D2, D3 ve D5'e hizmet eder.
- Seçim: birim → taslak → dil; iki kip: taslak ile İşârât'ın gizlenen metni, taslak ile taslak (D2'de önce ve sonra).
- Notlar paragrafa ya da vecihe bağlı; türü (doğru, yanlış, eksik, fazla, uydurma, i'râb/belâgat, usul), önemi,
  okuyucunun adı; "ehline sor" işareti (Arapçayı kullanıcı denetleyemez; mütehassısa ayrı liste).
- Taslaktaki kaynak numarasının üzerinde dayandığı cümlenin kendisi; gizlenen metinle ortak kelime dizileri işaretli.
- Ölçüt çizelgesi (D1.4) her taslak için 0–2; taslaklar ve provalar sayıyla karşılaştırılır.
- Notlar tarayıcıda, dışa aktarma ile dosya; okuyucu dosyayı gönderir, betik birleştirip rapora işler. Taslaklar
  kapalı kalır: açık adreste durmaz.
- Belgeler `docs/d1/` altında (README durum ve dizin, prova başına rapor). Taslaklar, dökümler ve notlar
  yeniden üretilemez ve kapalıdır: ayrı yerel git deposunda, uzak kopyası özel depoda (denetim kayıtları gibi).
- **Kuruldu (2026-11-12):** `uv run python scripts/d1-prova.py okuma` → `data/d1/okuma.html` (tek dosya, bütün
  birimler; şablon `scripts/d1-okuma-sablon.html`); kaynak metinleri taslağın dökümündeki `cite` çağrılarından
  (üç taslağın 164 kaynağının hepsi); `notlar <dosya>` → `data/d1/notlar/` ve `provalar/<birim>/notlar.md`. Belgeler `docs/d1/`
  (README), kapalı kayıtlar `data/d1/` (kendi git deposu, README, `provalar/11-12/rapor.md` iskeleti). Tarayıcıda
  denendi: not, kaynak, iki kip, iki dil, çizelge, dışa aktarma ve rapor. Uzak özel depo kullanıcıda.

**E9 ve E10. Siyer ve fıkıh kütüphanesi** (2026-12-02; kullanıcının kararıyla birlikte, S13.19.3'ün önüne alındı;
kullanıcı oturumu açık bıraktı, E5 gibi: deneme temiz ve fark beklenense yayın sorulmadan).
- **Kararlar (kullanıcı, 2026-12-02):** ölçüt ve liste `docs/e9-e10-secim.md` (önerilen dört siyer eseri, geniş fıkıh
  listesi, Tirmizî'nin eş-Şemâil'i hadis kütüphanesine). Kullanıcı müelliflerin Ehl-i Sünnet çizgisinde olup
  olmadığını sordu: hepsi öyle (Hanbelî akîdesindeki fark, İbn Rüşd'ün felsefî eserlerinin tartışmalı olması ve
  Bidâye'nin bir fıkıh kitabı olduğu söylendi; Şiî sürümler seçilmedi). Kullanıcı "klasik sunucusu şişer, ilimlere
  bölelim mi" diye sordu: **tek sunucu, içinde ilim grupları** (bellek ≈260 → ≈850 MB beklendi; tefsir 1,8 GB;
  bölmenin bedeli yeni dizin başvuruları ve okuyucunun kuracağı eklenti sayısı). Ayrı fıkıh eklentisi E10.5.
- **Nüshalar:** fıkıh eserlerinin JK sürümlerinde başlık satırı yok: metin başlıklı Shamela sürümlerinden. Shamela'nın
  `matn` işareti sayfa üstündeki metni ayırıyor: Reddü'l-Muhtâr'da Haskefî'nin ed-Dürrü'l-Muhtâr'ı, Desûkî'de
  Derdîr'in eş-Şerhu'l-Kebîr'i, Merâki'l-Felâh'ta Nûru'l-Îzâh, Fethu'l-Muîn'de Kurretü'l-Ayn: her bölümde "المتن"
  (katman, `by`) ve şerh/hâşiye alt bölümü. İbn Sa'd'da Hâncî baskısı (dört seviyeli başlık; cilt sonu kapanışları
  "PARATEXT" diye işaretli, yalnız sonuncusu bitiş). er-Risâle'nin mukaddimesi Shamela'da yok, JK'dan. er-Risâle ve
  Merâki'de noktalama seyrek: cümle uzun (ortalama 119 ve 86 kelime), Makāsıd'daki gibi notta.
- **Ayrıştırma** `books/klasik_fikih.py`; 14 eser, 256 bin yeni cümle (klasik: 26 eser, 329 bin cümle, veritabanı
  709 MB); kimlik değişikliği yok. Vektörler 20,4 M token. Şemâil 406 rivayet, 57 bâb (`hadis_openiti`, Celîmî
  baskısı Shamela0013037).
- **Talimat (K5):** klasik sunucusunda kural 7 (kitabın dediği mezhebiyle, hüküm ve tercih yok, kişiye özel soruda
  müftüye; kişinin durumuna kural uygulayıp sonuç çıkarmak yok) ve 8 (siyer rivayeti kitabın rivayeti); sohbetin
  klasik kütüphane tarifi ve genel sayfanın fıkıh cümlesi ("There is no fiqh library" kalktı).
- **Ölçü** (Haiku 5.5, `tests/golden/siyer_fikih_sorular.json`, 13 soru, 0,14 $): siyerde klasik önce, fıkıhta yalnız
  fıkıh kitapları, mezhepleriyle; F6 (boş ol) ve F7 (kredi kartı) iyi. **F5'te tuzağa düştü**: somut miras paylarını
  hesapladı, annenin payını da yanlış verdi (eşe 1/8 yerine 1/6): "kişinin durumuna kural uygulama" cümlesi eklendi,
  yeniden sorulunca hesaplamadı. Genel set (26 soru): beklenen yerlerin okunması aynı (76/132; önce 77), iki soruda
  `SystemError` (paylaşılan SQLite bağlantısı, paralel ölçümde) → `library.LockedConnection` (MCP SDK eşzamanlı
  araçları iş parçacıklarında çalıştırıyor: canlı sunucularda da olabilirdi); yeniden sorulunca hatasız.
- **Yayın:** klasik sunucusu (beklenen fark: talimat, araç açıklamaları, `list_works` grupları, aramaya yeni eserler),
  ana makine `--hadis` (genel Risale'de fark yok; hadiste talimat, `list_books`, Şemâil). Site: klasik sayfası
  gruplarla, hadis sayfasına Şemâil, sayılar. Yenilikler taslağı `docs/yenilikler/2026-12-02-siyer-ve-fikih.md`.
- **Örnek sorular (E9.4, E10.5; kullanıcının isteği, aynı gün):** S22'nin usulüyle 32 aday (16 siyer, 16 fıkıh,
  kişiye özel hüküm istemeyen dille) abonelikle soruldu (`data/interim/ornek-sorular/adaylar-e9.json`, `sor.py`
  `ADAYLAR` ile, `d1-arka` işi `ornek-e9`). İkisinde (teyemmüm, haccın farzları) Haiku araç çağırmadan cevap verdi:
  kaynağa yönelten dille yeniden soruldu. İki değerlendirici (siyer, fıkıh) 1–5 puanladı (`puan-e9-*.json`); S22'den
  sıkı: siyerde 16'dan 4, fıkıhta 16'dan 5 aday 4 ve üstü aldı. Siyer grubu 7 soruya çıktı (fetih, Habeşistan,
  Hz. Hatice, Akabe), Fıkıh grubu 5 soruyla açıldı (abdesti bozanlar, nikâhın şartları, haccın farzları, kurban,
  ihtilafın sebepleri). Hiçbir cevap kendi hükmünü vermedi, mezhep tercih etmedi. Tekrarlayan kusurlar: etiketsiz
  tercüme, tercümesiz Arapça, siyer sorusunda yalnız hadis, "nasıl anlatılır" sorusunda anlatıcıya tavsiye; ve
  **üç fıkıh cevabında metin katmanı hâşiye sahibine mal edildi**: araçlar katmanı söylüyordu ama yanında eserin
  yazarı (`author`) duruyordu. Düzeltme: metin katmanındaki cümlede `author` sözün sahibi, eserin yazarı
  `work_author` (Mevâkıf'ta Îcî de; muhakkik girişi T6 gibi kalır).
- **Açık kalan:** dizin metinleri (klasik eklentinin tarifi) başvurular sonuçlanınca.

**E7. Hadis tarafını derinleştirmek** (2026-12-02; kullanıcı "başka karar kalmadıysa başla, bitirinceye kadar durma,
deploylama" dedi; dal `worktree-e7`, yayında değil).
- **E7.1 senet ayırma** (`hadis_senet.py`, rapor `data/interim/hadis/e7-senet.md`): 169.540 rivayet: `kaynak` 35.685
  (yedi kitabın isnad/matn ayrımı; Tirmizî ve öbürlerinde "قال أبو عيسى…" ve "هذا حديث…" kesilir), `isaret` 120.791
  (baskının «…»'ı, hüküm aralıkları atılır; Kenz'de sondaki tırnak tahric, Feyz'de ayraç, Keşf'te ilk ayraç, Mecma'da
  "وعن X قال … رواه"), `kural` 4.031 (yalnız Peygambere geçiş), `yok` 9.033 (%5,3; Şifâ 4.036). Mu'cem, Müstedrek ve
  Delâil'de kuralla ayrılan metne kuyruk ("لم يروه عن", "تفرد به") sızıyordu: kesilir.
- **E7.2 künyeler** (`rivayet_kunye.py`, rapor `e7-kunye.md`, okuma örneklemi `e7-kunye-orneklem.md`): 21.469 künye,
  62.064 üyelik, 58.793 rivayet, kitaplar arası %89; puan dilimleri 0,6–0,7: 9.211, 0,7–0,8: 6.599, 0,8–0,9: 4.484,
  0,9–1,0: 19.533. Kurulurken görülen hatalar ve kurallar: kalıp sözlerin (tehlîl, tevhid, telbiye) 234 rivayetlik
  künyesi → kısa ortak lafızda üyenin kendi dizilerinin ≥0,3'ü de çekirdek olmalı (`SELF`, `LONG_SHARED`); Kur'ân'da
  geçen, zincir kelimesi ya da "بن" taşıyan, 4+ kalıp kelimeli ve 400'den çok rivayette geçen diziler eşleşmeye
  girmez. Oturumda modelin baktığı örneklerde isabet yüksek (≈37/39 ve 20/20; kullanıcının okuması bekliyor); **kalan hata türü: sonu ortak farklı hadisler** ("من صام / قام
  رمضان … غفر له ما تقدم من ذنبه", Kadir gecesi; ≈0,67 puanlı üyeler): eşiğin işi. En büyük iki künye (73: teşehhüd,
  "من كذب علي") doğru; tehlîl künyesi (51) karışık olabilir. Kelime hizalamasıyla kapsama denendi (Buhârî 1'in
  "بالنيات" ile kısa çekirdeğe 0,12 dizi / 0,46 kelime): eşik kararından sonra yeniden bakılabilir, şimdi değişmedi.
- **E7.3:** "بمثله / نحوه / بمعناه" ve yalnız "بهذا الإسناد" diyen rivayet bâbda önündekinin künyelerine (`method:
  kitap`, 768); "بهذا الإسناد" ardından kendi metni geliyorsa gönderme değil (Müslim 1503-4). Tirmizî'nin "وفي الباب"
  sözü 1.226 rivayette, ayrı (`lib_fil_bab`, `get_hadith` `in_the_chapter`).
- **E7.4:** kimlik kaydı `books/kunye_kayit.json.gz` (ilk kayıt; yeniden kurulumda kimlikler aynı kaldı); hadis
  sunucusunda `get_hadith` `parallels` (en çok 10 öbür rivayet), yeni `get_parallels` (plandaki `get_kunye` adı
  yerine: model için anlamı açık), `cite` `kunye/N` (alıntı künyenin rivayetlerinden birinde aranır); talimata bir
  satır. Genel veritabanında isteğe bağlı `hadith_kunye` (Kütüb-i Sitte'de Hadith API numarasıyla eşlenir; 700
  rivayetin 357'si künyede), `find_hadith` ve `get_hadith` `parallels`. Şema sürümü artmadı (öbür oturumların
  veritabanları bozulmasın). Araç çıktısı kaydı: hadiste yalnız beklenen farklar (talimat, yeni araç, get_hadith,
  cite), genelde 3 çağrı (find_hadith, get_hadith). **Yapılmadı:** senedin son halkası (sahâbî) künyede bilgi olarak:
  kalıpla çıkarma denendi, rivayetlerin ≈%50'sinde ad çıktı, "أبيه", "جده", tam zincir ve yanlış adlar karıştı;
  ölçüt (hata en az) yüzünden konmadı. Üyenin ortak lafzı kelime aralığı yerine metindeki yeriyle (`excerpt`).
- **E7.6:** hadis sunucusunun iç aracı `read_on` (aynı bâbın önceki ve sonraki rivayeti, kendi künye başlığıyla;
  bâb sınırında durur); sohbet önce onu dener, sunucu tanımıyorsa eski yoldan devamsız; panelde düğmeler hadiste de.
- **E7.5 kör okuma** (`hadis_turkce_okuma.py`; iş `d1-arka` `e7-turkce`, ≈3,2 $): 38 Türkçe söz (benzerlik > 0,5; hadis
  olmadığı görülen 4 cümle bu listede zaten yoktu) × en yakın 3 rivayet = 114 çift ve 8 kontrol (başka sözün
  rivayeti), okuyucular Fable 5.2 ve Opus 5.5, birbirini görmeden. İkisi de same/part dedi: **17 söz, 35 çift**; iki
  okuyucunun aynı ilişkiyi dediği çift 96/114; kontrolde "aynı" diyen yok (0/8, tek okuyucu da 0). Notlar farkları
  söylüyor ("âhirzaman kaydı rivayette yok", "متعمدا lafzı yok", "hûri yerine iki zevce"): kullanıcı okur. Sonuç
  yalnız yerelde, bulunan rivayetin künyeleriyle (`data/library/hadis/turkce-okuma.json`, rapor
  `data/interim/hadis/turkce-okuma/sonuc.md`); veritabanına ve araçlara girmedi (hadisçi görmeden çıkmaz).
- **E7.2'nin eşiği: iki tur kör okuma** (2026-12-02; `rivayet_kunye_okuma.py`, raporlar
  `data/interim/hadis/kunye-okuma/sonuc.md`, `kunye-okuma-2/sonuc.md`). Künyenin çekirdeği ile bir üyesi yan yana, iki
  okuyucu (Fable 5.2, Opus 5.5) birbirini görmeden "aynı hadis mi?"; ikisi de "başka" dediyse oturum Arapçasından okudu.
  Tur 1: 150 üye (puan dilimi başına 25) ve 12 kontrol; Tur 2: 0,60–0,70 ve 0,70–0,80'den 100'er üye ve 8 kontrol
  (≈2,5 $). Birlikte 350 üye: 0,60–0,70'te 150'de 3 hata (%2,0; bu dilimde 9.211 bağ), 0,70–0,80'de 150'de 2 (%1,3;
  6.599), 0,80–1,00'da 50'de 0. Tur 1'in 0,60–0,70 yığılması (50'de 3) tesadüftü: Tur 2'de oradan 100'ün hepsi doğru.
  Okuyucuların "başka" dediği 2 üye okununca aynı hadis çıktı (Kehf hadisinin "ما بين الجمعتين / ما بين السماء والأرض"
  lafız farkı, bir "part" ilişkisi). Kontrol (çekirdeğin bâbından künye dışı 20 rivayet): 18'ine "başka", 2'sine "aynı"
  ve gerçekten aynı (Ebû Rimse'nin "لا يجني عليك ولا تجني عليه"si, muslim/2514 ile 2514-2 Gıfâr ve Eslem duası):
  künyenin kaçırdığı kapsam. Eşik 0,7 olsaydı 40.595 bağın 9.211'i (%23) düşer, 6.206 künye etkilenir (4.057'si
  dağılır), ≈180 yanlış bağ gider, üstünde ≈90 kalırdı. **Kullanıcının kararı: eşik 0,6 kalır.** Gerçek hatalar (5),
  kullanıcının isteğiyle not edildi:
  1. Bayram ile öğle namazında okunan sûreler: ihsan/2821 ↔ ihsan/1824 (0,62), olay başka.
  2–3. İki ayrı teşehhüd: Hz. Ömer'in "الزاكيات"lı rivayeti ile İbn Mes'ûd'unki aynı künyede (kunye/469, 54 rivayet;
     iki üye, 0,67): künye kalıp zikir yüzünden karışık.
  4. "فيمن شهد بدرا مع رسول الله" kalıbı: mustedrek/5489 ↔ 5076 (0,75), biri neseb, öbürü Bedirlilerin sayısı.
  5. Hz. Âişe'nin önünde yatarken kılınan namaz: ihsan/2343 ↔ musned/24169 (0,78), birinde vitir için uyandırma,
     öbüründe secde için ayağa dokunma.
  Hata türü kalıp zikir ve kalıp ifade (aynı bağlamda farklı söz): eşikle değil kendi kuralıyla ele alınabilir, ayrı
  iş, karar yok. Dal master'a alındı (35a2fae; worktree'de master alınıp `hadis_library.cite_reports` çakışması
  çözüldü: künye kimliği de B2'nin numaralamasından geçer); bütün testler geçti (960, 5 atlandı). Yayında değil.

**E7'nin planı** (PLANLAR'daki tarifi, iş biterken 2026-12-03'te buraya taşındı; ertelenenler PLANLAR › B19):
- E7 **Hadis tarafını derinleştirmek** (kullanıcının kararı, 2026-11-22; kullanımda hadis eklentisi Risale'yi geçti,
  2026-11-20–22): (a) rivayet künyeleri, (c) yalnız Türkçe aktarılan hadisler (HA7), (d) Kaynaklar panelinde
  rivayetin "devamı": aynı bâbın önceki ve sonraki rivayeti (S13.19.3'ten, kullanıcının kararı 2026-12-02). (b) yeni
  kitaplar "Sonra"da. Ön çalışma: `docs/e7-on-calisma.md` (2026-11-25), betikler `scripts/e7/`. **Kararlar verildi
  (kullanıcı, 2026-12-02).** **Ölçüt: hatayı en aza çekmek** (kullanıcının sözü): şüphede bağ kurulmaz, kapsam ondan
  sonra gelir. **Durum (2026-12-02):** E7.1–E7.6 yapıldı, master'a alındı (35a2fae), yayında değil;
  ayrıntı `KAYIT.md` › E7. **Eşik 0,6 kaldı** (kullanıcının kararı, 2026-12-02; iki tur kör okuma, 350 üyede 5 gerçek
  hata, `KAYIT.md` › E7). Kalan hata türü (kalıp zikir ve kalıp ifade yüzünden birleşen farklı hadisler) eşikle değil
  kendi kuralıyla ele alınabilir: adaylar ölçüldü (`data/interim/hadis/e7-kalip.md`, ölçü seti
  `tests/golden/kunye_okuma.json`; çatalın önerisi a+g, main'in yalnız g). **Ertelendi** (kullanıcının kararı,
  2026-12-02): kalıp kuralı ve dua listesinin okunması bulgularıyla "hadis tarafının sorunlarını gidermek" işine
  kalır. E7.5 (yerel profilde araçta), C5, C6 master'da (7ba4e95). **Yayında** (2026-12-02 22.51; `KAYIT.md` › E7).
  - E7.1 **Senet ayırma** (1a; künyelerden önce, bütün kitaplarda). Metni senetten ayrı yedi kitap (Kütüb-i Sitte,
    Muvatta) dışındakilerde rivayetin metni bulunur, dayanağı her rivayette `split` alanında (kimliğe girmez):
    `kaynak` (baskı ayırmış: yedi kitap), `isaret` (baskının «…»'ı: Müsned, Dârimî, İbn Hibbân, Mu'cem, Müstedrek,
    Şemâil'de %82–99; Mecma'nın "رواه …" ve Kenz'in tahric kuyruğu kesilir; Feyz ve Keşfü'l-Hafâ'da (…) içindeki
    hadis; Şifâ'nın «3» dipnot numaraları önce atılır), `kural` (yalnız Peygambere geçişte durursa: "…عن النبي ﷺ
    قال", "قال رسول الله ﷺ"; yedi kitapta altın ayrımla ölçüldü, senetten 4+ kelime sızıntı %2,4; "son râviden
    sonra قال/أن" ve işaretsiz durumlar %35–51 sızdırdığı için kullanılmaz), `yok`. **`yok` olan rivayet tahminle
    ayrılmaz** (kullanıcının kararı, (ii) yolu): bütün metniyle durur, "senedi ayrılmadı" diye işaretlenir, künyeye
    yalnız katılır (aşağıda). Zincir kelimelerini (حدثنا, أخبرنا, "عن فلان") taşıyan 5'li diziler eşleşmede
    kullanılmaz. Çıktı: kitap başına rapor (dayanak payları, `yok` sayısı, örnekler; kural yedi kitapta yeniden
    ölçülür). Ölçüm betiği `scripts/e7/senet_deneme.py` (2026-12-02: yedi kitapta kural rivayetlerin %63'ünde Peygambere
    geçişte durur; öbür kitaplarda `yok` tahmini 170 binin ≈%2–3'ü, kesin sayı raporda).
  - E7.2 **Künyeler** (kullanıcının kararı: grup değil künye, ama zincirlemesiz). Künye yeni veri türüdür: lafzı
    ortak rivayetler, mekanik; araçlar "aynı hadis" demez ("shares wording"), hüküm yok. Eşleşme rivayetin bütününe
    değil **lafız aralığına** göredir: iki rivayet üçüncü bir rivayetin ancak aynı aralığını paylaşıyorsa
    birleşir (Buhârî 110 gibi birkaç hadis taşıyan rivayet birden çok künyede durur); üye künyenin ortak lafzıyla
    doğrudan eşleşmeli, dolaylı benzerlik yetmez; çok büyüyen künye (60+ rivayet) raporda elle bakılır. Eşik:
    kapsama (kısa olanın dizilerinin ötekinde geçen payı) 0,6 ve en az 3 ortak dizi; kesin eşik 0,6 (kullanıcının
    kararı, 2026-12-02, kör okumayla). Künyeyi `split` `kaynak`, `isaret`, `kural` olan rivayetler kurar; `yok` olan
    yalnız var olan künyeye katılır (bütün metni künyenin ortak lafzını kapsıyorsa), künye açmaz, iki künyeyi
    bağlamaz. Kenz ve Mecma derleme oldukları için birçok künyeye girer (doğru, künyeler kalabalık görünür).
    Çıktı: rapor (künye boyutları, en büyük 20, 40'lık örneklem); kullanıcı okur, eşik ondan sonra.
  - E7.3 **Kitabın kendi bağları:** Müslim'in metinsiz "بمثله / نحوه" rivayetleri (≈1.000) önceki rivayete,
    Tirmizî'nin "وفي الباب عن …" listeleri (1.226) künyede Tirmizî'nin sözü olarak (rivayetlerle eşlemek sonra).
  - E7.4 **Kimlik ve araçlar** (kullanıcının kararı): kimlik özgün ve sıralı `kunye/N` (alanlar arası
    `hadis:kunye/N`); kimlik kaydı yeniden üretilemez, depoda `.json.gz` (`books/kimlik_eslemesi` gibi). Yeniden
    kurulumda yeni kümeler eskilerle ortak üyeleriyle eşlenir: bölünende büyük parça eski kimliği, küçük parça yeni
    kimlik ve "kunye/N'den ayrıldı" notu alır; birleşende biri yaşar, öbürü takma ad olur (araçlar sessizce çözer);
    kimlik silinmez, yeniden verilmez. Üye kaydı: rivayet kimliği, ortak lafzın kelime aralığı, puan, `split`.
    Görünen ad ortak lafzın ilk kelimeleri ("Künye 1: «إنما الأعمال بالنيات…» (14 rivayet, 6 kitap)"); `cite` ile
    atıf. Sahâbî (senedin son halkası) künyede bilgi olarak durur, sahâbîye göre ayrı künye kurulmaz, mütâbi ve
    şâhid terimleri konmaz. Görünür: hadis sunucusunda `get_hadith` (rivayetin künyeleri) ve yeni `get_kunye`
    (uygulamada adı `get_parallels`; sahâbî bilgisi kalıpla çıkarılamadı, hata yüzünden konmadı: `KAYIT.md` › E7);
    Risale'nin `find_hadith`'i künyeye bağ verir; sohbetin Hadis çalışması ve (d). Araç çıktısı kaydı (H0).
  - E7.5 **(c) Yalnız Türkçe aktarılan hadisler** (kullanıcının kararı): benzerliği 0,5'in üstündeki 38 söz, ilk üç
    adayıyla iki kör okuyucuya (model) verilir; ikisi aynı rivayet derse "okumayla bulundu" (Adım 9'un kuralı).
    Okumalar yalnız yerelde (hadisçi görmeden çıkmaz); iş `scripts/d1-arka.sh` ile. Örneklemde hadis olmadığı
    görülen 4 cümle okumaya girmez, kural Adım 4'te düzeltilir. Künyeler kurulunca eşleşen söz künyeye bağlanır.
  - E7.6 **(d) Rivayetin devamı** Kaynaklar panelinde (yukarıda).

**E7 ve B16 Tur 3 yayında** (2026-12-02, `yayin.sh`): klasik (İhyâ'nın yeni başlıkları ve vektörleri; klasik profilin
vektörleri `export-public --profile klasik` ile yeniden aktarıldı, ilk denemede 10.522 cümle vektörsüz görünmüştü),
tefsir-kod (C2, C4), hadis (risale ile: genel ve hadis veritabanı, kod, sohbet; künyeler, `get_parallels`, hadis
talimatına künyenin iki cümlesi, C5, C6). Beklenmeyen farklar kullanıcıya gösterildi, onayla gönderildi (klasikte
`find_ayah`'taki İhyâ kimliği; hadiste `tools` ve `instructions`). `yayin.sh`'de 15'ten uzun commit listesi SIGPIPE ile
betiği düşürüyordu, düzeltildi (de6c8db). Kişisel profil B16'nın klasik kimlik değişiklikleriyle kuruldu
(`--accept-id-changes`). Kalıp kuralı ertelendi (PLANLAR › E7).

**A7 kapandı** (kullanıcının kararı, 2026-12-28: "benim hesaplarıma model seçimini ekleyince bitsin"). En sık sebep belli: metin bulundu ve
okundu, model yanlış aktardı. Aynı 8 genel soruda DeepSeek 9–13 gerçek hata, Claude Sonnet 5.6 ve Gemini 4 Neon 0, Gemini Helium 1. Örnek küçük,
yakın modellerin sırası kesin değil. Okuyucuların modeli değişmedi. Bu karar ve sonraki aşama 10 Ocak'ta konuşulur (`PLANLAR.md` › Şimdi).
Ayrıntı aşağıdaki maddelerdedir.

**A7 Ölçme, ilk koşu** (2026-12-23). 26 genel soru ve kullanıcının kendi hesaplarından 18 gerçek soru, özlü cevap
(`or-flash+kisa`, `--kip otomatik`, B24'ün koduyla, kütüphaneler süreç içinde). Dökümler `data/interim/golden/20261223-2347…`,
soru seti ve kullanıcının eski cevapları `data/interim/a7/` (kişisel, git'e girmez), sayfa `scripts/a7-okuma.py`.
- 44 sorunun 44'ü cevaplandı, bağlantı kopmadı (yeniden deneme yolu bu koşuda hiç çalışmadı), toplam 0,13 $.
- Beklenen yerler (26 genel soru, 118 yer): cevapta 62 (%53), okundu ama kullanılmadı 2, çıktı ama okunmadı 14 (%12), hiç
  gelmedi 40 (%34). 11 Aralık'ın özlü koşularıyla aynı düzeyde (%49).
- Kullanıcı okumadan kütüphaneden ve metinden doğrulanan üç kusur: K12 "Buda adı yalnızca bir yerde geçiyor" diyor, ad iki eserde daha
  var (`isaratul-icaz` ve `nurun-ilk-kapisi`, ecnebi feylesoflar bölümü, müellifin sözü değil). K18'de bir Arapça alıntının
  tercümesi olumsuz cümleyi olumlu çeviriyor, ardından doğrusunu söylüyor. K03'te iki kaynak tek ayraçta yazılınca
  (`[[a, b]]`) okuyucuya "[[klasik:, klasik:]]" sızıyor (taranan 536 kayıtlı cevapta 1). Hiçbiri düzeltilmedi: A7 yalnız ölçer.
- Cevapların tamamı böyle denetlenmedi, yalnız göze çarpan iddialara bakıldı.
- **Hakemli denetimin denemesi** (2026-12-28, `scripts/a7-denetim.py`, çıktı `data/interim/a7/denetim/`): 8 genel soru (G1 G6 G9 G13 G15
  G19 G22 G23), 314 iddia. Hakemler Claude Opus 5.6 (abonelik) ve GPT-6.2 Sol (OpenRouter, `zdr`, 1,91 $), hazırlık 4, hakemlik 10 dk.
  - **Sınav** (eşik %90): iki hakem de 314 bozuk eşin 313'ünü yakaladı, kaçan ikisinde de aynı (G19-15, araç ile amacın yeri). Bozukları
    Claude yazdı, doğal hatalar daha ince olabilir. Koşudan önce gözle bulunan üç gerçek hatanın üçü de yakalandı. İki turda aynı hüküm:
    Claude 302/314, GPT 286/314.
  - **Asıl iddialar:** 210'unda dört hüküm de "destekliyor". İki hakemin birleştiği 68: 16 yanlış, 11 dayanaksız, 41 kısmen. 36'sında ayrıştılar ya
    da kararsızlar. "Kısmen" ve "yok" çoğunlukla modelin kendi yorumu ya da genel bilgi (benzetmenin dört öğesi), hata sayılmaz.
  - **16 "yanlış"ın metinden denetimi** (Claude'un hükmü, `hukum.md`): 12 gerçek hata, 3 fazla titizlik, 1 ehline sorulacak. En ağırı G23:
    "günah olan yolculuk olmamak" üç mezhebin ortak şartı diye verilmiş, atıf yapılan Merâki'l-Felâh tersini söylüyor
    ("ولو كان عاصيا بسفره"). Öbürleri: Mizzî'nin hükmü Zehebî'ye, Îcî'nin metni Cürcânî'ye, kütüphanenin notu Keşfü'l-Hafâ'nın kendisine
    nispet edilmiş, Varaka amcaoğlu yerine amca, 48 mil yerine "sekizinci mil", iki ad yanlış çevrilmiş.
- **Hata modelden mi, kısaltmadan mı** (2026-12-28, kullanıcının teşhisi: "tur mantığı, problemler model hatası gibi"; `a7-denetim.py
  karsilastir`, hükümler `data/interim/a7/denetim/karsilastirma/hukumler.json`). Aynı 8 soru, bozuk eş yok, GPT yalnız Claude'un itiraz
  ettiği iddialara baktı. 54 adayın hükmü metinden, seçenek adı gizlenerek verildi (Claude; ilk koşunun hataları önceden görülmüştü, orada
  gizlilik tam değil). Aynı cevapta aynı kökten hata bir kez sayıldı.

  | | Cevap | İddia | Gerçek hata | Hatalı cevap | 100 iddiada | Medyan süre | Cevap başına |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | DeepSeek özlü, 23 Aralık | 8 | 314 | 13 | 6 | 4,1 | 37 sn | 0,0033 $ |
  | DeepSeek özlü, 11 Aralık | 8 | 304 | 9 | 6 | 3,0 | 47 sn | 0,0031 $ |
  | DeepSeek ayrıntılı, 11 Aralık | 5 | 301 | 12 | 4 | 4,0 | 69 sn (8 cevap) | 0,0061 $ |
  | Gemini 4 Neon özlü, 28 Aralık | 8 | 221 | 0 | 0 | 0 | 46 sn | 0,136 $ |

  Sonuç: kısaltma değil model. Özlünün iki koşusunda hatalar çoğunlukla başka, ortak olanı Zehebî'ye verilen "hasen" sözü. Ayrıntılının üç cevabı
  (G19, G22, G23) denetlenmedi: Claude'un 5 saatlik penceresi doldu, sonucu değiştirmeyeceği için durduruldu. Gemini'de küçük kusurlar var
  (bir atıf yanlış parçayı gösteriyor, bir tırnak kapanmamış), 8 soru "hiç hata yapmaz" demek değildir. `or-neon` yalnız ölçümdedir.
- **Düzeltme:** 11 Aralık'ın `or-flash+kisa` adlı koşuları farklı ayarlardı (ön arama, kapalı düşünme). Bugünkü ayarla iki koşu var, beklenen
  yerlerin %49 ve %53'ü cevapta.
- **Kredi:** ölçüm canlı sohbetle aynı OpenRouter anahtarını kullanır. Paralel çağrılar `max_tokens` kadar krediyi ayırdığı için kısa süre 402
  verdi. O aralıkta canlıda soru yoktu. Ücretli ölçüm artık sırayla, küçük sınırla ve 2 $ tabanıyla.
- **Orta fiyatlı iki model** (2026-12-28, kullanıcının onayıyla; `data/interim/a7/sina.sh`, `or-terra`, `or-hydrogen` yalnız ölçümde). Aynı 8 soru,
  aynı ayar (özlü, düşük çaba), aynı iki hakem.

  | | İddia | Gerçek hata | 100 iddiada | Medyan süre | Cevap başına | Ortalama kelime |
  |---|---:|---:|---:|---:|---:|---:|
  | GPT-6.1 Terra | 91 | 1 | 1,1 | 13 sn | 0,023 $ | 98 |
  | Gemini 4 Hydrogen | 178 | 2 | 1,1 | 16 sn | 0,056 $ | 253 |

  Hatalar: Hydrogen Kurtubî'nin aktardığı "ilim" görüşünü onun öne çıkardığı görüş saydı (G1), "zillet ve hakirlik"i "acziyet" diye çevirdi (G19).
  Terra kibrin ilacı için Gazâlî'nin dediğinin tersini kaynaksız yazdı (G19). Terra'nın az hatası kısalığındandır da: sıfatların kısımlarını (G9)
  ve istiare örneğini (G15) kaynaktan değil kendi bilgisinden verdi, alıntısı az. Hükümler Claude'un, bu turda cevaplar hükümden önce
  okunduğu için seçenek gizli değildi. Süreler DeepSeek'inkiyle ayrı günlerde ölçüldü. Toplam 0,91 $ (0,31'i hakem), hesap OpenRouter'ın
  düştüğüyle aynı.
  Betikteki sayım düzeltildi: Claude'un hiç itiraz etmediği cevap GPT'ye gitmediği için sayılmıyordu (eski satırlar değişmedi).
- **Dört model daha** (2026-12-28, kullanıcının onayıyla; `data/interim/a7/sina-dort.sh`, modeller yalnız ölçümde). Aynı 8 soru, aynı hakemler.

  | | İddia | Gerçek hata | 100 iddiada | Medyan süre | Cevap başına | Ortalama kelime |
  |---|---:|---:|---:|---:|---:|---:|
  | Gemini 3.8 Flash | 224 | 1 | 0,4 | 23 sn | 0,048 $ | 274 |
  | Kimi K3.1 Pro (DeepInfra bf16) | 118 | 3 | 2,5 | 43 sn | 0,084 $ | 160 |
  | Qwen 3.8 2.4T (Fireworks, Modal) | 328 | 5 | 1,5 | 28 sn | 0,099 $ | 518 |
  | Mistral Large 4 | 266 | 9 | 3,4 | 47 sn | 0,041 $ | 351 |

  44 yeni adayın hükmü model adı gizli verildi (Mistral bozuk sözlerinden tanınabiliyordu). Mistral'in cevaplarında yabancı kelime ve bozuk harf var
  ("damit", "Seeing", "tasrMoz", Çince ve Kiril parçalar), bunlar hata sayısına girmedi. Gemini 3.8 Flash'ın fiyatı OpenRouter'da %50 indirimli
  görünüyor. Toplam 3,51 $ (1,50'si hakem).
- **Son modellerin taraması** (2026-12-28, OpenRouter'ın 496 modeli, Artificial Analysis puanı, BenchLM'deki AA-Omniscience uydurma oranı, bu oran
  ezberden cevabı ölçer): sınanacak adaylar Gemini Helium, Claude Sonnet 5.6, GLM-5.4, Mistral 5 Flash, DeepSeek V4.1 Flash 1214, GPT-6.2 Sol.
  `zdr` ucu olmayanlar elendi: Kimi K3.2 Flash, Qwen4 Max, Claude Opus 5.6. Canlı sohbetin DeepSeek'i 1017 sürümüdür, yedek ucu Pareto bu sürümü artık
  sunmuyor (DeepInfra kesilirse yedek yok), 1214'ü ikisi de sunuyor.
- **Son çıkan altı model** (2026-12-28, kullanıcının onayıyla; `data/interim/a7/sina-alti.sh`). Aynı 8 soru. Sol'un cevabına kendisi yerine
  Gemini Hydrogen baktı, Sonnet'in bütün iddialarına Claude'un itirazını beklemeden GPT de baktı (hakemle aynı aile kayırılmasın).

  | | Denetlenen cevap | İddia | Gerçek hata | Medyan süre | Cevap başına | Ortalama kelime |
  |---|---:|---:|---:|---:|---:|---:|
  | Claude Sonnet 5.6 | 8 | 192 | 0 | 14 sn | 0,086 $ | 200 |
  | Gemini Helium | 8 | 200 | 1 | 19 sn | 0,059 $ | 316 |
  | DeepSeek V4.1 Flash 1214 | 8 | 269 | 11 | 20 sn | 0,003 $ | 378 |
  | GLM-5.4 | 4 | 134 | 12 | 25 sn | 0,039 $ | 292 |
  | GPT-6.2 Sol | 8 | 98 | 0 | 12 sn | 0,038 $ | 95 |
  | Mistral 5 Flash | 8 | 146 | 3 | 18 sn | 0,003 $ | 169 |

  DeepSeek'in yeni sürümü hatayı azaltmıyor. GLM dört cevapla elendi, kalanı denetlenmedi. 49 adayın hükmü model adı gizli verildi.
  Son iki satır aynı gün 20.14'te tamamlandı (iş `a7-kalan`), 7 yeni adayın hükmü de model adı gizli verildi, hepsi Mistral 5 Flash'ın çıktı.
  Hataları: İbn Hibbân'daki sözü İbn Ömer yerine İbn Abbas'a verdi (G23), Risale'nin Hayy ve Kayyûm üzerine bağlarını "kürsîyi açıklar" diye
  sundu (G1), Cürcânî'nin istiare tarifindeki "iddia"yı "aktarma" diye verdi (G15, sınırda: sayılmazsa 2 hata). Sol'un hatasızlığında
  cevaplarının kısalığının payı olabilir (98 iddia, en kısa cevaplar). Seçicide Sol 0–2, Mistral 5 Flash 3 ve üzeri kümesinde.
- **Kullanıcının hesabına model seçici** (2026-12-28, kullanıcının kararı: 10 Ocak'a kadar her gün Âyinedâr'ı okuyucu olarak kullanacak, modelleri
  kendi okumasıyla karşılaştıracak). `sohbet.CHOOSABLE`: DeepSeek, Gemini Helium, Claude Sonnet 5.6, Gemini 4 Neon. İzin `SOHBET_MODEL_SECEN`'de
  (`.env.sunucu`, yalnız kullanıcının iki hesabı), öbür hesabın isteğindeki model 403 alır, cevabında model adı gitmez. Bu yüzden gizlilik sayfaları
  değişmedi. Cevabın altında model, uzunluk, süre ve tutar yazar. Uygulamaya seçici konmadı: oradaki soru, izinli hesabın en son sorduğu modele
  gider (`last_choice`), yeni sürüm gerekmez. Başsız tarayıcıda gerçek sayfayla denendi: aynı konuşmada Helium'dan sonra Sonnet'e geçiş, yenileyince
  seçimin durması, izinsiz hesapta seçicinin görünmemesi. Modele konuşmanın ortasında geçince ilk soru önbelleksizdir (Sonnet'te kısa devam sorusu
  0,064 $). Seçilen modellerin tutarı sitenin ortak harcama tavanına (günde 5 $) ve aynı OpenRouter kredisine yazılır.

**S32: sohbette dört küçük iş** (2026-12-28). Kullanıcının istekleri: Ctrl+A yalnız konuşmayı alsın, alıntının tıklanabilir
olduğu belli olsun, "Aradığınızı buldunuz mu" cevabı sonradan değişebilsin, A7'de denenen modeller seçicide olsun. Alıntı
kartı Artifact'te denendi (https://claude.ai/artifact/XdPJoj9FhpXUicphZBGc8S), kullanıcının kararları sırasıyla:
- Eserin yeri kartta yazılmaz, o kaynakçanın işidir. Alt satır, ok ve düğme denemeleri elendi.
- Komşu cümlelerin silik görünmesi önce beğenildi, sonra bırakıldı: okurken dikkat dağıtıyor.
- Kıvrık köşe kaldı. Üstüne gelince kıvrım kâğıt gibi biraz büyür (yazıyı örtmez).
- Köşe Arapça alıntıda da sağdadır: kaynaklar sağdan açılır, soldaki köşe yanıltıyordu.
- Dokununca sayfanın baştan sona çevrilmesi ve kaynağın ondan sonra (0,38 saniye) açılması yayına girdi (`05fc206`). Kullanıcı
  aynı gün kullanınca vazgeçti: kaynak beklemeden, hemen açılır. Köşe ve üstüne gelince kalkması kaldı.

Uygulanışı `sohbet.js` › "alıntının sayfası" ve `uygulama/src/Kivrim.tsx`. Kaynağı olmayan alıntıda köşe yoktur, dokunulmaz.
Alıntıdan söz seçerken kaynak açılmaz. Hareketleri azaltan cihazda köşe kalkmaz. Gerçek sayfada tarayıcıyla ölçüldü
(masaüstü, dar pencere, telefon boyu): tıklamadan panelin açılışına 9–15 ms.
Uygulamanın kartı çevrilmeli hâliyle Android öykünücüsünde denendi, bu sade hâli telefonda ve iPhone'da denenmedi.

**S31.2 ve S31.3 iPhone hazırlığı** (2026-12-27; ne nerede: `docs/s31-ios.md`). Kod yazıldı, gerçek iPhone'da denenmedi, sunucuda
anahtar olmadığı için girişler kapalı.
- Bakılanlar: tip denetimi, iki platformun paketi (`expo export`), üretilen iPhone projesi (`expo prebuild`: yazı tipleri, Apple ile giriş
  yetkisi, diller). Android paketinde iPhone modülü yok, yazı tiplerinde harf tabloları aynı, yalnız adlar değişti.
- Bulunanlar: iPhone açık pencerenin üstüne ikincisini açmıyor (Ayarlar'daki "silinsin mi?" hiç görünmezdi), sistemin penceresi
  kullanıldı. Türkçe bildirilmezse Türkçe telefonda da İngilizce açılabilirdi. Anahtar Zinciri uygulama silinince silinmiyor.

**D18 Fıkıhta kitabın hükmü ve hatırlanan mezhep: yapılmadan kapandı** (2026-12-30, kullanıcının kararı). Sorun Haiku'nundu: basit soruda
bile "hüküm veremem" deyip yönlendiriyordu. DeepSeek'in fıkıh cevapları iyi (kullanıcının okuması, 2026-12-11), kişisel hüküm sorusunda
kitapların dediğini gösterip müftüye yönlendirmesi yerinde. Hatırlanan mezhep (3) de yapılmadı. Planın son hâli:
- D18 **Fıkıhta kitabın hükmü ve hatırlanan mezhep** (kullanıcının kararları, 2026-12-03; D17'den 2026-12-05'te
  ayrıldı; 2026-12-06'da yeniden: Haiku'ya ve onun eksiklerine göre yazılmıştı, DeepSeek daha net görünüyor, kısa
  cevap S13.19.6'ya gitti). Ayrım: **net cevap hüküm değildir.** Model kendi ağzından hüküm vermez, tefsir yapmaz,
  hadise derece vermez, ama eserin ve kitabın açık cevabını açıkça söyler. Kullanıcının teşhisi (Haiku ile): basit
  soruda bile "hüküm veremem" deyip âlime ya da müftüye yönlendiriyor ("Hadi Âyinedâr'a soralım" bir tartışmayı
  bitirmiyor). Not (2026-12-06): yönlendirme yalnız modelin huyu değil, talimatta da var: `sohbet.GENERAL_SHAPE`'in
  kapsam maddesi hüküm soran soruda "mezhebe ve duruma bağlıdır" deyip müftüye yönlendirmeyi istiyor. D17 setinde
  fıkıh sorusu yok, orada Haiku bir yerde "kesin hüküm vermek … sınırımın dışında" dedi, DeepSeek'in yönlendirmeleri
  yerindeydi (hekim, hoca).
  - (1) **Önce ölçü:** bugünkü talimatla DeepSeek'e fıkıh soruları (`tests/golden/siyer_fikih_sorular.json`, fetva
    tuzaklı) ve D17 seti. Bakılan: kitabın hükmü başta ve açık mı, yönlendirme yalnız kişiye özel karmaşık durumda mı,
    kendi hükmü var mı. Yeterliyse talimata yalnız kullanıcının 2026-12-03 kararı girer (aşağıda), yeni kural yığılmaz.
  - (2) Fıkıhta kişisel soru da kitapların net hükmüyle cevaplanır ("Hanefî mezhebinde bozar [1]"), müftüye
    yönlendirme yalnız karmaşık, kişiye özel durumlarda (miras hesabı, boşanma gibi) kalır. Sohbetin kuralı kendisinin
    (`sohbet.GENERAL_SHAPE`'in kapsam maddesi ve `SHAPE`'in "personal or legal rulings"i), ortak blokta değil: klasik
    eklentisinin 7. maddesi (`server.py`, "their own case" müftüye) ayrıdır, değişmesi ayrı karar.
  - (3) **Mezhep** kullanıcıya bir kez sorulur ve hatırlanır, o mezhep önce gelir, öbürleri istenirse (modelden
    bağımsız). Hesapta saklanacaksa saklanan veri değişir: sohbetin ve çatının gizlilik sayfaları da değişir (hesapsız
    okuyucu için tarayıcıda).
  - (4) **"Evet ya da hayır de" baskısı** (B20 K1.1, kullanıcının kararı 2026-12-07: hüküm meselesiyle birlikte
    burada konuşulur). DeepSeek hadiste (TH03, "Hayır — söz uydurma değil.") ve kelâmda (YS08, "'kün' gerçek bir söz
    mü?" → "Hayır") cevaba hüküm kelimesiyle başladı, fıkıhta (FK07) başlamadı, müftüye yönlendirdi. Kanıt ve öneri
    `data/interim/b20/gece-20261207/kararlar.md` › K1.1 (öneri: kural yığılmasın, gerekirse hadis ve akideyi birlikte
    kapsayan tek cümle).

**S43 Sohbette okunan yer modelin önünde** (2027-01-02, okunan yer yayında `7ae34fe`, masadaki metinler `d0c0c10`; kullanıcının günlük okumasından, 10 Ocak kuralının
onuncu istisnası). Konuşma 10 soruda kesilince başladı. Sınır ilk sürümden kalmaydı (S12.3), maliyet konuşma uzadıkça artmıyordu, çünkü
geçmişe araç sonuçları girmiyor. Aynı sebep modele yerini yeniden arattırıyordu: 31 Aralık'ın Sonnet konuşmasında İkinci Bir Mukaddime
sekiz sorunun sekizinde baştan okunmuş, son Helium konuşmasında üç soruda 1–3 arama yapılmış.
- **Kararlar (kullanıcının):** her okunan değil yalnız çalışılan bölüm taşınır (hepsini taşımak pahalı), sayfada satır gösterilmez, yer
  söylenmişse hemen, söylenmemişse iki cevap üst üste aynı yere dayanınca tutulur, Sonnet'e özel önbellek yok, Helium'da da işe yarar,
  ilerisi haritayla bilinir. "İlerisini kısaca an" talimatı ve sayılı başarı ölçütü istenmedi.
- **Ölçü:** 9 soru, son Helium konuşması, her soru o günkü gerçek geçmişiyle, yeni düzen bir kez (0,29 $, eskisi 0,32 $). Aynı bölümü arayan ya da
  yeniden okuyan dört soruda araç çağrısı 2–4'ten 0'a, cevabın başlaması 7,7–13,8 sn'den 3,2–5,2 sn'ye indi. Bir soru yavaşladı (6 → 12 sn, çağrı
  yok, daha uzun düşünme). Başka eserlere uzanan iki soruda araç sayısı 6 → 6 ve 6 → 5, kaynak gösterilen eser birer azaldı
  (Âlûsî, Yirmi Sekizinci Lem'a). Doğrulanamayan alıntı 0 → 0. Tek koşu, eski süreler sunucudan başka günün: küçük farklar hüküm değil.
  Dökümler yalnız yerelde, `data/interim/s43/`.
- **Masadaki metinler (S43.4):** kullanıcının 35 çok sorulu konuşmasında devam sorularında daha önce okunan yere dönüş: Risale 43/133, klasik
  7/40, hadis 4/47, tefsir 1/13. Son iki cevabın kaynak gösterdiği metinler kütüphanelerin okuma aracıyla alınıp sorunun önüne konur.
  Geciken kütüphane 3 sn'de atlanır (sunucuda dört metnin gelmesi 0,4–0,6 sn). **Ölçü** (Helium, aynı geçmiş, tek koşu, 26 ¢): bir hadis üstüne üç devam sorusu, çağrı 8 → 2, tutar
  9,9 → 6,1 ¢, önbelleksiz hesapla 15,8 → 12,2 ¢. İşârât konuşmasının üç sorusu (S43 öncesi, yalnız okunan yer, ikisi birlikte): tutar
  8,7, 8,9, 6,8 ¢, önbelleksiz 23,6, 15,0, 15,3 ¢. Masanın yükü soru başına 1,7–2,5 bin token (≈0,3–0,4 ¢). Doğrulanamayan alıntı yok.
  Eksilen: derece sorusunda Keşfü'l-Hafâ'nın Kesîr b. Zeyd notu (model yeniden aramadı).

**S42 Metin panelinde meal kendi ibaresiyle** (2027-01-01, yayında `5538501`, kullanıcının günlük okumasından, 10 Ocak kuralının dokuzuncu istisnası). Bir
cümlede birkaç Arapça parça varsa mealleri art arda diziliyor, hangisinin hangi ibareye ait olduğu yazmıyordu (kullanıcının gösterdiği yer:
İşârâtü'l-İ'câz, Bakara 7, "خَتَمَ ile غِشَاوَةٌ arasında ne fark vardır"). 1.931 cümlede birden çok parça var.
- Düzen (kullanıcı onayladı): satır ibareyle başlar ("خَتَمَ : Mühürledi."), aynı adresin birden çok ibaresi varsa adres ve "nâşirin meali" sonda
  bir kez yazılır, ayrı adresler kendi satırındadır. Uzun ibarenin ilk kelimeleri gösterilir. Cümlenin tamamı o Arapçaysa eski biçim kalır.
- Satırları sunucu kurar (`sohbet._ref_rows`), web `refHtml` ile çizer, uygulamanın API'si aynı satırı düz yazı olarak verir (`ref_line`). Uygulama
  telefonda denenmedi.
- Kaynağın iç işaretleri ("REF-TODO", "REF-BSN") panelde adres diye görünüyordu, artık görünmez. Veri ve eklentilerin araçları değişmedi.
- **Yazı yönü:** Arapçayla başlayan Türkçe cümle ("غِشَاوَةٌ ise, Allah tarafından…", Risale'de yaklaşık 1.365) sağdan sola diziliyor, kelime sırası
  karışıyordu, panelde ve cevapta düzeldi (`sohbet.js` `textDir`). Arapça paragrafta aynı satıra düşen iki cümlenin sırası da ters dönüyordu, paragraf
  artık sağdan sola. Telefon uygulamasında aynı kusur olabilir, bakılmadı.
- Elenen yollar: metne numara koymak (müellifin metnine bizim işaretimiz girer, cevabın [1]'iyle karışır), dokununca açılan meal (gizli kalır).

**S41 Konuşmanın adını model koyar** (2027-01-01, yayında `3666434`, kullanıcının isteği, 10 Ocak kuralının sekizinci istisnası). Ad ilk sorunun en çok
80 karakterlik başıydı (S13.1), uzun soruda listede yarım cümle duruyordu. İşleyişi ve istemi `sohbet.py` `NAME_SYSTEM` başında.
- Yeni konuşmanın cevabı yazılırken ayrı, küçük bir istek gider: ilk soru ve cevabın ilk 600 karakteri. Cevabın talimatı değişmedi. Ad cevap
  bitince hazırdır, 2 saniyede gelmezse ad eskisi gibi sorudandır. Ad konuyu söyler, hüküm vermez.
- Paylaşılan sayfanın başlığı soru kalır (kullanıcının kararı), rastgele yerin adı adresidir (S38). Eski konuşmalara dokunulmadı.
- Ölçüm (kullanıcının isteği, deneme setinden 3 soru): bugünkü model (`or-flash`) ad başına 0,00006 $, Gemini Helium 0,0019 $ (düşünmesi
  kapatılamıyor). Aynı üç sorunun cevabı ortalama 0,0038 $. Bugünkü model seçildi: soru yeni bir sağlayıcıya gitmez. Değiştirmek için `SOHBET_AD_MODEL`.
- Hazır cevabı olan 10 deneme sorusunda 10 ad da kısa ve hükümsüzdü. Gizlilik sayfalarına (tr, en) bir paragraf eklendi.

**S40 Cevap yazılırken başka konuşmaya geçiş** (2027-01-01, yayında `3666434`, kullanıcının günlük okumasından, 10 Ocak kuralının yedinci istisnası).
Cevap yazılırken öbür konuşmalar, "Yeni konuşma" ve örnek konuşma açılmıyordu. Kilit sol panelin ilk sürümündendi (`6ce4a22`, S13.1), kullanıcının
bir kararı değildi. B13'ten beri cevap sunucuda sayfadan bağımsız yazıldığı için gereği de yoktu.
- Cevap sürerken her konuşma açılır, cevap kendi kutusuna yazılmaya devam eder (`sohbet.js` `live`). Listede "Yazılıyor", "Cevap hazır" ya da
  "Alınamadı" etiketi, soru kutusunun üstünde aynı bilgi ve "Cevaba dön" düğmesi durur. Tarayıcının geri ve ileri düğmeleri de çalışır.
- Yeni soru yine cevabın bitmesini bekler: sunucu hesap başına tek cevap yazar. Hesapsız ya da saklamayan okuyucuda cevap sürerken "Yeni
  konuşma" kapalı kalır, çünkü o düğme geçici konuşmayı siler. Cevabı yazılan konuşma bitmeden silinmez.
- Cevap yazılırken silme (kullanıcının isteği): "Bütün konuşmaları sil"den sonra biten cevap yeni konuşma olarak kaydediliyordu, silinen hesabın
  adresi de o sorunun kullanım satırında kalıyordu. Artık silme süren cevabı durdurur (`forget`), hak düşmez, adres satıra yazılmaz
  (`test_deleting_stops_the_running_answer`, eski kodda 5 durumun 4'ü düşüyor). Eski satırlara dokunulmadı, 90 günde kendiliğinden silinirler.
- Denendi: `scripts/sohbet-gecis-dene.py` (gerçek sunucu, sahte model cevabı, geçici veritabanı) hesaplı ve hesapsız, geniş ekranda ve telefon
  genişliğinde 58 denetimde 0 hata. S39'un denemesi de geçti. Yalnız Chromium'da denendi. Telefon uygulamasına bakılmadı.

**S39 Yeni soru ekranın en üstünde** (2027-01-01, yayında `11dbec1`, kullanıcının günlük okumasından, 10 Ocak kuralının altıncı istisnası). İkinci ve
sonraki sorular ekranın altında kalıyor, okuyucu cevabı görmek için aşağı kaydırıyordu: sayfa soruyu üste getirmek istiyordu ama altında
kaydıracak yer yoktu. Şimdi son sorulan tur en az akışın boyu kadardır (`sohbet.css` `.tur.yeni`, `cqh`), soru üstte durur, cevap altında
akar, önceki konuşma yukarı kaydırınca görünür. Telefon uygulamasında zaten böyleydi.
- Cevap bitip adımlar katlanınca soru aşağı inmez (`replaceKeepingView`). Yukarı kaydıran ya da cevabın içinde ilerleyen okuyucunun yeri değişmez.
- `cqh`'yi bilmeyen tarayıcıda (Safari 16'dan önce) eski davranış sürer.
- Denendi: `scripts/sohbet-kaydirma-dene.py` (sahte cevap, API çağrısı yok) geniş ekranda ve telefon genişliğinde 0 hata, aynı deneme eski
  davranışta ikinci sorudan itibaren soruyu 250–560 piksel aşağıda buldu. Yalnız Chromium'da denendi.

**S38 Rastgele bir yer aç** (2026-12-31, yayında `8cf71ba`, `yayin.sh tefsir-kod klasik-kod hadis-kod`, araç çıktısında 0 fark, kullanıcının fikri ve kararları, 10 Ocak kuralının beşinci istisnası). Yeni konuşma sayfasındaki
dört örnek kart ve "Başka örnekler" kalktı, yerlerine yan yana iki düğme geldi. İşleyişi `rastgele.py` başında.
- **Rastgele bir yer aç:** eserlerden rastgele bir yer soru olarak hemen gönderilir. Balonda metin, altında adresi, altında "Bu yer ne
  anlatıyor?" (adresin en üstte değil sorunun üstünde durması kullanıcının kararı). Uzun metin kısalır, adrese dokununca metin panelde
  bağlamıyla açılır, cevabın altında "Başka bir yer aç" aynı konuşmada sürer. Konuşmanın adı yerin adresidir.
- Adı "tefe'ül" olmadı (kullanıcının kararı). Havuz bütün eserler, seçki yok (kullanıcının kararı). Kura önce açık kütüphane, sonra eser,
  sonra yer. Girmeyenler: Osmanlıca ciltler, muhakkik girişleri, 12 kelimeden kısa yerler, Elmalılı'nın okunamayan Arapçası geçen yerler,
  mecmualarda metni ana ciltte duran bölümler (kalan parçalar yarım cümle çıkıyordu; Küçük Sözler ve Tılsımlar bu yüzden hiç gelmez).
- **Örnek soru sor:** eldeki örnek soruların birini rastgele sorar, kapsama göre.
- **Simge** ana sayfadaki gibi döner, 5 dakikada bir tur (ana sayfa bir dakika). Hareketi azaltan ayarda durur.
- Yeri her kütüphanenin iç aracı `random_place` seçer (eklentilerde görünmez). Soru düz metindir, saklanan turda yalnız yerin kimliği
  eklendi (`turns.place`). Yeni sayılan olay `rastgele-yer`, gizlilik sayfalarına yazıldı.
- Denendi: tarayıcı denemesi (`scripts/sohbet-kapsam-dene.py`) 0 hata, gerçek soruda metin 0,2 sn'de, cevap 17 sn'de geldi. Telefon
  uygulamasında düğme yok, sorulan yer orada düz metin görünür.

**S37 Okurken kullanım öne** (2026-12-31, yayında `b1a1fe3`, `yayin.sh site sohbet`). Kullanıcının kararı: Âyinedâr aynı kalır, yalnız
sayfaların yazıları "okurken takıldığınız yerde sorun" ânını öne alır. Özellik değil anlatım, günlük kullanım dönemini bozmaz. Metinler
taslak üzerinde sayfa sayfa kullanıcıyla kuruldu, İngilizceleri de onaylandı.
- Ana sayfa: başlık "Okuyun, takıldığınız yerde sorun.", alt yazı, sayı kartlarının açıklamaları ve "Neye güvenebilirsiniz" bölümü
  kalktı, proje açıklamaları kısaldı, "Son yenilikler" renkli banda alındı. Yapay zekâ uyarısı alt bilgiye geçti (`site-uret.py`
  `FOOTER_CATI`), çatının bütün sayfalarında görünür.
- Sohbet: karşılama "Bugün ne okuyoruz?", altında yazı yok (`renderWelcome` silindi), kutuda "Dilediğiniz yerden sorun".
- Giriş ve kayıt: yeni başlık ve alt yazı, iki özellik açıklamasız, "Kur'ân ve Sünnet etrafında" maddesi kalktı. Kayıt formunun
  açıklaması yalnız Google düğmesi yokken yazılır.
- Hakkında: ilk cümle kalktı, "Nedir?" okurken sormakla başlar.
- Paylaşım: kartların yazısı yeni başlık. Ana sayfanın paylaşım açıklaması kısa (`site-uret.py` `SHARE_DESCRIPTION`), arama motorunun
  okuduğu `description` uzun hâliyle durur. Sohbet bağlantısının açıklaması değişmedi.
- Örnek sorular ve örnek cevaplar değişmedi. Uygulamanın karşılaması ve soru kutusu kodda hazır (`uygulama/src/metin.ts`).

**S36 "Aradığınızı buldunuz mu?" sadeleşti** (2026-12-30, yayında `051ef13`, `yayin.sh risale-kod`, araç çıktısında 0 fark, kullanıcının isteği: eskisi profesyonel durmuyordu).
- Seçince not kutusu ve "Gönder" açılır. Gönderilince hepsi kalkar, "Geri bildiriminiz için teşekkürler." yazar. Paylaşma düğmesi durur.
- Sayfadan kalkanlar: kendiliğinden gönderilen not, "Soruyu ve bu cevabı da gönder" kutusu, "Değiştirin" (S32). Not kutusunda yalnız
  "Not ekleyin (isteğe bağlı)" yazar. Sayfadan gelen geri bildirimde artık soru ve cevap yoktur.
- Seçim eskisi gibi düğmeye basınca kaydedilir (Gönder'e basmayanınki de sayılır), not yalnız "Gönder" ile gider. Gönderilemezse
  kutu ve not yerinde kalır, hata yazar.
- Telefon uygulaması ve sunucu değişmedi. Gizlilik sayfaları (Türkçe, İngilizce) yeni akışa göre yazıldı, tarihleri 30 Aralık.
- Yerel sayfada tarayıcıyla denendi (geniş ve dar ekran): seçim değiştirme, not, hata, yeni soru, yenileme.
- "Bu cevabı paylaş" penceresindeki iki açıklama (bağlantıyı kimin göreceği, WhatsApp'ın nasıl açılacağı) kaldırıldı (kullanıcının
  isteği, aynı gün). Aynı bilgi gizlilik sayfasının "Paylaşım bağlantıları" bölümündedir. Uygulamadaki kısa not durur.
- Model seçebilen hesapta (A7) cevabın altındaki süre ve maliyet konuşmalar arasında geçince kayboluyordu: hesapta saklanan turda yalnız
  model duruyordu. Artık ikisi de turda (`turns.seconds`, `turns.cost`), eski cevaplarınki kullanım kaydından tamamlanır
  (`FILL_OLD_COST`, yayında modeli yazılı 53 cevabın 53'ü doldu). Okuyucuların turunda bu iki sütun boştur, saklanan verileri değişmedi.
- Sabah kullanım raporu (S29) sadeleşti (kullanıcının isteği): olağan dışı gün uyarıları, gelişler, geri gelmenin ayrıntısı ve açıklama
  notları kalktı. İki tablo, "Aradığınızı buldunuz mu?" sayıları, 90 günde soran hesap ve sayısı alınamayan sunucunun uyarısı kaldı.
  Gelişler ve geri gelme `scripts/sunucu.sh sohbet-sayac`'ta durur.

**S35 Sohbetin araçları 41'den 9'a** (2026-12-30, yayında `f821f81`; kullanıcının fikri ve kararı; S35.4 açık: eski düzen 10 Ocak'ta silinir).
- **Sebep:** kullanıcı araçlarda hiyerarşi ve gereksizlerin silinmesini istedi. 23 Aralık'tan beri kayıtlı 447 deneme cevabında 41
  aracın 7'si hiç, 5'i cevapların yüzde birinden azında çağrılmıştı, tanımlar ≈10 bin token tutuyordu. Aynı iş her kütüphanede ayrı
  araçtı. Araç hatası zaten azdı (≈3.000 çağrıda 43): kazanç doğruluk değil, sadelik ve modülerlik.
- **Yeni hâl** (`sohbet_araclari.py`): `read`, `search_words`, `search_all`, `outline`, `verse_file`, `hadith_file`, `survey`, `get_ayah`,
  `lookup_word`. Kütüphane kimlikten bulunur ya da parametredir. Modelin çağrısı iç araca çevrilir, kayıt ve sayfa iç adlarla sürer.
  Sonuçta öbür kütüphanelerin kimlikleri önekli gider. Kalkan: `tefsir_text_links` (hiç çağrılmamıştı). `get_parallels` `read("kunye/N")`
  oldu. Tanımlar 39 binden 11 bin karaktere indi. "Yalnız Risale-i Nur" ve eklentiler değişmedi. Dönüş `SOHBET_ARACLAR=eski`.
- **Denenip bırakılan:** kütüphanesi söylenmeyen Arapça aramaya Risale de giriyordu, Osmanlıca ciltler öne geçti. Artık istenince.
- **Ölçüm** (10 soru, kullanıcının kararı; DeepSeek özlü, her soru bir kez, eskisi S34'ün kaydından): çağrı 73 → 62, araç hatası 1 → 1,
  doğrulanamayan alıntı 1 → 0, toplam süre 425 → 361 sn, maliyet 3,10 → 3,45 ¢. On soru bozulanı yakalar, küçük kalite farkını göstermez.
  Helium, Sonnet ve Neon birer soruyla, eski adlı okuma notu taşıyan devam sorusu bir kez denendi, hepsi çalıştı. Kaynağın doğru
  aktarıldığını denetçi model denetlemedi (abonelik), üç cevap okundu.
- **Canlıda** iki misafir sorusuyla denendi (Râzî Bakara 30, künye ve İhyâ): uzak kütüphaneler okundu, doğrulanamayan alıntı yok.
- Keşfü'l-Hafâ notunun "kitabın kendisi söyler" diye aktarılması (S34'te yazılan kusur) H10'da yine görüldü, düzeltilmedi.

**S34 Modsuz sohbet** (2026-12-29, kullanıcının kararı; ölçüm seti `tests/golden/modsuz_sorular.json`, model DeepSeek özlü).
- **Sebep:** "Bakara 7'nin mukaddemesindeyim" diyen soru kural yüzünden Âyet çalışması moduna gitti, tek paragrafın açıklaması yerine
  tefsirler geldi.
- **Yeni hâl:** mod menüsü, yönlendirici ve cevap tarifleri yok. `survey`, `verse_file` (Tefsir açıkken) ve `hadith_file` (Hadis açıkken)
  her soruda modelin elinde, zorunlu değil; kaynak kuralı aracın sonucunda gider (`toplama.py`). Kapsam kütüphane düğmesinde: Bütün
  kütüphaneler, Yalnız Risale-i Nur, Kendim seçeyim (kalıcı). Eski konuşmalar ve uygulamanın yolladığı mod adları çalışır, MCP değişmedi.
- **S34.1–S34.2 Araç seçimi** (`scripts/s34-arac.py`): beklenen araç modsuzda 38 sorunun 30'unda, açıklamalar bir kez
  düzeltilince 32'sinde çağrıldı (hedef 34, tutmadı), modluda 37. Okunan yerini söyleyen 10 soruda ("konum") modlu 6, modsuz 10 doğru.
  Cevap başına maliyet ve süre benzer. Kullanıcının kararı: araç zorunlu olmasın, listeyi sayfa eklesin.
- **S34.3 Yer listesi**: aranan ama dosyası açılmayan âyet ve sözün Risale'deki yerleri, okunmamış yer kaldıysa, en çok üç
  liste. Dört soruda denendi: üçünde geldi, H13'te gelmedi çünkü üç yerin üçü de okunmuştu.
- **S34.4 Kaynak denetimi** (`scripts/s34-denetim.py`, denetçi Opus, hâl gizli; ağır bulgular elle, yine hâl gizliyken ayıklandı, 25'i
  düştü): 45 soruda ağır hatalı cevap modlu 17, modsuz 22 (yalnız modlu 7, yalnız modsuz 12, p=0,36). Âyet 8/4, hadis 6/10,
  tarama 3/5, konum 0/3 (modlu/modsuz). Fark ayırt edilemiyor, ama hadiste yön modsuzun aleyhine. Hâl başına tek koşu var.
  İlk 20 soruda 6'ya 10 çıkınca set genişletildi. 48 çiftin 3'ü denetlenmedi: kullanıcı üyeliğin sınırı yüzünden durdurdu (90 çağrı).
- **İki hâlde de görülen hata**: kütüphanenin Keşfü'l-Hafâ notu ("This library's note, not the book's") beş cevapta
  "kitabın kendi uyarısı" diye verildi (`hadis_library.CAUTION`). Düzeltilmedi.
- **S34.5 Karar:** kullanıcı üç soruyu gizli adla yan yana okudu: "modsuz iş görüyor, modları kaldırabiliriz". Ölçümün hadisteki
  yönü (6'ya 10) açık nokta olarak duruyor.
- **S34.6 Uygulama:** `kipler.py` → `toplama.py`, `yonlendirici.py` ve seti silindi (git geçmişinde). Talimat ve araçlar ölçülen modsuz
  hâlle birebir aynı. Gizlilik, Hakkında ve ana sayfa metinleri güncellendi. Yeni deneme `scripts/sohbet-kapsam-dene.py` (model çağırmaz).
- **Yolda düzeltilen eski kusur:** cevapta hiç kaynak yokken yer listesindeki satıra tıklanınca metin paneli açılmıyordu (S28.8'den beri).
- **Bozuk duran deneme:** `scripts/sohbet-arayuz-dene.py` S26'da kalkan oy düğmesinde takılıyor, onarılmadı.

**S33 Sohbette kaynak sıkı, yorum serbest** (2026-12-28, yayında `ca4fb52`; kullanıcının fikri ve kararı, 2026-12-28: 10 Ocak beklenmez). İki şey ayrılır. (1) Doğru
kaynağı bulmak ve ona dayanmak: Âyinedâr'ı Âyinedâr yapan budur, aynen kalır. (2) Yorumun yalnız kaynağın dediğiyle sınırlı
kalması: bırakılır. Model kaynaktan yola çıkıp yeni pencere açsın, başka açıdan baksın, yeni bir şey söylesin.
- **Bakılan:** 23 Aralık'ın özlü cevaplarından dördünde (G10, G19, G21, G22) modelin kendi sözü çoğunlukla sonda bir iki cümle ve metnin
  dediğini başka kelimelerle söylüyor. Claude Sonnet 5.6'nın iki cevabında da (G19, G22) öyle. Bunlar bilgi sorusuydu.
- **Değişecek dört yer** (`sohbet.py`, sebep oldukları denenmedi): `SHAPE_LIGHT` › firmness "Your reading explains what the text says and how it
  holds together", `SHAPE_LIGHT` › Your own reading "when the question invites it", Scope "only the works and the Qur'an", `SHORT_NOTE`.
  Yeni kural eklenmez, cümleler yeniden yazılır. MCP talimatı değişmez.
- **Kalan sınırlar:** esere, müellife, âyete ya da hadise söylemediği söz nispet edilmez, yorumun kime ait olduğu belli olur, fetva ve
  hadis hükmü verilmez, yorum "tefsir" diye anılmaz.
- **Dikkat:** nispet hatası artabilir. G19'da DeepSeek Lem'alar'ın sözünü "Kur'an'ın bu konudaki ölçüsü" diye verdi.
- **S33.1 Cümleler** (kullanıcıyla konuşuldu, 2026-12-28; `sohbet.FREE_SHAPE`, `SHORT_NOTE_FREE`, `kipler.VERSE_FREE`): izin dili, ödev ve örnek
  listesi yok, "yoksa zorlama". Model yorumunda genel bilgisini kendi sözü olarak kullanabilir, âyet, hadis, âlim görüşü, araştırma,
  istatistik ve alıntı ezberden verilmez. Okuyucunun itirazını dile getirebilir, müellifi notlamaz. `SOHBET_TALIMAT=serbest` ile açılır.
- **S33.2 Deneme** (2026-12-28): iki soru (Y10 hastalık, G22 namaz), Sonnet, Helium, Sol, DeepSeek, eski ve yeni
  istem, 16 cevap, 1,08 $. Adları gizli sayfa `lab.ayinedar.org/s33-istem.html` (`scripts/s33-yan-yana.py`), nispet denetiminin bulguları
  sayfada adlarla açılır (`data/interim/s33/bulgular.json`).
  **Kullanıcının okuması** (adlar gizli): 8 çiftin 4'ü eşit, 2'sinde yeni (Sol Y10, Helium G22 "yakın"), 2'sinde eski (DeepSeek'in ikisi, "A'da sık
  sık metnin söylediğini model tekrar söylemiş"). Nispet denetimindeki iki gerçek hata da yeni istemin DeepSeek cevabında (G22). Yani cümleleri
  gevşetmek yorumu belirgin açmadı, okuyucuların modelinde kötü geldi. Yeni istem yayına alınmadı. İki soru az, ikisi de yorumun dar geldiği gerçek soru değildi.
- **S33.3 Karar** (kullanıcı, 2026-12-28): istem değişmez, bugünkü kalır. Denenen istem kodda anahtarla durur
  (`SOHBET_TALIMAT=serbest`), sonuçları S33.2'de, akılda bulunsun diye.
- **S33.4 Niyet paragrafı** (kullanıcının fikri, 2026-12-28; `sohbet.INTENT`, `SOHBET_TALIMAT=niyet`): girişe görev olarak değil niyet olarak: "Bu sayfa şu inançla
  kuruldu: Kur'ân tükenmez bir deryadır, ona ve onu açıklayan eserlere her bakan yeni bir şey görebilir. Okuyucuya son sözü söylemek
  değil, kendisinin de bakabileceği bir pencere açmak isteriz. Bunu okuyucuya anlatman gerekmez, cevabından hissedilsin." Slogana kaçarsa çıkar.
  **Deneme** (2026-12-28): bugünkü istem ve yalnız bu paragraf eklenmiş hâli, Sonnet ve DeepSeek (kullanıcının seçimi),
  iki yeni soru (G3 sırât-ı müstakîm, Y12 şükür ile kanaat), 8 cevap, 0,51 $. Adları gizli sayfa
  `lab.ayinedar.org/s33-niyet.html`, bulgular `data/interim/s33/niyet-bulgular.json`. **Kullanıcının okuması:** belirgin
  fark yok, paragraf kalabilir.
- **S33.5 Karar ve denetim** (2026-12-28): kullanıcı S33.3'ten döndü: okumadaki fark küçüktü, yeni istem daha doğru bir yol. Ölçü baştan
  kondu: DeepSeek'te kaynağa yanlış söz söyletme belirgin artmazsa geçilir. 20 soru, bugünkü istem ve `serbest+niyet`, 40 cevap, 0,11 $,
  denetim adlar gizliyken. Sonuç: anlamı değişen söz 3 ve 4, yanlış esere ya da bölüme mal edilen söz 2 ve 2, ikisinde de 20
  cevabın 5'inde. Küçük kusur 2 ve 6. Yani belirgin artış yok, ama yeni istem lehine de bir işaret yok. Bulgular `data/interim/s33/yirmi-bulgular.json`,
  adlar `yirmi-anahtar.json`. Varsayılan artık `serbest+niyet` (`sohbet.TALIMAT`), dönüş `SOHBET_TALIMAT=hafif`. Yayında `ca4fb52`.
  DeepSeek'in istemden bağımsız olarak dört cevabın birinde kaynağı yanlış aktarması 10 Ocak'taki model kararına girer.

**B26 Kaynağın düşen adresi** (2026-12-28; S33.4'ün cevaplarında görüldü, `sohbet._outside_record`, test `test_kutuphaneler.py`;
yayında `ca4fb52`). Model harekesiz bir Arapça metni harekeleyerek alıntılayınca denetim harekeyi atıyor (B20 Tur 2, YS08), ama denetim
kaydı modelin yazdığı sözle saklı olduğu için adres bulunamıyordu: kaynak doğruydu, okuyucu "Adresi bulunamadı" görüyordu. Artık o
sözle kayıt yoksa aynı kaynağın tutan kaydı alınır, tutmayan alıntının kaydı doğrulanmış kaynağa geçmez.
- Aralık'ın kayıtlı ölçümlerinde 16 cevapta 29 satır (hepsi DeepSeek). Aynı cevaplar modelsiz, asıl kütüphanelerle yeniden
  denetlendi: 28'inin adresi geldi, cevap metinleri aynı kaldı. Kalan biri modelin yazdığı, var olmayan bir Sözler kimliği
  (`sozler/24/dal-02/sir-02`), "doğrulanamadı" diye işaretli, doğru davranış. Kaydedilmiş eski konuşmalar yeniden denetlenmez.

**B25 Tercüme OpenRouter'dan** (2026-12-27, yayında `26f15cc`, `risale-kod` ve `site`, araç çıktısında fark yok, canlıda bir cümle
çevrildi: 4,2 sn). `.env`'deki ölü `ANTHROPIC_API_KEY` satırı duruyor, kullanıcı silebilir. Sunucudaki Anthropic anahtarı 401 veriyor. Kayıtta 17–18 Aralık'ta da "kredi yetersiz"
hataları var. Tercümenin kullanımı çok az: 30 Kasım'dan beri 36 istek, 71 cümle, toplam ≈0,02 $.
- `saglayici.py`: `or-haiku` = `anthropic/claude-haiku-5.5`, yalnız metni saklamayan uçlar (`zdr`): Google Vertex, yedeği Amazon
  Bedrock. Liste fiyatı Anthropic'inkiyle aynı, üstüne %5,5 kredi komisyonu. `OpenRouterClient` akışsız çağrıyı da taşır.
- Deneme: ölçü setinden 3 parça iki uçta da çevrildi (2–12,5 sn, istek başına 0,0003–0,0015 $). Setin başka 3 parçası ölçülemedi:
  `tercume_seti.json`'daki eski cümle kimlikleri bugünkü bölmede yok (`tercume olc` takma adı çözmüyor), OpenRouter'la ilgisi yok.
- Önbelleğin anahtarında model adı olduğu için eski ≈70 cümle istenirse yeniden çevrilir.
- Başka kullanım: `okuma_olc` (hakem modeli, kullanılmıyor) Claude modelini sohbetin istemcisiyle çağırıyor, koda göre D17.8'den beri
  zaten çalışmaz. Dokunulmadı. `claude -p` ile çalışan her şey abonelikten.

**B24 Sohbette iki kusur** (2026-12-23; A7'nin ilk hesabında görüldü, kod `sohbet.py`, testler `test_sohbet.py` ve
`test_kutuphaneler.py`).
- **B24.1 Kopan bağlantı:** SDK akış ortasında kopan bağlantıyı kendi hatasına çevirmiyor, `httpx2.ReadError` geliyor.
  `_connection_error` yalnız SDK'nın hatalarını tanıdığı için tur yeniden denenmiyordu, okuyucu "Bir hata oldu" görüyordu
  (11 Aralık denemelerinde 208 cevabın 5'i, canlıdaki sıklığına bakılmadı). Artık tur bir kez yeniden sorulur.
- **B24.2 Başka eserin sözü:** düz yazıdaki Arapça sözün işareti sözün hemen ardında değil cümlenin sonundaysa söz hiç
  denetlenmiyordu. G1'de Beyzâvî'nin "ولا كرسي في الحقيقة، ولا قاعد" sözü Râzî'nin numarasını taşıdı (söz Râzî'de yok,
  `beyzavi/2/255/c011`'de). `_quotes_of_other_works`: araçların gösterdiği metinlerde söz işaretin eserinde yoksa ve tek bir
  başka eserde aynen varsa, işaretin eserinde de tam ifade aranıp bulunmazsa, o yerin kendi işareti sözün ardına konur
  (sayısı `checks.other_work`). Kayıtlı 476 cevapta ağ olmadan denendi: iki yere dokunuyor, biri bu hata, öbürü (RH132) eserin kendi
  aramasıyla elenmesi beklenen, ama gerçek aramayla denenmemiş bir yer. Yani seyrek bir kusur. Düzeltme numarayı
  doğrular, cümledeki "Râzî der ki"yi değiştirmez.

**B23 Altyapı temizliği** (2026-12-23; kullanıcının isteği: "A7'den önce altyapımızda gereksiz ve olmasa da olur şeyler
var mı"). Envanter: canlı servisler ve kurulum dışında kalan kod 50 bin satırın 3.300'ü, çoğu ölçü aracı. Yani silinince
rahatlatacak büyük bir fazlalık yok, yük bitmiş işlerin gündemde yer tutması.
- **Silindi** (son hâlleri `1e8e0d5`): `hadis_kutuphane.py` (HA2 ölçümü), `rivayet_kunye_okuma.py` (E7.2'nin eşik okuması), Yeni
  Asya'nın indiricisi ve ayrıştırıcısı (ham verisi durur), sohbetin kapalı ön araması (S13.19.6), `scripts/gecis.sh`, evdeki
  bilgisayarın servis birimi (`docs/risale-mcp.service`), hesaplı giriş (`Provider`, giriş sayfası, `sign_in`, `AnonymousGate`,
  `--anonymous`). `--public-url` yalnız `--open` ile çalışır. Dört profilin talimatı ve araçları bayt bayt aynı kaldı. Sunucudaki
  `auth.db`'nin eski hesap tablolarına dokunulmaz.
- **Kalması gerekenler:** `books/risaleoku.py`, `rasaelalnour.py`, `kastamonur.py`, `saykal.py`, `mesnevi_arabi.py` bugünkü
  ayrıştırıcılarca kullanılıyor. `hadis_ornek.py` hadisçinin okumasını bekliyor.
- **Taslak hattı:** 25 dosya taşındı, yol satırları dışında bayt bayt aynı. Eski ve yeni kod `data/d1`'in iki ayrı kopyasında
  çalıştırıldı (durum, masa, D5 sayfası, okuma verisi, yayın, raporlar, pano): üretim saati dışında fark yok. İstem belgelerine
  dokunulmadı (özetleri taslakların kaydında). Sunucudaki kopya sıradaki `yayin.sh taslak` ile yeni yere geçer.
- **Kullanım** (2026-12-23): son 7 günde sohbete 68 soru, eklentilere ≈15 bin araç çağrısı (denemeler dahil). Kayıtlı 269 cevapta mod:
  serbest 210, hadis 17, tarama 15, yalnız Risale 5, âyet 1. 30 günde 405 cevabın 15'inde doğrulanamayan alıntı. Özlü cevap
  ortalama 18 sn, ilk metin 10 sn. Okuma platformunda 2 hesap, son 30 günde biri girmiş.
- **A7 için öneri** (kullanıcı "uygun" dedi, plan bu işten sonra yeniden konuşulacak, plan belgesi henüz değişmedi): (1) küçük A7.0,
  (2) ortak aramada iki bilinen kusur: tek eserin ilk sıraları doldurması, iki cümleye bölünen söz, (3) yeniden ölçüm, eşik: doğru yer
  ilk 50'de yoksa kayıp, kayıp %20'yi geçerse büyük bulma hattı, %10'un altında A7 kapanır, arasında en zayıf soru türü, (4) geri
  kalan modüller ihtiyaç doğana kadar bekler.

## Eski fikirler

Konuşulup uygulanmayan, gündemden çıkan fikirler (`PLANLAR.md` › "Fikirler"den taşınır).

### Ortak derlemler (tasarım, uygulanmadı)

Kullanıcının kararıyla eski fikir oldu (2026-12-14). "Fikirler"deki maddesi:

- **Ortak derlemler** (e-Risale, Yeni Asya; "Sonra"dan taşındı, kullanıcının kararı, 2026-11-22): e-Risale kendi MCP
  sunucusunu yazmış, ortak çalışmak istemeyebilir; Yeni Asya'nın ihtiyaçları kullanıcının onlarla konuşmasıyla
  belirlenir.

Tasarım:

CLAUDE.md'den taşındı (2026-11-09), değiştirilmeden.

Aynı altyapı üç ayrı metin derlemine hizmet edecek. Derlem bir profildir; kod tek, metinler ayrıdır:

| Derlem | Metin | Kullanım |
|---|---|---|
| `kisisel` | Bugünkü veri: bütün kaynakların en kapsamlı birleşimi | Yalnızca kullanıcının kendi çalışması; hiçbir ortak sunucuya çıkmaz |
| `erisale` | Yalnızca e-Risale metni (sonra e-Risale'nin resmi verisi) | e-Risale ile iş birliği (kullanıcı e-Risale ekibinde) |
| `yeniasya` | Yalnızca Yeni Asya'nın verdiği izinli PDF'ler; mevcut verinin hiçbiri kullanılmaz | Yeni Asya ile ortak proje; PDF için ayrı ayrıştırıcı |

- Ortak derlemin metni kardeş koleksiyonda durur (`risale/kulliyat-erisale`, `risale/kulliyat-yeniasya`), profili onu seçer. Böylece metinler karışmaz, Kur'ân ve hadis gibi ortak alanlar kopyalanmaz. Kardeş koleksiyonlarda kimlikler paralel olabilir: o gün tekillik kuralı profil başına iner.
- Her derlemin katalogu, kimlikleri ve altın soruları kendinedir. Sunucu derlemi `--profile` ile seçer; sunucu adı, talimatları ve kurulumu ayrıdır. Uzak sunucuya yalnızca o profilin verisi çıkar.
- Ortak olan: ayrıştırıcılar, cümle bölücü, eşleme, arama, atıf denetimi, kontrol arayüzü. Bölme kuralı değişikliği bütün derlemlerin numaralarını etkileyebileceği için altın örnek testleri her derlem için ayrı çalışır.
- Kur'ân katmanının Arapça metni Tanzil şartıyla her derlemde kullanılabilir; Diyanet mealleri yalnızca ticari olmayan kullanım içindir, ortak derlemlere girerse Diyanet'ten izin gerekir.
- Kod ve mantık kullanıcıda kalır; ortaklara hizmet olarak sunulur. Bu, ortaklarla yazılı olarak (mülkiyet, münhasır olmama) netleştirilecek. Yeni Asya PDF'lerinin `kisisel` derleme girmesi onların iznine bağlıdır; varsayılan olarak girmez.
