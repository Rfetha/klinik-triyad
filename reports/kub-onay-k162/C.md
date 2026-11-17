# K162 ön-dolum onay kararları: C grubu (paket 34..49, 16 belge)

Karar ajanı: opus-karar-C (K148 yolu; K153, K162). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md`, `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K163; emsal `reports/kub-onay-k153/A.md`.
Girdiler: `reports/kub-onay-k162/review-C.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-5.md` (paket 34..41) ve `okuyucu-6.md` (paket 42..49).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kural ya da emsalle değişti) · **UÇ** (kurallar iki yönü de destekliyor; taslakta güvenli seçenek, yazara sorulur).
Her karar için KÜB metni (`sources/kub/txt/<id>.txt`) yeniden okundu.

## asiklovir_97556d0471ed456c

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ1 | interactions[1] nefrotoksik ilaçlar | WARN → **ONAY** | §4.4 s.4 "Diğer nefrotoksik ilaçlarla birlikte kullanıldığında böbrek yetmezliği riski artar." Bağımsız cümle (önceki paragraf hidrasyon, sonraki suçiçeği), hasta grubu listesi değil; K156-2 / K141-10 kapsamı dışı. Eş kullanımda risk artışı → T3 "etkisi artabilir → WARN". |

## i-rbesartan_57fc7aa7b459921e

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1, okuyucu-5 UÇ2 | interactions[6] antihipertansif ajanlar | WARN → **ONAY** | §4.5 s.4 "Diğer antihipertansif ajanlar, irbesartanın hipotansif etkisini artırabilir. Bununla birlikte KARVEA, ... diğer antihipertansif ajanlarla birlikte güvenle kullanılmaktadır." "Etkisi artabilir → WARN" (T3). K142-14 ve K156-5'in dışlama listesi PK değişikliğinin klinik önemsizliği içindir ("QT etkisi yok", "istenmeyen olay artışı yok", "klinik anlamlılık ihtimali yok"). "Güvenle kullanılmaktadır" etkiyi geri almıyor, bu listede yok. |
| 2 | review M2 | interactions[7] diüretikler | WARN → **ONAY** | §4.5 s.4 başlık "Diüretikler ve diğer antihipertansif ajanlar:" partneri adlandırıyor; "Daha önce yüksek dozda diüretiklerle yapılan tedavi ... KARVEA ile tedaviye başlandığında hipotansiyon riski gelişebilir" → risk artışı WARN. K140-4 / K156-2 §4.4 hasta durumu ve hasta grubu listeleri içindir. Bu cümle ise §4.5'te başlıkla verilen bir ilaç-ilaç maddesi. |

## midazolam_647e53316aeb78e9

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ3 | interactions[3] "CYP3A inhibitör", [5] "CYP3A indükleyicisi" | → **ONAY** | §4.5 s.14 "CYP3A inhibitör ve uyarıcılarının ... Doz ayarlamasının buna göre yapılması gereklidir." belgede ilk geçen ve DOSE_LIMIT taşıyan cümle (K156-6, K157-2). Eksiltili yazım düzeltilmez (K147-3). İndükleyici için s.14'te tek başına alınabilecek bir ad yok ("uyarıcılarının"); s.15 "bir CYP3A indükleyicisiyle ... daha yüksek bir doz gerekebilir" yine DOSE_LIMIT taşıyor ve aynen geçiyor (K157-2). Başlıklar ("CYP3A inhibe edici ilaçlar") sonra geliyor, nota yazıldı. |
| 2 | review M1, okuyucu-5 UÇ4 | interactions[6] ketokonazol, [7] azol antifungal ilaçlar, [15]-[18] HIV proteaz inh., sakinavir, lopinavir, ritonavir | DOSE_LIMIT → **ONAY** | §4.5 s.15 "ilacın aralıklarla verilmesi ve doz ayarlaması yapılmasına dikkat edilmelidir." "X yapılmasına dikkat edilmelidir" yapısında doz ayarı yönergenin kendi içeriğidir, yan cümle ya da koşul değildir. K156-3 yalnız yan cümle ya da koşuldaki doz sözcüğünü dışlar. Bölümün başı da aynı sınıf için açık: s.14 "Doz ayarlamasının buna göre yapılması gereklidir." → K155-1 DOSE_LIMIT. Yoğun bakım ortamı yönergesi bundan daha hafif (K37). |

