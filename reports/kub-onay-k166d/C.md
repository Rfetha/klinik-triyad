# K166 d partisi ön-dolum onay kararları: C grubu (paket 34..49, 16 belge)

Karar ajanı: karar-C (K148 yolu; K153, K162, K166). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K131, K133, K140-K143, K146, K149-2, K155-K158, K164, K167, K168, K169 (K168-2 ve K169-3 bağlayıcı); emsal biçim `reports/kub-onay-k166c/C.md`.
Girdiler: `reports/kub-onay-k166d/review-C.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-5.md` (paket 34..41, UÇ 1-4) ve `okuyucu-6.md` (paket 42..49, UÇ 1-5).
Karar türleri: **ONAY** (taslak kalır; bulgu reddedildi ya da UÇ kuralla kapandı) · **DÜZELT** (kural ya da emsalle değişti) · **UÇ** (kurallar iki yönü de destekliyor; yazara gider) · **DÜŞÜR** (mükerrer etken).
Her karar için KÜB metni (`sources/kub/txt/<document_id>.txt`) yeniden okundu. `A.md` bu rapor yazılırken önce yalnız giriş bölümüyle vardı ("ortak okumalar K168-2, K169-3 ve K156-8'e harfiyen bağlandı"), ortak karar (G) `normal_max` sonradan eklendi (aşağıda ortak karar 1 ile uyumlu); `B.md` yoktu. Aşağıdaki ortak kararlar bu okumayla ve k166c C ortak kararlarıyla aynıdır.

Not: review-C iki başlıkta paket dışı belge kimliği yazıyor (`ibandronat_2ef2fd9cd9f2e4e7`, `lauromacrogol-400_6f2d9ba5ff9e46bd`). Paketteki belgeler `ibandronat_f251e3c294d57f5f` ve `lauromacrogol-400_15e96bfa25edc098`; içerik paket belgesiyle uyumlu, yalnız başlık yazımı yanlış.

## Ortak kararlar

1. **`normal_max_mg_per_day` (K156-8, K168-2, K140-2).** Değer belgenin yazdığı en yüksek erişkin günlük dozdur; endikasyona ya da süreye özgü alt ya da üst değer nota gider. Birim okuması hesap değildir: g → mg (seftriakson 4 g → 4000 emsali) ve "doz birimi × birim gücü" aynı cümlede verilmişse (K140-2 kapsül gücü emsali). Çarpanla verilen tavan (k166c fusidat "2 katına kadar", akarboz "3x200") hesaptır ve null kalır. Bu partide: domperidon 30 (DÜZELT), mikofenolat 3000 (DÜZELT), lornoksikam 16, anidulafungin 100, simvastatin 80, indapamid 1.5 (ONAY).
2. **Adsız grup satırları ve adlar (K168-2, K142-16).** Belgenin etki ya da mekanizmayla adlandırdığı grup satırları kalır ("Torsades de Pointes'i indükleyen ilaçlar", "Hipokalemiye neden olan diğer bileşikler", "OATP1B1 taşıyıcı proteini inhibitörleri", "Glukuronidasyonu etkileyen diğer tıbbi ürünler", "Enterohepatik resirkülasyonuna etki eden tıbbi ürünler"). "Bazı" ve "Diğer" niteleyicisi adın parçasıdır, düşürülmez (onaylı paroksetin/lurasidon "bazı antipsikotikler", donepezil "Diğer antipsikotikler"). Anlamsız etiket ("Diğer bazı ilaçlar") yazılmaz, örnekleri yazılır (domperidon; k166c ortak 2).
3. **Sınıf üyesi sınıfın eylemini alır (K168-2, K169-3).** Eylemli bir sınıf cümlesinde "ör." ile adı geçen üyenin kendi PK paragrafındaki "klinik olarak anlamlı değişiklik yok / klinik sonuç görülmedi" cümlesi yalnız o PK paragrafından çift üretilmesini engeller (K156-5 "aynı pasajda"); eylemli cümleden gelen satırı geri almaz (k166c lamivudin trimetoprim, k166b bosentan ketokonazol emsali). Masitentan siklosporin ve mikofenolat telmisartan bu kuralla kapandı. Kapsam sınırı: K168-2 sınıfın kendi cümlesinde ya da listesinde adı geçen üyeye uygulanır. Belge üyeyi ayrı bir başlık altında kendi eylemiyle adlandırıyorsa üye o eylemi taşır (domperidon azitromisin/roksitromisin "dikkat gerektirir" başlığı; aşağıda).
4. **Doz sözcüğü yönergenin içeriğiyse DOSE_LIMIT (K155-1, K156-3).** K156-3 yalnız yan cümle ya da koşuldaki doz sözcüğünü etkisiz sayar. Doz azaltımı izlem/dikkat fiilinin nesnesi olarak yönergenin kendisiyse ("statin dozunun azaltılması ihtiyacı izlenmelidir") koşullu azaltımdır ve DOSE_LIMIT olur (k162 C "doz ayarlaması yapılmasına dikkat edilmelidir" emsali). Akarboz digoksin (k166c, zarf yan cümlesi) ile ayrım budur.
5. **Kaynak bölüm (K168-2).** 13 belgedeki 337 etkileşim satırının `field_sources.section` değeri 4.3, 4.4 ya da 4.5; `source` bölüm ve sayfasıyla aynı. §4.2, §4.6 ve §4.7 kaynaklı satır yok.

