# K166 d partisi · okuyucu 1 · uç durumlar

Dilim: paket dizini 0-8 (meropenem, modafinil, nifuroksazid, oksolamin, pentoksifilin, pirfenidon, pitavastatin, pomalidomid, remifentanil). Paket dosyası: `rules/kub/on_dolum_k166d/_packets.json`.

Mükerrer: yok. Dokuz etkenin ATC'si (`rules/kub/scope.json`) J01DH02, N06BA07, A07AX03, R05DB07, C04AD03, L04AX05, C10AA08, L04AX06 ve N01AH06. Bunların hiçbiri onaylı tabandaki (`rules/kub/onayli/`, 249 etken) etkenlerin ATC'leriyle örtüşmüyor.

## UÇ 1 · nifuroksazid_32411083d1acc410 · `normal_max_mg_per_day`

- Seçenek a: `null` (yazıldı, güvenli seçenek). Belgede erişkin dozu yok. K156-8 "en yüksek erişkin değer" der.
- Seçenek b: `800`. Belgedeki tek günlük mg değeri bu; K140-2'ye göre aralığın üst ucu alınır.
- Alıntı (§4.2, s.1): "6 yaşından büyük çocuklar: Günde 3-4 defa 5 mL (600 mg-800 mg)." Ayrıca §4.6, s.3: "Bu tıbbi ürün çocuklarda kullanıma yöneliktir."
- Neden çözülmüyor: Ürün yalnız çocuklar için. K156-8 erişkin değeri, K140-2 ise tek değerli önerilen dozu ister. Hiçbir karar, erişkin dozu hiç olmayan pediyatrik üründe çocuk dozunun alınıp alınmayacağını söylemiyor.

## UÇ 2 · pitavastatin_b5de5fa4d50e02e8 · `lab[2]` (CK)

- Seçenek a: CK `[5,null)` `WARN`, `uln_multiple: true` (yazıldı, güvenli seçenek). Onaylı rosuvastatin emsalinde CK ">5xULN ... tedavi kesilmelidir" cümlesi WARN yazılmış.
- Seçenek b: CK `[5,null)` `CONTRAINDICATED`. D5/K140-5'e göre "kesilmeli" ile sayısal eşik birlikte geldiğinde sonuç CI olur.
- Alıntı (§4.4, s.4): "CK seviyeleri ölçülmeli ve yükseldiği an (>5x ULN) tedavi kesilmelidir."
- Neden çözülmüyor: D5 kuralı ile onaylı statin emsali çelişiyor. Bu cümlede semptom koşulu yok; rosuvastatin cümlesinde semptomlu ikinci bir kol vardı. Hangisinin geçerli olacağına dair karar yok.

## UÇ 3 · pitavastatin_b5de5fa4d50e02e8 · `interactions[2]`, `interactions[3]` (eritromisin, diğer makrolid grubu antibiyotikler)

- Seçenek a: `WARN` (yazıldı, güvenli seçenek). Öneri cümlesi "önerilmez" gücünde okundu.
- Seçenek b: `CONTRAINDICATED`. Makrolid kullanıldığı sürece pitavastatin bırakılıyor; bu da fiilen birlikte kullanmama demek.
- Alıntı (§4.5, s.6): "Eritromisin veya diğer makrolid grubu antibiyotiklerin kullanımı süresince, ALIPZA kullanımına geçici olarak ara verilmesi önerilir." §4.4, s.5'te de aynı hüküm geçiyor.
- Neden çözülmüyor: "ara verilmesi önerilir" kalıbı K131 tablosunda yok. K156-4 ve K157-1 bu kalıbı kapsamıyor. Fusidik asit satırında ise belge açıkça "birlikte kullanılmamalıdır" diyor (o satır CI).
