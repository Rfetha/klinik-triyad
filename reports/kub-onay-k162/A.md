# K162 ön-dolum onay kararları: A grubu (paket 0..16, 17 belge)

Karar ajanı: opus-karar-A (K148 yolu; K153, K162). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md`, `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K163; emsal `reports/kub-onay-k153/A.md`.
Girdiler: `review-A.md` (sonnet inceleme), okuyucu UÇ kayıtları opus-k162-1 (paket 0..8, UÇ-1..18) ve opus-k162-2 (paket 9..16, UÇ-1..9; UÇ-10 budesonid paket 17, kapsam dışı).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı).
Her madde için KÜB metni (`text_path`) okundu.

## Belgeler arası ortak kararlar

Review-A'nın sonunda "tek karar" istediği üç konu:

- **(a) Yalnız in vitro bulgu ve eylem fiili** (sefazolin bakteriyostatik antibiyotikler, essitalopram "CYP2C19 ile metabolize edilen ilaçlar", dosetaksel siklosporin/terfenadin/eritromisin/troleandomisin): **yazılır, eylem cümledeki fiilden gelir.** Kılavuz §4 interactions D19'u K140-6'nın istisna listesine koyar ("Eylem cümlesi yok, yalnız PK değişikliği bildiriliyorsa WARN. Yazılmaz: ... yalnız in vitro ... PK cümlesi"). D19 eylemsiz PK bildirimini dışlar. Açık eylem fiili ("dikkatli olunmalıdır", "göz önünde bulundurulmalıdır") varsa T3 eylem tablosu doğrudan uygulanır; in vitro dayanak K149-2'deki gibi gerekçe sayılır. K153 tamsulosin emsali (diklofenak, varfarin yazılmadı) eylemsiz bir in vitro cümleydi, bununla çelişmez.
- **(b) Kolitte peristaltik ilaç yasağı** (sefazolin yazılmadı, sefpodoksim yazıldı): **yazılmaz.** K153 levofloksasin emsali ("bağırsak hareketlerini engelleyen ilaçlar kontrendikedir", ONAY yazılmadı; K140-4) ve K156-2 (hasta durumuna bağlı madde). Sefpodoksim satırı silindi.
- **(c) Hasta koşuluna bağlı doz/risk cümlesi** (essitalopram insülin, sildenafil K vitamini antagonistleri): iki belge farklı sonuç alır. Essitalopram'da cümle "Diyabet" başlığı altında diyabetli hasta koşuluna bağlı; K156-2 gereği silinir (K153 metoprolol "Beta 2 stimulanları" emsali). Sildenafil'de "Özellikle ..." niteleyicidir, koşul değildir; K153 ketiapin "bilhassa ... yaşlı hastalara" emsali gereği WARN kalır.

Bir de iki belgeyi tutarlı kılan okuma var: **eylemsiz yön alt başlığı** ("Diğer tıbbi ürünlerin X üzerine etkisi", "Aşağıdaki tıbbi ürünler ... artırabilir:") başlık cümlesinin ya da önceki eylem cümlesinin kapsamını bitirmez (K155-2, K156-7). Flukonazol vinka alkaloidleri bu okumayla onaylandı, terbinafin üyeleri bu okumayla düzeltildi.

## sefazolin_titck_d97c3c161eda7d3c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu UÇ-2 | interactions (lidokain) | yazılmadı → **DÜZELT** | `interactions[25]` lidokain WARN, KÜB §4.3 s.6, alıntı "Lidokain içeren sefazolin solüsyonları asla intravenöz olarak uygulanmamalıdır." | Çözücü partner sayılır: K153 seftriakson Ringer/Hartmann emsalinde K157-1 "kullanım formu (çözücü) partneri tanımlıyor" dedi. Yasak yolla nitelenmiş ve daraltılmış. IM uygulamada lidokain çözücüsü onaylı (§4.4 s.7: "sefazolin çözeltileri sadece kas içi enjeksiyon için kullanılmalıdır"). "İntravenöz" ürünün kendi çözeltisinin yolunu nitelediği için partneri tanımlamaz (K153 verapamil antiadrenerjik emsali). Bu durumda K156-4 ("i.v. uygulaması" → WARN) uygulanır. CI olsaydı onaylı IM kombinasyonu kontrendike görünürdü. §4.2 s.4'teki "kesinlikle kaçınılmalıdır" cümlesi de WARN verir. Not eklendi. |
| 2 | okuyucu UÇ-1 | interactions[0]-[4] bakteriyostatik antibiyotikler + örnekler | WARN → **ONAY** | — | s.7 §4.5: "... in vitro ortamda gözlenen antagonistik etki potansiyeli, ... birlikte uygulanması durumunda göz önünde bulundurulmalıdır." Ortak karar (a): eylem fiili var, D19 uygulanmaz. Cümle PD bildiriyor, PK değil. |

