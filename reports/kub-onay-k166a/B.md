# K166a ön-dolum onay kararları: B grubu (paket 17..33, 17 belge)

Karar yolu K148, K153, K162, K166. Kurallar `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21) ve `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164'tür. Biçim emsali `reports/kub-onay-k162/B.md`.
Girdiler: `review-B.md` (sonnet inceleme: 2 Important, 16 Minor), `okuyucu-2.md` (UÇ-2 famotidin), `okuyucu-3.md` (paket 18..25, UÇ 1-6), `okuyucu-4.md` (paket 26..33, UÇ 1-5).
Karar türleri:
- **ONAY**: taslak kalır, bulgu reddedildi.
- **DÜZELT**: taslak kurala göre değiştirildi.
- **UÇ**: kurallar çözmüyor, madde yazara gider; taslakta güvenli seçenek bırakıldı.

Her madde için KÜB metni (`text_path`) okundu. 17 belgenin hepsinde ikinci tarama yapıldı:
- `interactions` kaynağında §4.2 var mı;
- §4.4'teki çiftlerde K156-2 (hasta grubu ya da risk listesi) ihlali var mı;
- parantez içi kısaltma ayrı partner olarak yazılmış mı (K156-6).

Taramada 3 ek DÜZELT çıktı: empagliflozin ve lurasidon §4.2 kaynakları, lurasidon SSRI/SNRI kısaltmaları.

## Ortak kararlar

Bu ilkeler birden çok belgeye uygulandı.

