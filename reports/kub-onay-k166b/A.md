# K166b ön-dolum onay kararları: A grubu (paket 0..16, 17 belge)

Karar ajanı: opus-karar-A (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164. Emsaller: `reports/kub-onay-k166a/A.md`, `reports/kub-onay-k162/A.md`.
Girdiler: `review-A.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-1.md` (paket 0..8, UÇ-1) ve `okuyucu-2.md` (paket 9..16, UÇ-1, 2, 4-7; UÇ-3 furosemid paket 17, B grubu, kapsam dışı).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı).
Her madde için KÜB metni (`text_path`) okundu.

## Belgeler arası ortak kararlar

- **(A) Çok endikasyonlu etkende `normal_max_mg_per_day`: K156-8, kılavuz §4'ün "birden çok endikasyonda farklıysa yazma" cümlesini açık üst sınırın olduğu durumda geçersiz kılar.** Kılavuz cümlesi K156-8'den eskidir. CLAUDE.md'ye göre yeni karar geçerlidir. Kanıt: risperidon K153'te bu cümleyle null onaylanmıştı ("Günde 16 mg'ın üzerindeki ... kullanılmamalıdır"). K156-8'den sonra onaylı tabanda 16'dır. Okuma şudur. Belgede "maksimum / aşmamalı / en fazla" ya da "X'e çıkabilir / yükseltilebilir" (K157-3) ile verilmiş bir erişkin üst sınırı varsa belgenin izin verdiği en yüksek erişkin günlük değer yazılır. Daha düşük, endikasyona özgü üst sınır nota gider. K157-3 seftriakson emsalinde Lyme'ın "en fazla 2 g" sınırı notta kaldı, 4000 yazıldı. Açık üst sınır yoksa K140-2 ve kılavuz cümlesi geçerlidir (sefaklor null). Bu okumayla melatonin 6 ve pirasetam 24000 kalır, tenoksikam 40'a düzelir (no 21). Öteki 14 değer (gliklazid 120, sitagliptin 100, solifenasin 10, kaspofungin 70, metilfenidat 72, deksametazon 80; null olanlar hesap, mg/kg ya da birim gerekçeli) bu okumaya zaten uyuyor ve değişmedi. Pediyatrik doz karşılaştırmaya girmez, çünkü `normal_max` erişkin değeridir (K156-8 "erişkin"; K162 C no 106).
- **(B) Adsız etki ya da mekanizma grubu satırları yazılır.** Partner belgenin ifadesidir (K142-16). Örnek adları ayrı partnerdir (K140-3, K142-13). Etkene eşlemek K138 sınıf tablosunun işidir, okuma kararı değildir. Silme kuralı yoktur. Emsaller: K166a A no 23 butamirat "terapötik indeksi dar olan tıbbi ürünler", K166a B "Renal fonksiyonlar üzerinde negatif etkisi olabilecek ilaçlar" ve "Fotosensitize edici ajanlar". Onaylı tabanda da aynı türden satırlar var: "QT aralığını uzattığı bilinen ilaçlar", "ülserasyon ya da kanama riskini arttırabilecek ilaçlar", "antihipertansif özellikleri olan diğer ilaçlar". Satır şu üç durumda düşer: grup yalnız §4.4 hasta grubu ya da risk listesinde geçiyorsa (K141-10, K156-2), cümlede eylem fiili yoksa ve bildirim kuramsal ya da in vitro ise (K164, K166a A (D)), ya da tanımlayıcı özelliği olmayan genel bir "diğer ilaçlar" cümlesiyse. Bu partide uygulandığı satırlar: metilfenidat "terapötik aralığı dar olan ilaçlar", "kan basıncını artırabilen başka ilaçlar"; linezolid "Miyelosupresan diğer ilaçlar", "vazokonstrüktif etkisi olan ajanlar"; sugammadeks "Nöromüsküler bloğu artıran ilaçlar", "terapötik antikoagülasyon" (no 17); tenoksikam ülserasyon/kanama grubu; solifenasin QT grubu. Hepsi kalır.
- **(C) Belirli bir klinik olaya bağlı doz cümlesi DOSE_LIMIT vermez.** Örnek: "Hipoglisemi ortaya çıkarsa ... dozunun düşürülmesi gerekebilir". Ana yönerge dikkat ya da izlemse eylem WARN olur (K156-3; K162 A no 3 flukonazol statin emsali). Genel "gerekli görülürse / gerektiği takdirde" koşulu ise K155-1 ile DOSE_LIMIT verir (K162 A no 29 rivastigmin). Gliklazid fenilbutazon (no 4) ile linezolid insülin (no 5) bu ayrımla farklı sonuç aldı.
- **(D) Etkileşim kaynağı §4.3-§4.5'tir** (K166a A ortak karar (A)). Sitagliptin kaynağı §4.4'e taşındı (no 8). Pirasetam §4.2 anti-miyoklonik cümlesi yazılmadı (no 15).