## flukonazol_5574531ba44bde51

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 3 | review Important, okuyucu UÇ-5 | interactions[30]-[33] HMG-CoA redüktaz inhibitörleri, atorvastatin, simvastatin, fluvastatin | DOSE_LIMIT → **DÜZELT** | WARN ×4 (alıntı aynı, s.12) | Ana yönerge izlem: "Eş zamanlı tedavi gerekmesi durumunda, hasta ... gözlenmeli ve kreatinin kinaz izlenmelidir." Doz cümlesi "Bu durumdaki hastalarda, statin tedavisine daha düşük dozlarda devam etmek gerekebilir." CK artışı ya da miyopati koşuluna bağlı. K156-3'e göre koşuldaki doz sözcüğü eylemi değiştirmez. Maddenin kendi fiili olduğundan başlığın DOSE_LIMIT'i geçmez (K155-2). Rivastigmin'deki "Gerektiği takdirde ... doz ayarlamaları düşünülebilir" (no 29) genel bir "gerekirse"dir ve K153 metformin OKT emsaline uyar; buradaki koşul ise belirli bir klinik olaydır. Not güncellendi. |
| 4 | review Minor, okuyucu UÇ-3 | interactions[64]-[66] vinka alkaloidleri, vinkristin, vinblastin | DOSE_LIMIT → **ONAY** | — | s.10 başlık "Aşağıdaki diğer tıbbi ürünler ile birlikte kullanımı önlem ve doz ayarlaması gerektirir:". Hemen altındaki "Diğer tıbbi ürünlerin flukonazol üzerine etkisi" ve s.11'deki "Flukonazolün diğer tıbbi ürünler üzerine etkisi" eylemsiz yön alt başlıklarıdır. K155-2 anlamında başlık cümlesi değillerdir ve kapsamı bitirmezler; §4.5'te sonraki başlık yoktur. s.11'deki "dikkatli olunmalı ve hastalar dikkatlice izlenmelidir" cümlesi "Aşağıda açıklanan ... etkileşimlere ek olarak" diğer bileşikleri anlatır, alttaki listeyi değil (K156-7 uygulanmaz). Vinka maddesi fiilsiz olduğu için başlığın eylemi geçer. |
| 5 | okuyucu UÇ-4 | interactions[39] everolimus; [48]-[51] naproksen, lornoksikam, meloksikam, diklofenak | DOSE_LIMIT → **ONAY** | — | Everolimus s.13 "İmmünosüpresörler (siklosporin, everolimus, sirolimus, takrolimus gibi):" sınıf satırının örneğidir (K140-3). Sınıfın eylemi başlıktan gelir (K155-2), everolimusun kendi "In vivo ve in vitro olarak çalışılmamıştır" cümlesine dayanmaz. NSAİİ örnekleri s.14 "(Örn. naproksen, ...)": sınıfın açık eylem cümlesi var ("NSAİİ dozunun ayarlaması önerilmektedir"), flurbiprofen ve ibuprofen için in vivo PK var. Ortak karar (a) gereği D19 yalnız eylemsiz PK cümlesini dışlar. |
| 6 | okuyucu UÇ-6 | interactions[35] ivakaftor | "ivakaftor" → **ONAY** | — | K158: doğru yazım belgede geçiyorsa partner adı odur. "ivakaftor" s.13'te "hidroksimetil-ivakaftor (M1)" içinde harfi harfine geçiyor; hatalı biçim "ivakraftor" notta, alıntı değişmedi. |
| 7 | okuyucu UÇ-7 | interactions (amfoterisin B) | yazılmadı → **UÇ** | — | Aşağıdaki UÇ listesine bakın. |

