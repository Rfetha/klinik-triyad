# K166 c partisi · okuyucu 3 · UÇ listesi

Dilim: paket dizini 18-25 (linagliptin, metilprednisolon, miglitol, mikafungin, morfin, paliperidon palmitat, ranitidin, tolvaptan). Her UÇ'ta taslağa yazılan seçenek (a) en güvenli olandır; ayrıntı ilgili `.notes.json`'da.

## UÇ 1 · metilprednisolon_4bf5fd971a1b8403 · interactions (KLARİTROMİSİN, ERİTROMİSİN)

- a (yazıldı): WARN. b: DOSE_LIMIT (CYP3A4 inhibitörü satırı gibi). c: yazılmaz.
- Alıntı (§4.5 s.14, Tablo 1): "Makrolid Antibakteriyel - KLARİTROMİSİN - ERİTROMİSİN Siklosporin 1) Eşzamanlı siklosporin ve metilprednizolon kullanımı ile karşılıklı metabolizma inhibisyonu meydana gelir ve bu da her iki ilacın ya da herhangi birinin plazma konsantrasyonlarını artırabilir."
- Neden çözülmüyor: tablo satırı metinde sütun kaymasıyla siklosporin hücresine yapışmış; iki makrolid için ayrı etki/eylem hücresi yok. Hangi hücrenin eylemini aldıkları belgeden okunamıyor.

## UÇ 2 · metilprednisolon_4bf5fd971a1b8403 · interactions (§4.5 "Geçimsizlikler" listesi)

- a (uygulandı): yazılmaz. b: 10 ilacın hepsi WARN (allopurinol sodyum, dosakpram hidroklorür, tigesiklin, diltiazem hidroklorür, kalsiyum glukonat, veküronyum bromür, roküronyum bromür, sisatraküryum besilat, glikopirolat, propofol).
- Alıntı (§4.5 s.16): "Geçimlilik ve stabilite problemlerinden kaçınmak üzere, metilprednizolon sodyum süksinatın IV uygulama yolu ile uygulanan diğer bileşenlerden ayrı olarak uygulanması önerilmektedir. Çözeltideki metilprednizolon sodyum süksinat ile fiziksel olarak geçimsiz ilaçlar; allopurinol sodyum, ..."
- Neden çözülmüyor: K164'e göre in vitro bulgu ancak açık eylem fiiliyle yazılır (ampisilin–aminoglikozit emsalinde "bir arada kullanılmamalıdır" vardı). Burada fiil "ayrı olarak uygulanması önerilmektedir"; bu bir hazırlama/infüzyon talimatı (bkz. 6.2) mı, yoksa partnere yönelik eylem mi, K164 ayırt etmiyor. Listede fiil yok; K156-7 önceki cümlenin eylemini taşırdı.

## UÇ 3 · miglitol_21d5112ea6268389 · normal_max_mg_per_day

- a (yazıldı): null. b: 300.
- Alıntı (§4.2 s.2): "DİABİG®’in önerilen maksimum dozu günde üç defa 100 mg'dır." ve "günde üç defa 100 mg'a (önerilen maksimum günlük doz) artırılır".
- Neden çözülmüyor: K156-8 "maksimum ile verilen en yüksek erişkin değer" diyor, ama değer tek doz × sıklık biçiminde. Kılavuz §2 ve K140-2 hesabı yasaklıyor. Açık maksimum, günlük toplam yazmadan verildiğinde hangisinin geçerli olduğu bir kararla belirlenmemiş (budesonid emsalinde "toplam günlük doz 9 mg" belgede yazıyordu).

## UÇ 4 · miglitol_21d5112ea6268389 · interactions (digoksin)

- a (yazıldı): WARN. b: yazılmaz.
- Alıntı (§4.5 s.5): "... digoksinin plazma konsantrasyonlarında sırası ile %19 ve %28'lik düşüşler gözlenmiştir. Fakat digoksin tedavisi gören diyabet hastalarında, 14 gün boyunca günde 3 defa 100 mg miglitol uygulanması sonucu digoksinin plazma konsantrasyonu değişmemiştir."
- Neden çözülmüyor: K140-6 eylemsiz PK değişikliğini WARN yapıyor. K142-14 istisnasının sayılı ifadeleri ("klinik önem yok", "QT etkisi yok" vb.) bu pasajda yok. Yine de hedef hasta grubunda değişiklik olmadığı yazıyor.

## UÇ 5 · paliperidon-palmitat_583db1940f0ebb0c · interactions (levodopa, dopamin agonistleri)