## ambroksol_39d06fec3dc51643

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[0]-[1] antitussif ilaçlar, kodein CI | → **ONAY** | — | s.2 "Mukusun dışarı atılmasını engelleyebilecek kodein gibi antitussif ilaçlarla ... birlikte kullanılmamalıdır." Koşulsuz (K131). Niteleme partneri tanımlıyor, yasağı daraltmıyor (K157-1). Sınıf ve örnek ayrı partner (K140-3). |

## atropin_72e5845b9d5a4282

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 2 | review Minor | interactions[8]-[9] Antiasitler, antidiyareikler WARN | → **ONAY** | — | s.5 "Antiasitler ve antidiyareikler, oral atropinin absorpsiyonunu azaltır." Eylemsiz PK → WARN (K140-6). "oral" ürünün kendi formunu niteler, partneri tanımlamaz (K162 A no 1 sefazolin-lidokain emsali). Kural etken başına tutulduğu için oral atropin ürünlerine de uygulanır. |
| 3 | review Minor | interactions[8], [10], [11] büyük harfli partner yazımı | → **ONAY** | — | Belgedeki yazım bu (cümle başı, K142-16). Büyük/küçük harf eşlemesi K138 katmanının işi. |

## gliklazid_df0194ea56738717

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 4 | review Minor | interactions[1] Fenilbutazon DOSE_LIMIT | → **ONAY** | — | s.4 "Gerekli görülürse, antiinflamatuvarlarla tedavi sırasında ve tedavi kesilmesi sonrasında doz ayarlaması yapılır." Bağımsız cümlede doz ayarı ana fiil, koşul genel bir "gerekirse" → DOSE_LIMIT (K155-1; ortak karar (C); K162 A no 29). Maddenin kendi fiili var, bu yüzden "Tavsiye edilmeyen" başlığı (WARN) geçmez (K155-2). K37'ye göre de ağır olan kalır. |
| 4b | review Minor | interactions[3] "antidiyabetikler" | → **DÜZELT** | "diğer antidiyabetikler" (alıntı aynı, s.4) | Belgedeki ifade "diğer antidiyabetikler (insülin, ...)". K142-16 ve K147-3'e göre ifade kanonikleştirilmez. Onaylı tabanda da "diğer" korunuyor ("antihipertansif özellikleri olan diğer ilaçlar"). |

## linezolid_a2783ce81a0d9fc6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 5 | review Minor | interactions[30]-[31] insülin, oral hipoglisemik ajan DOSE_LIMIT | → **DÜZELT** | WARN ×2; alıntı s.7 "Linezolid (geri dönüşümlü non selektif MAO inhibitörü) tedavisi ile birlikte insülin veya oral hipoglisemik ajan alan diabetes mellitusu olan hastalarda pazarlama sonrası semptomatik hipoglisemi rapor edilmiştir." | Pasajın ana yönergesi "diyabet hastaları linezolid kullanırken potansiyel hipoglisemik reaksiyon riskine karşı dikkatli olmalıdır". Doz cümlesi "Hipoglisemi ortaya çıkarsa ..." belirli bir klinik olaya bağlı (ortak karar (C), K156-3, K162 A no 3). Eşzamanlı kullanımda bildirilen advers olay → WARN (K156-5). K156-2 uygulanmaz, çünkü diyabet partnerin kendi endikasyonudur, başka bir hasta koşulu değildir. Bu yüzden essitalopram (K162 A no 18) gibi silinmez. Not güncellendi. |
| 6 | review Minor | interactions[23]-[25] serotonerjik ajanlar, opioidler, antidepresanlar WARN | → **ONAY** | — | s.7 "Bu yüzden çok gerekli olmadıkça linezolid ve serotonerjik ajanların birlikte kullanımı kontrendikedir." Kaçış yasağı daraltıyor → WARN (K157-1). "SSRI ve opioidler gibi antidepresanlar" ara sınıfları ayrı partner (K142-13), belgenin ifadesiyle. |