## naproksen-sodyum_fc701352e979645c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 8 | review Important | interactions[0] "NSAİİ'ler" CI | → **ONAY** (bulgu reddedildi) | — | s.3 §4.3 "Siklooksijenaz 2 spesifik inhibitörleri içeren NSAİİ'lerle eş zamanlı kullanımda". Türkçede "X içeren Y'ler", X'i de kapsayan Y kümesi demektir: kontrendikasyon COX-2 inhibitörleri dahil bütün NSAİİ'lere uygulanır, yalnız COX-2'ye değil. §4.4 s.4 ve §4.5 s.11'deki "kaçınılmalıdır" (WARN) aynı partnerin hafif satırlarıdır. K141-12/K156-6 gereği ağır satır kalır, öbürleri notta. "Siklooksijenaz 2 spesifik inhibitörleri" alt sınıf olarak ayrı partner kalır (K142-13, K141-12). |
| 9 | review Minor, okuyucu UÇ-9 | interactions[2] asetilsalisilik asit | CI → **UÇ** (yer tutucu WARN) | WARN, KÜB §4.5 s.11, alıntı "... naproksen ve asetilsalisilik asidin eş zamanlı uygulanması genellikle önerilmez." | Aşağıdaki UÇ listesine bakın. |
| 10 | okuyucu UÇ-8 | bands (CrCl >30 "böbrek yetmezlikleri") | bant yok → **ONAY** | — | s.2 "Kreatinin klirensi 30 mL/dk.'nin üzerinde olan böbrek yetmezliklerinde ... doz azaltımı gereklidir". Alt sınır sayısal, üst sınır derecesiz ("böbrek yetmezliği"), günlük mg yok. Üst sınırı yazmak uydurma olur (§2). §5: derecesiz ifade bant olmaz. Not mevcut. |

## pramipeksol_9c7f5bb99379b207

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 11 | review Minor | interactions[1] diğer antiparkinson ilaçlar | WARN → **ONAY** | — | s.7 "... diğer antiparkinson ilaçların dozlarının sabit tutulması önerilmektedir." Birlikte kullanım için eylemli bir önlem önerisi. K140-6/K142-14 istisnaları ("doz ayarı gerekmez / klinik önem yok") etkileşimin önemsiz olduğunu söyleyen cümleler içindir; bu cümle öyle değil. T3 "dikkat/izlem" sınıfı WARN. |
| 12 | okuyucu UÇ-10 | normal_max, bands[0]-[1] max (tuz mg) | 4.5 / 1.5 / 2.25 → **ONAY** | — | s.1 "Literatürde yayınlanan pramipeksol dozları, tuz formunu ifade etmektedir"; tablet gücü tuz. K153 tamsulosin emsali: ürün gücü yazılır, tuz/etken farkı sonradan hesaplanır (§4 conflicts, K129-3). |

## deferasiroks_e7f165a6d59162af

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 13 | okuyucu UÇ-11 | interactions[18] galyum-67 | WARN → **ONAY** | — | s.13 "DEFECEO tedavisine galyum-67 sintigrafisinden en az 5 gün önce ara verilmesi önerilir." K157-1'deki CI dalı zaman penceresinin bir yasağı uzatmasını ister (metformin "kesilmelidir ... 48 saat sonra"). Burada yasak yok, öneri var ("önerilir"); K156-4 gereği zamanla nitelenmiş hüküm WARN olur. |

