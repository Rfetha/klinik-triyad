# K166a okuyucu 3 uç durumları

Dilim: `_packets.json` indeks 18-25 (lidokain, sefuroksim aksetil, sitalopram, ursodeoksikolik asit, empagliflozin, fentanil, karvedilol, lurasidon).

## UÇ 1 · sitalopram_6d04a9322c9a90b0 · `interactions[1]` selejilin
- a) `WARN` (uygulandı): yasak doz koşullu ("günde 10 mg üzeri"), K156-4 / K157-1; 10 mg ile "klinik olarak belirgin etkileşimler gözlenmemiştir".
- b) `CONTRAINDICATED`: §4.5 "Kontrendike kombinasyonlar / MAO inhibitörleri" başlığı altında MAOI örneği olarak geçiyor (K155-2, K140-3); ağır eylem kalır (K141-12).
- Alıntı (§4.5 s.7): "Sitalopram ve günde 10 mg’dan yüksek dozlarda selejilinin eş zamanlı kullanımı kontrendikedir" / "SSRI ile birlikte, geri dönüşümsüz bir MAOI olan selejilin ve geri dönüşümlü MAOI olan linezolid ve moklobemid de dahil olmak üzere bir MAOI alan ve SSRI tedavisini yeni bırakıp MAOI tedavisine başlamış hastalarda ciddi ve bazen ölümcül reaksiyonlar rapor edilmiştir."
- Neden çözülmüyor: etkene özgü koşullu hüküm ile sınıf başlığından gelen koşulsuz hüküm çakışıyor; K141-12 "ağır kalır" der, K156-4 koşullu yasağı WARN'a indirir; hangisinin öncelikli olduğu yazılı değil.

## UÇ 2 · sitalopram_6d04a9322c9a90b0 · `interactions[2]` linezolid
- a) `WARN` (uygulandı): §4.3 yasağı koşullu ve kaçış veriyor (izlem imkânı varsa kullanılabilir), K156-4 / K157-1.
- b) `CONTRAINDICATED`: §4.5 "Kontrendike kombinasyonlar" başlığı altındaki MAOI paragrafında "geri dönüşümlü MAOI olan linezolid" (K155-2, K141-12).
- Alıntı (§4.3 s.3): "Kan basıncının yakından gözlenmesi ve izlenmesi için yeterli imkânın olmadığı durumlarda, sitalopramın linezolid ile birlikte kullanılması kontrendikedir."
- Neden çözülmüyor: UÇ 1 ile aynı yapı (etkene özgü koşullu hüküm × başlıktan gelen koşulsuz sınıf hükmü). Essitalopram (K162) emsalinde §4.3 koşulsuzdu, burada §4.3 koşullu.

## UÇ 3 · empagli-flozi-n_c206545b42c0eeb8 · `bands`
- a) `[null,60) DOSE_LIMIT 10` (uygulandı): iç içe eşiklerde örtüşen aralıkta K37 sırasıyla ağır olan DOSE_LIMIT; <20 WARN bandı yazılmadı.
- b) `[null,20) WARN` + `[20,60) DOSE_LIMIT 10`: dar eşik kendi bandını alır (terbinafin emsalindeki bölme gibi; K156-10 "başlanması önerilmez" WARN bant).
- Alıntı (§4.2 s.2): "Sınırlı deneyim nedeniyle, eGFR <20 mL/dk/1,73 m2 olan hastalarda empagliflozin tedavisine başlanması önerilmez." / "eGFR'si <60 mL/dk/1,73m2 olan hastalarda günlük empagliflozin dozu 10 mg'dır"
- Neden çözülmüyor: kılavuz ortak uçta K37'yi verir (K140-7, K141-11); iç içe aralıkta hafif eylemli dar bandın bölünüp bölünmeyeceği yazılı değil. (a) 25 mg'ı yakalar, <20'de "başlama" uyarısını kaybeder; (b) tersi.