## melatoni-n_d874152d76218f27

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 7 | review Minor | normal_max_mg_per_day 6 | → **ONAY** | — | s.1 "günlük doz 2 katına (6 mg) yükseltilebilir". Tek erişkin endikasyonu (jet lag) için üst sınır (K157-3). 2 mg yalnız 2-18 yaş endikasyonunda geçiyor, karşılaştırmaya girmez (ortak karar (A)). |

## si-tagli-pti-n-hi-droklor-r-mo_40af5ee72712589d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 8 | review Minor | interactions[0]-[1] sülfonilüre, insülin; kaynak §4.2 s.2 | → **DÜZELT** | DOSE_LIMIT kalır; source "KÜB §4.4, s.3", alıntı "Dolayısıyla, hipoglisemi riskini azaltmak için sülfonilürenin veya insülinin daha düşük bir dozunun kullanımı düşünülebilir (bkz. Bölüm 4.2)." | Ortak karar (D): §4.2 etkileşim kaynağı değil. §4.4'teki "Diğer anti-hiperglisemik tıbbi ürünlerle kombine kullanıldığında hipoglisemi" pasajı ilaç-ilaç çifti (K140-4). Koşullu doz fiili ana yönerge → DOSE_LIMIT (K155-1). Not güncellendi. |
| 9 | okuyucu-1 UÇ-1, review | interactions[2] digoksin WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.5 "Digoksin için hiçbir doz ayarlaması gerekmez. Ancak digoksin toksisitesi açısından risk taşıyan hastalar ... takip edilmelidir." K140-6 ve K142-14'ün "yazılmaz" istisnası eylemsiz PK cümlesi içindir. "Doz ayarı gerekmez" yalnız doz eylemini dışlar. Açık izlem fiili T3'te "izlenmeli" → WARN eder. Risk grubu niteleyicisi yasağı değil eylemi daraltır (K156-4 → WARN). K156-2 yalnız §4.4 hasta grubu maddeleri içindir. Not güncellendi. |

## solifenasin_0d459ad5142cbcb6 · kaspofungi-n-asetat_4456120024b6fc53 · sefaklor_5f094e10850ad19f · simetikon_34a0dc6878d2b35d

Review bulgu yok, okuyucu UÇ'u yok. Karar maddesi yok. `normal_max` değerleri ortak karar (A) ile denetlendi: solifenasin 10 ("10 mg'a arttırılabilir"), kaspofungin 70 ("70 mg'a çıkarılabilir"), sefaklor null (açık üst sınır yok; gonore "günde 3 g" ile pnömoni 3×500 hesabı endikasyona göre farklı), simetikon null.

## meti-lfeni-dat-hi-droklor-r_329d50486808f2e4

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 10 | okuyucu-2 UÇ-4, review Important | interactions[14] halojenli anestezikler WARN | → **DÜZELT** | CONTRAINDICATED (alıntı aynı, s.16) | s.16 "Ameliyat sırasında halojenli anesteziklerle birlikte kullanımı ile ani kan basıncı ve kalp hızı yükselmesi riski vardır. Ameliyat planlanıyorsa, ameliyat günü metilfenidat kullanılmamalıdır." Hüküm koşulsuz "kullanılmamalıdır" (K131). K157-1 sınırı: zaman penceresi WARN'a ancak yasağı daraltırsa ya da kaçış verirse yol açar. Burada "ameliyat günü" partnerin bütün maruziyetini (ameliyat sırası) kapsıyor ve aşıyor, yani yasağı uzatıyor. Durum "kesildikten sonraki 7 gün" emsaline denk → CONTRAINDICATED. "Ameliyat planlanıyorsa" partnerin verildiği durumun kendisidir, eşzamanlı kullanımın bir alt kümesini seçmez. Not güncellendi. |
| 11 | review Minor | interactions[1] terapötik aralığı dar olan ilaçlar WARN | → **ONAY** | — | s.15 "... (özellikle terapötik aralığı dar olan ilaçlar) birlikte kullanırken dikkatli olunması önerilmektedir." Ortak karar (B). |

