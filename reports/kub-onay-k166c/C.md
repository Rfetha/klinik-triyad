# K166 c partisi ön-dolum onay kararları: C grubu (paket 34..49, 16 belge)

Karar ajanı: opus-karar-C (K148 yolu; K153, K162, K166). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164, K167, K168; emsal biçim `reports/kub-onay-k166b/C.md`.
Girdiler: `reports/kub-onay-k166c/review-C.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-5.md` (paket 34..41) ve `okuyucu-6.md` (paket 42..49).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kural ya da emsalle değişti) · **UÇ** (kurallar iki yönü de destekliyor; taslakta güvenli seçenek, yazara sorulur) · **DÜŞÜR** (mükerrer etken).
Her karar için KÜB metni (`sources/kub/txt/<id>.txt`) yeniden okundu. `reports/kub-onay-k166c/A.md` bu rapor yazılırken yoktu; `B.md` yalnız giriş bölümüyle vardı ve ortak kararlarında "K168-2 ve K156-8 harfiyen" diyor. Aşağıdaki ortak kararlar bu okumayla ve k166b A/B ortak kararlarıyla aynıdır.

## Ortak kararlar

1. **`normal_max_mg_per_day` (K156-8, K168-2).** Değer belgenin izin verdiği en yüksek erişkin günlük dozdur; endikasyona özgü daha düşük tavan nota gider. Kaynak emsaller: k166b lamotrijin 700 ("ihtiyaç duyarlar"), k166b A ortak (A), k166b B ortak 2. "Maksimum / aşmamalı" ile verilen değer, aynı belgenin başka bir erişkin rejiminde açıkça yazılı daha yüksek günlük dozun altında kalıyorsa yüksek değer yazılır (karbamazepin 2000). Artış tavanı ("X'e kadar yükseltilebilir", K157-3) açık üst sınır sayılır. Bu tavan hesapsız okunamıyorsa (çarpan, "3x200 mg") değer null olur, çünkü daha düşük önerilen doz yazılırsa belgenin izin verdiği doz aşım gibi görünür (akarboz null, fusidat 1500 → null). "Klinik çalışmalarda maksimum doz ... belirtilmiştir / kullanılan maksimum doz" "maksimum" sözcüğünü taşır, K156-8 lafzına girer (lantanyum 3750, lisinopril 80). Titrasyonla aşılan başlangıç aralığının üst ucu ve "ortalama" doz üst sınır değildir (sevelamer null).
2. **Adsız grup satırları (K168-2, K142-16).** Belgenin etki, mekanizma ya da endikasyonla adlandırdığı grup satırları kalır: sevelamer "Biyoyararlanımının azalmasıyla ...", apomorfin "Parkinson hastalığının tedavisi için eş zamanlı ilaçlar", lamivudin "organik katyonik ...", lantanyum "Antasitler ile etkileştiği bilinen bileşikler", lisinopril "antihipertansif ajanlar". Tablo biçimindeki satır başı kategori etiketleri ("Antibiyotikler:", "Antidepresanlar:") partner değildir. Etiket altında sayılan kapalı listenin başlığıdır. Etkileşimi bildirilen küme etiketin bütünü değil, altında adı geçenlerdir. K140-3 "sınıf + ör./gibi" yapısı bu biçimi kapsamaz. Etiketi yazmak bütün sınıfı belgenin söylemediği bir eyleme genişletir (K24; k166a B (e) niteleyicisi bölünen sınıf emsali). Belgenin kendi adlandırdığı alt sınıflar ("Makrolid antibiyotikler", "Azoller", "Oral antikoagülanlar") yazılır.
3. **Sınıf üyesi sınıfın eylemini alır (K168-2).** Üyenin kendi daha ağır hükmü varsa ağır olan kalır (K141-12). 16 belgede aynı alıntıya bağlı satırlar arasında eylem farkı ve aynı belgede tekrar eden partner tarandı, bulgu yok.
4. **Kaynak bölüm (K168-2).** 16 belgedeki bütün etkileşim satırlarının `field_sources.section` değeri 4.3, 4.4 ya da 4.5 ve `source` ile aynı. §4.2 ve §4.6 kaynaklı satır yok.