## UÇ 4 · lurasidon_216c41fbd30f35d7 · `bands[0]`
- a) `[null,50) DOSE_LIMIT 80` (uygulandı): orta/şiddetli/son evre tek cümlede aynı maksimum; son evre WARN cümlesi K37 ile DOSE_LIMIT'in altında kaldı.
- b) `[null,15) WARN` + `[16,50) DOSE_LIMIT 80` (şiddetli ">15" → 16, K140-7; 15 değeri boşta kalır).
- Alıntı (§4.2 s.2): "Orta (Kreatinin Klerensi (CrCl) ≥30 ve <50 mL/dak.), şiddetli (CrCL >15 ve <30 mL/dak) ve son evre böbrek yetmezliği (CrCl <15 mL/dak) olan hastalarda önerilen başlangıç dozu 20 mg’dır ve maksimum doz günde bir kez 80 mg’ı geçmemelidir." / "Son evre böbrek yetmezliği olgularında ilacın potansiyel faydası riskine göre ağır basmadıkça lurasidon kullanılmamalıdır."
- Neden çözülmüyor: UÇ 3 ile aynı tür (aynı aralıkta DOSE_LIMIT ve WARN); ikisi aynı kararla kapanmalı.

## UÇ 5 · fentanil_1eac2f856311bd8e · `interactions[8]`-`[15]` MSS depresanı listesi
- a) `WARN` (uygulandı): Opioid premedikasyon, barbitüratlar, nöroleptikler, genel anestetikler, gabapentinoidler, gabapentin, pregabalin, alkol; kendi cümleleri eylemsiz ("solunum depresyonunu güçlendirebilir").
- b) `DOSE_LIMIT`: hemen ardından gelen cümle aynı listeye fentanil doz azaltımı bildiriyor; sınıf ("diğer merkezi sinir sistemi depresanı ilaçlar") belgede DOSE_LIMIT.
- Alıntı (§4.5 s.8-9): "Opioid premedikasyon, barbitüratlar, benzodiazepinler, nöroleptikler, genel anestetikler, gabapentinoidler (gabapentin ve pregabalin) ve diğer non-selektif merkezi sinir sistemi (MSS) depresanlarının (örn. alkol) kullanımı TALİNAT’ın neden olduğu solunum depresyonunu güçlendirebilir veya uzatabilir." / (s.9) "Hastalar diğer MSS depresanlarını aldıklarında ihtiyaç duyulan TALİNAT dozu normalden az olacaktır."
- Neden çözülmüyor: K156-7 eylem cümlesinden SONRA gelen fiilsiz listeyi kapsar; burada liste önce, doz cümlesi sonra ve fiili bildirim kipinde ("az olacaktır"), K155-1 listesindeki fiillerden değil. Benzodiazepinler §4.4'teki ayrı cümleden DOSE_LIMIT aldı.

## UÇ 6 · karvedilol_a9def1acc5e4874c · `interactions` diüretikler, ADE inhibitörleri, dijital
- a) Yazılmadı (uygulandı): kalp yetmezliği titrasyonu ve vazodilatasyon semptom yönetimi; hasta koşuluna bağlı (K156-2 benzeşimi). Dijital zaten §4.4/§4.5'ten WARN.
- b) `DOSE_LIMIT`: doz azaltım fiili açık (K155-1); diüretikler ve ADE inhibitörleri partner olur.
- Alıntı (§4.2 s.2): "Dijital, diüretik ve Anjiyotensin Dönüştürücü Enzim (ADE) inhibitörleri kullanan hastalarda karvedilol tedavisine başlamadan önce bu ilaçların dozları stabilize edilmelidir." / "Vazodilatasyon semptomlarının tedavisinde başlangıç olarak diüretiklerin dozu azaltılmalıdır. Semptomlar devam ederse, ADE inhibitörü (eğer kullanılıyorsa) dozu düşürülebilir"
- Neden çözülmüyor: K156-2 yalnız §4.4 maddelerini anar; §4.2'deki hasta koşuluna (kalp yetmezliği, semptom) bağlı doz yönergesinin etkileşim sayılıp sayılmayacağı yazılı değil.
