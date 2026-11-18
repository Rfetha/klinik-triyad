# K166b ön-dolum onay kararları: B grubu (paket 17..33, 17 belge)

Karar ajanı: opus-karar-B (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164; emsal biçim `reports/kub-onay-k162/B.md`.
Girdiler: `review-B.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-2.md` (UÇ 3 furosemid), `okuyucu-3.md` (paket 18..25, UÇ 1-8), `okuyucu-4.md` (paket 26..33, UÇ 1-10).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı) · **DÜŞÜR** (mükerrer etken, taslak silindi).
Her madde için KÜB metni (`text_path`) okundu. `reports/kub-onay-k166b/A.md` bu raporu yazdığım sırada yoktu. `normal_max` için A ajanının not dosyalarına yazdığı tenoksikam kararı (K166b A) esas alındı (ortak karar 2).

## Ortak kararlar

1. **Etki, mekanizma ya da endikasyonla tanımlı sınıf satırları kalır** (review'un "adsız grup, yazılmamalı" Minor'larının hepsi). Örnekler: lamotrijin "glukuronidasyonu indükleyen veya inhibe eden ilaçlar", losartan "potasyum düzeylerini yükseltebilen ilaçlar", ofloksasin "renal tübüler sekresyonu etkileyebilecek ajanlar", daptomisin, eltrombopag, nimesulid, okskarbazepin, omeprazol, rabeprazol ve rasajilin satırları. Gerekçe: kılavuz §4 `partner` "KÜB sınıf yazarsa ... sınıf adı aynen yazılır; sınıfı etkene SEN açmazsın (sınıf → etken tablosu elle kurulur, K35)". K140-3 sınıf satırını ve örnekleri birlikte ister. K164 tadalafil "antimikrobiyal ajanlar (örn. rifampisin)" sınıf satırını WARN olarak onayladı. K142-16 adın belgedeki gibi yazılmasını ister, satırın silinmesini istemez. Onaylı tabanda aynı türden çok satır var ("serum potasyum seviyesini artıran diğer ilaçlar", "ülser veya kanama riskini arttırabilecek ilaçlar", "sitokrom P450’yi inhibe eden ilaçlar"). Eşleşme sorunu K161-4 kartında (partner eşleme iyileştirmesi) çözülür, satır silinerek çözülmez. Aynı etkeni içeren başka preparat satırı da kalır (lamotrijin; onaylı duloksetin "Duloksetin içeren ilaçlar", kolekalsiferol "D vitamini içeren başka ilaçlar" emsali). Belgede bu biçimde geçmeyen ad ise kurulmaz (nimesulid "CYP2C9 substratları", K142-16).
2. **`normal_max_mg_per_day` (K156-8 ile kılavuz §4):** "maksimum / aşmamalı" ile verilen en yüksek erişkin değer yazılır, koşulu nota düşülür. İstisna: bu değer aynı belgenin başka bir erişkin rejiminde açıkça önerilen günlük dozun altında kalıyorsa (yani endikasyona, eşlik eden ilaca ya da hasta grubuna özgü bir tavansa), belgedeki en yüksek erişkin günlük doz yazılır. Bu doz hesapsız okunabilmelidir (K140-2). Okunamıyorsa değer null kalır. Bu, K166b A'nın tenoksikam kararıyla aynıdır: 40 yazıldı, "kronik bozukluklarda 20 mg" nota düştü. Uygulama: lamotrijin 700 (valproat rejimindeki "maksimum 200" nota). Ofloksasin null kaldı: tek "aşmamalı" değeri olan 400 şiddetli karaciğer bozukluğuna özgü, normal rejim ise "günde 2 x 400 mg" ve hesap ister. Paroksetin 60, eltrombopag 100, rabeprazol 120, levosetirizin 20 ve losartan 100 olduğu gibi kaldı. **Koordinatöre:** `C.md` ortak karar 4 "K156-8 harfiyen" diyor. C partisinde bu istisnaya düşen belge varsa A ve C arasında hizalama gerekir.
3. **Adsız grup ile hasta koşulu farkı (K156-2):** K156-2 yalnız cümle dil bilgisi açısından bir hasta koşuluna bağlıysa uygulanır. Bu bağ "bu hastalar" gibi bir gönderme, "daha da" ya da açık bir koşul olabilir. Örnekler: lamotrijin "sodyum kanalı blokerleri ... daha da artırabilir" ve losartan "kalp yetmezliği olan ve CrCl 30-50 olan hastalar". Bir hasta koşulu başlığı altında duran ama kendi başına kurulmuş birlikte kullanım cümlesi kalır (losartan beta-blokör "Losartan ile bir beta-blokörün kombinasyonu dikkatli kullanılmalıdır"). K156-2 §4.4 içindir. Aynı biçimdeki §4.5 cümlesi, açık eylem fiili varsa (paroksetin kanama cümlesi "dikkatli olunması önerilmektedir") olağan etkileşim satırıdır.
4. **Bölüm kapsamı:** İlaç-ilaç çifti yalnız §4.3, §4.4 ve §4.5'ten alınır (kılavuz §4, K140-4). §4.2'deki doz fiili ve §4.7'deki uyarı çift kaynağı değildir. K162 B karboplatin emsali de böyledir. Buna göre eltrombopag'da ITP ürünleri WARN kalır (UÇ-10) ve rasajilin'de §4.7'deki alkol ile MSS depresanları satırları yazılmaz (UÇ-3). K156-1 alkolün partner olabileceğini söyler, bölüm kapsamını genişletmez. Furosemid ve ofloksasin taslakları da §4.7 alkolünü aynı gerekçeyle yazmamıştı.
5. **Eylemsiz ve PK'sız "teorik" etkileşim yazılmaz** (okskarbazepin MAOİ'ler). K140-6 PK değişikliği, K156-5 advers olay artışı ister. Eylem fiili olmayan in vitro bulgu bile yazılmıyorsa (D19, K164) bundan daha zayıf olan teorik ifade de yazılmaz.
6. **"Doz ayarı gerekmez" ile açık izlem fiili aynı pasajdaysa satır WARN olur** (eltrombopag boseprevir). K142-14 eylemsiz PK bildirimini dışlar, ayrı bir eylem cümlesini silmez (K162 C sefotaksim emsali).

