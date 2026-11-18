# Review A (K166 a partisi, paket 0..16; 17 belge)

Biçim: [önem] alan · taslaktaki değer → olması gereken · KÜB alıntısı (sayfa) · ilgili K kuralı
Ölçüt: `kub_extract.md` (D1-D21), K140-K143, K146, K149-2, K155-K158, K164. Emsal: `reports/kub-onay-k162/review-A.md`, `rules/kub/onayli/rivaroksaban.json`.
Okuma kapsamı: §4.1-4.6 her belge için okundu; §4.7-4.8 yalnız taslağın atıf yaptığı yerde (takrolimus alkol, gemsitabin alkol). Okunamayan belge yok. Dürüstlük notu: oturum ortasında bağlam sıkıştırıldı; 0-1 ve 8-16 tam okunduktan sonra, 2-7 ile 9-16 için bulgular hedefli yeniden doğrulandı. Lenalidomid (§4.4 uzun, 79 sayfa), meloksikam, pioglitazon, gemsitabin ve okzaliplatin için §4.4 satır satır değil, ilgili ifadeler (etkileşim/kontrendikasyon/böbrek/gebelik/doz fiilleri) taranarak okundu.

Özet: 17 belge · Important 7 (dasatinib, betahistin, meloksikam, venlafaksin, azitromisin, mirtazapin, okzaliplatin) · Minor 13 · hiç bulgusuz belge 3 (pioglitazon, levodropropizin, apiksaban).

## dasatinib_8e277d1142e3edff
- [Important] interactions[1..6] ketokonazol, itrakonazol, eritromisin, klaritromisin, ritonavir, telitromisin · WARN → DOSE_LIMIT (sınıf satırı `Güçlü CYP3A4 inhibitörleri` DOSE_LIMIT ile aynı) · "Güçlü CYP3A4 inhibitörlerinin ... kullanılması gerekiyorsa, dozun aşağıdaki şekilde azaltılması düşünülmelidir" (s.6, §4.2) ↔ "(örn., ketokonazol, itrakonazol, eritromisin, klaritromisin, ritonavir, telitromisin ...) güçlü bir CYP3A4 inhibitörünün eşzamanlı uygulaması önerilmez" (s.7, §4.4) · K140-3, K155-1; emsal review-A K162 terbinafin (sınıf doz cümlesinden sonra üyeler DOSE_LIMIT). Gerekçe: üyeler sınıfla aynı ilaç çifti; sınıf satırı DOSE_LIMIT iken üyenin WARN kalması bulguyu hafifletir ve aynı çifte iki farklı eylem üretir. UÇ-9 için görüşüm: (a).
- Diğer alanlar doğru: bant yok (böbrekte çalışma yok, derecesiz), normal_max null (endikasyona göre), gebelik WARN (koşullu), indükleyiciler `önerilmez` WARN, antasit/H2/PPI WARN, greyfurt (gıda) ve in vitro CYP2C8 yazılmadı (K35, K164).

