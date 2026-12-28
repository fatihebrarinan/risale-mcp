# Çalışma rehberi

`CLAUDE.md`'nin ayrıntısı (2026-12-23'te ayrıldı: her oturumda okunan belge kısalsın diye). Kurallar ve özetler
`CLAUDE.md`'dedir. Buradaki bölümler oradan sözü değiştirilmeden taşındı, konusuna girilince okunur. Bir kural değişirse
iki belge birlikte güncellenir, ayrıldıklarında `CLAUDE.md` esastır.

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

## MCP sunucusunun araçları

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

Claude Desktop (`claude_desktop_config.json`; Linux'ta `~/.config/Claude/`):
```json
{"mcpServers": {"risale": {"command": "/home/fatih/.local/bin/uv",
  "args": ["--directory", "/home/fatih/Belgeler/Coding/Projects/risale-mcp", "run", "risale-mcp"]}}}
```

## Uzaktan erişim ve sunucular

Ayrıntı `auth.py` başında; makineler ve alan adları `KAYIT.md` › S13.15, S13.22.

- **Genel sunucular açık kipte çalışır** (`--open`; hesaplı giriş, OAuth, kullanıcının kararıyla 2026-12-23'te silindi, son hâli git'te `1e8e0d5`): herkes hesapsız ve sınırlıdır (sınır adres başına değil toplam). Hata ayıklama için sunucu başına gizli adres (`scripts/sunucu.sh auth debug-url --new`; o adresin istekleri girdileriyle 7 gün kaydedilir).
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

## Ne nerede

Alt sistemler; her birinin işleyişi, ayarları ve kuralları belirtilen modülün başındadır.

- **Kütüphanenin kalıcı parçaları:** eserin yazarı ve baskısı `catalog/model.py`, `catalog/editions.py`; izin kapısı `catalog/permissions.py` (genel profil izni kayıtlı olmayan kaynaktan eser kurmaz); hariç tutulan yazarlar `catalog/excluded.py`. Bağlar `links.py`, denetim kaydı `link_reviews.py` (denetçi araçlarda sabit numarasıyla; okumayla kurulan bağlar donduruldu, mekanik bağlar sürer). OpenITI okuyucu `openiti.py` (`PageV01P003` 3. sayfanın sonudur; son işaretten sonraki metnin sayfası tahmin edilmez).
- **Tefsir** (15 eser, `data/library/tefsir/`, profil `tefsir`): Beyzâvî `books/beyzavi.py`, Elmalılı `books/elmalili.py` (Türkçe; Arapçası çözülen harfle **metne yazılmaz**, yerinde âyet adresi ya da "[Arapça: çözülemedi]"; kullanıcının kararı), öbürleri `books/tefsir_openiti.py`. Bağlar `uv run python -m risale_mcp.links_tefsir --mvp [eser…]` (≈77 dk). `find_ayah` müfessirleri vefat sırasıyla verir (`catalog/tefsir.DIED`), Risale'nin yerlerini önce, metinsiz, atıfla. OpenITI tefsirlerinin atıf birimi **parça**dır (`razi/2/3/p012`, "› 12. parça"; noktalaması seyrek klasik Arapçada cümle yok): bölme kuralları `books/tefsir_openiti.py`, eski `c` kimlikleri `kimlik_esleme.py` ile çözülür. Lemma katmanı (müfessirin şerh etmek için andığı âyet sözü) `tefsir_lemma.py`.
- **Hadis kütüphanesi:** yukarıda Hadis katmanı; `search_hadith(query?, narrator?)` (`narrator` senette; `ابن`/`بن` bir), `get_parallels`.
- **Klasik eserler** (profil `klasik`, `catalog/klasik.py` başında: dilimler, ilim grupları, mezhep, Risale'nin eseri andığı yerler): ayrıştırıcılar `books/klasik_openiti.py`, `books/klasik_serh.py`, `books/klasik_fikih.py`. Talimat: kitabın dediği mezhebiyle, hüküm ve tercih yok, kişiye özel soruda müftüye.
- **Lügat** (risaleoku.com'un Türkçe lügatı): `lugat.py` başında; `uv run python -m risale_mcp.fetch lugat`, `… lugat build`. Lügat nâşirindir, müellife mal edilmez.
- **Sohbet sayfası** (`chat.ayinedar.org`): modeli DeepSeek V4.1 Flash, OpenRouter'dan ABD'deki barındırıcılarda, istemi saklamayan uçlarla (`saglayici.py`; kullanıcının kararı, 2026-12-06), Arapçanın Türkçesi Claude Haiku ile; okuyucunun sorusu yalnız gizlilik sayfalarının saydığı sağlayıcıya gider (`sohbet.SERVE_PROVIDERS`). Servis, talimat, atıf, kota, hesapsız soru, genel sayfa, cevabın uzunluğu (okuyucu `Özlü · Ayrıntılı` seçer, varsayılan özlü; S13.19.6), izinli hesabın model seçimi (`CHOOSABLE`, A7) ve ölçüler `sohbet.py`; hesaplar, e-posta ve sayfanın parçaları `sohbet_hesap.py`; sayfanın düzeni `sohbet_assets/sohbet.js`; modlar `kipler.py` (yönlendirici `yonlendirici.py`, dosyalar `dosya.py`, `ayet_dosyasi.py`, `hadis_dosyasi.py`, `tarama_kutuphaneler.py`, `yerler.py`); öbür kütüphaneler ve kapatma `kutuphaneler.py`; âyet işareti `ayet_isareti.py`; göndermeler ve okuma eki `pointers.py`, ölçüm `okuma_olc.py`; paylaşım `paylasim.py`; ziyaret sayacı `sayac.py`; kaynağın Arapçasının Türkçesi `tercume.py`. Komutlar `uv run --extra sohbet python -m risale_mcp.sohbet serve [--dev] | sor | olc [--hizli] | dene | ornek | usage`. Sohbetin talimatı kendisinindir, kaynağa bağlılığın kuralları `server.py`'deki ortak bloklardan gelir (**MCP talimatı bayt bayt aynı kalmalı**). Konuşmalar yalnız sahibine gösterilir, ekip okumaz; **saklanan, sayılan ya da gönderilen veri değişirse sohbetin ve çatının gizlilik sayfaları da değişir**. Hak sayısı hesapsız okuyucuya söylenmez (kullanıcının kararı). Ölçmede hakem modeli kullanılabilir (kullanıcının kararı, 2026-12-28; `scripts/a7-denetim.py`), cevabın faydasının ölçüsü kullanıcının okumasıdır, sohbette cevaptan sonra eleştirmen turu yok.
- **Görsel kimlik** (S28): palet, yazı tipleri ve logo `tasarim.py` başında (tek kaynak; Arapça yazı tipi çeker esre
  düzeltmesiyle ve lisansın ayırdığı ad çıkarılarak "Ayinedar Arapca" adıyla); `tests/test_tasarim.py` kontrastı ve
  üretilen dosyaların eşliğini denetler. Kopyaları `site-uret.py` (iki site ve `sohbet_assets/tasarim/`) ve
  `oku-veri.py` (platform; masa `oku/tasarim/`'den) dağıtır; sayfalar renkleri `--ay-*`'dan alır.
- **Okuma platformu ve ar-ge masası** (`read.`, `lab.ayinedar.org`): uygulama `scripts/oku-app.html`, veri `scripts/oku-veri.py`, masa `scripts/taslak/d1-masa.py`, girişi `scripts/masa-giris.py`, deneyler defteri `scripts/deneyler.py`; hesaplar ve davet `site_auth.py` (davetle: `scripts/sunucu.sh taslak davet <e-posta> [--masa]`), okuyucu notu kişisel defterdir (`masa.py`). Okumalar yalnız ar-ge içindir, onay değildir.
- **Taslak hattı** (D serisi, `scripts/taslak/`, donduruldu 2026-12-23): birimin durumu `uv run python scripts/taslak/d1-durum.py [birim]`; sunucuda `scripts/taslak-sunucu.sh` (tefsir makinesinde ayrı kullanıcı `taslak`), işler orada da `d1-arka.sh` ile. Yayın dosyası `scripts/taslak/d1-yayin.py` (değişmez sürümler).

## Uzun işler ve oturum düzeni

- **Taslak hattının uzun işleri (model çağrısı içeren her iş) `scripts/d1-arka.sh baslat <ad> …` ile başlatılır**, Claude Code'un arka plan işi (`run_in_background`) olarak değil (kullanıcının kararı, 2026-11-19): terminal ya da oturum kapansa da sürer. Haber almak için hemen ardından `scripts/d1-arka.sh bekle <ad>` Claude Code'un arka plan işi olarak çalıştırılır; iş bitince bildirim gelir (masaüstüne de düşer). Çok adımlı iş bir dosyaya yazılıp (`data/interim/d1-isler/<ad>.sh`) `bash` ile verilir; iş bitince `data/d1` kendiliğinden commit ve push edilir. Kesintiden sonra `d1-arka.sh yeniden <ad>` (adımlar biteni atlar; taslak yazdırma `--yoksa` ile). Süreç durdurmak için `pkill -f` kullanılmaz (kendi komut satırını eşleştirir); `d1-arka.sh durdur <ad>`. Yeni oturumda önce `scripts/d1-arka.sh liste`: süren ya da biten iş var mı. Bütün `claude -p` çağrıları `d1-prova.claude_p`'den geçer (5 saatlik pencere doluysa bekler; yoklama `d1-prova.limit_probe`).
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