- **(a) §4.2 etkileşim kaynağı değildir.** Kılavuz §4 `interactions` için §4.5'i, ayrıca §4.3 ve §4.4'teki ilaç-ilaç çiftlerini sayar; §4.2'yi saymaz (K162 B karboplatin emsali). Aynı çift §4.3-4.5'te de geçiyorsa satır oraya taşınır ve adı taşınan cümlenin yazımıyla yazılır (K157-2). Uygulama: empagliflozin ve lurasidon DÜZELT; karvedilol UÇ-6 ve erlotinib UÇ-5 ONAY.
- **(b) İç içe böbrek eşiklerinde örtüşen aralık ağır eylemi alır.** Aynı ölçüde aralıklar örtüşmez (K141-11). Kılavuzdaki örnekte de ("ALT [3,5) WARN, [5,null) CI") örtüşen dar aralık ağır eylemi alıyor; eylem sırası K37'dir. Dar aralıkta hafif eylem varsa (WARN, "başlanması önerilmez") ayrı bant olmaz, notta kalır. Uygulama: empagliflozin UÇ-3 ve lurasidon UÇ-4, ikisi de ONAY (a).
- **(c) Parantez içi kısaltma eş addır.** "Selektif Serotonin Geri-Alım İnhibitörleri (SSRI)" tek partnerdir. Belgede ilk geçen ad kalır, kısaltma nota düşer (K156-6). Onaylı tabanda bu türden çift satır yok. Uygulama: fentanil ve lurasidon DÜZELT.
- **(d) `normal_max_mg_per_day` için iki dal var.** İkisi de K156-8 metninin harfiyen uygulamasıdır.
  - *Belgede açık üst sınır varsa* ("maksimum", "aşmamalı" ya da K157-3'teki seftriakson "4 g'a çıkabilir" gibi bir artış tavanı) en yüksek erişkin değer yazılır. Endikasyon, kilo ya da süre koşulu nota düşer. Uygulama: perindopril 8 ("8 mg’a yükseltilebilir"), erlotinib 300 ("tolere edilebilen maksimum").
  - *Açık üst sınır yoksa* K140-2 geçerlidir. Endikasyon içindeki aralıkta üst uç alınır, ama kılavuz §4 açıkça şunu der: "birden çok endikasyonda farklıysa yazma, not düş". K156-8'deki "endikasyon koşulu nota" ifadesi yalnız ilk dala aittir. Uygulama: ornidazol ve famotidin null kalır (K162 B esomeprazol emsali).
- **(e) Niteleyicisi bölünen sınıf adı kurulmaz.** "QT aralığını uzatan ... (örn. ...) antipsikotikler" sınıfı yalın "antipsikotikler" olarak yazılamaz, çünkü bütün sınıfa genişler (K142-16, K147-3; K153 B'deki "zayıf CYP3A4 inhibitörleri" emsali). Belgede bitişik geçen nitelikli ad ise aynen yazılır ("bazı antihistaminikler"; K162 A notu). Uygulama: lidokain DÜZELT (silme), vorikonazol DÜZELT (ekleme).
- **(f) Risk ve hasta grubu listesindeki ilaç çift değildir; alkol de buna dahildir.** K156-1 yalnız K35'teki gıda dışlamasını kaldırır. §4.4 risk faktörü cümlesindeki alkolü çifte çevirmez (K141-10, K156-2; K153 A dapagliflozin, K153 B atorvastatin emsalleri). Uygulama: nateglinid alkol ve lurasidon §4.4 QT maddesi DÜZELT.

## famotidin_92ebd091be89b525

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-2 UÇ-2, review | interactions PK satırları (atazanavir, itrakonazol, Rilpivirin, Siyanokobalamin, Tirozin kinaz inhibitörleri, ulipristal, kalsiyum karbonat) | WARN → **ONAY** | — | §4.5 s.4'teki "Klinik önemi olan bir ilaç etkileşimi saptanmamıştır." bölüm açılışıdır. K142-14 dışlaması "aynı pasajda" geçen ifade içindir; aşağıdaki ayrı paragraflar aynı pasaj değildir. İtrakonazol paragrafı (s.5) klinik sonuç da bildiriyor: "antifungal etkililikte azalmaya yol açabilir". PK satırları K140-6 gereği WARN kalır. |
| 2 | review notu | normal_max_mg_per_day | null → **ONAY** | — | Açık maksimum yok (Ortak d). Endikasyona göre 40 ve 20 mg; GÖRH "günde iki defa 20 mg ya da 40 mg" ve ZES "6 saatte bir 20 mg" hesap ister (K140-2). "800 mg’dan yüksek dozların uzun süre kullanımına yönelik bilgi mevcut değildir" maksimum ifadesi değildir. Hangi dal seçilse de 40 yazılamaz, çünkü GÖRH 2×40 bunu aşar. |

İkinci tarama: bulgu yok.

## lidokain_e1cbec4b815b4f6e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[83] antipsikotikler | WARN → **DÜZELT** | satır silindi; [84..98] → [83..97] | s.9: "QT aralığını uzatan veya uzatabilen (örn. pimozid, sertindol, olanzapin, ketiapin, zotepin) antipsikotikler". Nitelikli sınıf adı bitişik geçmiyor; yalın ad bütün antipsikotiklere genişler (Ortak e). Örnek etkenler WARN kaldı. |

İkinci tarama: bulgu yok. Simetidin ve propranolol DOSE_LIMIT (K155-1); beta-bloker WARN (K156-3); sulpirid WARN (K156-4).

## sefuroksim-aksetil_8f29688bf07a209b

Review ve okuyucu bulgusu yok; §4.2-4.6 tarandı, bulgu yok.
- Mükerrer değildir, saklandı. Tabandaki `rules/kub/onayli/sefuroksim.json` ve K162'deki `sefuroksim-sodyum` IV ürünün KÜB'üdür; bu belge oral aksetil formunun ayrı KÜB'üdür.

## sitalopram_6d04a9322c9a90b0

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[56] "başlıca bu enzim tarafından başlıca metabolize edilen tıbbi ürünler" | DOSE_LIMIT → **ONAY** | — | s.9 ad belgede aynen geçiyor. K142-16 adı belgenin ifadesiyle ister; çözüm sınıf → etken tablosunun işidir (K138). Bağlamsız ad için silme kuralı yok. Cümlenin eylemi "Dozaj ayarlaması gerekli olabilir" (K155-1). |
| 2 | okuyucu-3 UÇ-1 | interactions[1] selejilin | WARN → **UÇ** (G1) | — | Etkene özgü iki hüküm de doz koşullu: §4.3 s.3 "günde 10 mg üzeri selejilin" ve §4.5 s.7'deki kendi alt başlığı "günde 10 mg’dan yüksek dozlarda ... kontrendikedir" (K156-4 ve K157-1'e göre WARN). Öte yandan §4.5 s.7 "Kontrendike kombinasyonlar / MAO inhibitörleri" maddesindeki eylemsiz rapor cümlesi selejilini MAOI örneği olarak sayıyor. Başlığın eylemi CI'dır (K155-2, K140-3) ve K141-12 ağır olanı tutar. Hangi kuralın öncelikli olduğu yazılı değil. K162 A'daki essitalopram emsali (no 19) bunu çözmez: orada koşulsuz hüküm etkenin kendi §4.3 cümlesindeydi. |
| 3 | okuyucu-3 UÇ-2 | interactions[2] linezolid | WARN → **UÇ** (G1) | — | Aynı yapı: §4.3 s.3 "Kan basıncının yakından gözlenmesi ve izlenmesi için yeterli imkânın olmadığı durumlarda ... kontrendikedir" koşul ve kaçış içerir (K157-1). §4.5 s.7'de ise başlıktan CI gelir. |

İkinci tarama: bulgu yok. Moklobemid CI'dır; ayrıca §4.3'teki koşulsuz "bir MAOI ile beraber kullanılmamalıdır" kapsamındadır. Bantlar [null,20) WARN ve [30,90) NO_ISSUE; [20,30) boşluğu notta (K143 sayısal öncelik).

## ursodeoksikolik-asit_2783a5a59706376f

Review ve okuyucu bulgusu yok; §4.2-4.6 tarandı, bulgu yok. Hormonal kontraseptif satırı §4.4'te safra taşı eritme endikasyonuyla nitelenmiş ve WARN (K156-4).

## empagli-flozi-n_c206545b42c0eeb8

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[6] "Renal fonksiyonlar üzerinde negatif etkisi olabilecek ilaçlar" | WARN → **ONAY** | — | §4.4 s.4'teki "Renal fonksiyonların izlenmesi" maddesi bir ilaç-ilaç çifti ve izlem eylemi taşır (K140-4). Hasta grubu listesi değildir (K156-2). Etkiyle tanımlı sınıf adları tabanda kabul görüyor (ör. sitalopram'da "Nöbet eşiğini düşürme etkisi olan ilaçlar"). |
| 2 | okuyucu-3 UÇ-3 | bands | [null,60) DOSE_LIMIT 10 → **ONAY** | — | Ortak (b). <20 aralığı "başlanması önerilmez" (WARN) ile <60 aralığı DOSE_LIMIT 10 örtüşüyor; tek eylem kalır ve ağır olan DOSE_LIMIT'tir. Not güncellendi. |
| 3 | ikinci tarama | interactions[0] sülfonilüre, [1] insülin (KÜB §4.2, s.1) | → **DÜZELT** | `sülfonilüreler` ve `İnsülin`, DOSE_LIMIT, KÜB §4.5, s.5 | Ortak (a). §4.5 s.5'te şu cümle var: "İnsülin ve sülfonilüreler gibi insülin salgılatıcılar ... insülin veya insülin salgılatıcıların daha düşük dozda kullanılması gerekebilir" (K155-1, K140-3). Eylem değişmedi. |