## doksorubisin_300d540f8897b2e7

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ1, review M | bands[0] [30,60) GFR NO_ISSUE | → **ONAY** (UÇ kuralla kapandı) | §4.2 s.2 "orta şiddetli böbrek bozukluğu, önerilen dozların değiştirilmesi için bir neden oluşturmaz." "Orta şiddetli" tek sözel derecedir (orta, G3); K143 birleşik aralığı iki derece adı geçen ifadeye ("hafif veya orta") verir. Aynı belgenin "Böbrek yetmezliği ile ilgili veri mevcut değildir." (s.3) cümlesi derecesizdir (kılavuz §5 kapsam dışı), bant üretmez, bu yüzden aynı alan için ikinci değer ve `conflicts` da yoktur. Ölçü adı yok → GFR (D20). |
| 2 | review M | interactions[2] "anti-kanser tedaviler" ile [9] "sitotoksik ilaçlar" | iki satır → **ONAY** | Eş ad değil, farklı kapsamlı iki sınıf (anti-kanser tedaviler hormonal ve hedefe yönelik ajanları da kapsar). Sınıf adları belgede ayrı geçiyor (K141-12, K142-16). İki satır da WARN; araç sonucu değişmez. |
| 3 | review M | interactions[5] sitarabin WARN | → **ONAY** | §4.4 s.6 cümlesi iki ilacın birlikte kullanımındaki advers olayı (kolon ülserasyonu/nekrozu) bildiriyor; hasta grubu bağlamdır, bir "X kullanan hastalar" risk listesi değildir (K156-2 uygulanmaz). PK değişmeden advers olay artışı WARN (K156-5). |

Öteki alanlar review ile aynı: normal_max null (mg/m2, siklus başına); lab [] (bilirubin mg/100 mL, dönüştürme yasak); gebelik WARN; kardiyotoksik ajanlar WARN (K156-4 koşullu yasak).

## esmolol_02f6283a65123c77

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M | interactions[38],[39],[41]-[43] varfarin, digoksin, morfin, suksametonyum klorür, mivakuryum WARN; [40] Dijital glikozitleri WARN | → **ONAY** | — | §4.5 s.13 "klinik açıdan çok önemli olmamakla birlikte ... titrasyon dikkatli yapılmalıdır." Cümle açık eylem fiili taşıyor; K142-14 ve K140-6 istisnaları yalnız eylemsiz PK bildirimi için. k166c sevelamer (açık izlem fiili → WARN) ile aynı karar. |
| 2 | review M | interactions[17] beta blokör ajan WARN | → **ONAY** | — | §4.5 s.11 "anestezist bilgilendirilmelidir" açık eylem fiili; ilaç-ilaç çifti (ikinci beta blokör), hasta durumu değil. |
| 3 | review M | conflicts (pregnancy) | [] → **DÜZELT** | conflicts[0]: §4.6 s.14 "kullanılmamalıdır" ↔ aynı sayfa "tedavisi gerekli olursa ... izlenmelidir"; en ağır hüküm alındı | K156-11 "çelişki conflicts'a". Değer CONTRAINDICATED kalır (koşulsuz "kullanılmamalıdır", K131, K37). Tek alıntı sınırı biçimsel (k166c akarboz emsali). |

Öteki alanlar review ile aynı: bant yok (derecesiz); normal_max null (mcg/kg/dk); verapamil CI (K157-1 yol + 48 saat penceresi); doz cümleli satırlar DOSE_LIMIT (K155-1).

## hiyosin-n-butilbromur_ac544b1b8f20b284 (paket adı hiyosin-n-butilbromür)

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5, review I | belge/etken | → **DÜŞÜR** | Hiyosin-N-butilbromür = skopolamin-N-butilbromür, ATC A03BB01; onaylı `skopolamin_n_butil` (altın belge `skopolamin-n-butil_757d6e4f74677c53`, BUTOPAN 10 mg film tablet) aynı etken. K168-3 alendronat emsali: mükerrer düşer. `.json` ve `.notes.json` silindi; `_packets.json` ve `scope_k166d.json` items'tan çıkarıldı, `meta.skipped`'a `duplicate_of_skopolamin_n_butil` eklendi. |