## takrolimus_3c9ef3b23537fa49
- bulgu yok. Sınıf ve üyeler tutarlı DOSE_LIMIT (CYP3A4 inhibitör/indükleyici tabloları, "izlenmeli ve gerekirse doz azaltılmalıdır", K155-1); in vitro inhibitör listesi (bromokriptin ... tamoksifen) tablo cümlesinde açık eylem fiili taşıdığı için DOSE_LIMIT yazımı K164 ile uyumlu; mTOR WARN; greyfurt ve sarı kantaron yazılmadı (K35).
- [Minor] interactions[57] "omeprazole" · yazım → "omeprazol" (Türkçe KÜB'de belgenin yazımı doğrulanmalı; belge "omeprazole" yazıyorsa K158 gereği aynen kalır, yoksa düzelt) · §4.5 s.13.
- UÇ-7 (gebelik): (a) WARN uygun; "düşünülebilir" salt izin değil koşullu (K131, K140-8). UÇ-8 (alkol §4.7): (b) yazma; interaction kaynağı §4.3-4.5 ile sınırlı (kub_extract satır 75), §4.7 araç kullanma bölümü etkileşim satırı üretmez.

## atomoksetin_2e088168305c1a7a
- [Minor] interactions[8..9] salbutamol, beta2 adrenoseptör agonistleri · DOSE_LIMIT → WARN okunabilir · "atomoksetin dikkatle uygulanmalıdır" (ana yönerge) ... "kalp hızında veya kan basıncında anlamlı yükselmeler olması durumunda atomoksetin ya da salbutamol ... için doz ayarlaması yapılabilir" (s.7-8, §4.5) · K156-3 (koşuldaki doz sözcüğü eylemi değiştirmez) ↔ K155-1 (koşullu da olsa doz fiili). Takrolimus emsali "izlenmeli ve gerekirse doz azaltılmalıdır" aynı cümlede doz ana yönerge; burada doz koşul cümlesinde ("durumunda"). Savunulabilir; koordinatör kararı.
- Doğru: MAOİ CI (§4.3 koşulsuz + 2 hafta penceresi, K157-1), CYP2D6 inhibitörleri DOSE_LIMIT ("daha düşük nihai doz gerekli olabilir", K155-1), normal_max 100 ("Günlük önerilen maksimum toplam doz 100 mg", K156-8), gebelik WARN (koşullu, K131/K133), QT/nöbet/serotonin/noradrenalin listeleri WARN (fiilsiz listeler önceki eylemi alır, K156-7), alüminyum/omeprazol ve albümin bağlanma yazılmadı.
- UÇ-3 (böbrek bandı): (b) bant yok uygun; "normal doz rejimi" tüm derecelerde ayar yok ama sayısal eşik yok, NO_ISSUE bandı bilgi eklemez. UÇ-4 (serotonin sendromu doz azaltımı): (b) WARN uygun; partnersiz sendrom yönetimi cümlesi (K156-3).

## betahistin_171e2b9c7ac9ff24
- [Important] interactions[3] antihistaminikler · WARN → yazma (kaldır) · "betahistin ile antihistaminiklerin etkileşimi teorik olarak bu ilaçların etkililiğini değiştirebilir." ardından "Teorik olarak ... bir antagonizma beklenebilse de bu tür bir etkileşim bildirilmemiştir." (s.3, §4.5) · D19, K164 (yalnız in vitro/kuramsal + açık eylem fiili varsa yazılır; burada fiil yok ve açıkça "bildirilmemiştir"). K140-6 "eylemsiz etki → WARN" burada uygulanmaz: etki bildirimi değil kuramsal beklenti + yokluk ifadesi. UÇ-1 için görüşüm: (b).
- [Minor] interactions[4] salbutamol · WARN → yazma da savunulabilir · "salbutamol ile etkisinin artışına ilişkin bir diğer olgu raporu bulunmaktadır." (s.3) · tek olgu raporu, eylem fiili yok; K140-6 (gerçek etki bildirimi: "etkisinin artışı") nedeniyle WARN tutulabilir. UÇ-2 (etanol/dapson/pirimetamin yazılmadı): uygun, yönsüz olgu raporu.
- Doğru: MAO inhibitörleri WARN ("dikkatli olunması önerilir", in vitro ama açık fiil, K164), selejilin örnek ayrı partner, bant yok (derecesiz "doz ayarlaması gerekli görünmemektedir"), normal_max 48 (aralığın üst ucu, K140-2), gebelik WARN, hypersensitivity, kub_date null.

## entekavir_c8ca69e7e7eebc9d
- bulgu yok. Bantlar: [null,10) / [10,30) / [30,50) WARN (günlük olmayan aralıklı dozlar ve iki hasta grubu; günlük mg yok, K164 emsali), "≥50" normal satır bant değil (K155-3), normal_max null (0,5/1 mg endikasyona göre), gebelik WARN, hypersensitivity, laktoz/yardımcı madde yazılmadı.
- [Minor] interactions[0] ve [1] · iki satır aynı eylemi ("renal yoldan atılan / renal fonksiyonu etkileyen" ilaçlar, "yakından izlenmelidir") iki ad altında yazıyor · K156-6: eş ad tek partner olmalı; belgedeki iki cümle farklı ifade olduğundan savunulabilir, tek satırda birleştirilebilir · s.7 §4.5.

## lenalidomid_1633f750e6c4a1ce
- [Minor] bands[2] [50,60) WARN · yalnız FL "30 ≤ KlKR < 60" orta tanımı nedeniyle; MM/MDS/MHL "hafif"te "doz ayarlaması gerekli değildir" · MM/MDS/MHL için bu aralık NO_ISSUE olurdu; WARN muhafazakâr ve not gerekçeli (K164: aynı bantta farklı endikasyonlar → WARN). Kabul edilebilir; yalnız not edildi · s.13-15 §4.2.
- [Minor] interactions[3] "kombine oral kontraseptif haplar" ve [4] "oral kontraseptifler" · iki satır; ikisi de WARN, farklı ad ("önerilmemektedir" §4.4 s.19; "etkililiği azalabilir" §4.5 s.31) · tek partnerde birleştirilebilir (K156-6) · bkz. taslak notu.
- Doğru: [null,30) WARN (ağır + ESRD diyaliz koşulu, K164 emsali), [30,50) WARN, [60,90) NO_ISSUE ("hafif ... doz ayarlaması gerekli değildir", K155-3), gebelik CI (§4.3 koşulsuz + §4.6 "kontrendikedir", K156-11), deksametazon (endikasyon eşi, "klinik anlamlı etki yok", K142-14), varfarin/digoksin/statin WARN, lab yazılmadı (başlangıç eşiği, K142-15), talidomid çapraz duyarlılık §4.3 dışı.

## meloksi-kam_87e512ba37789748
- [Important] bands[0] [null,26) CONTRAINDICATED → WARN · "Bu ilaç, diyalize girmeyen şiddetli böbrek yetmezliği olan hastalarda kontrendikedir" fakat "Son dönem, şiddetli böbrek yetmezliği olan diyaliz hastalarında günlük doz 7,5 mg’ı geçmemelidir" (s.2, §4.2) · K156-4 (hasta koşuluyla nitelenmiş yasak WARN olur; CI yalnız koşulsuz hüküm, K131). Şema diyaliz durumunu ayıramadığı için CI diyaliz hastasında yanlış CI üretir; lenalidomid ([null,30) WARN) ve oseltamivir ile tutarlılık. UÇ-5 için görüşüm: WARN (a ve b'nin ikisinden de farklı; sayısal sınır 26 kalır).
- Doğru: [26,null) NO_ISSUE (">25 ... dozun azaltılmasına gerek yoktur", K140-7/K155-3), normal_max 15 ("GÜNLÜK DOZ 15 mg’ı GEÇMEMELİDİR"), gebelik CI (3. trimester, K156-11), alkol CI ("alkol ile birlikte kullanılmamalıdır" koşulsuz, K156-1/K131), NSAİ/COX-2 "kaçınılmalıdır" WARN, antikoagülan/antiplatelet/SSRI WARN, lityum "tavsiye edilmemektedir" WARN, metotreksat >15 mg/hafta WARN, hypersensitivity (ASA ve NSAİ ayrı öğe), eş adlar (K156-6).
- UÇ-6 (digoksin): (a) WARN uygun ("ancak serum digoksin seviyelerinde artış görülebilir" açık istisna).

## pioglitazon_089b91ad8cd99fcf
- bulgu yok. Bant [5,null) NO_ISSUE (">4 mL/dak ... doz ayarlaması gerekli değildir", K140-7/K155-3; diyaliz kullanılmaz hükmü sayısız koşul, bant yok), normal_max 45, ALT ÜSN [3,null) CONTRAINDICATED ("3 katında kalırsa tedavi kesilmelidir", D5/K140-5; 2,5× başlangıç eşiği yazılmadı, K142-15), gebelik CI (koşulsuz "kullanılmamalıdır", K156-11), insülin/sülfonilüre DOSE_LIMIT ("dozunun azaltılmasına gerek duyulabilir", K155-1), gemfibrozil ("azaltılması") ve rifampisin ("artırılması") DOSE_LIMIT (K155-1 artış fiilini de kapsar), NSAİİ WARN.

## venlafaksin_36e6a4d2673d44df
- [Important] active_ingredient / dosya · `venlafaksin` (taslak) ↔ `rules/kub/onayli/venlafaksine.json` (onaylı, 34 etkileşim, bant [null,10)/[10,71) WARN) · aynı etken tabanda iki adla ikiye bölünür (K162 onaylı tabanı bozar) → paketten çıkar ya da onaylı kayıtla birleştir; karar koordinatörün · taslak notu zaten ayrımı kaydediyor ("onaylı tabanda 'venlafaksine' adıyla kodlu"). Onaylı kayıtta normal_max null, taslakta 375; bant eşikleri farklı (10-70 yüzde azaltım ↔ <30 hemodiyaliz %50): bu belgeler farklı ürün metinleri, çelişki çözümü ayrıca gerekir.
- [Minor] interactions[2..3] moklobemid / geri dönüşümlü seçici MAO inhibitörü WARN · MAOI sınıf satırı (`Monoamin oksidaz inhibitörleri` CI) moklobemidi de kapsar; hedefe özgü satır ("önerilmemektedir" WARN) ile sınıf CI çakışabilir · sınıfın CI'si K156-4 ile koşulsuz; savunulabilir, ancak doğrulayıcının hangi satırı seçeceği belirsiz (K37 ağır eylem kalır) · s.9 §4.5.
- Doğru: GFR bantları (hemodiyaliz <30 %50 azaltım → WARN, 30-70 "doz ayarlaması gerekmemekle birlikte dikkatli" → [30,71) WARN, K37), normal_max 375 (K156-8), MAOI/linezolid/geri dönüşümsüz MAOI CI (§4.3 koşulsuz, K157-1), alkol WARN ("tavsiye edilmelidir"), serotonerjik listeler WARN (fiilsiz listeler, K156-7), QT listesi WARN, CYP3A4 inhibitörleri WARN, kontraseptif/diazepam/risperidon yazılmadı.

## azitromisin-dihidrat_f70d5232c08cc113
- [Important] interactions[3] antasit · CONTRAINDICATED → koordinatör kararı (WARN önerilir) · "Hem azitromisin hem de antasit alan hastalarda, ilaçlar beraber kullanılmamalıdır." ama aynı pasajda "toplam biyoyararlanım üzerine bir etki görülmemiştir" (Cmaks %25 düşük) (s.4-5, §4.5) · K131 harfiyen CI ("kullanılmamalıdır", koşulsuz); K156-4 zaman nitelemesi ("beraber" = aynı anda) metinde açık değil. Antasit yaygın ve etki yalnız Cmaks; CI sert durdurma üretir. Taslak harfiyen K131; riskli olduğu için UÇ olarak işaretlenmeli (okuyucu-2'de yok).
- [Minor] interactions[7] zidovudin WARN · UÇ-4: görüşüm (b) yazma · "Bu sonucun klinik önemi açık olmamakla beraber, hastalar için faydalı olabilir." (s.5) · K156-5/K142-14 dışlamalarına tam uymaz ama etki "faydalı" yönde sunuluyor, eylem fiili yok, K164 genel ilke (fiil yoksa yazılmaz).
- Doğru: bantlar ([null,10) WARN "dikkatli olunmalıdır", [10,81) NO_ISSUE "10-80 ... doz ayarlaması gerekli değildir", K140-7 a-b aralığı), normal_max null (endikasyona göre), gebelik WARN, hypersensitivity (makrolid/ketolid/eritromisin ayrı), ergot "önerilmez" WARN, siklosporin DOSE_LIMIT, digoksin/kolşisin/statin/rifabutin WARN (PK değişmeden advers olay, K156-5), terfenadin WARN, QT WARN.

## butamirat_d626a44e24b1937d
- [Minor] interactions[1..2] güçlü enzim inhibitörleri / terapötik indeksi dar olan tıbbi ürünler · CONTRAINDICATED · "butamirat güçlü enzim inhibitörleriyle birlikte kullanılmamalıdır" ve "terapötik indeksi dar olan tıbbi ürünler ... butamirat ile birlikte kullanılmamalıdır" (s.3, §4.5) · K131 koşulsuz CI doğru; ancak ikinci sınıf ad ("terapötik indeksi dar") ilaç adlarına eşlenemeyen jenerik sınıftır (partner_classes sözlüğü yoksa hiç eşleşmez). Yazım kararı doğru, uygulanabilirlik tabanda ayrıca denetlenmeli.
- Doğru: bant yok (derecesiz "dikkatli kullanılmalıdır"/"araştırılmamıştır"), ekspektoran WARN ("kaçınılmalıdır"), gebelik WARN (1. trimester "kaçınılmalıdır" + koşullu), hypersensitivity, 3 yaş altı kontrendikasyonu yaş kısıtı olduğu için yazılmadı.

## levodropropizin_9cdb1cf581485b6e
- bulgu yok. [null,35) WARN (CrCl <35 "fayda-risk ... dikkatli kullanılmalıdır", §4.4 sayısal eşik esas), gebelik CI (§4.3 ve §4.6 koşulsuz), sedatif ilaçlar WARN ("özellikle duyarlı vakalarda ... dikkatli", K156-4; benzodiazepin "etkileşim gözlenmemiş" yazılmadı), normal_max null (hesap gerekir).
- UÇ-1 (hypersensitivity): (a) `levodropropizin` yazımı uygun; "İlaca karşı" = ürünün kendisi, K140-1 benzeşimi.

## gemsitabin_2341ef772ddbf7bf
- [Minor] interactions[0] kemoterapötikler WARN · "diğer kemoterapötiklerle birlikte uygulandığında kümülatif kemik iliği supresyonu riski göz önünde bulundurulmalıdır." (s.5, §4.4) · "göz önünde bulundurulmalıdır" zayıf eylem fiili; sınıf adı belgenin kendi endikasyon rejimlerini (sisplatin, karboplatin, paklitaksel) de kapsar, her kombinasyon WARN alır (bkz. okzaliplatin 5-FU). Yazılmaması da savunulabilir (D19 benzeri "dikkate alınmalı").
- Doğru: bant yok (derecesiz "dikkatle kullanılmalıdır", PK GFR 30-80 etkisiz ama açık "ayar gerekmez" değil), normal_max null (mg/m2), gebelik WARN ("açık bir şekilde gerekli olmadıkça ... kullanılmamalıdır", K133), laktasyon CI kapsam dışı (alan yok), sarıhumma/canlı aşı "önerilmez" WARN, radyoterapi ilaç değil, §4.7 alkol yazılmadı.

## mirtazapin_b5495d44c24e45a9
- [Important] interactions[24] ketokonazol, [20] fenitoin · WARN → DOSE_LIMIT · "Güçlü bir CYP3A4 inhibitörü olan ketokonazol ile eş zamanlı kullanımda mirtazapinin plazma doruk düzeyleri ... artmıştır" ve "güçlü CYP3A4 inhibitörleri, HIV proteaz inhibitörleri, azol antifungaller, ... doz azaltılmalıdır" (s.6, §4.5); "CYP3A4 indükleyicileri olan karbamazepin ve fenitoin ... klerens iki kat artar" ve "Karbamazepin ya da diğer hepatik metabolizma indükleyicileri ... dozunun artırılması gerekebilir" (s.6) · K140-3, K155-1; belge ketokonazolü "güçlü CYP3A4 inhibitörü", fenitoini "CYP3A4 indükleyicisi" diye kendisi sınıflıyor, ayrıca `azol antifungaller` satırı DOSE_LIMIT iken ketokonazol (azol) WARN kalıyor. UÇ-3 için görüşüm: (b). Not: `CYP3A4 indükleyicileri` (satır 19) yalnız PK cümlesi; DOSE_LIMIT cümlesi "hepatik metabolizma indükleyicileri" satırında, bu nedenle satır 19 WARN kalabilir ama tutarlılık için DOSE_LIMIT önerilir.
- Doğru: bant [null,40) WARN ("göz önünde bulundurulmalıdır", derecesiz/mg yok), normal_max 45 (aralık üst ucu, K140-2), gebelik WARN (koşullu), MAOI CI ("verilmemelidir" + 2 hafta, K157-1), serotonerjikler/QT/sedatifler/alkol/varfarin WARN ("INR izlenmesi önerilir"), karbamazepin/rifampisin/hepatik indükleyiciler DOSE_LIMIT, güçlü CYP3A4 inhibitörleri sınıf DOSE_LIMIT, diyabet ve hiponatremi risk-grubu listeleri yazılmadı (K156-2).

## okzaliplatin_10ab5a7fabaa6ff4
- [Important] interactions[3] 5-fluorourasil · WARN → yazma (kaldır) · "130 mg/m2’lik PLOXAL-S dozu verilen hastalarda, 5-FU plazma konsantrasyonları yaklaşık % 20 düzeyinde artmıştır." (s.7, §4.5); 85 mg/m2'de değişim yok · 5-FU endikasyonun zorunlu kombinasyon eşi (§4.1 "5-fluorourasil (5-FU) ve folinik asit (FA) ile kombinasyon halinde ... endikedir"); folinik asit, bevasizumab, kapesitabin gibi diğer endikasyon eşleri yazılmadı, tutarlılık gereği 5-FU de yazılmaz; her adjuvan/metastatik reçete sahte WARN alırdı · K142-14 (endikasyondaki eş, etkisi klinik anlamlı değil), lenalidomid-deksametazon emsali, D19. UÇ-6 için görüşüm: (b).
- [Minor] interactions[2] nefrotoksik ilaçlar WARN · yazma · "PLOXAL-S’in nefrotoksik ilaçlarla aynı anda kullanımı klirensini azaltabilir. Bununla birlikte, bu konuda yapılmış bir çalışma yoktur." (s.7) · D19/K146 ("değerlendirilmemiştir"), K164 (kuramsal + eylem fiili yok). UÇ-5 için görüşüm: (b). Nefrotoksisite zaten §4.4'te bant ve hasta koşulu olarak işlenmiş.
- Doğru: [null,30) CI (§4.3 ve §4.2 koşulsuz "uygulanmamalıdır"), [30,90) WARN ("özel takip ve doz toksisiteye göre", birleşik hafif-orta, K143, günlük mg yok), gebelik CI + conflicts kaydı (K156-11), normal_max null (mg/m2), nörolojik toksisite/rabdomiyoliz/QT WARN, lab yazılmadı (K142-15), hypersensitivity yalnız §4.3 ifadesi.

## oseltamivir-fosfat_bd98437bfab050d5
- [Minor] bands notu · taslağın bands[2] notu K164'e dayanıyor; K164 çok endikasyonlu bant WARN kuralını içermiyor (içeriği: ampisilin, naproksen, flukonazol, tadalafil, rivastigmin) · kural dayanağı K162 genel ilkesi ("günlük mg hesap gerekir/iki endikasyon → WARN") ve P18 kural 10 olmalı; yalnız not metni düzeltilir.
- Doğru: [null,11) WARN ("Tavsiye edilmemektedir", K131 böbrek eşiği WARN, K156-10), [11,31)/[31,61) WARN (aralıklı/iki endikasyon dozu), [61,null) NO_ISSUE ("doz ayarlaması gerekli değildir", K140-7), normal_max null, gebelik WARN, dar terapötik aralıklı ilaçlar ve örnekler (klorpropamid, metotreksat, fenilbutazon) WARN, canlı influenza aşısı "kaçının" WARN (K157-1 yalnız yasak fiilini uzatır), probenesid/amoksisilin/parasetamol yazılmadı.

## apiksaban_57c77b60660e6033
- bulgu yok. Rivaroksaban onaylı emsaliyle aynı yapı: antikoagülan CI (§4.3, geçiş/kateter istisnaları işlem durumu), azol ve HIV proteaz inhibitörleri WARN ("önerilmemektedir"), güçlü indükleyiciler WARN (DVT/PE'de "kullanılmamalıdır" endikasyonla daraltılmış, K156-4/K157-1), antitrombosit/SSRI/NSAİİ/klopidogrel WARN, aktif kömür WARN.
- Bantlar: [null,15) WARN ("tavsiye edilmemektedir", K149-2), [15,30) WARN (iki endikasyon, K164 emsali), [30,90) NO_ISSUE ("hafif veya orta ... doz ayarlaması gerekli değildir"); SCr ≥1,5 koşullu yaş/kilo ile birleşik, bant yazılmadı. Lab: ALT/AST >2×ÜSN WARN, TBil ≥1,5×ÜSN WARN (">a → lower=a", K141-9). normal_max 20 (tablodaki en yüksek erişkin günlük, K156-8), gebelik WARN ("kaçınılması tercih edilir").

---

## Okuyucu UÇ değerlendirmesi (ajan görüşü; karar koordinatörün)

okuyucu-1 (indeks 0-8):
1. betahistin antihistaminikler: (b) yazma. Neden: kuramsal + "bildirilmemiştir", eylem fiili yok (D19, K164).
2. betahistin etanol/dapson/pirimetamin: yazılmaması uygun (yönsüz olgu raporu); aynı gerekçeyle salbutamol olgu raporu (Minor) için de yazmama düşünülebilir, ancak "etkisinin artışı" yön bildirdiği için WARN tutulabilir.
3. atomoksetin bant: (b) bant yok. NO_ISSUE bandı bilgi eklemez; sözel birleşik derece eşlemesi riskli.
4. atomoksetin serotonin sendromu cümlesi: (b) WARN. Partnersiz sendrom yönetimi cümlesi doz azaltımını çifte bağlamaz (K156-3).
5. meloksikam bands[0]: üç seçenekten hiçbiri değil: sınır 26 kalsın, eylem WARN (K156-4 koşullu yasak; diyaliz koşulu). Gerekirse diyaliz notu nota yazılır.
6. meloksikam digoksin: (a) WARN ("ancak ... artış görülebilir" açık istisna).
7. takrolimus gebelik: (a) WARN (koşullu izin, K131; K140-8 salt izin değil).
8. takrolimus alkol §4.7: (b) yazma (kaynak §4.3-4.5 ile sınırlı, kub_extract satır 75).
9. dasatinib örnekleri: (a) DOSE_LIMIT, sınıf satırıyla tutarlılık (K140-3 + K155-1; emsal terbinafin).

okuyucu-2 (indeks 9-17):
1. levodropropizin hypersensitivity: (a) `levodropropizin` yazımı uygun (K140-1 benzeşimi).
2. famotidin (indeks 17): bu dilimin (0-16) dışında, değerlendirmedim.
3. mirtazapin fenitoin/ketokonazol: (b) DOSE_LIMIT; belge üyeleri kendisi sınıflıyor; sınıf satırı DOSE_LIMIT; dasatinib ile aynı ilke.
4. azitromisin zidovudin: (b) yazma ("klinik önemi açık olmamakla beraber, ... faydalı olabilir"; eylem fiili yok). Minor, koordinatör kararı.
5. okzaliplatin nefrotoksik ilaçlar: (b) yazma (D19; kuramsal, çalışma yok).
6. okzaliplatin 5-FU: (b) yazma (endikasyon eşi; diğer eşler de yazılmadı).

Okuyucuların hiç UÇ yazmadığı ama burada işaretlenenler: azitromisin antasit CI (Important), venlafaksin çift kayıt (Important), meloksikam CI sınır eylemi (UÇ-5 ile örtüşür).
