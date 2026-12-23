# Risale-i Nur MCP — Proje Belgesi

Bu dosya projenin kalıcı bağlamıdır. Her oturumda önce bunu oku. Burada her oturumda gereken durur: amaç, ilkeler,
kapsam, veri modelinin özü, çalışma kuralları ve "ne nerede" göstergeleri. Bir alt sistemin işleyişi kendi modülünün
başındaki açıklamadadır ("ayrıntı `x.py` başında"); adımların geçmişi, ölçümler ve kararların gerekçesi `KAYIT.md`'de,
sıra ve bekleyen işler `PLANLAR.md`'dedir.

## Amaç

Bediüzzaman Said Nursî'nin **bütün eserlerini** (Eski Said eserleri, Risale-i Nur ana ciltleri, Lâhikalar, Tarihçe-i Hayat, mecmualar, Hizbler) yapay zekâ modellerinin **kaynağa bağlı kalarak** kullanabileceği bir MCP sunucusu geliştirmek.

Nihai kullanım hedefleri:
1. Model bir konuda yorum yaptığında, dayandığı yeri **cümle düzeyinde** tam adresiyle göstersin.
2. Bir konunun eserlerde geçtiği yerler listelenebilsin.
3. Farklı bakış açılarıyla yapılan yorumlar da metindeki cümlelere dayansın.

**İki gaye** (kullanıcının koyduğu, 2026-11-19): (1) **Kur'ân'ın sonsuz bir derya olduğunu görmeye ve göstermeye çalışmak.** Taslaklar arası farklar (tenevvü), vecih haritası ve okuma platformu buna hizmet eder; yapay zekânın neyi yapıp neyi yapamadığını dürüstçe göstermek de bunun parçasıdır. (2) **İleride tefsir üzerinde çalışacaklara kaynak ve çekirdek olmak.** Kaynağa bağlılık, kalıcı kimlikler, taslakların ve ölçü verilerinin silinmeden saklanması bunun içindir. İki gaye de "yapay zekânın ürettiği hiçbir şey tefsir diye anılmaz" ilkesinin içindedir.

**Uzun vadeli hedef: tefsir altyapısı** (2026-11-04). Müellifin İşârâtü'l-İ'câz'ı ve Risaleleri ileride bir heyetin yapacağı işe "me'haz" diye göstermesine (`isaratul-icaz/mukaddemat/tenbih/c012`) dayanır. Bizim işimiz tefsir yazmak değildir; o heyetin elinde olacak kaynağa bağlı altyapıyı kurmaktır. Yapay zekânın ürettiği hiçbir şey (taslak, özet, modelin açıklaması) "tefsir" diye anılmaz; müfessirlerin eserleri (Envârü't-Tenzîl) ise gerçek tefsirdir ve öyle anılır (kullanıcının açıklaması). Altyapı hüccet üretmez, kimin neyi hangi kanıtla söylediğini kaydeder. Katkı kapısı ilim ve ihtisasa göre açılır, meşrebe göre değil. Yapı: Kur'ân ortak adrestir, hadis her katmandan bağlanır, Risale-i Nur ve İşârât eksendir (veride değil görünümde: araçların sırası, varsayılanlar, talimat), müfessirlerin eserleri kendi metinlerinin sahibidir. Ölçüt hız değil sağlamlıktır. Plan: `docs/tefsir-altyapi-plani.md`, `docs/tefsir-pilot-degerlendirme.md`. **Okumayla kurulan ve denetlenen bağlar (denetçi, katkı, heyet akışı) ve tercüme programı donduruldu** (2026-11-09): model ilişkiyi metin önündeyken sohbette kuruyor; tercümeyi model damgalı yapar. Güncel yön `PLANLAR.md`.

## Temel ilkeler

- **Her adres veriden gelir, asla tahmin edilmez.** Adres üretemediğimiz metin, adres uydurularak değil, açıkça "adres belirsiz" işaretiyle saklanır.
- **Atıf birimi cümledir.** Paragraflar yalnızca görüntü ve bağlam için tutulur.
  - MCP ↔ model arasında: `Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat › 32. cümle`
  - Model ↔ kullanıcı arasında: `Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat › "Şüphesiz ki bu haşri gösterir…"` (cümlenin ilk kelimeleri)
  - Bir temsil, misal ya da tek bir düşünce aynı bölümde birkaç cümle sürüyorsa ardışık cümleler tek atıfla verilir (en çok 8; paragraf sınırı yok, çünkü paragraflar her yerde anlama göre ayrılmamıştır): `Sözler › Birinci Söz › "Bedevî Arab çöllerinde…" ile başlayan 4 cümle`; MCP ↔ model arasında kimlik `…/c004..c007`, yol `… › 4.–7. cümle`.
- **Risale'de sayfa numarası yoktur.** Risale eserlerinin hiçbir veri dosyasında basılı sayfa bilgisi tutulmaz. Klasik eserlerde (müfessirlerin eserleri, hadis kitapları) asıl adres yine yapısaldır; kaynak verdiyse basılı cilt ve sayfa ikincil bilgi olarak durur (`printed`; kullanıcının kararı). Sayfa kimliğe girmez, tahmin edilmez.
- **Metin tek yerde durur.** Mecmualar (Asâ-yı Mûsâ, Zülfikâr…) ana ciltlerdeki metne işaret eden içindekiler listeleridir; yalnızca mecmuaya özgü parçalar mecmuada saklanır.
- **Kaynak web'dir.** Ham yanıtlar bir kez indirilip diske kaydedilir; ayrıştırma her zaman diskten yapılır.

## Kapsam ve kaynaklar

Eserlerin listesi, kaynağı ve durumu tek yerde: `src/risale_mcp/catalog/` (koleksiyon başına bir dosya). Her eserin aşaması `docs/eserler/` kontrol listelerindedir (`risale-kulliyat.md`; `tefsir.md`, `hadis.md`, `klasik.md` üç bölümlü: (a) eklenenler üretilir, (b) eklenmesi çok iyi olacaklar ve (c) aklımızda bulunsun elle tutulur, işaret satırının altı yeniden üretimde korunur); kökteki `ESERLER.md` alanların dizinidir (`uv run python -m risale_mcp.checklist`, elle düzenlenmez). Külliyatın 73 eserinin hepsi ayrıştırıldı. Yerelde olup sunucuda olmayanların listesi `HUSUSI-VERILER.md` (`uv run python -m risale_mcp.local_only`, `build` sonunda da üretilir, elle düzenlenmez).

Kaynaklar (kim, hangi şartla izin verdi: `docs/izinler.md`, kodda `catalog/permissions.py`; yeni izin oraya yazılır, **yeni kaynak eklenecekse önce izin istenir**):

| Kaynak | Rol | İzin ve notlar |
|---|---|---|
| **erisale.com** | Birincil: ana ciltler, Eski Said eserleri, Asâ-yı Mûsâ, Sikke, Muvazeneler (27 eser) | e-Risale kaynak gösterildiği sürece izin verdi. Biçim `books/erisale.py`, indirme `sources/erisale.py` başında; yalnız okuma sayfaları indirilir. |
| **risaleoku.com** (`risaleoku_app`) | Mecmualar, Nutuk, Makalat ve Âsâr parçaları, Hizbler ve dualar, aslı Arapça eserler, 16 Osmanlıca cilt, Türkçe lügat | Kazanç olmadığı ve kaynak gösterildiği sürece bütün eserlere izin; diğer dillerdeki Risale tercümeleri de dahil (2026-11-23). `uv run python -m risale_mcp.fetch risaleoku [anahtar…]`; biçim `books/risaleoku_app.py`, katalog `sources/risaleoku_app.py` başında; geçiş kaydı `docs/risaleoku-gecis-plani.md`. |
| Keşif Yolculukları Risale-i Nur Eğitim Programı | Ta'likat'ın Türkçesi | Protranslate'in tam tercümesi; "asliyetini korumak ve kaynak belirtmek şartıyla" serbest. |
| **nurpedia.org** (`nurpedia`) | Rumuzat-ı Semaniye'nin metni; hadis işaretleri ve künyeleri | Elindeki her şeye izin verdi. `fetch nurpedia` (metin), `fetch hadis` (hadis sayfaları). |
| Kullanıcının dosyaları (`kullanici`) | Rumuzat'ın tabloları | Rumuzat'ın PDF'i (`data/raw/kullanici/<kitap>/`), kullanıcının kararı ve sorumluluğuyla. |
| OpenITI (`openiti`) | Tefsirler, hadis kitapları, klasik eserler | CC BY-NC-SA 4.0; sabit commit'ten (`sources/openiti.py`). |
| archive.org (`archive_org`) | Elmalılı'nın Hak Dîni Kur'ân Dili | Telifi düşmüş (izin türü `kamu`; kullanıcının kararı, avukat görüşü). |
| tanzil.net | Kur'ân-ı Kerîm | Arapça metin ve Türkiye Diyanet Vakfı meali; metin değiştirilmeden, kaynağı ve bağlantısı belirtilerek, mealler ticari olmayan kullanım için. Diyanet İşleri Başkanlığı meali çıkarıldı (izin vermedi). |

