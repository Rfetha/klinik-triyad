# K166c ön-dolum onay kararları: A grubu (paket 0..16, 17 belge)

Karar ajanı: karar-A (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K131, K133, K140-K143, K146, K149-2, K155-K158, K164, K167, K168 (K168-2 bağlayıcı). Emsaller: `reports/kub-onay-k166b/A.md`, `reports/kub-onay-k166a/`.
Girdiler: `review-A.md` (sonnet inceleme, 1 Important, 21 Minor), okuyucu UÇ kayıtları `okuyucu-1.md` (paket 0..8, UÇ-1..7) ve `okuyucu-2.md` (paket 9..16, UÇ-1, 2; UÇ-3..5 kolistimetat paket 17, B grubu, kapsam dışı).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi ya da UÇ kuralla kapandı) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider) · **DÜŞÜR** (mükerrer etken).
Her madde için KÜB metni (`text_path`) okundu. `B.md` ve `C.md` bu karar yazılırken henüz yoktu; ortak okumalar K168-2 ve K156-8'e harfiyen bağlandı.

## Belgeler arası ortak kararlar

- **(A) Sigara / nikotin partner olmaz.** Onaylı tabanda altı emsal aynı okumayla durur: olanzapin ve varfarin (K153), duloksetin (K162), erlotinib (K166a), rasajilin ve melatonin (K166b). Notlarda "sigara ilaç değil, yazılmadı" denir. K156-1 yalnız alkolü K35 dışlamasından çıkarır, bu istisna genişletilmez. Sigaraya bağlı doz cümlesi hasta durumudur (K140-4). Heparindeki "Nikotin" sözcüğü de "Sigara kullanımı:" başlığı altındadır, ilaç olarak nikotin anılmıyor. Bu yüzden heparin, riociguat ve sinakalset UÇ-4 kuralla kapanır (no 10, 16, 20). Ketoprofen §4.4'te sigara zaten yazılmamıştı.
- **(B) Zorunlu ya da endikasyondaki eş ilaç için okuma istisnası yoktur.** Eş ilaç satırı §4.3-§4.5'te eylem fiili ya da etki bildirimiyle geçiyorsa yazılır. Emsaller: K166b A no 18 (sugammadeks roküronyum, "endikasyon eşi olmak için kural istisnası yok"; sitagliptin + sülfonilüre) ve no 5 (linezolid insülin). Alarm yükü doğrulayıcı katmanının işidir, okuma kararı değildir. Bu partide aynı ilkeyle kalan satırlar: abirateron glukokortikoid WARN, klopidogrel ASA WARN, tikagrelor ASA WARN (no 21, 22, 31). Belgenin bir yasağın yerine *önerdiği* ilaç ise ayrı bir durumdur, (D)'ye bakın.
- **(C) Sınıf üyesi.** K168-2'deki "belgenin kendi adlandırdığı sınıf üyesi sınıfın eylemini alır" kuralı şu iki durumda uygulanır: belge adı sınıfın örneği olarak veriyorsa ("ör./gibi", K140-3) ya da adı sınıfı tanımlayan özellikle niteliyorsa ("CYP1A1’in potent inhibitörleri olarak tanımlanmış"). Bir ad yalnız bir çalışma kombinasyonunda ya da PK çalışmasında geçiyorsa sınıf üyesi sayılmaz. Bu ilkeyle riociguatta gefitinib ve TKİ sınıfı DOSE_LIMIT'e çıktı (no 11). Riociguatın HAART listesindeki NRTI'ları (no 13) ve dapoksetinde tadalafil ile sildenafil (no 24) ayrı satır almadı. Sinakalsette fluvoksamin ve siprofloksasin DOSE_LIMIT'te kaldı (no 17).
- **(D) Belgenin bir yasağın yerine önerdiği eş ilaç satır almaz** (K167-3 irinotekan-loperamid, K167-5). Bu partide klopidogrel lansoprazol (no 32).
- **(E) Yazım ve kısaltma.** Partner adı belgenin ifadesidir (K142-16). Doğru yazım belgede yoksa ad kalır (K158). Eylemler eşitse belgede ilk geçen ad yazılır (K156-6). Bu partide kalan adlar: "ASA" (klopidogrel, tikagrelor), "Asetil salisilik asid" (ibandronat), "difenilhidantoin" (feniramidol), "selektif serotonin-re-uptake inhibitörleri" (ketoprofen). Eşlemeleri K138 takma ad tablosu yapar. Koordinatöre not: 9.10 eşleşmeyen partner ölçümünde görünecek adlar bunlardır: "asid" biçimi, difenilhidantoin → fenitoin, ASA → asetilsalisilik asit, "re-uptake" → geri alım.
- **(F) `normal_max` (K156-8, K168-2).** Değer belgede açık yazılan en yüksek erişkin günlük değerdir. Hesap gerektiren değer null kalır (K140-2; K166b A no 24 benzidamin emsali). On yedi değerin hepsi bu ilkeyle denetlendi, değişiklik çıkmadı. Sinakalset 180 yazıldı, çünkü 360 ancak "4 kez 90 mg" çarpımıyla bulunur.
- **(G) Mükerrer etken:** yok. Benzer adlar ayrı etkendir: deksketoprofen ≠ ketoprofen, alendronik asit ve risedronat ≠ ibandronik asit, enoksaparin ≠ heparin, tikagrelor ≠ klopidogrel, sefaklor ≠ sefaleksin. Bu partide DÜŞÜR yok.