## furosemid_efa9c3f5fe4a4034

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-2 UÇ 3 | hypersensitivity "Sulfonamidler" | yazılmadı → **ONAY** | — | §4.3 s.4 maddesinin konusu "Furosemide ... aşırı duyarlılığı olan hastalarda". Ardından gelen "Sulfonamidlere ... alerjik olan hastalar furosemide çapraz duyarlılık gösterebilir" ayrı ve fiili "gösterebilir" olan bir bilgi cümlesi; K131 tablosuna oturmaz. Onaylı emsallerin hepsinde (etodolak, ibuprofen, naproksen) çapraz duyarlılık cümlesi kendi kontrendikasyon fiilini taşıyor ("kullanılmamalıdır", "kontrendikedir"). Not güncellendi. |

İkinci tarama: Sorbitol (§4.4 s.6, "dehidratasyonda artışa neden olabilir") WARN doğru (K156-5); bulgu yok.

## ketotifen_d088e597356bec45

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ 1, review | antiastmatik ilaçlar / sistemik kortikosteroid | yazılmadı → **ONAY** | — | §4.4 s.2 "birdenbire bırakılmamalıdır" eşlik eden ilacı bırakmamayı söylüyor, birlikte kullanımı kısıtlamıyor. "özellikle sistemik kortikosteroid kullanan hastalarda" ise hasta grubu maddesi (K156-2). Not güncellendi. |

