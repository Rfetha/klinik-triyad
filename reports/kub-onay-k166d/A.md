# K166d ön-dolum onay kararları: A grubu (paket 0..16, 17 belge)

Karar ajanı: karar-A (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K131, K133, K140-K143, K146, K149-2, K155-K158, K164, K167, K168, K169 (K168-2 ve K169-3 bağlayıcı). Emsaller: `reports/kub-onay-k166c/A.md`, `reports/kub-onay-k166c/B.md`, `reports/kub-onay-k153/B.md`, onaylı taban `rules/kub/onayli/`.
Girdiler: `review-A.md` (sonnet inceleme, 3 Important, 19 Minor) ve okuyucu UÇ kayıtları: `okuyucu-1.md` (paket 0..8, UÇ-1..3), `okuyucu-2.md` (paket 9..17, UÇ-1..5). Baklofen paket 17'dir ve B grubundadır, onun için UÇ bildirilmemişti.
Karar türleri: **ONAY** (taslak kalır; bulgu reddedildi ya da UÇ kuralla kapandı) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider) · **DÜŞÜR** (mükerrer etken).
Her madde için KÜB metni (`text_path`) okundu. `B.md` ve `C.md` bu karar yazılırken henüz yoktu. Bu yüzden ortak okumalar K168-2, K169-3 ve K156-8'e harfiyen bağlandı.
Görev metnindeki doksorubisin bands[0], indapamid K lab, anidulafungin bandı ve roksadustat (statinler, esas belge) bu dilimde değildir. Bu belgeler B ve C gruplarının kapsamındadır.

## Belgeler arası ortak kararlar

- **(A) Esas belge (K8, K154).** Okuyucular pirfenidon ve remifentanil için `scope.json` `doc_id` ile paket belgesinin farklı olduğunu bildirdi. Pirfenidonda scope `2839d1b4ec8ccab6`, paket `0338a504d849ccf4`. Remifentanilde scope `415f72974eed1303`, paket `titck_118e9abf2a281771`. Ancak K154 esas KÜB'ü `rules/kub/primary.json`'dan alır ve paket belgesi iki etkende de `primary.json` `doc_id`'sidir. Seçim gerekçesi `reason: "newer_other_doc"`: `target_doc_id` scope belgesidir, esas seçilen daha yeni bir başka belgedir. Onaylı tabanda bu kalıpla 40 etken durur (tamsulosin, ibuprofen, pemetrekset, diklofenak, levetirasetam vb.). Belge okunabilir durumda (45 KB ve 65 KB metin, §4.1-4.6 tam). K169-1 istisnası yalnız esas belgenin okunamadığı durum içindir. Bu yüzden gerçek UÇ değildir; kaynak belge zaten kullanıcının K8/K154 seçimiyle aynıdır.
- **(B) Alıntı alanı tek başına desteklemeli (kılavuz §3, K122).** §4.3 liste maddesi eylem fiilini taşımıyorsa ("Eşzamanlı siklosporin kullanımında") ve aynı hüküm §4.5'te fiilli bir cümleyle geçiyorsa alıntı o cümleye alınır. Satırın `source` alanı da birlikte değişir. Bu ilkeyle pitavastatin siklosporin ve pirfenidon fluvoksamin düzeltildi. Eylem ve partner değişmedi. §4.1 `indication` alıntısının kapsamı ise düzeltilmez: alan tek kayıtla desteklenir (kılavuz §4), K14'te ölçülmez ve işlevsel etkisi yoktur (k166c C emsali). Rokuronyum, seftibuten, tirzepatid, adenozin ve adrenalin bu ilkeyle ONAY aldı.
- **(C) Koşulla daraltılmış yasak WARN olur (K156-4, K157-1, K167-1).** Bu ilke dört yerde uygulandı:
  - Diyaliz koşullu böbrek kontrendikasyonu: teriflunomid. Meloksikamın ayna emsalidir; K167-1 "diyalize girmeyen ... kontrendikedir" bandını WARN yazdırmıştı.
  - Kullanım amacıyla nitelenmiş yasak: adrenalin fenotiyazinler.
  - Uygulama biçimi etkenin kendisini nitelendiğinde: adenozin "Yalnızca infüzyonlar için" dipiridamol. Burada nitelenen partner değil, adenozinin kendi uygulama biçimidir.
  - Zaman penceresi bir yasağı uzatıyorsa CI kalır (pitavastatin fusidik asit, adenozin ksantinler 24 saat). "Ara verilmesi önerilir" ise yasak değildir, WARN olur (pitavastatin makrolid; onaylı deferasiroks emsali).