## parikalsitol_cf913a67ad0603de

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ5 | interactions[4] alüminyum içeren preparatlar, [5] fosfat bağlayıcılar | WARN → **ONAY** | §4.5 s.5 "alüminyum içeren preparatlar (örn. antiasitler, fosfat bağlayıcılar) kronik bir şekilde vitamin D tıbbi ürünleri ile birlikte kullanılmamalıdır." "Kronik" yasağı uzun süreli birlikteliğe daraltıyor, kısa süreli kullanıma izin veriyor → K157-1 "koşul yasağı daraltıyor → WARN". Zaman penceresini uzatan durum (CI) değil. |

## glimepirid_a42f4d8f83ac6688

Review: bulgu yok. Okuyucu UÇ'u yok. Bant taraması: [null,30) CI, örtüşme yok.

## kandesartan_2e724854984b7a0b

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ6 | bands[0] CrCl <15 | WARN → **ONAY** | §4.4 s.3 "(kreatinin klerensi < 15 mL/dak.) kullanımına ilişkin deneyim sınırlıdır. Bu hastalarda, kan basıncı yakından izlenerek AYRA dozu dikkatle titre edilmelidir." İkinci cümle "Bu hastalarda" ile aynı banda bağlanıyor ve eylem fiili taşıyor ("dikkatle"). Aynı derecedeki iki ifadeden K37'ye göre ağır olan (WARN) yazılır (kılavuz §5 öncelik; K149-2 ruhu). Titrasyonda günlük mg yok. |

## topi-ramat_6aa6bb0f45d64a02

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ7 | pregnancy | CONTRAINDICATED → **ONAY** | §4.3 s.5 "Migren profilaksisi: Hamilelikte" kontrendike; epilepside "Uygun bir alternatif tedavi olmadığı sürece gebelikte"; §4.6 s.14 "gerekli olmadıkça ... kullanılmamalıdır". K156-11: gebelikte en ağır hüküm yazılır. Alt gruba göre değişen hükümde en ağır olan alınır (K133 trimester; K153 verapamil "1.-2. trimester kullanılmamalıdır" K156 turundan sonra da CI kaldı). Endikasyon ayrımı `conflicts`'ta. |
| 2 | review M1 | interactions[12] partner "EE" | → **ONAY** | s.11 PK cümlesi "EE’nin EAA değerlerini belirgin olarak düşürmüştür". Taşınan eylemin cümlesindeki yazım alınır (K157-2). "etinil östradiol (EE)" s.10'da etkisiz cümlede geçiyor ("anlamlı değişikliklere yol açmadığı"). Kısaltma yazım hatası değil (K158 dışı), düzeltilmez (K147-3). Sınıf satırıyla birlikte tutulur (K141-12). 9.10'da eşleşmeyen partner olarak görünebilir. |
| 3 | review M2 | interactions[21]-[25] amitriptilin, haloperidol, propranolol, diltiazem, flunarizin | WARN → **ONAY** | s.13-14 tablo: amitriptilin "Nortriptilin metabolitinde %20 Cmaks ve EAA artışı", haloperidol "İndirgenmiş metabolitinin EAA değerinde %31 artma", propranolol "4-OH propranolol ... % 17 artış", diltiazem "%25 azalma", flunarizin "%16 artış". Hepsi ≤%15 sınırının (dipnot "↔ ... ≤%15 değişim") dışında bildirilen PK değişiklikleri; eylemsiz PK → WARN (K140-6). Pasajda K142-14 / K156-5 dışlama ifadesi yok. Dipnot b ("birikmeye bağlanabilir") değişikliği geri almıyor. |