## diazepam_5e2137728a537bec

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-1 UÇ-2, review Important | interactions[25] disülfiram WARN (§4.5) | → **ONAY** (UÇ kuralla kapandı) | — | s.10 §4.4 "Diazepam, etil alkol içeriğinden dolayı disülfiram ile birlikte kullanılmamalıdır." Cümle "Özel Hasta Grupları" listesinde, "Alkol ve madde bağımlılığı öyküsü olan hastalar ve disülfiram kullanan hastalar" maddesinin altında. K156-2 tam bu durumu kapsar: §4.4 hasta grubu listesi içindeki "X kullanan hastalar" maddesi fiil taşısa da çift sayılmaz. K166b A no 17 sugammadeks emsali de K156-2'nin hasta listesi içinde uygulandığını gösterir. Ayrıca gerekçe etkene değil, enjeksiyonluk ürünün yardımcı maddesine bağlıdır ("etil alkol içeriğinden dolayı"). Kural etken başına tutulur, CI yazılsaydı etanolsüz oral diazepam ürünlerine de geçerdi. §4.5 s.13/s.16 "Sedasyon gibi MSS inhibisyonu riski artar" → WARN kalır. Not eklendi. |
| 2 | okuyucu-1 UÇ-1, review Minor | pregnancy WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.6 §4.3 "Hamilelik (zorlayıcı nedenler olmadıkça" ve s.17 §4.6 "zorunlu bir neden olmadıkça, hamilelik sırasında ... kullanılmamalıdır". İkisi de koşulla izin veren hükümdür (K133-1) → WARN. K156-11 gebelik hükümleri arasından en ağırını seçtirir. "Hamilelik planlıyorsanız" gebe olmayan hastaya ait ayrı bir durumdur ve şemada alanı yoktur. Belge gebeliğin kendisi için daha özgül, koşullu bir hüküm veriyor. Not eklendi. |
| 3 | review Minor | interactions[3], [4] propilen glikol/ADH substratı ürünleri, etil alkol içeren ürünler WARN | → **ONAY** | — | s.7 "...ilave etkisi dikkate alınmalıdır." Belgenin adlandırdığı grup satırı kalır (K168-2, K142-16). Diyet alımı kolu yazılmadı (K35). |
| 4 | review Minor | interactions[74] Kafein WARN | → **ONAY** | — | s.14 §4.5 "Eşzamanlı kullanım, diazepamın yatıştırıcı ve anksiyolitik etkilerinin azalmasına neden olabilir." Kafein ilaç olarak da var (ATC N06BC01, kombine analjezikler). §4.5 etkileşim maddesi ve eylemsiz etki bildirimi → WARN (K140-6). K35 gıda ve bitkiseli dışlar, belge kafeini ilaç etkileşimi başlığında veriyor. |

