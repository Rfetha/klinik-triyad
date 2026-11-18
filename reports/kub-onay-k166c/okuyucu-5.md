# K166 c partisi · okuyucu 5 · uç durumlar

Dilim: paket dizini 34-41 (posakonazol, sefepim, sevelamer, sisplatin, trimetazidin, akarboz, alprostadil, apomorfin). UÇ sayısı: 3.

## UÇ 1 · sefepim_7a41eed70f1a9c3e · bands[3]

- Seçenek a (yazılan): [51,60) CrCl WARN bandı eklenir.
- Seçenek b: bant yazılmaz; yalnız Tablo 2 bantları kalır (>50 normal doz).
- Alıntı (§4.4, s.7): "Kreatin kleransının 60 ml/dakikanın altına indiği hastalarda sefepim dozu mutlaka azaltılmalıdır."
- Karşı alıntı (§4.2, s.5, Tablo 2): ">50 8 saatte bir 2g 12 saatte bir 2g 12 saatte bir 1g 12 saatte bir 500mg" (normal idame).
- Neden çözülmüyor: cümle §4.4'ün "Yaşlılarda kullanımı" paragrafında. Belge içinde tabloyla çelişiyor (tablo 50'yi, bu cümle 60'ı eşik alıyor). K156-2 yalnız "X kullanan hastalar" türü maddeleri kapsıyor. Kural, hasta grubu paragrafındaki bir böbrek eşiğinin genel bant olup olmayacağını söylemiyor. `conflicts` alanına yazıldı.

## UÇ 2 · trimetazidin_8da7c0f995a27b11 · bands[0]

- Seçenek a: [null,30) CrCl CONTRAINDICATED.
- Seçenek b (yazılan): [null,30) CrCl WARN.
- Seçenek c: bant yazılmaz.
- Alıntı (§4.3, s.2): "30 mL/dak)."
- Neden çözülmüyor: metin ağır OCR kaybıyla gelmiş. §4.3 Kontrendikasyonlar altında yalnız bu parça okunuyor; ölçü adı, "<" işareti ve fiil kayıp. Kontrendikasyon maddesi olduğu düşünülüyor, ama metinde tam yazmıyor. Kılavuz bozuk metinde "okuyabildiğin kadar" diyor; parçadan CI çıkarmak uydurma sayılabilir. Ayrıca kaynak metnin yeniden çıkarılması (OCR/PDF) düşünülebilir: belgenin §4.1, §4.5 ve §4.6 bölümleri de okunamıyor.

## UÇ 3 · apomorfin_a320a3002f5bf87e · interactions[4] (klozapin)

- Seçenek a (yazılan): klozapin WARN.
- Seçenek b: yazılmaz.
- Alıntı (§4.5, s.4): "Apomorfin ve klozapin arası potansiyel bir etkileşim bulunmaktadır; fakat klozapin nöropsikiyatrik komplikasyon semptomlarını azaltmak için de kullanılabilir."
- Neden çözülmüyor: cümlede eylem fiili yok. K168'e göre "kuramsal/çalışılmamış etkileşim eylem fiilsizse yazılmaz". Öte yandan K140-6 ve K156-5'e göre eylemsiz bildirilen etkileşim WARN olur. "Potansiyel etkileşim bulunmaktadır" bu iki kuraldan hangisine girer, karar ikisi arasında kalıyor. Cümlenin ikinci yarısı kullanıma izin veriyor (K167-5 emsaline benzer).
