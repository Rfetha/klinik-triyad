# K153 ön-dolum onay kararları — A grubu (12 belge)

Karar ajanı: opus-karar-A (K148 yolu; K139, K153, K154, K155). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md`.
Girdiler: review A (`review-A.md`), okuyucu uç durumları (`okuyucu-uc-durumlar.md`, opus-1 ve opus-2 bölümleri, REVIEW İŞARETİ satırları).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kılavuz kuralıyla değiştirildi) · **UÇ** (kılavuz iki yönü de destekliyor ya da yeni kural gerekiyor; değer değişmedi, yazara sorulur).
Doğrulama: 12 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0 (şema 1/1, alıntısı eksik/yanlış 0, metinde bulunmayan alıntı 0).

## dapagliflozin_f0216f02c8367492

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review I-1, okuyucu opus-1 #1 | bands / measure | `[]` / null → **UÇ** | — | s.2 §4.2 "tüm endikasyonlarda GFR < 25 mL/dak olan hastalarda dapagliflozin tedavisine başlanması önerilmez." Kılavuz §4.0: "önerilmez → WARN" ve "sınırlı deneyim" gerekçe (K149-2) bandı destekliyor; aynı satır "başlangıç / kür öncesi eşikleri ... bant ya da lab olmaz (K142-15)" bandı dışlıyor. Cümle tam olarak bir başlangıç eşiği; iki kural çatışıyor. Bant yazılırsa sınır `[null, 25)`. |
| 2 | review I-2 | notes (bands, rule_no 0) | "[null, 26) WARN bandı eklenebilir" → **DÜZELT** | "[null, 25) ..." | Kılavuz §4 bands: "<a" için `upper: a`; a+1 yalnız ">a" için (K140-7). "GFR < 25" → upper 25. Yalnız not metni değişti. |
| 3 | okuyucu opus-1 #2 | pregnancy | WARN → **UÇ** | — | s.7 "Bu nedenle gebeliğin ikinci ve üçüncü trimesterlerinde dapagliflozinin kullanılması önerilmemektedir." (WARN) ve s.7 "Gebelik saptandığında dapagliflozin tedavisi durdurulmalıdır." §4.0'da "durdurulmalı" yalnız sayısal eşikle CONTRAINDICATED; eşiksiz "durdurulmalı" tabloda yok. En ağır trimester kuralı (K133) "durdurulmalı"yı eşleyemiyor; yeni kural gerekir. |
| 4 | okuyucu opus-1 #3 | interactions[3]-[5] | DOSE_LIMIT → **ONAY** | — | s.5 "insülin veya insülin salgılatıcı ilacın daha düşük dozunun kullanılması gerekebilir". K155-1: koşullu doz azaltımı ("gerekebilir") → DOSE_LIMIT. |

## levofloksasin_f59e79bfe537a46b

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-1 #5 | interactions[4]-[6] (renal tübüler sekresyonu azaltan ilaçlar, probenesid, simetidin) | WARN → **UÇ** | — | s.9 "özellikle böbrek yetmezliği olan hastalarda dikkatli olunmalıdır." ile aynı pasajda s.9 "kinetik farklılıkların, klinik açıdan anlamlılık taşıması ihtimali yoktur." T3 satırı "dikkat → WARN" yazmayı, "Yazılmaz: metin ... 'klinik önem taşımaz' diyorsa" (K142-14) yazmamayı destekliyor; kılavuz hangisinin öncelikli olduğunu söylemiyor. |
| 2 | review M-2 | interactions (bağırsak hareketlerini engelleyen ilaçlar) | yazılmadı → **ONAY** | — | s.5 "Eğer psödomembranöz enterokolitten şüpheleniliyorsa ... Bu klinik durumda, bağırsak hareketlerini engelleyen ilaçlar kontrendikedir." Kolit yönetimine ait hasta durumu cümlesi; kılavuz §4 interactions: "Hasta durumu cümleleri ... çift sayılmaz" (K140-4). |
| 3 | okuyucu opus-1 #4 | bands[0]-[2] | WARN → **ONAY** | — | s.3 "50-20 mL/dakika ... 125 mg/24 saat ... 250 mg/24 saat ... 250 mg/12 saat": bant başına üç rejim, tek günlük mg yok, "mg/12 saat" toplamı hesap ister. §2 hesap yasağı; §4 bands "sayı belgede günlük mg olarak yoksa ... WARN yap". |
| 4 | okuyucu opus-1 #6 | interactions[15] kortikosteroidler | WARN → **ONAY** | — | s.4 "Bu nedenle eş zamanlı kortikosteroid kullanımından kaçınılmalıdır." → §4.0 "kaçınılmalıdır → WARN". "Tendinopati belirtileri oluşursa kortikosteroidler kullanılmamalıdır" koşullu; CONTRAINDICATED yalnız koşulsuz "kullanılmamalıdır". |

## verapamil_4c363844b1cebe7f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-1 #7 | interactions (PK tablosu sınıf başlıkları) | yazılmadı → **ONAY** | — | s.5-7 tablo başlıkları ("Alfa blokerler", "Antiinfektifler", "Azol grubu antifungaller"...) sınıf için eylem ya da PK bildirmiyor; PK değişikliği satırdaki etkenlere ait (K140-6). K140-3 sınıf satırını yalnız sınıfın kendisi bir etkileşim cümlesinde geçip "ör./gibi/parantez" ile örneklendiğinde ister; gruplama başlığı bu değil. |
| 2 | okuyucu opus-1 #8 | interactions[0] intravenöz beta-bloker (CI) + [5] beta-reseptör blokerleri (WARN) | → **ONAY** | — | s.3 §4.3 "Eş zamanlı intravenöz beta-bloker kullanan hastalar (yoğun bakım servisleri hariç ..." → CONTRAINDICATED; s.4 §4.4 oral sınıf "dikkat" → WARN. Belgede iki ayrı ad; K141-12 her satır kendi cümlesinin eylemini alır. Yol ayrımı araç düzeyinde bir konu, not mevcut. |
| 3 | okuyucu opus-1 #9 | normal_max_mg_per_day | 480 → **ONAY** | — | s.1 "Günlük doz, uzun dönemde 480 mg’ı aşmamalıdır ama kısa dönem için daha yüksek dozlar kullanılabilir." §4 normal_max: "Maksimum / geçmemelidir" yazılır. Kısa dönem istisnası notta. |
| 4 | okuyucu opus-1 #10a | interactions (Etanol / Alkol) | yazılmadı → **UÇ** | — | s.9 "Etanol (Alkol) Etanol yıkımında gecikme ve etanol plazma seviyesinde artışla birlikte alkolün etkisinde de artış görülebilir." PK bildirimi olarak WARN (K140-6) olurdu; kılavuz yalnız "Gıda ve bitkisel ürün etkileşimleri yazılmaz (K35)" diyor, alkolün bu kapsamda olup olmadığını söylemiyor. |
| 5 | okuyucu opus-1 #10b | interactions (antiadrenerjik etkin maddeler) | yazılmadı → **UÇ** | — | s.9 "İntravenöz verapamil ile antiadrenerjik etkin maddelerin eşzamanlı uygulanması kan basıncında aşırı düşme meydana gelmesine neden olabilir." T3 "etkisi artabilir → WARN" yazmayı destekliyor; ürün oral SR ve cümle i.v. verapamile ait. Kılavuzda uygulama yoluna bağlı cümle kuralı yok. |

## metformin_342ded9d0e221b1e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-1 #13 | interactions[12] iyotlu kontrast maddeler | WARN → **UÇ** (yalnız not metni düzeltildi) | — | s.5 "Önerilmeyen kombinasyonlar:" başlığı altında "Görüntüleme prosedürünün öncesinde veya uygulama sırasında metformin kullanımı kesilmelidir ve ancak 48 saat sonra ... yeniden başlanmalıdır". K155-2: maddenin kendi fiili ("kesilmelidir") olduğundan başlığın WARN'ı doğrudan geçmez; "geçici kes" K131'de eşlenmiyor (K142-15 yalnız bant/lab için not der); "birlikte kullanılmamalı" okunursa CONTRAINDICATED. Not, K155-2'yi yanlış aktarıyordu; düzeltildi, değer bekliyor. |
| 2 | review M-2, okuyucu opus-1 #15 | interactions (Alkol) | yazılmadı → **UÇ** | — | s.5 "Önerilmeyen kombinasyonlar: Alkol: Alkol intoksikasyonunda ... laktik asidoz riski artar". Başlık WARN verir (K155-2); alkolün K35 gıda/madde kapsamı kılavuzda tanımlı değil (verapamil #4 ile aynı soru). |
| 3 | okuyucu opus-1 #11 | bands (60-89) | bant yok → **ONAY** | — | s.2 tablo "60- 89 3.000 mg ... doz azaltımı düşünülebilir". 3000 mg normal maksimumla aynı (olağan doz); K155-3: normal satır bant yazılmaz, NO_ISSUE yalnız açık "doz ayarı gerekmez" ifadesine verilir. |
| 4 | okuyucu opus-1 #12 | pregnancy | null → **ONAY** | — | s.7 "Klinik olarak ihtiyaç duyulursa, gebelik sırasında ... metformin kullanımı düşünülebilir." Sınırlayıcı fiil yok, yalnız izin veriyor; §4 pregnancy: "Bölüm yalnız izin veriyorsa ... ve sınırlayıcı hüküm yoksa null" (K140-8). WARN satırındaki ifadelerin hepsi sınırlayıcı ("sadece", "açıkça", "verilmemelidir"). |
| 5 | okuyucu opus-1 #14 | interactions[16]-[29] OKT partnerleri | DOSE_LIMIT → **ONAY** | — | s.6 "OKT inhibitörleri/indükleyicileri metforminin etkililiğini değiştirebileceğinden, gerekirse metformin dozunun ayarlanması düşünülebilir." K155-1: "düşünülebilir" doz ayarı → DOSE_LIMIT. |

## kolekalsiferol_676c49327fedbc73

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-1 #17 | hypersensitivity | ["D vitamini"] → **DÜZELT** | ["D vitamini", "kalsiyum"]; `hypersensitivity[1]` alıntı s.3 §4.3 "hastalarda ve kalsiyum hipersensivitesinde de kontrendikedir." | §4.3 kontrendikasyon listesinde madde adı verilen aşırı duyarlılık. Kılavuz §4 hypersensitivity: "§4.3'te kontrendikasyon olarak sayılan aşırı duyarlılık maddeleri: etken madde adı ..., belgenin kendi ifadesiyle". Kılavuz aşırı duyarlılığı alerji ve klinik durum diye ayırmıyor. Not güncellendi. |
| 2 | review M-2, okuyucu opus-1 #16 | measure | GFR → **ONAY** | — | s.2 "Ağır böbrek yetmezliği olan hastalarda kontrendikedir." Sözel derecenin cümlesinde ölçü adı yok. Aynı paragraftaki "serum kreatinin seviyesi ölçülerek izlenmelidir" izlem cümlesi, eşik ölçüsü değil. §5 measure: "Hiç ölçü adı yoksa GFR". |

## tamsulosin-hcl_a6fc64f4eac26051

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1 | normal_max_mg_per_day (alıntı) | 0.4, alıntı "günde bir kapsül" → **ONAY** | — | s.1 §4.2 "Kahvaltıdan ya da günün ilk öğününden sonra alınmak üzere, günde bir kapsül." Kılavuz §4 normal_max bu durumu açıkça düzenliyor: "'günde bir kapsül' ve kapsül gücü tek değerse güç yazılır (gücü başka yerdeyse not)"; §2 "Her kapsül 0,4 mg tamsulosin hidroklorür içerir." notta. |
| 2 | review M-2, okuyucu opus-1 #18 | interactions (diklofenak, varfarin) | yazılmadı → **UÇ** | — | s.3 "İn vitro olarak diazepam, ... diklofenak, glibenklamid, simvastatin ve varfarin ... serbest tamsulosin fraksiyonlarını değiştirmez. ... Ancak diklofenak ve varfarin, tamsulosinin eliminasyon hızını arttırabilir." PK bildirimi → WARN (K140-6) ile "yalnız in vitro ... PK cümlesi yazılmaz" (K146 D19) çatışıyor; cümlenin in vitro paragrafına ait olup olmadığı metinden belli değil. |
| 3 | okuyucu opus-1 #19 | bands ([10, null) NO_ISSUE) | yok → **ONAY** | — | s.2 "Böbrek yetmezliğinde doz ayarlamasına gerek yoktur" derecesiz. §5 "Derecesiz ifadeler ... bant olmaz"; K155-3 NO_ISSUE'yu yalnız sayısal banda verir. |
| 4 | okuyucu opus-1 #20 | normal_max_mg_per_day | 0.4 (tuz) → **ONAY** | — | Kılavuz kapsül gücünün yazılmasını söylüyor; tuz/etken farkını §4 conflicts "Ester ya da kuvvet farkını (K129-3) sen yazma; sonradan hesaplanır" dışarıda bırakıyor. |

## ketiapin_0c2f17b72c0671b6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-2 sapma | interactions[17] ad "Valproat" | → **UÇ** | — | Belgede ilk geçen yazım s.6 §4.4 "(ör: sodium valproate)" (eylemsiz geçiş önerisi), sonra s.9 "sodyum valproata", s.10 "sodyum valproat" ve eylemsiz cümle "Valproat, ketiapin veya her ikisini...". K146 D18 "belgede ilk geçen ifade" der, ama ilk geçen yer etkileşim cümlesi değil; D18'in etkileşimsiz ilk geçişi kapsayıp kapsamadığı kılavuzda yok. |
| 2 | review M-1 (ek) | interactions[10] "Karbamazepin" büyük harf | → **ONAY** | — | s.6 cümle başı "Karbamazepin veya fenitoin gibi ...". Kılavuz §4 interactions "Ad: belgenin kendi ifadesiyle ...; kanonikleştirme ... yapılmaz" (K142-16). |
| 3 | okuyucu opus-2 #20 | interactions[9]-[11] enzim indükleyiciler | WARN → **ONAY** | — | s.6 "ketiapin tedavisine başlama sadece hekimin ketiapinin yararlarının ... risklerden daha fazla olduğunu düşünmesi halinde olmalıdır." Koşulla izin veren ifade; §4.0 koşullu izin = "gerekmedikçe kullanılmamalıdır" → WARN. Koşulsuz yasak yok. |
| 4 | okuyucu opus-2 #21 | interactions[16] lityum, [17] Valproat | WARN → **UÇ** | — | s.10 "Ketiapinle birlikte kullanıldığında lityumun farmakokinetiği, değişmemiştir." + "lityum eklenen grupta ... ekstrapiramidal ilintili olayların ..., somnolans ve kilo alma insidansı daha yüksekti"; s.10 "sodyum valproat ve ketiapinin farmakokinetikleri, klinikte önem taşıyacak şekilde değişmemiştir. ... lökopeni ve nötropeni insidansı daha yüksek bulunmuştur." Eylem fiili yok, PK değişmemiş (K140-6 karşılamıyor; K142-14 "klinik önem taşımaz" valproatta dışlıyor); advers olay artışı "etkisi artabilir → WARN" sayılabilir ya da §4.0 "Tabloya oturmayan ... cümle: alanı boş bırak". İki yön de savunulabilir. |
| 5 | okuyucu opus-2 #22 | interactions[12] QT / elektrolit | → **ONAY** | — | s.10 "Ketiapin, elektrolit dengesizliğin veya QT aralığının uzamasına sebep olduğu bilinen ilaçlarla birlikte dikkatle kullanılmalıdır." QT kısmı s.7 "QT aralığını uzattığı bilinen ilaçlar" partnerinin varyantı (D18). "elektrolit dengesizliğine sebep olan ilaçlar" metinde tek parça geçmiyor; kılavuz "KÜB'de aynen geçmeyen ad kurma" (K147-3) kurmayı yasaklıyor. |
| 6 | okuyucu opus-2 #23 | interactions (antidepresanlar, intihar) | yazılmadı → **ONAY** | — | s.4 "ketiapinin diğer antidepresanlarla birlikte kullanıldığı sürede ... kendine zarar verme ve intihar riskinde artış olduğunu göstermiştir." §4.4 gözlemsel risk bildirimi, eylemsiz; K141-10 "§4.4 risk faktörü listelerinde geçen ilaçlar (eylemsiz) çift sayılmaz". |

## metotreksat_52286f2a303d6340

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1 | interactions partner büyük harf ("Vitamin preparatları", "Probenesid", "Siklosporin" ...) | → **ONAY** | — | Metindeki yazım (cümle/başlık başı); K142-16 kanonikleştirme yasak. Eşleştirmede büyük/küçük harf duyarlılığı araç konusu. |
| 2 | okuyucu opus-2 #16 | bands (≥60 %100) | yok → **ONAY** | — | s.3 tablo "≥60 %100". K155-3: "%100" normal satır, bant yazılmaz. |
| 3 | okuyucu opus-2 #17 | lab[0] TBil | lower 85.5 µmol/L CI → **ONAY** | — | s.3 "Eğer bilirubin > 5mg/dL (85,5 mikromol/L) ise, SUBMEX kontrendikedir." Özarda TBil birimi µmol/L; KÜB değeri kendisi veriyor (dönüşüm yok). Lab ">a" → `lower = a` (K141-9). |
| 4 | okuyucu opus-2 #18 | interactions[5]-[7] vitamin/folik/folinik | WARN → **ONAY** | — | s.7 "Vitamin preparatları veya folik asit, folinik asit veya türevlerini içeren diğer ürünler metotreksatın etkililiğini azaltabilir." T3 "etkisi artabilir/dikkat" → WARN. §4.2 "folik asit ilavesi düşünülebilir" klinik öneri, etkileşimi dışlamıyor (notta). |
| 5 | okuyucu opus-2 #19 | interactions[48] merkaptopurinler | DOSE_LIMIT → **ONAY** | — | s.9 "Bu nedenle bunların kombinasyonu doz ayarlaması gerektirebilir." K155-1 → DOSE_LIMIT. |
| 6 | okuyucu opus-2 sapma | interactions[49] ad "immün modüle edici tıbbi ürünler" | → **UÇ** | — | s.9 alt başlık "Bağışıklık düzenleyici tıbbi ürünler" (ilk geçen), eylem cümlesi "metotreksat ile immün modüle edici tıbbi ürünlerin kombinasyonu dikkatli kullanılmalıdır." D18 ilk geçen ifadeyi ister; ilk geçen yer bölüm başlığı. D18'in başlığı kapsayıp kapsamadığı kılavuzda yok (ketiapin #1 ile aynı soru). |

## seftriakson-disodyum_7c2748d41c6784d8

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-2 #15 | interactions (amsakrin, vankomisin, flukonazol, aminoglikozidler) | yazılmadı → **UÇ** | — | s.6 "Literatür raporlarına göre, seftriakson; amsakrin, vankomisin, flukonazol ve aminoglikozidlerle geçimsizdir." Fiziksel/farmasötik geçimsizlik; eylem fiili ve PK bildirimi yok. Kılavuz geçimsizliği ne dahil ediyor ne dışlıyor. |
| 2 | okuyucu opus-2 #11 | bands ([10, null) NO_ISSUE) | yok → **ONAY** | — | s.2 "Sadece böbrek fonksiyon bozukluğu olan, karaciğer fonksiyonları normal hastalarda DESEFİN dozunu azaltmaya gerek yoktur." derecesiz; §5 kapsam dışı, K155-3 NO_ISSUE yalnız sayısal bant. |
| 3 | okuyucu opus-2 #12 | normal_max_mg_per_day | null → **ONAY** | — | s.1 "Normal olarak günde tek doz 1-2 g ... Ağır vakalarda ... günde tek doz, 4 g’a çıkabilir."; Lyme "en fazla 2 g", gonore 250 mg. §4 normal_max: "birden çok endikasyonda farklıysa yazma, not düş" (P18 kural 9). |
| 4 | okuyucu opus-2 #13 | interactions[0] intravenöz kalsiyum içeren ürünler | CI → **ONAY** | — | s.4 §4.3 "Seftriakson ve intravenöz kalsiyum içeren ürünlerin eş zamanlı olarak yenidoğanlarda (≤28 gün) kullanımı kontrendikedir."; s.4 §4.4 "seftriakson farklı infüzyon yollarından olsa dahi hiçbir hastaya kalsiyum içeren çözeltilerle birlikte veya bunlarla karıştırılarak verilmemelidir". Koşulsuz "verilmemelidir" → §4.0 CONTRAINDICATED. WARN için kılavuzda dayanak yok. |
| 5 | okuyucu opus-2 #14 | interactions[1]-[2] Ringer / Hartmann çözeltisi | CI → **UÇ** | — | s.6 "... Ringer çözeltisi veya Hartmann çözeltisi gibi kalsiyum içeren çözücüler kullanmayınız." Literal "kullanmayınız" CONTRAINDICATED verir; çözücü/sulandırma talimatı (farmasötik), ilaç-ilaç çifti olup olmadığı kılavuzda yok (no 1 ile aynı soru). |

## metoprolol_c29441e12167b1a4

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review I-1, REVIEW İŞARETİ | interactions[25] klonidin | DOSE_LIMIT → **DÜZELT** | WARN; alıntı s.6 "Klonidinin ani kesilmesine bağlı hipertansif reaksiyon, beta blokörlerle birlikte kullanıldığında şiddetlenebilir." | Maddenin kendi eylem fiili var: s.6 "beta-blokör tedavisine klonidinden günler önce son verilmelidir." K155-2: "eylem maddenin kendi cümlesinden gelir; maddede eylem fiili yoksa başlığın eylemi geçer". Fiil varken başlıktan DOSE_LIMIT almak kuralın tersi. Maddenin kendi cümlesi "şiddetlenebilir" → T3 "etkisi artabilir → WARN". Not güncellendi. |
| 2 | review I-2, okuyucu opus-2 #5 | bands[0] / measure | {null,30,WARN} / GFR → **UÇ** | — | s.3 §4.4 "İleri derecede böbrek yetmezliğinde, metabolik asidoz ile birlikte görülen şiddetli akut ciddi tabloda, dijital preparatları ile kombine tedavide dikkatli olunmalıdır."; s.2 §4.2 "Böbrek yetmezliği olan hastalarda PROBLOK için doz ayarlaması gerekli değildir." §5 "ileri → [null, 30)" bandı destekliyor; cümle birleşik koşul (böbrek + asidoz + dijital), P18 kural 10 kılavuzda çözülmemiş ve §6 "bandı YAZMA ya da en açık okunan haliyle yaz ve notla ... yazara aittir" diyor. Önerim: bant ve measure kaldırılsın (dijital partneri cümleyi zaten taşıyor). |
| 3 | review I-3, okuyucu opus-2 #6 | interactions[1] verapamil | CI → **UÇ** | — | s.3 §4.4 "Beta blokörler ile tedavi edilen hastalara verapamil türü kalsiyum kanal blokörlerinin intravenöz uygulaması yapılmamalıdır."; s.4 §4.5 "PROBLOK ile tedavide aşağıdaki kombinasyonlardan kaçınılmalıdır: ... Verapamil:" (WARN). Yasak i.v. yola bağlı ve sınıfı adlandırıyor; "verapamil türü"nün K140-3 "ör./gibi" örneği sayılıp sayılmayacağı ve yol koşulu kılavuzda yok. CONTRAINDICATED oral birlikteliği de yasaklar; WARN i.v. yasağını kaybeder. |
| 4 | review M-1, okuyucu opus-2 #10 | interactions[2] dijital preparatları (WARN) / [20] dijital glikozidler (DOSE_LIMIT) | iki partner → **UÇ** | — | s.3 "dijital preparatları ile kombine tedavide dikkatli olunmalıdır"; s.5 "Dijital glikozidler: Beta blokörler ile birlikte dijital glikozidler, atrioventriküler iletim süresini artırabilir". K146 D18 "yazım varyantları tek partner" der; bunlar yazım varyantı değil eş anlamlı iki terim. D18'in eş anlamlıları kapsayıp kapsamadığı kılavuzda yok. Tek partnere inerse: ad "dijital preparatları" (ilk geçen), eylem DOSE_LIMIT. |
| 5 | review M-2, okuyucu opus-2 #7 | interactions[26], [29], [31], [32] rifampisin, inhalasyon anestezikleri, simetidin, hidralazin | DOSE_LIMIT → **ONAY** | — | s.5 başlık "Aşağıda belirtilen kombinasyonlarda PROBLOK dozunun ayarlanması gerekebilir:", §4.6'ya kadar başka başlık yok. s.6 "İnhalasyon anestezikleri ... kardiyodepresan etkiyi güçlendirebilir.", "simetidin veya hidralazin uygulandığında ... plazma konsantrasyonu artabilir." eylem fiilsiz. K155-2: "maddede eylem fiili yoksa başlığın eylemi geçer. Başlığın kapsamı bir sonraki başlığa kadardır." Kendi fiili olan "izlenmelidir" (beta-blokör, MAO → WARN) ve "ayarlanması gerekebilir" (oral antidiyabetik → DOSE_LIMIT) doğru ayrılmış. |
| 6 | review M-3, okuyucu opus-2 #8 | interactions[16]-[17] Antiaritmikler sınıf I, disopiramid | CI → **UÇ** | — | s.5 "Bu kombinasyon ayrıca “hasta sinüs sendromu”nda ve atriyoventriküler ileti bozukluğunda kullanılmamalıdır." Kendi fiili olduğu için başlık geçmez (K155-2). Ama fiil hasta durumuna bağlı; §4.0 CONTRAINDICATED yalnız koşulsuz "kullanılmamalıdır". Koşullu kontrendikasyon P18 kural 10, kılavuzda çözülmemiş. Seçenekler: CI / WARN / DOSE_LIMIT. |
| 7 | okuyucu opus-2 #9 | interactions[3] Beta 2 stimulanları | DOSE_LIMIT → **ONAY** | — | s.3 §4.4 "Beta 2 stimulanlarının dozunun arttırılması gerekebilir." K155-1: koşullu doz artışı → DOSE_LIMIT. İlaç adı ve eylem taşıyan bir cümle; §4.4'te ilaç-ilaç çifti alınır. |

## memantin_d9ae85a3c5240bbf

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M-1, okuyucu opus-2 #4 | interactions (fenitoin) | yazılmadı → **ONAY** | — | s.3 "Memantin ve fenitoinin kombine kullanımının olası riskine ilişkin yayınlanmış bir tane vaka raporu bulunmaktadır." Eylem fiili, PK değişikliği ve etki artışı ifadesi yok; §4.0 "Tabloya oturmayan ... cümle: alanı boş bırak, not". Not mevcut. |
| 2 | okuyucu opus-2 #2 | bands[1] [30,50) max | 10 → **UÇ** | — | s.2 "Orta şiddette böbrek yetmezliği olan hastalarda (kreatinin klerensi 30- 49 ml/dak) günlük doz 10 mg olmalıdır." + "Tedavinin en az 7 günü boyunca iyi tolere edilirse, standart titrasyon programı uygulanmak koşuluyla, günlük doz, 20 mg düzeyine arttırılabilir." Titrasyonlu azaltılmış doz P18 kural 7, kılavuzda çözülmemiş (§6 "yazara/koordinatöre aittir"). |
| 3 | okuyucu opus-2 #3 | interactions[9]-[11] antispazmodik ajanlar, dantrolen, baklofen | DOSE_LIMIT → **ONAY** | — | s.3 "... etkilerini modifiye edebilir ve doz ayarlaması gerektirebilir." K155-1 → DOSE_LIMIT. |

## asetilsistein_0843ead24d8efe70

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-2 #1 | interactions[1]-[6] penisilinler, tetrasiklinler, sefalosporinler, aminoglikozidler, makrolidler, amfoterisin B | WARN → **UÇ** | — | s.5 "Bu ilaçlar asetilsisteinle eş zamanlı olarak kullanılmamalı, gerekli ise uygulama aralığı en az 2 saat olmalıdır." T3 "birlikte kullanılmamalı → CONTRAINDICATED" bir yönü, "gerekli ise" kaçışı ("gerekmedikçe kullanılmamalıdır → WARN") öbür yönü destekliyor. Yasak eş zamanlılığa; aralıklı kullanıma izin var. Kılavuzda zaman ayrımı kuralı yok. |

Review A'nın "bulgu yok" dediği verapamil ve asetilsistein bölümleri ayrı satır almadı; okuyucu maddeleri yukarıda.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| dapagliflozin | 1 | 1 | 2 |
| levofloksasin | 3 | 0 | 1 |
| verapamil | 3 | 0 | 2 |
| metformin | 3 | 0 | 2 |
| kolekalsiferol | 1 | 1 | 0 |
| tamsulosin | 3 | 0 | 1 |
| ketiapin | 4 | 0 | 2 |
| metotreksat | 5 | 0 | 1 |
| seftriakson | 3 | 0 | 2 |
| metoprolol | 2 | 1 | 4 |
| memantin | 2 | 0 | 1 |
| asetilsistein | 0 | 0 | 1 |
| **toplam** | **30** | **3** | **19** |

Değişen dosyalar: `rules/kub/on_dolum/metoprolol_c29441e12167b1a4.json` + `.notes.json`, `kolekalsiferol_676c49327fedbc73.json` + `.notes.json`, `dapagliflozin_f0216f02c8367492.notes.json` (yalnız not), `metformin_342ded9d0e221b1e.notes.json` (yalnız not; değer UÇ'ta bekliyor).

## K156 turu

Yazarın ortak kuralları (`docs/decisions.md` K156 (1)-(12)) 12 belgenin tamamına uygulandı; ilk turun 19 UÇ'u kapatıldı. K156'nın doğrudan çözmediği tekil durumlar K156-12 ile gerekçeli karara bağlandı. Doğrulama: 12 belgede `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0, metinde bulunmayan alıntı 0.