## tadalafi-l_0285a8526010653f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 14 | review Minor, okuyucu UÇ-12 | interactions[15]-[16] endotelin-1-reseptör antagonistleri, bosentan | WARN → **ONAY** | — | Erişkin PK pasajında (s.5 §4.5: EAA %42 ve Cmaks %27 azalma, "etkinliği ... tam olarak gösterilmemiştir") "doz ayarı gerekmez" yok; K140-6 gereği WARN. "Bosentan kullanımıyla birlikte tadalafil için doz ayarlaması gerekli görülmemektedir" cümlesi s.7 "Pediyatrik popülasyon" alt başlığındaki popülasyon FK analizine ait. K142-14 istisnası aynı pasaj için geçerli, erişkin pasajı için değil. §4.4 s.5 "etkililiği kesin olarak gösterilmemiştir" uyarısı da WARN'ı destekliyor. |
| 15 | review Minor | interactions[10]-[11] PDE5 inhibitörleri, sertleşme bozukluğu tedavileri | CI → **ONAY** | — | s.4 "Hastalara, TADARTER'u bu ilaçlarla birlikte almamaları gerektiği bildirilmelidir." Koşulsuz yasak (K131). "Araştırılmamıştır" gerekçedir ve eylemi değiştirmez (K149-2 mantığı); §4.5'te karşı hüküm yok. |
| 16 | okuyucu UÇ-13 | interactions[17] antimikrobiyal ajanlar | WARN → **UÇ** (değer kaldı) | — | Aşağıdaki UÇ listesine bakın. |

## sefuroksim-sodyum_5df025e9690a0657

Review bulgu yok, okuyucu UÇ'u yok. Karar maddesi yok.

## ti-yokol-i-kosi-d_50f2ad9420f4332d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 17 | review Minor, okuyucu UÇ-14 | interactions (NSAİİ, parasetamol) | yazılmadı → **ONAY** | — | s.2 §4.4 "Eş zamanlı olarak NSAİİ veya parasetamol kullanan hastalarda ağır vakalar (ör. fulminan hepatit) bildirilmiştir." Kılavuz §4 interactions'a göre "X kullanan hastada risk artar" türü eylemsiz §4.4 cümlesi çift sayılmaz (K140-4, K141-10). K156-5'in advers olay kolu bir etkileşim pasajını varsayar. §4.5 s.3 ise aynı sınıflarla "başarılı ve güvenli bir şekilde birlikte uygulanmaktadır" diyor. |

## essitalopram_9ac99c61b38902fa

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 18 | review Important, okuyucu UÇ-17 | interactions[21]-[22] insülin, oral hipoglisemik ilaç | DOSE_LIMIT → **DÜZELT** | silindi (sonraki indeksler 2 kaydı; not yolları yeniden numaralandı) | s.5 §4.4 "Diyabet" başlığı: "Diyabetli hastalarda SSRI tedavisi glisemik kontrolü değiştirebilir ... İnsülin ve/veya oral hipoglisemik ilacın dozunun yeniden ayarlanması gerekebilir." Hasta koşuluna bağlı doz cümlesi; K156-2 (fiil taşısa da çift olmaz). K153 metoprolol "Beta 2 stimulanları" emsali: astım paragrafındaki doz cümlesi silindi. Not eklendi. |
| 19 | review Minor, okuyucu UÇ-15 | interactions[1]-[3] reversibl MAO-A inhibitörleri, moklobemid, linezolid | CI → **ONAY** | — | s.4 §4.3 "... birlikte kombine kullanılması serotonin sendromuna neden olma riski nedeniyle kontrendikedir" kendi içinde koşulsuz. §4.5 s.10'daki "Eğer bu kombinasyon gerekli ise ... en küçük dozla" kaçışı ayrı bir pasajda; K157-1 kaçışı yasağın kendi cümlesindeki niteleyici için uygular (asetilsistein emsali tek cümleydi). İki satır arasında K141-12 gereği ağır olan kalır. Naproksen no 8 (§4.3 CI ile §4.4/§4.5 WARN) aynı ilkeyle karara bağlandı. |
| 20 | review Minor, okuyucu UÇ-18 | interactions[57] (eski [59]) CYP2C19 ile metabolize edilen ilaçlar | WARN → **ONAY** | — | s.13 "... in vitro çalışmalar ... CYP2C19 ile metabolize edilen ilaçlarla birlikte kullanılırken dikkatli olunmalıdır." Ortak karar (a). |
| 21 | okuyucu UÇ-16 | interactions[14] eritromisin; "bazı antimikrobiyal ajanlar", "bazı antihistaminikler" | "eritromisin" → **DÜZELT** | "eritromisin IV" (CI, alıntı aynı s.11) | Belgede yalnız "eritromisin IV" geçiyor (s.11). K142-16 ve K147-3: partner adı belgenin ifadesiyle yazılır, yol niteliği düşürülmez (K153 emsalleri "intravenöz beta-bloker", rivastigmin taslağında "eritromisin IV"). K157-1: yol partneri tanımlıyor, CI kalır. "bazı ..." sınıfları belgenin ifadesi olarak kalır (K142-16, K147-3: eksiltili ifade düzeltilmez). Not eklendi. |