- a (yazıldı): WARN. b: DOSE_LIMIT.
- Alıntı (§4.5 s.10): "Paliperidon, levodopa veya diğer dopamin agonistlerinin etkisini antagonize edebilir. Eğer bu kombinasyon, özellikle de son evre Parkinson hastalığında gerekli görülürse, her tedavinin etkili en düşük dozu reçete edilmelidir."
- Neden çözülmüyor: P18 kural 12 ("en düşük doz" ifadesi) kararsız. K155-1 doz ayarı fiilini sayıyor ama "en düşük dozu reçete etmek" bir azaltım mı, belirtilmemiş. Cümle de koşullu ("gerekli görülürse").

## UÇ 6 · ranitidin_83c7b8b9fbbd92fd · interactions (prokainamid, N-asetilprokainamid, triazolam, midazolam, glipizid, ketokonazol, atazanavir, delaviridin, gefitnib)

- a (yazıldı): WARN. b: DOSE_LIMIT.
- Alıntı (§4.5 s.6): "Ranitidin diğer ilaçların absorbsiyonu, metabolizması veya renal ekskresyonunu etkileme potansiyeline sahiptir. Değiştirilmiş farmakokinetikleri, etkilenen ilaçların doz ayarlamalarını ya da tedavinin kesilmesini gerektirebilir." Ardından eylemsiz "1) ... 2) ... 3) ..." mekanizma alt başlıkları geliyor.
- Neden çözülmüyor: giriş paragrafı K155-2 anlamında bir başlık cümlesiyse, K164 ("eylemsiz yön alt başlıkları başlığın kapsamını bitirmez") ve K155-1 ile fiilsiz maddeler DOSE_LIMIT olur (terbinafin K162 emsali). Paragraf genel bilgi cümlesiyse K140-6 geçerli olur (WARN). Hangisinin uygulanacağı belirlenmemiş.

## UÇ 7 · tolvaptan_337ba7d0929ec8d4 · bands (5. evre KBY'de durdurma)

- a (uygulandı): bant yazılmaz, nota. b: [null,30) CONTRAINDICATED.
- Alıntı (§4.2 s.3): "Böbrek yetmezliği 5. evre KBY’ye ilerlemesi durumunda tolvaptan tedavisi durdurulmalıdır"
- Neden çözülmüyor: D5/K140-5 sayısal eşik istiyor, belgede 5. evre için sayı yok. K143 §5 tablosunda "evre" ifadesi yok. "Şiddetli" bandına ([null,30)) eşlemek 4. evreyi de CI yapardı, oysa belge 1-4. evreyi endikasyonda sayıyor. G5 için 15 eşiği belgede geçmiyor (yazmak uydurma olurdu).

## UÇ 8 · tolvaptan_337ba7d0929ec8d4 · lab (koşullu kalıcı kesme ölçütleri)

- a (yazıldı): yalnız ALT/AST [8,null) CI (uln). b: ayrıca ALT/AST [5,8) CI.
- Alıntı (§4.4 s.6): "• ALT veya AST > ULN’nin 5 katı, 2 haftadan daha uzun bir süre boyunca," ve "• ALT veya AST > ULN’nin 3 katı ve (BT>ULN’nin 2 katı ya da Uluslararası Normalize Edilmiş Oran [NR]>1,5),"
- Neden çözülmüyor: P18 kural 10 (koşullu kontrendikasyon) kararsız. Süre, birleşik lab ve semptom koşulları lab satırına sığmıyor (INR'nin Özarda kodu da yok).

## UÇ 9 · tolvaptan_337ba7d0929ec8d4 · interactions (rosuvastatin)

- a (yazıldı): WARN. b: yazılmaz.
- Alıntı (§4.5 s.10): "Tolvaptan (90 mg) ile rosuvastatin (5 mg) birlikte kullanımıyla, BCRP substratı, rosuvastatin Cmaks değeri %54 ve EAA değeri %69 artmıştır." Sonraki paragraf: "... rosuvastatin veya furosemid farmakokinetiğini anlamlı olarak değiştirmemiştir. ... advers etki profilinde hiçbir değişiklik gözlemlenmemiştir."
- Neden çözülmüyor: aynı etken için iki paragraf çelişiyor (BCRP yolunda artış, OATP1B1 yolunda değişiklik yok, advers etki yok). K142-14 "aynı pasaj" istisnası ikinci paragrafa uzanıyor mu, belli değil.