## posakonazol_7e337a16481c4c2d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M1 | interactions[9] CYP3A4 yoluyla metabolize olan HMG-CoA redüktaz inhibitörleri, alıntı | s.7 başlık alıntısı → **DÜZELT** | alıntı §4.5 s.8 "Posakonazol ile tedavi sırasında, bu HMG-CoA redüktaz inhibitörleri ile yapılan tedavi, artan plazma seviyelerinin rabdomiyolize yol açabilmesi nedeniyle kesilmelidir (bkz.Bölüm 4.3)."; `source` "KÜB §4.5, s.8" | Eski alıntı yalnız başlıktı ve eylem fiili taşımıyordu. Kılavuz §3'e göre alıntı alanı tek başına desteklemelidir. Eylem s.8'de, partner adı s.7 başlığında, alıntı da sayfa işaretini içeremez. Eylemi taşıyan parça alındı (k166b C bosentan glibenklamid emsali). Değer CI aynı kaldı. Üç statin §4.3 s.4 ile ayrıca CI. |
| 2 | review | interactions[14] venetoklaks | WARN → **ONAY** | — | §4.3 s.4 "Kronik Lenfositik Lösemi (KLL) hastalarında venetoklaksın başlangıç ve doz titrasyon fazı sırasında birlikte uygulama". Yasak hasta koşulu (KLL) ve tedavi fazıyla daraltılmış, bu yüzden WARN (K156-4, K157-1). |
| 3 | review | interactions[43] "CYP3A4'ün sübstratları olan antiretroviral ajanlar" | → **ONAY** | — | Ad, alıntıdaki yazımla ("sübstratları") zaten aynı (K142-16, K157-2). Review'un gördüğü fark taslakta yok. |

Öteki alanlar review ile aynı: [null,50) CrCl WARN; normal_max 300 (erişkin idame tek değer; "maksimum 300 mg" pediyatrik); gebelik WARN; oral doğum kontrol (§4.6) yazılmadı.

## sefepim_7a41eed70f1a9c3e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-5 UÇ1, review M1 | bands[3] [51,60) WARN | → **DÜZELT** (silindi) | bands 3 öğe: [null,11), [11,30), [30,51) WARN | Tablo 2 (§4.2 s.5) ">50" satırını normal idame dozu sayıyor. §4.4 s.6 "(kreatinin klerensi ≤ 50 ml/dakika) ... ROXİPİME dozu ayarlanmalıdır" aynı eşiği veriyor. 60 eşiği yalnız §4.4 s.7 "Yaşlılarda kullanımı" paragrafındaki tek cümlede geçiyor. Kılavuz §4 `conflicts` örneği bu durumu doğrudan çözer: tablo ile dipnot farklı eşik verdiğinde tablo esas alınır. K155-3'e göre normal satır bant yazılmaz. Taslaktaki `conflicts` cümlesi "tablo esas alındı" deyip bandı ekliyordu, iç tutarsızdı. Cümle yeni karara göre yeniden yazıldı, not güncellendi. |

Öteki alanlar review ile aynı: dört enfeksiyon sütunlu tablo tek günlük doz vermediğinden WARN (K164); normal_max null ("her 8 saatte bir 2 g" hesap); gebelik WARN; karıştırma yasağı satırları WARN (K164).