## sildenafil_add0f7c36b974ef8

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 22 | review Important, okuyucu UÇ-3 | interactions[32] K vitamini antagonistleri | WARN → **ONAY** (bulgu reddedildi) | — | s.5 §4.4'te ayrı "K vitamini antagonistleri" alt başlığı var: "Özellikle bağ dokusu hastalığına bağlı ... hipertansiyonu olan ve K vitamini antagonisti kullanmakta olan hastalarda ... kanama riskinin artması söz konusu olabilir." Bu bir risk faktörü listesi değil, adı konmuş bir ilaç-ilaç uyarısı. "Özellikle" niteleyicidir, koşul değildir (K153 ketiapin "bilhassa" emsali, K157-1). Bu yüzden K156-2 uygulanmaz. §4.5'teki varfarin ve asenokumarol "etkileşim yok" cümleleri PK'ya ait; kanama PD'dir. K156-5 gereği PK değişmeden advers olay artışı WARN olur. |
| 23 | review Minor, okuyucu-2 UÇ-1 | bands[0] [null,30) NO_ISSUE | → **ONAY** | — | s.2 "... böbrek yetmezliği olan hastalarda doz ayarlaması gerekli değildir. Ancak tedavi iyi tolere edilmediğinde ... doz azaltılması düşünülebilir." Ana yönerge "gerekli değildir"; tolerans koşuluna bağlı azaltım eylemi değiştirmez (K156-3). K155-1 yalnız etkileşim içindir. Günlük mg da yok (2×20 hesap gerektirir). |
| 24 | okuyucu-2 UÇ-2 | interactions[21] CYP3A4 indükleyicileri | WARN → **ONAY** | — | §4.2 s.2'deki "doz ayarlamaları gerekli olabilir" cümlesi etkileşim kaynağı değil. Kılavuz §4 interactions §4.5'i ve ayrıca §4.3/§4.4 çiftlerini sayar, §4.2'yi saymaz. §4.5 s.7 hükmü "etkililiği yakından takip edilmelidir" (WARN). |

## amlodipin_c2bebf12ccb5bd6a

Review bulgu yok, okuyucu UÇ'u yok. Karar maddesi yok.

## sefpodoksim-proksetil_ec2d2e714ff3e784

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 25 | review Important | interactions[11] peristaltik hareketi önleyen tıbbi ürünler | WARN → **DÜZELT** | silindi | s.3 §4.4 kolit paragrafı: "Clostridium difficile için spesifik tedavi uygulanması düşünülmelidir. Peristaltik hareketi önleyen tıbbi ürünler kullanılmamalıdır." Ortak karar (b): K140-4, K156-2, K153 levofloksasin emsali. Not eklendi. |
| 26 | review Minor | bands[0] [40,null) | → **ONAY** | — | s.2 tablo "≥ 40 ml/dak." ve komşu satır "10-39". Tablo esas alındı ve `conflicts`'a doğru kaydedildi (§4 conflicts). |

