# Hadis kitaplarında dizgi şüphesi

Âyetlerdeki düzenin aynısı (`docs/ayet-duzeltmeleri.md` › Potansiyel hatalılar): baskının metni değişmez, hadis
sunucusunun araçları rivayetin yanında `typo_suspect` ile uyarır (`hadis_library.TEXT_SUSPECTS`). Karar okumayladır.
Kullanıcının kararı (2026-12-02): bu tür okumaya denetçi gerekmez, gerekçesiyle burada durur.

| Rivayet | Metindeki | Muhtemel asıl | Not |
|---|---|---|---|
| `kenz/25613` | والثلاثة ضعفاء غير أنهم متهمين بالوضع | والثلاثة ضعفاء غير أنهم **غير** متهمين بالوضع | Beyhakî'nin (هب) Süveyd b. Abdülazîz, Osmân b. Atâ el-Horasânî ve babası hakkındaki sözü. Bir "غير" düşmüş görünüyor. |

## kenz/25613 (C6, 2026-12-02)

Kenzü'l-Ummâl'ın komşu hakkı hadisinin (Abdullah b. Amr) ardındaki not: "عد هب وقال: فيه سويد بن عبد العزيز عن عثمان بن
عطاء الخراساني عن أبيه والثلاثة ضعفاء غير أنهم متهمين بالوضع". Yazıldığı gibi "üçü de zayıftır, ancak vaz'la itham
edilmişlerdir" der. Dizgi hatası sayılmasının gerekçeleri:

1. **Dil.** "أنّ"nin haberi merfûdur: "أنهم متهمون" olmalıydı. "متهمين" ancak önünde onu idare eden bir "غير" varsa
   doğrudur: "غير أنهم غيرُ متهمين" (izâfetle mecrûr).
2. **Anlam.** "ضعفاء غير أنّ…" ("zayıflar, ancak…") kalıbı zayıflığı yumuşatan bir kayıt bekler: "ama vaz'la itham
   edilmemişler", yani zayıftırlar ama yalancı değillerdir. Vaz' ithamı zayıflığın istisnası değil, ağırlaştırmasıdır;
   o anlam "ancak" (غير أنّ) ile değil "بل" ya da düz cümleyle söylenir.
3. **Kitabın kendi dili.** Kenz'de "متهم بالوضع" 5 yerde daha geçiyor, hepsi düz söyler ("وفيه مهدي بن هلال متهم
   بالوضع", "وفيه عمرو بن جميع متهم بالوضع"). Hiçbiri "غير أنّ" ile kurulmamış. "والثلاثة ضعفاء" öbür geçişinde
   (`kenz/14458`) ek kayıt yok.
4. **Hatanın türü.** Art arda iki "غير"den birinin düşmesi dizgide sık görülen göz atlamasıdır.

Doğrulanmadı: Beyhakî'nin Şuabü'l-Îmân'ı kütüphanede yok. Kenz'in kendi göndermesi (`مر برقم [24891]`) aynı hadisin
öbür yeridir ama bu notu taşımıyor. Kaynak satırı ham dosyada da aynıdır (`data/raw/openiti/kenz.txt`): ayrıştırma
hatası değil. Araç modele metni yazıldığı gibi alıntılamasını, şüpheyi söylemesini ve râvîlerin vaz'la itham edildiğini
yalnız bu nota dayanarak söylememesini bildirir.