## sevelamer_c57eb974dbe5bacc

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review | lab[0] IP [null,1.78) WARN | → **ONAY** | §4.2 s.2 "... serum fosfor düzeyi < 1,78 mmol/l olan ve diyaliz almayan erişkin hastalarda ... henüz önerilmemektedir". "Önerilmez" eşiği WARN'dır (K156-10). Hasta koşulu yasağı daraltıyor, sonuç yine WARN (K156-4). Birim Özarda IP mmol/L. "Diyaliz almayan" koşulu kayda geçmiyor, not bunu söylüyor. |
| 2 | review | normal_max null | → **ONAY** | Ortak karar 1. "önerilen başlangıç dozu günlük 2,4 g ile 4,8 g" titrasyon öncesi, sonra 0,8 g adımlarla titrasyon var. "beklenen günlük ortalama doz yaklaşık 6 g" üst sınır değil. "Maksimum" yok. 4800 yazılsaydı olağan 6 g idame aşım gibi görünürdü. |
| 3 | review | interactions[1]-[3] mikofenolat mofetil, siklosporin, takrolimus WARN | → **ONAY** | §4.5 s.5 "Etkileşim olasılığı göz ardı edilmediğinden ... kan konsantrasyonlarının yakından takip edilmesi düşünülmelidir". Cümlede açık izlem fiili var. Belge "klinik önem yok" demiyor, yalnız komplikasyon bildirilmediğini söylüyor. K142-14 ve K156-5 dışlamaları uygulanmaz. |
| 4 | review | interactions[7] adsız grup | WARN → **ONAY** | Ortak karar 2. Alıntıda eylem fiili var ("alınmalıdır ... izlemeyi göz önünde bulundurmalıdır"). |

## sisplatin_44c73caae78d3c2b

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review | interactions[2] fenitoin | WARN → **ONAY** | Yasak iki yerden de daraltılmış. §4.3 s.4 "Profilaktik kullanımda fenitoin ...", §4.5 s.9 "fenitoinle yeni bir antikonvülsan tedaviye başlanması kesinlikle kontrendikedir". Biri kullanım amacıyla, öbürü "yeni başlama" zamanıyla nitelenmiş, bu yüzden WARN (K156-4, K157-1). Mevcut fenitoin için cümle eylemsiz ("azaltabilir"). Sarı humma aşısı koşulsuz ("kesinlikle kontrendikedir", s.9), CI kalır. Fark kuraldan doğuyor. |

Öteki alanlar review ile aynı: [null,60) CrCl CI (§4.3 koşulsuz); lab [] (kür öncesi eşikler, K142-15); gebelik CI.

## trimetazidin_8da7c0f995a27b11

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-5 UÇ2, review I1 | bands[0] [null,30) WARN | → **DÜZELT** (silindi) | bands [] | Alıntı yalnız "30 mL/dak)." (§4.3 s.2). Ölçü adı, karşılaştırma işareti ve eylem fiili yok. Değer alıntıdan okunamıyor (kılavuz §2-§3, K24). |
| 2 | review I2 | bands[1] [30,61) WARN | → **DÜZELT** (silindi) | bands [] | Alıntı "hastalarda (kreatinin klerensi 30-60 mL/dak tablettir (1 x 35 mg)." iki ayrı satırın parçası, eylemi ve günlük dozu taşıyan metin kayıp. WARN bir hükümden gelmiyor, "okunamadı" yerine geçiyordu. |
| 3 | review I2 | measure CrCl | → **DÜZELT** | null | Bant kalmadı (kılavuz §4 `measure`). `field_sources` bands[0], bands[1], measure silindi. |
| 4 | review I3 | esas belge seçimi | → **UÇ** | taslak: bands [], measure null, öteki alanlar null/[] | Metin 3,5 KB. §4.1, §4.3, §4.4, §4.5 ve §4.6 OCR kaybıyla okunamıyor. Taslak bu hâliyle onaylı tabana girerse etken kuralsız görünür. Belge değişimi K8 esas KÜB seçimini değiştirir, bu karar okuma kurallarının dışındadır. Aşağıda "Yazara giden uç durum" bölümüne bakın. |

