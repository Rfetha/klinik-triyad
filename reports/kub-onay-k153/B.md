# Ön-dolum karar kaydı B (K148 yolu; K139, K153, K154, K155)

Kapsam: 11 belge (atorvastatin, rosuvastatin, gabapentin, amoksisilin, sefdinir, kolsisin, aripiprazol, siprofloksasin, pregabalin, parasetamol, spironolakton). Girdiler: `review-B.md`, `okuyucu-uc-durumlar.md` (opus-3, opus-4 ve REVIEW satırları). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md`. Her kararda KÜB metni (`sources/kub/txt/<id>.txt`) okundu.

Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kılavuz kuralına dayanarak değiştirildi) · **UÇ** (kılavuz iki yönü de destekliyor ya da yeni kural gerekiyor; değer değişmedi, yazara sorulur). UÇ satırlarındaki `G#`, sondaki ortak soru grubudur.

Doğrulama: 11 belgenin hepsinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0 (şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).

## atorvastatin_dee391caea04b754

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | interactions[4] telitromisin alıntısı | §4.4 s.5 örnek listesi | ONAY | | Telitromisin yalnız s.5 ("...(örneğin siklosporin, telitromisin, klaritromisin,") ve s.7 ("Güçlü CYP3A4 inhibitörleri (örneğin. siklosporin, telitromisin,") geçiyor; iki pasajın eylem cümlesi sonraki sayfada. §3: "alıntı iki sayfaya taşıyorsa alıntıyı tek sayfaya sığan kısımla sınırla". Önerilen s.6 cümlesinde partner adı yok, değiştirmek alıntıyı bozar. |
| 2 | review | interactions[47] oral kontraseptifler WARN | WARN | UÇ (G5) | | §4.5 s.9 "noretindron ve etinil östradiolün plazma konsantrasyonlarında artışlar oluşturmuştur" (K140-6 → WARN); Tablo 2 s.13 "Özel öneri yok". Kılavuz "Özel öneri yok(tur)"u K142-14 dışlama listesinde saymıyor; aynı belgede kolestipol (0,74), antasid (0,66), efavirenz (0,59), amlodipin (1,18) satırları yazılmamış. Tutarlılık yazar kararı. |
| 3 | okuyucu | lab[0] ALT, lab[1] AST [3,null) CI | CI | ONAY | | §4.3 s.4 "normal üst limiti (NÜS) 3 kat aşan açıklanamayan serum transaminaz yükselmesi olanlarda" kontrendike. §4 lab: koda çevir (transaminaz → ALT, AST), ÜSN katı lower=3 (K141-9), "kontrendikedir" → CI. |
| 4 | okuyucu | lab[2] CK [10,null) CI (5 yazılmadı) | 10 | UÇ (G4) | | §4.4 s.5 "(>NÜS'ün 10 katı) olursa ... atorvastatin kesilmelidir" koşulsuz (D5 → CI). 5 kat: "Eğer bu semptomlar ... ortaya çıkarsa KK seviyeleri ölçülmelidir. ... (>NÜS'ün 5 katı) tedavi kesilmelidir" semptom koşullu. D5 5'i de destekler, kural 10 (koşullu) yazmamayı destekler. |
| 5 | okuyucu | güçlü CYP3A4 sınıfı + 16 üye DOSE_LIMIT | DOSE_LIMIT | ONAY | | §4.5 s.8 "başlangıç ve maksimum dozlarının düşürülmesinin düşünülmesi" → K155-1; sınıf örnekleri ayrı partner (K140-3). |
| 6 | okuyucu | orta CYP3A4 sınıfı + üyeler DOSE_LIMIT | DOSE_LIMIT | ONAY | | §4.5 s.8 "atorvastatinin daha düşük bir maksimum dozunun düşünülmesi" → K155-1. |
| 7 | okuyucu | gemfibrozil, fenofibrat, boseprevir DOSE_LIMIT | DOSE_LIMIT | ONAY | | Tablo 1 s.12 "Daha düşük başlama dozu ve bu hastaların klinik takibi önerilir" (doz azaltımı); boseprevir ayrıca "günlük doz 20 mg'ı geçmemelidir". §4 etkileşim: doz azaltımı → DOSE_LIMIT; iki ifadeden ağır olan. |
| 8 | okuyucu | nelfinavir DOSE_LIMIT | DOSE_LIMIT | ONAY | | s.14 "Günlük 40 mg atorvastatin aşılmamalıdır" (Tablo 1 "Özel öneri yoktur"dan ağır; "iki ifade → ağır olan"). |
| 9 | okuyucu | telaprevir WARN | WARN | ONAY | | s.13 "Atorvastatin kullanımından kaçınılmalıdır" → WARN (§4.0). Tablo 1'de telaprevir hücresi boş; birleşik hücre okuması metinde açık değil, not düşülmüş ("belgede açıkça yazan kadar"). |
| 10 | okuyucu | "Özel öneri yoktur" satırları yazılmadı | yok | UÇ (G5) | | 2 numarayla aynı soru. |
| 11 | okuyucu (K155) | interactions[28] HCV antiviraller, [40] taşıyıcı proteinlerin inhibitörleri DOSE_LIMIT | DOSE_LIMIT | ONAY | | [28] s.8 "başlangıç ve maksimum dozlarının düşürülmesinin düşünülmesi" (K155-1; ad ilk yazım, D18). [40] s.8 "Eğer eş zamanlı verilmeleri kaçınılmazsa dozun azaltılması ... önerilir" (cümlenin kendi doz fiili, K155-1/K155-2). |