## fosfomisin_398541a30cf10990

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 5 | review Minor | interactions[2] oral antikoagülan WARN | → **ONAY** | — | s.3 "Antibiyotik tedavisi alan hastalarda, çok sayıda oral antikoagülan aktivitede artma vakası bildirilmiştir." Eylemsiz etki → WARN (K140-6). Onaylı metronidazol emsali aynı genel cümleyi WARN yazmıştı. Antibiyotik sınıfları partner değil, doğru olarak yazılmadı. |

## heparin_3770c278afd8fe0b

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 6 | review Minor | source "KÜB §4.5, s.6" | → **DÜZELT** | "KÜB §4.2, s.2" | Kılavuz §4 `source`: alan böbrek eşiğinin ana bölümüdür, bant da §4.2 s.2'den yazıldı ("İlerlemiş renal ve hepatik hastalığı bulunan hastalarda, doz miktarında azaltma gerekebilir."). Alan kanıt istemiyor (§3). |
| 7 | review Minor | interactions[0] alkol WARN (§4.3) | → **ONAY** | — | s.3 §4.3 "NEVPARİN aşağıdaki durumlarda kullanılmamalıdır: ... Yüksek miktarda alkol tüketenler". Alkol belgede eylemle geçiyor → partner (K156-1). Yasak miktarla nitelendiği için WARN (K156-4). K156-2 yalnız §4.4 için geçerli. WARN zararsız. |
| 8 | review Minor | bands[0] [null,30) WARN GFR | → **ONAY** | — | s.2 "İlerlemiş renal ... hastalığı" → "ileri" kökü [null,30) (K143, D21). Günlük mg yok → WARN. Ölçü adı yok → GFR (D20). |
| 9 | okuyucu-1 UÇ-3, review | Kortikostereoidler (yazılmadı) | → **ONAY** (UÇ kuralla kapandı) | — | s.6 "Kortikostereoidler (gluko-): Addison hastalığının tedavisinde yerine koyma tedavisi olarak kullanılan hidrokortizon haricinde." Cümlede ne eylem fiili ne etki bildirimi var. K140-6 WARN için en az bir PK ya da etki bildirimi ister. K168-2'ye göre eylemsiz ve dayanaksız satır yazılmaz. Not eklendi. |
| 10 | okuyucu-1 UÇ-4, review | sigara/nikotin (yazılmadı) | → **ONAY** (UÇ kuralla kapandı) | — | s.6 "Sigara kullanımı: Nikotin, heparinin antikoagülan etkisini kısmen önleyebilir. Heparin dozu sigara içenlerde artırılabilir." Ortak karar (A). Not eklendi. |

## metoklopramid_aa7dcd8f07dc9236 · sefaleksin_6652835ab1e8f935 · tolterodin_779cf4b43b1b4a93

Review bulgu bildirmedi, okuyucu UÇ'u yok, karar maddesi yok. `normal_max` ortak karar (F) ile denetlendi: metoklopramid 30 ("Önerilen maksimum günlük doz 30 mg"), sefaleksin 4000 ("günde 1-4 g", aralığın üst ucu), tolterodin 4 ("Toplam günlük doz 4 mg’dır").

