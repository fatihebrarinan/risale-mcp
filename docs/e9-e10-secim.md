# E9 ve E10: Siyer ve fıkıh eserlerinin seçimi (2026-12-02)

Kullanıcının kararları (2026-12-02): E9 ve E10 birlikte; liste aşağıdaki gibi onaylandı; Tirmizî'nin eş-Şemâil'i hadis
kütüphanesine girer; ilerleyiş E5 gibi (nüsha kötüyse başka sürüm, sebebiyle; deneme temiz ve araç çıktısı farkı
beklenense yayın sorulmadan). **Tek klasik sunucusu** kalır, içi ilim gruplarına ayrılır (belâgat ve dil, kelâm,
tasavvuf, siyer, fıkıh); fıkıh eserleri mezhebini taşır. Ayrı fıkıh eklentisi ihtiyaç olursa (E10.5).

## Ölçüt (E9.1; E2'nin ölçütünün genel platform için genişlemesi)

1. **İlmî kabul:** ehlinin muteber saydığı eser; seçim ilme ve ihtisasa göre, meşrebe göre değil. Fıkıhta K5:
   müftâ bih görüşü kendisi söyleyen eserler önce, dört mezhep dengeli.
2. **Nüsha:** baskısı (muhakkiki ya da yayınevi) bilinen dijital nüsha; OpenITI, sabit commit.
3. **İzin:** OpenITI CC BY-NC-SA 4.0 (`docs/izinler.md`, kayıtlı).
4. **Gerçekçi soru:** genel platformun okuyucusundan soru gelir.
5. Risale'nin eseri adıyla anması artı sayılır (Mecmau'l-Enhur ve Merâki'l-Felâh: Barla Lâhikası, keffâret).

Bütün müellifler Ehl-i Sünnet çizgisindedir (kullanıcının sorusu, 2026-12-02); Şiî kaynakların ("Shia…") sürümleri
seçilmedi. Vâkıdî (muhaddisler zayıf saydı) ve Zâdü'l-Meâd (seçmeliydi) alınmadı.

## Liste ve nüshalar

Nüsha: metnin alındığı sürüm (ham veri `data/raw/openiti/<eser>.txt`). JK fıkıh sürümlerinde başlık satırı yok; başlıklı
Shamela sürümü aynı ya da muteber bir baskıdır, metin oradan alındı. Shamela'nın `matn` işareti sayfanın üstündeki
metni (şerh edilen eseri) ayırır: o metin aynı eserde işaretli katmandır (E5'in kararı), hâşiye sahibine mal edilmez.

| Grup | Eser | Müellif (ö.) | Nüsha | Kelime | Not |
|---|---|---|---|---:|---|
| Siyer | es-Sîretü'n-Nebeviyye | İbn Hişâm (213) | `Shamela0023833`: Sakkâ, Ebyârî, Şelebî (Halebî 1955) | 279 bin | İbn İshak'ın rivayeti |
| Siyer | et-Tabakātü'l-Kübrâ | İbn Sa'd (230) | `ShamAY0035884`: Ali Muhammed Ömer (Hâncî 2001) | 1,17 milyon | En tam baskı; İhsan Abbas'ınki karşılaştırma |
| Siyer | Uyûnü'l-Eser | İbn Seyyidinnâs (734) | `Shamela0023653`: Dâru'l-Kalem | 215 bin | |
| Siyer | es-Sîretü'n-Nebeviyye (el-Bidâye'den) | İbn Kesîr (774) | `Shamela0000930`: Mustafa Abdülvâhid | 559 bin | |
| Fıkıh, Hanefî | Reddü'l-Muhtâr | İbn Âbidîn (1252) | `Shamela0021613`: Dâru'l-Fikr | 2,4 milyon | Haskefî'nin ed-Dürrü'l-Muhtâr'ı katman |
| Fıkıh, Hanefî | Mecmau'l-Enhur | Dâmad (1078) | Shamela0021644 ya da ShamAY0034212 | 588 bin | Mülteka'nın şerhi; Risale anar |
| Fıkıh, Hanefî | Merâki'l-Felâh | Şürünbülâlî (1069) | `Shamela0000412`: el-Mektebetü'l-Asriyye | 103 bin | Nûru'l-Îzâh katman; Risale anar |
| Fıkıh, Şâfiî | Muğni'l-Muhtâc | Hatîb eş-Şirbînî (977) | Shamela0011444BK2 ya da ShamAY0034254 | 1,18 milyon | Minhâc'ın şerhi |
| Fıkıh, Şâfiî | Fethu'l-Muîn | Melîbârî (987) | `Shamela0011327`: Dâru İbn Hazm | 110 bin | Kurretü'l-Ayn katman |
| Fıkıh, Mâlikî | Hâşiyetü'd-Desûkî | Desûkî (1230) | `Shamela0021604`: Dâru'l-Fikr | 1,66 milyon | Derdîr'in eş-Şerhu'l-Kebîr'i katman |
| Fıkıh, Mâlikî | er-Risâle | İbn Ebî Zeyd el-Kayrevânî (386) | `Shamela0011373`: Dâru'l-Fikr | 25 bin | |
| Fıkıh, Hanbelî | Keşşâfü'l-Kınâ' | Behûtî (1051) | `Shamela0021642`: Dâru'l-Kütübi'l-İlmiyye | 1,11 milyon | el-İknâ'ın şerhi |
| Fıkıh, Hanbelî | er-Ravzu'l-Murbi' | Behûtî (1051) | Shamela0001679 ya da ShamAY0034262 | 151 bin | Zâdü'l-Müstakni'in şerhi |
| Fıkıh, mukayeseli | Bidâyetü'l-Müctehid | İbn Rüşd (595) | `Shamela0021739`: Dâru'l-Hadîs 2004 | 309 bin | |
| Hadis kütüphanesi | eş-Şemâilü'l-Muhammediyye | Tirmizî (279) | `JK000139`: Celîmî | 24 bin | Numaralı rivayetler |

"ya da" yazan satırlarda seçim ayrıştırmada (E9.3, E10.4) kesinleşir; sebebi `catalog/klasik.py`'nin notunda.
