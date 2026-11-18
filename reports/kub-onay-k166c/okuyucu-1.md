# K166c okuyucu-1 uç durumları (paket dizini 0-8)

Belgeler: diazepam, fosfomisin, heparin, metoklopramid, riociguat, sefaleksin, sinakalset, tikagrelor, tolterodin. Taslaklar `rules/kub/on_dolum_k166c/`; seçilen seçenek taslakta yazılı, ayrıntı `.notes.json`'da.

## UÇ 1
- Belge: diazepam_5e2137728a537bec
- Alan: pregnancy
- Seçenek a (seçilen): WARN. Seçenek b: CONTRAINDICATED.
- Alıntı (§4.3 s.6, "DİAZEPAM-KOÇAK, aşağıdaki durumlarda kullanılmamalıdır:" listesi): "- Hamilelik planlıyorsanız (bkz. Bölüm 4.6)." ve "- Hamilelik (zorlayıcı nedenler olmadıkça (bkz. Bölüm 4.6)"; §4.6 s.17: "DİAZEPAM-KOÇAK, zorunlu bir neden olmadıkça, hamilelik sırasında özellikle ilk ve son trimesterlerde kullanılmamalıdır."
- Neden çözülmüyor: K156-11 §4.3/§4.6'daki en ağır hükmü istiyor. Koşulsuz kontrendikasyon gebelik planına ait. Gebeliğe ait madde ise koşullu. Gebelik planlamak gebelik hükmü sayılır mı, kurallar bunu söylemiyor.

## UÇ 2
- Belge: diazepam_5e2137728a537bec
- Alan: interactions (disülfiram)
- Seçenek a (seçilen): WARN (§4.5 s.13 "Diazepam’in sedatif etkisini artıran diğer ilaçlar" listesi ve s.16 "Sedasyon gibi MSS inhibisyonu riski artar"). Seçenek b: CONTRAINDICATED (§4.4).
- Alıntı (§4.4 s.10, alt başlık "Alkol ve madde bağımlılığı öyküsü olan hastalar ve disülfiram kullanan hastalar"): "Diazepam, etil alkol içeriğinden dolayı disülfiram ile birlikte kullanılmamalıdır."
- Neden çözülmüyor: K156-2 lafzen bir hasta grubu alt başlığındaki "X kullanan hastalar" maddesini dışlıyor. Ama bu cümle, hasta koşulu taşımayan doğrudan ve koşulsuz bir ilaç-ilaç yasağı.

## UÇ 3
- Belge: heparin_3770c278afd8fe0b
- Alan: interactions (Kortikostereoidler)
- Seçenek a (seçilen): yazılmaz. Seçenek b: "Kortikostereoidler (gluko-)" WARN.
- Alıntı (§4.5 s.6): "Kortikostereoidler (gluko-): Addison hastalığının tedavisinde yerine koyma tedavisi olarak kullanılan hidrokortizon haricinde."
- Neden çözülmüyor: Madde §4.5 etkileşim listesinde istisnasıyla birlikte duruyor. Eylem fiili de etki bildirimi de yok, metin kesik görünüyor. K140-6 (eylemsiz PK) ve D19 bu durumu kapsamıyor.

## UÇ 4
- Belgeler: heparin_3770c278afd8fe0b, riociguat_038dc6737b9d8d48, sinakalset_1a289b2590c15788
- Alan: interactions (sigara / nikotin)
- Seçenek a (seçilen): yazılmaz. Seçenek b: "Nikotin" ya da "sigara" partneri DOSE_LIMIT.
- Alıntılar: heparin §4.5 s.6 "Sigara kullanımı: Nikotin, heparinin antikoagülan etkisini kısmen önleyebilir. Heparin dozu sigara içenlerde artırılabilir."; riociguat §4.4 s.5 "Tedavi sırasında sigara kullanmayı bırakan ya da kullanmaya başlayan hastalarda riociguat dozunun ayarlanması gerekebilir"; sinakalset §4.5 s.5 "Bir hasta sigara içmeye başlar ya da sigara içmeyi bırakır ... doz ayarlaması gerekebilir."
- Neden çözülmüyor: K35 yalnız gıdayı ve bitkiseli dışlıyor, K156-1 yalnız alkolü partner yapıyor. Sigara (yaşam tarzı, nikotin) için karar yok.