## riociguat_038dc6737b9d8d48

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 11 | review Minor | interactions[21] gefitinib WARN, [20] Tirozin kinaz inhibitörleri WARN | → **DÜZELT** | ikisi de DOSE_LIMIT (alıntılar aynı: s.7 "CYP1A1’in potent inhibitörleri olarak tanımlanmış olup, in vitro ortamda erlotinib ve gefitinib en yüksek inhibitör potensi göstermiştir..." ve s.6 "Tirozin kinaz inhibitörleri sınıfı,") | §4.4 s.5-6 "...erlotinib gibi güçlü CYP1A1 inhibitörleri ... riociguat dozunun azaltılması düşünülmelidir" → DOSE_LIMIT (K155-1). §4.5 s.6-7 hem TKİ sınıfını hem gefitinibi (erlotinible birlikte) CYP1A1'in potent inhibitörleri diye adlandırıyor. Ortak karar (C) ve K168-2'ye göre sınıf üyesi sınıfın eylemini alır, K141-12'ye göre ağır eylem kalır. §4.5'teki "güçlü CYP1A1 inhibitörleri dikkatli kullanılmalıdır" cümlesi WARN'dır ve nota düşer. Erlotinib zaten DOSE_LIMIT'teydi, gefitinib onunla aynı cümlede eşit adlandırılıyor. TKİ sınıfı için review "aşırı" demişti ama belgenin ifadesi sınıfın tamamını kapsıyor. Yalnız gefitinibi yükseltip sınıfı WARN'da bırakmak aynı cümleye iki farklı eylem vermek olurdu. Bedeli: imatinib türü TKİ'ler de DOSE_LIMIT alır. Kaynak bu ilacın kendi metnidir, K14 değerlendirmesi de bu çifti böyle ölçer. Not eklendi. |
| 12 | review Minor | interactions[16], [17], [20] alıntı kapsamı | → **ONAY** | — | Eylem cümlesi sayfa sınırından taşıyor. `validate` alıntıyı tek sayfada arar, bu yüzden partner s.5 ya da s.6 parçasıyla gösterilir, eylem s.6'dadır. Not durumu açıklıyor. (partner, eylem) çifti doğru. |
| 13 | okuyucu-1 UÇ-5, review | HAART üyeleri | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.9 "Stabil dozlarda güçlü, çok yolaklı CYP ... ve P-gp/BCRP inhibitörlerinden alan hastalarda, örneğin HAART'ta bulunduğu gibi ... azaltılmış bir başlangıç dozu düşünülmelidir." Eylemli sınıf inhibitör sınıfıdır, HAART onun örneğidir (K140-3). Belge 8 adı inhibitör diye adlandırıyor: abakavir, rilpivirin, efavirenz, ritonavir, kobikistat, elvitegravir "CYP1A1'i ... inhibe etmiştir"; atazanavir, darunavir "CYP3A inhibitörleri". Bu 8 ad sınıfın eylemini alır (K168-2, K164 in vitro + açık fiil). Dolutegravir, emtrikitabin, lamivudin ve tenofovir yalnız çalışma kombinasyonu listesinde geçer, inhibitör diye adlandırılmaz. Ortak karar (C)'ye göre yazılmaz. Not eklendi. |
| 14 | okuyucu-1 UÇ-6, review | interactions[22] UGT1A1/1A9 inhibitörleri, [26] bosentan WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.6 ve s.7 "...doz titrasyonu ile ilgili tavsiyeye uyunuz (bkz. bölüm 4.2)". §4.2'de bu ilaçlara özgü bir tavsiye yok, gönderme bütün hastalar için geçerli bireysel titrasyon şemasınadır. Bu, K155-3'teki "Bkz. genel doz" kalıbıdır (K166b A no 16 sugammadeks "aynı doz tavsiyeleri" emsali). Azaltım ya da artış fiili değildir, K155-1 uygulanmaz (K156-3). Eylemsiz PK (UGT "artırabilir", bosentan %27 azalma) → WARN (K140-6). Not eklendi. |
| 15 | okuyucu-1 UÇ-7, review Minor | lab ALT, AST [3,null) ÜSN, DBil [2,null) ÜSN WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.5 §4.4 "... (>3 x ULN) veya yükselmiş direkt bilirubin (>2 x ULN) ... bu hastalarda riociguat önerilmez." K142-15 hem bant hem lab için başlangıç ve kür öncesi eşiklerini dışlar. K156-10'un ikinci cümlesi ("K142-15 yalnız 'sağlanmazsa tedavi ertelenir' türü kür öncesi eşikleri dışlar") K142-15'in kendisini daraltır, yalnız böbreğe özgü değildir. "Önerilmez" + "klinik deneyim yok" gerekçesi → WARN (K149-2). Ondalık ÜSN katında lower = a (K141-9). Yazara ek K kararı gerekmez. Not eklendi. |
| 16 | okuyucu-1 UÇ-4, review | sigara (yazılmadı) | → **ONAY** (UÇ kuralla kapandı) | — | s.5 "Tedavi sırasında sigara kullanmayı bırakan ya da kullanmaya başlayan hastalarda riociguat dozunun ayarlanması gerekebilir". Ortak karar (A). |