## rivastigmin_5db70d9f51b50141

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 27 | okuyucu-2 UÇ-4 | bands | [30,90) NO_ISSUE → **UÇ** (yer tutucu) | `bands[0]` [30,60) WARN (alıntı s.2 "Diğer yandan, orta şiddette böbrek ... yakından takip edilmelidir; ..."), `bands[1]` [60,90) NO_ISSUE (eski alıntı) | Aşağıdaki UÇ listesine bakın. |
| 28 | okuyucu-2 UÇ-5 | normal_max_mg_per_day | null → **ONAY** | — | s.1 "Önerilen maksimal günlük doz, günde iki defa 6 miligramdır." Değer tek bir mg/gün sayısı değil, 2×6 hesap ister. §2 "Hesaplama yapma" ve K140-2 "hesap gerektiren null kalır"; K156-8 açık maksimum yoksa K140-2'ye gönderir. Sildenafil (3×20) ve naproksen (tablet sayısı) null ile tutarlı. |
| 29 | okuyucu-2 UÇ-6 | interactions[0]-[1] süksinilkolin tipi kas gevşeticiler, anestetik ajanlar | DOSE_LIMIT → **ONAY** | — | s.4 "Anestetik ajanlar seçilirken dikkatli olunmalıdır. Gerektiği takdirde olası doz ayarlamaları veya tedavinin geçici olarak durdurulması düşünülebilir." Doz ayarı ayrı cümlenin ana yönergesi (K155-1, "düşünülebilir"). "Gerektiği takdirde" genel bir gerekirse koşuludur; K153 metformin OKT emsalindeki "gerekirse ... dozunun ayarlanması düşünülebilir" DOSE_LIMIT verdi. Seçenekli "veya geçici durdurma" eylemi hafifletmez (K37: ağır olan). |

## dosetaksel_06c2dbec00662272

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 30 | review Minor, okuyucu-2 UÇ-8 | interactions[12]-[15] siklosporin, terfenadin, eritromisin, troleandomisin | WARN → **ONAY** | — | s.16 "İn vitro araştırmalarda ... Dolayısıyla DOXİTAX ve bu ilaçlar aynı anda uygulandıklarında dikkatli olunmalıdır." Ortak karar (a). |
| 31 | review Minor | interactions[17]-[20] trastuzumab, doksorubisin, 5-florourasil, siklofosfamid | WARN → **ONAY** | — | s.13 §4.4'te adı konmuş ilaç-ilaç çiftleri ve eylem var: "Trastuzumab ile birlikte ... temel kardiyak değerlendirmeye tabi tutulmalıdırlar", "... kombinasyon rejimlerinde ... ventriküler aritmi bildirilmiştir. Temel kardiyak değerlendirme önerilir." Başka bir hasta koşuluna ya da risk listesine bağlı değil, K156-2 uygulanmaz. §4.5'teki "farmakokinetikleri etkilenmemiştir" ile birlikte K156-5 geçerli: PK değişmeden advers olay → WARN. |
| 32 | okuyucu-2 UÇ-7 | lab (ALT/AST + ALP birleşik eşik) | yalnız TBil [1,null) WARN → **ONAY** | — | s.12 "Serum bilirubin düzeyi normal değerin üstünde olan ve/veya ALT ve AST değerleri ... 3,5 katından daha yüksek olup, beraberinde alkalen fosfataz ... 6 katından daha yüksek olan hastalara ... kesinlikle endike olmadıkça dosetaksel kullanılmamalıdır." TBil tek başına yeterli koşul, LabRule'a yazıldı. ALT/AST ancak ALP ile birlikte koşul oluyor; tek ölçülü ayrı ALT, AST ya da ALP satırı belgede olmayan bir kural kurar (§2 uydurma yasağı). Birleşik koşul notta. |

## donepezil_ac884538b5b0c129

Review bulgu yok, okuyucu UÇ'u yok. Karar maddesi yok.

## pantoprazol_07dda5dde1976ca6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 33 | review Minor | normal_max_mg_per_day | null → **DÜZELT** | 40; alıntı §4.2 s.1 "Uzun süreli tedavi için, günde bir kez PROTİNUM® 20 mg idame dozu tavsiye edilir; nüks meydana gelirse doz günde 40 mg pantoprazole çıkartılır." | Açık maksimum yok, belgede yazan en yüksek erişkin günlük doz 40 mg (nüks). K156-8 ve K157-3 (seftriakson "4 g'a çıkabilir" → 4000, endikasyon koşulu nota) emsali bu turda flukonazol 800 ve sefazolin 6000'e uygulandı; tutarlılık için 40. 20 mg "aşılmamalıdır" yalnız 40 kg altı çocuk, ağır karaciğer yetmezliği ve HIV proteaz inhibitörü koşullarında geçiyor (notta). |