Taslak ile onaylı kayıt arasındaki farklar (yazarın bilgisine, onaylı kayda dokunulmadı):
- Gebelik: taslak CONTRAINDICATED (MOLİT §4.3 s.2 madde "- Hamileyseniz, emziriyorsanız"; §4.6 "kaçınılmalıdır"), onaylı WARN (BUTOPAN §4.6 s.3 "Önlem olarak, gebelik döneminde BUTOPAN kullanımından kaçınılmalıdır."; BUTOPAN §4.3'te gebelik maddesi yok).
- normal_max: taslak 100 (MOLİT §4.2 "Günlük en yüksek doz olan 100 mg aşılmamalıdır."), onaylı null (BUTOPAN §4.2 "Günde 3-4 kez 1-2 film tablet." hesap gerektirir, K140-2).
- Taslakta ek satırlar: "antikoagülan ilaç" WARN (i.m. hematom; yol MOLİT'in kendi yolu), "antipsikotikler". Endikasyonda endoskopi/radyoloji girişim spazmı (enjeksiyon formuna özgü).
- Değerlendirme: onaylı kayıt kendi belgesine göre doğru (altın, yazar onaylı); farklar firmalar ve formlar arası (K8, `rules/kub/conflicts.json` kapsamı), belge içi okuma hatası değil. Bu yüzden GERÇEK UÇ değil. Etkenin tek kuralı oral BUTOPAN'dan geldiği için enjeksiyon ürünlerinde 100 mg/gün tavanı ve §4.3 gebelik maddesi kural tabanında görünmez.

## indapamid_bd8f18bec7c37c5d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-5 UÇ2, review M | lab[0] K [null,3.4) WARN | → **ONAY** (UÇ kuralla kapandı) | — | Sayısal eşik yalnız §4.4 s.2 "Hipokaleminin başlama riski (< 3,4 mmol/l) belli yüksek risk popülasyonunda önlenmelidir;" cümlesinde ve "önlenmelidir" lab için WARN'dır (kılavuz §4.0, K133). §4.3 s.2 "– Hipokalemi." sayısız sözel kontrendikasyondur; kılavuz §4 sözel ifadeyi lab'e sokmaz. İkisini birleştirip CI yazmak belgede yazmayan bir "K<3,4 kontrendike" değeri üretir (kılavuz §2, K24). Risk popülasyonu koşulu kayda geçmiyor (WARN her hastaya; güvenli yön). |
| 2 | review M | interactions[12] partner | "antipsikotikler" → **DÜZELT** | "Bazı antipsikotikler" | Ortak karar 2. Ad belgenin ifadesiyle (K142-16; onaylı paroksetin ve lurasidon "bazı antipsikotikler"). "– Diğer antipsikotikler (örn. pimozid)" eş ad, ilk geçen ad yazılır (K156-6); not güncellendi. Alıntı değişmedi. |
| 3 | review M | interactions[47] "gluko ve mineralakortikoidler (sistemik)", [64] "Kortikosteroidler" | iki satır → **ONAY** | — | Belge iki ifadeyi ayrı maddelerde ve farklı etkiyle (hipokalemi s.5; antihipertansif etkinin azalması s.6) kullanıyor; belge eş adlığı tanımlamıyor. k166c kalsitriol ("Dijital" / "kardiyak glikozitler") emsali: eş adlık kesin değilse iki satır kalır; ikisi de WARN, araç sonucu değişmez. |
| 4 | review M | interactions[59]-[60] alıntı (başlık satırı s.5) | → **ONAY** | — | Ad s.5 başlığında, etki cümlesi ("Antihipertansif etki ve artmış ortostatik hipotansiyon riski (ilave etki)") s.6'da ve adı taşımıyor; eylem ise "Dikkate alınması gereken kombinasyonlar" başlığından (K155-2). Hiçbir tek sayfalık parça eylem fiili taşımadığı için posakonazol (k166c) emsali (eylem fiilini taşıyan parça) uygulanmaz; adı taşıyan parça kalır. |

Öteki alanlar review ile aynı: CrCl [null,30) CI; normal_max 1.5 (K140-2 tablet gücü); lityum DOSE_LIMIT; TdP listesi WARN; metformin WARN (K156-4).

## otilonyum_2d83635c1a211fe2

Review: bulgu yok. Okuyucu UÇ'u yok. Kontrol: bant yok (§4.2 "doz ayarlamasına gerek yoktur" derecesiz; not var); normal_max null ("günde 2-3 defa bir tablet" hesap); gebelik WARN ("tedbirli olunmalıdır"); aşırı duyarlılık "otilonyum bromür" (K140-1); etkileşim yok (§4.5 "hiçbir etkileşim çalışması yapılmamıştır", D19). Değişiklik yok.

## roksadustat_4535405067d45c4f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-5 UÇ3, review M | interactions[9] statinler, [10] simvastatin, [11] rosuvastatin, [12] atorvastatin | WARN → **DÜZELT** (UÇ kuralla kapandı) | DOSE_LIMIT ×4 (alıntılar aynı) | Ortak karar 4. §4.5 s.9 "statinlerle ilişkili advers reaksiyonlar ve statin dozunun azaltılması ihtiyacı izlenmelidir. Her bir hasta için uygun statin dozuna karar verirken statin reçeteleme bilgilerine bakınız." Doz azaltımı yan cümlede ya da koşulda değil, yönergenin kendi içeriği (koşullu azaltım, K155-1 "gerekebilir" eşdeğeri); cümlede izlem ve doz yönergesi birlikte, ağır olan kalır (kılavuz §4 interactions). Üç statin belgenin adlandırdığı üyeler; kendi paragrafları eylemsiz PK (EAA 1,8-2,9 kat), sınıf satırının eylemini alır (K168-2). Review'un ikinci gerekçesi kullanılmadı: "BCRP veya OATP1B1 substratları olan **diğer** tıbbi ürünler" statinleri dışarıda bırakıyor. Onaylı rosuvastatin kaydındaki roksadustat DOSE_LIMIT ile de tutarlı. Not güncellendi. |
| 2 | review M | interactions[1] "çok değerlikli katyonlar içeren diğer tıbbi ürünler", [4] "kalsiyum, demir, magnezyum veya alüminyum içeren diğer ürünler" | iki satır → **ONAY** | — | [4] sınıfın açık üye listesi, [1] sınıf adı; sınıf ile üyesi ayrı partner (K141-12, K140-3). İkisi de WARN. |
| 3 | review, brief | belge seçimi (scope.json doc_id farkı) | → **ONAY** | — | Paket belgesi `4535405067d45c4f` `rules/kub/primary.json` ROKSADUSTAT kökünün esas belgesi (reason `newer_other_doc`); `scope.json` kökündeki `4d82a368d37250c2` hedef belgedir, K154 primary.json'u esas alır. `kub_approved.select_sources` k166d için 47/47 kaynağı buluyor. |

Öteki alanlar review ile aynı: bant yok; normal_max null (haftada üç kez, mg/kg koşullu); gebelik CI (3. trimester); fosfat bağlayıcılar WARN (K156-4 zaman aralığı); gemfibrozil/probenesid DOSE_LIMIT.

## simvastatin_f1c26b8a4c0a55ef

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M, brief | bands[0] CrCl [null,30) WARN | → **ONAY** | §4.2 s.2 "günde 10 mg'ı aşan dozların verilmesi dikkatle değerlendirilmeli ve gerekiyorsa, dikkatle verilmelidir." Cümle 10 mg üstüne açıkça izin veriyor; tavan ya da azaltım yönergesi değil. Bantta DOSE_LIMIT "azaltılmış doz ya da doz üst sınırı" ister (kılavuz §4 bands); "dikkatle" → WARN (K131). K155-1'in koşullu fiil listesi ("yeniden değerlendirilmeli") yalnız etkileşim içindir. 10 mg nota düşülü. |
| 2 | review M | interactions[26] "daha az güçlü CYP3A4 inhibitörleri" WARN, [28] "orta derecede CYP3A4 inhibitörleri" DOSE_LIMIT | iki satır → **ONAY** | İki ayrı tanımlı sınıf: "daha az güçlü" göreli (örnekler flukonazol, verapamil, diltiazem), "orta derecede" EAA 2-5 kat ile tanımlı. Yazım varyantı değil (D18, K156-6 uygulanmaz). Diltiazem ve verapamil kendi "20 mg'ı geçmemelidir" satırlarıyla DOSE_LIMIT; flukonazol kendi cümlesinin eylemini (WARN) taşır. |
| 3 | brief | interactions[21] fusidik asit CI | → **ONAY** | §4.4 s.6 "Simvastatin fusidik asid ile birlikte kullanılmamalıdır." koşulsuz; tablo "önerilmemektedir" ve "vaka bazında" istisnası K157-1 fusidik asit–statin kullanıcı kararıyla CI'ı değiştirmez (k166c fusidat emsali). |

Öteki alanlar review ile aynı: [30,60) NO_ISSUE (orta, K143); normal_max 80; ALT/AST [3,null) CI (kes + eşik, D5); CK [5,null) WARN (koşullu kesme); gebelik CI.

## anidulafungin_ff32d30608b6e3ee

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ4, review M | bands [], measure null | → **ONAY** (UÇ kuralla kapandı) | §4.2 s.4 "Diyalize girenler de dahil herhangi bir derecede böbrek yetmezliği olan hastalarda doz ayarlaması gerekli değildir." "Herhangi bir derece" K143 tablosundaki adlandırılmış derecelerden (hafif/orta/şiddetli) değildir; derecesiz ifade bant olmaz (kılavuz §5 kapsam dışı). [null,90) sınırını tablo değil yorum üretir. |

Öteki alanlar review ile aynı: normal_max 100 (erişkin idame; yükleme dozu yazılmadı); gebelik WARN; anestezik ajanlar WARN (K164 in vitro/klinik dışı + açık fiil).

## dalteparin_0bf6a2f000f37cc3

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M, brief | bands[0] SCr [1.7,null) WARN | → **ONAY** | §4.4 s.8 "serum-kreatinin ≥1,7 mg/dl ... dozun azaltılması düşünülmelidir." Doz IU, günlük mg yok → DOSE_LIMIT değil WARN (kılavuz §4 bands). Ondalık ölçü, lower = 1.7 (K141-9). Hüküm kararsız KAH uzun süreli tedavisine özgü; koşul kayda geçmiyor (WARN her endikasyonda, güvenli yön). §4.2 s.5 "kreatinin düzeyi> normal değerin 3 katı" ÜSN katı kreatinindir, SCr mg/dL bandı olamaz, CRE LabRule böbrek dozu için yasak; sözel "ciddi" bandı tek `measure` (SCr) kuralıyla yazılamaz (K143). Not var. |

Öteki alanlar review ile aynı: normal_max null (IU); gebelik WARN; heparinden aktarılan "göz ardı edilemez" nitrogliserin/penisilin/kinin/tütün satırı yazılmadı (K168-2 kuramsal, K169-3 tütün).

## domperidon_8108adf788d381fe

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M, brief | source | "KÜB §4.5, s.4" → **DÜZELT** | "KÜB §4.2, s.2" | Kılavuz §4 `source`: böbrek bandı varsa böbrek eşiğinin ana bölümü ve sayfası. Bant §4.2 s.2'de. |
| 2 | okuyucu-6 UÇ1, review M, brief | normal_max_mg_per_day | null → **DÜZELT** (UÇ kuralla kapandı) | 30; alıntı §4.2 s.1 "Günlük maksimum doz 30 mL olacak şekilde, günde üç defaya kadar 10 mL (mL’sinde 1 mg domperidon içeren oral süspansiyon)." | Ortak karar 1. Değer "maksimum" ile verilmiş erişkin günlük doz (K156-8). Birim gücü aynı cümlede (1 mg/mL); doz birimi × birim gücü okuması K140-2 kapsül gücü emsalidir, çarpanlı tavan (fusidat, akarboz) değildir. Belge aynı değeri mg/gün olarak da yazıyor: §4.2 s.2 ve §4.4 s.3 "günde 30 mg’dan fazla doz". `field_sources` eklendi, not güncellendi. |
| 3 | okuyucu-6 UÇ2, review | interactions: "Sorbitol (veya fruktoz) içeren ürünler" | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | §4.4 s.4 uyarısı ürünün yardımcı maddesine (sorbitol) ait. Kural etkenindir (K8: etken başına tek kural, firmalar arası); yardımcı madde içeriği ürüne özgüdür ve kılavuz §4 yardımcı maddeyi kural alanı saymaz (`hypersensitivity` dışlaması aynı gerekçe). Diyetle alım kısmı gıda (K35). Partner bir etken ya da ilaç sınıfı değil. |
| 4 | review M | interactions[62]-[65] azitromisin, roksitromisin, "QT aralığında uzama yapan makrolidler", "bradikardi ve hipokalemiyi tetikleyen ilaçlar" WARN | → **ONAY** | — | Ortak karar 3 kapsam sınırı. Belge bu ilaçları §4.5 s.5'te ayrı "Aşağıdaki ilaçlarla birlikte kullanımı dikkat gerektirir:" başlığı altında kendi eylemiyle adlandırıyor; CI listesinde ("Aşağıdaki ilaçlarla birlikte kullanımı kontrendikedir; QTc’yi uzatan ilaçlar") yer almıyorlar. Sınıf ile üyesi ayrı partner (K141-12); CI sınıf satırı [0] ayrıca duruyor. |

Öteki alanlar review ile aynı: [null,30) GFR WARN (sözel şiddetli, günlük mg yok); gebelik WARN; QT ve güçlü CYP3A4 inhibitör listeleri CI; apomorfin WARN (K157-1 kaçış); levodopa yazılmadı (K140-6).

## ibandronat_f251e3c294d57f5f

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6, review I | belge/etken | → **DÜŞÜR** | Onaylı `ibandronik_asit` (k166c, belge `ibandronik-asit_e9339a204c77f755`, oral) ile aynı etken ve ATC M05BA06 (K168-3 emsali). `.json` ve `.notes.json` silindi; `_packets.json` ve `scope_k166d.json` items'tan çıkarıldı, `meta.skipped`'a `duplicate_of_ibandronik_asit` eklendi. |

Farklar (yazarın bilgisine): taslak belge SEMPRİBAN 3 mg/3 mL i.v.; measure, bantlar ([null,30) WARN, [30,90) NO_ISSUE), normal_max null, gebelik CI ve aşırı duyarlılık onaylıyla birebir aynı. Onaylıda 8 etkileşim satırı daha var (NSAİİ, asetil salisilik asit, kalsiyum destekleyicileri, antiasitler, multivalent katyonlar, alüminyum, magnezyum, demir); i.v. belgede §4.5 etkileşim vermiyor ("metabolik etkileşimler olası görünmemektedir"). Onaylı kayıt kendi belgesine göre doğru; GERÇEK UÇ değil. Emilim kaynaklı satırlar (kalsiyum, antiasit, katyonlar) oral forma özgüdür; tek kural i.v. ürünlere de uygulanırsa bu satırlar i.v. üründe gereksiz uyarı üretir (K8 firmalar/formlar arası fark).

## lauromacrogol-400_15e96bfa25edc098

Review: bulgu yok. Okuyucu UÇ'u yok. Kontrol: bant yok (böbrek bölümü yok; not var); normal_max null (mg/kg, işlem başına); gebelik WARN ("kesinlikle gerekli olmadıkça ... kullanılmamalıdır", K133); "Diğer anestezikler" WARN (eylemsiz klinik risk, K140-6); kub_date 2019-01-04 ("10. KÜB’ÜN YENİLENME TARİHİ 04/01/2019"). Değişiklik yok.

## lornoksikam_e576ff1d16b8f1f7

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review (bilgi) | measure GFR, bands [null,30) CI, [30,90) WARN | → **ONAY** | Sayısal eşikler µmol/L serum kreatinin ("> 700 µmol/L", "150-300", "300-700"); birim dönüştürme yasak (K156-9 genel kural), SCr mg/dL bandı olamaz. §4.2 sözel dereceler KDIGO'ya çevrildi (K143), §4.2'de ölçü adı yok → GFR (D20). Onaylı tenoksikam ile tutarlı. |
| 2 | review (bilgi) | normal_max 16 | → **ONAY** | Ortak karar 1. §4.2 s.1 "Tedavinin ilk gününden sonra önerilen maksimum doz günde 16 mg’dır." "Maksimum" ile verilen değer (K156-8). İlk gün 16 + 8 mg hesapla çıkar ve süre koşuludur, nota gider (K156-8 "süre koşulu nota"). Fusidat/akarboz emsalinden farkı: oradaki tavan genel erişkin rejiminin tavanıydı, burada tek günlük başlangıç izni. |

Öteki alanlar review ile aynı: gebelik CI (3. trimester); aşırı duyarlılık lornoksikam, aspirin, NSAİİ'ler; etkileşim satırları WARN.

## masitentan_ab26c619d9d6670f

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M, brief | lab[0]-[1] ALT/AST [3,null) WARN (uln) | → **ONAY** | §4.3 s.3 "Hepatik aminotransferaz başlangıç değerleri (> 3 × NÜS ...)" ve §4.4 s.3 "> 3 × NÜS yüksek aminotransferaz düzeyleri ... olan hastalarda başlatılmamalıdır". K156-10'a göre K142-15 yalnız "sağlanmazsa tedavi ertelenir" türü kür öncesi eşikleri dışlar; "başlanmamalı" eşiği yazılır. Yasak tedavi başlangıcıyla (zaman) nitelenmiş, koşulsuz değil → WARN (K156-4); tedavi sırasında 3 × NÜS için kesme eşiği yok (sonlandırma birleşik koşullu, D5 uygulanmaz). Onaylı bosentan [3,5) WARN ile tutarlı. ÜSN katı, lower = 3 (K141-9). |
| 2 | okuyucu-6 UÇ3, review M | interactions[18] siklosporin WARN | → **ONAY** (UÇ kuralla kapandı) | Ortak karar 3. §4.4 s.4 ve §4.5 s.5 "orta dereceli CYP3A4 inhibitörü (ör. siprofloksasin, siklosporin, ...) ... dikkatli olunmalıdır" eylemli sınıf cümlesi (K140-3, K168-2). §4.5 s.6 "Siklosporin A:" paragrafındaki "klinik olarak anlamlı ölçüde değiştirmemiştir" yalnız o PK paragrafından çift üretilmesini engeller (K156-5 "aynı pasajda"). Not kapatıldı. |

Öteki alanlar review ile aynı: [null,30) GFR WARN ("dikkatli olunması önerilmektedir", K149-2); derecesiz "doz ayarlaması gerekli değildir" bant değil; normal_max 10; gebelik CI; CYP3A4 indükleyici/inhibitör satırları WARN.

## metilprednizolon_153ebd2484b4778f

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6, review I | belge/etken | → **DÜŞÜR** | Kaynak metin onaylı `metilprednisolon` belgesiyle (`metilprednisolon_4bf5fd971a1b8403`) bayt bayt aynı (md5 907a035281f662e797dbb96f44243d08, yeniden doğrulandı); taslak onaylı kayıtla `active_ingredient` (z/s yazımı) dışında alan alan aynı. ATC H02AB04. K168-3 emsali. `.json` ve `.notes.json` silindi; `_packets.json` ve `scope_k166d.json` items'tan çıkarıldı, `meta.skipped`'a `duplicate_of_metilprednisolon` eklendi. Fark yok, GERÇEK UÇ yok. |

## mikofenolat-mofetil_abb19abaaa3df34f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-6 UÇ5, review M, brief | normal_max_mg_per_day | null → **DÜZELT** (UÇ kuralla kapandı) | 3000; alıntı §4.2 s.2 "Kalp transplantasyonlu hastalarda önerilen doz günde iki kez 1,5 g’dır (günlük doz 3 g)." | Ortak karar 1. K168-2: `normal_max` en yüksek erişkin günlük değerdir, endikasyona özgü alt değer nota (k166b lamotrijin 700 "maksimum" sözcüğü taşımıyordu). Açık maksimum yoksa önerilen günlük doz (K140-2); belge günlük dozu kendisi yazıyor ("günlük doz 3 g"), hesap yok, yalnız g → mg. Böbrek nakli 2 g ve pediyatrik "günde maksimum 2 g" nota. `field_sources` eklendi, not güncellendi. |
| 2 | okuyucu-6 UÇ4, review M | interactions[15] telmisartan WARN (ve [13] grup, [14] isavukonazol) | → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 3. §4.5 s.9 "Glukuronidasyonu etkileyen diğer tıbbi ürünler (örn: isavukonazol, telmisartan) ... dikkatli olunması önerilmelidir." eylemli sınıf cümlesi (K140-3, K168-2). "Telmisartan:" alt başlıklı paragraftaki "herhangi bir klinik sonucu görülmemiştir" yalnız o PK paragrafını dışlar (K156-5). Masitentan siklosporin ile aynı karar. Not kapatıldı. |
| 3 | brief, review | pregnancy WARN | → **ONAY** | — | §4.3 s.4 ve §4.6 "Organ reddini önlemek için uygun bir alternatif tedavi olması durumunda ... gebelik sırasında kontrendikedir / kullanılmamalıdır." Yasak koşulla daraltılmış (alternatif yoksa kullanım açık) → WARN (K156-4, K157-1). "Gebelik saptandığında durdurulmalı" türü hüküm yok (K156-11 CI tetiklenmez); "negatif gebelik testi olmadan başlanmamalıdır" kür öncesi koşul (K142-15). Doğurganlık maddesi kapsam dışı. |

Öteki alanlar review ile aynı: bands[0] GFR [null,25) WARN ("günde iki kere 1 g’dan fazla dozların uygulanmasından kaçınılmalıdır"; günlük mg yazılı değil, 2 × 1 g hesap → WARN); lab [] (nötrofil Özarda kodu değil); rifampisin DOSE_LIMIT.

## Bant örtüşme, tekrar ve mükerrer taraması

13 belgede `bands` ve ölçü başına `lab` aralıkları tarandı: örtüşme ya da `lower >= upper` yok. Bant içeren belgeler: doksorubisin, indapamid, simvastatin, dalteparin, domperidon, lornoksikam, masitentan, mikofenolat; lab içeren: indapamid (K), simvastatin (ALT, AST, CK), masitentan (ALT, AST). Aynı belgede küçük harfle aynı partner adı tekrarı yok.
Mükerrer etken: 3 (hiyosin-n-butilbromür, ibandronat, metilprednizolon), üçü de DÜŞÜR. Kalan 13 etken `rules/kub/onayli/` altında ad ya da ATC eşi taşımıyor (review taraması).

## Doğrulama

Kalan 13 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166d/_packets.json` çalıştırıldı, hepsi çıkış 0: şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0. Değişen 5 belgede sonuç aynı. `kub_approved.select_sources` k166d kapsamında 47/47 etkenin kaynağını `on_dolum_k166d` paketinde buluyor (salt okuma denemesi; build çalıştırılmadı).

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| doksorubisin | 3 | 0 | 0 | 0 |
| esmolol | 2 | 1 | 0 | 0 |
| hiyosin-n-butilbromür | 0 | 0 | 0 | 1 |
| indapamid | 3 | 1 | 0 | 0 |
| otilonyum | 0 | 0 | 0 | 0 |
| roksadustat | 2 | 1 | 0 | 0 |
| simvastatin | 3 | 0 | 0 | 0 |
| anidulafungin | 1 | 0 | 0 | 0 |
| dalteparin | 1 | 0 | 0 | 0 |
| domperidon | 2 | 2 | 0 | 0 |
| ibandronat | 0 | 0 | 0 | 1 |
| lauromacrogol 400 | 0 | 0 | 0 | 0 |
| lornoksikam | 2 | 0 | 0 | 0 |
| masitentan | 2 | 0 | 0 | 0 |
| metilprednizolon | 0 | 0 | 0 | 1 |
| mikofenolat mofetil | 3 | 1 | 0 | 0 |
| **toplam** | **24** | **6** | **0** | **3** |

Okuyucu UÇ'ları (9): hepsi kuralla kapandı (okuyucu-5 UÇ1 ONAY, UÇ2 ONAY, UÇ3 DÜZELT, UÇ4 ONAY; okuyucu-6 UÇ1 DÜZELT, UÇ2 ONAY, UÇ3 ONAY, UÇ4 ONAY, UÇ5 DÜZELT).

Değişen dosyalar:

- `rules/kub/on_dolum_k166d/esmolol_02f6283a65123c77.json`: conflicts[0] (gebelik).
- `rules/kub/on_dolum_k166d/indapamid_bd8f18bec7c37c5d.json` + `.notes.json`: interactions[12] "Bazı antipsikotikler"; UÇ notu kapatıldı.
- `rules/kub/on_dolum_k166d/roksadustat_4535405067d45c4f.json` + `.notes.json`: interactions[9]-[12] DOSE_LIMIT.
- `rules/kub/on_dolum_k166d/domperidon_8108adf788d381fe.json` + `.notes.json`: normal_max 30 (+ field_sources), source "KÜB §4.2, s.2"; sorbitol notu kapatıldı.
- `rules/kub/on_dolum_k166d/mikofenolat-mofetil_abb19abaaa3df34f.json` + `.notes.json`: normal_max 3000 (+ field_sources); telmisartan notu kapatıldı.
- Yalnız not kapatma (`.notes.json`): doksorubisin, anidulafungin, masitentan.
- Silinen (DÜŞÜR): `hiyosin-n-butilbromur_ac544b1b8f20b284`, `ibandronat_f251e3c294d57f5f`, `metilprednizolon_153ebd2484b4778f` (`.json` ve `.notes.json`).
- `rules/kub/on_dolum_k166d/_packets.json`: 50 → 47 girdi (3 çıkarıldı).
- `rules/kub/scope_k166d.json`: items 50 → 47; `meta.skipped`'a 3 girdi (`duplicate_of_skopolamin_n_butil`, `duplicate_of_ibandronik_asit`, `duplicate_of_metilprednisolon`, rank null; k166b alendronat biçimi).

## Yazara giden uç durum

Yok. Okuyucuların 9 UÇ'u ve review'un koordinatöre bıraktığı maddeler K140-K169 ile kapandı.

Yazarın bilgisine (karar gerektirmez):

- Parti 47 etkene indi; K168-3'e göre yerine sıradaki etkenler eklenecekse bu ayrı seçim işidir (bu rapor yeni etken seçmedi).
- Hiyosin/skopolamin ve ibandronat: onaylı kayıt oral belgeden geliyor; enjeksiyon ürünlerine özgü bilgiler (hiyosin 100 mg/gün tavanı ve §4.3 gebelik maddesi; ibandronat i.v.'de emilim etkileşimlerinin olmaması) tek kuralda görünmez. Firmalar/formlar arası fark K8 kapsamıdır (`rules/kub/conflicts.json`).
- Domperidon normal_max 30 ve mikofenolat 3000 yazıldı. A.md ortak karar (G) sonradan yazıldı ve aynı ilkeyi kullanıyor ("belgede açık yazılan en yüksek erişkin günlük değer; hesap gerektiren null"); A oksolamini null bıraktı ("15 ml’lik 1 ölçek, Günde 4 kere", 50 mg/5 ml: sayı × hacim × derişim, çok adımlı hesap). Domperidonda günlük toplam belgede yazılı (30 mL/gün, 1 mg/mL) ve aynı değer mg olarak da geçiyor ("günde 30 mg’dan fazla doz"); iki karar birbiriyle tutarlı. B.md bu rapor bitirilirken yoktu.