## sinakalset_1a289b2590c15788

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 17 | review Minor | interactions[8] fluvoksamin, [9] siprofloksasin DOSE_LIMIT | → **ONAY** | — | s.4-5 aynı paragraf: "CYP1A2 inhibitörlerinin (ör. fluvoksamin, siprofloksasin) ... etkisi çalışılmamıştır. Bir hasta ... güçlü bir CYP1A2 inhibitörü ile eş zamanlı tedaviye başlar veya bırakılırsa doz ayarlaması gerekebilir." Paragrafta "CYP1A2 inhibitörleri" ile "güçlü bir CYP1A2 inhibitörü" eş addır, tek partnerdir (K156-6). Ad eylem cümlesinden alınır (K157-2). "ör." örnekleri sınıfın eylemini alır (K140-3, K168-2). D19 yalnız eylemsiz kalan "çalışılmamıştır" cümlesini dışlar. Burada eylem aynı paragraftaki sınıf cümlesinden geliyor. |
| 18 | review Minor | normal_max_mg_per_day 180 | → **ONAY** | — | s.1 "maksimum günde tek doz 180 mg". s.2'deki "Klinik çalışmalarda kullanılan maksimum doz günde 4 kez 90 mg" değeri çarpım gerektirir (K140-2, ortak karar (F)) ve notta. |
| 19 | review Minor | lab Ca (yazılmadı) | → **ONAY** | — | s.3 tablosu adım adım bir yönetim şemasıdır. "CİNESET dozu azaltılmalı veya kesilmelidir" satırı, ilk satırla aynı aralıkta ve "girişimlere rağmen devam eden" koşuluyla nitelenmiştir. ≤7,5 satırı "8,0 mg/dl’ye ulaşıncaya kadar ... kesilmelidir" der, bu da ara verme eşiğidir (K140-5: "ara ver" eşiği yazılmaz). Sayısal, koşulsuz ve kalıcı bir eşik yok. |
| 20 | okuyucu-1 UÇ-4, review | sigara (yazılmadı) | → **ONAY** (UÇ kuralla kapandı) | — | s.4-5 "Bir hasta sigara içmeye başlar ya da sigara içmeyi bırakır ... doz ayarlaması gerekebilir." Ortak karar (A). Not eklendi. |

## tikagrelor_db6b023e4beb95cd

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 21 | review Minor | interactions[6] ASA WARN | → **ONAY** | — | s.5 "tikagrelor ve 300 mg üzerindeki ASA’nın yüksek idame dozunun eş zamanlı uygulanması önerilmemektedir". Doz koşullu → WARN (K156-4). Ad eylem cümlesinden alındı (K157-2). Ortak kararlar (B) ve (E). |

## abi-rateron-asetat_4759c54faaa6a35a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 22 | review Minor | interactions[1] glukokortikoid WARN | → **ONAY** | — | s.5 §4.4 "ARVİLA®’nın bir glukokortikoid ile birlikte kullanımı bu etkiyi arttırabilir." PK değişmeden advers olay artışı → WARN (K156-5). Ortak karar (B): zorunlu eş ilaç (prednizon/prednizolon) için istisna yok. |
| 23 | review Minor | lab ALT, AST [20,null) ÜSN CONTRAINDICATED | → **ONAY** | — | s.3 "...normal kabul edilen üst sınırın 20 katı kadar yükselmesi) tedaviye hemen son verilmeli ve ... yeniden tedavi uygulanmamalıdır." Kalıcı bırakma ve sayısal eşik → CI (K140-5). Ondalık ölçüde lower 20 (K141-9). ">5×ÜSN" eşiği ara verme eşiğidir, yazılmadı. |