## akarboz_8b15f2012f8d3337

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | normal_max null | → **ONAY** | Ortak karar 1. §4.2 s.1 "Nadiren günlük akarboz dozunun 3x200 mg’a kadar yükseltilmesi gerekebilir" açık bir erişkin artış tavanı (K157-3). Tavan hesapsız okunamıyor (3×200, K140-2). "Ortalama günlük doz 300 mg" ortalamadır ve tavanın altında kalıyor. Yazılırsa belgenin izin verdiği 600 mg aşım gibi görünür. Fusidat aynı kararı aldı. |
| 2 | review M2 | interactions[3] digoksin | WARN → **ONAY** | §4.5 s.3 "Bazı vakalarda akarboz, digoksin için doz ayarlaması gerektirecek şekilde, digoksin biyoyararlanımını etkiler." Ana fiil "etkiler". Doz sözcüğü zarf yan cümlesinde, K156-3'e göre eylemi değiştirmez. |
| 3 | review M3 | pregnancy / conflicts | CI → **ONAY** | En ağır hüküm "gebelik sırasında kullanılmamalıdır" (K156-11). WARN cümlesi `conflicts`'ta sayfasıyla geçiyor. Tek alıntı sınırı biçimsel (k166b metronidazol ile aynı). |

## alprostadil_3a905d65fd91b101

Review: yalnız bilgi notu (indication tek alıntı, iki sayfaya yayılan endikasyon), düzeltme gerekmez. Okuyucu UÇ'u yok. Bant yok (böbrek ifadesi derecesiz); normal_max null (µg/kg/dk); gebelik CI; vazodilatörler WARN (K156-4).

## apomorfin_a320a3002f5bf87e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-5 UÇ3, review M1 | interactions[4] klozapin | WARN → **DÜZELT** (silindi) | — | §4.5 s.4 "Apomorfin ve klozapin arası potansiyel bir etkileşim bulunmaktadır; fakat klozapin nöropsikiyatrik komplikasyon semptomlarını azaltmak için de kullanılabilir." Bildirim kuramsal ("potansiyel"), eylem fiili yok, PK ya da PD değişikliği yok. K168-2'ye göre kuramsal etkileşim eylem fiilsizse yazılmaz (D19). K140-6 bir PK bildirimi ister, burada o yok. İkinci yarı kullanıma izin veriyor (K167-5 emsali). Satır silindi, `field_sources` yeniden sıralandı, not eklendi. |
| 2 | review M2 | interactions[2] "Parkinson hastalığının tedavisi için eş zamanlı ilaçlar" | WARN → **ONAY** | — | Ortak karar 2. Grup endikasyonla tanımlı. Eylem fiili var ("gözlenmelidir"). |
| 3 | review M3 | interactions[0] levodopa (§4.4) | WARN → **ONAY** | — | §4.4 s.4 "levodopayla beraber kullanıldığında düzenli aralıklarda hematoloji testleri uygulanmalıdır". Adı geçen ilaç ve izlem fiili var (K140-4). |

## betametazon_128f40bed5cf5646

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[3] "kolesistografik röntgen cihazları" | WARN → **ONAY** | §4.5 s.6 "Steroidler ... kolesistografik röntgen cihazlarının ... etkisini azaltabilir." Cümle bir maddenin etkisinin azalmasını bildiriyor (eylemsiz etki → WARN). Ad belgenin ifadesi. Çeviri hatası düzeltilmez (K142-16, K147-3), silme kuralı da yok (ortak karar 2). Sisplatindeki alüminyum farklı bir durum: orada bir iğne ya da set malzemesinin kullanım yasağı var, etki bildirimi yok. Bu satır 9.10 eşleşmeyen partner ölçümünde görünür. |
| 2 | review M2 | interactions[1] "diğer aşılar" | WARN → **ONAY** | §4.4 s.3 "Diğer aşılara karşı antikor yanıtı azalabilir." Eylemsiz etki → WARN. Ad belgedeki gibi (K142-16). |

