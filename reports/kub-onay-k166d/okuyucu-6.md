# K166d okuyucu-6 uç durumları (paket dizini 42-49)

Belgeler: dalteparin, domperidon, ibandronat, lauromacrogol 400, lornoksikam, masitentan, metilprednizolon, mikofenolat mofetil. Taslaklar `rules/kub/on_dolum_k166d/`. Seçilen seçenek taslakta yazılı, ayrıntısı `.notes.json`'da.

MÜKERRER: ibandronat_f251e3c294d57f5f tabandaki `ibandronik_asit` ile aynı etken ve aynı ATC kodunu (M05BA06) taşıyor. Bu belge i.v. 3 mg form, tabandaki oral. metilprednizolon_153ebd2484b4778f ise tabandaki `metilprednisolon` belgesiyle (metilprednisolon_4bf5fd971a1b8403) bayt bayt aynı metin; ATC kodu H02AB04. Bu kayıt onaylı kayıttan alındı, K169-2 düzeltmeleri dahil.

## UÇ 1
- Belge: domperidon_8108adf788d381fe
- Alan: normal_max_mg_per_day
- Seçenek a (seçilen): null. Seçenek b: 30.
- Alıntı (§4.2 s.1): "Günlük maksimum doz 30 mL olacak şekilde, günde üç defaya kadar 10 mL (mL’sinde 1 mg domperidon içeren oral süspansiyon)."
- Neden çözülmüyor: Maksimum mL cinsinden verilmiş. 30 mg değerine yalnız mL x mg/mL çarpımıyla ulaşılıyor. Hesap yasağı (§2) bunu engelliyor. Öte yandan K140-2'deki "kapsül sayısı x güç" emsali bu çarpıma çok benziyor. Kurallar sıvı hacim birimine bir şey söylemiyor.

## UÇ 2
- Belge: domperidon_8108adf788d381fe
- Alan: interactions (sorbitol)
- Seçenek a (seçilen): yazılmaz. Seçenek b: "Sorbitol (veya fruktoz) içeren ürünler" WARN.
- Alıntı (§4.4 s.4): "Sorbitol (veya fruktoz) içeren ürünlerin birlikte uygulanması ve sorbitolün (veya fruktozun) diyetle alımı ile oluşan aditif etki dikkate alınmalıdır."
- Neden çözülmüyor: Bu uyarı ürünün yardımcı maddesine (sorbitol) ait, etkene değil. Kılavuz yardımcı madde dışlamasını yalnız `hypersensitivity` için yazıyor, etkileşim için bir kural yok. Diyet kısmı gıda olduğu için zaten K35 kapsamında.

## UÇ 3
- Belge: masitentan_ab26c619d9d6670f
- Alan: interactions[18] (siklosporin)
- Seçenek a (seçilen): WARN. Seçenek b: yazılmaz.
- Alıntılar: §4.4 s.4 "Masitentan orta dereceli CYP3A4 inhibitörü (ör. siprofloksasin, siklosporin, diltiazem, eritromisin, verapamil) ve orta dereceli CYP2C9 inhibitörü (ör. mikonazol, piperin) ile birlikte uygulandığında da dikkatli olunmalıdır"; §4.5 s.6 "Kombine CYP3A4 ve OATP inhibitörü olan siklosporin A (günde iki kez 100 mg) ile eş zamanlı tedavi, masitentan ve aktif metabolitine kararlı durumda maruziyeti klinik olarak anlamlı ölçüde değiştirmemiştir."
- Neden çözülmüyor: Belge içi çelişki var. K168'e göre belgenin adlandırdığı sınıf üyesi sınıfın eylemini alır, bu WARN demek. K142-14 ve K156-5'e göre "klinik olarak anlamlı değişiklik yok" diyen ilaç yazılmaz. İki pasaj ayrı bölümlerde. K167-5 ("hem öneriyor hem sınırlıyor → yazılmaz") bu duruma yakın ama ona özgü bir karar.

## UÇ 4
- Belge: mikofenolat-mofetil_abb19abaaa3df34f
- Alan: interactions (telmisartan)
- Seçenek a (seçilen): WARN. Seçenek b: yazılmaz.
- Alıntılar: §4.5 s.9 "Glukuronidasyonu etkileyen diğer tıbbi ürünler (örn: isavukonazol, telmisartan) ... Bu nedenle bu ilaçlarla birlikte MOFECEPT kullanıldığında dikkatli olunması önerilmelidir."; aynı sayfa: "Eşzamanlı olarak telmisartan uygulaması yapılan ve yapılmayan MOFECEPT hastaları arasında ... farmakokinetik ilaç-ilaç etkileşiminin herhangi bir klinik sonucu görülmemiştir."
- Neden çözülmüyor: UÇ 3 ile aynı tür. Sınıf satırının eylemi K168'e göre üyeye geçer, üyenin kendi paragrafı ise K156-5'e göre klinik sonuç yok diyor. Bu kez iki pasaj aynı sayfada.

## UÇ 5
- Belge: mikofenolat-mofetil_abb19abaaa3df34f
- Alan: normal_max_mg_per_day
- Seçenek a (seçilen): null. Seçenek b: 3000.
- Alıntılar (§4.2 s.1-2): "günde iki kere 1 g’lık doz (günlük doz 2 g) önerilir" (böbrek nakli); "Kalp transplantasyonlu hastalarda önerilen doz günde iki kez 1,5 g’dır (günlük doz 3 g)."; "Karaciğer transplantasyonlu hastalarda önerilen doz günde iki kez 1,5 g’dır (günlük doz 3 g)."
- Neden çözülmüyor: Erişkin için açık bir "maksimum" yok, yalnız pediyatride "günde maksimum 2 g" yazıyor. Önerilen doz endikasyona göre değişiyor. Kılavuz §4 ve P18 kural 9 bu durumda değer yazdırmıyor. K168 ise "normal_max en yüksek erişkin günlük değer" diyor, ama yalnız "maksimum" ile verilmiş değerler için mi geçerli, belli değil.