## rosuvastatin_4f3d2502e10735f8

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review + REVIEW | interactions[35]-[39] eltrombopag, darunavir, tipranavir, dronedaron, itrakonazol (Tablo 1 "2 katından az") | DOSE_LIMIT | UÇ (G1) | | §4.5 s.9 "Eğer tıbbi ürünün rosuvastatin EAA 2 katından az yükselttiği gözlemlenirse, başlangıç dozu azaltılmak zorunda değildir ancak Crestor dozu 20 mg'ı geçecek şekilde yükseltilirse dikkatli olunmalıdır." K155-1'in lafzı ("doz ... artış fiili koşullu olsa da") DOSE_LIMIT'i, ana fiil "dikkatli olunmalıdır" ve doz azaltımını açıkça reddetmesi WARN'ı destekliyor; üst başlık "Rosuvastatin dozunda ayarlama gerektiren etkileşimler" (K155-2) da DOSE_LIMIT yönünde. |
| 2 | review + REVIEW | interactions[7] ezetimib | DOSE_LIMIT | UÇ (G1) | | Tablo 1 s.11 "<2 kat" satırı (1 ile aynı soru); kendi §4.5 paragrafı yalnız PK ("1,2 kat artmıştır"), §4.4 s.5 "birlikte kullanımları sırasında dikkatli olunmalıdır". |
| 3 | review + REVIEW | interactions[45] oral kontraseptifler | DOSE_LIMIT | UÇ (G1) | | §4.5 s.12 "Oral kontraseptif dozları belirlenirken, bu durum dikkate alınmalıdır." Fiil "dikkate alınmalıdır" K155-1 listesinde yok; "doz belirlenirken" doz ayarı sayılırsa DOSE_LIMIT, sayılmazsa yalnız PK → WARN (K140-6). Atorvastatinde aynı PK bulgusu WARN. |
| 4 | review | interactions[3] fibratlar, [4] gemfibrozil, [5] fenofibrat | DOSE_LIMIT | UÇ (G3) | | §4.4 s.6 "CRESTOR®'un 40 mg dozunun bir fibratla (gemfibrozil, fenofibrat gibi) birlikte kullanılması kontrendikedir." + §4.5 s.9 "Bu tip hastalarda 5 mg dozla başlanmalıdır." "kontrendikedir" → CI, ama doza bağlı (P18 kural 10, karara bağlanmamış). |
| 5 | review + REVIEW | interactions[13] tikagrelor WARN | WARN | ONAY | | §4.5 s.9 yalnız PK ("EAA değerini 2,3 kat arttırdığı") + "göz önünde bulundurulmalıdır" → WARN (K140-6). Doz fiilli cümle §4.2 s.4'te; kılavuz etkileşim kaynağı olarak §4.3-4.5'i sayar, §4.2'yi saymaz. |
| 6 | okuyucu | bands[1] [30,60) WARN | WARN | UÇ (G3) | | §4.2 s.2 "Orta derecede böbrek yetmezliği olan hastalarda (kreatinin klerensi <60 mL/dk) başlangıç dozu olarak 5 mg önerilir. ... 40 mg'lık doz kontrendikedir." Günlük mg üst sınırı yok, DOSE_LIMIT olamaz (§4 bands); CI ile WARN arasındaki seçim doza bağlı kontrendikasyon sorusu. |
| 7 | okuyucu | pregnancy WARN | WARN | ONAY | | §4.6 s.12 "gebelikte kadınlarda kullanım için önerilmemektedir", "gerekli olmadıkça gebelik döneminde kullanılmamalıdır" → WARN (§4.0). "derhal kesilmelidir" sayısal eşiksiz; §4.0'da CI karşılığı yok; §4.3'te gebelik maddesi yok. |
| 8 | okuyucu + REVIEW | Tablo 1 "2 katı veya fazla" satırları DOSE_LIMIT | DOSE_LIMIT | ONAY | | s.9 başlık "Rosuvastatin dozunda ayarlama gerektiren etkileşimler" + "CRESTOR® dozları ayarlanmalıdır ... 5 mg ile başlanmalıdır"; satırlarda fiil yok, başlığın eylemi geçer (K155-2). |
| 9 | okuyucu | lab[2] CK [5,null) CI | CI | UÇ (G4) | | §4.4 s.5 "Bu hastaların CK düzeyleri ölçülmelidir. CK düzeyleri önemli ölçüde yükselirse (>5xULN) ... tedavi kesilmelidir" kas semptomlu hastada; atorvastatinde aynı yapıdaki 5 kat yazılmadı. |
| 10 | okuyucu | normal_max_mg_per_day 40 | 40 | ONAY | | §4.2 s.2 "dozun, maksimum doz olan 40 mg'a çıkarılması" açık maksimum (§4). KV önleme "kullanılan doz günde 20 mg" maksimum değil, çalışma dozu. |

## gabapentin_5d29ff6457f67300

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | okuyucu | bands max 1800/900/600/300 | aralık üst uçları | ONAY | | Tablo 2 "toplam günlük doz sınırları" 600-1.800, 300-900, 150-600, 150-300; üst uç günlük üst sınır, hesap gerekmez. |
| 2 | okuyucu | "≥80" bant yazılmadı | yok | ONAY | | "≥80 900-3.600" normal satır; K155-3. |
| 3 | okuyucu | conflicts dipnot a | var | ONAY | | Dipnot a s.4 "(kreatinin klirensi < 79 mL/dak) doz azaltılmalıdır" ile tablo "50-79" çelişkisi; §4 conflicts örneği aynen bu durum. |

## amoksisilin_ced2f155f583748d

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | interactions[8] antikoagülanlar WARN + [5] oral antikoagülanlar DOSE_LIMIT | iki satır | ONAY | | §4.4 s.7 "Antikoagülanlar eş zamanlı olarak reçete edildiğinde uygun izleme yapılmalıdır. ... oral antikoagülanların dozunda ayarlamalar gerekli olabilir". "Oral antikoagülanlar" yazım varyantı değil, alt sınıf: sınıf ile üyesi ayrı partner (K141-12). |
| 2 | okuyucu | bands[1] [10,31) WARN | WARN | ONAY | | s.4 "10 ila 30 Günde iki kez maksimum 500 mg": günlük mg yok, toplam hesaplanmaz (§2) → WARN + not (§4 bands). |
| 3 | okuyucu | hypersensitivity beta-laktam ajan, sefalosporin, karbapenem, monobaktam | 4 öğe | ONAY | | §4.3 s.5 "Herhangi bir beta-laktam ajana karşı (ör. sefalosporin, karbapenem veya monobaktam) şiddetli ani aşırı duyarlılık reaksiyonu"; §4.3'te kontrendikasyon olarak sayılan sınıf adları, belgenin ifadesiyle (§4 hypersensitivity). "şiddetli ani" koşulu not edilmiş. |
| 4 | okuyucu | interactions[5]-[7] oral antikoagülanlar, asenokumarol, varfarin DOSE_LIMIT | DOSE_LIMIT | ONAY | | §4.5 s.8 "oral antikoagülan dozunun ayarlanması gerekebilir" → K155-1. |
| 5 | okuyucu | oral kontraseptifler yazılmadı | yok | ONAY | | Cümle yalnız §4.6 s.8'de; kılavuz etkileşim kaynağını §4.3-4.5 ile sınırlar. |