## pirasetam_fd7a460cfa032978

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 12 | review Minor | bands [null,30) WARN; SDBH "Kontrendike" satırı | → **ONAY** | — | s.3 tablo "Ağır <30 Genel günlük dozun 1/6'sı", "Son-dönem böbrek hastalığı - Kontrendike". Sayısal bant esastır. SDBH [null,30) içinde ayrı bir koşuldur ve notta durur (kılavuz §5 kapsam dışı maddesi, K143). |
| 13 | review Minor | normal_max_mg_per_day 24000 | → **ONAY** | — | s.2 "24 g'lık maksimum doz elde edilinceye dek". Açık maksimum ve en yüksek erişkin değer (K156-8, ortak karar (A)). Psiko-organik sendrom ve vertigo için 2,4-4,8 g notta. |
| 14 | okuyucu-2 UÇ-1, review | interactions[1] asenokumarol WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.5 "... asenokumarol dozunu değiştirmediği gösterilmiştir. Ancak ... eklenen pirasetam, trombosit aggregasyonunu; ... fibrinojen ve von Willebrand faktörlerinin ... düzeylerini ve tam kan ve plazma viskozitesini anlamlı ölçüde düşürmüştür." PK ve INR dozu değişmeden hemostaz üzerinde PD etkisi bildiriliyor → WARN (K156-5; T3 "etkisi artabilir"). K162 A no 22 sildenafil emsalinde de PK değişmemişti, kanama PD sayılmıştı. "Dozu değiştirmediği" ifadesi yalnız doz eylemini dışlar. §4.4'teki antikoagülan maddesi hasta grubu listesinde (K156-2) ve çift sayılmadı. Not güncellendi. |
| 15 | review Minor | §4.2 "diğer anti-miyoklonik ilaçlar ... dozu ... azaltılmalıdır" yazılmadı | → **ONAY** | — | Ortak karar (D). Sitagliptin no 8 ile hizalandı. |