- **(D) Lab kesme eşiği.** Koşulsuz "kesilmeli / kalıcı sonlandırılmalı" artı sayı CI olur (D5, K140-5). "Kesilmesi düşünülmelidir", semptom koşullu ya da yeniden başlatma öngörülen kesme WARN lab olur. Emsaller: bosentan [3,5) WARN, eltrombopag [3,null) WARN, k166c B ortak karar 11; statinlerde semptom koşullu CK 5× WARN (K153 B G4: rosuvastatin [5,null), atorvastatin [5,10)). Başlangıç eşiği yazılmaz (K142-15).
- **(E) Sınıf üyesi ve adsız grup satırları (K168-2).** Belgenin "ör./gibi" ya da parantezle adlandırdığı üye, sınıfın eylemini alır. Belgede olduğu gibi adlandırılan adsız etki ya da mekanizma grubu satır olarak kalır. Eksiltili ifade düzeltilmez (K142-16, K147-3). Bu partide adıyla kalanlar: teriflunomid "Diğer BCRP" ve "OATP ailesi" (onaylı leflunomidin "… substratları" yazımı kendi metninde aynen geçiyordu, bu metinde geçmiyor), remifentanil "benzeri sedatif ilaçlar" (nimesulid "benzer antikoagülan ajanlar" emsali), rokuronyum "Proteaz inhibitörleri". Eşleme K138 takma ad tablosunun işidir (koordinatöre not, aşağıda).
- **(F) Önerilen eş ilaç ve sigara (K169-3).** Belgenin önerdiği geri döndürücü ya da tedavi ilacı satır almaz: rokuronyum sugammadeks ve asetilkolinesteraz inhibitörleri, adrenalin klorfeniramin ve sodyum bikarbonat, pomalidomid profilaksi antikoagülanları. Sigara partner değildir (pirfenidon, pomalidomid). Kafein §4.5'te ilaç olarak adlandırılıyorsa WARN olur (adenozin; k166c A no 4 diazepam emsali). Kafeinli yiyecek ve içecek yazılmaz (K35).
- **(G) `normal_max` (K156-8, K168-2).** Değer, belgede açık yazılan en yüksek erişkin günlük değerdir. Hesap gerektiren değer null kalır (K140-2). Erişkin değeri belgede yoksa alan null kalır. On yedi değerin hepsi bu ilkeyle denetlendi ve değişiklik çıkmadı:
  - Değer yazılanlar: modafinil 400, pirfenidon 2400, pitavastatin 4, pomalidomid 4, seftibuten 400 (erişkin dozu 400 mg), teriflunomid 14, alfa lipoik asit 600.
  - Null kalanlar: meropenem (3×2 g, hesap), nifuroksazid (yalnız çocuk dozu), oksolamin (ml, hesap), pentoksifilin (2-3×400 mg), remifentanil, rokuronyum ve adenozin (µg/kg ya da mg/kg), tigesiklin (100 mg yükleme, ardından 2×50 mg), tirzepatid (haftalık), adrenalin (tek doz sınırı).
- **(H) Mükerrer etken: yok.** On yedi etkenin ATC'si onaylı tabanla çakışmıyor (okuyucu-1, okuyucu-2 ve review özeti doğrulandı). Akraba etkenler ayrıdır: teriflunomid L04AK02 ≠ leflunomid, pomalidomid ≠ lenalidomid, pitavastatin ≠ atorvastatin ve rosuvastatin. Bu dilimde DÜŞÜR yok.

## meropenem_1f1177d4ecd29262 · oksolamin_7970e327010c4f6a · pentoksifilin_02cf36c11bbfaedf · pomalidomid_48ce3ce5a4bf684e · alfa-lipoik-asit_c103b4ed3d3e2114