## lamotrijin_6c19142113fb9f48

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[9] topiramat | WARN → **ONAY** (review reddedildi) | — | s.16'daki "klinik etkisinin olması genellikle beklenmez" cümlesi, Tablo 6'da *lamotrijin konsantrasyonu üzerinde* az etkili ilaçlar içindir. Olanzapin, parasetamol ve aripiprazol bu yöndedir; yazılmamaları doğru (K142-14). Topiramat için bildirim ters yönde: "Lamotrijinin uygulanması topiramat konsantrasyonlarında %15 artış ile sonuçlanmıştır" (s.18). Bu yön o istisnaya girmez; eylemsiz PK bildirimi olduğu için WARN (K140-6). Tutarsızlık yok. |
| 2 | review Minor | interactions[0] glukuronidasyon grubu | WARN → **ONAY** | — | Ortak karar 1. |
| 3 | review Minor | interactions[22] "lamotrijin içeren bir başka preparat" | WARN → **ONAY** | — | Ortak karar 1 (onaylı duloksetin ve kolekalsiferol emsali). §4.4 s.15 "doktora danışmadan verilmemelidir" koşullu → WARN (K156-4). Sildirme nedeniyle indeksi [21] oldu. |
| 4 | review Minor | interactions[21] sodyum kanalı blokerleri | WARN → **DÜZELT** | satır silindi; [22] → [21]; not `interactions` | §4.4 s.15 "Başka sodyum kanalı blokerlerinin eş zamanlı kullanımı proaritmi riskini daha da artırabilir". "daha da", hemen önceki "klinik açıdan önemli yapısal veya fonksiyonel kalp hastalığı bulunan hastalar" için tanımlanan riske bağlanıyor. Hasta koşuluna bağlı madde olduğu için çift sayılmaz (K156-2, ortak karar 3). |
| 5 | review Minor | bands | [] → **ONAY** | — | §4.2 s.10 "Son aşamada böbrek yetmezliği olan hastalar için, PİNRAL başlangıç dozları, hastaların eş zamanlı kullandığı ilaçlara dayandırılmalıdır". Bu cümle K131 eylemi taşımıyor (kısıt yok). "azaltılmış idame dozları, belirgin böbrek fonksiyon bozukluğu olan hastalar için etkili olabilir" ise "belirgin" derecesiyle yazılmış; bu derece K143 tablosunda yok. Kalan "dikkatli olunmalıdır" cümleleri derecesiz (§5 kapsam dışı). |
| 6 | okuyucu-3 UÇ 2 | normal_max_mg_per_day | null → **DÜZELT** | 700; FS §4.2 s.2 "Bazı hastalar beklenen cevaba ulaşmak için 700 mg/gün PİNRAL’e ihtiyaç duyarlar." | Ortak karar 2. "maksimum günlük doz 200 mg'a kadar" (s.7) yalnız bipolar + valproat rejimi için geçerli; aynı belge 400 ve 700 mg/gün öneriyor. 200 yazılsaydı önerilen rejimler aşım sayılırdı. Belgedeki en yüksek erişkin günlük doz tek değerdir ve hesapsız okunur (K140-2); koşul nota düşüldü. |
| 7 | okuyucu-3 UÇ 3 | valproat, indükleyici AEİ'ler, rifampisin, lopinavir/ritonavir, atazanavir/ritonavir | DOSE_LIMIT → **ONAY** | — | s.16 "Bu ilaçlar için özel dozlama kılavuzu Bölüm 4.2'de verilmiştir"; her satırda "uygun tedavi rejimi kullanılmalıdır (bkz. Bölüm 4.2)". Ana yönerge doz rejimi; atıf yapılan §4.2 rejimleri doz değişikliğidir (K155-1). Doz bilgisi §4.2'den gelse de çiftin kaynağı §4.5 cümlesidir (ortak karar 4 ile çelişmez). |
| 8 | okuyucu-3 UÇ 4 | Tablo 6 "az etkisi olan" sütunu | yazılmadı → **ONAY** | — | "genellikle beklenmez" (K142-14). "özellikle epilepsisi ... dalgalanmalara duyarlı olan hastalarda dikkatli olunmalıdır" hasta koşuluna bağlı (K156-2). |

