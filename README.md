# risale-mcp

**[Âyinedâr](https://ayinedar.org)**'ın kaynak kodu ([English](https://ayinedar.org/en/)). Âyinedâr; Kur'ân-ı Kerîm'e, hadis kitaplarına, klasik tefsirlere, Bediüzzaman Said Nursî'nin eserlerine ve klasik eserlere **metinden ayrılmadan** cevap veren bir yapay zekâ kütüphanesidir. Yapay zekâ konuşmadan önce metni okur, alıntısını eserlerin kendisinden yapar ve dayandığı her yeri cümle düzeyinde gösterir:

> Sözler › Onuncu Söz › On iki Hakikat › Dokuzuncu Hakikat › “Hiç mümkün müdür ki; ölmüş…”

Adresler her zaman veriden gelir, sunucu adres ya da alıntı üretmez. Alıntılar cevaptan önce denetlenir, cevabın sonunda "Kaynaklar" listesi durur. Metnin söyledikleri ile yapay zekânın yorumu ayrı tutulur. Yapay zekânın ürettiği hiçbir şey tefsir ya da fetva değildir, müellife mal edilmez.

## Kullanım

| | Adres | Ne için |
|---|---|---|
| **Sohbet** | [chat.ayinedar.org](https://chat.ayinedar.org) | Soru sorun, cevabı kaynağıyla okuyun. Hesap açmadan da denenebilir. |
| **Eklentiler** | [connect.ayinedar.org](https://connect.ayinedar.org) | Aynı kütüphaneyi Claude ya da ChatGPT'ye dört eklentiyle ekleyin. Ücretsizdir, üyelik gerekmez. |
| **Okuma platformu** | [read.ayinedar.org](https://read.ayinedar.org) | Yapay zekânın İşârâtü'l-İ'câz'ın usulüyle yazdığı âyet taslakları, kaynaklarıyla yan yana. Ehil okuyucular için, davetle. |

Eklentilerin MCP adresleri:

```
https://mcp.risalemcp.com/mcp       # Risale-i Nur
https://hadis.risalemcp.com/mcp     # Hadis
https://tefsir.risalemcp.com/mcp    # Tefsir
https://klasik.risalemcp.com/mcp    # Klasik eserler
```

- **claude.ai, Claude masaüstü ve mobil:** *Özelleştirme › Bağdaştırıcılar › Ekle › Özel bağdaştırıcı ekle*. Kurulum adımları ve proje talimatı: [connect.ayinedar.org/claude.html](https://connect.ayinedar.org/claude.html).
- **Claude Code:** `claude mcp add --transport http risale https://mcp.risalemcp.com/mcp` (öbürleri de aynı biçimde).
- **ChatGPT:** *Eklentiler › Ekle › Özel MCP sunucusu ekle*, kimlik doğrulama yok. Ayrıntı: [connect.ayinedar.org/chatgpt.html](https://connect.ayinedar.org/chatgpt.html).

Hesap gerekmez, kullanım toplam sınırlarla korunur. Belgeler: [connect.ayinedar.org/belgeler.html](https://connect.ayinedar.org/belgeler.html), gizlilik: [connect.ayinedar.org/gizlilik.html](https://connect.ayinedar.org/gizlilik.html).

## Kapsam

- **Risale-i Nur:** 53 eser ve ≈131 bin cümle: Risale-i Nur Külliyatı (Sözler, Mektubat, Lem'alar, Şualar, Lâhikalar, Tarihçe-i Hayat…), Eski Said dönemi eserleri, aslı Arapça eserlerin Arapçası ve Türkçesi (İşârâtü'l-İ'câz, el-Mesnevî el-Arabî, Ta'likat…), mecmualar ve Hizbler. Ayrıca 16 Osmanlıca cilt.
- **Kur'ân-ı Kerîm:** harekeli metin ve Türkiye Diyanet Vakfı meali. Eserlerde geçen âyetler Kur'ân metniyle eşlenmiştir.
- **Hadis:** 19 kitap, ≈170 bin rivayet (Kütüb-i Sitte, Muvatta, Müsned, Müstedrek, eş-Şemâil, eş-Şifâ, Delâilü'n-Nübüvve…). Risale'deki hadisler bu kitaplarla eşlenir, hüküm verilmez, kanıt gösterilir. Lafzı ortak rivayetler künyeyle bir arada görünür (mekanik bir eşleme, "aynı hadis" hükmü değildir).
- **Tefsir:** 15 tefsir, ≈834 bin cümle ve parça: Taberî'den Âlûsî'ye 14 klasik tefsir ve Elmalılı'nın Hak Dîni Kur'ân Dili. Bir âyette müfessirler vefat sırasıyla gelir, Risale-i Nur'un o âyetle ilgili yerleri önce.
- **Klasik eserler:** 26 eser, ilim ilim: belâgat ve terim eserleri (Delâilü'l-İ'câz, el-Müfredât…), Risale'nin havale ettiği ve dayandığı kelâm ve tasavvuf klasikleri (Şerhu'l-Mevâkıf, İhyâ…), siyer (İbn Hişâm, İbn Sa'd'ın Tabakât'ı…) ve dört mezhebin muteber fıkıh kitapları ile mukayeseli Bidâyetü'l-Müctehid. Fıkıh kitabı mezhebiyle anılır, hüküm verilmez.

Hangi eserin hangi kaynaktan geldiği ve hangi aşamada olduğu [`docs/eserler/`](docs/eserler/) altındadır (dizini [`ESERLER.md`](ESERLER.md)), yalnız yerelde tutulanlar [`HUSUSI-VERILER.md`](HUSUSI-VERILER.md)'de yazar.

Mecmualardaki (Asâ-yı Mûsâ, Zülfikâr…) metinler ana ciltlere eşlenmiştir: aynı metin tek yerde durur, atıf ana cilde yapılır. Âyet ve hadis mealleri nâşirlerindir, müellife mal edilmez.

## Risale-i Nur eklentisinin araçları

Hepsi yalnızca okur.

| Araç | İşi |
|---|---|
| `search` | Metnin kendi kelimeleriyle arama (şapka ve Türkçe harf duyarsız; `"ifade"`, `haşr*`, `OR`, `-kelime`, `NEAR`) |
| `semantic_search` | Anlama göre arama: günümüz kelimeleriyle sorulan kavramı metnin eski kelimelerinde bulur |
| `read_section` | Bölümü alt bölümleriyle, hâşiyeleri ve âyet mealleriyle okur |
| `get_passage` | Bir cümle ya da cümle aralığı, komşu cümlelerle |
| `get_outline` | Bir eserin ya da bölümün başlık ağacı |
| `list_works` | Eserler, kimlikleri ve telif bilgileri |
| `find_sentence` | İlk kelimelerinden cümleyi bulur |
| `find_ayah`, `get_ayah` | Bir âyetin eserlerde geçtiği yerler ve onunla bağ kuran bölümler, Kur'ân'dan âyet ve meali |
| `find_hadith`, `get_hadith` | Bir hadisin eserlerdeki yerleri, dayanağı ve rivayetleri |
| `lookup_word` | Eski kelimelerin lügattaki anlamı |
| `cite` | Alıntıları denetler, cevabın "Kaynaklar" listesini verir |

Ayrıca kaynaklar (`risale://text/sozler/10`) ve hazır komutlar vardır: konu taraması, "metin ne diyor / yorum" ayrımı, müzakere, kendini sınama, ders planı. Hadis, tefsir ve klasik eklentilerinin araçları ve talimatları `src/risale_mcp/server.py`'dedir.

## Yerelde kurmak

Python 3.11+ ve [uv](https://docs.astral.sh/uv/) gerekir. Metinler depoda **yoktur**: kaynak sitelerden indirilip yerelde işlenir.

```sh
uv sync
uv run python -m risale_mcp.fetch get --all --site erisale   # erisale.com'daki eserler
uv run python -m risale_mcp.fetch risaleoku                  # risaleoku.com'daki eserler
uv run python -m risale_mcp.fetch quran                      # Kur'ân metni ve meali (tanzil.net)
uv run python -m risale_mcp.quran                            # Kur'ân katmanı
uv run python -m risale_mcp.build --all                      # data/library/ ve data/dist/<profil>/risale.db
uv run python -m risale_mcp.embeddings build voyage-context-4   # anlamsal arama vektörleri (.env'de VOYAGE_API_KEY)
```

İndirici siteleri yormamak için istekler arasında bekler, bütün eserlerin indirilmesi saatler sürer. Hadis, tefsir ve klasik eserlerin indirilmesi ve kurulumu `CLAUDE.md`'de anlatılır. Klasörlerin düzeni: [`data/README.md`](data/README.md).

Yerel sunucu:

```sh
uv run risale-mcp                                        # stdio (Claude Desktop, Claude Code)
uv run risale-mcp --transport streamable-http --no-auth  # 127.0.0.1:8000/mcp, yalnız bu bilgisayar
npx @modelcontextprotocol/inspector uv run risale-mcp    # araçları elle denemek
uv run --extra sohbet python -m risale_mcp.sohbet serve --dev   # sohbet sayfası, 127.0.0.1:8010
```

Uzak sunuculara gönderme yalnız `scripts/yayin.sh` ile yapılır (ortak kilit, yalnız master'ın commit'i gider, `scripts/yayin.sh durum`), yönetim `scripts/sunucu.sh`.

## Geliştirme

```sh
uv run pytest                                  # birim testler
uv run python -m risale_mcp.golden run --all   # altın sorularla uçtan uca deneme (Claude Code gerekir)
uv run python -m risale_mcp.search_eval run words server sections   # arama değerlendirmesi
uv run python -m risale_mcp.review_ui          # başlık ağacı ve cümle bölmesini kontrol arayüzü
```

Tasarım, veri modeli, ayrıştırma kuralları ve kararlar [`CLAUDE.md`](CLAUDE.md)'dedir, planlar [`PLANLAR.md`](PLANLAR.md)'de. Çatı site `site-ayinedar/`, eklentilerin sayfaları `site/` klasöründedir.

## Kaynaklar ve izinler

Metinler izin veren kaynaklardan değiştirilmeden alınır: Risale-i Nur [erisale.com](https://www.erisale.com), [risaleoku.com](https://www.risaleoku.com), Keşif Yolculukları Risale-i Nur Eğitim Programı ve [nurpedia.org](https://nurpedia.org)'dan. Kur'ân metni ve meali [Tanzil Project](https://tanzil.net)'ten (meal ticari olmayan kullanım için). Hadis kitapları, klasik tefsirler ve klasik eserler [OpenITI](https://openiti.org)'den (CC BY-NC-SA 4.0), hadis dereceleri Hadith API'den. Kim, hangi şartla izin verdi: [`docs/izinler.md`](docs/izinler.md). İndirilen metinler ve veritabanları depoya eklenmez.

Âyinedâr gönüllü ve bağımsız bir projedir, herhangi bir yayınevinin ya da cemaatin resmî hizmeti değildir. İletişim: [destek@ayinedar.org](mailto:destek@ayinedar.org)