## fentanil_1eac2f856311bd8e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[3] SSRI, [5] SNRI | ayrı partner → **DÜZELT** | iki satır silindi; indeksler kaydı | Ortak (c). s.9: "Selektif Serotonin Geri-Alım İnhibitörleri (SSRI) ve Serotonin Norepinefrin Geri-Alım İnhibitörleri (SNRI)". |
| 2 | review Minor, okuyucu-3 UÇ-5 | interactions Opioid premedikasyon, barbitüratlar, nöroleptikler, genel anestetikler, gabapentinoidler, gabapentin, pregabalin, alkol (yeni [6]-[13]) | WARN → **DÜZELT** | DOSE_LIMIT | s.8'deki liste "ve diğer non-selektif merkezi sinir sistemi (MSS) depresanlarının (örn. alkol)" diye kapanıyor. Belgenin kendi ifadesiyle listedeki ilaçlar MSS depresanıdır, alkol de sınıfın "örn." adıdır. Sınıf DOSE_LIMIT'tir: s.9 "diğer merkezi sinir sistemi depresanı ilaçların dozu azaltılmalıdır" ve hemen ardındaki "Hastalar diğer MSS depresanlarını aldıklarında ihtiyaç duyulan TALİNAT dozu normalden az olacaktır" (K155-1). Üyeler sınıfın eylemini alır (K140-3, K142-13); aynı partnerde ağır eylem kalır (K141-12). Benzodiazepinler zaten DOSE_LIMIT'ti. Alıntı adın geçtiği s.8 cümlesidir (K140-3 "adın geçtiği alıntı"). |

