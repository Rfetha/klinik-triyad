# K153 ön-dolum onay kararları — C grubu (10 belge)

Karar ajanı: opus-karar-C (K148 yolu; K139, K153, K154, K155). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md`.
Girdiler: review C (`review-C.md`), okuyucu uç durumları (`okuyucu-uc-durumlar.md`, opus-5 ve opus-6 bölümleri, K155 REVIEW satırları).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kılavuz kuralıyla değiştirildi) · **UÇ** (kılavuz iki yönü de destekliyor ya da yeni kural gerekiyor; değer değişmedi, yazara sorulur). UÇ satırlarındaki `G1`-`G9` sonda gruplanan ortak sorulardır.
Doğrulama: 10 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0 (şema 1/1, alıntısı eksik/yanlış 0, metinde bulunmayan alıntı 0).

## risperidon_3adfb6ba0cbafaa6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[5] "santral sinir sistemi depresanı" | WARN → **UÇ** (G1) | — | §4.4 s.10 "Eş zamanlı olarak santral sinir sistemi depresanı kullanan hastalar ile uyku apnesi öyküsü olan ... hastalarda RİXPER kullanılırken dikkatli olunmalıdır." Eylemli hasta grubu listesi içinde ilaç kullanımı. Kılavuz: "ilaç-ilaç çifti ... §4.4'te geçiyorsa alınır" ve risk listesi dışlaması yalnız "eylemsiz" için (K141-10); öte yandan "hasta durumu cümleleri çift sayılmaz" (K140-4). |
| 2 | review Important, okuyucu opus-5 #2 | interactions[38] fenotiyazinler, [41] beta blokörler | WARN → **UÇ** (G2) | — | §4.5 s.13 "Fenotiyazinler, risperidonun plazma konsantrasyonlarını arttırabilirler ancak aktif antipsikotik fraksiyonun konsantrasyonunu etkilemezler." K140-6: eylemsiz PK değişikliği WARN; K142-14 dışlama listesinde ("klinik önem taşımaz", "klinik olarak önemli değişiklik beklenmez") bu ifade birebir yok. Silmek K142-14'ü genişletmek olur. |
| 3 | review Minor | field_sources interactions[0] (furosemid) | alıntı partner adı içermiyor → **DÜZELT** | alıntı: "Furosemid+risperidon ile tedavi edilen hastalarda mortalitedeki artış dört klinik çalışmanın iki tanesinde gözlenmiştir." (§4.4 s.6) | §3 "Bir alıntı tek başına o alanı desteklemelidir". Eski alıntı ("bu kombinasyonun ... değerlendirilmelidir") furosemid adını taşımıyordu. Yeni alıntı partneri ve riski (WARN) birlikte verir; eylem cümlesi nota yazıldı. Değer (WARN) değişmedi. |
| 4 | review Minor | interactions[1] "güçlü diüretikler" | → **ONAY** | — | §4.4 s.6 "diğer güçlü diüretiklerle". "güçlü diüretikler" metinde birebir alt dizi olarak geçer; çekim eki ve "diğer" nicelik sözcüğü ad değildir (kılavuz §4 hypersensitivity örneği "sülfonamidlere → sülfonamidler"). KÜB'de geçmeyen ad kurulmadı (K142-16). |
| 5 | okuyucu opus-5 #1 | interactions[27]-[33] CYP2D6 / CYP3A4-P-gp | DOSE_LIMIT → **ONAY** | — | §4.5 s.12 "RİXPER dozu doktorunuz tarafından tekrar değerlendirilmelidir." K155-1 listesinde "yeniden değerlendirilmeli" açıkça DOSE_LIMIT. |
| 6 | okuyucu opus-5 #3 | interactions[2] antihipertansif tedavi | WARN → **ONAY** | — | §4.4 s.7 "Risperidon ve antihipertansif tedavinin birlikte kullanımı ile pazarlama sonrası klinik açıdan önemli hipotansiyon gözlenmiştir." T3 satır 413: "etkisi artabilir" türü klinik etki → WARN; dışlama ifadesi yok. Nicelik sözcükleri için no 4. |
| 7 | okuyucu opus-5 #4 | normal_max_mg_per_day | null → **ONAY** | — | §4.2: şizofrenide 16 mg ("Günde 16 mg’ın üzerindeki ... kullanılmamalıdır"), bipolar manide 1-6 mg, otizmde farklı. Kılavuz §4: "birden çok endikasyonda farklıysa yazma, not düş"; not var. |
| 8 | review (olanzapin maddesinde 3 belge için) | interactions (alkol) | yazılmadı → **UÇ** (G5) | — | §4.5 s.11 "Risperidon, alkol, opiatlar, antihistaminikler ve benzodiazepinleri de içeren diğer merkezi sinir sistemini etkileyen maddelerle ... dikkatli olunmalıdır." Kılavuzda alkol için hüküm yok (yalnız "gıda ve bitkisel ürün yazılmaz"). |

## montelukast_ffb2d38976de60d0

Review "bulgu yok"; okuyucu uç durumu yok. Karar gerektiren madde yok; belge olduğu gibi kalır (validate çıkış 0).

## varfarin_45de5f138c9ce7e6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu opus-5 #6 | interactions[149] "tradozon", [182] "profiltiourasil", [116] "sertraline", [20] "rifampin" vb. | ilk geçen yazım → **ONAY** | — | s.12 "tradozon", s.13 "Trazodon". Kılavuz §4: "Aynı sınıfın belge içi yazım varyantları ... belgede ilk geçen ifade yazılır" (D18) ve "OCR/eksiltili ifade ... düzeltmesi yapılmaz" (K142-16, K147-3). Kılavuz tek yönü söylüyor. "İlk geçen yazım hatalıysa doğru varyant" yeni bir kural olur; koordinatöre kılavuz önerisi olarak iletildi, değer değişmez. |
| 2 | review Minor | interactions[95] "nonsteroidal antiinflamatuar ilaçlar (NSAİİ)" | → **ONAY** | — | s.11 "Nonsteroidal antiinflamatuar ilaçlar (NSAİİ) (örn. ...)". Belgenin kendi ifadesi (K142-16). |
| 3 | review Minor, okuyucu opus-5 #5 | normal_max_mg_per_day; notes rule_no | 10, rule_no 7 → **ONAY** | — | §4.2 s.3 "Tipik idame dozları günde bir kez 2 ila 10 mg'dır." Kılavuz §4: "'Maksimum' yoksa ... aralıkta üst uç". Not içeriği başlangıç dozu ile titre edilmiş idame ayrımını anlatıyor; bu P18 kural 7'nin (titrasyon) konusu, rule_no 7 kalır. |
| 4 | okuyucu opus-5 #6 | interactions[225]/[226] asetominofen/parasetamol, [91]/[227] aspirin/asetilsalisilik asit, [260]/[261] ubikinon/ubidekarenon | ayrı partner → **UÇ** (G6) | — | s.12 "Asetominofen (parasetamol), aspirin (asetilsalisilik asit), ..."; s.13 "ubikinon (ubidekarenon)". Kılavuz "aynı partner bir kez yazılır" (K141-12) ile "kanonikleştirme yapılmaz; yazım farklarını takma ad tablosu çözer" (K142-16) eş ad için çatışıyor; D18 yalnız "aynı sınıfın yazım varyantı"nı söylüyor. |
| 5 | review (olanzapin maddesi) | interactions (alkol) | yazılmadı → **UÇ** (G5) | — | Notlar: alkol s.12, s.13 INR listelerinde. Alkol için kılavuz hükmü yok. |

## klaritromisin_66d2bb5ea30af624

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu opus-5 #8 | interactions[17,18,30,32,47-63] CYP3A substrat listesi (~22 satır) | DOSE_LIMIT → **UÇ** (G4) | — | s.9 "CYP3A tarafından öncelikli olarak metabolize edilen ilaçların serum konsantrasyonları ... yakından izlenmeli ve doz ayarlaması düşünülmelidir." ardından s.9-10 "Aşağıdaki ilaçların veya ilaç sınıflarının aynı CYP3A izozimi tarafından metabolize edildiği bilinmektedir ... : Alprazolam, karbamazepin, ..." Liste cümlesinin kendi fiili yok. Kalıtım: K140-3 "sınıf + örnek aynı eylem" ve K155-2 "fiilsiz maddeye başlığın eylemi geçer" destekliyor; ama liste "ör./gibi/parantez" kalıbı değil, önceki cümle de başlık değil. Kalıtım yoksa K140-6 (WARN) ya da hiç yazmamak. Kendi doz cümlesi olanlar (karbamazepin s.10 "Dozun azaltılması gerekebilir", rifabutin s.8, iv midazolam s.11 "doz ayarlaması için yakından izlenmelidir") yanıttan bağımsız DOSE_LIMIT kalır. |
| 2 | review Minor | interactions (eksik) "Sitokrom P450 metabolizma sisteminin kuvvetli uyaranları" | yok → **DÜZELT** | interactions[79] `{"partner": "sitokrom P450 metabolizma sisteminin kuvvetli uyaranları", "action": "DOSE_LIMIT", "source": "KÜB §4.5, s.8"}` | s.8 "Sitokrom P450 metabolizma sisteminin kuvvetli uyaranları, örneğin efavirenz, nevirapin, rifampisin, rifabutin ve rifapentin klaritromisinin metabolizmasını hızlandırabilir". Kılavuz §4: "sınıfın yanında 'ör./gibi/parantez' ile etken ... veriyorsa sınıf satırı ve geçen her ad ayrı partner olur (aynı eylem)" (K140-3). Üyeler DOSE_LIMIT (s.8 başlık "klaritromisin doz ayarlaması veya alternatif tedaviye geçiş gerekli olabilir", K155-2). §4.4 s.6 "sitokrom CYP3A4 enzimini indükleyen ilaçlar" farklı kapsam (kuvvetli, CYP450 bütünü), D18 yazım varyantı değil. Not eklendi, "Yazılmayanlar" notu düzeltildi. |
| 3 | review Minor | interactions (eksik) "Fosfodiesteraz inhibitörleri" | yok → **ONAY** | — | s.11 başlık "Sildenafil, tadalafil ve vardenafil"; "Fosfodiesteraz inhibitörlerin herbiri, en azından kısmi olarak, CYP3A ile metabolize edilmektedir"; eylem "Sildenafil, tadalafil ve vardenafil ile birlikte ... dozlarının azaltılması düşünülmelidir." Sınıf "ör./gibi/parantez" ile örnek verilerek anılmıyor, eylem yalnız üç etken için; K140-3 koşulu yok. Sınıfı yazmak eylemi metnin söylemediği üyelere taşır. |
| 4 | review Minor | interactions[22] "QT uzaması ile ilişkili ilaçlar" (§4.4 s.5) | WARN → **UÇ** (G1) | — | §4.4 s.5 "Ayrıca, klaritromisin aşağıdaki durumlarda dikkatli kullanılmalıdır: • ... • QT uzaması ile ilişkili diğer ilaçları kullanan hastalar". Review'un önerdiği §4.5 s.12 yeniden kaynaklama reddedildi: "Klaritromisin, ... QT aralığını uzattığı bilinen bu ilaçları alan hastalarda dikkatli kullanılmalıdır" cümlesi "Hidroksiklorokin ve Klorokin" paragrafının sonunda, "bu ilaçlar" HCQ/klorokin'e döner; genel QT sınıfını tek başına desteklemez. Satır yalnız §4.4 maddesine dayanır, G1 sorusuna bağlıdır. |
| 5 | okuyucu opus-5 #7 | bands[0] CrCl<30 | WARN → **ONAY** | — | §4.2 s.3 "günde bir kez 250 mg veya daha şiddetli enfeksiyonlarda günde iki kez 250 mg". Günlük üst sınır belgede günlük mg olarak yok (2×250 hesap). Kılavuz §4 bands: "sayı belgede günlük mg olarak yoksa o bandı DOSE_LIMIT yapma, WARN yap ve not düş"; §2 "Hesaplama yapma". |
| 6 | okuyucu opus-5 #9 | interactions[9] oral midazolam / [18] midazolam; [13]-[15] CYP3A statinler / [24] statinler | → **ONAY** | — | s.3 "Klaritromisinin oral midazolam ile eş zamanlı kullanımı kontrendikedir"; s.11 "intravenöz midazolam veriliyorsa, hasta doz ayarlaması için yakından izlenmelidir"; s.6 "Klaritromisin diğer statinlerle birlikte kullanılırken dikkatli olunmalıdır." Farklı ifadeli farklı kapsamlar; kılavuz "sınıf ile üyesi ayrı partnerdir" (K141-12). |

## i-buprofen_2a53c627fd2db0d0

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[20] lityum | DOSE_LIMIT → **UÇ** (G3) | — | §4.5 s.12 (başlık "doz ayarlaması gerekebilir" altında) "Uygun ise, lityum dozunu azaltmak adına serum lityum seviyesi sık sık kontrol edilmedikçe kombinasyondan kaçınılmalıdır." K155-1 "cümle ... azaltım fiili taşıyorsa" ve "iki ifadeden ağır olan" DOSE_LIMIT'i destekliyor; K155-2 "eylem maddenin kendi cümlesinden" ana fiil "kaçınılmalıdır"ı (WARN) işaret ediyor. Doz fiili yalnız amaç yan cümlesinde. |
| 2 | review Minor, okuyucu opus-5 #12 | normal_max_mg_per_day | 2400 → **UÇ** (G7) | — | §4.2 s.2 "Günlük maksimum doz 2,400 mg’dır." yalnız yetişkin "Romatizmal hastalıklar" paragrafında; hafif-orta ağrıda "Günde 3-4 defa ... 200-400 mg" (hesap), çocuklarda mg/kg. Kılavuz "belgede yazan günlük maksimum" (2400) ile "birden çok endikasyonda farklıysa yazma" (null) çatışıyor; P18 kural 9 kılavuzda açık bırakılmış kural. |
| 3 | review Minor (bilgi) | hypersensitivity[2] "NSAİİ’ler" | → **ONAY** | — | §4.3 s.3 "aspirin veya diğer NSAİİ’lere karşı ... alerjik reaksiyonların geliştiği hastalarda kontrendikedir". Kılavuz örneği "sülfonamidlere → sülfonamidler". |
| 4 | okuyucu opus-5 #10, K155 opus-5 satırı | interactions başlık kapsamı (s.12-13) | → **ONAY** | — | s.12 "BUPROVEF’in aşağıdaki ajanlar ile kullanılması durumunda doz ayarlaması gerekebilir:" ardından s.13 "Özel popülasyonlara ilişkin ek bilgiler"e kadar başka başlık yok. K155-2: kapsam bir sonraki başlığa kadar; fiilsiz maddeler (antihipertansif, beta-blokörler, kaptopril, kortikosteroidler, kinolon...) DOSE_LIMIT, kendi fiilli maddeler (aminoglikozit "dikkatli", siklosporin/takrolimus "izlenmelidir", kolestiramin "ara ile verilmelidir", ADE/ARB "dikkatli") WARN. Uygulanmış. |
| 5 | okuyucu opus-5 #11 | interactions[10] tiklopidin, [8] antitrombosit ilaçlar | CONTRAINDICATED → **ONAY** | — | s.11 "NSAİİ’ler, trombosit fonksiyonunu inhibe ettikleri için tiklopidin gibi antitrombosit ajanlarla birlikte kullanılmamalıdır". Maddenin kendi fiili başlığa ("kaçınılmalıdır") üstün (K155-2); T3: "birlikte kullanılmamalı" → CONTRAINDICATED. |
| 6 | okuyucu opus-5 #13 | interactions (mifepriston) | yazılmadı → **UÇ** (G9) | — | s.12 ("kaçınılmalıdır" başlığı altında) "Mifepriston: ... teorik olarak ilacın etkililiğinde azalma olabilir. Sınırlı kanıt, ... mifepriston veya prostaglandinin ... etkilerini olumsuz etkilemediğini ve hamileliğin medikal terminasyonunun klinik etkililiğini düşürmediğini göstermektedir." K155-2 (fiilsiz maddeye başlık eylemi → WARN) ile K142-14 ("klinik olarak önemli değişiklik beklenmez" → yazılmaz) çatışıyor. |

## olanzapin_49c94cdffb019a4c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu opus-6 #3 | interactions[9] "santral etkili ilaçlar" (§4.4) + [6] "santral sinir sistemi depresyonuna neden olan ilaçlar" (§4.5) | iki partner → **ONAY** | — | §4.4 s.6 "diğer santral etkili ilaçlarla ve alkolle birlikte kullanımında dikkatli olunmalıdır"; §4.5 s.8 "Alkol ve santral sinir sistemi depresyonuna neden olan ilaçları kullanan hastalarda dikkatli olunmalıdır." D18 yalnız "aynı sınıfın yazım varyantları"nı birleştirir; bunlar farklı genişlikte iki sınıf (santral etkili ⊃ SSS depresanı), yazım farkı değil. Kılavuz: ayrı partner (K141-12 ilkesi). |
| 2 | review Minor | interactions (alkol) | yazılmadı → **UÇ** (G5) | — | §4.5 s.8 "Alkol ve santral sinir sistemi depresyonuna neden olan ilaçları kullanan hastalarda dikkatli olunmalıdır." Alkol için kılavuz hükmü yok. |
| 3 | okuyucu opus-6 #1 | interactions[1]-[3] CYP1A2 inhibitörü, fluvoksamin, siprofloksasin | DOSE_LIMIT → **ONAY** | — | s.8 "olanzapin dozunun azaltılması düşünülmelidir"; "daha düşük bir olanzapin başlangıç dozu düşünülmelidir". K155-1: "düşünülmeli" → DOSE_LIMIT. |
| 4 | okuyucu opus-6 #2, K155 opus-6 satırı | interactions[0] karbamazepin | DOSE_LIMIT → **ONAY** | — | s.8 "eğer gerekirse olanzapin dozunda artış düşünülebilir". K155-1: artış fiili + "düşünülebilir" → DOSE_LIMIT. |
| 5 | okuyucu opus-6 #4 | interactions (nötropeni / hepatotoksik ilaçlar) | yazılmadı → **UÇ** (G1) | — | §4.4 s.6 "Herhangi bir sebeple düşük lökosit ve/veya nötrofil sayımı olan hastalarda, nötropeniye yol açtığı bilinen ilaçları kullanan hastalarda, ... dikkatli olunmalıdır."; §4.4 s.5 "... potansiyel olarak hepatotoksik ilaçlarla tedavi edilen hastalarda dikkatli olunmalı ve takip yapılmalıdır." Risperidon/levetirasetam/klaritromisin/pemetrekset/diklofenakta aynı biçim yazıldı, burada yazılmadı: G1 yanıtı her ikisini birden bağlar. |

## pemetrekset-disodyum-hemipenta_c1bb7e250da3c7e2

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important, okuyucu opus-6 #6 | interactions[6] radyosensitif ajanlar | WARN → **UÇ** (G1) | — | §4.4 s.6 "Pemetrekset tedavisi sırasında, ... radyasyon tedavisi gören hastalarda radyasyon pnömönisi bildirilmiştir. Bu hastalara ve diğer radyosensitif (radyasyona duyarlaştırıcı) ajanların kullanıldığı hastalarda özellikle dikkat edilmesi gerekir." Eylemli hasta grubu cümlesi içinde ilaç kullanımı. |
| 2 | review Minor, okuyucu opus-6 #5 | interactions[4] uzun t½ NSAİİ’ler, [15] piroksikam, [16] rofekoksib | WARN → **ONAY** | — | §4.5 s.7 "... en az 2 gün süreyle eş zamanlı kullanımı kesilmelidir (Bkz. bölüm 4.4). Eğer NSAİİ ile eş zamanlı kullanım gerekli ise hastalar özellikle miyelosupresyon ve gastrointestinal toksisite nedeniyle yakından izlenmelidir." Hemen ardından gelen cümle gerekliyse kullanıma izin veriyor: K131 "gerekmedikçe kullanılmamalıdır" → WARN. §4.0 "kesilmeli + sayısal eşik → CONTRAINDICATED" böbrek bandı/lab içindir, etkileşime uygulanmaz. |

## diklofenak-sodyum_e922ceafdb3eb2bc

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important, K155 opus-6 satırı | interactions[22] antidiyabetik ilaçlar | DOSE_LIMIT → **UÇ** (G3) | — | §4.5 s.14 "Ancak, çok ender olarak diklofenak ile tedavi sırasında antidiyabetik ilaçların dozunu ayarlamayı gerektirecek hipoglisemik ve hiperglisemik etkiler bildirilmiştir. Bu nedenle birlikte uygulanmaları sırasında önlem olarak kan glukozu düzeyinin takibi önerilir." K155-1'in harfi ("cümle doz ayarı fiili taşıyorsa") DOSE_LIMIT'i destekliyor; fiil yönerge değil, bildirilen olayı niteleyen sıfat-fiil, yönerge izlem (WARN). |
| 2 | review Important | conflicts | `[]` → **DÜZELT** | 1 öğe: "§4.2 s.3 'böbrek yetmezliği olan hastalarda kontrendikedir' ve §4.3 s.3 'Böbrek yetmezliğinde' derecesiz kontrendikasyon verir; aynı §4.2 s.3 'Hafif ila orta şiddette böbrek yetmezliği ... dikkat edilmelidir' ve §4.4 s.8 'ilerlemiş böbrek hastalığı ... önerilmemektedir' dereceli WARN verir: derecesiz ifade bant olmadığından (§5) dereceli ifadeler [30,90) ve [null,30) WARN bant olarak alındı." | Kılavuz §4 conflicts: "belge İÇİ çelişkiler ... iki yeri sayfalarıyla adlandırır ve hangisinin bant olarak alındığını söyler". Not dosyası çelişkiyi zaten anlatıyordu. Derecesiz kontrendikasyonun alıntısı field_sources'a bağlanamaz (bant değil; §3 "boş alana kayıt bağlama"); alıntısı notta. |
| 3 | review Minor | field_sources pregnancy | "Gebeliğin son trimesterinde (bkz. Bölüm 4.6)," → **ONAY** | — | §4.3 s.3 "4.3. Kontrendikasyonlar" madde listesinin maddesi; `section: 4.3` kontrendikasyonu taşır (aynı belgede hypersensitivity[0] de aynı kalıpta). §4.6 cümlesi sayfa kırılmasıyla bölünmüş ("... gebeliğin üçüncü trimesterinde" s.16 / "kontrendikedir." s.17); §3 "alıntı iki sayfaya taşıyorsa tek sayfaya sığan kısımla sınırla", o parça da "kontrendikedir" içermez. Daha iyi tek sayfalık alıntı yok. |
| 4 | review Minor | interactions[9] "böbrek fonksiyonunu anlamlı ölçüde etkileyen tıbbi ürünler" | WARN → **UÇ** (G1) | — | §4.4 s.7 "... yaşlılarda, diüretikler ya da böbrek fonksiyonunu anlamlı ölçüde etkileyen tıbbi ürünler ile birlikte tedavi edilen hastalarda ve ... ekstraselüler hacim eksikliği olan hastalarda özel bir dikkat gereklidir". Eylemli hasta grubu listesi. |
| 5 | review Minor (bilgi) | interactions[2] "ülserasyon ya da kanama riskini arttırabilecek ilaçlar" | WARN → **ONAY** | — | §4.4 s.6 sınıf + "gibi" örnekleri ve "dikkatli" eylemi; K140-3. |
| 6 | okuyucu opus-6 #7 | bands [null,30) ve [30,90) | WARN → **ONAY** | — | §4.2 s.3 "Hafif ila orta şiddette böbrek yetmezliği ... dikkat edilmelidir" → §5 [30,90) WARN; §4.4 s.8 "ilerlemiş böbrek hastalığı ... önerilmemektedir" → §5 "ileri" [null,30) WARN (K149-2 gerekçe "bilgi bulunmamaktadır"). Derecesiz "kontrendikedir": §5 "Derecesiz ifadeler bant olmaz"; §4 bands "derece de yoksa bant yazılmaz". Çelişki conflicts'e yazıldı (no 2). |
| 7 | okuyucu opus-6 #8 | normal_max_mg_per_day | 150 → **ONAY** | — | §4.2 s.2 "günde en fazla 150 mg vermek koşuluyla". Kılavuz §4: "belgede yazan günlük maksimum doz" ("en fazla" = maksimum). |
| 8 | okuyucu opus-6 #9 | hypersensitivity[1]-[3] ibuprofen, asetilsalisilik asit, nonsteroidal antienflamatuvar ilaçlar | → **ONAY** | — | §4.3 s.3 "... ibuprofen, asetilsalisilik asit veya diğer nonsteroidal antienflamatuvar ilaçlarla kullanımı ile astım, anjiyoödem, ürtiker veya akut rinit atakları tetiklenen hastalarda ... kontrendikedir. Bu hastalarda NSAİİ’lere karşı şiddetli, nadiren ölümcül, anafilaksi benzeri reaksiyonlar". §4.3'te kontrendikasyon olarak sayılan çapraz NSAİİ reaksiyonu; ibuprofen ve deksketoprofendeki aynı madde de böyle yazıldı (review onayladı). |
| 9 | okuyucu opus-6 #10 | interactions[29] mifepriston | CONTRAINDICATED → **ONAY** | — | §4.5 s.15 "mifepriston kullanımından sonra 8-12 gün NSAİ ilaçlar kullanılmamalıdır". K131/T3: koşulsuz "kullanılmamalıdır" → CONTRAINDICATED; izin veren karşı cümle yok (pemetreksetten farkı). K147-1 belgeye özgüdür, genel kural değil. |
| 10 | okuyucu opus-6 #11 | interactions[8] asetilsalisilik asit (aspirin birleştirildi) | tek partner → **UÇ** (G6) | — | Notlar: "'Aspirin' (§4.4 s.9, §4.5 s.13 'genellikle önerilmemektedir', WARN) asetilsalisilik asit" ile birleştirildi. Varfarinde eş adlar ayrı yazıldı; eş ad sorusu G6. |

## leveti-rasetam_98efd657c380f9f9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[0] "QTc aralığını etkileyen ilaçlar" | WARN → **UÇ** (G1) | — | §4.4 s.6 "Levetirasetam; QTc aralığı uzaması olan, QTc aralığını etkileyen ilaçlarla eşzamanlı tedavi edilen veya önceden kardiyak hastalığı veya elektrolit bozuklukları var olan hastalarda dikkatle kullanılmalıdır." Eylemli hasta grubu listesi. |
| 2 | review Minor | hypersensitivity[0] "levetirasetam" | → **ONAY** | — | §4.3 s.5 "Levetirasetam, diğer pirolidon türevlerine veya bölüm 6.1’de listelenen yardımcı maddelerden herhangi birine karşı aşırı duyarlılığı olanlarda kontrendikedir." "herhangi birine" bir sıralamayı işaret eder, "diğer pirolidon türevleri" levetirasetamı da kümeye katar (§5.1 "Aktif madde levetirasetam, bir pirolidon türevidir"). Etken adı §4.3'te sayılan madde olarak okunur; K140-1'e gerek kalmaz. |
| 3 | okuyucu opus-6 #12 | bands[0]-[2] | WARN → **ONAY** | — | §4.2 s.4 tablo "Günde iki kez 250-500 mg" vb.; günlük mg yok. Kılavuz §4 bands: "sayı belgede günlük mg olarak yoksa ... WARN yap ve not düş". |
| 4 | okuyucu opus-6 #13, K155 opus-6 satırı | bands (≥80 satırı) | yazılmadı → **ONAY** | — | §4.2 s.4 "Normal ≥80 Günde iki kez 500-1500 mg". K155-3: normal satır bant yazılmaz; "doz ayarı gerekmez" denmemiş. |
| 5 | okuyucu opus-6 #14 | interactions (probenesid) | yazılmadı → **UÇ** (G2) | — | §4.5 s.7 "... probenesidin (günde 4 kez 500 mg) levetirasetamın değil ama primer metabolitinin renal klerensini inhibe ettiği gösterilmiştir. Buna rağmen bu metabolitin konsantrasyonu düşük kalır." K140-6 (PK değişikliği → WARN) ile K142-14'ün geniş okuması (önemsizlik ifadesi → yazma) çatışıyor; risperidon fenotiyazinle aynı soru, ters yönde uygulanmış. |

## deksketoprofen_81b9e2acfebc8694

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, okuyucu opus-6 #18 | interactions[14] "yüksek doz silikatlar" | → **ONAY** | — | §4.5 s.10 "- Yüksek doz silikatlar da ( ≥ 3 g/gün) dahil olmak üzere diğer NSAİİ’ler". "dahil olmak üzere" örnek kalıbı → ayrı partner (K140-3). Ad belgenin ifadesi; "silikatlar" yazım hatası düzeltilmez (K142-16, K147-3). "yüksek doz" nicelik sözcüğü değil, belgenin adlandırdığı alt kümenin parçası; atmak kapsamı genişletir. |
| 2 | review Minor | interactions (eksik) "kortikosteroidler" (§4.5) | "oral kortikosteroidler"e birleştirilmiş → **DÜZELT** | interactions[35] `{"partner": "kortikosteroidler", "action": "WARN", "source": "KÜB §4.5, s.10"}`; alıntı "-Kortikosteroidler: Gastrointestinal ülser veya kanama riskinde artış (bkz. Bölüm 4.4)." | §4.4 s.5 "Oral kortikosteroidler, ..." ile §4.5 s.10 "-Kortikosteroidler: ..." yazım varyantı değil; geniş sınıf ile alt sınıfı. Kılavuz §4: "Sınıf ile üyesi ayrı partnerdir, ikisi kalır (K141-12)"; D18 yalnız yazım varyantı için. Madde "Önerilmeyen kombinasyonlar" başlığı altında, kendi fiili yok → WARN (K155-2). İbuprofende de iki partner. Not güncellendi. |
| 3 | review Minor, okuyucu opus-6 #15 | hypersensitivity[3] ketoprofen, [4] fibratlar | → **UÇ** (G8) | — | §4.3 s.3 "Ketoprofen veya fibratlar ile tedavi sırasındaki bilinen fotoallerjik veya fototoksik reaksiyonlar,". Fotoalerji aşırı duyarlılıktır, fototoksisite değildir; madde ikisini tek kontrendikasyonda birleştiriyor. Kılavuz "aşırı duyarlılık maddeleri"ni tanımlamıyor. |
| 4 | okuyucu opus-6 #16 | interactions[33] mifepriston | CONTRAINDICATED → **ONAY** | — | §4.5 s.11 "NSAİİ’ler mifepriston alımından sonraki 8-12 gün içinde kullanılmamalıdır." Maddenin kendi fiili başlığa üstün (K155-2); koşulsuz "kullanılmamalıdır" → CONTRAINDICATED (K131). |
| 5 | okuyucu opus-6 #17 | interactions[34] kinolon antibiyotikleri | WARN → **ONAY** | — | §4.5 s.11 "Hayvan deneklerinden elde edilen veriler, NSAİİ’ler ile birlikte yüksek dozda kinolon alımının, konvülsiyonların gelişme riskini artırabileceğini göstermektedir." D19 dışlaması yalnız in vitro / "in vivo test edilmemiştir" / "değerlendirilmemiştir" PK cümlesi içindir; hayvan verisine dayanan risk cümlesi dışlanmaz, başlık eylemi WARN. |
| 6 | okuyucu opus-6 #18 | interactions[0] COX-2 seçici inhibitörleri + [13] NSAİİ’ler | iki partner → **ONAY** | — | Alt sınıf ve sınıf, K141-12. |
| 7 | ajan (G6 tutarlılığı) | interactions[7] asetilsalisilik asit (aspirin birleştirildi) | tek partner → **UÇ** (G6) | — | Notlar: "Aspirin §4.4 s.6 ... asetilsalisilik asit ile aynı etken, ayrı partner açılmadı." Diklofenakla aynı, varfarinle ters. |

## Ortak UÇ soruları

(Tarihçe: bu sorular yazarın K156 kararıyla kapandı; bkz. "K156 turu".)

- **G1 · §4.4'te eylemli hasta grubu listesindeki "X ilacı kullanan hastalar" maddesi.** a) çift, WARN (K140-4 "§4.4'teki ilaç-ilaç çifti alınır"; K141-10 yalnız eylemsiz risk listesini dışlar) / b) hasta durumu, yazılmaz (K140-4 "hasta durumu cümleleri girmez"). Kapsam: risperidon[5], klaritromisin[22], pemetrekset[6], diklofenak[9], levetirasetam[0] (yazılı); olanzapin nötropeni/hepatotoksik ilaçlar (yazılmamış).
- **G2 · PK değişikliği + "ancak etkin kısım etkilenmez / düşük kalır".** a) WARN (K140-6) / b) yazılmaz (K142-14 geniş okuma). Kapsam: risperidon[38] fenotiyazinler, [41] beta blokörler (yazılı); levetirasetam probenesid (yazılmamış).
- **G3 · Doz fiili yalnız yan cümlede, ana yönerge başka.** a) DOSE_LIMIT (K155-1 "fiil taşıyorsa") / b) WARN (ana fiil). Kapsam: ibuprofen[20] lityum ("dozunu azaltmak adına ... kaçınılmalıdır"), diklofenak[22] antidiyabetik ("dozunu ayarlamayı gerektirecek ... etkiler bildirilmiştir ... takibi önerilir").
- **G4 · Fiilsiz "aşağıdaki ilaçlar CYP3A ile metabolize edilir" listesi, önceki cümlenin doz eylemi.** a) DOSE_LIMIT (kalıtım) / b) WARN ya da hiç yazılmaz. Kapsam: klaritromisin ~22 satır.
- **G5 · Alkol partner olur mu.** a) yazılmaz (ilaç değil) / b) WARN partner. Kapsam: olanzapin, risperidon, varfarin (üçü de yazılmamış).
- **G6 · Parantezli ya da eş adlı aynı etken.** a) her ad ayrı partner / b) tek partner (ilk geçen). Kapsam: varfarin (ayrı), diklofenak ve deksketoprofen aspirin=asetilsalisilik asit (tek).
- **G7 · Yalnız bir endikasyon paragrafında yazan "günlük maksimum".** a) 2400 / b) null (P18 kural 9). Kapsam: ibuprofen.
- **G8 · "Fotoallerjik veya fototoksik reaksiyon" kontrendikasyonu aşırı duyarlılık mı.** a) ketoprofen + fibratlar kalır / b) çıkar. Kapsam: deksketoprofen.
- **G9 · Fiilsiz madde başlık eylemini alır ama metin "klinik etkililiği düşürmediğini göstermektedir" der.** a) WARN (K155-2) / b) yazılmaz (K142-14). Kapsam: ibuprofen mifepriston.

Kılavuz önerisi (UÇ değil, değer değişmedi): varfarinde ilk geçen yazımın kendisi yazım hatası ("tradozon", "profiltiourasil"); kılavuz (D18, K147-3) bunu açıkça ilk geçen yazımla çözüyor; "ilk geçen hatalıysa doğru varyant" yeni kural olur.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| risperidon | 4 | 1 | 3 |
| montelukast | 0 | 0 | 0 |
| varfarin | 3 | 0 | 2 |
| klaritromisin | 3 | 1 | 2 |
| ibuprofen | 3 | 0 | 3 |
| olanzapin | 3 | 0 | 2 |
| pemetrekset | 1 | 0 | 1 |
| diklofenak | 6 | 1 | 3 |
| levetirasetam | 3 | 0 | 2 |
| deksketoprofen | 4 | 1 | 2 |
| **toplam** | **30** | **4** | **20** |

## K156 turu

Yazar UÇ'lar için ortak kuralları verdi (`docs/decisions.md` K156 (1)-(12)). Kurallar yalnız UÇ satırlarına değil, 10 belgenin tamamına uygulandı: alkol, §4.4 hasta grubu maddeleri, K155-1 sınırı, nitelenmiş yasaklar, klinik önemsizlik, eş adlar, fiilsiz liste, maksimum doz, gebelik ve "başlanması önerilmez" eşikleri her belgede yeniden tarandı. Montelukastta değişiklik yok. K156 (9) spironolakton içindir ve bu gruba girmez; (10) için 10 belgede "başlanması önerilmez" türü böbrek eşiği yok; (11) için gebelik değerleri §4.3 ve §4.6 ile yeniden karşılaştırıldı, değişiklik yok. Doğrulama: 10 belgenin her birinde `validate --document <id> --packets rules/kub/on_dolum/_packets.json` çıkış 0. Silme sonrası `field_sources` ve not dosyalarındaki `interactions[i]` indeksleri yeniden numaralandı.

| belge | madde | eski → yeni | K156 maddesi / gerekçe |
|---|---|---|---|
| risperidon | interactions "santral sinir sistemi depresanı" (G1) | WARN → silindi | (2) §4.4 s.10 uyku apnesi hasta grubu listesi ("... kullanan hastalar ile uyku apnesi öyküsü olan ... hastalarda"). |
| risperidon | interactions fenotiyazinler, beta blokörler (G2) | WARN → silindi | (5) §4.5 s.13 "... ancak aktif antipsikotik fraksiyonun konsantrasyonunu etkilemezler". |
| risperidon | interactions alkol (G5) | yok → WARN, §4.5 s.11 | (1) "Risperidon, alkol, opiatlar, ... dikkatli olunmalıdır". |
| risperidon | normal_max_mg_per_day | null → 16 | (8) §4.2 s.2 "Günde 16 mg’ın üzerindeki dozların güvenilirliği araştırılmadığı için bu dozun üzerinde kullanılmamalıdır." En yüksek açık erişkin üst sınır; endikasyon farkı nota. Önceki ONAY'ın (no 7) yerine geçer. |
| varfarin | interactions eş adlar (G6) | 6 satır silindi: sulfametoksazol/trimetoprim, asetilsalisilik asit, valproat, penisilin G, parasetamol, ubidekarenon | (6) ilk geçen ad kalır: kotrimoksazol, aspirin, valproik asit, benzilpenisilin, asetominofen, ubikinon; hepsi WARN. Valproat/valproik asit ve penisilin G/benzilpenisilin review'da yoktu, (6) tüm belgeye uygulandı. |
| varfarin | interactions alkol (G5) | yok → WARN, §4.5 s.12 | (1) s.12 "- Diğer: Alkol, ..." (INR artışı) ve s.13 (INR azalması) eylemsiz liste → WARN. |
| varfarin | ilk geçen hatalı yazım ("tradozon", "profiltiourasil") | değişmedi | (6) "belgede ilk geçen ad yazılır" + K147-3; doğru yazımlar takma ad tablosuna (K138). Tekil karar (12). |
| varfarin | pregnancy | CONTRAINDICATED kaldı | (11) §4.6 s.16 "... mekanik kalp kapağına sahip gebe kadınlar dışında gebelik döneminde kontrendikedir" en ağır hüküm. Bu bir dar istisna; yasak (4)'teki gibi koşula bağlı değil. Tekil karar (12). |
| klaritromisin | interactions "QT uzaması ile ilişkili ilaçlar" (G1) | WARN → silindi | (2) §4.4 s.5 "aşağıdaki durumlarda dikkatli kullanılmalıdır: • Koroner arter hastalığı ... • QT uzaması ile ilişkili diğer ilaçları kullanan hastalar". |
| klaritromisin | interactions CYP3A substrat listesi (G4) | DOSE_LIMIT kaldı | (7) fiilsiz liste, hemen önceki "... doz ayarlaması düşünülmelidir" cümlesinin eylemini alır. |
| klaritromisin | interactions "oral midazolam" | CONTRAINDICATED kaldı | (4) değerlendirmesi: yol bilgisi partner adının içinde ("oral midazolam", ayrı partner), yasak bu partner için koşulsuz ("eş zamanlı kullanımı kontrendikedir"). İv midazolam ayrı DOSE_LIMIT satırı. Tekil karar (12). |
| ibuprofen | interactions lityum (G3) | DOSE_LIMIT → WARN | (3) "lityum dozunu azaltmak adına" amaç yan cümlesi; ana fiil "kaçınılmalıdır". |
| ibuprofen | interactions asetilsalisilik asit | satır silindi (aspirin kaldı) | (6) aspirin (§4.4 s.8, ilk geçen) = "Asetilsalisilik asit (Aspirin)" (§4.5 s.11); ikisi de WARN. |
| ibuprofen | interactions alkol | yok → WARN, §4.4 s.4 | (1) "... istenmeyen etkiler eş zamanlı alkol tüketimi ile artabilir." s.8 risk listesindeki "alkol kullanımı" eylemsiz, partner değil. |
| ibuprofen | normal_max_mg_per_day (G7) | 2400 kaldı | (8) "Günlük maksimum doz 2,400 mg’dır" tek açık erişkin maksimum; endikasyon koşulu nota. |
| ibuprofen | interactions mifepriston (G9) | yazılmadı (kaldı) | (12) tekil, (5) ilkesiyle: "Sınırlı kanıt ... klinik etkililiğini düşürmediğini göstermektedir" klinik önemsizlik bildiriyor; başlık eylemi böyle bir maddeye geçmez. |
| olanzapin | interactions alkol (G5) | yok → WARN, §4.4 s.6 | (1) "... diğer santral etkili ilaçlarla ve alkolle birlikte kullanımında dikkatli olunmalıdır" (ilk geçen); §4.5 s.8 aynı eylem. |
| olanzapin | interactions nötropeni / hepatotoksik ilaçlar (G1) | yazılmadı (kaldı) | (2) §4.4 hasta grubu listeleri. |
| olanzapin | interactions "santral etkili ilaçlar" + "SSS depresyonuna neden olan ilaçlar" | iki partner kaldı | (6) uygulanmaz: eş ad değil, farklı genişlikte iki sınıf. Tekil karar (12). |
| pemetrekset | interactions radyosensitif ajanlar (G1) | WARN → silindi | (2) §4.4 s.6 radyasyon tedavisi gören hasta grubuna bağlı madde. |
| pemetrekset | interactions uzun t½ NSAİİ, piroksikam, rofekoksib | WARN kaldı | (4) böbrek yetmezliği ve zaman penceresiyle nitelenmiş "kesilmelidir" → WARN (önceki ONAY'ı doğrular). |
| diklofenak | interactions "böbrek fonksiyonunu anlamlı ölçüde etkileyen tıbbi ürünler" (G1) | WARN → silindi | (2) §4.4 s.7 sıvı retansiyonu hasta grubu listesi. Diüretikler §4.5 satırıyla kalır. |
| diklofenak | interactions antidiyabetik ilaçlar (G3) | DOSE_LIMIT → WARN | (3) "dozunu ayarlamayı gerektirecek ... etkiler bildirilmiştir" yan cümle; ana yönerge "kan glukozu düzeyinin takibi önerilir". |
| diklofenak | interactions mifepriston | CONTRAINDICATED → WARN | (4) "mifepriston kullanımından sonra 8-12 gün" zamanla nitelenmiş yasak. Önceki ONAY'ın (no 9) yerine geçer. |
| diklofenak | interactions sistemik NSAİ ilaçlar / COX-2 selektif inhibitörleri | CONTRAINDICATED kaldı | (4) değerlendirmesi: "sistemik" partner adının parçası, yasak koşulsuz ("eşzamanlı kullanılmamalıdır"). Tekil karar (12). |
| diklofenak | interactions asetilsalisilik asit (aspirin birleşik) (G6) | tek partner kaldı | (6) ilk geçen eylemli ad. |
| levetirasetam | interactions "QTc aralığını etkileyen ilaçlar" (G1) | WARN → silindi | (2) §4.4 s.6 QTc uzaması / kardiyak hastalık / elektrolit bozukluğu hasta grubu listesi. |
| levetirasetam | interactions probenesid (G2) | yazılmadı (kaldı) | (5) "Buna rağmen bu metabolitin konsantrasyonu düşük kalır". |
| levetirasetam | interactions alkol | yazılmadı | (1) "Levetirasetamın alkol ile etkileşimi ile ilgili veri yoktur": eylem ve etki yok. |
| deksketoprofen | interactions mifepriston | CONTRAINDICATED → WARN | (4) "mifepriston alımından sonraki 8-12 gün içinde kullanılmamalıdır" zamanla nitelenmiş. Önceki ONAY'ın (no 4) yerine geçer. |
| deksketoprofen | hypersensitivity ketoprofen, fibratlar (G8) | kaldı | (12) tekil: §4.3 "Ketoprofen veya fibratlar ile tedavi sırasındaki bilinen fotoallerjik veya fototoksik reaksiyonlar" maddesinde fotoalerji aşırı duyarlılık tepkisi ve iki etkene de bağlı; fototoksik kısım nota. |
| deksketoprofen | interactions asetilsalisilik asit (aspirin birleşik) (G6) | tek partner kaldı | (6). |
| deksketoprofen | interactions alkol | yazılmadı | (1) s.4 risk listesi (eylemsiz) ve s.8 yardımcı madde etanol uyarısı; etkileşim cümlesi değil. |

### K156 sonrası sayılar

İlk turun 54 satırı üzerinden:
- 20 UÇ kapandı: 8'i ONAY (değer kaldı: klaritromisin G4; ibuprofen G7, G9; olanzapin G1; diklofenak G6; levetirasetam G2; deksketoprofen G8, G6), 12'si DÜZELT (risperidon G1, G2, G5; varfarin G6, G5; klaritromisin G1; ibuprofen G3; olanzapin G5; pemetrekset G1; diklofenak G3, G1; levetirasetam G1).
- İlk turdaki 3 ONAY, K156 ile DÜZELT oldu: risperidon normal_max (8), diklofenak mifepriston (4), deksketoprofen mifepriston (4).

K156 taramasında ilk turda olmayan yeni satırlar:
- 3 DÜZELT: ibuprofen alkol, ibuprofen aspirin/ASA birleşmesi, varfarin valproat ve penisilin G birleşmesi.
- 5 ONAY: varfarin gebelik, klaritromisin oral midazolam, diklofenak sistemik NSAİ, levetirasetam alkol, deksketoprofen alkol.

| | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| ilk tur (54 satır) | 30 | 4 | 20 |
| ilk turun 54 satırı, K156 sonrası | 35 | 19 | 0 |
| K156 yeni satırlar | 5 | 3 | 0 |
| **son toplam (62 satır)** | **40** | **22** | **0** |

Belge başına K156 değer değişikliği (kayıt düzeyinde): risperidon 5 (3 silme, 1 ekleme, normal_max), varfarin 7 (6 silme, 1 ekleme), klaritromisin 1, ibuprofen 3, olanzapin 1, pemetrekset 1, diklofenak 3, levetirasetam 1, deksketoprofen 1, montelukast 0; toplam 23.

## K157 turu

Yazar K157 (1)-(3) ile K156-4 ve K156-6'nın sınırını çizdi. (3) seftriaksona özgüdür, bu gruba girmez. Doğrulama: 10 belgenin her birinde `validate` çıkış 0.

| belge | madde | eski → yeni | K157 maddesi / gerekçe |
|---|---|---|---|
| diklofenak | interactions[28] mifepriston | WARN → CONTRAINDICATED | (1) "mifepriston kullanımından sonra 8-12 gün NSAİ ilaçlar kullanılmamalıdır": zaman penceresi yasağı uzatır, kaçış yok. K156 turundaki DÜZELT geri alındı (ilk tur ONAY'ı geçerli). |
| deksketoprofen | interactions[33] mifepriston | WARN → CONTRAINDICATED | (1) "NSAİİ’ler mifepriston alımından sonraki 8-12 gün içinde kullanılmamalıdır": aynı gerekçe. |
| klaritromisin | oral midazolam | CONTRAINDICATED kaldı | (1) form partneri tanımlıyor. |
| diklofenak | sistemik NSAİ ilaçlar | CONTRAINDICATED kaldı | (1) yol partneri tanımlıyor. |
| pemetrekset | uzun t½ NSAİİ, piroksikam, rofekoksib | WARN kaldı | (1) yeniden tarandı: koşul yasağı daraltıyor (hafif-orta böbrek yetmezliği) ve kaçış veriyor ("Eğer NSAİİ ile eş zamanlı kullanım gerekli ise ... izlenmelidir"). K156-4 ile WARN'a çekilmiş başka yasak yok. |
| ibuprofen | interactions[1] | "tiazid ya da loop diüretikleri" → "tiazid ve loop-diüretikleri" | (2) taşınan DOSE_LIMIT s.13 "Tiazid ve loop-diüretikleri (Furosemid): ..." maddesinden (başlık kapsamı); §4.4 s.6 yazımı nota. |
| ibuprofen | interactions[6] | "seçici serotonin geri alım inhibitörleri" → "selektif serotonin geri-alım inhibitörleri" | (2) taşınan DOSE_LIMIT s.13 "Selektif serotonin geri-alım inhibitörleri (SSRIler): ..." maddesinden; §4.4 s.8 yazımı nota. |
| ibuprofen | interactions[8] | "antitrombosit ilaçlar" → "antitrombosit ajanlar" | (2) taşınan CONTRAINDICATED §4.5 s.11 "tiklopidin gibi antitrombosit ajanlarla birlikte kullanılmamalıdır"; §4.4 s.8 "aspirin gibi antitrombosit ilaçlar" nota. |
| ibuprofen, diklofenak, deksketoprofen | aspirin / asetilsalisilik asit | değişmedi | (2) iki cümlede de WARN; tutulan alıntının cümlesindeki ad zaten partner adı (ibuprofen "aspirin" §4.4 s.8; diklofenak ve deksketoprofen "asetilsalisilik asit" §4.4). |
| varfarin | 6 eş ad birleşmesi (kotrimoksazol, aspirin, valproik asit, benzilpenisilin, asetominofen, ubikinon) | değişmedi | (2) kotrimoksazol ve aspirin s.11'deki eylemli cümlelerden ("INR yakından takip edilmelidir", "yakından izlenmelidir"); öteki adlar s.12 eylemsiz listesinde. Valproik asit/valproat, benzilpenisilin/penisilin G, asetominofen/parasetamol ve ubikinon/ubidekarenon aynı liste satırında geçiyor; tutulan alıntı adı taşıyor. |
| varfarin | "tradozon", "profiltiourasil" (hatalı ilk yazım) | değişmedi | (2) iki yazım da eylemsiz listelerde ve eylem aynı (WARN): s.12 INR artışı listesinde "tradozon", "profiltiourasil"; s.13 INR azalması listesinde "Trazodon", "propiltiourasil". Ağır eylem yok, tutulan s.12 alıntısının yazımı kalır. Öteki varyantlarda (rifampin, sertraline, essitalopram, oksandrolon) tutulan ad s.11'deki eylemli cümlenin yazımı; kural zaten sağlanıyor. |

Taramada ayrıca görülen, K157 kapsamı dışında kalan madde (değiştirilmedi): diklofenak[11] diüretikler, deksketoprofen[15] lityum ve [25] zidovudin. Bu satırların alıntısı eylem cümlesi; partner adı önceki cümlede geçiyor. Birleşme olmadığı için K157-2'ye girmiyor.

Son sayılar (K157 sonrası): diklofenak ve deksketoprofen mifepriston DÜZELT'ten ilk tur ONAY'ına döndü; ibuprofen üç ad düzeltmesi yeni DÜZELT. **ONAY 42 · DÜZELT 23 · UÇ 0** (65 satır).

## K158 turu

K158: belgede doğru yazımı geçen bir yazım hatası partner adı olmaz. Hatalı biçim nota yazılır, alıntı aynen kalır. Kılavuz §3: alıntı alanı tek başına desteklemeli; alıntı partner adını taşıyan cümleyle genişletilir, aynı sayfada kalmak şartıyla.

| Belge | Alan | Değişiklik | Gerekçe |
|---|---|---|---|
| varfarin | partner "tradozon" | → "Trazodon" | K158: s.13'te "Trazodon" geçiyor; s.12 alıntısı aynen; hatalı biçim nota. K157 turundaki "değişmedi" satırının yerine geçer. |
| varfarin | partner "profiltiourasil" | → "propiltiourasil" | K158: s.13'te "propiltiourasil" geçiyor; alıntı aynen; nota. |
| varfarin | partner "sertraline" | → "sertralin" | K158 (bu turda verilen karar): "sertraline" s.11'de İngilizce biçim; Türkçe "sertralin" s.12'de geçiyor. Alıntı aynen; nota. "rifampin" geçerli eş ad, yazım hatası değil; değişmedi. |
| klaritromisin | partner "sildenafıl" | → "sildenafil" | K158: OCR hatası; s.11'de "Sildenafil" geçiyor. Alıntı aynen; nota. |
| diklofenak | interactions[11] diüretikler alıntısı | önüne "Diğer NSAİ ilaçlar gibi, diklofenakın diüretikler ve antihipertansif ajanlarla ..." cümlesi eklendi | §3: partner adı önceki cümlede; iki cümle de s.12'de, sayfa sınırı yok. |
| deksketoprofen | interactions[15] lityum alıntısı | önüne "-Lityum (birçok NSAİİ’lerle tanımlanmıştır): ..." cümlesi eklendi | §3: iki cümle de s.10'da. |
| deksketoprofen | interactions[25] zidovudin alıntısı | önüne "-Zidovudin: ..." cümlesi eklendi | §3: iki cümle de s.11'de. |

Belgede doğru yazımı bulunmayan hatalı adlar değişmedi: varfarinde ifodfamid, voriostat, transtuzumab, levotroksin, lumirakaksib, proproksifen, benzotonyum, asetominofen; deksketoprofende silikatlar.

Validate, çıkış 0: varfarin, klaritromisin, diklofenak ve deksketoprofen (her biri 1/1 şemadan geçti; alıntısı eksik veya yanlış alan yok; metinde bulunmayan alıntı yok).

Son sayılar (K158 sonrası): 7 yeni DÜZELT. **ONAY 42 · DÜZELT 30 · UÇ 0** (72 satır).