### İlk turun UÇ'larının kapanışı

| belge · madde | eski → yeni | K156 maddesi / gerekçe |
|---|---|---|
| dapagliflozin · bands / measure | `[]` / null → `[null,25) WARN` / GFR; source "KÜB §4.2, s.2" | K156-10: "başlanması önerilmez" türü böbrek eşiği WARN banttır. Alıntı s.2 "... GFR < 25 mL/dak olan hastalarda dapagliflozin tedavisine başlanması önerilmez." |
| dapagliflozin · pregnancy | WARN → CONTRAINDICATED | K156-11: "Gebelik saptandığında dapagliflozin tedavisi durdurulmalıdır." (s.7) CI sayılır. Trimester WARN'ı daha hafif, çelişki değil; notta. |
| levofloksasin · probenesid, simetidin, "renal tübüler sekresyonunu azaltan ilaçlar" | WARN ×3 → silindi | K156-5: PK değişikliği ile aynı pasajda "klinik açıdan anlamlılık taşıması ihtimali yoktur" (s.9). |
| verapamil · Etanol | yok → WARN (§4.5 s.9) | K156-1: alkol eylemle geçiyorsa partner. "alkolün etkisinde de artış görülebilir", eylem fiilsiz → WARN. Ad belgede ilk geçen "Etanol" (K156-6). |
| verapamil · antiadrenerjik etkin maddeler | yok → WARN (§4.5 s.9) | K156-12: cümle i.v. verapamile ait. K156-4 yolla nitelenmiş hükmü düşürmeyip WARN'a çeviriyor; aynı mantıkla etki cümlesi ("aşırı düşme ... neden olabilir") WARN. |
| metformin · iyotlu kontrast maddeler | WARN (UÇ) → WARN | K156-4: zamanla nitelenmiş yasak (kesme, 48 saat sonra yeniden başlama) WARN. |
| metformin · Alkol | yok → WARN (§4.5 s.5) | K156-1 + K155-2: "Önerilmeyen kombinasyonlar:" başlığı altındaki fiilsiz madde. §4.3 "akut alkol intoksikasyonu" hasta durumu. |
| tamsulosin · diklofenak, varfarin | yazılmadı (UÇ) → yazılmadı | K156-12: "eliminasyon hızını arttırabilir" cümlesi "İn vitro olarak ..." ile başlayan serbest fraksiyon paragrafının devamı; yalnız in vitro PK (D19). |
| ketiapin · Valproat adı | "Valproat" → "sodium valproate" | K156-6: belgede ilk geçen ad (s.6); "sodyum valproat", "Valproat" eş ad, nota. |
| ketiapin · lityum, sodium valproate | WARN (UÇ) → WARN | K156-5: PK değişmeden advers olay artışı bildiriliyorsa WARN. |
| metotreksat · "immün modüle edici tıbbi ürünler" | → "Bağışıklık düzenleyici tıbbi ürünler" | K156-6: belgede ilk geçen ad (s.9 alt başlığı). |
| seftriakson · amsakrin, vankomisin, flukonazol, aminoglikozidler | yazılmadı (UÇ) → yazılmadı | K156-12: fiziksel/farmasötik geçimsizlik; eylem fiili ve PK bildirimi yok, eş tedavi hükmü değil. |
| seftriakson · Ringer çözeltisi, Hartmann çözeltisi | CI → WARN | K156-4 / K156-12: "kalsiyum içeren çözücüler kullanmayınız" (s.6), "sulandırılmamalı veya karıştırılmamalıdır" (§4.4 s.5): kullanım biçimiyle nitelenmiş yasak. |
| metoprolol · bands / measure | `[null,30) WARN` / GFR → `[]` / null; source "KÜB §4.5, s.5" | K156-2: "İleri derecede böbrek yetmezliğinde, metabolik asidoz ile birlikte ... dijital preparatları ile kombine tedavide dikkatli olunmalıdır" başka hasta koşullarına bağlı; çift ya da bant olmaz. |
| metoprolol · verapamil türü kalsiyum kanal blokörleri, verapamil | CI → WARN | K156-4: "intravenöz uygulaması yapılmamalıdır" yolla nitelenmiş. |
| metoprolol · dijital preparatları (WARN) + dijital glikozidler (DOSE_LIMIT) | 2 partner → tek "dijital preparatları" DOSE_LIMIT | K156-6: eş adlar tek partner, ilk geçen ad, ağır eylem; s.3 cümlesi ayrıca K156-2 ile çift değil. Alıntı §4.5 s.5 maddesi. |
| metoprolol · Antiaritmikler sınıf I, disopiramid | CI → WARN | K156-4: "hasta sinüs sendromunda ve AV ileti bozukluğunda kullanılmamalıdır" hasta koşuluyla nitelenmiş. |
| memantin · bands[1] [30,50) | 10 (UÇ) → 10 | K156-8: bantlarda titrasyon öncesi sınır alınır. |
| asetilsistein · 6 antibiyotik sınıfı | WARN (UÇ) → WARN | K156-4: "gerekli ise uygulama aralığı en az 2 saat" zamanla nitelenmiş yasak. |