## UÇ 5
- Belge: riociguat_038dc6737b9d8d48
- Alan: interactions (HAART üyeleri)
- Seçenek a (seçilen): HAART ile in vitro CYP1A1/CYP3A inhibitörü diye adlandırılan abakavir, rilpivirin, efavirenz, ritonavir, kobikistat, elvitegravir, atazanavir ve darunavir DOSE_LIMIT. Seçenek b: kombinasyon listesindeki dolutegravir, emtrikitabin, lamivudin ve tenofovir de DOSE_LIMIT. Seçenek c: yalnız HAART.
- Alıntı (§4.5 s.9): "Stabil dozlarda güçlü, çok yolaklı CYP (özellikle CYP1A1 CYP3A4) ve P-gp/BCRP inhibitörlerinden alan hastalarda, örneğin HAART'ta bulunduğu gibi DUOPHEAL tedavisi başlandığında hipotansiyon riskini azaltmak için azaltılmış bir başlangıç dozu düşünülmelidir." ve "HAART'ın (abakavir, atazanavir, kobikistat, darunavir, dolutegravir, efavirenz, elvitegravir, emtrikitabin, lamivudin, rilpivirin, ritonavir ve tenofovirin farklı kombinasyonları dahil)"
- Neden çözülmüyor: K168 "belgenin adlandırdığı sınıf üyesi sınıfın eylemini alır" diyor. Ama eylem cümlesi HAART'ın içindeki inhibitörleri hedefliyor. Listedeki NRTI'lar inhibitör diye adlandırılmamış.

## UÇ 6
- Belge: riociguat_038dc6737b9d8d48
- Alan: interactions (UDP-Glikoziltransferazlar (UGT) 1A1 ve 1A9 inhibitörleri; bosentan)
- Seçenek a (seçilen): WARN. Seçenek b: DOSE_LIMIT.
- Alıntı (§4.5 s.6 ve s.7): "Bu maddelerle birlikte uygulama için doz titrasyonu ile ilgili tavsiyeye uyunuz" ve "Bosentan ile birlikte uygulama için doz titrasyonu ile ilgili tavsiyeye uyunuz"
- Neden çözülmüyor: K155-1 ancak doz ayarı ana yönerge olduğunda geçerli (K156-3). Burada ana fiil "uyunuz", nesne ise doz titrasyonu tavsiyesi. Açık bir azaltım ya da artış fiili yok.

## UÇ 7
- Belge: riociguat_038dc6737b9d8d48
- Alan: lab (ALT, AST [3,null) ÜSN; DBil [2,null) ÜSN)
- Seçenek a (seçilen): WARN lab, üç satır. Seçenek b: yazılmaz, yalnız not.
- Alıntı (§4.4 s.5): "Tedavinin başlangıcından önce yükselmiş karaciğer aminotransferaz değerleri (>3 x Normal Üst Sınır (ULN)) veya yükselmiş direkt bilirubin (>2 x ULN) değerleri görülen hastalarda riociguatla klinik deneyim bulunmamaktadır ve bu hastalarda riociguat önerilmez."
- Neden çözülmüyor: K142-15 başlangıç öncesi eşiği lab'e sokmuyor. K156-10 bunu "sağlanmazsa ertelenir" türüne daraltıyor ve "başlanması önerilmez" eşiğini WARN yapıyor, ama lafzen yalnız böbrek eşiği için. Bunun lab eşiğine uygulanıp uygulanmayacağı açık değil.