## dapoksetin_d57acfee0ed74346

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 24 | okuyucu-2 UÇ-1, review | PDE5 inhibitörü CONTRAINDICATED; tadalafil, sildenafil (yazılmadı) | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.11 §4.5 "...PDE5 inhibitörü kullanan hastalarda kullanılmamalıdır" koşulsuz → CI (K131). Aynı paragraftaki "dikkatle reçete edilmelidir" ifadesi ve §4.4'teki ED niteleyicisi `conflicts`'ta kayıtlı, ağır eylem kalır (K37, K141-12). Tadalafil ve sildenafil "ör./gibi" ile sınıf örneği olarak verilmiyor, yalnız PK çalışmasında geçiyor ve PK çifti "klinik açıdan anlamlı etkileşimlere neden olması beklenmeyecek" (K142-14). Ortak karar (C)'ye göre ayrı satır yazılmaz. Etken → sınıf eşlemesi K138 tablosunun işidir, sınıf satırı CI'yi taşır. Not eklendi. |

## enalapril_583da14770bf4d0a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 25 | review Minor | interactions[25] antihipertansif ajanlar WARN | → **ONAY** | — | s.8 "Bu ajanların eş zamanlı kullanımı enalaprilin hipotansif etkilerini arttırabilir." Eylemsiz etki → WARN (K140-6). s.9'daki "beta-blokörler ile birlikte güvenle uygulanabilir" cümlesi beta-blokörü sınıftan ayırıyor. Sınıfın hangi üyelere genişleyeceği K138 eşlemesinin kararıdır. Koordinatöre not: sınıf tablosu beta-blokörleri bu satıra bağlamamalı. |

## etoposid_5541a7dee668c9b7

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 26 | review (yalnız not) | fenilbutazon, salisilat, aspirin (yazılmadı) | → **ONAY** | — | "İn vitro plazma protein bağlanması ... ayırabilir" cümlesi yalnız in vitro ve eylem fiilsiz. K164 ve D19'a göre yazılmaz. |

## feni-rami-dol-hi-droklor-r_565a957a42531350

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 27 | review Minor | interactions[6] difenilhidantoin WARN | → **ONAY** | — | s.2 "Feniramidol difenilhidantoin gibi antikonvülzan ilaçların metabolizmasını inhibe eder ... kaçınılmalıdır." Bu bir yazım hatası değil, eski eş addır. "fenitoin" belgede geçmiyor. Partner belgenin ifadesidir (K142-16). Ortak karar (E): takma ad tablosu kontrolü. |