### Belgenin tamamına uygulanan ek K156 değişiklikleri

| belge · madde | eski → yeni | K156 maddesi / gerekçe |
|---|---|---|
| levofloksasin · nöbet eşiğini düşüren ilaçlar, teofilin | alıntı §4.4 s.5 → §4.5 s.8 (WARN kalır) | K156-2: §4.4 "epileptik nöbetlere yatkın olan veya teofilin gibi ... tedavi gören hastalarda" hasta grubu listesi. Çift §4.5 s.8 "konvülsiyon eşiğini düşüren ilaçlar, teofilin veya NSAİİ ... konvülsiyon eşiğinde belirgin bir düşme görülebilir" cümlesinden; ad ilk geçen (K156-6). |
| verapamil · intravenöz beta-bloker | CI → WARN | K156-4: §4.3 "Eş zamanlı intravenöz beta-bloker kullanan hastalar (yoğun bakım servisleri hariç ...)" yolla ve istisnayla nitelenmiş. Oral sınıftan ayrı partner kaldı (yolla sınırlı alt küme, eş ad değil). |
| kolekalsiferol · benzotiadiazin türevleri | WARN → silindi | K156-2: §4.4 s.3 "Renal kalsiyum ve fosfat atılımı bozuk olan hastalarda, benzotiadiazin türevleri ile tedavide ve immobilize hastalarda" hasta grubu listesi. Tiyazid diüretikleri s.4 bağımsız cümlesinden kalır. |
| ketiapin · santral sinir sistemi depresanı | WARN → silindi | K156-2: §4.4 s.5 "Eş zamanlı olarak santral sinir sistemi depresanı kullanan hastalar ile uyku apnesi öyküsü olan ... hastalarda" hasta grubu listesi. §4.5 "merkezi sinir sistemini etkileyen diğer ilaçlar" kalır. |
| ketiapin · alkol | yok → WARN (§4.5 s.9) | K156-1: "merkezi sinir sistemini etkileyen diğer ilaçlarla ve alkolle birlikte dikkatle kullanılmalıdır". |
| metotreksat · non-steroid antiinflamatuvar ilaçlar | WARN → silindi | K156-2: §4.4 s.6 böbrek izlemi cümlesi "Böbrek fonksiyonu bozulmuş olabilecek hastalarda (örn. yaşlılarda) ... özellikle ... NSAİİ ... ile aynı anda verildiğinde uygulanmalıdır" başka bir hasta koşuluna bağlı. |
| metotreksat · alkol | yok → WARN (§4.5 s.8) | K156-1: "Metotreksat tedavisi sırasında alkol tüketiminden kaçınılmalıdır." (§4.4 s.5 aynı). §4.3 "Alkol bağımlılığı" hasta durumu. |
| seftriakson · intravenöz kalsiyum içeren ürünler | CI (alıntı §4.3 yenidoğan) → CI (alıntı §4.4 s.4) | K156-4: §4.3 hükmü yenidoğanla nitelenmiş; koşulsuz hüküm §4.4 "hiçbir hastaya kalsiyum içeren çözeltilerle birlikte veya bunlarla karıştırılarak verilmemelidir". CI bu cümleye dayanır. |
| seftriakson · normal_max_mg_per_day | null → 4000 (alıntı s.1 "günde tek doz, 4 g’a çıkabilir") | K156-8 / K156-12: en yüksek erişkin üst sınır yazılır, endikasyon koşulu nota. Lyme "en fazla 2 g" endikasyona özgü ve daha düşük, menenjit "4 g aşılmamalıdır" çocuk. |
| metoprolol · Beta 2 stimulanları | DOSE_LIMIT → silindi | K156-2: §4.4 s.3 bronşiyal astım / KOAH paragrafında hasta koşuluna bağlı doz cümlesi. |

