# K166 b partisi · okuyucu 2 · uç durumlar

Dilim: `_packets.json` indeks 9-17 (9 belge). Taslakta güvenli seçenek uygulandı; ayrıntı ilgili `.notes.json`'da.

## UÇ 1
- belge: pirasetam_fd7a460cfa032978
- alan: interactions[1] (asenokumarol)
- seçenek a: WARN (eklenen pirasetam trombosit agregasyonu, fibrinojen/vWF ve viskoziteyi düşürüyor: PD etki bildirimi, "etkisi artabilir" gücünde) · **seçildi**
- seçenek b: yazma (INR için gerekli asenokumarol dozu değişmemiş; eylem fiili yok)
- alıntı (§4.5 s.5): "Ancak tek başına asenokumarolün gösterdiği etkiler ile karşılaştırıldığında; 9,6 g/gün dozunda eklenen pirasetam, trombosit aggregasyonunu; β- tromboglobulin salınımı; fibrinojen ve von Willebrand faktörlerinin (VIII: C; VIII: vW: Ag; VIII: vW: RCo) düzeylerini ve tam kan ve plazma viskozitesini anlamlı ölçüde düşürmüştür."
- neden çözülmüyor: K140-6 yalnız PK, K156-5 yalnız advers olay artışı için; PK'sı değişmeyen, yalnız PD etkisi bildirilen çift için kural yok.

## UÇ 2
- belge: tenoksikam_345a0d45ace566c4
- alan: normal_max_mg_per_day
- seçenek a: 20 (K156-8: "aşmamalı" ile verilen tek değer, kronik hastalıklar için) · **seçildi**
- seçenek b: 40 (postoperatif ağrıda 5 gün ve akut gutta 2 gün önerilen günlük doz)
- seçenek c: null (endikasyona göre farklı, P18 kural 9)
- alıntı (§4.2 s.1): "Kronik bozukluklarda günde 20 mg’lık dozun üzerine çıkılmamalıdır." / "Postoperatif ağrı için önerilen doz, 5 gün süreyle günde 40 mg’dır"
- neden çözülmüyor: K156-8'in "maksimum" değeri, aynı belgede kısa süreli endikasyonlar için önerilen dozun altında kalıyor. 20 yazılırsa doğru postoperatif doz uyarı alır.

## UÇ 3
- belge: furosemid_efa9c3f5fe4a4034
- alan: hypersensitivity
- seçenek a: "Sulfonamidler" ekle (örnekleriyle "sulfonamid antibiyotikler", "sulfonilüreler")
- seçenek b: yazma (cümle kontrendikasyon fiili taşımıyor, yalnız "çapraz duyarlılık gösterebilir" diye bilgi veriyor) · **seçildi**
- alıntı (§4.3 s.4): "Sulfonamidlere (örn. sulfonamid antibiyotikler veya sulfonilüreler) alerjik olan hastalar furosemide çapraz duyarlılık gösterebilir."
- neden çözülmüyor: cümle §4.3'teki "aşağıdaki durumlarda kullanılmamalıdır" listesinin ilk maddesinin içinde duruyor ama hükmü bilgi düzeyinde. Emsallerde (etodolak, famotidin) açık bir kontrendikasyon fiili var, burada yok.

## UÇ 4
- belge: meti-lfeni-dat-hi-droklor-r_329d50486808f2e4
- alan: interactions[14] (halojenli anestezikler)
- seçenek a: WARN (zamanla, "ameliyat günü", nitelenmiş yasak, K156-4) · **seçildi**
- seçenek b: CONTRAINDICATED (halojenli anestezik yalnız ameliyatta verildiği için yasak eşzamanlı kullanımın tamamını kapsıyor)
- alıntı (§4.5 s.16): "Ameliyat sırasında halojenli anesteziklerle birlikte kullanımı ile ani kan basıncı ve kalp hızı yükselmesi riski vardır. Ameliyat planlanıyorsa, ameliyat günü metilfenidat kullanılmamalıdır."
- neden çözülmüyor: K157-1'e göre zaman penceresi yasağı daraltıyorsa WARN, uzatıyorsa CI. Burada pencere, partnerin kullanıldığı sürenin tamamıyla örtüşüyor.

## UÇ 5
- belge: sugammadeks_469885d7ed156e6a
- alan: bands ([30,80) CrCl)
- seçenek a: [30,80) NO_ISSUE ("aynı doz tavsiyeleri izlenebilir")
- seçenek b: yazma (açık "doz ayarı gerekmez" kalıbı değil, K155-3) · **seçildi**
- alıntı (§4.2 s.3): "Hafif ve orta şiddetli böbrek yetmezliği olan hastalarda (kreatinin klerensi ≥ 30 ile < 80 mL/dk arasında) böbrek yetmezliği olmayan yetişkinler ile aynı doz tavsiyeleri izlenebilir."
- neden çözülmüyor: K155-3 NO_ISSUE'yu açık "doz ayarı gerekmez" ifadesine bağlıyor. Bu cümle anlamca aynı, kalıpça farklı.

## UÇ 6
- belge: sugammadeks_469885d7ed156e6a
- alan: interactions[6] (terapötik antikoagülasyon)
- seçenek a: WARN, partner belgenin ifadesi "terapötik antikoagülasyon" · **seçildi**
- seçenek b: in vitro listedeki adlar da WARN (K vitamini antagonistleri, fraksiyonlanmamış heparin, molekül ağırlığı düşük heparinoidler, rivaroksaban, dabigatran)
- seçenek c: yazma (fiilsiz in vitro bulgu, K164; "dikkatli" cümlesi hasta durumu, K156-2)
- alıntı (§4.4 s.6): "Önceden beri mevcut olan veya komorbid bir durum için terapötik antikoagülasyon alan hastalarda sugammadeks kullanımı düşünülürken dikkatli olunmalıdır."
- neden çözülmüyor: eylem fiili in vitro cümlede değil, ardından gelen ve terapötik doz koşuluna bağlı cümlede. "terapötik antikoagülasyon" bir ilaç ya da sınıf adı değil, sınıf → etken tablosunda karşılığı belirsiz.

## UÇ 7
- belge: sugammadeks_469885d7ed156e6a
- alan: interactions (roküronyum / veküronyum yeniden uygulama)
- seçenek a: roküronyum ve veküronyum WARN (yeniden uygulama için 5 dk-24 saat bekleme önerisi)
- seçenek b: yazma (endikasyon ilaçları; metin etkileşim değil, dozlama protokolü) · **seçildi**
- alıntı (§4.4 s.7): "Bunun gerekli olabileceği çok ender durumlarda 24 saatlik bekleme süresi tavsiye edilir."
- neden çözülmüyor: K kuralları bir ilacın endikasyon eşiyle ilgili zaman önerisini kapsamıyor. Yazılırsa her olağan sugammadeks + roküronyum reçetesi WARN alır.