## sefdinir_46a8e73e77fd15d8

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | okuyucu | bands[1] [30,null) NO_ISSUE | NO_ISSUE | ONAY | | s.2 "Kreatinin klirensi 30 mL/dakika olan kişilerde doz ayarlamasına gerek yoktur." ardından "<30" satırı; açık "doz ayarı gerekmez" (K155-3), "≥" kaybı notta. |
| 2 | okuyucu | probenesid, demir içeren ilaç WARN | WARN | ONAY | | Probenesid "EAA'sını iki katına çıkartır" yalnız PK (K140-6). Demir "absorpsiyonu ... %80 ve %31 oranında azalır" + 2 saat zamanlama → WARN; ad başlıktan aynen ("Demir içeren ilaç"). |

## kolsisin_c8779ddab46a957d

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | alkol yazılmadı | yok | UÇ (G6) | | §4.5 s.6 "Alkol ve kolşisinin bir arada kullanımı, özellikle alkoliklerde gastrointestinal toksisite riskini artırır." Kılavuz yalnız gıda ve bitkisel ürünü dışlıyor (K35); alkol için kural yok. |
| 2 | okuyucu | bands[1] [10,51) max 3 | 3 | UÇ (G8) | | §4.2 s.2 "Profilaktik kullanım için: Günde bir defa 1 film kaplı tablet. Akut atak tedavisinde: Normal dozun yarısı (günde en fazla 3 mg)." İki endikasyonda farklı üst sınır; bant için kılavuzda endikasyon kuralı yok (normal_max'taki "birden çok endikasyonda farklıysa yazma" kuralı banda uzanıyor mu belirsiz). |
| 3 | okuyucu | pregnancy CI | CI | UÇ (G7) | | §4.3 s.3 "Gebelikte kullanımı kontrendikedir." vs §4.6 s.7 AAH'de "klinik olarak gerekliyse ilacın uygulanması düşünülmelidir", gutta "kaçınılmalıdır" (WARN). Kılavuz `pregnancy`'yi "§4.6'daki gebelik hükmü" diye tanımlıyor ama §4.3'teki açık kontrendikasyonu nasıl tartacağını söylemiyor. |
| 4 | okuyucu | orta CYP3A4 inhibitörleri yazılmadı | yok | ONAY | | Yalnız §4.2 s.3'te ("orta veya güçlü bir CYP3A4 inhibitörü ... azaltılmalı"); etkileşim kaynağı §4.3-4.5 (§4 interactions). |

## aripiprazol_6bbd5b8a01f2d914

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | interactions[25] "aripiprazol konsantrasyonunu yükselttiği bilinen ilaçlar" | WARN | ONAY | | §4 interactions: "KÜB sınıf yazarsa sınıf adı aynen yazılır; sınıfı etkene SEN açmazsın (tablo elle kurulur)". Tanımlayıcı sınıf adını dışlayan kural yok; aynı belgede [2] "QT uzaması ... sebep olduğu bilinen ilaçlar" da aynı türde. |
| 2 | review + okuyucu | interactions[22]-[24] serotonerjik ilaçlar, SSRI, SNRI | WARN | ONAY | | §4.5 s.9 "serotonin sendromu vakaları ... SSRI/SNRI gibi diğer serotonerjik ilaçlar ... ile birlikte kullanılan vakalarda gözlenmektedir": etkileşim riski bildirimi → WARN ("etkisi artabilir"); K141-10 §4.4 risk listesi içindir, bu §4.5; örnekler ayrı partner (K140-3). |
| 3 | okuyucu | zayıf CYP3A4/CYP2D6 sınıf satırı yazılmadı | yok | ONAY | | s.8 "Zayıf CYP3A4 (ör., diltiazem ya da essitalopram) ya da CYP2D6 inhibitörleri": "zayıf CYP3A4 inhibitörleri" metinde aynen geçmiyor; "KÜB'de aynen geçmeyen ad kurma" (K142-16, K147-3). |
| 4 | okuyucu | karbamazepin, kuvvetli CYP3A4 indükleyicileri DOSE_LIMIT | DOSE_LIMIT | ONAY | | s.8 "MADEPZOL dozu iki katına çıkartılmalıdır", "benzer doz artırılması uygulanmalıdır" → K155-1 ("iki katına çıkarılmalı" listede). |

## siprofloksasin_01445c1ad6afe609

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | field_sources interactions[2] alıntısı | "Bu nedenle bu grup ilaçlarla birlikte CİPRONATİN kullanımından kaçınılmalıdır." | DÜZELT | §4.4 s.10 "Uzun QT sendromu / Torsades de Pointes'e neden olabilen ilaçlar ile birlikte siprofiloksasin kullanımı sonrasında, uzun QT sendromu veya Torsades de Pointes riski artmaktadır. Bu nedenle bu grup ilaçlarla birlikte CİPRONATİN kullanımından kaçınılmalıdır." | §3: "Bir alıntı tek başına o alanı desteklemelidir (alan değeri alıntıdan okunabilmeli)"; eski alıntıda partner adı yoktu. Değer değişmedi (WARN). |
| 2 | review | field_sources interactions[23] siklosporin | "Bu nedenle bu hastaların ... kontrol edilmelidir." | DÜZELT | §4.5 s.14 "Siprofloksasin ile siklosporin içeren ürünlerin birlikte kullanıldığı hastaların serum kreatinin düzeyinde geçici yükselme gözlenmektedir. Bu nedenle ... (haftada iki kere) kontrol edilmelidir." | §3 (aynı gerekçe). |
| 3 | review | field_sources interactions[29] duloksetin | "...eş zamanlı kullanımda benzer etkiler beklenebilir" | DÜZELT | §4.5 s.14 "Klinik çalışmalarda duloksetin ile güçlü CYP1A2 inhibitörü fluvoksaminin birlikte kullanımının, duloksetinin EAA ve Cmaks değerlerinde artışa yol açabileceğini göstermiştir. Siprofloksasin ile olası bir etkileşime ait klinik veri olmamasına rağmen, eş zamanlı kullanımda benzer etkiler beklenebilir" | §3. |
| 4 | review | field_sources interactions[37] olanzapin | "Siprofloksasin ile birlikte bu molekülleri ... izlenmeli ..." | DÜZELT | §4.4 s.12 "Siprofloksasin CYPlA2'yi inhibe eder ve dolayısıyla bu enzim ile metabolize olan eş zamanlı uygulanan maddelerin (örn.teofilin, klozapin, olanzapin, ...) serum konsantrasyonunun artmasına neden olabilir. Siprofloksasin ile birlikte bu molekülleri kullanan hastalar, doz aşımı bulguları açısından izlenmeli" | §3. |
| 5 | okuyucu | bands[0] [null,30) DOSE_LIMIT 500 | DOSE_LIMIT 500 | ONAY | | §4.2 s.5 "<30 ... 24 saatte bir 250-500 mg": 24 saatte tek doz günlük dozun kendisi, çarpma yok (§2 hesap yasağı uygulanmaz); aralığın üst ucu. WARN okuması notta. |
| 6 | okuyucu (K155) | ">60 Bkz. Genel Doz" bandı silindi | yok | ONAY | | K155-3 ("Bkz. genel doz" normal satır, bant yazılmaz). |
| 7 | okuyucu | metoklopramid yazılmadı | yok | ONAY | | §4.5 s.13 "absorbsiyonunu hızlandırır ... Ancak siprofloksasinin biyoyararlanımı üzerine etkisi yoktur": EAA/Cmaks değişikliği yok (K140-6 tetiklenmez), "etkisi yoktur" (K142-14). |

## pregabalin_722f6f649fbedd71

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review + REVIEW | interactions[6] (yeni [5]) hipoglisemik ilaçlar | DOSE_LIMIT | UÇ (G10) | | §4.4 s.3 "pregabalin tedavisi nedeniyle kilo artışı görülen diyabet hastalarında, hipoglisemik ilaçların dozu tekrar gözden geçirilmelidir." Doz fiili var (K155-1 "yeniden değerlendirilmeli" → DOSE_LIMIT), ama koşul hasta durumu (kilo artışı); K140-4 hasta durumu cümlelerini dışlıyor, eylemli olanı açıkça kapsamıyor. |
| 2 | review + okuyucu | interactions[0] anti-spastik ajanlar | WARN | DÜZELT | satır silindi; not "interactions" altına | §4.4 s.5 "Spinal kord hasarına bağlı santral nöropatik ağrı tedavisinde ... advers reaksiyonların görülme sıklığı artmıştır. Bu artış tedavide birlikte kullanılan diğer ilaçların (anti-spastik ajanlar gibi) ilave etkisi ile oluşabilir." Hasta popülasyonuna bağlı, eylemsiz risk açıklaması: K140-4, K141-10 "çift sayılmaz; yazılmaz, gerekirse not". Diğer interactions indeksleri ve notları bir kaydırıldı. |
| 3 | review + okuyucu | interactions[2] (yeni [1]) partner adı | "opioidler" | DÜZELT | "opioid analjezikler"; alıntı §4.4 s.5 "Pazarlama sonrası deneyimlerde, pregabalinin opioid analjezikler gibi konstipasyon yapma potansiyel olan ilaçlar ile birlikte kullanımı ... bildirilmiştir." | K146 D18 "aynı sınıfın belge içi yazım varyantları tek partnerdir: belgede ilk geçen ifade yazılır, diğer yazımlar nota düşer"; ilk geçen yazım s.5 "opioid analjezikler" (sınıf örneği, K140-3 "aynı eylem, aynı alıntı"). Eylem WARN kaldı; "opioidlerle ... dikkatli olunması önerilir" cümlesi nota düştü. |
| 4 | okuyucu (K155) | [60,null) DOSE_LIMIT 600 bandı silindi | yok | ONAY | | Tablo 1 ilk satır ("  60" → ≥60, 150-600) normal doz satırı; K155-3. |

## parasetamol_1354a8106f3182a7

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review | field_sources interactions[13] oral antikoagülanlar | "Bu nedenle, ilacın birlikte kullanıldığı süre boyunca ... INR değerleri yakından izlenmelidir." | DÜZELT | §4.5 s.6 "Antikoagülanlar: Parasetamol enjeksiyonunun (günde 4 gr, en az 4 gün) oral antikoagülanlar ile birlikte kullanılması INR değerlerinde sapmalara neden olabilir. Bu nedenle, ... INR değerleri yakından izlenmelidir." | §3: alıntı tek başına alanı desteklemeli; eski alıntıda partner adı yoktu. Değer değişmedi (WARN). |
| 2 | review | interactions[8] antikoagülanlar DOSE_LIMIT + [13] oral antikoagülanlar WARN | iki satır | ONAY | | s.6 "antikoagülanlarla (kumarin veya indandion türevi) ... antikoagülan doz ayarlaması gerekli olabilir" ile "oral antikoagülanlar ... INR ... izlenmelidir": sınıf ve alt sınıf ayrı partner (K141-12), yazım varyantı değil. |
| 3 | review + okuyucu | normal_max_mg_per_day 4000 | 4000 | UÇ (G9) | | §4.2 s.2 >50 kg "Maksimum günlük doz 4 g'ı aşmamalıdır."; ≤50 kg mg/kg ve 2-3 g tavanları. Kılavuz "mg/kg ise yazma" diyor; yetişkin >50 kg satırı mutlak g veriyor, kiloya bölünmüş tablo için kural yok (P18 kural 8). |
| 4 | okuyucu | bands[0] "≤30" → [null,31) | 31 | ONAY | | §4.2 s.3 "(kreatinin klirensi ≤30 mL/dak)": "≤a" kapalı uç, tamsayı ölçüde yarı açık aralıkta upper=a+1 ("a-b" → b+1 emsali, §4 bands). |
| 5 | okuyucu | probenesid, antikoagülanlar, salisilatlar DOSE_LIMIT | DOSE_LIMIT | ONAY | | Probenesid "dozunun azaltılması düşünülmelidir", antikoagülan "doz ayarlaması gerekli olabilir" → K155-1. Salisilatlar "kombine dozunun tek başına önerilen ... dozu aşmaması önerilir" doz üst sınırı → DOSE_LIMIT. |

## spironolakton_2a0cd238f8d74ccc

| no | kaynak | alan | mevcut | karar | yeni değer | gerekçe |
|---|---|---|---|---|---|---|
| 1 | review + okuyucu | measure SCr, bands[0] [4,null) CI | SCr [4,null) CI | UÇ (G12) | | §4.4 s.5 (Şiddetli Kalp Yetmezliğinde Hiperkalemi) "serum kreatinini > 4 mg/dL olan hastalarda tedavi durdurulmalı ya da bırakılmalıdır" vs §4.3 s.3 "ciddi böbrek fonksiyon bozukluğunda" kontrendike (KDIGO [null,30), GFR). Tek kayıtta tek ölçü; kılavuz sayısal ölçü ile sözel KDIGO ölçüsü çatışmasını çözmüyor. K149-1 (altın belge) emsal: SCr kalmıştı. |
| 2 | review + REVIEW | interactions[16] digoksin | DOSE_LIMIT | UÇ (G1) | | §4.5 s.6 "Eğer digoksin doz ayarlaması gerekiyorsa, hasta artan veya azalan digoksin etkisi nedeniyle yakından takip edilmelidir." Doz fiili yalnız koşul yan cümlesinde, ana fiil takip (rosuvastatin 1 ile aynı soru). |
| 3 | okuyucu | lab K [5,null) CI yazılmadı | yok | UÇ (G13) | | §4.4 s.5 "Serum potasyumu > 5 mEq/L ... tedavi durdurulmalı". §4 lab "KÜB başka birim veriyorsa dönüştürme, yazma ve not düş" yazmamayı söylüyor; K149-1 (altın) emsali K [5,∞) CI yazdı (K+ için 1 mEq/L = 1 mmol/L). |
| 4 | okuyucu | §4.3 s.4 hiperkalemi cümlesi 8 partner WARN | WARN | ONAY | | "...birlikte kullanımı şiddetli hiperkalemiye neden olabilir.": maddenin kendi fiili "neden olabilir" (WARN); kontrendike listesinin maddesi değil, cümle "kontrendikedir" fiili taşımıyor (§4.0). |
| 5 | okuyucu | interactions[2] ACE inhibitörleri WARN | WARN | UÇ (G11) | | §4.5 s.5 "özellikle böbrek yetersizliği tespit edilmiş olan hastalarda, SPYLACTON ile birlikte düzenli olarak kullanılmamalıdır." Koşulsuz değil (CI değil), "gerekmedikçe" de değil; nitelenmiş yasak §4.0 tablosunda yok (P18 kural 10). |
| 6 | okuyucu | interactions[25] lityum WARN | WARN | UÇ (G11) | | §4.5 s.7 "Lityum genellikle diüretiklerle birlikte verilmemelidir." "genellikle" niteliği; 5 ile aynı soru. |
| 7 | okuyucu | oral potasyum takviyeleri ayrı CI partner değil | potasyum sağlayıcılar WARN içinde | UÇ (G14) | | §4.4 s.5 "Serum potasyumu > 3,5 mEq/L olan hastalarda oral potasyum takviyeleri kullanılmamalıdır." Lab eşiğine bağlı koşullu kontrendikasyon (kural 10) + mEq/L; alt sınıf mı (K141-12, ayrı partner) yazım varyantı mı (D18) kılavuzda yok. |

## Ortak UÇ soruları

- **G1, K155-1 kapsamı:** Doz fiili yalnız koşul yan cümlesindeyse ("doz yükseltilirse dikkatli olunmalı", "doz ayarlaması gerekiyorsa takip edilmeli") ya da eş ilacın dozu yalnız "dikkate alınmalı" deniyorsa: a) DOSE_LIMIT (K155-1 lafzı) / b) WARN (ana fiil dikkat/takip). Rosuvastatin [35]-[39], [7], [45]; spironolakton [16].
- **G3, doza bağlı kontrendikasyon:** "40 mg dozu X ile / orta böbrek yetmezliğinde kontrendikedir": a) CONTRAINDICATED / b) DOSE_LIMIT (etkileşim) ya da WARN (bant, mg yok). Rosuvastatin [3]-[5], bands[1].
- **G4, semptom koşullu CK eşiği:** "semptom varsa CK ölç; >5×ÜSN ise kes": a) lab [5,null) CI yaz / b) yazma, not. Rosuvastatin lab[2] (yazılı), atorvastatin lab[2] (5 yazılmadı, 10 koşulsuz).
- **G5, "Özel öneri yok(tur)" tablo satırı:** a) K142-14 gibi yazılmaz (atorvastatin OC çıkar) / b) PK değişikliği varsa WARN (kolestipol, antasid, efavirenz, amlodipin eklenir). Atorvastatin.
- **G6, alkol:** a) yazılmaz (K35 gıda gibi) / b) WARN partner. Kolsisin (aynı durum aripiprazol, gabapentin, spironolakton, parasetamol notlarında).
- **G7, gebelik §4.3 CI ile §4.6 WARN:** a) §4.3 CI (en ağır) / b) §4.6 WARN (alan tanımı). Kolsisin.
- **G8, böbrek bandında endikasyona göre farklı max:** a) açık günlük mg 3 / b) profilaksi 0,5 / c) WARN. Kolsisin bands[1].
- **G9, kiloya bağlı normal_max:** a) >50 kg satırı 4000 / b) null. Parasetamol.
- **G10, hasta durumuna bağlı eylemli doz cümlesi:** a) DOSE_LIMIT partner / b) yazma (K140-4). Pregabalin hipoglisemik ilaçlar.
- **G11, nitelenmiş yasak ("genellikle", "özellikle X hastada", "düzenli olarak kullanılmamalı"):** a) WARN / b) CONTRAINDICATED. Spironolakton ACE inhibitörleri, lityum.
- **G12, spironolakton ölçüsü (K149-1 emsal):** a) SCr [4,null) CI / b) GFR [null,30) CI, SCr>4 nota.
- **G13, K mEq/L (K149-1 emsal):** a) yazma (kılavuz birim kuralı) / b) K [5,null) CI.
- **G14, lab koşullu kontrendike alt sınıf:** a) potasyum sağlayıcılar WARN içinde kalır / b) "oral potasyum takviyeleri" ayrı CI partner. Spironolakton.