## flumazenil_ee4de8923224d43c

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ1, review M1 | interactions[1]-[2] zopiklon, triazolopiridazin | WARN → **ONAY** | §4.5 s.5 "... zopiklon, triazolopiridazin ve diğerleri de flumazenil ile antagonize edilir." Cümle kuramsal değil, bir etki değişikliğini olgu olarak bildiriyor. Kılavuz §4'te eylemsiz etki bildirimi WARN olur ("etkisi artabilir → WARN"; aynı partide betametazon "etkisini azaltabilir"). K168-2 yalnız kuramsal ya da çalışılmamış etkileşimi dışlar. Benzodiazepinler endikasyonun hedefi olduğu için yazılmadı: §4.1 s.1 "benzodiazepinlerin merkezi sedatif etkilerinin ... tersine çevrilmesinde endikedir". Zopiklon ve triazolopiridazin §4.1'de yok. Endikasyon dışı kullanımda bu ilaçların etkisinin kaybı gerçek bir etkileşimdir. "ve diğerleri" adsız olduğu için yazılmadı. |
| 2 | okuyucu-6 UÇ2, review | interactions[0] periferik kas gevşeticiler | WARN → **ONAY** | §4.4 s.3 "Ameliyat sonunda anesteziyolojide kullanıldığında, periferik kas gevşeticilerin etkileri tamamen geçinceye kadar LAUZENİL verilmemelidir." Yasak kullanım bağlamıyla daraltılmış ("ameliyat sonunda anesteziyolojide"). Zaman penceresi de partnerin etki süresiyle sınırlı. K157-1 yalnız yasağı eşzamanlı kullanımın ötesine uzatan pencereyi CI sayar ("kesildikten sonraki 7 gün"). Burada böyle bir uzatma yok, bu yüzden WARN (K156-4, K157-1). |

## fusidat_70d7d6a67b50c770

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-6 UÇ3, review M1 | normal_max_mg_per_day | 1500 → **DÜZELT** | null | Ortak karar 1. §4.2 s.1 "Doz enfeksiyonun şiddetine göre 2 katına kadar yükseltilebilir" açık bir erişkin artış tavanı (K157-3 "yükseltilebilir"). K156-8 ve K168-2 en yüksek erişkin değeri ister, ama bu değer çarpan olarak verilmiş ve hesap gerektiriyor (K140-2, K24). Okunamayan değer null kalır (k166b B ortak 2). 1500 yazılsaydı belgenin izin verdiği 3 g aşım gibi görünürdü. Akarboz ile aynı karar. `field_sources` kaydı silindi, not güncellendi. |
| 2 | brief | interactions[0] statinler | CI → **ONAY** | — | §4.4 s.2 koşulsuz "statinlerle ... birlikte kullanılmamalıdır" var. Aynı yerde "Statin tedavisine, son STAFİNE tablet alımından 7 gün sonra başlanabilir" deniyor, bu pencere yasağı uzatır (K157-1 → CI). "Ciddi enfeksiyonlar gibi uzamış ... tedavi gerektiren bazı durumlarda ... tıbbi gözetim altında" istisnası, K157-1'de kullanıcının CI'a döndürdüğü fusidik asit–statin emsalindeki istisnanın aynısı. Onaylı atorvastatin metninde "istisnai durumlarda ... vaka bazında ... yakın tıbbi gözetim altında" yazıyor ve satır CI. Bu yüzden k166b fingolimod kaçış kuralı (ortak karar 2) burada uygulanmaz. Kullanıcı kararı daha özgüldür. |

## kalsitriol_c53bf4d8f425a90a

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[1] "Dijital", interactions[4] "kardiyak glikozitler" | iki WARN → **ONAY** | Not "Dijital"i sınıfın alt kümesi saymış. Sınıf ile üyesi ayrı partnerdir (K141-12). Eş ad okunsa da iki satırın eylemi aynı (WARN), araç sonucu değişmez. Silme ancak eş adlıkta kesinlik olsaydı gerekirdi. Burada "Dijital" (digitalis) ile "kardiyak glikozitler" kapsamı belgede tanımlanmıyor. |