## levosetirizin-dihidroklor-r_4f96dad19084c6e9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[1] SSS depresanları alıntısı | s.3 parçası → **ONAY** | — | Cümle s.3'ten s.4'e taşıyor. Partner adı s.3'te, eylem s.4'te. Kılavuz §3 alıntıyı tek sayfayla sınırlar; adı taşıyan parça seçilmiş ve notta açıklanmış. Eylem WARN zaten "etkileşim" kalıbından okunuyor. |

## losartan_295227c641f1f474

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ 5, review Minor (bands, source) | measure, bands | CrCl, [30,51) WARN → **DÜZELT** | measure null, bands []; FS `bands[0]` ve `measure` silindi; not `bands` | §4.4 s.3 "plazma potasyum konsantrasyonları ve kreatinin klirens değerleri yakından izlenmelidir; özellikle kalp yetmezliği olan ve kreatinin klirensi 30-50 mL/dak olan hastalar yakından takip edilmelidir." Eşik, kalp yetmezliği ile birleşik bir hasta grubuna bağlı ve cümle hiperkalemi izlemi öneriyor (K156-2, P18 kural 10). K164 rivastigmin emsali bir §4.2 doz tablosu bandıdır; buraya uymaz. Bant kalmadığı için `source` "KÜB §4.5, s.6" doğru (en çok alan çıkarılan bölüm). |
| 2 | review Minor | interactions[5], [17] | WARN → **ONAY** | — | Ortak karar 1. |

İkinci tarama: beta-blokör WARN kalır (ortak karar 3; "Kalp yetmezliği" başlığı altında ama kendi başına kurulmuş bir cümle).

## ofloksasin_ffe89598fa877d09

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | bands[1] [20,51) | WARN → **DÜZELT** | DOSE_LIMIT 200 | §4.2 s.4 "doz aşağıdaki gibi azaltılmalıdır" + "50-20ml/dakika 100-200 mg 24 saat". 24 saat aralıklı birim doz günlük mg'dir; aralıkta üst uç alınır (K140-2). Onaylı siprofloksasin emsali: "24 saatte bir 250-500 mg" → DOSE_LIMIT 500. "yine de yukarıda verilen dozu artırmak gerekebilir" bireysel vaka kaçışıdır, ana yönerge azaltımdır (K156-3). |
| 2 | review Minor | bands[0] [null,20) | WARN → **ONAY** | — | Aynı satırda "100 mg 24 saat" ve "200 mg 48 saat" olmak üzere iki rejim var. 48 saatlik rejim, günlük sınır 100 olsaydı dozlama günü aşım sayılırdı. Karışık aralıklı satır WARN olur (onaylı levofloksasin bands[0] emsali). Not güncellendi. |
| 3 | review Minor | interactions alüminyum, magnezyum | yazılmadı → **DÜZELT** | +[29] alüminyum WARN, +[30] magnezyum WARN; alıntı [7] ile aynı (§4.5 s.11) | "metal iyonları (alüminyum, demir, magnezyum veya çinko) içeren diğer müstahzarlar". Parantezdeki her ad ayrı partner olur (K140-3); demir ve çinko yazılmıştı. "alüminyum veya magnezyum içeren antasitler" etken adı değildir. |
| 4 | review Minor | interactions[3] nöbet eşiği grubu, [28] renal tübüler sekresyon grubu | WARN → **ONAY** | — | Ortak karar 1. [3]'ün adı no 5'te değişti. |
| 5 | ikinci tarama | interactions[0]-[3] fenbufen, NSAİİ, teofilin, nöbet eşiği grubu | §4.4 s.7 → **DÜZELT** | kaynak "KÜB §4.5, s.11"; [1] `steroid olmayan antiinflamatuvar ilaçlar`, [3] `serebral nöbet eşiğini düşüren diğer ajanlar`; FS §4.5 s.11 | §4.4 s.7 "yalnızca mevcut MSS lezyonları olan hastalarda ... çok dikkatli" cümlesi hasta koşuluna bağlı, çift kaynağı olamaz (K156-2). Çiftin kaynağı §4.5 s.11: başlık "Teofilin, fenbufen veya benzeri steroidal olmayan antiinflamatuvar ilaçlar" ve "kinolonlar teofilin, steroid olmayan antiinflamatuvar ilaçlar veya serebral nöbet eşiğini düşüren diğer ajanlarla eş zamanlı verildiğinde serebral nöbet eşiğinde belirgin bir düşüş meydana gelebilir" (eylemsiz PD → WARN). Adlar taşınan eylemin cümlesindeki yazımla verildi (K157-2). Fenbufen başlıktaki sınıf örneği (K140-3). Eylem değişmedi. |
| 6 | okuyucu-3 UÇ 6 | normal_max_mg_per_day | null → **ONAY** | — | Ortak karar 2. Tek "aşmamalı" değeri olan 400, şiddetli karaciğer bozukluğuna özgü bir tavan; normal rejim "günde 2 x 400 mg" ve hesap ister (K140-2). Profilaksideki 600 yazılsaydı 800 mg/gün rejimi aşım sayılırdı. |

