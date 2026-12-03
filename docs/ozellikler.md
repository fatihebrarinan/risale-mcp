# Göz önünde olmayan özellikler

Uygulamada bulunan ama kullanıcının kendiliğinden fark etmeyeceği özellikler. Yeri gelince tanıtım sitesine taşınır.
Yeni özellik eklenince buraya da yazılır. **Sitede** sütunu `site/belgeler.html` ve `site/index.html`'de geçip
geçmediğini söyler; **Yok** olanlar öncelikli adaydır.

Örnek sorular özelliğin nasıl kullanılacağını gösterir: kullanıcı aracı değil, soruyu yazar.

## Kur'ân

| Özellik | Örnek soru | Araç | Sitede |
|---|---|---|---|
| Risale'deki bir bölümün hangi âyetlerle bağ kurduğu | "Bu bölüm hangi âyetlerle ilişkili?" | `read_section` (`linked_verses`) | Kısmen ("Okurken dikkat") |
| Bir âyetle bağ kuran yerler, bağın türü ve kanıt cümlesi | "Âyetü'l-Kürsî'ye Risale'nin neresi işaret ediyor?" | `find_ayah` (`links`) | Kısmen (araç tablosu) |
| Bir âyetin Risale'de kaç kez geçtiği | "Bu âyet eserlerde kaç defa geçiyor?" | `get_ayah`, `find_ayah` | Yok |
| Bir hadisin dayanağı, rivayetleri ve âlimlerin dereceleri (hüküm verilmez); rivayetin hadis kütüphanesindeki kimliği ve lafzı ortak rivayetleri (künye) | "Bu hadis hangi kitaplarda geçiyor?" | `find_hadith`, `get_hadith` (`hadith_library_id`, `parallels`) | Evet (araç tablosu) |
| Kaynağın işaretlemediği âyet alıntılarını da bulma | "Bu âyeti geçen bütün yerleri göster" | `find_ayah` (`via: text`) | Yok |
| Eserlerdeki âyetlerin Kur'ân metniyle denetlenmesi; müellifin uyarlaması (iktibas) ve dizgi şüphesi uyarısı | "Buradaki âyet Mushaf'la aynı mı?" | `find_ayah` (`check`) | Yok |
| Âyetin Risale-i Nur'a işaret ettiği yerler (ayrı tür) | "Hangi âyetlerin Risale-i Nur'a işaret ettiği söylenir?" | `find_ayah` (`links`, tür `risale`) | Yok |
| Âyetin harekeli metni ve Türkiye Diyanet Vakfı meali, birlikte tercüme edilen âyetlerin işareti (Diyanet İşleri Başkanlığı meali 2026-11-12'de çıkarıldı) | "Bakara 255'in meali nedir?" | `get_ayah` | Evet |

## Atıf ve doğruluk

| Özellik | Örnek soru | Araç | Sitede |
|---|---|---|---|
| Her alıntının cevaptan önce metinle denetlenmesi; alıntı başka yerdeyse asıl yerinin gösterilmesi | Kendiliğinden | `cite` | Kısmen |
| Bir temsilin ya da düşüncenin ardışık cümleleri tek atıfla (en çok 8) | Kendiliğinden | `get_passage`, `cite` | Yok |
| Cümlenin ilk kelimelerinden yerini bulma | "'Hiç mümkün müdür ki' ile başlayan cümle nerede?" | `find_sentence` | Evet |
| Âyet ve hadisin türünün dayanağıyla verilmesi; yalnız bağlamdan hadis sayılanların işareti | "Bu hadis mi?" | `read_section`, `get_passage` (`kind_unverified`) | Yok |
| Nâşir mealinin müellifin sözünden ayrılması | Kendiliğinden | `publisher_translation` | Evet |

## Metin ve yapı

| Özellik | Örnek soru | Araç | Sitede |
|---|---|---|---|
| Hâşiyelerin geçtikleri cümleye bağlı okunması | "Bu cümlenin hâşiyesi var mı?" | `get_passage`, `read_section` | Kısmen |
| Mecmuaların ana ciltle eşlenmesi: Asâ-yı Mûsâ'dan okurken ana cildin adresi gelir, aynı cümle iki kez sayılmaz | "Zülfikâr'daki bu parça aslen nerede?" | `read_section` (`canonical`) | Evet |
| Aslı Arapça eserlerin iki dilde aynı bölüm kimliğiyle okunması | "İşaratü'l-İ'caz'ın bu bölümünün Arapçası?" | `read_section`, paralel kimlikler | Kısmen |
| Kızıl İcaz'da Süllem beyitlerinin ve Abdülmecid Nursî şerhinin müelliften ayrılması | "Bu söz Bediüzzaman'ın mı?" | `commentary_by`, `quote` paragrafı | Kısmen |
| 16 Osmanlıca ciltte kelime araması | "Sözler'in Osmanlıcasında bu kelimeyi ara" | `search` | Evet |
| Her risalenin yazıldığı tarih, yer ve dil, kaynağıyla; tahminler işaretli | "İkinci Şuâ ne zaman, nerede yazıldı?" | `list_works`, `get_outline`, `read_section` (`written`) | Yok |
| Konunun yoğunlaştığı bölümler | "Bu konu en çok nerede işlenir?" | `semantic_search` (`sections`) | Yok |
| Risale adıyla arama: "İhlâs Risalesi" metnin nerede olduğunu verir | "İktisat Risalesi'nde israf" | `search`, `semantic_search` (`named_sections`) | Yok |
| Bölüm künyesi: hâşiye ve âyet sayısı, mektubu kimin imzaladığı | "Bu mektubu kim yazdı?" | `get_outline`, `read_section` (`profile`), `get_passage` (`signatures`) | Yok |
| Metnin okuyucuyu gönderdiği yer ("… izah edilmiştir"), okunan sayfanın bölümün ne kadarı olduğu | Kendiliğinden | `read_section`, `get_passage` (`points_to`, `coverage`) | Yok |
| Eski adlı bölüm (Otuz Birinci Mektub = Lem'alar) metnin asıl yerine gider | "Otuz Birinci Mektub'u oku" | `read_section` (`text_elsewhere`) | Yok |
| Mecmuada aramada ana cilde eşlenmiş metin de aranır | "Zülfikâr'da 'mucize' geçen yerler" | `search` (`in_main_volumes`) | Yok |
| Osmanlıca ciltte tekrar eden yer Türkçe yerin yanında sayılmaz, sayısı ayrıca verilir | Kendiliğinden | `find_ayah`, `get_ayah`, `find_hadith`, `get_hadith` (`ottoman_repeats`) | Yok |
| Eski kelime ve tamlamaların lügattaki anlamı (lügat nâşirindir) | "'Tevfik' ne demek?" | `lookup_word` | Evet |

## Hazır komutlar

İstemcide komut olarak görünür (Claude Code'da `/mcp__risale__topic_survey`). Sitede geçmiyor.

| Komut | İşi |
|---|---|
| `topic_survey` | Bir konunun eserlerde geçtiği yerler |
| `text_and_commentary` | "Metin ne diyor" ile "yorum" ayrı başlıklarda |
| `discuss` | Bir konuda müzakere |
| `self_test` | Bölümden soru sorar, cevabı metinle denetler |
| `lesson_plan` | Atıflı ders planı |

Bağlam olarak eklenebilen kaynaklar: `risale://works`, `risale://outline/{work}`, `risale://text/{+section}`.

## Planlananlar

Bu bölümün eski tablosu (Aşama 13–20) eskidi: telif tarihleri (13.2), hadis eşlemesi (14) ve Risale'nin göndermeleri
(`points_to`, S13.14) geldi, Kızıl İcaz'ın Türkçesi katalogdan çıktı (2026-11-12), kaynakçadan doğrudan bağlantı (A1)
donduruldu. Sıradaki işler ve durumları `PLANLAR.md`'dedir.