- **Yalnız yerelde (`Work.private`):** Badıllı'nın harekeli Mesnevî'si, Sirâcü'n-Nûr'un Hayrat baskısı (risale.online; Onikinci Şuâ'ya bağlı raporlar başka yerde yok), sonradan yapılmış derlemeler Esasat-ı Nuriye ve Hizmet Rehberi ve Düsturları (derleyicinin ≈28 bin kelimesi var, müellife mal edilmemeli). `build` iki profil kurar: `kisisel` (hepsi) ve `genel` (private'sız); sunucuya yalnız `genel` ve onun vektörleri gider (`embeddings export-public`).
- **Bırakılan kaynaklar:** rasaelalnour.com (Hizmet Vakfı izin vermedi; yalnız yerel harekeli Mesnevî kaldı), kastamonur.com (sonradan izin verdi), Yeni Asya, eski risaleoku sayfaları. Ayrıştırıcıları ve ham verileri karşılaştırma için durur.
- **Osmanlıca (`osmanlica` grubu, dil `os`):** Envar baskısı, Türkçenin tekrarıdır, eşlenmez, kimlikleri paralel değildir (`sozler-osmanlica/011/001`), anlamsal aramaya girmez; hadis ve âyet araçları onları yer saymaz (kural `osmanlica.split`).
- **Fihrist Risalesi** mecmuadır (`fihrist-risalesi`). **Hizb-i Nurî** Zülfikâr'ın hâtimesidir (`hizb-i-nuri`).
- Bir kaynak kitabı birden çok esere bölünebilir (erisale'nin "İlk Dönem Eserleri"; Lemeat Sözler'in, Hakikat Çekirdekleri Mektubat'ın sonu): seçim katalogdaki bölüm slug önekleriyle.

Ham ve ara veri git'e eklenmez. Denetim kararları (`data/links/reviews/`) insan emeğidir, yeniden üretilemez; denetçilerin adları ve kararları açık depoda durmaz (kullanıcının kararı): klasör kendi yerel git deposundadır, uzak kopyası özel depo `fatihebrarinan/risale-mcp-denetim`.

## Alanlar, koleksiyonlar, profiller

Sistem yalnız Risale-i Nur için değildir; hadis, tefsir ve klasik eserler de aynı altyapıya girer. Üç ayrı eksen vardır:

- **Koleksiyon** (`catalog.Collection`): metnin ait olduğu yer; değeri `data/library/` altındaki yoldur: `risale/kulliyat` (eserler ve mecmualar), `risale/ilgili` (külliyat dışı kaynaklar; henüz boş), `tefsir`, `hadis`, `klasik`. Kur'ân `library/kuran/` altında ayrı katmandır, atıf birimi âyettir, eser kaydı tutulmaz.
- **Metnin sahibi** (`catalog.Authority`, `Work.authority`): `muellif`, `derleme`, `baskasi`, `nakil`, `serh`, `modern`; eserin kendi yazarına (`Work.author`) göre okunur, kişiler `translator`, `editor`, `compiler`. Müellifin olmayan metinde araçlar `authority` döndürür, talimat onu müellife mal etmeyi yasaklar. "Üstad dedi ki" diyen hatıra anlatanın aktarmasıdır. Tercüme asıl sahibinin eseri sayılır (`muellif`, `Work.translation`, araçlarda `translation: true`). Şerh gibi eser içi katmanlar ve eserin içindeki tercüme bölümleri ayrıca işaretlidir.
- **Profil** (`profiles.py`): bir sunucunun hangi koleksiyonlardan kurulduğu; `data/dist/<profil>/` altında tek veritabanı ve vektörler (alanlar arası bağlar bir arada sorgulansın diye). `kisisel` hepsi (private dahil), `genel` Risale sunucusu, `hadis`, `tefsir`, `klasik` kendi sunucuları.

**Sunucular ve kapsam** (kullanıcının kararı, 2026-11-04): ana sunucu ya da alt sunucu yoktur. Hiyerarşi veridedir (Kur'ân ortak adres, hadis her yerden bağlanır, Risale eksen); sunucular aynı kütüphanenin eşit, birbirinden bağımsız görünümleridir. Üç katman: kütüphane (`data/library/` ve `data/links/`, tek ve ortak), profil (hangi koleksiyonlar hangi lisansla), sunucu (profil + talimat + araç seti + adres). Kural: **her sunucu kendi alanının metnini taşır; başka alanın metnini kopyalamaz, kimlik ve atıf (`display`) verir; Kur'ân her sunucudadır, çünkü ortak adres odur.** Karşılaştırma ad alanlı kimliklerle (`risale:`, `hadis:`, `tefsir:`, `klasik:`) ve ortak bağ dosyalarıyla yapılır.

| Sunucu | Kendi metni | Öbür alanlardan |
|---|---|---|
| `risale` (`genel`) | Bediüzzaman'ın eserleri | Kur'ân; Risale'den çıkan hadis bağları ve ince hadis araçları |
| `hadis` | Hadis kitapları, dereceler | Kur'ân; rivayetin Risale'deki yerleri (kimlik ve atıf) |
| `tefsir` | Müfessirlerin eserleri | Kur'ân; bir âyette önce Risale'nin bağları (eksen), kimlik ve atıfla |
| `klasik` | Belâgat, kelâm, tasavvuf, siyer, fıkıh eserleri | Kur'ân; Risale'nin eseri andığı yerler (atıfla) |
| `kisisel` (yerel) | Hepsi | — |

Tam deneyim için kullanıcı birden çok eklenti ekler; talimat ve kurulum sayfası bunu söyler. Hepsini tek bağlayıcıda toplayan çatı sunucusu kurulmaz (araç listesi ve talimatlar sulanır, lisanslar karışır).

Kurallar:

- **Kimlikler değişmez, önek almaz** (`sozler/10/…`); eser kimliği katalogda tektir (`catalog/__init__.py` denetler). Bir düzeltme kimliği kaydırırsa **eski kimlik her zaman takma adla çözülür**, Risale'de de (kullanıcının kararı, 2026-12-03): bölümde `aliases` → `node_aliases`, cümle ve parçada `kimlik_esleme` → `sentence_aliases`; eski atıf kırılmaz (ayrıntı `kimlik_esleme.py` başında).
- **İlgili kaynaklar varsayılan aramaya girmez** (günümüz Türkçesiyle yazıldıkları için anlamsal aramada eski dilli asıl metnin önüne geçerler): `search` ve `semantic_search` süzgeçsiz çağrıda yalnız külliyata bakar; `include_related`, `work` ya da `group` verilirse gelir.
- **Yeni ilgili eser** `catalog/ilgili.py`'deki `ilgili()` ile: `authority` zorunlu, müellif olamaz, izin `docs/izinler.md`'ye yazılana kadar `private`.
- **Yeni alan:** kaynağın izni alınır, koleksiyon `Collection`'a, `catalog/` dosyası ve `checklist.COLLECTION_TITLES` eklenir, profil listeler. Birimi cümle değilse (hadis numarası, âyet) bugünkü eser modeline zorlanmaz, kendi katmanını kurar.
- **Müfessirlerin eserleri:** `library/tefsir/` altında, her parça âyet aralığını taşır, Kur'ân metnini kopyalamaz (tek istisna: baskının âyet satırı birimin başında görüntü için durur, cümle sayılmaz, adresi âyetin kendisidir; kullanıcının kararı), baskı kaydı ve lisansıyla gelir. Ortak âyet bağ değildir: ilişki (aynı söz, nakil, aynı görüş, farklı görüş, itiraz) türü, kanıtı ve denetimiyle bağ dosyasına yazılır. Risale bir âyette önce gelir; bu sıralamadır, verinin hükmü değil.

## Teknik tercihler

- Dil: Python 3.11+; ortam ve bağımlılıklar `uv`.
- HTTP: standart kütüphane (`urllib`), `sources/http.py` içindeki nazik istemci (istekler arası bekleme, yeniden deneme).
- Veritabanı: SQLite + FTS5 (kelime araması). Anlamsal arama: Voyage `voyage-context-4` vektörleri ayrı dosyada, benzerlik numpy ile.
- API anahtarları proje klasöründeki `.env`'de (`VOYAGE_API_KEY`, `OPENAI_API_KEY`, sohbetinkiler: `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`; git'e eklenmez, `env.py` okur); yalnız sunucuda geçerli satırlar git dışı `.env.sunucu`'da. Her şey internet sunucusuna taşınacakmış gibi tasarlanır: sunucuda yalnızca numpy, sağlayıcı SDK'sı yok (sohbet hariç).
- MCP: resmi Python SDK'sı (`mcp` paketi). `@modelcontextprotocol/sdk` TypeScript paketidir, kullanmıyoruz.
- Test: `pytest` + MCP Inspector + Claude Code'a `claude mcp add` ile bağlayarak elle deneme.
- Platform: Linux Mint. PDF: PyMuPDF yalnız kullanıcının PDF'leri ve Elmalılı için.

## Klasör yapısı

```
risale-mcp/
├── site/                  # eklentilerin tanıtımı: connect.ayinedar.org (kanonik) ve risalemcp.com, aynı dosyalar; talimat.md, chatgpt-talimat.md, en/
├── site-ayinedar/         # ayinedar.org, çatı: ana sayfa, Yenilikler, Çalışmalar, isarat-usul/, belgeler; Âyinedâr simgeleri
├── tasarim/               # ortak görsel kimlik: ayinedar.css (renk ve yazı tipi değişkenleri), fonts/, simge/ (saydam logo SVG'leri), ornek.html; `risale_mcp.tasarim` üretir, elle düzenlenmez
├── docs/                  # Caddyfile, servis birimleri, izinler.md, plan belgeleri (geçmiş ve ayrıntı), yenilikler/, calismalar/
├── scripts/               # yayin.sh (bütün gönderimler), deploy.sh, sunucu.sh, tefsir-sunucu.sh, taslak-sunucu.sh, site-uret.py, d1-*.py, …
├── packaging/             # chatgpt*/ (OpenAI paketleri), claude-plugin/ (Claude eklentisinin kaynağı)
├── data/                  # git'e eklenmez (README.md hariç, her klasörün işi orada; links/reviews/ ve d1/ kendi depolarında)
│   ├── raw/<kaynak>/      # ham yanıtlar; kullanıcının PDF'leri raw/kullanici/<kitap>/
│   ├── library/           # asıl veri: risale/kulliyat/, tefsir/, hadis/, klasik/, kuran/, lugat/
│   ├── links/             # bağlar: <alan>/<yöntem>.jsonl; reviews/ denetim kaydı
│   ├── dist/<profil>/     # veritabanı ve vectors/ (kisisel/vectors asıl depo, ücretli çıkarılır)
│   ├── manifest/<profil>/ # kabul edilmiş kimlik manifestosu, sürümler, değişiklik raporları (silinmez)
│   ├── interim/           # ara çıktılar ve raporlar (review/ taşınmaz: tarayıcı işaretleri adrese bağlı olabilir)
│   ├── d1/                # taslak hattı (ayrı özel depo)
│   └── auth.db            # kullanım kaydı, hata ayıklama anahtarı (yeniden kurulmaz)
├── src/risale_mcp/
│   ├── catalog/           # model.py, kulliyat.py, ilgili.py, tefsir.py, hadis…, klasik.py, permissions.py, editions.py
│   ├── sources/           # site başına indirici (ham kayıt + doğrulama); openiti.py ortak
│   ├── books/             # kaynak başına ayrıştırıcı, outlines/, telif.json, old_names.json, risale_adlari.json, kimlik_eslemesi/
│   ├── fetch, build, build_db, db, sentences, normalize, quran, arabic_kinds, ayah_links, links*, hadis*, …
│   ├── library.py, server.py, citations.py, auth.py   # araçların veri işi, MCP katmanı, atıf, erişim
│   └── sohbet*.py, kipler.py, dosya.py, …, sohbet_assets/   # sohbet sayfası
├── uygulama/              # telefon uygulaması (S30; Expo, TypeScript): App.tsx, src/, api-v1.schema.json (sözleşme); derleme scripts/uygulama-derle.sh
└── tests/                 # pytest; golden/ altında altın sorular, çağrı setleri, ölçü setleri, cümle örnekleri
```

## Veri modeli

Eserlerin iç yapısı düzensizdir (Söz, Makam, Mebhas, Mesele, Nükte, Hakikat, Esas, Lem'a, İşaret, Remiz, Hâşiye, Zeyl, Mektub, Şuâ…). Bu yüzden **sabit sütunlar yerine esnek bir başlık yolu** kullanılır.

Her eser `Work.book_path` dosyasıdır (`data/library/<koleksiyon>/<eser>.json`; `uv run python -m risale_mcp.build --all`, sonunda veritabanını da kurar, `--no-db` atlar). Biçimin kodu `books/model.py`.

- Üst alanlar: `work`, `title`, `group`, `language` (`tr` | `ar` | `os`), `source`.
- **`outline`**: başlık ağacı, kitap sırasıyla; ilk kayıt eserin kendisidir. `id`, `parent_id`, `title` (basılı başlık), `ref` (`Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat`); isteğe bağlı `subtitle`, `toc_title` (kaynağın içindekilerdeki adı), `type`, `number`, `heading`, `url`, `sources` (mecmuada ana cilt düğümleri), `written` (telif bilgisi, `books/telif.json`'dan; ayrıntı `books/telif.py` başında), `aliases`.
- **`paragraphs`**: görüntü ve bağlam için; hâşiye bağlı olduğu kaydın hemen ardından gelir. `id` (`<düğüm>/p003`), `node_id`, `kind` (`paragraph`, `arabic`, `poem`, `quote`, `signature`, `table`, `hasiye`), `text`, `arabic` (metindeki Arapça parçalar `[{start, end, kind, meal, source}]`), isteğe bağlı `center`, `continued`. Mecmuada ana cilde eşlenmiş paragrafta `text` yoktur, `source` ana ciltteki paragraf kimlikleridir (cümlesi de orada). Hâşiyede `parent_id`, `offset`, `anchor` (bağlı olduğu cümle), kimlik `<paragraf>/h1`; başkasının şerhi hâşiye gibi bağlanır, `commentator` taşır, kimlik `<paragraf>/s1` (araçlarda `commentary_by`).
- **`notes`**: kaynağın editör notları; metne girmez. **`gaps`**: kaynakta bulunamayan bloklar `{node_id, missing_blocks, after, note?}`; metin uydurulmaz.
- **`sentences`**: atıf birimi, kitap sırasıyla: `id` (`sozler/10/on-iki-hakikat/hakikat-09/c032`; hâşiye cümlesi `…/c032/h1/c002`; OpenITI tefsirlerinde parça `…/p012`), `node_id`, `paragraph_id`, `n`, `start`, `end` (paragraf metnindeki konum; `text` bu dilimdir, değiştirilmez), `incipit`, `hash` (SHA-1'in ilk 12 hanesi), `ref`.

**Ayrıştırma:** her kaynağın kuralları kendi ayrıştırıcısının başındadır: `books/erisale.py` (her H1–H6 başlığı düğüm, grup başlıkları da; `TocOnly`, `BookOnly`; numaralı etiket düğüm açar; kimlik: ana birim numara `sozler/10`, numaralı birim `hakikat-09`, numarasız tür `hatime`, öbürleri slug, aynı adlı kardeş `-2`), `books/risaleoku_app.py` (aslı Arapça eserlerin şablonu dahil), `books/nurpedia.py` (Rumuzat), tefsir, hadis ve klasik ayrıştırıcıları. **Mecmuaların eşlenmesi** `books/mecmua.py` başında (5'li kelime dizileri, `keep_unique`, `_fill_between`; oranlar `ESERLER.md`'de).

### Cümle kuralları
Ayrıntı ve kilit `sentences.py`, `tests/test_sentences.py`, `tests/golden/sentences_sozler.json`.
- Numaralar her düğümün **kendi metninde** 1'den başlar; alt düğümler kendi sayımını yapar.
- **Hâşiye cümleleri** kendi içinde numaralanır: `… › 32. cümle › Hâşiye › 2. cümle`; birden çok hâşiye `Hâşiye 1`, `Hâşiye 2`. Şerh ayrı sayılır: `…/c032/s1/c002`, `… › 32. cümle › Şerh › 2. cümle`.
- **Bölme:** cümle `.` `!` `?` `…` `‥` (ve kapanış tırnağı) sonra biter; şart: ardından büyük harf, açılış tırnağı ya da parantezi, Arapça parça, madde numarası ("2. Yâhut") ya da tercümenin köşeli numarası ("[44]Kezâ"). `;` ve `:` bitirmez. Kısaltma, baş harf ve madde numarasından sonra bölünmez ("Hz.", "M. Kemâl", "(İ.G.Z.)", "1."). Tırnak içindeki konuşma da aynı kurala uyar. Şiir düz metin gibi bölünür; tablonun her satırı ve imza bir cümledir.
- **Arapça:** tamamen Arapça blok tek cümledir; cümle içindeki Arapça o cümlede kalır, içinde bölünmez; cümle sonundan sonra gelen Arapça yeni cümle başlatır. Arapça nesirde cümle `.` `؟` `!` sonrasında Arapça harfle başlar. Eser `stops: "*"` taşıyorsa (Badıllı'nın Mesnevî'si) iki yanı boşluklu "*" ardından Arapça harf cümleyi bitirir.
- **`incipit`** o düğümde başka cümleyle karışmayacak kadar uzun (en az 4 kelime).
- **Kayan numaralara karşı:** kurallar testlerle kilitlidir; her cümlenin özeti ve incipit'i saklanır, eski atıflar ve işaretler incipit'ten yeniden bulunur. Kurallar bilerek değişirse `uv run python -m risale_mcp.sentences --golden` ile yenilenir, fark gözden geçirilir; kimlik kayarsa takma ad (yukarıda).

### Dikkat edilecek noktalar
- **Türkçe büyük/küçük harf:** `str.lower()` `İ` ve `I`'yı Türkçe çevirmez; `normalize.py` kullanılır.
- **Yazım işaretleri:** aramada şapkalı ve uzatma işaretli harfler düz harfle eşleşir; kesmeler ve bölünmez tire (U+2011) normalleştirilir.
- **Orijinal metin:** `text` alanı asla değiştirilmez. **Hâşiyeler** ana metinden ayrılır ve geçtikleri cümleye bağlanır.
- **Arapça** korunur ve işaretlenir; kaynağın âyet/hadis/Arapça ayrımı saklanır, meali ve türü verilmemiş Arapça da Arapça parçadır (`arabi`).
- **Mealler nâşirindir.** Âyet ve hadis mealleri (`meal`) Bediüzzaman'ın değil, sonradan nâşirlerin eklediği tercümelerdir, baskıdan baskıya değişir. Araçlarda `publisher_translation` adıyla gider; model anlamı aktarmak için kullanır, müellife mal etmez, metin diye alıntılamaz. Müellifin kendi izahı Arapçanın ardından metnin içindedir ("Yani, …") ve metin olarak atfedilir.
- **Arapça türü ve dayanağı** (`arabic_kinds.py` başında): kaynağın işareti (`kind_source = kaynak`) değiştirilmez; `build_db` her parçayı oradan geçirir (JSON'lar değişmez). Dayanaklar `kuran`, `meal`, `kaynakca`, `erisale`, `paralel` (aslı Arapça eserde Türkçenin paralel yerindeki nâşir işareti; yeni parça açar), `baglam` (yalnız yanındaki söz: hadis adayı, araçta `kind_unverified`). Parçanın yalnız bir kısmı âyetse parça `arabi`, âyet `ayah_quotes`'tadır.

## Veritabanı

`uv run python -m risale_mcp.build_db [--profile genel]` profilin koleksiyonlarındaki JSON'lardan `data/dist/<profil>/risale.db`'yi her seferinde sıfırdan, geçici dosyada kurar; sayılar JSON'larla tutmazsa yazılmaz. Asıl kaynak JSON'lardır, veritabanı elle düzenlenmez. Şema `db.py`'de, kurulum kuralları (âyet denetimi, bağlar) `build_db.py` başında; hadis sunucusunun veritabanı ayrıdır (`hadis_db.py`).

- **Kimlikler:** `id` JSON'daki kalıcı kimliktir; `seq` yalnız o veritabanında geçerli, okuma sırasını verir.
- **Normalizasyon:** dizin ve sorgu `normalize.search_words` biçimindedir: şapka, çengel (ş/s, ç/c, ğ/g, ö/o, ü/u), Arapça hareke, kesme ve tatvil yok sayılır; **ı = i**. Biçim değişirse `db.NORMALIZATION` artırılır.
- **Sorgu dili** (`search.py`): kelimeler (hepsi geçmeli), `"tam ifade"`, `haşr*`, `OR`, `-kelime` / `NOT`, `NEAR(a b, 5)`. Sıralama BM25.
- **Mecmualar:** ana cilde eşlenen paragrafların cümlesi yoktur; aynı cümle aramada iki kez çıkmaz.
- **Kimlik manifestosu** (`manifest.py`): her kurulum cümle kimliklerini ve özetlerini `data/manifest/<profil>/accepted.json.gz` ile karşılaştırır; silinen ya da metni değişen cümle, silinen bölüm kurulumu durdurur (rapor `changes/`, kasıtlıysa `--accept-id-changes` ve eşleme). `manifest release` sürüm etiketi verir, `cite` `corpus_version` taşır.

## Kur'ân katmanı

Kur'ân-ı Kerîm ayrı katmandır; atıf birimi âyettir ("Bakara Sûresi, 2:255", `›` olmadan). Ayrıntı `quran.py` başında; Türk hattı `kuran_turk.py`.

```
uv run python -m risale_mcp.fetch quran   # tanzil.net'ten ham veri (bir kez)
uv run python -m risale_mcp.quran         # data/raw/tanzil -> data/library/kuran/quran.json
uv run python -m risale_mcp.build_db      # Kur'ân tabloları, âyet denetimi ve eşleme; rapor data/interim/quran/ayah_check.md
```

- **Metin:** kullanıcıya her zaman harekeli metin gösterilir (kullanıcının isteği: harekesiz okuyamıyor). Araçlar ve eşleme Tanzil'e dayanır (Medine hattı); masada, okuma platformunda ve sohbette varsayılan görüntü Türk hattıdır (risaleoku'nun Kur'ân'ı, Tanzil'le denetlenmiş; kullanıcının kararı).
- **Meal:** Türkiye Diyanet Vakfı. Üç meal türü karıştırılmaz: müellifin "Yani" izahı (metin), nâşirin meali (`publisher_translation`), Vakıf meali (`get_ayah`).
- **Kaynağın âyetleri denetlenir** (`exact`, `near`, `iktibas`, `dizgi_suphesi`, `empty`). **Kur'ân esastır, müellifin sözü değiştirilmez** (kullanıcının kararı): yanlış numara ve eksik aralık `arabic_kinds.AYAH_FIXES`'te düzeltilir (metin değil adres); dizgi şüphesi kullanıcıya gösterilmeden metne uygulanmaz, araç `check` ile uyarır (`docs/ayet-duzeltmeleri.md`).

## Hadis katmanı

Risale'deki hadisler rivayetlerle eşlenir; ayrıntı `hadis.py` başında, plan ve geçmiş `docs/hadis-plani.md`, `docs/hadis-kitaplari-plani.md`, `docs/kaynakca-plani.md`.

```
uv run python -m risale_mcp.fetch hadis    # data/raw/{sanadset,hadith_api,nurpedia}, OpenITI kitapları
uv run python -m risale_mcp.hadis          # parçalar -> data/library/hadis/matches.json
uv run python -m risale_mcp.build_db       # her profil için
uv run python -m risale_mcp.hadis_eval run <ad>  # ölçüm; donmuş kontrol tests/golden/hadis_control.json
```

- **Hüküm verilmez, kanıt gösterilir** (kullanıcının kararı: hadis âlimi değil, örneklem elle denetlenmedi). Kaynağın işareti değişmez. `arabic.hadith_support` geçiş başınadır (`found`, `partly_found`, `located_chapter`, `read_chapter`, `cited`, `phrase_found`, `marked`, `unsupported`); `found` en az 5 kelime ister. "Bulunamadı" hadis değildir demek değildir: müellif hadisi çoğu yerde kendi ifadesiyle yazar.
- **Derece** yalnız kaynağın verdiği, âlimin adıyla; Elbânî, Zübeyr Ali Zâî ve Salim el-Hilâlî'nin dereceleri alınmaz (kullanıcının kararı, 2026-12-02); model "sahih" diye hüküm vermez. Mevzu ve zayıf rivayet derleyen kitapta bulunmak "sağlam" demek değildir.
- **Kaynakçanın hadis satırı** notsuz, "lafız farkıyla bulundu", "okumayla bulundu" ya da "doğrulanmadı" der (kullanıcının kararı; kural `hadis.py` başında).
- **Model okumaları yalnız yerelde** (`kisisel` profil): hadisçi görmeden genel sunucuya çıkmaz.
- **Bağlar** (`links.py`, `data/links/<alan>/<yöntem>.jsonl`; doğrulama `uv run python -m risale_mcp.links check`): üç cins kalıcıdır (lafız `quote`, ilişki `relation`, gönderme `reference`; kullanıcı onayladı), alan çifti yeni cins açmaz; hadis bağlarının hepsi lafız bağıdır. Âyet alıntısı, âyet ilişkileri ve eski adlar her kurulumda hesaplanır.
- **Hadis kütüphanesi ve sunucusu:** Kütüb-i Sitte ve Muvatta `hadis_kutub.py`, öbür kitaplar `hadis_openiti.py`; Risale'nin hadisleri yalnız kütüphaneyle eşlenir (HA2). Veritabanı `hadis_db.py` → `data/dist/hadis/hadis.db` (`build_db --profile hadis` reddeder). Kimlik baskının numarası (`musned/14870`, tekrar `-2`, numarasız kitapta sıra `sifa/s00007`). Rivayet künyeleri (lafzı ortak rivayetler, "aynı hadis" hükmü değil): senet ayırma `hadis_senet.py`, künye `rivayet_kunye.py`; **`kunye/N` kimlikleri kalıcıdır**, kayıt `books/kunye_kayit.json.gz` depoda ve yeniden üretilemez, yalnız kabul edilen kurulum `--kayit` ile yazar.

## Âyet ilişkileri

Risale'nin bir yerinin bir âyetle kurduğu bağ (`ayah_links`); `build_db` kurallarla çıkarır, kurallar ve gözden geçirme düzeni `ayah_links.py` başında (`uv run python -m risale_mcp.ayah_links` → `data/interim/ayah_links/`). Türler `isaret`, `acilis`, `izah`, `dayanak`, `risale`; bölüm kapsamlılar ve `izah` güçlü, öbürleri zayıf (zayıf ilişki yalnız bir cümlenin âyete atfıdır, bölümün konusu gibi sunulmaz). **Bu bağlar "tefsir" diye anılmaz** (kullanıcının kararı): bir yerin bir âyetin tefsiri olduğu bir hükümdür, kural ise yalnız metnin âyetle kurduğu bağı bulur. Kullanıcının örneklem kararları denetim kaydında kilitlidir (`link_reviews check`).

## Aslı Arapça eserler

Bediüzzaman'ın Arapça yazdığı eserlerin hem aslı hem Türkçesi tutulur; ikisi ayrı eserdir, bölüm kimlikleri paraleldir (`isaratul-icaz-arabi/sure-i-bakara/6` ↔ `isaratul-icaz/sure-i-bakara/6`). Şablon ve baskı farkları `books/risaleoku_app.py` başında.

| Eser | Arapça (risaleoku, şablonlu) | Türkçe |
|---|---|---|
| el-Mesnevî el-Arabî | `el-mesnevi-el-arabi` (İhsan Kasım baskısı; harekeli Badıllı baskısı yalnız yerelde) | `mesnevi-i-nuriye` (erisale) |
| İşaratü'l-İ'caz | `isaratul-icaz-arabi` | `isaratul-icaz` (erisale, Abdülmecid Nursî tercümesi) |
| Kızıl İcaz | `kizil-icaz-arabi` | yok (model tercümesi damgalı yeter, 2026-11-12) |
| Ta'likat | `talikat-arabi` | `talikat` (Keşif, Protranslate tercümesi) |
| Hutbe-i Şamiye | `hutbe-i-samiye-arabi` (İhsan Kasım'ın Türkçeden tercümesi) | `hutbe-i-samiye` (erisale) |

Eserin her katmanı müellifin değildir: tercüme bölümleri, Kızıl İcaz'daki Süllem beyitleri (`quote`) ve `commentary_by` taşıyan Abdülmecid şerhi ("› Şerh ›") müellife mal edilmez; talimat bunu söyler.

**Rumuzat-ı Semaniye:** metin nurpedia.org'dan, Yedinci Remz'in tabloları kullanıcının PDF'inden (kullanıcının kararı ve sorumluluğuyla); eski kimlikler korunur, yeri değişen bölümler takma addır. Kurallar `books/nurpedia.py` ve `books/nurpedia_html.py` başında.

## Anlamsal arama

Kelime araması metindeki kelimelere bağlıdır ("ümitsizlik" diye sorulunca "ye's" bulunmaz); anlamsal arama cümlelerin anlamca yakınlığına bakar. İki arama ayrı araçtır (`search`, `semantic_search`); birleştirmek (RRF) değerlendirmede sonucu bozdu. Ayrıntı `embeddings.py` ve `semantic.py` başında.

```
uv run python -m risale_mcp.embeddings build voyage-context-4    # eksik vektörleri çıkar (yalnız değişen metin; ücretli)
uv run python -m risale_mcp.embeddings status                    # depolar ve eksikler
uv run python -m risale_mcp.search_eval run words server sections  # değerlendirme (tests/golden/semantic_queries.json)
```

- Model bağlamlıdır: bir bölümün cümleleri birlikte gönderilir. Vektörün anahtarı metinden gelir (bölüm metninin özeti + cümlenin sırası): ayrıştırma bir bölümü değiştirirse yalnız onunki yeniden çıkarılır; `build` sonunda eksik sayısını bildirir. Vektörü olmayan cümle aranmaz (`unindexed_sentences`).
- Sorgunun vektörü her aramada Voyage'dan alınır; anahtar ya da vektör yoksa araç açıklamalı hata verir, kelime aramasına yönlendirir.
- Sunucunun belleği (B12): dizin cümle başına yalnız numpy dizileri tutar, kimlikleri isabet için veritabanından okur; kurulurken metin biriktirilmez. Süreç tefsirde ≈670 MB, klasikte ≈340, genelde ≈250. Sonucu değiştirmemesi gereken bir değişikliğin ölçüsü `tool_snapshot` (her profilde) ve `search_eval`'dir.

## Taksimat kontrol arayüzü

Ayrıştırılan başlık ağacını, metni ve cümle bölmesini elle kontrol etmek içindir: `uv run python -m risale_mcp.review_ui [eser…]`, `xdg-open data/interim/review/index.html`. Sunucusuz; işaretler tarayıcıda, dışa aktarılan `risale-kontrol-notlari.json` ayrıştırma düzeltmelerinin girdisidir. Ayrıntı `review_ui.py` başında.

## MCP sunucusu

`src/risale_mcp/server.py` (resmi SDK 2.x, `MCPServer`). Veritabanı işleri `library.py`'dedir; sunucu yalnız araç, kaynak ve hazır komut katmanıdır. Sunucunun adı `risale`, adresleri `risale://…`. **Sunucu talimatları `server.py`'nin başındadır; asıl kuralları oradan oku** (atıf, alıntı bloğu, kaynakça, metin ve yorum ayrımı, âyet, meal ve hadis katmanları; `TEFSIR_INSTRUCTIONS`, `HADIS_INSTRUCTIONS`, `KLASIK_INSTRUCTIONS`).

```
uv run risale-mcp                                       # stdio (Claude Desktop / Claude Code başlatır)
uv run risale-mcp --transport streamable-http --no-auth # yerel HTTP 127.0.0.1:8000/mcp (yalnız bu bilgisayar)
uv run risale-mcp --transport streamable-http --public-url https://<…> --open --profile genel   # açık kip (genel sunucu)
npx @modelcontextprotocol/inspector uv run risale-mcp   # MCP Inspector
```

Claude Desktop (`claude_desktop_config.json`; Linux'ta `~/.config/Claude/`):
```json
{"mcpServers": {"risale": {"command": "/home/fatih/.local/bin/uv",
  "args": ["--directory", "/home/fatih/Belgeler/Coding/Projects/risale-mcp", "run", "risale-mcp"]}}}
```

- **Dil:** modelin okuduğu her şey (talimatlar, araç ve parametre açıklamaları, hazır komutlar, hata iletileri) İngilizcedir; model kullanıcıya onun dilinde cevap verir. Kod açıklamaları Türkçe.
- **Sonuçlar** sıkıştırılmış JSON metnidir; yapılandırılmış çıktı kapalı. Bütün araçlar salt okunur. Veritabanı yenilenince sunucu yeniden başlatılmadan bir sonraki çağrıda yeni dosyayı açar.
- **Hatalar:** düzeltilebilir hatalar modele açıklamalı ileti olarak gider (`ToolError`). Sessiz boş sonuç verilmez: bölüm kimliği verilen arama, yanlış eser ya da kitap kimliği (en yakın kimlik söylenir), başka kütüphanenin kimliği (o kütüphane söylenir), paragraf ya da aşan cümle kimliği iletide düzeltmesini söyler; sonuçsuz arama ipucu verir.
- **Sonuç sınırı:** bir araç sonucu 40 bin karakteri aşmaz (`read_section` sayfası, `find_ayah`, `get_outline` derinliği düşer, `get_passage`, `read_chapter`, `get_parallels`; not devamını söyler). Sınır `tests/test_sonuc_siniri.py`'de; kaynaklar (`risale://…`) kesilmez.
- **İç araçlar** (`server.INTERNAL_TOOLS`: `count_places`, `get_lemma`, `read_on`) hiçbir araç listesinde görünmez; yalnız sohbetin iç erişim adresinden ya da süreç içinde çağrılır. Eklentilerde açılmaz (kullanıcının kararı, 2026-12-23; `KAYIT.md` › A5.6).
- **Kaynakça** (kullanıcının kararı): kısa ya da uzun her cevapta alıntı sonunda "[1]" ve sonda "Kaynaklar"; metnin içinde atıf yolu yazılmaz. `cite` taslak almaz, kimlik ve alıntı alır (cevabın tamamını araca yazdırmak cevabı 3–4 kez yazdırıyordu); kaynak adı izinlerin şartıdır (`permissions.SOURCE_LABELS`). Birden çok bağdaştırıcı kullanılırsa `cite` `first` ile tek Kaynaklar listesi.
- **Atıf denetimi** `citations.py` başında (`cite` kimlikten atıf kurar; altın soru raporu yazılmış cevaptaki atıfları denetler: `ok`, `quote_not_found`, `range_too_long`…).
- **Kaynaklar** `risale://works`, `risale://outline/{work}`, `risale://text/{+section}`; **hazır komutlar** `topic_survey`, `text_and_commentary`, `discuss`, `self_test`, `lesson_plan`.

| Araç | İşi |
|---|---|
| `list_works(group?)` | Eserler, kimlikleri, grupları, boyutları, telif bilgisi; metni bulunamayanlar `available: false` |
| `get_outline(section, depth=2)` | Başlık ağacı, alt ağacın cümle sayısı, telif bilgisi; kökte bölüm künyesi (`profile`) |
| `read_section(section, cursor?, max_words=1500)` | Bölümü alt bölümleriyle okur: başlıklar (`linked_verses`), cümle kimlikleri ve metin, hâşiyeler, âyet/hadis meal ve kaynağı, eksikler, göndermeler (`points_to`), okunan pay (`coverage`); `next_cursor` ile sürer; mecmuada ana cildin cümleleri (`canonical`); eski adlı bölümde `text_elsewhere` |
| `get_passage(id, context=0)` | Cümle ya da aralık (`…/c010..c015`), `ref`, `incipit`, hâşiyeler, âyet mealleri, en çok 8 cümlede `cite_as` |
| `search(query, work?, group?, limit, offset, include_related)` | Cümle araması; toplam, eser başına sayı, eşleşen başlıklar, risale adları (`named_sections`) |
| `find_sentence(incipit, scope?)` | İlk kelimelerden cümle |
| `find_ayah(sura, ayah?)` | Âyetin eserlerde geçtiği cümleler (`via: source` / `text`, `check`); tek âyette âyetin kendisi ve bağ kuran yerler (`links`, güçlüler önce; denetlenmişse `reviews`) |
| `get_ayah(sura, ayah, end?, context=0)` | Âyet ya da aralık (en çok 30): harekeli metin, Vakıf meali (`covers_verses`), `ref`, eserlerde geçişi ve bağları |
| `find_hadith(text)`, `get_hadith(id)` | Hadisin eserlerdeki yerleri, dayanağı ve rivayetleri; rivayetin metni, dereceler, kaynak, Risale'de bağlı cümleler |
| `lookup_word(words)` | Eski kelimenin risaleoku.com lügatındaki maddesi; lügat nâşirindir, metin gibi alıntılanmaz, Kaynaklar'a konmaz (`lugat.py` başında) |
| `semantic_search(query, …)` | Anlamca en yakın cümleler ve konunun yoğunlaştığı bölümler (`sections`) |
| `cite(sources)` | Cevaptan önce bir kez: kimlikler ve alıntılanan sözler → tam atıf, sorunlar ve "Kaynaklar" listesi (alıntıdaki âyet ve hadis künyeleri girintili satırlarla) |

Risale adları dizini `books/risale_adlari.json` ("İhlâs Risalesi" → `lemalar/20`, `lemalar/21`; her kayıt kanıtıyla), bölüm notları `books/bolum_notlari.json` (kanıtlı; metinde duran bilgi girmez).

### Uzaktan erişim ve sunucular

Ayrıntı `auth.py` başında; makineler ve alan adları `KAYIT.md` › S13.15, S13.22.

- **Genel sunucular açık kipte çalışır** (`--open`; OAuth kullanıcının kararıyla askıda, kodu ve testleri yerinde): herkes hesapsız ve sınırlıdır (sınır adres başına değil toplam). Hata ayıklama için sunucu başına gizli adres (`scripts/sunucu.sh auth debug-url --new`; o adresin istekleri girdileriyle 7 gün kaydedilir).
- **Kullanım kaydı:** her MCP isteği zaman, araç, süre ve hata türüyle 90 gün tutulur; **parametreler ve IP kaydedilmez** (dizin politikası; kullanıcının kararı). Gizlilik politikası (`site/gizlilik.html`) bunları söyler; değişirse orası da değişir.
- **Dört eklenti:** `risale` (`mcp.risalemcp.com/mcp`) ve `hadis` (`hadis.risalemcp.com/mcp`) ana makinede (Hetzner, `scripts/sunucu.sh`); `tefsir` ve `klasik` (`tefsir.`, `klasik.risalemcp.com/mcp`) tefsir makinesinde (`scripts/tefsir-sunucu.sh`, `PROFIL=klasik`). Her biri kendi alt alan adında; sunucu başlıkları "Risale-i Nur Library", "Hadith Library", "Tafsir Library", "Classical Islamic Library" (`server.RISALE_TITLE`, `VARIANTS`). Alan adları Cloudflare'de "DNS only" (proxy uzun MCP bağlantılarını keser); Caddy sunar (`docs/Caddyfile`). `data/auth.db`'nin asıl kopyası sunucudadır, deploy ona dokunmaz.
- **Deploy'dan önce araç çıktısı kaydı** (kullanıcının kuralı): `deploy.sh` veri gidecekse `manifest release`, sonra `tool_snapshot record aday-<zaman>` ve son `yayin-*` kaydıyla `compare` yapar; **beklenmeyen fark varsa hiçbir şey gönderilmez**. Beklenen fark `DEPLOY_EXPECT`, `HADIS_EXPECT`, `TEFSIR_EXPECT` ile bildirilir; beklenmeyen fark kullanıcıya gösterilmeden beklenen sayılmaz. İstisna `--sohbet` (yalnız sohbetin dosyaları, kayıt alınmaz; sohbet dışında çalışan kod değiştiyse betik durur ve `--code` ister).
- **Âyinedâr:** projelerin çatısı `ayinedar.org`; alt alan adları `chat.` (sohbet), `read.` (okuma platformu), `lab.` (ar-ge masası), `connect.` (eklentilerin tanıtımı). Tanıtımın ölçüsü "eserlerin ne dediğini yansıtır"dır: "Kur'ân'ın âyinedârı" denmez (eserlerde Risale-i Nur'a verilen vasıf yapay zekâya verilmez), "marka" denmez; iç proje adı eser ya da bölüm adıyla çakışmaz, müellife ya da eserine verilmiş bir vasıf değildir (kullanıcının kararları).
- **Tanıtım siteleri:** `site/` (eklentiler; risalemcp.com dizin başvurularındaki adresler için kalır) ve `site-ayinedar/` (çatı: Yenilikler, Çalışmalar). Üretilen parçalar, yazı akışı (taslak → önizleme → `yayinla`, zamanlı yayın) `scripts/site-uret.py` başında; yazılar `docs/yenilikler-kilavuzu.md`'ye göre (kullanıcıya "siz", sade, "eklenti" denir). **Yazılar önce taslaktır**, kullanıcı okumadan yayımlanmaz. Sitedeki örnek cevaplar claude.ai'den ya da sohbetten alındığı hâliyledir, **kısaltılmaz ve düzeltilmez**; alıntıları veritabanıyla denetlenir. Dışarıya istek yok (yazı tipi Google Fonts'tan yüklenmez). CSS ya da JS değişince `?v=N` (`site-uret.py` `ASSET_VERSION`) artırılır. Proje talimatları `site/talimat.md`, `site/chatgpt-talimat.md` ve `en/` karşılıkları (dört eklentiyi anar). Kurulum ekran görüntülerinin asılları kişisel bilgi taşıyabilir, siteye `scripts/ekran-goruntuleri.py` ile bulanıklaştırılarak konur.
- **Sabah kullanım raporu** (S29): ana makinedeki zamanlayıcı (`docs/risale-rapor.timer`) her sabah 08.00'de dünün ve
  son 7 günün sayılarını kullanıcıya e-postayla gönderir; kullanıcının hesapları ayrı sayılır, soru ve cevap girmez.
  Tefsir makinesinin sayıları `/kullanim/<anahtar>`'dan (`rapor` adlı iç erişim anahtarı). Ayrıntı
  `kullanim_raporu.py` başında; elle `scripts/sunucu.sh rapor [--gonder]`.
- **Dizin başvuruları** ve durumları: `docs/s4-dizin-basvurulari.md`, `PLANLAR.md` › S4. Yayıncı adı "Nur Hadimleri". Simge: Claude bağlayıcının simgesini Google'ın servisinden kök alan adıyla alır (`scripts/ikon.sh`; ayrıntı betiğin başında).
- **Claude eklentisi (plugin):** herkese açık depo `fatihebrarinan/risale-library-plugin` (dört bağdaştırıcının adresi ve İngilizce skill'ler; metin yok). Kaynakları `packaging/claude-plugin/`; ana skill'in kaynağı `packaging/claude-plugin/instructions.md`'dir (sitenin talimatları eklentiyi etkilemez; eklentiye geçmesi istenen talimat değişikliği bu dosyaya elle taşınır). `python3 scripts/claude-plugin.py build | check | zip | dene` (ayrıntı betiğin başında); yeni sürüm dizinde yeniden taranır.
- **ChatGPT:** ücretsiz hesapta da elle eklenir (`Kimlik doğrulama yok`); talimatı ve araç tanımlarını önbelleğe alır: değişince kullanıcı bağdaştırıcıyı yeniler. Web aramasına kaçabildiği ve kaynakça satırlarını kendisi yazabildiği için kurallar talimatta ve `citations.CITE_NOTE`'ta.

## Uçtan uca deneme

Linux'ta Claude Desktop olmadığı için MCP istemcisi olarak Claude Code kullanılır (ayrıntı `golden.py` başında):

1. **Araç düzeyi:** `npx @modelcontextprotocol/inspector uv run risale-mcp`.
2. **Elle sohbet:** `uv run python -m risale_mcp.golden sandbox ~/risale-deneme [--servers risale,hadis,tefsir --risale-profile genel]`, sonra `cd ~/risale-deneme && claude`. Klasör proje dışındadır (Claude Code üst klasörlerdeki `CLAUDE.md`'yi okur); yalnız bu sunucular açık.
3. **Altın sorular:** `uv run python -m risale_mcp.golden run A1 B7 … [--servers …]` (ya da `--all`): her soru `claude -p` ile geçici, boş klasörde, yerleşik araçlar kapalı, yalnız bu sunucularla sorulur (`--bare` kullanılmaz: OAuth'u kapatır). Rapor `data/interim/golden/<zaman>/report.md`: atıflar veritabanında aranır, beklenen bölümün okunup okunmadığı ve araç kullanımı sayılır; metin–yorum ayrımı ve özetin doğruluğu elle değerlendirilir. Hız ve maliyet karşılaştırması için 7 soru: B7 B8 C11 D16 E19 K3 K5.

**Araç çıktısı kaydı:** `uv run python -m risale_mcp.tool_snapshot record <ad> [--profile tefsir|hadis|klasik]` sabit çağrı setini (`tests/golden/tool_calls*.json`; talimat ve araç şemaları dahil) kaydeder, `compare <önceki> <sonraki> [--expect araç…]` fark verir; beklenmeyen farkta çıkış kodu 1.

**Okuma turları (B16):** her turda 5 yeni soru (`tests/golden/b16_turlar.json`, `tur: N`), iki yoldan: eklenti `uv run python scripts/b16-sor.py N [--soru <kimlik>]`, sohbet `SOHBET_GENEL=1 uv run --extra sohbet python -m risale_mcp.sohbet olc <kimlikler> --set tests/golden/b16_turlar.json --kutuphane tefsir,hadis,klasik --kip otomatik`. Dosyalar `data/interim/b16/tur-NN/`. Gece turları (kullanıcının kararı): tek çatal ardı ardına, düzeltmeler `gece-<tarih>` dalında, yayın ve push yok, kullanıcının kararını isteyen `data/interim/b16/gece-<tarih>/kararlar.md`'ye; yalnız 5 saatlik pencere dolarsa beklenir; sabah kullanıcı durdurur.

Sunucu kapatılacaksa önce kullanıcıya hatırlatılır.

## Çalışma kuralları

- Aşamaları sırayla yap. Her aşamanın sonunda **dur**, bulguları özetle ve onay bekle.
- Ayrıştırma kurallarını tahmine dayanarak yazma. Önce kaynağın ham verisini incele, örnekleri göster.
- Her aşamada kullanıcının elle doğrulayabileceği bir çıktı üret (örnek JSON, başlık ağacı, sayım tablosu).
- Belirsiz durumlarda en makul varsayımı yap, ama bunu açıkça belirt.
- Kaynak sitelere nazik davran: isteklerin arasında bekle, ham yanıtı kaydet, aynı sayfayı ikinci kez indirme.
- Kod tanımlayıcıları İngilizce, açıklamalar ve kullanıcıyla iletişim Türkçe. Okuyucuya giden Türkçe metinde noktalı virgül yok (kullanıcının kararı).
- Bir alt sistemin işleyişi değişirse kendi modülünün başındaki açıklama güncellenir; buraya yalnız kalıcı bağlam girer.
- **Taslak hattının uzun işleri (model çağrısı içeren her iş) `scripts/d1-arka.sh baslat <ad> …` ile başlatılır**, Claude Code'un arka plan işi (`run_in_background`) olarak değil (kullanıcının kararı, 2026-11-19): terminal ya da oturum kapansa da sürer. Haber almak için hemen ardından `scripts/d1-arka.sh bekle <ad>` Claude Code'un arka plan işi olarak çalıştırılır; iş bitince bildirim gelir (masaüstüne de düşer). Çok adımlı iş bir dosyaya yazılıp (`data/interim/d1-isler/<ad>.sh`) `bash` ile verilir; iş bitince `data/d1` kendiliğinden commit ve push edilir. Kesintiden sonra `d1-arka.sh yeniden <ad>` (adımlar biteni atlar; taslak yazdırma `--yoksa` ile). Süreç durdurmak için `pkill -f` kullanılmaz (kendi komut satırını eşleştirir); `d1-arka.sh durdur <ad>`. Yeni oturumda önce `scripts/d1-arka.sh liste`: süren ya da biten iş var mı. Bütün `claude -p` çağrıları `d1-prova.claude_p`'den geçer (5 saatlik pencere doluysa bekler; yoklama `d1-prova.limit_probe`).
- **Deploy yalnız `scripts/yayin.sh` ile** (B17, 2026-12-02; birden çok oturum aynı anda çalışıyor): ortak kilit
  (`data/logs/yayin/`), yalnız master'ın commit'i gider (ayrı yayın ağacı `.claude/yayin-agaci`; commit edilmemiş
  değişiklik gitmez, worktree dalı önce master'a alınır), sunucuda yayındaki commit `.yayin-kod`/`.yayin-site`'ta,
  master'da olmayan yayındaysa durur. Hedefler ve adımlar `.claude/skills/yayin/SKILL.md`; önce `scripts/yayin.sh
  durum`. `deploy.sh`, `tefsir-sunucu.sh gonder`, `taslak-sunucu.sh gonder` doğrudan çalışmaz (acil: `YAYIN_ELLE=1`,
  yalnız kullanıcı isterse). Kilit elle açılmaz.
- **Oturum düzeni: bir oturum, bir iş** (kullanıcının kararı, 2026-12-05; "main ve çatallar" düzeni bırakıldı):
  kullanıcı bir işi tek oturumla konuşur; oturum işi kendisi yapar (kendi worktree'sinde ya da kullanıcı isterse ana
  kopyada), commit eder, kendi işinin `PLANLAR.md` ve `KAYIT.md` satırlarını kendisi yazar, dalını kullanıcının
  onayıyla master'a alır ve `scripts/yayin.sh` ile gönderir. Dalı master'a alınınca kendi worktree'sini ve dalını
  siler. Karşılaştırma için kopya alırsa adı `-eski` ya da `-once` ile biter, iş kapanınca silinir. Birikim
  `python3 scripts/temizlik.py` ile görülür (rapor, `sil`; neyin silinebildiği betiğin başında), `yayin.sh durum` tek
  satırla gösterir. Aynı anda başka oturumlar da çalışıyorsa bu dosyalarda
  yalnız kendi satırlarına dokunur, yazmadan önce master'ın son hâlini alır.
  - Yeni iş kimliği almadan önce master'daki `PLANLAR.md`'nin "Son verilen kimlikler" satırına bakılır, kimlik
    alınınca o satır hemen commit edilir (iki oturum aynı kimliği almasın). Paralel gidenler farklı dosyalara dokunan
    kod işleridir. Aynı veriyi üreten işler (aynı profilde `build`, `build_db`, vektör çıkarma, `tool_snapshot`
    kaydı) sırayla: `data/` git dışıdır, bütün worktree'lerde ortaktır; başka bir işle paralel giden işin tarifinde
    "dokunma" listesi olur. `git stash` kullanılmaz, ana depoya push kullanıcıdadır.
  - **Yardımcı çatal** (kullanıcının kararı, 2026-12-05): işin uzun ama karar istemeyen parçasını (testlerin tamamı,
    altın sorular, geniş tarama, bağımsız küçük bir düzeltme) oturum kendisi arka planda bir çatala verebilir
    (Agent, `subagent_type: "fork"`; dosya değiştirecekse `isolation: "worktree"`); kullanıcı oturumla konuşmayı
    sürdürür, sonucu oturum kısaca özetler. Çatal karar vermez, `PLANLAR.md`/`KAYIT.md`/`CLAUDE.md` yazmaz, yayın
    yapmaz; dalını oturum kendi dalına alır, çatalın worktree'si iş bitince silinir. Kullanıcıya çatal yönetimi
    düşmez. İkinci bir iş için ikinci oturum açılırsa o oturum kendi worktree'sinde çalışır.
- **`data/d1` her adımın sonunda commit ve push edilir** (kullanıcının kararı, 2026-11-19): kendi git deposudur, uzak kopyası özel depo `fatihebrarinan/risale-mcp-taslak`; taslaklar, envanterler ve okumalar yeniden üretilemez. `git -C data/d1 add -A && git -C data/d1 commit -m "…" && git -C data/d1 push`. Sormadan yapılır; ana depoya push kullanıcıdadır.

## Ne nerede

Alt sistemler; her birinin işleyişi, ayarları ve kuralları belirtilen modülün başındadır.

- **Kütüphanenin kalıcı parçaları:** eserin yazarı ve baskısı `catalog/model.py`, `catalog/editions.py`; izin kapısı `catalog/permissions.py` (genel profil izni kayıtlı olmayan kaynaktan eser kurmaz); hariç tutulan yazarlar `catalog/excluded.py`. Bağlar `links.py`, denetim kaydı `link_reviews.py` (denetçi araçlarda sabit numarasıyla; okumayla kurulan bağlar donduruldu, mekanik bağlar sürer). OpenITI okuyucu `openiti.py` (`PageV01P003` 3. sayfanın sonudur; son işaretten sonraki metnin sayfası tahmin edilmez).
- **Tefsir** (15 eser, `data/library/tefsir/`, profil `tefsir`): Beyzâvî `books/beyzavi.py`, Elmalılı `books/elmalili.py` (Türkçe; Arapçası çözülen harfle **metne yazılmaz**, yerinde âyet adresi ya da "[Arapça: çözülemedi]"; kullanıcının kararı), öbürleri `books/tefsir_openiti.py`. Bağlar `uv run python -m risale_mcp.links_tefsir --mvp [eser…]` (≈77 dk). `find_ayah` müfessirleri vefat sırasıyla verir (`catalog/tefsir.DIED`), Risale'nin yerlerini önce, metinsiz, atıfla. OpenITI tefsirlerinin atıf birimi **parça**dır (`razi/2/3/p012`, "› 12. parça"; noktalaması seyrek klasik Arapçada cümle yok): bölme kuralları `books/tefsir_openiti.py`, eski `c` kimlikleri `kimlik_esleme.py` ile çözülür. Lemma katmanı (müfessirin şerh etmek için andığı âyet sözü) `tefsir_lemma.py`.
- **Hadis kütüphanesi:** yukarıda Hadis katmanı; `search_hadith(query?, narrator?)` (`narrator` senette; `ابن`/`بن` bir), `get_parallels`.
- **Klasik eserler** (profil `klasik`, `catalog/klasik.py` başında: dilimler, ilim grupları, mezhep, Risale'nin eseri andığı yerler): ayrıştırıcılar `books/klasik_openiti.py`, `books/klasik_serh.py`, `books/klasik_fikih.py`. Talimat: kitabın dediği mezhebiyle, hüküm ve tercih yok, kişiye özel soruda müftüye.
- **Lügat** (risaleoku.com'un Türkçe lügatı): `lugat.py` başında; `uv run python -m risale_mcp.fetch lugat`, `… lugat build`. Lügat nâşirindir, müellife mal edilmez.
- **Sohbet sayfası** (`chat.ayinedar.org`): modeli DeepSeek V4.1 Flash, OpenRouter'dan ABD'deki barındırıcılarda, istemi saklamayan uçlarla (`saglayici.py`; kullanıcının kararı, 2026-12-06), Arapçanın Türkçesi Claude Haiku ile; okuyucunun sorusu yalnız gizlilik sayfalarının saydığı sağlayıcıya gider (`sohbet.SERVE_PROVIDERS`). Servis, talimat, atıf, kota, hesapsız soru, genel sayfa, cevabın uzunluğu (okuyucu `Özlü · Ayrıntılı` seçer, varsayılan özlü; S13.19.6) ve ölçüler `sohbet.py`; hesaplar, e-posta ve sayfanın parçaları `sohbet_hesap.py`; sayfanın düzeni `sohbet_assets/sohbet.js`; modlar `kipler.py` (yönlendirici `yonlendirici.py`, dosyalar `dosya.py`, `ayet_dosyasi.py`, `hadis_dosyasi.py`, `tarama_kutuphaneler.py`, `yerler.py`); öbür kütüphaneler ve kapatma `kutuphaneler.py`; âyet işareti `ayet_isareti.py`; göndermeler ve okuma eki `pointers.py`, ölçüm `okuma_olc.py`; paylaşım `paylasim.py`; ziyaret sayacı `sayac.py`; kaynağın Arapçasının Türkçesi `tercume.py`. Komutlar `uv run --extra sohbet python -m risale_mcp.sohbet serve [--dev] | sor | olc [--hizli] | dene | ornek | usage`. Sohbetin talimatı kendisinindir, kaynağa bağlılığın kuralları `server.py`'deki ortak bloklardan gelir (**MCP talimatı bayt bayt aynı kalmalı**). Konuşmalar yalnız sahibine gösterilir, ekip okumaz; **saklanan, sayılan ya da gönderilen veri değişirse sohbetin ve çatının gizlilik sayfaları da değişir**. Hak sayısı hesapsız okuyucuya söylenmez (kullanıcının kararı). Ölçü kullanıcının yan yana okumasıdır, hakem modeli ve eleştirmen yok.
- **Görsel kimlik** (S28): palet, yazı tipleri ve logo `tasarim.py` başında (tek kaynak; Arapça yazı tipi çeker esre
  düzeltmesiyle ve lisansın ayırdığı ad çıkarılarak "Ayinedar Arapca" adıyla); `tests/test_tasarim.py` kontrastı ve
  üretilen dosyaların eşliğini denetler. Kopyaları `site-uret.py` (iki site ve `sohbet_assets/tasarim/`) ve
  `oku-veri.py` (platform; masa `oku/tasarim/`'den) dağıtır; sayfalar renkleri `--ay-*`'dan alır.
- **Okuma platformu ve ar-ge masası** (`read.`, `lab.ayinedar.org`): uygulama `scripts/oku-app.html`, veri `scripts/oku-veri.py`, masa `scripts/d1-masa.py`, girişi `scripts/masa-giris.py`, deneyler defteri `scripts/deneyler.py`; hesaplar ve davet `site_auth.py` (davetle: `scripts/sunucu.sh taslak davet <e-posta> [--masa]`), okuyucu notu kişisel defterdir (`masa.py`). Okumalar yalnız ar-ge içindir, onay değildir.
- **Taslak hattı** (D serisi, `scripts/d1-*.py`): birimin durumu `uv run python scripts/d1-durum.py [birim]`; sunucuda `scripts/taslak-sunucu.sh` (tefsir makinesinde ayrı kullanıcı `taslak`), işler orada da `d1-arka.sh` ile. Yayın dosyası `scripts/d1-yayin.py` (değişmez sürümler).

## Planlar

Bütün planlar, sıra, bekleyen ve dondurulan işler **`PLANLAR.md`**'dedir; başındaki **"Şimdi"** bloğu her adımda güncellenir (oturum devri) ve yalnız dört başlık taşır: Şu an, Kullanıcıdan
beklenen, Tarihli hatırlatmalar, Kendi kendine süren; biten adım oraya yazılmaz (kullanıcının kararı, 2026-11-30;
`tests/test_planlar.py` denetler). Adım kaydı (biten işlerin ayrıntısı, ölçümler, kararların gerekçesi) **`KAYIT.md`**'dedir. Yeni plan, karar ve biten
adım oraya tarihli yazılır; buraya yalnız kalıcı bağlam (ilke, veri modeli, komut, kural) girer. `docs/` altındaki
plan belgeleri ayrıntı ve geçmiştir. İşler kimlikle anılır: alan harfi (E eserler, S sunum, A araç ve veri, D deneme,
B bakım) ve artan numara (`E2`, alt adım `E2.1`); kimlik değişmez, sıra ayrı tablodadır (`PLANLAR.md` "Adlandırma").