## Sayılar

- Toplam karar: 62
- ONAY: 35
- DÜZELT: 7 (siprofloksasin 4 alıntı, parasetamol 1 alıntı, pregabalin 1 satır silme + 1 partner adı)
- UÇ: 20 (13 ortak soru grubunda)

## K156 turu

Yazarın K156 (1)-(12) kuralları 11 belgenin tamamına uygulandı; yalnız UÇ satırlarına değil, belgenin bütün alanlarına. 20 UÇ kapandı, kalan UÇ: **0**. Hepsinde `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0 (alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).

### Değişiklikler

| belge | madde | eski → yeni | K156 maddesi / gerekçe |
|---|---|---|---|
| atorvastatin | interactions[1] fusidik asit | CONTRAINDICATED → WARN | K156-4: "fusidik asidin sistemik formülasyonları ile birlikte ya da ... 7 gün boyunca kullanılmamalıdır" uygulama yolu ve zamanla nitelenmiş yasak |
| atorvastatin | lab[3] CK | yok → [5,10) WARN, ÜSN katı | K156-12 (G4): "Eğer bu semptomlar ... ortaya çıkarsa ... (>NÜS'ün 5 katı) tedavi kesilmelidir" semptom koşullu durdurma → WARN (K156-4 yönü); koşulsuz 10× [10,null) CI kalır |
| atorvastatin | interactions[42] efavirenz | WARN → silindi | K156-12 (G5): Tablo 1 "Özel öneri yoktur"; başka pasajda yalnız eylemsiz PK. Çifte özgü "Özel öneri yok(tur)" + eylemsiz PK → yazılmaz (K142-14/K156-5 yönü); sınıf "CYP3A4 indükleyiciler" kalır |
| atorvastatin | interactions[47] oral kontraseptifler | WARN → silindi | K156-12 (G5): §4.5 yalnız PK artışı, Tablo 2 "Özel öneri yok" |
| atorvastatin | alkol | yazılmadı (değişmedi) | K156-2: yalnız §4.4'te hasta koşulu ("önemli miktarlarda alkol tüketen ... hastalarda"); K156-1'in istediği etkileşim cümlesi yok |
| rosuvastatin | interactions[2] fusidik asit | CONTRAINDICATED → WARN | K156-4 (atorvastatinle aynı ifade ve karar) |
| rosuvastatin | interactions[3] fibratlar, [5] fenofibrat | DOSE_LIMIT → WARN | K156-4: "40 mg dozunun bir fibratla ... kontrendikedir" doza nitelenmiş yasak; "5 mg dozla başlanmalıdır" başlangıç dozudur, doz sınırı değil |
| rosuvastatin | interactions[4] gemfibrozil | DOSE_LIMIT (değişmedi) | Açık doz sınırı: "gemfibrozil ile 20 mg'lık CRESTOR® dozu" (K155-2 başlığı altı, ana yönerge "ayarlanmalıdır") |
| rosuvastatin | interactions[7] ezetimib | DOSE_LIMIT → WARN; alıntı §4.4 s.5 | K156-3: "<2 kat" grubunun cümlesinde ana fiil "dikkatli olunmalıdır"; §4.4 "birlikte kullanımları sırasında dikkatli olunmalıdır" |
| rosuvastatin | interactions[8] proteaz inhibitörleri | DOSE_LIMIT → WARN | K156-3: "CRESTOR® dozu ayarlanmadığı sürece önerilmemektedir"; doz sözcüğü koşulda, ana fiil "önerilmemektedir". Üyeler (atazanavir, lopinavir, ritonavir "10 mg ile sınırlandırılmalıdır") DOSE_LIMIT kalır |
| rosuvastatin | interactions[35]-[39] eltrombopag, darunavir, tipranavir, dronedaron, itrakonazol | DOSE_LIMIT → WARN | K156-3: "başlangıç dozu azaltılmak zorunda değildir ancak ... yükseltilirse dikkatli olunmalıdır" |
| rosuvastatin | interactions[45] oral kontraseptifler | DOSE_LIMIT → WARN | K156-3: ana fiil "dikkate alınmalıdır", doz ayarı ana yönerge değil |
| rosuvastatin | pregnancy | WARN → CONTRAINDICATED (+conflicts) | K156-11: §4.6 "Gebelik fark edilir edilmez Crestor tedavisi derhal kesilmelidir" |
| rosuvastatin | lab[2] CK [5,null) | CONTRAINDICATED → WARN | K156-12 (G4): yalnız kas semptomlu, CK'sı ölçülen hastada → nitelenmiş durdurma; atorvastatin lab[3] ile tutarlı |
| rosuvastatin | bands[1] [30,60) | WARN (değişmedi) | K156-4: "40 mg'lık doz kontrendikedir" |
| rosuvastatin | alkol | yazılmadı (değişmedi) | K156-2: yalnız risk listeleri ve hasta koşulu |
| amoksisilin | interactions[8] antikoagülanlar | WARN → DOSE_LIMIT; alıntı §4.4 s.7 doz cümlesi | K156-6: "oral antikoagülanlar" ile eş ad; ilk geçen ad "antikoagülanlar" (§4.4), ağır eylem DOSE_LIMIT |
| amoksisilin | interactions[5] oral antikoagülanlar | DOSE_LIMIT → silindi (birleşti) | K156-6 |
| amoksisilin | normal_max_mg_per_day | null → 6000 | K156-8: Lyme geç evre "maksimum 6.000 mg/gün'e kadar" en yüksek erişkin maksimum; endikasyon koşulu nota |
| sefdinir | interactions[7] güçlü etkili diüretikler | WARN → silindi (birleşti) | K156-6: "yüksek doz kıvrım diüretikleri (ör: furosemid)" (§4.4, ilk) ile eş ad; tek partner "kıvrım diüretikleri" |
| kolsisin | interactions[39] alkol | yok → WARN | K156-1 (G6): §4.5 s.6 "gastrointestinal toksisite riskini artırır" eylemsiz |
| kolsisin | pregnancy | CONTRAINDICATED (değişmedi) | K156-11 (G7): §4.3 "Gebelikte kullanımı kontrendikedir" en ağır hüküm; conflicts'ta zaten var |
| kolsisin | bands[1] max 3 | 3 (değişmedi) | K156-12 (G8): bantta açık günlük mg olan en yüksek erişkin değer (K156-8 yönü); profilaksi 0,5 mg nota |
| kolsisin | normal_max_mg_per_day | null (değişmedi) | K156-12: "toplam 6 mg'lık maksimum doz" atak başına toplam, günlük birim değil; alıntı da iki sayfaya bölünüyor |
| gabapentin | interactions[5] alkol | yok → WARN | K156-1: §4.5 s.8 "Alkol ya da merkezi etkili ilaçlar ... şiddetlendirebilir" |
| aripiprazol | interactions[26] stimulanlar | WARN → silindi | K156-2: §4.4 "ADHD komorbiditesi olan hastalar" başlığı altındaki madde |
| aripiprazol | interactions[26] alkol | yok → WARN | K156-1: §4.5 s.7 "alkolle birlikte alındığı zaman dikkatli olunmalıdır"; s.9 "kaçınmaları bildirilmelidir" |
| aripiprazol | normal_max_mg_per_day | null → 30 | K156-8: "Günlük maksimum doz 30 mg'ı aşmamalıdır" (alıntı s.2 kısmı); depresyon eklemesinde 15 mg nota |
| pregabalin | interactions[5] hipoglisemik ilaçlar | DOSE_LIMIT → silindi | K156-2 (G10): "kilo artışı görülen diyabet hastalarında" hasta koşuluna bağlı madde |
| pregabalin | interactions[5] etanol | yok → WARN | K156-1, K156-5: PK etkileşimi yok, "etanol ve lorazepamın etkilerini güçlendirebilir" |
| pregabalin | bands[0..2] max_mg_per_day | 75/150/300 → 25/50/75 (koordinatör düzeltmesiyle geri alındı, aşağıya bakın) | K156-8: "bantlarda titrasyon öncesi sınır alınır" → Tablo 1 "Başlangıç Dozu" sütunu (15-<30'da 25-50'nin üst ucu); titre edilmiş maksimum nota |
| parasetamol | interactions[13] oral antikoagülanlar | WARN → silindi (birleşti) | K156-6: "antikoagülanlar" (ilk geçen, DOSE_LIMIT) ile eş ad |
| parasetamol | interactions[14] alkol | yok → WARN | K156-1, K156-6: §4.5 "etanol" ("dikkatli olunmalıdır") ve "kronik alkolikler ... uyarılmalıdırlar"; ilk geçen ad "Alkol" (§4.2) |
| parasetamol | normal_max_mg_per_day | 4000 (değişmedi) | K156-8 (G9): >50 kg "Maksimum günlük doz 4 g'ı aşmamalıdır"; kilo koşulu nota |
| spironolakton | measure SCr, bands[0] [4,null) CI | değişmedi | K156-9 (G12): K149-1 emsali aynen |
| spironolakton | lab[0] K | yok → [5,null) CONTRAINDICATED, uln false | K156-9 (G13): 1 mEq/L = 1 mmol/L |
| spironolakton | interactions[29] oral potasyum takviyeleri | yok → WARN | K156-9 (G14): §4.4 s.5 "Serum potasyumu > 3,5 mEq/L olan hastalarda oral potasyum takviyeleri kullanılmamalıdır" |
| spironolakton | interactions[16] digoksin | DOSE_LIMIT → WARN | K156-3 (G1): ana fiil "yakından takip edilmelidir" |
| spironolakton | interactions[2] ACE inhibitörleri, [25] lityum | WARN (değişmedi) | K156-4 (G11): "özellikle ... düzenli olarak kullanılmamalıdır", "genellikle ... verilmemelidir" |
| spironolakton | interactions[1] potasyum tutucu diüretikler | WARN; alıntı §4.4 s.5 → §4.3 s.4 | K156-2: §4.4 cümlesi şiddetli kalp yetmezliği hasta koşuluna bağlı; eylem aynı (WARN) |
| spironolakton | interactions[30] alkol | yok → WARN | K156-1: §4.5 s.6 "ortostatik hipotansiyon potansiyelinde artış olabilir" |
| siprofloksasin | — | değişiklik yok | Alkol, eş ad, nitelenmiş CI ve hasta grubu taraması: uygulanacak durum çıkmadı (kortikosteroidler "kaçınılmalıdır" ayrı eylem cümlesi; açık maksimum doz yok) |

### K156-12 tekil kararları

- **Statinlerde semptom koşullu CK 5×:** lab WARN olarak yazıldı (atorvastatin [5,10), rosuvastatin [5,null)). Koşulsuz eşik CI kalır (atorvastatin 10×).
- **"Özel öneri yok(tur)" tablo satırı:** Çifte özgü bu hüküm varsa ve başka pasajda eylem fiili yoksa çift yazılmaz. Atorvastatinde efavirenz ve oral kontraseptifler silindi; nelfinavir ve fosamprenavir başka yerde açık doz sınırı taşıdığı için DOSE_LIMIT kaldı.
- **Statin transaminaz 3×ÜSN (§4.3):** CI kaldı. "açıklanamayan / inatçı / devamlı" eşiğin tanımıdır, ayrı bir hasta koşulu değildir.
- **Kolsisin bands[1]:** 3 mg/gün kaldı (açık en yüksek erişkin günlük değer).
- **Kolsisin normal_max:** null kaldı (6 mg atak başına toplam, günlük birim değil).

### Koordinatör düzeltmesi (K156-8)

| belge | madde | eski → yeni | gerekçe |
|---|---|---|---|
| pregabalin | bands[0..2] max_mg_per_day | 25/50/75 → 75/150/300 (geri alındı) | K156-8'in ilk cümlesi önceliklidir: Tablo 1'de açık "Maksimum Doz (mg/gün)" sütunu var. "Titrasyon öncesi sınır" yalnız açık maksimumu olmayan bantlar içindir (memantin). Başlangıç dozları nota yazıldı. |

Fusidik asit (atorvastatin, rosuvastatin) WARN kalır; yazara sorulacak.

### K156 turu sayıları

- Değişen kayıt (düzeltme sonrası): 35 (atorvastatin 4, rosuvastatin 13, amoksisilin 3, sefdinir 1, kolsisin 1, gabapentin 1, aripiprazol 3, pregabalin 2, parasetamol 2, spironolakton 5, siprofloksasin 0)
- Kapanan UÇ: 20 · kalan UÇ: 0

## K157 turu

K157 (1)-(2) 11 belgeye uygulandı; (3) seftriakson bu kümede yok. Hepsinde `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0. Kalan UÇ: 0.