Bu beş belgede review bulgu bildirmedi ve okuyucu UÇ'u yok, bu yüzden karar maddesi yok. `normal_max` ortak karar (G) ile denetlendi. Pomalidomid varfarin WARN satırı onaylı lenalidomid emsaliyle aynı kalıptadır: §4.5 "Deksametazon" altında "Tedavi sırasında varfarin konsantrasyonunun yakından takip edilmesi tavsiye edilir". Satır kalır.

## modafinil_213229623c9b4eab

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[13] CYP3A4/5 substratları WARN, alıntı | → **ONAY** | — | s.5 §4.5 "Klinik etkileşim çalışmaları, en büyük etkilerin ... CYP3A4/5 substratları üzerine olduğunu göstermiştir." Alıntı hem partneri hem in vivo etki bildirimini taşıyor, bu yüzden eylemsiz etki WARN'ı tek başına destekler (K140-6). (Partner, eylem) çifti doğru. |
| 2 | review Minor | interactions[0] "CYP aktivitesini güçlü bir şekilde uyaran ilaçlar" | → **ONAY** | — | s.5'te "CYP akitivitesini" yazım hatası var. Doğru yazım "aktivitesini" aynı belgede geçiyor (s.4 "CYP3A4/5 aktivitesini indükleyerek"). K158'e göre ad düzeltilir, alıntı değişmez. Taslak notu bunu belirtiyor. |

## nifuroksazid_32411083d1acc410

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 3 | okuyucu-1 UÇ-1, review Minor | normal_max_mg_per_day null | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.1 §4.2 yalnız çocuk dozları veriyor ("6 yaşından büyük çocuklar: Günde 3-4 defa 5 mL (600 mg-800 mg)"), s.3'te "Bu tıbbi ürün çocuklarda kullanıma yöneliktir". K156-8 ve K168-2 alanı "en yüksek erişkin günlük değer" olarak tanımlar; erişkin değeri belgede yoksa null kalır (ortak karar (G)). Review'un "hedef popülasyonun değeri" okuması K156-8'in lafzını genişletir ve yeni karar gerektirirdi. "Doktorun tavsiye ettiği doz aşılmamalıdır" sayı vermiyor. Not güncellendi. |

## pi-rfeni-don_0338a504d849ccf4 (pirfenidon)

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 4 | review Minor | interactions[0] Fluvoksamin CI, alıntı ve kaynak | §4.3 s.3 "Fluvoksamin ile eş zamanlı kullanımda" → **DÜZELT** | alıntı §4.5 s.5 "Eş zamanlı fluvoksamin kullanan hastalarda PARVENOS® kontrendikedir (bkz. Bölüm 4.3)."; `source` "KÜB §4.5, s.5" | Ortak karar (B). §4.3 liste maddesinde eylem fiili yok. Eylem (CI) ve partner adı ("Fluvoksamin", ilk geçen yazım, K156-6) değişmedi. Not eklendi. |
| 5 | okuyucu (koordinatör sorusu) | esas belge (scope `2839d1b4ec8ccab6` ≠ paket `0338a504d849ccf4`) | → **ONAY** | — | Ortak karar (A): paket belgesi `primary.json` esasıdır (`newer_other_doc`, SANTA FARMA PARVENOS, KÜB 2026-07-31). Gerçek UÇ değil. |