## ibandronik-asit_e9339a204c77f755

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 28 | review Minor | interactions[1] "Asetil salisilik asid" | → **ONAY** (review'un "asit" önerisi reddedildi) | — | s.5 eylem cümlesindeki yazım bu. Başlıktaki "Asetik salisilikasit" ise bir yazım hatası. "asid" Türkçede yerleşik bir yazım biçimidir. K142-16 kanonikleştirmeyi yasaklar, yazım farklarını K138 çözer. Ortak karar (E). |

## ketoprofen_9097e063be71730d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 29 | review Minor | interactions[10] "selektif serotonin-re-uptake inhibitörleri" | → **ONAY** | — | s.7 §4.4 eylem cümlesindeki yazım, "(SSRI)" kısaltması alıntıda geçiyor (K157-2). Ortak karar (E). |
| 30 | review Minor | interactions[7] "Oral kortikosteroidler" ve [20] "Kortikosteroidler" | → **ONAY** | — | "Oral" niteleyicisi uygulama yoluyla partneri tanımlar (K157-1 "oral midazolam"). Bu yüzden iki ad eş ad değil, sınıf ile alt kümedir ve ayrı partner olur (K141-12). İkisi de WARN, sonuç tutarlı. |

## klopidogrel_7c8cc11e4d10b3fd

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 31 | review Minor | interactions[0] ASA WARN | → **ONAY** | — | s.4 §4.4 "...ASA, heparin ... birlikte alan hastalarda dikkatle kullanılmalıdır" ve s.7 §4.5 "klopidogrel ile asetilsalisilik asidin birlikte kullanımında dikkatli olunmalıdır". Eylemler eşit (WARN), belgede ilk geçen ad yazılır (K156-6). K157-2 yalnız eylemler farklıysa adı belirler. Ortak kararlar (B) ve (E). Not eklendi. |
| 32 | okuyucu-2 UÇ-2, review | lansoprazol (yazılmadı) | → **ONAY** (UÇ kuralla kapandı, seçenek a) | — | s.8 "PLANOR ile eş zamanlı omeprazol ya da esomeprazol kullanımından kaçınılmalıdır. Klopidogrelin aktif metabolitinin oluşumunda CYP2C19 inhibitör etkisi olmayan ya da minimal düzeyde olan başka bir asit düşürücü ilaç kullanılması düşünülmelidir. Lansoprazol ve pantoprazolün ... etkisi daha azdır." Belge lansoprazolü omeprazol yasağının yerine önerilen seçenek olarak sunuyor. "Daha az düşüş" bu önerinin gerekçesidir, lansoprazol için eylem fiili yoktur. Ortak karar (D) (K167-3, K167-5). Review'un rosuvastatin karşılaştırması geçmez, çünkü rosuvastatin önerilen bir seçenek değildir. Not eklendi. |

## UÇ listesi (yazara)

Yok. Okuyucuların 9 UÇ'unun hepsi K156-K158, K164, K167, K168 ve emsallerle kapandı: okuyucu-1 UÇ-1..7 ve okuyucu-2 UÇ-1, 2 (no 1, 2, 9, 10, 13, 14, 15, 16, 20, 24, 32).
Koordinatöre not, okuyucunun ya da review'un güvenli seçiminden ayrılan tek DÜZELT: no 11, riociguat TKİ sınıfı ve gefitinib WARN → DOSE_LIMIT. Yazar sınıf adlandırmasını ("Tirozin kinaz inhibitörleri sınıfı, CYP1A1’in potent inhibitörleri olarak tanımlanmış") K168-2'deki sınıf üyeliğine saymak istemezse tek aday UÇ budur. Seçenekler: a) ikisi de DOSE_LIMIT (uygulandı), b) yalnız gefitinib DOSE_LIMIT, sınıf WARN (review), c) ikisi de WARN (okuyucu).
Kapsam dışı: kolistimetat (paket 17) B grubundadır, okuyucu-2'nin UÇ-3..5'i orada karara bağlanır. İloprost ve palbosiklib de B grubundadır. Tutarlılık için emsal önerisi: §4.5'te hasta koşuluyla nitelenmiş dikkat cümlesi WARN'dır, çünkü K156-2 yalnız §4.4 içindir (K166b A no 27 folinat kloramfenikol emsali). Bu, kolistimetat miyastenia satırını WARN'da tutar.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| diazepam | 4 | 0 | 0 | 0 |
| fosfomisin | 1 | 0 | 0 | 0 |
| heparin | 4 | 1 | 0 | 0 |
| metoklopramid | 0 | 0 | 0 | 0 |
| riociguat | 5 | 1 | 0 | 0 |
| sefaleksin | 0 | 0 | 0 | 0 |
| sinakalset | 4 | 0 | 0 | 0 |
| tikagrelor | 1 | 0 | 0 | 0 |
| tolterodin | 0 | 0 | 0 | 0 |
| abirateron | 2 | 0 | 0 | 0 |
| dapoksetin | 1 | 0 | 0 | 0 |
| enalapril | 1 | 0 | 0 | 0 |
| etoposid | 1 | 0 | 0 | 0 |
| feniramidol | 1 | 0 | 0 | 0 |
| ibandronik asit | 1 | 0 | 0 | 0 |
| ketoprofen | 2 | 0 | 0 | 0 |
| klopidogrel | 2 | 0 | 0 | 0 |
| **toplam (32 madde, 17 belge)** | **30** | **2** | **0** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166c/`):
- Hem `.json` hem not: heparin (source), riociguat (interactions[20], [21] → DOSE_LIMIT).
- Yalnız not (UÇ kapanış metni): diazepam, sinakalset, dapoksetin, klopidogrel.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166c/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).