İkinci tarama: bulgu yok. Gebelik WARN: §4.3'teki doğum anı maddesi zamanla daraltılmış (K156-4, K156-11).

## karvedilol_a9def1acc5e4874c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[20] "antihipertansif etkili", [21] "1 reseptör antagonistleri" | WARN → **ONAY** | — | s.7: "antihipertansif etkili (örn. 1 reseptör antagonistleri), ya da ... ilaçların". Kırpılan ad ve OCR kaybı ("α1") düzeltilmez (K142-16, K147-3: "bölünen ve kırpılan adlar" altında onaylandı; K158 belgede doğrusu yok). |
| 2 | okuyucu-3 UÇ-6 | diüretikler, ADE inhibitörleri, dijital (§4.2) | yazılmadı → **ONAY** | — | Ortak (a): §4.2'deki kalp yetmezliği titrasyonu etkileşim kaynağı değildir. §4.4 s.3 "diüretikler artırılmalı" cümlesi kalp yetmezliği kötüleşmesi koşuluna bağlıdır (K156-2). Dijital §4.4 ve §4.5'ten WARN. |

## lurasidon_216c41fbd30f35d7

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[39] "QT aralığını uzattığı düşünülen diğer tıbbi ürünler" (KÜB §4.4, s.6) | → **DÜZELT** | `QT aralığını uzattığı bilinen tıbbi ilaçlar`, WARN, KÜB §4.5, s.21 | §4.4 cümlesinde ilaç maddesi kardiyovasküler hastalık, QT aile öyküsü ve hipokalemi ile aynı hasta grubu listesinde (K156-2). §4.5 s.21: "QT aralığını uzattığı bilinen tıbbi ilaçlar; örneğin, ... dikkat edilmesi tavsiye edilir" (ad için K157-2). |
| 2 | okuyucu-3 UÇ-4 | bands[0] | [null,50) DOSE_LIMIT 80 → **ONAY** | — | Ortak (b). Son evre "ağır basmadıkça ... kullanılmamalıdır" (WARN) <15 aralığında DOSE_LIMIT 80 ile örtüşüyor; ağır olan kalır. Empagliflozinle aynı karar. |
| 3 | ikinci tarama | interactions[22] orta dereceli CYP3A4 inhibitörleri, [23] Hafif ve orta şiddette CYP3A4 indükleyicileri (KÜB §4.2, s.2) | → **DÜZELT** | `orta CYP3A4 inhibitörleri` ve `hafif veya orta CYP3A4 indükleyicileri`, DOSE_LIMIT, KÜB §4.5, s.22 | Ortak (a). §4.5 s.22: "Lurasidon dozu, orta CYP3A4 inhibitörleri ile birlikte kullanıldığında başlangıç seviyesinin yarısına düşürülmelidir." ve "... lurasidon etkinliğinin dikkatle izlenmesi gerekmektedir ve doz ayarlaması gerekebilir" (K155-1). Eylem değişmedi; §4.2 adları nota. |
| 4 | ikinci tarama | interactions[55] SSRI'lar, [57] SNRI'ler | ayrı partner → **DÜZELT** | iki satır silindi; indeksler kaydı | Ortak (c). §4.4 s.18: "seçici serotonin geri alım inhibitörleri (SSRI'lar), serotonin norepinefrin geri alım inhibitörleri (SNRI'ler)". |

## nateglinid_8e3c072791454c74

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[0] alkol | WARN → **DÜZELT** | satır silindi; indeksler kaydı | Ortak (f). Alkol yalnız §4.4 s.3'teki risk faktörü cümlesinde geçiyor: "Zorlu fiziksel egzersiz veya alkol alınması, tip 2 diyabetlilerdeki hipoglisemi riskini artıran faktörlerdir". §4.5'te alkol yok. |
| 2 | review Minor | interactions[8] "Glukoz metabolizmasını etkileyen çok sayıda ilaç" | WARN → **ONAY** | — | s.4: "... etkileşim olasılığı, doktor tarafından göz önünde bulundurulmalıdır". Ad belgede aynen geçiyor ve eylem fiili var (K142-16). Silme kuralı yok. |

