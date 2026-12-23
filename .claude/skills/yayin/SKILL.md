---
name: yayin
description: "Bu projede sunuculara her gönderim (deploy) için ortak akış: risale, hadis, sohbet, site, tefsir, klasik, taslak sunucusu. Kullanıcı deploy, yayına al, gönder, sunucuya at, deploy.sh, tefsir-sunucu.sh gonder dediğinde ya da bir işin sonunda yayın gerektiğinde önce bunu oku. Birden çok oturum aynı anda çalıştığı için deploy'lar yalnız scripts/yayin.sh ile yapılır."
---

# Yayın (deploy) akışı

Bu projede aynı anda birden çok Claude oturumu çalışıyor. Deploy'lar karışmasın diye bütün gönderimler tek giriş
noktasından geçer: **`scripts/yayin.sh`** (B17, 2026-12-02). `scripts/deploy.sh`, `tefsir-sunucu.sh gonder` ve
`taslak-sunucu.sh gonder` doğrudan çalışmaz; çağrılırsa durur.

Betik üç şeyi garanti eder:

1. **Tek kilit:** aynı anda tek gönderim. Kilit doluysa kimin, neyi, ne zamandan beri gönderdiği yazılır.
2. **Yalnız master'ın commit'i gider:** gönderim ayrı bir yayın ağacından (`.claude/yayin-agaci`) yapılır. Ana
   kopyadaki commit edilmemiş değişiklikler (başka oturumların yarım işi) gitmez. Veri (`data/`) ortaktır.
3. **Geri alma koruması:** sunucuda yayındaki commit kayıtlıdır; master'da olmayan bir şey yayındaysa gönderim durur.

## Adımlar

1. **Kullanıcının onayı.** Deploy dışa dönük bir iştir: kullanıcı bu oturumda açıkça istemediyse önce sor.
2. **İşini commit et.** Gidecek olan senin commit'in değil, master'ın ucu. Ana kopyada (master'da) çalışıyorsan
   yalnız kendi dosyalarını commit et (`git commit -- <yollar>`), başka oturumun değiştirdiği dosyaları ekleme.
   Worktree dalındaysan betik durur: dalın master'a alınması kullanıcının kararıdır, sor.
3. **Durum:** `scripts/yayin.sh durum`. Kilit kimde, her makinede hangi commit yayında, master kaç commit önde,
   son gönderimler.
4. **Gönder:** `scripts/yayin.sh <hedef…> --not "<iş kimliği>"`. Hedefler:

   | Hedef | Ne gider | Eski komut |
   |---|---|---|
   | `risale` | kod, genel veritabanı ve vektörler, site | `deploy.sh` |
   | `risale-kod` | kod ve site | `deploy.sh --code` |
   | `sohbet` | yalnız sohbetin dosyaları | `deploy.sh --sohbet` |
   | `site` | yalnız siteler ve önizleme | `deploy.sh --site` |
   | `hadis`, `hadis-kod` | risale ile birlikte hadis sunucusu | `deploy.sh [--code] --hadis` |
   | `tefsir`, `tefsir-kod` | tefsir sunucusu | `tefsir-sunucu.sh gonder [--kod]` |
   | `klasik`, `klasik-kod` | klasik sunucusu | `PROFIL=klasik tefsir-sunucu.sh gonder [--kod]` |
   | `taslak` | taslak sunucusunun kodu | `taslak-sunucu.sh gonder` |

   Birden çok hedef tek çağrıda sırayla gider (`scripts/yayin.sh risale-kod tefsir-kod klasik-kod --not "B16"`).
   Beklenen araç farkları ortam değişkeniyle verilir: `DEPLOY_EXPECT`, `HADIS_EXPECT`, `TEFSIR_EXPECT`.
   Uzun sürecek gönderimi (veri giden hedefler) Bash aracının `run_in_background`'ı ile başlat.
5. **Çıktıyı oku:** betik gönderilmeden önce sunucudakinden bu yana yayına girecek commit'leri listeler. Listede başka
   oturumların commit'leri de olabilir (master ortaktır): kullanıcıya söyle. Araç çıktısı karşılaştırması
   beklenmeyen fark verirse gönderim durur; farkı kullanıcıya göster, kendiliğinden `*_EXPECT` ile geçme.
6. **Raporla:** hangi hedef, hangi commit (kısa sha ve başlığı), sonuç.

## Kilit doluysa

- Betik 75 koduyla çıkar ve kilidi tutanı yazar. **Kilidi elle açma, dosyasını silme**: flock'tur, gönderim bitince
  ya da süreç ölünce kendiliğinden açılır.
- Bekleyebilirsin: `--bekle` sırası gelince devam eder (arka planda çalıştır). Ya da kullanıcıya söyle.

## Yapma

- `YAYIN_ELLE=1 scripts/deploy.sh …` (kilitsiz, çalışma ağacından): yalnız kullanıcı açıkça isterse, acil durumda.
- Başka oturumun commit edilmemiş değişikliklerini kendi commit'ine katıp göndermek.
- `git stash` ile başkasının değişikliklerini kenara almak (stash bütün worktree'lerde ortaktır).

## Deneme

`--deneme`: kilit alınır, yayın ağacı hazırlanır, sunucudaki işaret okunur; hiçbir şey gönderilmez, günlüğe yazılmaz.
Günlük: `data/logs/yayin/gunluk.tsv`.