| belge | madde | eski → yeni | K157 maddesi / gerekçe |
|---|---|---|---|
| atorvastatin | interactions[1] fusidik asit | WARN → CONTRAINDICATED | K157-1: "sistemik formülasyonları" partneri tanımlıyor; "7 gün boyunca" yasağı uzatıyor |
| rosuvastatin | interactions[2] fusidik asit | WARN → CONTRAINDICATED | K157-1 (aynı gerekçe) |
| atorvastatin | interactions[28] ad | "hepatit C (HCV) tedavisinde kullanılan antiviraller" → "HCV tedavisinde kullanılan bazı antiviraller" | K157-2: taşınan DOSE_LIMIT cümlesindeki yazım (§4.5 s.8); ilk yazım nota |
| atorvastatin | interactions[40] ad | "taşıyıcı proteinlerin inhibitörleri" → "transport proteinlerinin inhibitörleri" | K157-2: DOSE_LIMIT pasajındaki yazım (§4.5 s.8) |
| amoksisilin | interactions[7] ad + alıntı | "antikoagülanlar" → "oral antikoagülanlar"; alıntı "İstenen antikoagülasyon seviyesini korumak için oral antikoagülanların dozunda ayarlamalar gerekli olabilir" (§4.4 s.7) | K157-2: DOSE_LIMIT cümlesindeki yazım |
| parasetamol | interactions[8] ad | "antikoagülanlar" → "antikoagülan" | K157-2: "antikoagülan doz ayarlaması gerekli olabilir" (§4.5 s.6) |
| pregabalin | interactions[1] ad + alıntı | "opioid analjezikler" → "opioidler"; alıntı "MMS depresyonu riski nedeniyle opioidlerle birlikte pregabalin reçete edilirken dikkatli olunması önerilir" (§4.4 s.5) | K157-2: eylem cümlesindeki yazım (konstipasyon pasajı eylemsiz) |
| kolsisin | interactions[11] ad | "ketokonazol" → "ketakonazol" | K157-2: DOSE_LIMIT cümlesindeki yazım (s.6); yazım düzeltilmez (K142-16) |
| aripiprazol | interactions[3] ad | "güçlü CYP2D6 inhibitörleri" → "kuvvetli CYP2D6 (kinidin) inhibitörleri" | K157-2: "diğer kuvvetli CYP2D6 (kinidin) inhibitörlerinin ... benzer doz azaltması uygulanmalıdır" (s.8) |