### Değişmeyen ama K156 ile denetlenen noktalar

- K156-1: dapagliflozin s.3 (ketoasidoz risk faktörü), seftriakson ("disülfiram benzeri etkiler gözlenmemiştir", eylemsiz/etkisiz) ve metoprolol §4.9 (aşırı doz) alkol geçişleri çift değil. Levofloksasin, kolekalsiferol, tamsulosin, memantin ve asetilsisteinde §4.4/4.5'te alkol yok.
- K156-2: metformin §4.4 NSAİİ/diüretik "tedaviye dikkatle başlanmalıdır", kolekalsiferol "kardiyak glikozitler veya tiyazid diüretikleri ile birlikte tedavi gören hastalarda dikkatli kullanılmalıdır", metotreksat "hematotoksik tıbbi ürünler ... kullanan hastalar ... izlenmelidir", levofloksasin kortikosteroid "Bu nedenle eş zamanlı kortikosteroid kullanımından kaçınılmalıdır": bağımsız eş tedavi yönergeleri, liste maddesi değil, kalır. Ketiapin QT/nöroleptik cümlesindeki "bilhassa ... yaşlı hastalara" bir niteleyici (K156-4 "özellikle"), koşul değil; WARN kalır.
- K156-4: kalan CONTRAINDICATED çiftleri koşulsuz: verapamil ivabradin (§4.3), tamsulosin güçlü CYP3A4 inh./ketokonazol (§4.3), ketiapin CYP3A4 inhibitörleri (§4.3 "kontrendikedir"), kolekalsiferol magnezyum/antasitler ("tedavi sırasında kullanılmamalıdır"), metotreksat canlı aşılar ("aynı zamanda uygulanmamalıdır" eş zamanlılığın kendisi, nitelenme değil), seftriakson kalsiyum (§4.4 "hiçbir hastaya").
- K156-8: verapamil 480 ("aşmamalıdır"), metformin 3000 ("maksimum"), memantin 20 ("maksimum") kalır. Dapagliflozin 10 ve tamsulosin 0.4 açık maksimum yok, K140-2. Levofloksasin, ketiapin ve metoprolol null: açık maksimum yok, K140-2'nin çok-endikasyon kuralı geçerli. Metotreksat (haftalık), kolekalsiferol (I.U.), asetilsistein (ampul/mg/kg) null.
- K156-11: levofloksasin ve metotreksat §4.3 ve §4.6 CI kalır. Verapamil 1.-2. trimester "kullanılmamalıdır" CI kalır (K133 en ağır trimester). Metformin null kalır (§4.3/§4.6'da sınırlayıcı hüküm yok).

### Sayılar (K156 turu sonrası)

| | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| ilk tur | 30 | 3 | 19 |
| K156 turu | ilk turun 19 UÇ'u kapandı (13'ünde değer değişti, 6'sında aynı kaldı) + belge geneli 10 ek değişiklik | | **0** |

K156-12 ile verilen tekil kararlar: verapamil antiadrenerjik WARN eklendi; tamsulosin diklofenak/varfarin yazılmadı; seftriakson geçimsizlik (amsakrin vb.) yazılmadı; seftriakson Ringer/Hartmann WARN; seftriakson normal_max 4000.

## K157 turu

`docs/decisions.md` K157 (1)-(3) uygulandı. K156-4 ile WARN'a çekilen her yasağın cümlesini yeniden okudum ve koşulun yasağı daraltıp daraltmadığını, kaçış verip vermediğini ya da partneri tanımlayıp tanımlamadığını, zaman penceresini uzatıp uzatmadığını belirledim. K156-6 birleşmelerinin adı taşınan eylemin cümlesindeki yazıma çekildi. Doğrulama: 12 belgede `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0.

| belge · madde | eski → yeni | K157 maddesi / gerekçe |
|---|---|---|
| verapamil · intravenöz beta-bloker | WARN → CONTRAINDICATED | K157-1: §4.3 "Eş zamanlı intravenöz beta-bloker kullanan hastalar (yoğun bakım servisleri hariç ...)": yol partneri tanımlıyor. Yoğun bakım istisnası poliklinik reçetesine uygulanmaz, nota. |
| metoprolol · verapamil türü kalsiyum kanal blokörleri | WARN → CONTRAINDICATED | K157-1: §4.4 s.3 "... verapamil türü kalsiyum kanal blokörlerinin intravenöz uygulaması yapılmamalıdır": yolla tanımlanan partnere koşulsuz yasak. |
| metoprolol · verapamil | WARN (alıntı §4.4 s.3) → WARN (alıntı §4.5 s.4 "Verapamil: Verapamilin beta reseptör bloke edici ilaçlarla ... düşmeye sebep olabilir.") | K157-1 + K141-12: §4.4 cümlesi verapamili sınıf adının parçası olarak anıyor, "ör./gibi" örneği olarak değil. Etken satırı kendi §4.5 maddesinden ("kaçınılmalıdır" başlığı, fiilsiz → WARN) eylem alır; i.v. CI'ı oral verapamile yayılmaz. |
| seftriakson · Ringer çözeltisi, Hartmann çözeltisi | WARN → CONTRAINDICATED | K157-1: s.6 "... Ringer çözeltisi veya Hartmann çözeltisi gibi kalsiyum içeren çözücüler kullanmayınız": kullanım formu (çözücü) partneri tanımlıyor, kaçış yok. |
| metformin · iyotlu kontrast maddeler | WARN → CONTRAINDICATED | K157-1: "öncesinde veya uygulama sırasında metformin kullanımı kesilmelidir ve ancak 48 saat sonra ... yeniden başlanmalıdır": zaman penceresi yasağı işlem sonrasına uzatıyor, kaçış yok. Maddenin kendi fiili başlığın WARN'ını geçersiz kılar (K155-2). |
| verapamil · antiadrenerjik etkin maddeler | WARN → WARN | K157-1 kapsamı dışı: cümle yasak değil, etki bildirimi ("aşırı düşme ... neden olabilir"). "İntravenöz" ürünün kendi yolunu niteliyor, partneri değil. |
| metoprolol · Antiaritmikler sınıf I, disopiramid | WARN → WARN | K157-1: "hasta sinüs sendromunda ve AV ileti bozukluğunda kullanılmamalıdır": hasta koşulu yasağı daraltıyor. |
| asetilsistein · 6 antibiyotik sınıfı | WARN → WARN | K157-1: "gerekli ise uygulama aralığı en az 2 saat" kaçış veriyor. |
| metoprolol · dijital preparatları | ad → "dijital glikozidler" (DOSE_LIMIT) | K157-2: ağır eylemi taşıyan §4.5 s.5 cümlesinin yazımı; "dijital preparatları" (§4.4 s.3) nota. |
| ketiapin · sodium valproate | ad → "Valproat" | K157-2: eylemi taşıyan s.10 cümlesinin yazımı; "sodium valproate", "sodyum valproat(a)" nota. |
| metotreksat · Bağışıklık düzenleyici tıbbi ürünler | ad → "immün modüle edici tıbbi ürünler" | K157-2: eylem cümlesinin yazımı ("... immün modüle edici tıbbi ürünlerin kombinasyonu dikkatli kullanılmalıdır"); alt başlık nota. |
| levofloksasin · nöbet eşiğini düşüren ilaçlar | ad → "konvülsiyon eşiğini düşüren ilaçlar" | K157-2: eylemi taşıyan §4.5 s.8 cümlesinin yazımı; §4.4 "nöbet eşiğini düşüren ilaçlar" nota. |
| seftriakson · intravenöz kalsiyum içeren ürünler | ad → "kalsiyum içeren çözeltiler" (CI) | K157-2: CI'ı taşıyan §4.4 s.4 cümlesi ("hiçbir hastaya kalsiyum içeren çözeltilerle birlikte ... verilmemelidir"); "intravenöz kalsiyum içeren ürünler" (§4.2/§4.3) nota. |
| seftriakson · normal_max_mg_per_day | 4000 → 4000 | K157-3: zaten uygulanmıştı; Lyme 2 g notta. |

Değişmeyen: kalan WARN'lar ve diğer CI'lar K157-1'e göre zaten doğru sınıfta. Metformin, kortikosteroid, DOAK gibi birleşme dışı partnerlerdeki çekim ve kısaltma farkları K157-2 kapsamında değil, dokunulmadı. UÇ sayısı 0.

## Alıntı desteği (kılavuz §3) ve K158 turu

| belge · madde | eski → yeni | gerekçe |
|---|---|---|
| metformin · iyotlu kontrast maddeler | alıntı yalnız eylem cümlesi → "İyotlu kontrast maddeler: Görüntüleme prosedürünün öncesinde ... yeniden başlanmalıdır" (s.5) | §3: alıntıda partner adı yoktu; aynı sayfadaki madde başlığıyla genişletildi. |
| metformin · intrensek hiperglisemik aktiviteye sahip tıbbi ürünler | alıntı yalnız eylem cümlesi → başlık "İntrensek hiperglisemik aktiviteye sahip tıbbi ürünler [örn: ...]:"dan "... metformin dozu ayarlanmalıdır."a kadar (s.6) | §3: aynı sayfada ad + eylem tek alıntıda. |
| metoprolol · Antiaritmikler sınıf I | alıntı "Bu kombinasyon ayrıca ... kullanılmamalıdır." → "Antiaritmikler sınıf I: Sınıf I antiaritmiklerin ... kullanılmamalıdır." (s.5) | §3: partner adını taşıyan madde başı eklendi (aynı sayfa). |

Dokunulmayanlar (aynı adın çekim ya da kısaltma farkı): levofloksasin "kortikosteroidler" ("kortikosteroid kullanımından"), verapamil "kas gevşeticiler" ("kas gevşeticinin"), verapamil "direkt oral antikoagülanlar" ("DOAK"), ketiapin/metotreksat başlık-madde yazımları (alıntıda geçiyor).
K158: 12 belgede doğru yazımı belgede geçen hatalı partner adı bulunmadı. Metformin "krizonitib" (doğrusu krizotinib) belgede doğru yazımıyla hiç geçmiyor, K158 gereği hatalı ad kaldı (9.10 eşleşmeyen partner ölçümünde görünür).
Doğrulama: 12 belgede `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0.
