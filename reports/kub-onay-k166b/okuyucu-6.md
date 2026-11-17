# K166b okuyucu 6: uç durumlar (dilim 42-49)

Belgeler: progesteron, tramadol, trimebutin, bosentan, fingolimod, traneksamik asit, apremilast, asetilsalisilik asit. Taslaklarda güvenli seçenek uygulandı; ayrıntı ilgili `.notes.json` dosyalarında.

## UÇ 1: progesteron_b19d568871fb0905 · `pregnancy`
- Seçenek a (uygulandı): `null`. §4.6 sınırlayıcı hüküm vermiyor; ürün erken gebelikte luteal destek için endike (12. haftaya kadar).
- Seçenek b: `CONTRAINDICATED` (K156-11, §4.3'teki en ağır hüküm).
- Alıntı (§4.3 s.2): "Bilinen gecikmiş düşük veya ektopik gebelik"
- Neden çözülmüyor: K156-11 gebelik için §4.3'teki en ağır hükmün yazılmasını istiyor. Ama bu §4.3 maddesi gebeliğin kendisini değil, belirli bir gebelik komplikasyonunu tanımlıyor. K140-8 (yalnız izin veren cümle → null) ise yalnız §4.6 için yazılmış.

## UÇ 2: bosentan_4f479e4ae227bec3 · `lab` (ALT, AST)
- Seçenek a (uygulandı): [3,5) `WARN`, [5,8) `CONTRAINDICATED`, [8,null) `CONTRAINDICATED`.
- Seçenek b: [3,null) `CONTRAINDICATED` (§4.3 kontrendikasyonu bant olarak).
- Alıntılar: §4.3 s.3 "Normalin üst limitinden 3 kat daha fazla olan karaciğer aminotransferaz başlangıç değerleri: aspartat aminotransferaz (AST) ve/veya alanin aminotransferaz (ALT)". §4.4 s.4 tablosu: >3-≤5 için "DİAMOND tedavisine azaltılmış dozda devam edilmesi veya DİAMOND uygulamasının durdurulmasına bireysel bazda karar verilmelidir"; >5-≤8 için "doğrulanması halinde tedavi durdurulmalı".
- Neden çözülmüyor:
  - K142-15 başlangıç eşiklerini lab dışında bırakıyor. K156-10 ise bu dışlamayı yalnız "sağlanmazsa ertelenir" türüne daraltıyor. Bu eşik ise §4.3'te koşulsuz bir kontrendikasyon olarak yazılmış.
  - Ek sorun: >5-≤8 satırı "durdurulmalı" diyor, ama değerler düzelince yeniden başlamaya izin veriyor. D5'e göre bu bir "durdur" (`CONTRAINDICATED`) mı, yoksa "ara ver" (yazılmaz) mı?

## UÇ 3: bosentan_4f479e4ae227bec3 · `interactions[1]` glibenklamid
- Seçenek a (uygulandı): `CONTRAINDICATED`. Alıntı yalnız s.8 parçası: "kombinasyon kullanılmamalıdır (Bkz. Bölüm 4.4)." Partner adı bu parçada geçmiyor.
- Seçenek b: `WARN`, §4.4 s.6 alıntısıyla: "DİAMOND’ın glibenklamid, flukonazol ve rifampisin ile birlikte kullanımı tavsiye edilmez."
- Neden çözülmüyor: §4.5 cümlesi ("Bu bağlamda, bu / kombinasyon kullanılmamalıdır") s.7 ile s.8 arasında bölünüyor. Ağır eylemin cümlesinde partner adı alıntıya sığmıyor. K157-2 (partner adı eylem cümlesinden alınır) ile sayfa kuralı çatışıyor.

## UÇ 4: bosentan_4f479e4ae227bec3 · `interactions[14-17]` CYP3A4 indükleyiciler, karbamazepin, fenobarbital, fenitoin
- Seçenek a (uygulandı): `WARN`.
- Seçenek b: hiç yazmamak (D19, K142-14).
- Alıntı (§4.5 s.8): "Diğer CYP3A4 indükleyicilere (karbamazepin, fenobarbital, fenitoin, St. John's Wort) ait veri yoktur ama beraber kullanılmaları durumunda bosentana sistemik maruz kalmada azalmaya sebep olması beklenir. Klinik olarak anlamlı bir etki azalması göz ardı edilemez."
- Neden çözülmüyor: Cümle "veri yoktur" diyor, bu D19'daki "test edilmemiştir" türüne benziyor. Ama in vivo rifampisin bulgusundan çıkarım yapıyor ve açık bir klinik uyarı içeriyor. D19 bu karışık türü kapsıyor mu, belli değil.

## UÇ 5: fingolimod_2828947e87089267 · `interactions[2]` kortikosteroidler
- Seçenek a (uygulandı): `CONTRAINDICATED`. Ağır eylem esas alındı (K141-12); çelişki `conflicts` alanına yazıldı.
- Seçenek b: `WARN`.
- Alıntılar:
  - §4.5 s.14: "Anti-neoplastik, immünosupresif (kortikosteroidler dahil) veya immün düzenleyici tedaviler ... eşzamanlı olarak kullanılmamalıdır."
  - §4.4 s.11: "Kortikosteroidlerle eşzamanlı uzun süre tedavi kullanma kararı dikkatle değerlendirildikten sonra alınmalıdır."
  - §4.5 s.14: "kısa bir kortikosteroid kürünün eşzamanlı olarak uygulanması, genel enfeksiyon oranını artırmamıştır."
- Neden çözülmüyor: Belge kendi içinde çelişiyor. Ağır eylem kuralı `CONTRAINDICATED` veriyor. Oysa §4.4 kortikosteroidle birlikte kullanıma dikkat koşuluyla izin veriyor, §4.5 de kısa kürün güvenli olduğunu bildiriyor. Bu, koşulu daraltan bir ifade gibi okunabilir (K157-1).

## UÇ 6: traneksamik-asit_055a9b73fcf22724 · `bands` (CrCl <30)
- Seçenek a (uygulandı): sayısal tablo esas alındı: [null,15) `WARN`, [15,31) `WARN`, [31,76) `WARN`. Dozlar mg/kg ve doz aralığı olarak verilmiş, günlük mg yok; bu yüzden `DOSE_LIMIT` değil.
- Seçenek b: [null,30) `CONTRAINDICATED` (§4.3 sözel KDIGO bandı) ve [31,76) `WARN`.
- Alıntılar:
  - §4.3 s.5: "Birikme riski nedeniyle şiddetli böbrek yetmezliğinde kontrendikedir."
  - §4.2 s.4: "30-15 mL/dak 24 saat arayla 10 mg/kg", "<15 mL/dak 48 saat arayla 10 mg/kg"
  - §4.4 s.7: "Ağır böbrek yetmezliği durumunda ... doz azaltılmalıdır"
- Neden çözülmüyor: §5'e göre sayısal bant sözel banda üstündür. K37'ye göre ise ağır eylem öne geçer. Belge şiddetli böbrek yetmezliği için hem kontrendikasyon hem doz şeması veriyor.

## UÇ 7: traneksamik-asit_055a9b73fcf22724 · `interactions[0-1]` hormonal doğum kontrolü / oral kontraseptif
- Seçenek a (uygulandı): iki ayrı partner yazıldı: "Hormonal doğum kontrolü" `CONTRAINDICATED`, "oral kontraseptif" `WARN`. Çelişki `conflicts` alanına yazıldı.
- Seçenek b: "oral kontraseptif" de `CONTRAINDICATED` (üye, sınıfın ağır eylemini alır).
- Alıntılar:
  - §4.6 s.8: "Hormonal doğum kontrolü kullanan kadınlarda traneksamik asit kullanımı tromboemboli riskini arttırdığından kombine kullanım kontrendikedir."
  - §4.4 s.7: "Tromboz artış riski nedeniyle oral kontraseptif kullanan hastalarda traneksamik asit dikkatle uygulanmalıdır."
- Neden çözülmüyor: K141-12'ye göre sınıf ile üyesi ayrı partnerdir. Ama aynı belge aynı ilaç grubuna iki farklı eylem veriyor. Üyenin sınıfın eylemini devralıp devralmayacağını hiçbir kural söylemiyor.
