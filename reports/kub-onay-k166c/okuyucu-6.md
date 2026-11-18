# K166c okuyucu-6 uç durumları (paket 42-49)

Uygulanan seçenek her maddede (a). Ayrıntı ilgili `.notes.json` dosyasında.

## UÇ 1 · flumazenil_ee4de8923224d43c · interactions (zopiklon, triazolopiridazin)
- a) WARN (yazıldı): eylemsiz PD etki satırı (K140-6 benzeri).
- b) yazılmaz: cümle etki mekanizmasını ve endikasyonu (benzodiazepin reseptör antagonizması) tanımlıyor, etkileşim uyarısı sayılmaz.
- Alıntı (§4.5 s.4-5): "Benzodiazepin agonisti olmayan ancak benzodiazepin reseptörü üzerinden etki gösteren zopiklon, triazolopiridazin ve diğerleri de flumazenil ile antagonize edilir."
- Neden çözülmüyor: K140-6 yalnız PK değişikliğini, K168 yalnız kuramsal ve çalışılmamış etkileşimi kapsıyor. İlacın kendi etki mekanizması olan antagonizmayı hiçbir karar adlandırmıyor. Aynı cümledeki benzodiazepinler endikasyonun hedefi olduğu için yazılmadı.

## UÇ 2 · flumazenil_ee4de8923224d43c · interactions (periferik kas gevşeticiler)
- a) WARN (yazıldı): zamanla nitelenmiş yasak (K156-4).
- b) CONTRAINDICATED: yasak, partnerin etkisi süren eşzamanlı dönemin tamamını kapsıyor. Yasak koşulsuz sayılabilir.
- Alıntı (§4.4 s.3): "Ameliyat sonunda anesteziyolojide kullanıldığında, periferik kas gevşeticilerin etkileri tamamen geçinceye kadar LAUZENİL verilmemelidir."
- Neden çözülmüyor: K157-1'e göre zaman penceresi yasağı uzatıyorsa CI, koşul yasağı daraltıyorsa WARN. Bu cümlede pencere yasağı uzatmıyor, yalnız eşzamanlı etki süresine denk geliyor.

## UÇ 3 · fusidat_70d7d6a67b50c770 · normal_max_mg_per_day
- a) 1500 (yazıldı): tek değerli önerilen günlük doz (K140-2).
- b) null: belge bir üst sınır veriyor ama mg değeri yazmıyor; 3000 hesap gerektirir (K24).
- c) 3000: "2 katına kadar" ifadesi erişkin üst sınırı sayılır (K157-3 seftriakson emsali).
- Alıntı (§4.2 s.1): "Yetişkinlerde tavsiye edilen sodyum fusidat dozu günde üç kez, 500 mg (toplam 1,5 g/gün) 8 saatte bir uygulanır. Doz enfeksiyonun şiddetine göre 2 katına kadar yükseltilebilir"
- Neden çözülmüyor: K156-8 "maksimum / aşmamalı" ifadesini arıyor, belgede bu ifade yok. K157-3'te sayı yazılıydı, burada yalnız katsayı var.

## UÇ 4 · karbamazepin_805af888d133f6f1 · normal_max_mg_per_day
- a) 1200 (yazıldı): "maksimum" sözcüğüyle verilen tek erişkin değer bu (trigeminal nevralji; K156-8, K168-2).
- b) 2000: epilepside belgede açıkça yazan daha yüksek erişkin günlük doz.
- Alıntılar: §4.2 s.3 "Maksimum önerilen doz 1200 mg/gündür." · §4.2 s.2 "Bazı durumlarda, günlük 1600 mg veya hatta 2000 mg gerekli olabilir."
- Neden çözülmüyor: K156-8 kelimesi kelimesine okunursa sonuç 1200. Bu durumda belgenin epilepsi için izin verdiği 1600-2000 mg doz "üst sınır aşımı" olarak işaretlenir. K168-2'deki "endikasyona özgü alt sınır nota" kuralı, maksimum sözcüğü taşımayan daha yüksek dozu kapsamıyor.

## UÇ 5 · karbamazepin_805af888d133f6f1 · interactions (§4.5 satır başı grup etiketleri)
- a) yazılmaz (uygulandı): "Antibiyotikler:", "Antidepresanlar:", "Antiepileptikler:", "Antipsikotikler:", "Kardiyovasküler ilaçlar:", "Antineoplastikler:" vb. yalnız gruplama etiketi sayıldı. Etiketin altındaki adlı alt sınıflar ve etkenler yazıldı (Makrolid antibiyotikler, Azoller, Oral antikoagülanlar, trisiklik antidepresanlar...).
- b) etiketleri de DOSE_LIMIT sınıf partneri olarak yaz (K140-3 sınıf + örnek okuması).
- Alıntı (§4.5 s.13): "Antibiyotikler: Makrolid antibiyotikler (örn: eritromisin, klaritromisin), siprofloksasin"
- Neden çözülmüyor: K140-3 "sınıf ... ör./gibi ile etken" yapısını kapsıyor, "Etiket: ad listesi" tablo biçimini kapsamıyor. (b) seçilirse sınıfın tamamı (her antibiyotik, her antidepresan) DOSE_LIMIT olur.

## UÇ 6 · lamivudin_f22fff604117f1c4 · interactions (Trimetoprim + organik katyonik sekresyon sınıfı)
- a) WARN (yazıldı): genel cümlede eylem var ("ilaç etkileşimi olasılığı düşünülmelidir").
- b) yazılmaz: TMP/SMX alt başlığında "doz ayarlaması gerekmemektedir" deniyor (K140-6 istisnası).
- Alıntılar: §4.5 s.6 "Trimetoprim gibi, özellikle başlıca eliminasyon şekli organik katyonik transport sistemi aracılığıyla aktif renal sekresyon olan diğer ilaçlarla birlikte kullanıldığında, ilaç etkileşimi olasılığı düşünülmelidir." · §4.5 s.7 "Buna karşın, hastada böbrek yetmezliği yoksa, lamivudin için doz ayarlaması gerekmemektedir."
- Neden çözülmüyor: "doz ayarı gerekmez" hükmü böbrek yetmezliği olmamasına bağlı. Aynı partner için eylemli bir genel cümle ile koşullu bir "gerekmez" cümlesi yan yana duruyor.
