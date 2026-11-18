# K166 d partisi · okuyucu 5 · uç durumlar

Dilim: paket dizini 34-41 (doksorubisin, esmolol, hiyosin-n-butilbromür, indapamid, otilonyum, roksadustat, simvastatin, anidulafungin). UÇ sayısı: 4.

MÜKERRER: hiyosin-n-butilbromur_ac544b1b8f20b284 (ATC A03BB01), tabanda `rules/kub/onayli/skopolamin_n_butil.json` ile aynı ATC'de. Kural yine de çıkarıldı.

## UÇ 1 · doksorubisin_300d540f8897b2e7 · bands[0]

- Seçenek a (yazılan): [30,60) GFR NO_ISSUE ("orta şiddetli" tek derece, orta olarak okundu).
- Seçenek b: [null,60) GFR NO_ISSUE ("orta-şiddetli" birleşik okuma, K143 birleşik ifade).
- Seçenek c: bant yazılmaz.
- Alıntı (§4.2, s.2): "ADRİMİSİN’ in böbrek yoluyla düşük oranda atıldığı göz önüne alındığında, orta şiddetli böbrek bozukluğu, önerilen dozların değiştirilmesi için bir neden oluşturmaz."
- Karşı alıntı (§4.2, s.3): "Böbrek yetmezliği ile ilgili veri mevcut değildir." (derecesiz)
- Neden çözülmüyor: "orta şiddetli" iki biçimde okunabiliyor: "orta şiddette" (G3) ya da "orta-şiddetli" (G3-G5). K143 tablosu bu ifadeyi ayrıca saymıyor. Aynı bölümdeki derecesiz "veri mevcut değildir" cümlesi bant olmaz, ama NO_ISSUE bandının güvenini zayıflatıyor. Simvastatin belgesindeki "Orta şiddetteki" ifadesi a okumasını destekliyor.

## UÇ 2 · indapamid_bd8f18bec7c37c5d · lab[0]

- Seçenek a (yazılan): K [null,3.4) WARN.
- Seçenek b: K [null,3.4) CONTRAINDICATED (§4.3'teki "Hipokalemi" kontrendikasyonu bu eşikle birleştirilir).
- Seçenek c: lab yazılmaz (eşik yalnız risk popülasyonu için verilmiş).
- Alıntı (§4.4, s.2): "Hipokaleminin başlama riski (< 3,4 mmol/l) belli yüksek risk popülasyonunda önlenmelidir;"
- Karşı alıntı (§4.3, s.2): "– Hipokalemi." (sayısız kontrendikasyon maddesi)
- Neden çözülmüyor: sayısal eşik yalnız §4.4'te, yüksek risk popülasyonu için ve "önlenmelidir" fiiliyle (K133 WARN) geçiyor. Aynı durum §4.3'te sayı verilmeden koşulsuz kontrendike. Kılavuz sözel ifadeyi lab'a sokmuyor, ama §4.3'teki sözel CI ile §4.4'teki sayıyı birleştirip birleştirmeme konusunda bir kural yok (K156-11 yalnız gebelik için).

## UÇ 3 · roksadustat_4535405067d45c4f · interactions[9]-[12] (statinler, simvastatin, rosuvastatin, atorvastatin)

- Seçenek a (yazılan): WARN.
- Seçenek b: DOSE_LIMIT.
- Alıntı (§4.5, s.9): "Diğer statinler ile etkileşimler de beklenmektedir. Roksadustat ile eş zamanlı uygulandıklarında, bu etkileşim göz önünde bulundurulmalıdır, statinlerle ilişkili advers reaksiyonlar ve statin dozunun azaltılması ihtiyacı izlenmelidir."
- Destek alıntı (§4.5, s.9, aynı "OATP1B1 veya BCRP substratları" başlığı altında): "Roksadustat, BCRP veya OATP1B1 substratları olan diğer tıbbi ürünlerin plazma maruziyetini artırabilir. Eş zamanlı uygulanan tıbbi ürünlerin olası advers reaksiyonları izlenmelidir ve doz buna göre ayarlanmalıdır."
- Neden çözülmüyor: K156-3'e göre ana fiil "izlenmelidir"; doz sözcüğü fiilin nesnesinde kalıyor, bu da WARN demek. K155-1'e göre ise izlenen şey "doz azaltımı ihtiyacı", yani "gerekebilir" ile aynı anlamda, bu da DOSE_LIMIT demek. Ayrıca belge statinleri BCRP/OATP1B1 taşıyıcılarının substratı olarak anlatıyor ("Bu taşıyıcılar statinlerin ... alımı ve atımında önemli bir rol oynamaktadır"). Bu okumada statinler, sınıfın DOSE_LIMIT satırını alan belge-içi üyeler olur (K168-2). Tabandaki rosuvastatin kaydında roksadustat zaten DOSE_LIMIT (o belgenin tablosundan).

## UÇ 4 · anidulafungin_ff32d30608b6e3ee · bands

- Seçenek a (yazılan): bant yazılmaz, measure null.
- Seçenek b: [null,90) GFR NO_ISSUE (hafif + orta + şiddetli birleşik).
- Alıntı (§4.2, s.4): "Diyalize girenler de dahil herhangi bir derecede böbrek yetmezliği olan hastalarda doz ayarlaması gerekli değildir."
- Neden çözülmüyor: cümle sayı vermiyor ve tek bir derece adlandırmıyor. Kılavuz §5'e göre derecesiz ifade bant olmaz. Öte yandan "herhangi bir derecede" bütün dereceleri açıkça kapsıyor; K143'teki birleşik ifade kuralı bunu [null,90) olarak da okuyabilir.
