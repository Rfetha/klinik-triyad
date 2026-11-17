# K166b okuyucu-5 uç durumları

Dilim: `_packets.json` 34-41 (repaglinid, sunitinib malat, vildagliptin, laktuloz, leflunomid, levokarnitin, metronidazol, palonosetron).

## UÇ 1
- Belge: `leflunomid_2da31a0abcc02b80`
- Alan: `lab[0]` (ALT, ÜSN katı)
- Seçenek a (yazılan): `[2,3)` DOSE_LIMIT, `max_mg_per_day` 10
- Seçenek b: `[2,3)` WARN ya da bu bandı hiç yazmamak (yalnız `[3,null)` CI kalır)
- Alıntı (§4.2 s.2): "Normal sınırların 2-3 kat üzerinde ALT (SGPT) yükselmeleri için, dozun 20 mg’dan 10 mg’a indirilmesi düşünülebilir."
- Neden çözülmüyor: K155-1 ("düşünülebilir" doz azaltımı → DOSE_LIMIT) yalnız etkileşim için yazılı. Lab bandında koşullu azaltım için karar yok. Kılavuz §6 iki yolu da açık bırakıyor ("bandı YAZMA ya da en açık okunan haliyle yaz ve notla"). Emsal bosentanda 3-5×ÜSN "doz azalt / ara ver" WARN yazılmıştı, ama orada günlük mg yoktu.

## UÇ 2
- Belge: `leflunomid_2da31a0abcc02b80`
- Alan: `interactions[3]`-`interactions[10]` (antimalaryal ilaçlar, klorokin, hidroklorokin, intramüsküler veya oral altın, D-penisilamin, azatiyoprin, Tümör Nekrozis Faktör alfa-inhibitörleri, diğer immünosupresif ajanlar)
- Seçenek a (yazılan): her biri WARN; eylem, arkadan gelen "Bu tip tedaviler ... kombinasyon önerilmez" cümlesinden alındı
- Seçenek b: yazmamak. İlk cümle yalnız "yeterli çalışma yapılmamıştır" diyor (D19 türü), "önerilmez" cümlesi yalnız "diğer bir DMARD (örn. metotreksat)" adını taşıyor
- Alıntı (§4.4 s.4): "Bugüne kadar leflunomidin romatolojik hastalıklarda kullanılan antimalaryal ilaçlarla (örn. klorokin ve hidroklorokin), intramüsküler veya oral altın, D-penisilamin, azatiyoprin ve Tümör Nekrozis Faktör alfa-inhibitörleri dahil diğer immünosupresif ajanlarla (metotreksat haricinde, bkz. Bölüm 4.5) birlikte kullanımı ile ilgili yeterli çalışma yapılmamıştır. Özellikle uzun süreli tedavilerde kombinasyon tedavisi ile bağlantılı riskler bilinmemektedir. Bu tip tedaviler aditif veya hatta sinerjistik toksisiteye neden olabileceğinden (örn. hepato- veya hematotoksisite), diğer bir DMARD (örn. metotreksat) ile kombinasyon önerilmez."
- Neden çözülmüyor: K156-7 fiilsiz listeye ancak hemen önceki eylem cümlesinin eylemini verir. Buradaki liste önce geliyor, eylem cümlesi ona sonradan "Bu tip tedaviler" diye gönderme yapıyor. Bu geri gönderme yönünü hiçbir K kapsamıyor. Güvenli seçenek (WARN) uygulandı.

## UÇ 3
- Belge: `sunitinib-malat_128c32167b7616b0`
- Alan: `bands[0]` (GFR `[null,60)`)
- Seçenek a (yazılan): NO_ISSUE
- Seçenek b: WARN ya da bant yazmamak
- Alıntı (§4.2 s.2): "Orta-ciddi böbrek yetmezliği olan hastalarda veya hemodiyalize giren son dönem böbrek yetmezliği hastalarına sunitinib verilirken başlangıç doz ayarlaması gerekli değildir." Ardından: "Takip eden dozlar güvenlilik ve tolerabiliteye göre ayarlanmalıdır (Bkz. Bölüm 5.2)."
- Neden çözülmüyor: K143 "doz ayarı gerekmez" ifadesini NO_ISSUE'ya eşliyor. Burada hüküm "başlangıç" dozuyla sınırlı ve arkasından "takip eden dozlar ... ayarlanmalıdır" geliyor. Bu tür sınırlı ifade için karar yok. K156-8 titrasyon kuralı yalnız doz sınırı için. k166a'daki seleksipag okuyucusu benzer bir cümlede "dikkatle" sözcüğü olduğu için WARN seçmişti; burada "dikkat" yok. §5.2 maruziyetin aynı olduğunu söylüyor.