İkinci tarama: bulgu yok. Gebelik CI (§4.3, K156-11; çelişki `conflicts`'ta). `normal_max` null ("günde üç kez ... 180 mg" hesap ister; K162 A emsali "günde iki defa 6 mg").

## teikoplanin_32133eade93314ad

Review ve okuyucu bulgusu yok; §4.2-4.6 tarandı, bulgu yok.

## vorikonazol_70b1e13b16eebc80

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu-4 UÇ-1 | interactions "bazı antihistaminikler" | yazılmadı → **DÜZELT** | eklendi [92]: CONTRAINDICATED, KÜB §4.5, s.12 | s.12: "maddelerin (bazı antihistaminikler, kinidin, sisaprid, pimozid ve ivabradin) ... birlikte kullanılması kontrendikedir". Parantez listesindeki her ad ayrı partnerdir (K140-3, K142-13); ad "bazı" niteleyicisiyle yazıldı (Ortak e). Sitalopram ve essitalopram (K162) aynı adı CI yazdı. Hangi antihistaminiklerin kapsandığını sınıf → etken tablosu çözer (K35). Ekleme listenin sonuna yapıldı, indeks kaymadı. |
| 2 | review Minor | interactions[25] rifabutin DOSE_LIMIT, [28] flukloksasilin DOSE_LIMIT, [24] fenitoin WARN | → **ONAY** | — | Üç satır dilbilgisi açısından farklıdır. Rifabutin (s.14): "kaçınılmalıdır" cümlesinden ayrı bir ana cümle var, "Vorikonazolün idame dozu ... çıkarılabilir" (K155-1). Flukloksasilin (s.13): ana yan cümle "vorikonazol dozunun arttırılması gerekebilir" (K155-1). Fenitoin (s.14 ve §4.4): doz koşul ekinde ("... çıkarılırsa fenitoin ... uygulanabilir"), ana fiil izin veriyor (K156-3), bu yüzden WARN. K155-1 kimin dozu olduğunu ayırmaz; efavirenz ve lurasidon CYP3A4 satırlarında da etkenin kendi dozu DOSE_LIMIT veriyor. |
| 3 | review Minor | interactions[90] Fotosensitize edici ajanlar | WARN → **ONAY** | — | §4.4 s.7'deki ilaç-ilaç çifti (K140-4) eylemsiz risk artışı bildiriyor, bu yüzden WARN. Sınıf ve örnek ayrı partnerdir (K140-3). Etkiyle tanımlı ad için silme kuralı yok. |

İkinci tarama: bulgu yok. §4.3 CI listesi tam; doz ya da zamanla nitelenmiş CI'lar (venetoklaks, efavirenz, ritonavir) WARN'a iniyor ama daha ağır olan DOSE_LIMIT ya da WARN satırı korunuyor (K156-4).

## etofenamat_096415b14d6771fb

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[16] Kortikoidler / [7] Oral kortikosteroidler | iki partner → **ONAY** | — | "Oral kortikosteroidler" uygulama yoluyla daraltılmış bir alt kümedir, eş ad değildir. "Sınıf ile üyesi ayrı partnerdir" (K141-12); K162 B flurbiprofen emsali: "oral antikoagülanlar" ile "antikoagülanlar" ayrı tutuldu. |

İkinci tarama: bulgu yok. §4.3'teki derecesiz "böbrek fonksiyonu bozukluğu" kontrendikasyonu için bant yazılmaz (kılavuz §4 bands, §5).

## ornidazol_2be69512ed4f6a14

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | normal_max_mg_per_day | null → **ONAY** (review reddedildi) | — | Ortak (d), ikinci dal. Belgede "maksimum/aşmamalı" ya da artış tavanı yok; yalnız endikasyon başına aralık ve tek değer var. Erişkinde amebiasis "Günde 1 ila 1,5 g", anaerobik "1 g/gün ila 1,5 g/gün", giardiasis "Günde 1 g", trikomoniasis 5 gün 1 g ya da tek doz 1,5 g; profilakside 12 saatte bir 0,5 g hesap ister. K156-8 açık maksimum yoksa K140-2'ye gönderir. K140-2 endikasyon içindeki aralıkta üst ucu verir; kılavuz §4 ise "birden çok endikasyonda farklıysa yazma" der. Review'un dayandığı "endikasyon koşulu nota" K156-8'in açık maksimum dalına aittir. K162 B esomeprazol emsali. Not güncellendi. |

İkinci tarama: bulgu yok. Alkol CI (zaman penceresi yasağı uzatıyor, K157-1).

## perindopril_2606d2dc403cfb1b

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | normal_max_mg_per_day | null → **DÜZELT** | 8; alıntı §4.2 s.2 "Başlangıç tedavisinin ilk ayından sonra doz, günde tek seferde 8 mg’a yükseltilebilir." | Ortak (d), birinci dal. "8 mg’a yükseltilebilir" bir erişkin artış tavanıdır: K157-3'te seftriakson "4 g'a çıkabilir" → 4000, K162 A'da pantoprazol "40 mg'a çıkartılır" → 40. Stabil KAH'ta "günde bir defa 8 mg’a çıkarılmalıdır" aynı değer. Kalp yetmezliğindeki 4 mg nota (K156-8). Tablo 1'deki "ClCR ≥ 60 → 4 mg/gün" böbrek tablosunun normal satırıdır (K155-3), üst sınır değildir; notta yazılı. |
| 2 | review Minor | bands[0] [null,16), bands[1] [16,31) | → **ONAY** (review reddedildi) | — | Kılavuz §4 bands (K140-7): ">a tamsayı ölçüde lower = a+1, komşu '<a' bandı [null, a+1) olur". "15 < ClCR < 30" alt ucu 16 olduğu için komşu "ClCR < 15" bandı [null,16) olur. "30 < ClCR < 60" alt ucu 31 olduğu için "15 < ClCR < 30" bandı [16,31) olur. Review'un önerdiği 15/30 üst uçları bu kuralla çelişir ve 15 ile 30 değerlerini kuralsız bırakır. Görevdeki "kurala göre düzelt" yönergesi bu kuralla 16/31'i veriyor. |
| 3 | review Minor | interactions[35] potasyum tutucu özelliği olmayan diüretikler | DOSE_LIMIT → **ONAY** | — | s.10: "ADE inhibitörü, ilişkili potasyum tutucu özelliği olmayan diüretiğin dozu azaltıldıktan sonra, çok düşük bir dozda başlatılmalıdır". Ana yönerge çiftin iki ilacının dozuna ilişkin (K155-1). K156-4 yalnız yasakları kapsar; bu cümle yasak değil. |
| 4 | review Minor | interactions[3] ADE inhibitörleri | WARN → **ONAY** | — | s.8'deki hiperkalemi listesi belgenin kendi ifadesidir ve ardından "SERPERİL’in yukarıda belirtilen ilaçlarla kombinasyonu önerilmez" gelir. İkinci bir ADE inhibitörüyle birlikte kullanım gerçek bir çifttir (K142-16). |

## salbutamol_8079d0d6f3b2782c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-2 | pregnancy | WARN → **ONAY** | — | §4.3 s.2'deki "... erken doğum tehdidini veya düşük tehdini gidermek için kullanılmamalıdır" amaçla daraltılmış bir endikasyon yasağıdır. Gebelik hükmü sayılsa bile K156-4 ve K157-1 gereği WARN olur; K156-11 sonucu değişmez. §4.6 "gerekli olmadıkça ... kullanılmamalıdır" da WARN. |

## erlotinib_01b6de8be238c23c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-3 | normal_max_mg_per_day | 300 → **ONAY** | — | s.2: "tolere edilebilen maksimum ETİNİB dozu 300 mg’dır". K156-8 harfiyen uygulanır: "maksimum" ile verilen en yüksek erişkin değer yazılır, sigara koşulu nota. |
| 2 | okuyucu-4 UÇ-4 | measure | GFR → **ONAY** | — | Sözel derece cümlelerinde ölçü adı yok. Aynı paragraftaki "serum kreatinin ... > 1.5 x normal üst sınır" ÜSN katıdır ve derecenin ölçüsü değildir (K141-9). KDIGO bant sınırları mL/dk'dır (kılavuz §4 birim satırı), SCr bu sınırları taşıyamaz. Bu yüzden D20 ve K143 gereği "ölçü adı yoksa GFR". |
| 3 | okuyucu-4 UÇ-5 | "CYP3A4 substratları ve düzenleyicileri" (§4.2) | yazılmadı → **ONAY** | — | Ortak (a). §4.5 s.6 ayrıca substratlar için "anlamlı etkileşimlerin olması pek mümkün değildir" diyor (K142-14). İnhibitör ve indükleyici satırları §4.5'ten ayrı yazıldı. |

## UÇ listesi (yazara)

- **G1 · sitalopram_6d04a9322c9a90b0 · interactions[1] selejilin ve [2] linezolid.** Soru: etkenin kendi koşullu hükmü mü geçerli, sınıf başlığından gelen koşulsuz hüküm mü?
  - a) WARN (taslakta): §4.3'teki ve etkenin kendi §4.5 alt başlığındaki hükümler doz ya da izlem koşullu (K156-4, K157-1). §4.5 s.7'deki geçiş eylemsiz bir rapor cümlesidir ve "(bkz. bölüm 4.3)" ile koşullu hükme döner.
  - b) CONTRAINDICATED: "Kontrendike kombinasyonlar / MAO inhibitörleri" başlığının eylemi örnek olarak sayılan iki etkene geçer (K155-2, K140-3); K141-12 ağır olanı tutar.
  - Önerim (a). Belge selejilin için "günde 10 mg ... klinik olarak belirgin etkileşimler gözlenmemiştir" diyor; (b) bu dozu da yasaklamış olur. Bilgi: "MAOI" sınıf satırı CI'dır; sınıf → etken tablosu iki etkeni MAOI'ye bağlarsa CI zaten oradan gelir.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| famotidin | 2 | 0 | 0 |