Öteki alanlar review ile aynı: vitamin D ve türevleri CI, magnezyum içeren antiasitler CI; Ca×P eşiği Özarda kodu değil (lab []).

## karbamazepin_805af888d133f6f1

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-6 UÇ4, review I1 | normal_max_mg_per_day | 1200 → **DÜZELT** | 2000; alıntı §4.2 s.2 "Bazı durumlarda, günlük 1600 mg veya hatta 2000 mg gerekli olabilir." | Ortak karar 1. "Maksimum önerilen doz 1200 mg/gündür" (s.3) yalnız trigeminal nevraljide geçiyor; yaşlı trigeminal ve "15 yaş üzeri" çocuk için de aynı değer. Genel erişkin ve epilepsi rejimi 2000 mg'a açıkça izin veriyor. K168-2'ye göre `normal_max` en yüksek erişkin günlük değerdir, endikasyona özgü alt sınır nota gider. Lamotrijin 700 emsalindeki "ihtiyaç duyarlar" ifadesi de "maksimum" sözcüğünü taşımıyordu. Trigeminal 1200 ve mani 1600 notta. |
| 2 | review M1 | hypersensitivity[1] | "trisiklik antideprasanlar" → **DÜZELT** | "trisiklik antidepresanlar" | Belgedeki yazım hatası ada geçmez. Doğru yazım aynı belgenin §4.5'inde geçiyor. K158 partner adı için yazılmıştır, aynı eşleşme amacını taşıyan `hypersensitivity` adına kıyasla uygulandı. Alıntı değişmedi, hatalı biçim notta. |
| 3 | okuyucu-6 UÇ5, review | §4.5 satır başı kategori etiketleri | yazılmadı → **ONAY** | — | Ortak karar 2. "Antibiyotikler: Makrolid antibiyotikler (örn: eritromisin, klaritromisin), siprofloksasin" (s.13) bir tablo kategorisidir. Etkileşim etiketin altındaki adlara aittir. Adlı alt sınıflar ve etkenler yazılı. |
| 4 | review M2 | interactions "Hormonal kontraseptifler" | DOSE_LIMIT → **ONAY** | — | §4.5 s.15'teki maddenin kendi fiili "(başka kontraseptif yöntemler düşünülmelidir)" WARN gücünde (K155-2). Ancak §4.4 s.10 aynı partner için bir doz yönergesi veriyor: "en az 50 mcg östrojen içeren bir preparat almalı". Bu, partnerin dozunu artırma yönergesidir (K155-1). İki ifadeden ağır olan kalır (kılavuz §4, K141-12). |

## lamivudin_f22fff604117f1c4

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ6, review M2 | interactions[4] Trimetoprim | WARN → **ONAY** | §4.5 s.6 "Trimetoprim gibi, ... diğer ilaçlarla birlikte kullanıldığında, ilaç etkileşimi olasılığı düşünülmelidir." Ayrı ve eylemli bir genel cümle. TMP/SMX alt başlığındaki "hastada böbrek yetmezliği yoksa, lamivudin için doz ayarlaması gerekmemektedir" (s.7) yalnız o PK pasajında DOSE_LIMIT'i dışlar. Ayrıca böbrek koşuluna bağlı, koşulsuz değil. Eylemli cümleyi geri almaz. Emsaller: k166b C bosentan ketokonazol ve repaglinid itrakonazol ("aynı pasajda", K156-5). |
| 2 | okuyucu-6 UÇ6, review M1 | interactions[5] organik katyonik sekresyon grubu | WARN → **ONAY** | Ortak karar 2. Mekanizmayla adlandırılmış grup. Eylem fiili var. |
| 3 | review M3 | bands[0..3] alıntıları | → **ONAY** | Tablo satırları sütun başlığını taşımıyor. Kılavuz §3 "en küçük tutarlı parça". Değerler Tablo 1 "İdame dozu" sütunuyla uyumlu (10/15/25/50). |