## terbinafin_7746a88503d5b5e0

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 34 | review Minor, okuyucu-2 UÇ-9 | interactions[2]-[7] simetidin, flukonazol, ketokonazol, amiodaron, "hem CYP2C9 hem de CYP3A4'ü inhibe eden diğer ilaçlar", rifampisin | WARN → **DÜZELT** | DOSE_LIMIT ×6 (alıntılar üyelerin kendi PK cümleleri, s.4) | s.4 "Terbinafinin plazma klerensi, metabolizmayı indükleyen ilaçlar tarafından hızlandırılabilir ve sitokrom P450'yi inhibe eden ilaçlar tarafından inhibe edilebilir. Bu ilaçların birlikte kullanılması gerektiğinde, TERBİSİL dozajının uygun şekilde ayarlanması gerekebilir." Ardından gelen "Aşağıdaki tıbbi ürünler ... artırabilir: / ... azaltabilir:" eylemsiz yön alt başlıklarıdır ve listeledikleri tam olarak bu iki sınıfın üyeleridir (P450 inhibitörleri, indükleyici rifampisin). K156-7: hemen önceki eylem cümlesinin işaret ettiği fiilsiz liste o cümlenin eylemini alır. Yön alt başlığı kapsamı bitirmez (flukonazol no 4 ile aynı okuma). Kafein ve varfarin öbür yönde olduğu için WARN kaldı. Not güncellendi. |

## UÇ listesi (yazara)