| lidokain | 0 | 1 | 0 |
| sefuroksim-aksetil | 0 | 0 | 0 |
| sitalopram | 1 | 0 | 2 |
| ursodeoksikolik asit | 0 | 0 | 0 |
| empagliflozin | 2 | 1 | 0 |
| fentanil | 0 | 2 | 0 |
| karvedilol | 2 | 0 | 0 |
| lurasidon | 1 | 3 | 0 |
| nateglinid | 1 | 1 | 0 |
| teikoplanin | 0 | 0 | 0 |
| vorikonazol | 2 | 1 | 0 |
| etofenamat | 1 | 0 | 0 |
| ornidazol | 1 | 0 | 0 |
| perindopril | 3 | 1 | 0 |
| salbutamol | 1 | 0 | 0 |
| erlotinib | 3 | 0 | 0 |
| **toplam (32 madde)** | **20** | **10** | **2** (tek soru, G1) |

Değişen dosyalar (`rules/kub/on_dolum_k166a/`):
- Değer değişti (`.json` ve `.notes.json`): lidokain, empagliflozin, fentanil, lurasidon, nateglinid, vorikonazol, perindopril.
- Yalnız not dosyası değişti; UÇ işaretleri karar gerekçesiyle değiştirildi: famotidin, sitalopram (UÇ G1 işareti), karvedilol, ornidazol, salbutamol, erlotinib.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166a/_packets.json` çıkış 0 verdi. Her belgede şemadan geçen 1/1, eksik taslak 0, alıntısı eksik ya da yanlış alan 0, metinde bulunmayan alıntı 0. Ek betik denetimi:
- `interactions[].source` ile `field_sources` bölüm ve sayfası tutarlı.
- Belge içinde yinelenen partner adı yok.
- Not dosyalarında aralık dışı indeks yok.

Yazara bilgi (karar dışı):
- Fentanil (DÜZELT 2): yeni DOSE_LIMIT satırlarının alıntısı adın geçtiği s.8 cümlesidir ve tek başına yalnız eylemsiz riski gösterir. Doz cümlesi s.9'da başlıyor; sayfa sınırı yüzünden iki cümle tek alıntıda birleştirilemedi. K140-3'teki "adın geçtiği alıntı" seçeneğine dayanıldı.
- Perindopril (DÜZELT 1): `normal_max` 8 ile Tablo 1'deki "ClCR ≥ 60 → 4 mg/gün" satırı birlikte okunmalı. Tablonun normal satırı bant yazılmaz; ayrım notta.