## ampisilin_2ed731fb354ea6d4

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review I1, okuyucu-5 UÇ8 | interactions[6] aminoglikozitler | CONTRAINDICATED → **UÇ** (taslak WARN) | §4.5 s.4 "Ampisilin ile aminoglikozitler arasında in vitro inaktivasyon gözlendiği için bir arada kullanılmamalıdır."; §6.2 s.11 "Ampisilin çözeltileri aminoglikozidler, metronidazol ... ile karıştırılmamalıdır." Lafız koşulsuz "kullanılmamalıdır" (K131 → CI; seftriakson Ringer K157-1 emsali). Gerekçe yalnız in vitro inaktivasyon, yani aynı karışımda geçimsizlik (K146 D19 ruhu; seftriakson "geçimsizdir" K156-12 → yazılmadı). D19 PK cümlesi için yazıldığından eylem fiilli bu cümleyi açıkça kapsamıyor. K147-1 (konestat WARN) belgeye özgü, K131'i değiştirmez. Kurallar çözmüyor. |

Değişen: `interactions[6].action` CONTRAINDICATED → WARN (UÇ'un güvenli ara seçeneği), not güncellendi. Diğer alanlar review ile aynı (bant [null,20) / [20,31) WARN, [31,null) NO_ISSUE; örtüşme yok).

## duloksetin_89be6bf5163cff50

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[13] "Duloksetin içeren ilaçlar" | WARN → **ONAY** | §4.4 s.5 "Bu ürünlerin birden fazlasının eş zamanlı kullanımından kaçınılmalıdır." → "kaçınılmalıdır" WARN. Kendi etkenini içeren ürünlerle birlikte kullanım satırı onaylı tabanda var: kolekalsiferol "D vitamini içeren başka ilaçlar" WARN (K153). Ad belgenin ifadesi (K142-16). |

## enoksaparin_233a7201c8defb80

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review I1, bant taraması | bands[2] | {30,51,WARN} → **DÜZELT** | {31,51,WARN} | §4.2 s.7 "Şiddetli renal yetmezlik (kreatinin klirensi [15-30] mL/dk.)" ve s.8 "Orta dereceli böbrek yetmezliği (kreatinin klirensi 30-50 mL/dk)". [15,31) ile [30,51) 30'da örtüşüyordu (K141-11). Ortak uçta eylemler eşit (WARN) olduğundan uç düşük böbrek işlevli banda yazılır (kılavuz §4 bands, K133, K140-7). 50 ucu zaten böyle bölünmüştü. Not güncellendi. |
| 2 | okuyucu-6 UÇ1 | bands[1] [15,31) | WARN → **ONAY** | — | s.7 doz tablosu endikasyona göre: profilaksi "Günde bir kez S.C. 2.000 IU (20 mg)", tedavi endikasyonları "100 IU/kg (1 mg/kg)". Bantta tek günlük mg yok. Kılavuz §4 bands: "sayı belgede günlük mg olarak yoksa ... WARN". K153 levofloksasin emsali: bant başına birden çok rejim → WARN onaylandı. |

## ramipril_4e91de533f78c1aa

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[7] trimetoprim | → **ONAY** | §4.5 s.7 "(anjiyotensin II antagonistleri, trimetoprim ve sülfametoksazol ile sabit doz kombinasyonları, takrolimus, siklosporini içerir)". Örnek "trimetoprim ve [onun] sülfametoksazol ile sabit doz kombinasyonları" diye okunuyor; potasyum artıran etken trimetoprim. Tek başına sülfametoksazol örnek olarak adlandırılmıyor; KÜB'de aynen geçmeyen ad kurulmaz (K147-3). |
| 2 | okuyucu-6 UÇ5 | interactions[11] diüretikler | WARN (§4.5) → **ONAY** | §4.2 s.3-4 "Önceden diüretik tedavisi görmüş hastalarda ... diüretik dozu azaltılmalıdır" bir §4.2 dozlama yönergesi ve hasta durumu. Kılavuz ilaç-ilaç çiftini §4.3, §4.4 ve §4.5'ten alır (K140-4). Midazolam'da §4.2 narkotik cümlesi de aynı kuralla alınmadı. §4.5 "Antihipertansif ajanlar (örn. diüretikler)" → WARN. |

## rivaroksaban_e999fcecdeaa013a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review I1, okuyucu-6 UÇ2 | bands[1] [15,30), bands[2] [30,50) | DOSE_LIMIT 15 → **DÜZELT** | WARN, max null | §4.2 s.5 "Orta derecede (kreatinin klerensi: 30-49 mL/dak) ve ciddi (... 15-29 mL/dak) böbrek yetmezliği olan hastalarda aşağıda belirtilen dozlar uygulanmalıdır: • Non-valvüler atrial fibrilasyonu ... günde bir kez 15 mg’dır ... • DVT tedavisi, PE tedavisi ...: Hastalar ilk 3 hafta günde iki kez 15 mg ile tedavi edilmelidir." Aynı bantta iki endikasyon ve iki günlük doz var: NVAF 15, DVT/PE ilk 21 gün 30 (hesap gerektirir, §2). Tek günlük mg yok → WARN (kılavuz §4 bands; K153 levofloksasin emsali: bant başına birden çok rejim → WARN; enoksaparin bands[1] aynı). 15 yazılınca DVT/PE başlangıç dozu yanlışlıkla ADJUST_DOSE alıyordu; K156-8'in "titrasyon öncesi sınır" kuralı titrasyonla ilgili, endikasyon ayrımını kapsamıyor. Alıntılar: bands[1] s.5 "Ciddi böbrek yetmezliği (kreatinin klerensi: 15-29 mL/dak) ... dikkatli kullanılmalıdır."; bands[2] iki rejimi birlikte taşıyan s.5 cümlesi. Notlar güncellendi. |
| 2 | review M (normal_max) | normal_max_mg_per_day | 20 → **ONAY** | — | s.2 "Önerilen doz günde 1 kez 20 mg’dır. Bu doz aynı zamanda önerilen maksimum dozdur." K156-8: "maksimum" diye verilen en yüksek erişkin değer yazılır. DVT/PE ilk 21 gün "Toplam günlük doz 30 mg" (s.3) maksimum diye verilmiyor, notta. |
| 3 | okuyucu-6 UÇ3 | interactions[0]-[11] antikoagülanlar | CONTRAINDICATED → **ONAY** | — | §4.3 s.8 "... kateterin açık kalması için gereken dozlarda fraksiyone olmayan heparin (UFH) kullanılan durumlar veya antikoagülan tedavide geçiş yapılan özel koşullar ... hariç olmak üzere, herhangi bir diğer antikoagülan ilaçla ... eşzamanlı tedavi". İstisnalar kateter dozu ve geçiş prosedürü, ikisi de eş tedavi değil. K157-1 emsali verapamil "(yoğun bakım servisleri hariç ...)" → CI kaldı, istisna nota yazıldı. |
| 4 | okuyucu-6 UÇ4 | interactions[25]-[27] klaritromisin, eritromisin, flukonazol | WARN → **ONAY** | — | s.13 "çoğu hastada klinik olarak anlamlı olması muhtemel olmamakla birlikte, yüksek risk taşıyan hastalarda potansiyel olarak anlamlı olabilir." K156-5'in dışlaması "klinik anlamlılık ihtimali yok" der; bu metin ise bir alt grupta anlamlılığı açıkça söylüyor. PK artışı → WARN (K140-6). |

## sefiksim_d8e2035b1d5a96fb

Review: bulgu yok. Okuyucu UÇ'u yok. Bant taraması: [null,20) DOSE_LIMIT 200, örtüşme yok.

## siklosporin_30ea7a77f7202e63

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M1 | interactions[91], [92] mikofenolat sodyum / mofetil (alıntı) | → **DÜZELT** (yalnız alıntı) | s.21 "Diğer ilaç seviyelerinin azalmasına neden olan etkileşimler Transplant hastalarında siklosporin ile mikofenolat sodyum veya mikofenolat mofetilin eşzamanlı uygulanması, diğer immünosüpresanlarla karşılaştırıldığında mikofenolik asidin" | Cümle s.22'de bitiyor ("ortalama maruziyetini %20-50 oranında azaltabilir"). Kılavuz §3 iki sayfaya taşan alıntıyı tek sayfayla sınırlar ve alıntının alanı tek başına desteklemesini ister. Aynı sayfadaki alt başlık eklenince alıntı partneri ve azalma yönünü taşıyor (K153 metformin alıntı emsali). Değer WARN kalır; not eklendi. |
| 2 | review M2 | interactions[77] "DAA tedavisi" | DOSE_LIMIT → **ONAY** | — | §4.5 s.19 "Siklosporinin farmakokinetiği, DAA tedavisi sırasında ... siklosporinde olası doz ayarlaması gereklidir." → K155-1 DOSE_LIMIT. Ad belgenin ifadesi; kısaltma açılmaz, KÜB'de geçmeyen sınıf adı kurulmaz (K142-16, K147-3). 9.10'da eşleşmeyen partner olarak görünür (K153 metformin "krizonitib" emsali). |
| 3 | review M3 | interactions[3] "immünosupresan" | WARN → **ONAY** | — | §4.4 s.10 "birlikte multipl immünosupresan (siklosporin dahil) içeren tedavi şekli dikkatle uygulanmalıdır" eş tedavi yönergesi, hasta grubu listesi değil → "dikkatle" WARN. Eksiltili ad aynen (K147-3). Üye satırları (takrolimus vb.) ayrı partner (K141-12). |
| 4 | okuyucu-6 UÇ6 | s.18 artıran/azaltan listelerinin üyeleri | WARN → **ONAY** | — | s.17 "Siklosporinin biyoyararlanımını azalttığı ya da artırdığı bilinen tıbbi ürünler: Transplant hastalarında, ... siklosporin dozajında ayarlama yapılması gerekmektedir." Başlığın kapsamı bir sonraki başlığa ("Siklosporin düzeylerini azaltan etkileşimler") kadardır (K155-2). Doz yönergesi ayrıca "Transplant hastalarında" koşuluyla daraltılmış; transplant dışı hastada yönerge izlemdir (K156-4, K157-1 → WARN). Kendi doz fiili olan üyeler (rifampisin, oktreotid vb.) DOSE_LIMIT. |

## lansoprazol_4e8881fda1888b6e

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ7 | normal_max_mg_per_day | null → **ONAY** | s.4 "Klinik zorunluluk yoksa günlük 30 mg dozun aşılmaması gerekir." yalnız "Geriyatrik popülasyon" başlığı altında; ZES'te s.2 "180 mg’a kadar günlük dozlar kullanılmıştır". `normal_max` genel erişkin popülasyonun değeridir. Özel popülasyona ait üst sınır, K156-8 / K157-3 seftriakson emsalinde menenjit çocuk sınırının ("4 g aşılmamalıdır") alınmaması gibi alınmaz. Genel erişkin için açık maksimum yok ve dozlar endikasyona göre değişiyor → null (K140-2, P18 kural 9). |

## metamizol_7ba9dd096b7c12c3

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ8 | interactions (oral antikoagülanlar, kaptopril, lityum, triamteren, antihipertansifler, diüretikler) | yazılmadı → **ONAY** | §4.5 s.8 "Pirazolonlar ile ... etkileşimler olduğu ve kombine kullanımda antihipertansiflerin ve diüretiklerin etkinliğinin değişebildiği bilinmektedir. Metamizolün bu etkileşimlere ne düzeyde neden olduğu bilinmemektedir." Etkileşim metamizol için bildirilmiyor; eylem ya da PK değişikliği yok. Böyle cümleler K142-14'teki PK bildirmeyen "değerlendirilmemiştir" cümlesi gibi ele alınır. §4.0'a göre tabloya oturmayan cümlede alan boş kalır (K153 memantin-fenitoin emsali). |
| 2 | review M1, okuyucu-6 UÇ9 | hypersensitivity[3]-[9] narkotik olmayan analjezikler, salisilatlar, parasetamol, diklofenak, ibuprofen, indometazin, naproksen | yazıldı → **ONAY** | §4.3 s.3 "... (salisilatlar, parasetamol veya diklofenak, ibuprofen, indometazin, naproksen gibi diğer narkotik olmayan analjeziklere karşı bronkospazm ya da diğer anafilaktoid reaksiyonlar ... gelişen hastalar". §4.3'te kontrendikasyon olarak sayılan ve adı verilen ilaçlara karşı aşırı duyarlılık reaksiyonları. Kılavuz aşırı duyarlılığı alerji ve klinik durum diye ayırmıyor (K153 kolekalsiferol "kalsiyum hipersensivitesi" emsali). Örnekler ayrı öğe (K140-3). |

## Bant örtüşme taraması (16 belge)

`bands` ve ölçü başına `lab` aralıkları sıralanıp komşu çiftlerde `upper > lower`, açık uçlu örtüşme ve `lower >= upper` arandı. İlk taramada tek örtüşme enoksaparin [15,31) / [30,51) idi, DÜZELT 1 ile giderildi. Son tarama 16/16 temiz. Lab kuralı olan belge yok.

## Doğrulama

16 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k162/_packets.json` çıkış 0: şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| asiklovir | 1 | 0 | 0 |
| irbesartan | 2 | 0 | 0 |
| midazolam | 2 | 0 | 0 |
| parikalsitol | 1 | 0 | 0 |
| glimepirid | 0 | 0 | 0 |
| kandesartan | 1 | 0 | 0 |
| topiramat | 3 | 0 | 0 |
| ampisilin | 0 | 0 | 1 |
| duloksetin | 1 | 0 | 0 |
| enoksaparin | 1 | 1 | 0 |
| ramipril | 2 | 0 | 0 |
| rivaroksaban | 3 | 1 | 0 |
| sefiksim | 0 | 0 | 0 |
| siklosporin | 3 | 1 | 0 |
| lansoprazol | 1 | 0 | 0 |
| metamizol | 2 | 0 | 0 |
| **toplam** | **23** | **3** | **1** |

Değişen dosyalar (`rules/kub/on_dolum_k162/`): `enoksaparin_233a7201c8defb80.json` + `.notes.json`, `rivaroksaban_e999fcecdeaa013a.json` + `.notes.json`, `siklosporin_30ea7a77f7202e63.json` + `.notes.json` (yalnız alıntı ve not), `ampisilin_2ed731fb354ea6d4.json` + `.notes.json` (UÇ, güvenli seçenek WARN).

## Yazara giden uç durum

1. **ampisilin_2ed731fb354ea6d4 · interactions[6] aminoglikozitler** · (a) CONTRAINDICATED (K131 koşulsuz "kullanılmamalıdır"; K157-1 seftriakson Ringer emsali) · (b) WARN · (c) yazılmaz (K146 D19 yalnız in vitro; K156-12 seftriakson geçimsizlik emsali) · alıntı §4.5 s.4 "Ampisilin ile aminoglikozitler arasında in vitro inaktivasyon gözlendiği için bir arada kullanılmamalıdır."; §6.2 s.11 "Ampisilin çözeltileri aminoglikozidler ... ile karıştırılmamalıdır." · neden: lafız CI diyor, gerekçe yalnız in vitro karışım geçimsizliği. D19 PK cümlesi için yazılmış; eylem fiilli cümleyi kapsayıp kapsamadığı kurallarda yok. CI, klinikte yaygın ampisilin + aminoglikozit kombinasyonunu HHR'ye sokar. Taslakta: WARN.