## lantanyum-oktahidrat_123b4e000a94cd58

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M2 | normal_max 3750 | → **ONAY** | §4.2 s.1 "Sınırlı sayıda hasta ile yapılan klinik çalışmalarda maksimum doz 3750 mg olarak belirtilmiştir." Değer "maksimum" sözcüğüyle verilmiş, K156-8 lafzına giriyor. Bağlam günlük doz ("günlük 750 mg’dan başlayan", "günlük 1500-3000 mg"). Lisinopril 80 ("klinik çalışmalarda kullanılan maksimum doz günde 80 mg") ile aynı. Bosentan "gözlenmiştir" emsalinde "maksimum" sözcüğü yoktu. |
| 2 | review M1 | interactions[0] "Antasitler ile etkileştiği bilinen bileşikler" | WARN → **ONAY** | Ortak karar 2. |

## lisinopril_301663f1542407a7

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review I1 | interactions[14] gliseril trinitrat, [15] nitratlar | WARN → **ONAY** | §4.5 s.8 "Lisinoprilin diğer antihipertansif ajanlar ile birlikte kullanımı (örn. gliseril trinitrat ve diğer nitratlarla ya da diğer vazodilatörlerle) kan basıncını daha da düşürebilir." Sınıf ve adı geçen üyeler eylemsiz PD bildirimiyle WARN alır (K140-3; K168-2 üye sınıfın eylemini alır). s.10 "Lisinopril ... nitratlar ile eş zamanlı kullanılabilir" ve §4.2 s.3 "gliseril trinitrat tedavisi kullanılabilir" yalnız izin verir. Kılavuzun dışlama listesi ("doz ayarı gerekmez / klinik önem taşımaz / etkileşim yok") izni içermez. Kan basıncı uyarısı izinle çelişmez: birlikte kullanılabilir ama hipotansiyona dikkat. K167-5 farklı bir durumdur: tenofovir–lamivudin'de belge kombinasyonu öneriyor ve aynı zamanda sınırlıyordu. Burada §4.2 AMI'de "standart önerilen ilaçlar" trombolitik, aspirin ve beta bloker; nitrat yalnız "kullanılabilir". Trombolitikler ve beta blokerler için kısıt cümlesi yok, yazılmadı. Tutarlı. |
| 2 | review M2-M3 | interactions[13], [16], [39..41] | WARN → **ONAY** | Eylemsiz PD ve gözlemsel risk bildirimi (K140-6, kılavuz "etkisi artabilir → WARN"). Grup adları belgedeki gibi (ortak karar 2). |

Öteki alanlar review ile aynı: bands [null,10) 2,5 / [10,31) 5 / [31,81) 10 DOSE_LIMIT (titrasyon öncesi, K156-8); normal_max 80; gebelik CI; µmol/L kreatinin eşikleri yazılmadı (birim dönüştürme yasağı).

## Bant örtüşme ve mükerrer taraması

16 belgede `bands` ve ölçü başına `lab` aralıkları tarandı. Örtüşme ya da `lower >= upper` yok. Bant içeren belgeler: posakonazol, sefepim, sisplatin, akarboz, lamivudin, lisinopril; lab içeren belge: sevelamer.
Mükerrer etken: 16 etken `rules/kub/onayli/` altında yok. Review'un ATC taraması da mükerrer bulmadı. Bu partinin `_packets.json`'unda da tekrar yok. DÜŞÜR yok.

## Doğrulama