## sugammadeks_469885d7ed156e6a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 16 | okuyucu-2 UÇ-5, review | bands [30,80) NO_ISSUE yazılmadı | → **ONAY** (UÇ kuralla kapandı) | — | s.3 "... (kreatinin klerensi ≥ 30 ile < 80 mL/dk arasında) böbrek yetmezliği olmayan yetişkinler ile aynı doz tavsiyeleri izlenebilir." K155-3 NO_ISSUE'yu yalnız açık "doz ayarı gerekmez" ifadesine verir. "Aynı doz tavsiyeleri" ifadesi K155-3'ün bant yazılmayan "olağan doz / Bkz. genel doz" kalıbıdır. Not güncellendi. |
| 17 | okuyucu-2 UÇ-6, review Important | interactions[6] "terapötik antikoagülasyon" WARN | → **ONAY** (UÇ kuralla kapandı) | — | s.6 "Önceden beri mevcut olan veya komorbid bir durum için terapötik antikoagülasyon alan hastalarda sugammadeks kullanımı düşünülürken dikkatli olunmalıdır." Eylemli tek cümle bu, doz (terapötik ↔ profilaktik) ile nitelenmiş → WARN (K156-4). "Önceden beri mevcut ... durum" antikoagülanın kendi endikasyonudur, başka bir hasta koşulu değildir. Hasta listesi ancak sonraki "Aşağıdaki hastalarda" ile başlar, bu yüzden K156-2 uygulanmaz. Partner ortak karar (B) gereği belgenin ifadesidir. s.5 ve s.11'deki in vitro cümle fiilsizdir ve adlara "ör./gibi" bağıyla bağlanmaz (K164, K140-3). Bu yüzden 5 ad ayrı partner yazılmadı. Adlar eşleme için notta. Not güncellendi. |
| 18 | okuyucu-2 UÇ-7, review | interactions roküronyum, veküronyum (yazılmadı) | → **DÜZELT** (UÇ kuralla kapandı) | `interactions[7]` roküronyum WARN, `interactions[8]` veküronyum WARN; KÜB §4.4 s.7, alıntı "Acil geri döndürmeden sonra (16 mg/kg sugammadeks) roküronyum veya veküronyumun yeniden uygulanması: Bunun gerekli olabileceği çok ender durumlarda 24 saatlik bekleme süresi tavsiye edilir." | Bu bir §4.4 ilaç-ilaç çiftidir (K140-4): sugammadeks plazmada kalıp yeniden verilen bloker ilacı bağlar. Eylem bir zaman aralığı önerisi → WARN (K156-4; K162 A no 13 deferasiroks galyum-67 ve simetikon levotiroksin "4 saat" emsali). Endikasyon eşi olmak için kural istisnası yok. Sitagliptin + sülfonilüre (§4.1 kombinasyon endikasyonu) da satır aldı. s.6'daki "roküronyum dozu 1,2 mg/kg olmalıdır" cümlesi kısa bekleme seçimine bağlı, koşullu ve mg/kg. K156-3'e göre DOSE_LIMIT vermez. Not eklendi. |
| 19 | review Minor | süksinilkolin, benzilizokinolinyum, panküronyum yazılmadı | → **ONAY** | — | s.8 "... ajanların neden olduğu bloğun geriye döndürülmesi için sugammadeks kullanılmamalıdır" ve panküronyum "tavsiye edilmemektedir". Bunlar eşzamanlı kullanım hükmü değil, hangi bloğun geri döndürüleceğini söyleyen endikasyon kapsamıdır; gerekçe etkililiktir (P18 kural 11). Çift oluşmaz (K140-4). CI yazılsaydı süksinilkolinle entübasyon sonrası olağan roküronyum + sugammadeks akışı kontrendike görünürdü. Not güncellendi. |

## tenoksikam_345a0d45ace566c4

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 21 | okuyucu-2 UÇ-2, review | normal_max_mg_per_day 20 | → **DÜZELT** (UÇ kuralla kapandı) | 40; alıntı s.1 "Postoperatif ağrı için önerilen doz, 5 gün süreyle günde 40 mg’dır ve akut gut ataklarında önerilen doz günde tek doz 2 gün 40 mg ve izleyen 5 gün süreyle günde 20 mg’dır." | Ortak karar (A). "Kronik bozukluklarda günde 20 mg’lık dozun üzerine çıkılmamalıdır" endikasyona özgü bir üst sınırdır. Belge başka erişkin endikasyonlarda 40 mg öneriyor. K157-3 seftriakson emsali tam bu yapıdadır: endikasyona özgü "en fazla 2 g" notta kaldı, belgenin izin verdiği en yüksek erişkin değer (4000) yazıldı. K156-8 de koşulu nota gönderir. 20 yazılsaydı belgenin kendi önerdiği postoperatif ve gut dozu üst sınırı aşmış görünürdü. Bedeli: kronik hastalıkta 40 mg yakalanmaz (Lyme 4 g ile aynı bedel). Okuyucu ve review 20'yi seçmişti; bu madde onlardan ayrılan tek DÜZELT'tir. Not güncellendi. |
| 22 | review Minor | interactions[17] potasyum tutucu diüretikler CI | → **ONAY** | — | s.10 "Genel olarak tüm NSAİ ilaçlarda olduğu gibi, TİLCOTİL potasyum tutucu diüretiklerle eş zamanlı uygulanmamalıdır." Koşulsuz (K131). "Genel olarak ... olduğu gibi" bir sınıf karşılaştırmasıdır. K156-4'teki "genellikle" kaçışı değildir (K157-1). |
| 23 | review Minor | interactions[24] probenesid WARN | → **ONAY** | — | s.11 "... plazma konsantrasyonunu artırabilir. Ancak bu gözlemin klinik önemi saptanmamıştır." Gözlenmiş PK değişikliği. "Saptanmamıştır", K142-14'teki "klinik önem taşımaz" değildir → WARN (K140-6; K166a A (D) azitromisin zidovudin, linezolid rifampin emsali). |