| # | belge · alan | seçenek a | seçenek b | alıntı | neden kurallar çözmüyor | taslakta bırakılan |
|---|---|---|---|---|---|---|
| UÇ-1 | flukonazol · interactions (amfoterisin B) | yazılmaz | DOSE_LIMIT (s.10 başlığı "önlem ve doz ayarlaması gerektirir", K155-2 fiilsiz madde) | s.11 "Flukonazol ve amfoterisin B'nin enfekte, normal ve bağışıklığı zayıflatılmış farelerde eşzamanlı uygulaması, ... iki ilacın antagonizmi. Bu çalışmalarda elde edilen sonuçların klinik anlamlılığı bilinmemektedir." | Harfi harfine K155-2 DOSE_LIMIT verir. Ama madde yalnız hayvan PD verisi taşıyor, sonuçları karışık ("etkileşim olmaması" dahil), klinik anlamı "bilinmemektedir". D19 yalnız in vitro'yu, K142-14 ve K156-5 ise "klinik önem yok / ihtimali yok"u dışlar; "bilinmemektedir" ve hayvan çalışması bu kurallarda yok. | a) yazılmadı |
| UÇ-2 | naproksen · interactions[2] asetilsalisilik asit | CONTRAINDICATED (§4.4 s.7 koşulsuz "verilmemelidir", K131; K141-12 ağır kalır) | WARN (§4.5 s.11 "genellikle önerilmez", K156-4; §4.4 cümlesi aspirin duyarlı hasta grubuna bağlı, K156-2) | s.7 "ALEVE hastalara asetilsalisilik asit ile birlikte verilmemelidir. Bu semptom kompleksi nazal polipleri olan ya da olmayan rinit geçiren veya asetilsalisilik asit veya başka bir NSAİİ kullanımı sonrasında şiddetli, potansiyel olarak fatal bronkospazm sergileyen hastalarda ortaya çıkmaktadır" | Cümle kendi içinde koşulsuz, ama "Anafilaktoid Reaksiyonlar" paragrafında ve izleyen cümleyle hasta koşuluna bağlanıyor. K156-2 açık bir koşul ifadesi ister, bağlamdan gelen bağı kapsamıyor. CI, kardiyoprotektif düşük doz aspirin birlikteliğini de kontrendike yapar; §4.5 bu birlikteliği ayrıca tartışıyor. | b) WARN, §4.5 alıntısıyla |
| UÇ-3 | tadalafil · interactions[17] antimikrobiyal ajanlar | sınıf satırı WARN (K140-3: "(örn. rifampisin)" parantezli sınıf) | sınıf yazılmaz, yalnız rifampisin (K153 verapamil emsali: PK gruplama başlığı sınıf cümlesi değildir) | s.5 "Antimikrobiyal ajanlar (örn. rifampisin) Sitokrom P4503A4 indükleyicisi Rifampisin (600 mg/gün), tadalafilin ... EAA %88 ve Cmaks değerlerini %46 azalttı." | Başlık K140-3 biçiminde ("örn." parantezi var), ama PK yalnız CYP3A4 indükleyicisi rifampisine ait. Verapamil emsalindeki gruplama başlıklarında "ör." yoktu. Sınıf bütün antimikrobiyalleri kapsar (ör. amoksisilin için yersiz WARN). b) seçilirse aynı belgedeki "Azol antifungalleri (örn. ketokonazol)", "Proteaz inhibitörleri (örn. ritonavir)", "Endotelin-1-reseptör antagonistleri (örn. bosentan)" sınıf satırları da aynı karara tabi olur. | a) WARN (değer değişmedi) |
| UÇ-4 | rivastigmin · bands | [30,90) NO_ISSUE tek bant ("yakından takip edilmelidir" K131 tablosunda yok, eylem vermez) | [30,60) WARN + [60,90) NO_ISSUE (orta derece için izlem/dikkat; §5 öncelik: aynı dereceye düşen iki ifadeden ağır olan) | s.2 "Hafiften ortaya değişen derecede böbrek/karaciğer yetmezliği olan hastalarda doz ayarlaması gerekli değildir. Diğer yandan, orta şiddette böbrek ... yetmezliklerinde artmış maruziyet nedeniyle bireysel tolerabiliteye göre yapılan doz titrasyonu önerileri yakından takip edilmelidir" | Bantlarda izlem ifadesinin eşlemesi K131'de yok (etkileşimde T3 "izlenmeli → WARN" var). §4.0 "tabloya oturmayan ifade" eylem vermez; §5 öncelik kuralı yalnız tabloya oturan iki ifadeyi kapsar. | b) WARN bölünmesi (orta derece için ONAYLA vermemek için) |

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| sefazolin | 1 | 1 | 0 |
| flukonazol | 3 | 1 | 1 |
| naproksen | 2 | 0 | 1 |
| pramipeksol | 2 | 0 | 0 |
| deferasiroks | 1 | 0 | 0 |
| tadalafil | 2 | 0 | 1 |
| sefuroksim | 0 | 0 | 0 |
| tiyokolşikosid | 1 | 0 | 0 |
| essitalopram | 2 | 2 | 0 |
| sildenafil | 3 | 0 | 0 |
| amlodipin | 0 | 0 | 0 |
| sefpodoksim | 1 | 1 | 0 |
| rivastigmin | 2 | 0 | 1 |
| dosetaksel | 3 | 0 | 0 |
| donepezil | 0 | 0 | 0 |
| pantoprazol | 0 | 1 | 0 |
| terbinafin | 0 | 1 | 0 |
| **toplam (34 madde)** | **23** | **7** | **4** |

Değişen dosyalar (`rules/kub/on_dolum_k162/`, `.json` ve `.notes.json`): sefazolin, flukonazol, naproksen, essitalopram, sefpodoksim, rivastigmin, pantoprazol, terbinafin.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k162/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).

Tutarlılık notu (karar dışı, dokunulmadı): sefazolin taslağı "bazı antiviraller"i "antiviraller" diye yazmış; essitalopram ise "bazı ..." niteleyicisini korumuş (no 21). K142-16 ve K147-3 korumayı destekliyor. Sefazolin satırı WARN olduğu ve bulgu olarak gelmediği için değiştirilmedi.
