# Taslak hattı (D serisi)

**Donduruldu** (kullanıcının kararı, 2026-12-23): Bakara'nın 154 birimi bitti, yeni iş almıyor. Hiçbir şey silinmedi,
hat olduğu gibi çalışır durumda. Betikler o gün `scripts/`'ten buraya taşındı, yalnız yol satırları değişti (eski ve yeni
kod aynı kopyada çalıştırıldı, ürettikleri dosyalar üretim saati dışında aynı çıktı).

| Ne | Nerede |
|---|---|
| Taslaklar, envanterler, okumalar, yayın sürümleri (yeniden üretilemez) | `data/d1`, kendi özel deposu `fatihebrarinan/risale-mcp-taslak` |
| İstemler, usul özeti, soru kalıpları, komutlar | `docs/d1/` (komutlar `docs/d1/README.md`) |
| Betikler | burası; her birinin işleyişi kendi başında |
| Kararların ve ölçümlerin geçmişi | `KAYIT.md`, "D" kimlikleri |
| Sunucudaki kopya ve kuyruk | `scripts/taslak-sunucu.sh` (tefsir makinesi, ayrı kullanıcı `taslak`; kuyruk kapalı) |

`scripts/`'te kalanlar, çünkü başka işler de kullanır: uzun iş başlatıcısı `d1-arka.sh`, okuma platformu ve ar-ge
masası (`oku-veri.py`, `oku-app.html`, `masa-*.py`, `deneyler.py`, `taslak-gonder.sh`). Bunlar buradaki modülleri yükler.
`d1-prova.claude_p`'yi (kullanım penceresine karşı korumalı model çağrısı) `scripts/b16-sor.py` ve
`hadis_turkce_okuma.py` de kullanır.

**Eski yollar.** `KAYIT.md`, `data/d1`'deki raporlar, eski iş dosyaları (`data/interim/d1-isler/`) ve `docs/d1/`'in istem
belgeleri betikleri `scripts/d1-…` diye anar: başına `taslak/` konur. İstem belgelerindeki yol bilerek düzeltilmedi:
özetleri her taslağın kaydındadır, belge değişirse eski kayıtla bağı kopar. Aynı sebeple `d1-uslup.py` ve `d1-kalip.py`'nin
ürettiği belge başlıkları da eski yolu yazar.

**Yeniden başlatmak için:** `uv run python scripts/taslak/d1-durum.py` sıradaki adımı söyler. Sunucuda önce kod
gönderilir (`scripts/yayin.sh taslak`), sonra `scripts/taslak-sunucu.sh devam`.