## benzidamin_f4c325785a9a5881

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 24 | review Minor | normal_max_mg_per_day null | → **ONAY** | — | s.1 "günlük maksimum doz, 4 drajedir". Mg değeri 4 × 50 çarpımını gerektirir: "Hesaplama yapma" (§2), K140-2. K162 A no 28 rivastigmin (2×6) null emsali. |

## deksametazon_c9c374b3543f478c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 25 | review Minor | interactions[0] Canlı aşı CI | → **ONAY** | — | s.4 §4.3 "Canlı aşı uygulaması kontrendikedir." koşulsuz. §4.4'teki doz koşullu cümle aynı partnerin hafif satırıdır, ağır olan kalır (K141-12, K37). |
| 26 | review Minor | interactions[5] "karbamzepin" | → **ONAY** | — | Metinde tek yazım s.7 "karbamzepin", "karbamazepin" hiç geçmiyor (arandı). K158: doğru yazım belgede yoksa hatalı ad kalır. |

## folinat_0db3cdf6e1b61bec

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 27 | review Minor | interactions[12] kloramfenikol WARN | → **ONAY** (review'un "yazma" önerisi reddedildi) | — | s.7 §4.5 "Folat eksikliği olan hastalarda kloramfenikol ve folik asidin aynı anda uygulanması, folik aside hematopoietik yanıtın antagonizmasına neden olabilir." Cümle ürünün kendi §4.5'inde. Eylemsiz PD etki bildirimi → WARN (T3 "etkisi azalabilir"). Hasta koşulu K156-4'e göre WARN'ı korur. K156-2 yalnız §4.4 içindir. Öznenin "folik asit" diye yazılmasını dışlayan bir kural yok. |
| 28 | review Minor | pregnancy WARN | → **ONAY** | — | s.8 "5-florourasil kullanımı genellikle hamilelik sırasında kontrendikedir ... kalsiyum folinatın 5-florourasil ile birlikte kullanımı için de geçerlidir". "Genellikle" ve birlikte kullanım koşulu → WARN (K156-4, K157-1). |

## UÇ listesi (yazara)

Yok. Okuyucuların 7 UÇ'unun (okuyucu-1 UÇ-1; okuyucu-2 UÇ-1, 2, 4, 5, 6, 7) hepsi K155-K158, K164 ve emsallerle kapandı: no 9, 14, 21, 10, 16, 17, 18. Koordinatöre not: no 21 (tenoksikam 40) ve no 10 (metilfenidat CI) okuyucunun güvenli seçiminden ayrılır. No 21'de K156-8'in harfi (20) ile K157-3 emsali (40) arasında seçim yapıldı. Yazar K157-3'ü bu yapıya genellemek istemezse tek aday UÇ budur (seçenekler: a 20, b 40, c null).

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| ambroksol | 1 | 0 | 0 |
| atropin | 2 | 0 | 0 |
| gliklazid | 1 | 1 | 0 |
| linezolid | 1 | 1 | 0 |
| melatonin | 1 | 0 | 0 |
| sefaklor | 0 | 0 | 0 |
| sitagliptin | 1 | 1 | 0 |
| solifenasin | 0 | 0 | 0 |
| kaspofungin | 0 | 0 | 0 |
| metilfenidat | 1 | 1 | 0 |
| pirasetam | 4 | 0 | 0 |
| simetikon | 0 | 0 | 0 |
| sugammadeks | 3 | 1 | 0 |
| tenoksikam | 2 | 1 | 0 |
| benzidamin | 1 | 0 | 0 |
| deksametazon | 2 | 0 | 0 |
| folinat | 2 | 0 | 0 |
| **toplam (28 madde)** | **22** | **6** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166b/`):
- Hem `.json` hem not: linezolid, sitagliptin, metilfenidat, sugammadeks, tenoksikam.
- Yalnız `.json`: gliklazid.
- Yalnız not (UÇ kapanış metni): pirasetam.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166b/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).