Yeniden taranıp değişmeyenler:
- **K157-1, WARN kalanlar.** Rosuvastatin fibratlar, fenofibrat ve bands[1] ("40 mg dozu", doz koşulu). İki statinde CK 5× (semptom koşulu). Spironolakton ACE inhibitörleri ("özellikle ... düzenli olarak") ve lityum ("genellikle"). Gabapentin antasit ("2 saat geçmeden", ara). Siprofloksasin kortikosteroid tendinopati cümlesi (koşul).
- **K157-2, ad aynı kalanlar.**
  - Sefdinir "kıvrım diüretikleri": taşınan WARN eyleminin cümlesi (§4.4 "dikkatle takip edilmelidir") bu yazımı taşıyor.
  - Kolsisin "P-gp inhibitörleri" ve "güçlü CYP3A4 inhibitörleri": DOSE_LIMIT cümlesindeki tekil "bir P gp inhibitörü" ve "güçlü bir CYP3A4 inhibitörü" farklı ad değil, aynı adın çekimi.
- **Satır sayısı.** K157 turunda değişen kayıt 9.

## K158

- Kolsisin interactions[11] adı "ketakonazol" → "ketokonazol" (belgede s.5'te doğru yazım geçiyor); hatalı biçim nota, alıntı aynen; validate çıkış 0. Diğer 10 belgede yazım hatalı adlar (rosuvastatin "fostamatnib", "febukstat"; aripiprazol "nevirafin"; parasetamol "diflünizal"; spironolakton "kolostiramin") belgede doğru yazımla geçmiyor, K158 gereği kalır.