16 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166c/_packets.json` çalıştırıldı, hepsi çıkış 0 verdi. Değişen 6 belgenin her birinde sonuç aynı: şemadan geçen 1/1, alıntısı eksik ya da yanlış alan 0, metinde bulunmayan alıntı 0.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| posakonazol | 2 | 1 | 0 | 0 |
| sefepim | 0 | 1 | 0 | 0 |
| sevelamer | 4 | 0 | 0 | 0 |
| sisplatin | 1 | 0 | 0 | 0 |
| trimetazidin | 0 | 3 | 1 | 0 |
| akarboz | 3 | 0 | 0 | 0 |
| alprostadil | 0 | 0 | 0 | 0 |
| apomorfin | 2 | 1 | 0 | 0 |
| betametazon | 2 | 0 | 0 | 0 |
| flumazenil | 2 | 0 | 0 | 0 |
| fusidat | 1 | 1 | 0 | 0 |
| kalsitriol | 1 | 0 | 0 | 0 |
| karbamazepin | 2 | 2 | 0 | 0 |
| lamivudin | 3 | 0 | 0 | 0 |
| lantanyum oktahidrat | 2 | 0 | 0 | 0 |
| lisinopril | 2 | 0 | 0 | 0 |
| **toplam** | **27** | **9** | **1** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166c/`, `.json` ve `.notes.json`):

- `sefepim_7a41eed70f1a9c3e`: bands[3] silindi, conflicts güncellendi.
- `trimetazidin_8da7c0f995a27b11`: bands [], measure null.
- `posakonazol_7e337a16481c4c2d`: interactions[9] alıntısı ve source değişti.
- `apomorfin_a320a3002f5bf87e`: klozapin silindi, indeksler kaydı.
- `fusidat_70d7d6a67b50c770`: normal_max null.
- `karbamazepin_805af888d133f6f1`: normal_max 2000, hypersensitivity[1] doğru yazım.

## Yazara giden uç durum

1. **trimetazidin_8da7c0f995a27b11 · esas belge seçimi (K8).**
   - Durum: esas belge (CARMETADİN, World Medicine) 3,5 KB ve ağır OCR kaybıyla geliyor. §4.1, §4.3, §4.4, §4.5 ve §4.6 okunamıyor.
   - Seçenekler:
     - (a) Esas belge `sources/kub/txt/trimetazidin-dihidroklorid_9317f9580824e6b8.txt` olur (Servier VASTAREL MR 35 mg, 17 KB, okunabilir). Bu belge `rules/kub/primary.json`'da "TRIMETAZIDIN DIHIDROKLORID" kökünün esas belgesi; §4.3 s.2 "− Ciddi böbrek yetmezliği (kreatinin klerensi <30 mL/dk).", §4.2 "kreatinin klerensi 30-60 mL/dk ... günde bir tablettir (1 x 35 mg)". Etken bu belgeden yeniden çıkarılır, ayrı review ve karar turu gerekir.
     - (b) Altı tuz adlı belgeden biri (`trimetazidin-dihidroklor-r_*.txt`, 14-21 KB) kullanılır. Bunlar primary.json'da kök değil.
     - (c) Etken bu partide kuralsız kalır (taslağın şimdiki hâli).
   - Öneri: (a). Okunabilir, firmalar arası özgün ürün ve zaten bir kökün esas belgesi. "TRIMETAZIDIN" kökü ile tuz kökü aynı etkendir, tek kural yeter.
   - Taslak şimdilik bands [], measure null, öteki alanlar null/[]. Bu hâliyle onaylı tabana alınmamalı.

Yazarın bilgisine (karar gerektirmez):

- Fusidat ve akarboz `normal_max` null. Belgede açık artış tavanı var ama tavan çarpan ya da "3x200" olarak verilmiş. Kural hesaplamayı yasaklıyor. Kural tabanında bu iki etkende doz üst sınırı denetimi çalışmaz.
- Sefepim [51,60) bandının silinmesi kılavuzun `conflicts` örneğine dayanıyor (tablo esas). §4.4 yaşlı paragrafındaki "<60 mutlaka azaltılmalıdır" cümlesi `conflicts`'ta duruyor.