## paroksetin_83f639ca33e6985d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ 8 (indükleyiciler), review Minor (karbamazepin, fenitoin) | interactions[23] indükleyici sınıfı, [24] karbamazepin, [25] rifampisin, [26] fenobarbital, [27] fenitoin | WARN → **UÇ** | — (WARN kaldı) | Aşağıda, UÇ listesi 1. |
| 2 | okuyucu-3 UÇ 8 (inhibitör) | interactions[22] enzim inhibitörü | DOSE_LIMIT → **ONAY** | — | s.8 "doz aralığının alt sınırındaki dozlarda verilmesine dikkat edilmelidir". Yönergenin içeriğinin tamamı doz kısıtı; "dikkat edilmelidir" yardımcı fiildir ve ayrıca bir koşul ya da yan cümle yok (K155-1; K156-3'ün dışladığı durum değil). Sınıf satırı ortak karar 1'e göre kalır. |
| 3 | okuyucu-3 UÇ 7 | interactions[9] insülin, [10] oral hipoglisemik ilaç | DOSE_LIMIT → **ONAY** | — | §4.4 s.5 "İnsülin ve/veya oral hipoglisemik ilacın dozunun ayarlanması gerekebilir" (K155-1). Diyabet partner ilaçların kendi endikasyonudur, "başka bir hasta koşulu" sayılmaz (K156-2). §4.5 s.9 "oral hipoglisemik ajanların ve/veya insülinin dozajında ayarlama gerekli olabilir" de aynı yönde. Not güncellendi. |
| 4 | review Minor | interactions[10] ad "oral hipoglisemik ilaç" | → **ONAY** | — | Ad, belgedeki "oral hipoglisemik ilacın" ifadesinin hal eki atılmış yalın biçimidir. Tabandaki bütün partner adları böyle yazılıyor ("lityum tuzlarının" → "lityum tuzları"). Bu kanonikleştirme değildir (K142-16). |
| 5 | review Minor | interactions[48]-[51] kanama listesi | WARN → **ONAY** | — | §4.5 s.9 cümlesi açık eylem fiili ("dikkatli olunması önerilmektedir") ve ilaç adları taşıyor. K156-2 §4.4'ü kapsar (ortak karar 3). [48] sınıf satırı ortak karar 1'e göre kalır. Fenotiazin eş adı [36]'da, TSA [32]'de (K156-6). |
| 6 | review Minor | conflicts (linezolid) | [] → **DÜZELT** | conflicts'a tek cümle eklendi | §4.5 s.7 MAOİ kontrendikasyonu linezolidi açıkça kapsıyor (alıntı interactions[1]'de). §4.3 s.3 "Bazı özel koşullarda linezolid ... kombine olarak verilebilir" (alıntı interactions[3]'te). Kaçış veren hüküm esas alınır: WARN (K156-4, K157-1). Belge içi çelişki kılavuz §4 gereği `conflicts`'a yazıldı; iki alıntı da `field_sources`'ta var. |

## setirizin_03f996303c59706f

Review ve okuyucu bulgusu yok. §4.2-4.6 tarandı, bulgu yok.

## alendronat_3aa4296f83d02553

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important, koordinatör özel (1) | belge | taslak → **DÜŞÜR** | `alendronat_3aa4296f83d02553.json` ve `.notes.json` silindi | Gerçek mükerrer. `rules/kub/scope.json`'da ALENDRONAT (rank 162, 18 ürün) ile ALENDRONIK ASIT (rank 629, 3 ürün) aynı ATC'yi (M05BA04) taşıyor; alendronat sodyum alendronik asittir. `rules/kub/onayli/alendronik_asit.json` aynı içerikle zaten kodlu: [null,36) WARN + [36,null) NO_ISSUE, gebelik CI, kalsiyum, antasit ve NSAİİ WARN. Tek fark ölçü (GFR ↔ CrCl); bu yalnız firmalar arası çelişkiyi (K8) etkiler. Koordinatör yerine yeni etken ekleyecek. ALENDRONAT kökünün 18 ürünü kapsama alınacaksa kimlik birleştirmesi ayrı iştir. `_packets.json`'daki 25. indeks değişmedi. |

## daptomisin_ea2cc8ab0e156ade

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[0], [1], [5] | WARN → **ONAY** | — | Ortak karar 1. [0]'ın kendi cümlesi koşullu yasak ("yarar riskten daha ağır basmadıkça uygulanmamalıdır" → WARN, K156-4). |

## eltrombopag-olamin_3eb647af55c82c44

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[22], [25] | WARN → **ONAY** | — | Ortak karar 1. |
| 2 | okuyucu-4 UÇ 7 | lab[0] ALT [3,null) ÜSN | WARN → **ONAY** | — | §4.4 s.7 "≥3 katına çıkarsa ... ve aşağıdaki özellikler söz konusu ise eltrombopag kesilmelidir". Kesme hükmü dört ek özellikten birine bağlı. Koşul eşik yasağını daraltıyor (K156-4, K157-1); onaylı rosuvastatin CK emsali de WARN. |
| 3 | okuyucu-4 UÇ 8 | lab ALB ≤35 g/L | yazılmadı → **ONAY** | — | Eşik yalnız interferonla tedavi edilen HCV alt grubuna özgü ve tedaviye başlama koşulu ("ancak ... değerlendirildikten sonra uygulanmalıdır"). Lab ya da bant olmaz (K142-15). |
| 4 | okuyucu-4 UÇ 9 | interactions[10] boseprevir | WARN → **ONAY** | — | Ortak karar 6. s.12 "Cmin’deki azalmanın klinik önemi belirlenmemiştir, HCV’nin baskılanması için artan klinik ve laboratuvar izlemesi önerilmektedir": açık izlem fiili. "doz ayarlaması gerekli değildir" yalnız doz eylemini dışlar. |
| 5 | okuyucu-4 UÇ 10 | interactions[25] ITP ürünleri | WARN → **ONAY** | — | Ortak karar 4. Doz fiili yalnız §4.2 s.3'te; §4.5 s.13 "izlenmelidir" → WARN. |

İkinci tarama: `normal_max` 100 (HCV "100 mg ... aşılmamalıdır" en yüksek erişkin maksimum; ITP 75 nota, ortak karar 2); bulgu yok.

## nimesulid_9c4a145c192e00f7

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[0] hepatotoksik ilaçlar | CONTRAINDICATED → **ONAY** | — | Ortak karar 1. §4.3'te koşulsuz kontrendikasyon maddesi (K131). |
| 2 | review Minor | interactions[2] benzer antikoagülan ajanlar | WARN → **ONAY** | — | Ortak karar 1; §4.5 s.6 "bu kombinasyon tavsiye edilmemektedir". |
| 3 | review Minor, okuyucu-4 UÇ 1 | interactions[4] diğer analjezikler | WARN → **ONAY** | — | Ortak karar 1. §4.4 s.5 ana fiil "uyarılmalıdır" olduğu için WARN (K156-3); "kullanmamaları" uyarının içeriğidir. |
| 4 | okuyucu-4 UÇ 2 | CYP2C9 substratları | yazılmadı → **ONAY** | — | Belgede ad yok ("Bu enzimin substratları olan ilaçların"); ad kurulmaz (K142-16). |

## okskarbazepin_03d143586e2fddf8

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu-4 UÇ 6 | interactions[19] viloksazin | WARN → **DÜZELT** | satır silindi; not `interactions` | §4.5 s.9: aynı pasajda önce "Simetidin, eritromisin, viloksazin, varfarin ve dekstropropoksifenin MHD farmakokinetiği üzerinde etkileri yoktur", ardından küçük (%10) bir değişiklik bildiriliyor. Pasaj etkileşimin olmadığını söylüyor (K142-14, K156-5). |
| 2 | okuyucu-4 UÇ 5 | interactions[18] MAOİ'ler | WARN → **DÜZELT** | satır silindi; [20] lityum → [18]; not `interactions` | Ortak karar 5. "teorik olarak mümkündür" (s.9): PK, advers olay ve eylem yok. |
| 3 | review Minor | interactions[2], [3], [14], [17] | WARN/DOSE_LIMIT → **ONAY** | — | Ortak karar 1. |
| 4 | review Minor | [0] hormonal kontraseptifler / [8] oral kontraseptifler | iki partner → **ONAY** | — | Oral kontraseptifler, hormonal kontraseptiflerin alt sınıfıdır; eş adı değildir. Sınıf ile üyesi ayrı partner olur (K141-12; K162 B flurbiprofen emsali). |
| 5 | review Minor | source | "KÜB §4.5, s.8" → **DÜZELT** | "KÜB §4.2, s.2" | Kılavuz §4 `source`: "böbrek eşiğinin ana bölümü ve sayfası"; bands[0] §4.2 s.2'den geliyor. |
| 6 | okuyucu-4 UÇ 4 | "eşlik eden ilaçlar" (kesilme sonrası doz azaltımı) | DOSE_LIMIT'e taşınmadı → **ONAY** | — | Partner adı yok (K142-16). İndükleme paragrafındaki satırlar eylemsiz PK bildirimi olarak WARN kalır. |

## omeprazol_titck_acb868a6217be1e2

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[2], [4], [18], [21] | → **ONAY** | — | Ortak karar 1. |
| 2 | review gözlem | klaritromisin, vorikonazol DOSE_LIMIT | → **ONAY** | — | s.6 "şiddetli karaciğer bozukluğu olan hastalarda ve uzun dönemli tedavi gerekiyorsa, doz ayarlaması düşünülmelidir". Koşullu doz ayarı ayrı bir cümlenin ana yönergesi olduğu için DOSE_LIMIT (K155-1). K156-4 yalnız yasakları daraltır. |

## pinaveryum_bdbf59f3c86828f5

Review ve okuyucu bulgusu yok. §4.2-4.6 tarandı, bulgu yok.

## rabeprazol_9772738616de2471

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[2] pH'ya bağımlı bileşikler | WARN → **ONAY** | — | Ortak karar 1. |

## rasajilin_39230b3f8e93e940

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[9], [15] | WARN → **ONAY** | — | Ortak karar 1. |
| 2 | review Minor | interactions[13] "trisiklik" | → **ONAY** | — | Belgedeki eksiltili ifade düzeltilmez (K147-3, K142-16). "trisiklik antidepresanlar" ad eşlemesini takma ad tablosu çözer (K138). |
| 3 | okuyucu-4 UÇ 3 | §4.7 sedatif, alkol, MSS depresanları | yazılmadı → **ONAY** | — | Ortak karar 4. |
| 4 | review gözlem | fluoksetin, fluvoksamin | WARN → **ONAY** | — | Ana fiil "kaçınılmalıdır" (K133-2). Bekleme penceresi, taban hükmü yasak olmadığı için CI'ya yükseltmez (K157-1). |
| 5 | review gözlem | levodopa | DOSE_LIMIT → **ONAY** | — | "Levodopanın dozunu azaltmak bu yan etkiyi düzeltebilir": tek yönerge doz azaltımı (K155-1). |

## UÇ listesi (yazara)

1. **paroksetin_83f639ca33e6985d · interactions[23]-[27]** (ilaç metabolize eden enzim indükleyicisi sınıfı; karbamazepin, rifampisin, fenobarbital, fenitoin). §4.5 s.8: "PAXERA® için herhangi bir başlangıç dozu ayarlamasına gerek yoktur. Sonradan yapılacak herhangi bir doz ayarlaması (ya enzim indükleyiciye başlanmasından sonra ya da bırakılmasının ardından) klinik etki (tolerabilite ve etkililik) ile yönlendirilmelidir." Ayrıca karbamazepin ve fenitoin için ayrı pasaj (s.8): "... farmakokinetik/farmakodinamik profilde herhangi bir etki yapmadığı görülmüştür".
   - Seçenekler: (a) WARN (taslak); (b) DOSE_LIMIT (ikinci cümlenin ana yönergesi doz ayarlaması, K155-1); (c) yazma ("başlangıç dozu ayarlamasına gerek yoktur" + karbamazepin/fenitoin "etki yok", K142-14).
   - Neden çözülmüyor: K155-1 ile K142-14 art arda iki cümlede çarpışıyor; K156-3 hangi cümlenin ana yönerge olduğunu söylemiyor.
   - Önerim: (a) WARN. Karbamazepin ve fenitoin (c) seçilirse düşer; rifampisin ve fenobarbital sınıf kararını izler. Fosamprenavir/ritonavir bu UÇ'a girmez, kendi PK bildirimi (−%55) ile WARN kalır.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| furosemid | 1 | 0 | 0 | 0 |
| ketotifen | 1 | 0 | 0 | 0 |
| lamotrijin | 6 | 2 | 0 | 0 |
| levosetirizin | 1 | 0 | 0 | 0 |
| losartan | 1 | 1 | 0 | 0 |
| ofloksasin | 3 | 3 | 0 | 0 |
| paroksetin | 4 | 1 | 1 | 0 |
| setirizin | 0 | 0 | 0 | 0 |
| alendronat | 0 | 0 | 0 | 1 |
| daptomisin | 1 | 0 | 0 | 0 |
| eltrombopag | 5 | 0 | 0 | 0 |
| nimesulid | 4 | 0 | 0 | 0 |
| okskarbazepin | 3 | 3 | 0 | 0 |
| omeprazol | 2 | 0 | 0 | 0 |
| pinaveryum | 0 | 0 | 0 | 0 |
| rabeprazol | 1 | 0 | 0 | 0 |
| rasajilin | 5 | 0 | 0 | 0 |
| **toplam (50 madde)** | **38** | **10** | **1** | **1** |

Değişen dosyalar (`rules/kub/on_dolum_k166b/`):
- Değer değişti (`.json` ve `.notes.json`): lamotrijin, losartan, ofloksasin, paroksetin (yalnız `conflicts`), okskarbazepin.
- Yalnız not dosyası (okuyucu UÇ işaretlerine "kuralla kapandı (karar ajanı, K166b B)" eklendi): furosemid, ketotifen, eltrombopag, nimesulid, rasajilin.
- Silindi: `alendronat_3aa4296f83d02553.json`, `alendronat_3aa4296f83d02553.notes.json`.

Doğrulama: kalan 16 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166b/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0). Alendronat silindiği için doğrulanmadı.

Koordinatöre (karar dışı): (1) `_packets.json` alendronat girdisini hâlâ taşıyor. Toplu `validate` çalıştırılırsa bu belge "eksik taslak" olarak görünür. (2) Ortak karar 2, `C.md` ortak karar 4 ("harfiyen") ile ayrışabilir; C partisinde bir "maksimum"un belgedeki başka bir erişkin dozun altında kaldığı belge varsa hizalanmalı. (3) Ortak karar 1, review-B'nin "adsız grup" Minor'larını (yaklaşık 25 satır) toptan reddeder. A ve C aynı türden satırlara farklı karar verdiyse koordinatör tek kurala bağlamalı.