## pitavastatin_b5de5fa4d50e02e8

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 6 | okuyucu-1 UÇ-2, review Important | lab[2] CK [5,null) ÜSN WARN | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.4 "Tedavi Sırasında: Hastalar açıklanamayan kas ağrılarını ... bildirmeleri yönünde teşvik edilmelidir. CK seviyeleri ölçülmeli ve yükseldiği an (>5x ULN) tedavi kesilmelidir. ... Belirtiler düzelirse ve CK normale dönerse ALIPZA tedavisine 1 mg dozla ve yakın takip ile yeniden başlanması düşünülebilir." CK ölçümü belgede kas belirtisi bildiren hastaya bağlanmıştır (s.3 "CK seviyeleri kas ağrısı, kas hassasiyeti veya güçsüzlüğü bildiren her hastada ... ölçülmelidir"). Kesme de geçicidir, çünkü yeniden başlatma öngörülüyor (K140-5'in "ara ver" sınırına yakın). Bu, rosuvastatin cümlesiyle aynı yapıdır ("Bu hastaların CK düzeyleri ölçülmelidir ... >5xULN ... kesilmelidir"). K153 B G4 kararı semptom koşullu CK 5×'i WARN yazdı (ortak karar (D)). Belge içi tutarsızlık iddiası geçmez: ALT/AST "sürekli 3x ULN’ü aşan hastalarda ... kesilmelidir" cümlesi semptoma bağlı değildir ve yeniden başlatma öngörmez, bu yüzden CI kalır. "CK değerleri >5x ULN ise başlanmamalıdır" başlangıç eşiğidir (K142-15). Not güncellendi. |
| 7 | review Minor | interactions[0] siklosporin CI, alıntı ve kaynak | §4.3 s.3 "Eşzamanlı siklosporin kullanımında" → **DÜZELT** | alıntı §4.5 s.6 "Siklosporin tedavisi gören hastalarda ALIPZA kullanımı kontrendikedir (Bkz. Bölüm 4.3)."; `source` "KÜB §4.5, s.6" | Ortak karar (B). Eylem ve partner değişmedi. Not eklendi. |
| 8 | okuyucu-1 UÇ-3, review | interactions[2] Eritromisin, [3] diğer makrolid grubu antibiyotikler WARN | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.6 §4.5 ve s.5 §4.4: "... kullanımı süresince, ALIPZA kullanımına geçici olarak ara verilmesi önerilir." K131'e göre CI yalnız "kontrendikedir" ya da koşulsuz "kullanılmamalıdır" için verilir; "önerilir" öneri fiilidir. K157-1'in zaman penceresi kuralı var olan bir yasağı uzatır, burada uzatılacak bir yasak yok. Aynı belgede fusidik asit "birlikte kullanılmamalıdır" CI ile ayrışır. Onaylı deferasiroks "ara verilmesi önerilir" WARN emsalidir (ortak karar (C)). Not güncellendi. |

## remifentanil_titck_118e9abf2a281771

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 9 | review Minor | interactions[1] "benzeri sedatif ilaçlar" DOSE_LIMIT | → **ONAY** (review'un "sedatif ilaçlar" önerisi reddedildi) | — | s.14 §4.5 "Benzodiazepinler veya benzeri sedatif ilaçlar: ... Birlikte kullanımın dozu ve süresi sınırlı olmalıdır". Partner, belgenin ifadesidir (K142-16). Onaylı morfin "sedatif ilaçlar" adını kendi metninden ("benzerleri gibi sedatif ilaçlar") almıştı; bu metinde "sedatif ilaçlar" ayrı bir öbek değil. Kalıntı grubu adları tabanda böyle durur (nimesulid "benzer antikoagülan ajanlar", fusidat "benzer etkili antikoagülanlar"). Eşleme K138'in işidir (ortak karar (E)). |
| 10 | review Minor | interactions[3] "inhalasyon ve i.v anestezikleri" WARN | → **ONAY** | — | s.14 "remifentanil, inhalasyon ve i.v anesteziklerinin ve benzodiazepinlerin anestezi için gereken miktarlarını ve dozlarını azaltır ... Bir arada kullanılan SSS depresanı ilaçların dozu azaltılmazsa ... artış görülebilir." İlk cümle bir olgu bildirir, fiil değil. Doz sözcüğü ikinci cümlede koşul yan cümlesindedir, ana fiil "görülebilir"dir (K156-3) → WARN. §4.2'deki %75 azaltım satır üretmez (K168-2). |
| 11 | okuyucu (koordinatör sorusu) | esas belge (scope `415f72974eed1303` ≠ paket `titck_118e9abf2a281771`) | → **ONAY** | — | Ortak karar (A): paket belgesi `primary.json` esasıdır (`newer_other_doc`, POLİFARMA REMANEST, KÜB 2026-10-27). Gerçek UÇ değil. |

## rokuronyum_53d8ab8238a65afd

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 12 | review Minor | indication alıntı kapsamı | → **ONAY** | — | Ortak karar (B), son cümle. |
| 13 | review Minor | interactions[21] "Proteaz inhibitörleri" (+ gabeksat, ulinastatin) WARN | → **ONAY** | — | s.7 "- Proteaz inhibitörleri (gabeksat, ulinastatin)". Ad belgenin ifadesidir, örnekler ayrı partnerdir (K140-3, K142-16). Koordinatöre not: K138 bu satırı HIV proteaz inhibitörlerine açmamalı, yalnız gabeksat ve ulinastatin olarak sınırlamalıdır. |
| 14 | okuyucu-2 UÇ-1, review | antikolinesteraz inhibitörleri (yazılmadı) | → **ONAY** (UÇ kuralla kapandı, seçenek b) | — | s.6 §4.5 "Etki artışı: - Halojenize uçucu anestetik ajanlar ROCUREX’in nöromüsküler bloğunu kuvvetlendirirler. ... Antikolinesteraz inhibitörleri ile bloğun geri dönmesi engellenebilir." Cümle halojenize ajan maddesinin devamıdır, maddenin partneri halojenize ajanlardır (K155-2: başlığın kapsamı bir sonraki maddeye kadardır). Antikolinesterazlar roküronyumun etkisini artırmaz, bloğu geri döndürür; belge onları §4.4 s.4'te geri döndürücü ajan olarak öneriyor ("sugammadeks ya da asetilkolinesteraz inhibitörleri"). Önerilen ilaç satır almaz (K169-3, ortak karar (F)). Antikolinesteraz ile roküronyum çifti için ayrıca eylem ya da etki bildirimi yok (K168-2). Not güncellendi. |

## seftibuten_307cd99ef047a3c6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 15 | review Minor | indication alıntı kapsamı | → **ONAY** | — | Ortak karar (B), son cümle. OCR bozuk metinde daha geniş alıntının birebirliği de ayrı bir risk olurdu. |

## teriflunomid_731ec2087b26af0c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 16 | okuyucu-2 UÇ-2, review Important + Minor | bands[0] [null,30) CI (alıntı §4.3 madde parçası); `source` "KÜB §4.5, s.7" | → **DÜZELT** (UÇ kuralla kapandı, review'un b seçeneği) | bands[0] [null,30) **WARN**; alıntı §4.2 s.2 "Şiddetli böbrek yetmezliğine sahip olup diyalize giren hastalar değerlendirilmemiştir. Teriflunomid, bu popülasyonda kontrendikedir (bkz. Bölüm 4.3)."; `source` "KÜB §4.2, s.2"; [30,90) NO_ISSUE kalır | s.2 §4.2'de iki hüküm var: "Hafif, orta veya şiddetli böbrek yetmezliğine sahip olup diyalize girmeyen hastalar için doz ayarlaması gerekli değildir" ve diyalize girenler için "kontrendikedir". Kontrendikasyon diyaliz koşuluyla daraltılmış, bu yüzden WARN olur (K156-4, K157-1). K167-1 bunun ayna durumunda (meloksikam "diyalize girmeyen ... kontrendikedir") WARN'a karar vermişti, P18 kural 10 böylece emsalle kapanır. Okuyucunun K37 gerekçesi uygulanmaz: K37 aynı popülasyona düşen iki hükümden ağır olanı seçtirir, burada popülasyonlar diyalizle ayrılıyor. CI yazılsaydı diyalize girmeyen G4 hastası belgenin "doz ayarı gerekmez" hükmüne karşın CI alırdı. Aynı bantta NO_ISSUE ile WARN'dan ağır olan WARN'dır. Alıntı eylemi taşıyan §4.2 cümlesine alındı (K122). `source` böbrek bandının bölümüne düzeltildi (kılavuz §4; k166c heparin emsali). Not güncellendi. |
| 17 | okuyucu-2 UÇ-3, review Important | lab [] | → **DÜZELT** (UÇ kuralla kapandı, seçenek b) | lab[0] ALT [3,null) `uln_multiple: true` **WARN**; alıntı §4.4 s.3 "Artan karaciğer enzimleri (NÜL’nin 3 katından fazla) doğrulandığı takdirde teriflunomid tedavisinin kesilmesi düşünülmelidir." | Sayı (NÜL'nin 3 katı) ve eylem (kesme) belgede açıktır; belirsizlik yalnız fiilin gücünde ve ölçünün adındadır. Ölçü: belge "karaciğer enzimleri"ni ALT/SGPT izlem maddesinin altında kullanıyor (s.3 "Alanin aminotransferaz / serum glutamik pirüvik transaminaz (ALT/SGPT) o Karaciğer enzimleri ... değerlendirilmelidir"; "NÜL 2 ve 3 katı olan ALT (SGPT) artışları"). Çeviri kılavuz §4 lab ("SGPT → ALT") kapsamındadır. Belge AST izlemiyor, bu yüzden yazılmadı. Eylem: "kesilmesi düşünülmelidir" kesin bir durdurma değildir, D5/K140-5'in CI'si için "kesilmeli" gerekir. Koşullu kesme eşiği WARN lab olur (ortak karar (D); bosentan, eltrombopag emsali; kılavuz §6 "en açık okunan haliyle yaz ve notla"). ÜSN katında lower = a (K141-9). Onaylı leflunomid (ana bileşik) aynı eşiği "kesilmeli" fiiliyle CI yazmıştı; bu metin daha yumuşak olduğu için WARN yazıldı. Not güncellendi. |
| 18 | okuyucu-2 UÇ-4, review | diğer hepatotoksik ilaçlar, alkol (yazılmadı) | → **ONAY** (UÇ kuralla kapandı, seçenek b) | — | s.3 §4.4 "... karaciğer enzim artışı ve DILI riski, önceden karaciğer bozukluğu olan hastalarda, diğer hepatotoksik ilaçlarla eş zamanlı tedavide ve/veya önemli miktarlarda alkol tüketiminde daha yüksek olabilir. Dolayısıyla hastalar karaciğer hasarının belirtileri ve semptomları açısından yakından izlenmelidir." Bu bir §4.4 risk faktörü listesidir. İzlem eylemi bütün hastalara yöneliktir, listedeki ilaç ya da alkol için ayrı bir fiil yoktur (K141-10, K156-2). K156-1 yalnız kendi eylem cümlesiyle geçen alkolü partner yapar; onaylı leflunomid alkol satırı ayrı bir "alkol kullanımından kaçınılmalıdır" cümlesine dayanıyordu, bu metinde öyle bir cümle yok. s.3'teki "öncesinde karaciğer bozukluğu olan hastalara diğer potansiyel hepatotoksik ilaçlarla birlikte verildiğinde ... ek izlem düşünülmelidir" cümlesi hasta koşuluna bağlıdır (K156-2). Not güncellendi. |
| 19 | review Minor | interactions[39] "Diğer BCRP", [45] "OATP ailesi" DOSE_LIMIT | → **ONAY** (review'un "… substratları" önerisi reddedildi) | — | s.8 "Diğer BCRP (örn., ...) ve özellikle HMG-CoA redüktaz inhibitörleri olmak üzere OATP ailesi (örn. ...) substratları için". "Diğer BCRP substratları" ve "OATP ailesi substratları" bu metinde aynen geçmiyor; kılavuz §4 "KÜB'de aynen geçmeyen ad kurma" der, eksiltili ifade düzeltilmez (K147-3, K142-16). Leflunomidin adı kendi metninde aynen yazılıydı. Koordinatöre not: K138'de "Diğer BCRP" → "Diğer BCRP substratları" ve "OATP ailesi" → "OATP ailesi substratları" takma adları. |
| 20 | review Minor | interactions[19] etinilestradiol, [20] levonorgestrel WARN | → **ONAY** | — | s.7'de eylemsiz PK artışı var (1,58 / 1,54 kat; 1,33 / 1,41 kat) → WARN (K140-6). Cümlede "beklenmese de" geçiyor ama ardından "göz önünde bulundurulmalıdır" eylemi gelir, bu yüzden K156-5'in dışlaması uygulanmaz. Bileşenler sınıftan ayrı partnerdir (K141-12). |

## tigesiklin_0f01ab1e348d9685

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 21 | review Minor | hypersensitivity "tetrasiklin sınıfı antibiyotikler" (yazılmadı) | → **ONAY** (review reddedildi) | — | s.2 §4.3: "TYGACIL, aşağıdaki durumlarda kontrendikedir. Etkin maddeye veya ... aşırı duyarlılık." Ardından ayrı paragraf: "Tetrasiklin sınıfı antibiyotiklere karşı aşırı duyarlılık gösteren hastalar, tigesikline karşı aşırı duyarlılık gösterebilir." İkinci paragraf kendi fiilini ("gösterebilir") taşıyan bir etki bildirimidir, liste maddesi değildir. Başlığın "kontrendikedir" eylemi fiilli maddeye geçmez (K155-2 ilkesi). Kılavuz §4 yalnız "§4.3'te kontrendikasyon olarak sayılan" maddeleri yazdırır. Famotidin ("... kullanılmamalıdır") ve amikasin ("... kontrendikasyon") emsallerinde çapraz duyarlılık cümlesi eylem taşıyordu, burada taşımıyor. Yazılsaydı tetrasikline alerjik hastada belgede olmayan bir kontrendikasyon üretilirdi. |

## tirzepatid_4c7eef3d73bf5ca2

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 22 | review Minor | indication alıntı kapsamı | → **ONAY** | — | Ortak karar (B), son cümle. Diğer alanlar review ile doğrulandı. Gebelik "kesilmelidir" → CI (K156-11) ve `conflicts` kaydı doğru. |

## adenozin_141a62dfea9b6682

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 23 | review Minor | indication alıntı kapsamı | → **ONAY** | — | Ortak karar (B), son cümle. |
| 24 | review Minor | interactions[1] kafein WARN | → **ONAY** | — | s.7 §4.5 "Adenozin dipiridamol, kafein ve teofilinle etkileşir." Kafein ilaç etkileşimi olarak adlandırılmıştır → eylemsiz WARN (K140-6; k166c A no 4 diazepam kafein emsali). "Kafeinli yiyecek ve içecekler alınmamalıdır" gıdadır, doğru biçimde yazılmadı (K35). Ortak karar (F). Ayrıca denetlendi: §4.3'teki "Yalnızca infüzyonlar için − Dipiridamolle eş zamanlı tedavi" adenozinin kendi uygulama biçimiyle nitelendiği için WARN olur. §4.5'teki "dipiridamol kesilmeli veya adenozin dozu büyük ölçüde azaltılmalıdır" cümlesi ise DOSE_LIMIT verir (K155-1), satırda ağır olan DOSE_LIMIT kalır. Ksantinlerde "24 saat önce kullanımı durdurulmalıdır" zaman pencereli koşulsuz bir yasaktır, CI kalır (K157-1). Taslak böyle duruyor. |

## adrenalin_57ceaf7058757e04

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 25 | review Minor | indication alıntı kapsamı | → **ONAY** | — | Ortak karar (B), son cümle. |
| 26 | review Minor | interactions[2] fenotiyazinler alıntısı (§4.3 uzun cümle) | → **ONAY** | — | §4.3 s.4 cümlesi partneri ve hükmü birlikte taşır, bu yüzden alan tek başına desteklenir. Pitavastatin ve pirfenidondaki fiilsiz madde durumundan farklıdır. "hipertansiyonu" belgenin yazımıdır, alıntı değişmez (kılavuz §3). §4.5 s.7'deki eş hüküm nota yazılmıştır. |
| 27 | okuyucu-2 UÇ-5, review | interactions[2] fenotiyazinler WARN | → **ONAY** (UÇ kuralla kapandı, seçenek b) | — | §4.3 s.4 "... fenotiyazinlerin neden olduğu dolaşım kollapsı veya hipertansiyonu önlemek amacıyla kullanımda kontrendikedir" ve §4.5 s.7 "... hipotansiyonu önlemek için kullanılmamalıdır". Yasak, adrenalinin belirli bir amaçla kullanımını hedefler; fenotiyazin alan hastada başka bir endikasyonla (anafilaksi) kullanımı yasaklamaz. K157-1 "koşul yasağı daraltıyorsa WARN" der. Amaç koşulu partneri tanımlamaz (K157-1'deki "oral midazolam" tipi değil) ve zaman penceresi de değildir. Sayılan koşul türleri (hasta koşulu, doz, yol, zaman) ilkenin örnekleridir, kapalı bir liste değildir (ortak karar (C)). Not güncellendi. |

## UÇ listesi (yazara)

Yok. Okuyucuların bu dilime düşen 7 UÇ'unun hepsi kuralla ve emsalle kapandı: okuyucu-1 UÇ-1..3 ve okuyucu-2 UÇ-1..2, UÇ-3..5 (no 3, 6, 8, 14, 16, 17, 18, 27). Koordinatörün sorduğu esas belge farkı (pirfenidon, remifentanil) da K154 ile kapandı (no 5, 11).

Koordinatöre not:
1. **Okuyucunun güvenli seçiminden ayrılan DÜZELT'ler.** Yazar farklı okursa en olası aday UÇ'lar bunlardır.
   - no 16, teriflunomid [null,30): okuyucu CI yazmıştı, WARN'a çekildi. Dayanak K167-1 meloksikam emsalinin aynasıdır. Seçenekler: a) CI, b) WARN (uygulandı), c) bant yazma.
   - no 17, teriflunomid ALT [3,null): okuyucu yazmamıştı, WARN eklendi. Seçenekler: a) CI (leflunomid emsali), b) WARN (uygulandı), c) yazma.
2. **Okuyucunun güvenli seçimini koruyan ama review'un karşı görüş bildirdiği tek madde.** no 6, pitavastatin CK: D5 lafzı CI'ye, statin emsali (K153 G4) WARN'a işaret ediyor. Emsal uygulandı.
3. **K138 takma ad tablosu için.** Şu adlar 9.10 eşleşmeyen partner ölçümünde görünecek:
   - "Diğer BCRP", "OATP ailesi" (teriflunomid)
   - "benzeri sedatif ilaçlar" (remifentanil)
   - "Proteaz inhibitörleri": yalnız gabeksat ve ulinastatin, HIV PI'ları değil (rokuronyum)
   - "CYP aktivitesini güçlü bir şekilde uyaran ilaçlar" (modafinil)
   - "fotosensitiviteye yol açtığı bilinen diğer tıbbi ürünler" (pirfenidon)
   - "miyopati yaptığı bilinen ilaçlar" (pitavastatin)
4. **Bu ajanın yapmadığı değişiklikler.** Çalışma ağacında başka ajanlar ya da koordinatör tarafından yapılmış değişiklikler görülüyor. `_packets.json` ve `scope_k166d.json` değişmiş; hiyosin-n-butilbromür, ibandronat ve metilprednizolon taslakları silinmiş. Bunlar B/C dilimindeki mükerrer kararlarıdır, bu ajan dokunmadı. Bu dilimin 17 belgesi pakette duruyor ve `validate` onları buluyor.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| meropenem | 0 | 0 | 0 | 0 |
| modafinil | 2 | 0 | 0 | 0 |
| nifuroksazid | 1 | 0 | 0 | 0 |
| oksolamin | 0 | 0 | 0 | 0 |
| pentoksifilin | 0 | 0 | 0 | 0 |
| pirfenidon | 1 | 1 | 0 | 0 |
| pitavastatin | 2 | 1 | 0 | 0 |
| pomalidomid | 0 | 0 | 0 | 0 |
| remifentanil | 3 | 0 | 0 | 0 |
| rokuronyum | 3 | 0 | 0 | 0 |
| seftibuten | 1 | 0 | 0 | 0 |
| teriflunomid | 3 | 2 | 0 | 0 |
| tigesiklin | 1 | 0 | 0 | 0 |
| tirzepatid | 1 | 0 | 0 | 0 |
| adenozin | 2 | 0 | 0 | 0 |
| adrenalin | 3 | 0 | 0 | 0 |
| alfa lipoik asit | 0 | 0 | 0 | 0 |
| **toplam (27 madde, 17 belge)** | **23** | **4** | **0** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166d/`):
- Hem `.json` hem not:
  - teriflunomid: bands[0] CI → WARN, alıntı §4.2, `source` "KÜB §4.2, s.2", lab[0] ALT [3,null) WARN eklendi
  - pitavastatin: interactions[0] alıntı ve kaynak §4.5 s.6
  - pirfenidon: interactions[0] alıntı ve kaynak §4.5 s.5
- Yalnız not (UÇ kapanış metni): nifuroksazid, rokuronyum, adrenalin. Pitavastatin ve teriflunomid notları da kapanış metniyle güncellendi.

Doğrulama: 17 belgenin her biri için `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166d/_packets.json` çalıştırıldı ve hepsi çıkış 0 verdi. Her belgede çıktı aynıydı: şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0. Yeni alıntıların hepsi metinde boşluk-normalize birebir arandı ve bulundu.
