# K166a ön-dolum onay kararları: C grubu (paket 34..49, 16 belge)

Karar ajanı: opus-karar-C (K148 yolu; K153, K162). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md`, `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164; emsal `reports/kub-onay-k162/C.md`.
Girdiler: `reports/kub-onay-k166a/review-C.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-5.md` (paket 34..41) ve `okuyucu-6.md` (paket 42..49).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kural ya da emsalle değişti) · **UÇ** (kurallar iki yönü de destekliyor; taslakta güvenli seçenek, yazara sorulur).
Her karar için KÜB metni (`sources/kub/txt/<id>.txt`) yeniden okundu.

**İkinci tarama.** review-C bağlam kaybettiği için indeks 34-44 (granisetron … lakozamid, 11 belge) için bulgu listesi alt sınır sayıldı. Bu 11 belgede §4.1-§4.6 baştan sona yeniden okundu ve taslağın her alanı metinle karşılaştırıldı. Yeni bulgular "ikinci tarama" etiketiyle aşağıda. Yeni bulgu 2 (amikasin bands[2], lakozamid bands[1]); ikisi de DÜZELT, lakozamid'inki ayrıca bir UÇ doğurdu. Öteki dokuz belgede yeni bulgu çıkmadı.

## Ortak kararlar

1. **Aynı derecede iki ifade → ağır olan (K37, kılavuz §5).** "Doz ayarı gerekmez" ile aynı hasta grubu için "dikkatle titre" birlikte geçiyorsa bant WARN olur (K162 kandesartan emsali). Seleksipag bands[0] taslakta zaten böyleydi. Lakozamid bands[1] aynı yapıdaydı ama NO_ISSUE yazılmıştı, DÜZELT. §5'teki "sayısal bant esas" önceliği sayısal ifade ile sözel ifade *aralık* üzerinde yarıştığında geçerli; aynı aralıktaki iki eylemi ayırmaz.
2. **Sayısal normal satır, sözel derecenin üst ucunu keser.** Belge "≥50 normal" diye sayısal sınır veriyorsa (K155-3: normal satır bant yazılmaz), sözel "hafif ila orta" bandı yalnız sayının boş bıraktığı aralığı doldurur (kılavuz §5 Öncelik). Amikasin bands[2] [30,90) → [30,50).
3. **Etkileşim kaynağı §4.3-§4.5 (K140-4).** §4.2'deki aynı cümle kaynak değil. Propofol "intravenöz lipid" kaynağı §4.2 s.4 → §4.4 s.11. Eylem değişmedi (K155-1 doz azaltım fiili → DOSE_LIMIT). K162 ramipril emsali.
4. **`normal_max_mg_per_day` (K156-8 harfiyen).** "Maksimum / aşmamalı" ile verilen en yüksek erişkin değer yazılır, "en yüksek doz" de bu ifadenin karşılığı sayıldı. Yoksa K140-2 uygulanır: tek değer, aralıkta üst uç, hesap gerekiyorsa null. "Çıkabilir / çıkartılabilir" öneri fiilidir (K157-3); "uygulanmıştır" ise bildirimdir, öneri değildir. Bu partide nebivolol 40, klindamisin 2700, sefprozil 1000, lakozamid 600, amikasin 1500 ve seleksipag null (hesap) bu kuralla onaylandı.
5. **Örnek listesindeki alt sınıf ayrı partner (K140-3, K142-13).** "bazı" niteleyicisi bu kuralı değiştirmez. Sertralin "antibiyotikler" ONAY.
6. **Ana fiil eylemi belirler (K156-1, K156-3).** Yasak, bir bilgilendirme ya da danışmanlık fiilinin içeriği olarak geçiyorsa CONTRAINDICATED olmaz; K157-1'in zaman penceresi kuralı yalnız yasak hükmünün kendisine uygulanır. Propofol alkol ONAY WARN.

## granisetron_3c404bb1d92b18c1

Bulgu yok. İkinci tarama: normal_max 9 (K156-8), postop 3 mg nota; böbrek "özel önlem gerekmez" derecesiz, bant yok; gebelik WARN; fenobarbital PK WARN (K140-6); QT uzatan ilaçlar ve serotonerjik ilaçlar (SSRI/SNRI) WARN; lorazepam, haloperidol ve simetidin "etkileşim yok" diye geçtiği için yazılmadı, doğru. Yeni bulgu yok.

## nebivolol_6d52f1ad25bed777

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ1 | measure | GFR → **ONAY** | Şiddetli derecenin geçtiği cümlede ölçü "serum kreatinin ≥ 250 µmol/L". µmol/L → mg/dL dönüştürme yasak, KDIGO sözel sınırları da mL/dk. SCr seçilseydi [null,30) uydurma bir eşik olurdu. Sözel bant GFR üzerinde tanımlı (K143, D20'nin "yoksa GFR" kolu). Kurallar çözüyor. |
| 2 | okuyucu-5 UÇ2 | bands[1] [30,90) | WARN → **ONAY** | §4.2 s.2 "Böbrek yetmezliği olan hipertansif hastalarda önerilen başlangıç dozu günde 2.5 mg'dır. Gerektiğinde, günlük doz 5 mg'a artırılabilir. Kronik kalp yetmezliğine sahip hafif-orta şiddetteki böbrek yetmezliği olan hastalarda ... doz ayarlamasına gerek yoktur." Hafif-orta bantta iki endikasyon iki farklı hüküm veriyor: HT'de doz sınırı, KKY'de ayar gerekmez. Bant başına birden çok rejim → WARN (K162 rivaroksaban/enoksaparin emsali), K37. |
| 3 | okuyucu-5 UÇ3 | interactions (CYP2D6 sınıfı) | yazılmaz → **ONAY** | §4.5 s.6 "bu enzimi inhibe edici maddelerle, özellikle de paroksetin, fluoksetin, tioridazin ve kinidin ile". Sınıf adı göndermeyle veriliyor. Belgede aynen geçmeyen ad kurulmaz (K142-16). Üyeler ayrı partner olarak yazılı. |
| 4 | review Minor | interactions diltiazem (ayrı partner) | yazılmaz → **ONAY** | "diltiazem tipi" bir sınıf tanımı (K140-3'ün "ör./gibi/parantez" örnek kalıbı değil). Sınıf → etken tablosu çözer; review önerisi reddedildi. |

İkinci tarama: normal_max 40 ONAY. s.2 "2 haftalık aralıklarla doz 40 mg’a kadar çıkartılabilir" erişkin üst sınırı (K157-3 "çıkabilir" emsali). KKY'deki "Tavsiye edilen en yüksek doz günde bir kez 10 mg" endikasyon koşullu, notta (K156-8). Gebelikte "sonlandırılmalıdır" CI (K156-11). Yeni bulgu yok.

## seleksipag_6b5cc78aa0608e38

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review Minor | interactions ERA / PDE-5 inhibitörü | WARN → **ONAY** | Eylemsiz PK bildirimi → WARN (K140-6). Pasajda K142-14'ün dışlama ifadesi ("klinik önem yok / istenmeyen olay artışı yok") geçmiyor. §4.1'deki endike kombinasyon kural değil, gürültü olarak nota yazılır. |

İkinci tarama: bands[0] [null,30) WARN. eGFR<30'da "başlangıçta değişiklik gerekmez" ile "titrasyon dikkatle" birlikte geçiyor, K37 (ortak karar 1). [30,90) NO_ISSUE; normal_max null (2×1600 mcg, hesap gerekir, K140-2). CYP2C8 güçlü inhibitör CI, orta inhibitör DOSE_LIMIT, indükleyici DOSE_LIMIT, UGT WARN (K164 in vitro + fiil). Yeni bulgu yok.

## vankomisin_274e90282aa7c8eb

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ4 | interactions proton pompa inhibitörleri | yazılmaz → **ONAY** | §4.5 s.11 "Oral uygulama: Clostridium difficile enfeksiyonları için lokal kılavuzlara uygun olarak proton pompa inhibitörlerinin ve anti-motilite ajanlarının kullanımının durdurulması göz önünde bulundurulmalıdır." Bu bir CDI yönetim cümlesi; K164'teki "kolitte peristaltik ilaç yasağı yazılmaz" kuralıyla aynı cümlede ve aynı gerekçeyle geçiyor. Burada PPI bir CDI risk faktörü (K141-10 ruhu), ilaç-ilaç etkileşimi değil. Öneri yalnız oral CDI kullanımına bağlı; çift olarak yazılsa i.v. vankomisin reçetelerini de WARN'lardı. Kurallar çözüyor. |

İkinci tarama: [null,20) WARN, [20,50) WARN (mg/kg, günlük mg yok). "Hafif-orta: başlangıç dozu azaltılmamalı" cümlesi NO_ISSUE bandı yapmaz (K155-3). normal_max 2000, gebelik WARN. Pediyatrik §4.4 ibuprofen hasta grubu maddesi, yazılmaz (K156-2). Yeni bulgu yok.

## di-lti-azem-hi-droklor-r_5ceef70172c0ed6f

Bulgu yok. İkinci tarama: i.v. beta-blokörler CI (yol partneri tanımlıyor, K157-1), oral beta-blokörler ayrı WARN; CYP3A4 substratları, anestezikler, buspiron, simetidin ve kinidin DOSE_LIMIT (K155-1); benzodiazepinler, midazolam, triazolam ve lovastatin WARN; rifampisin ve CYP3A4 indükleyicileri WARN; gebelik CI + conflicts (K156-11); böbrek ifadesi derecesiz, bant yok. Yeni bulgu yok.

## telmisartan_c2ee08f979b5809a

Bulgu yok. İkinci tarama: bands[0] DOSE_LIMIT 20, titrasyon öncesi sınır (K156-8). [30,90) NO_ISSUE; normal_max 80; gebelik CI; aliskiren WARN (hasta koşullu yasak, K156-4); insülin ve antidiyabetikler DOSE_LIMIT. §4.4 alt başlığı ek hasta koşulu değil, diyabet bilgisi partnerden geliyor. "Spirinolakton" belgede tek yazım, K158 uygulanmaz (doğrusu belgede geçmiyor). Yeni bulgu yok.

## temozolomid_011d9588e8cf8df0

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ5, review Minor | bands | bant yok → **ONAY** | §4.2 s.4 "herhangi derece böbrek fonksiyon bozukluğu olan hastalarda doz azaltımına gerek duyulmamaktadır. Ancak, MİDİZOL bu hastalara verilirken dikkatli olunmalıdır." "Herhangi derece" §5 tablosundaki hiçbir dereceyi adlandırmıyor; anlamca derecesiz "böbrek yetmezliğinde" ile aynı. Derecesiz ifade bant olmaz (K143 §5). [null,90) WARN yazmak bu dışlamayla çelişir. Review'in (b) önerisi reddedildi; kurallar çözüyor. |

İkinci tarama: gebelik CI; hypersensitivity temozolomid + dakarbazin; valproik asit WARN, miyelosupresif ajanlar WARN. §4.4'teki steroid/deksametazon cümleleri hasta grubu ve risk faktörü maddesi olduğu için yazılmadı (K156-2, K141-10), doğru. Yeni bulgu yok.

## amikasin_dae0e9440aefba80

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | **ikinci tarama** | bands[2] | {30,90,WARN} → **DÜZELT** | {30,50,WARN} | §4.2 s.2 "Normal böbrek fonksiyonuna sahip (kreatinin klirensi ≥50 mL/dak) yetişkinler ve ergenler için önerilen intramusküler ya da intravenöz doz ...": ≥50 sayısal olarak olağan doza bağlanmış, bu normal satır bant yazılmaz (K155-3). Sözel s.5 "Hafif ila orta derecede böbrek yetmezliği olan hastalarda, dozlama aralığı çukur değerine dayanır" yalnız sayının boş bıraktığı [30,50)'yi doldurur (kılavuz §5 Öncelik; ortak karar 2). Eski [30,90) bandı ≥50 hastalarına da WARN veriyordu. Alıntı aynı kaldı; not güncellendi. |

Öteki alanlar ONAY. [null,20) WARN ("kaçınılmalıdır" dozlama rejimi, K133); [20,30) WARN (sözel şiddetli bant boş dereceyi dolduruyor); normal_max 1500 ("1,5 gramı geçmemelidir"); gebelik WARN; hypersensitivity "aminoglikozit". "Diüretikler" eş ad olduğu için ayrı yazılmadı. Penisilin tipi ilaçlar WARN (K140-6; §4.4 "ciddi böbrek yetmezliğinde anlamlı", K162 rivaroksaban "yüksek riskte anlamlı" emsali). Tiamin ve indometazin WARN.

## irinotekan_7c0a91517a8f1ff3

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ1, review Minor | interactions[14] loperamid | WARN → **UÇ** | §4.4 s.5 "Hasta daha önceki kürlerde geç diyare geçirmiş olsa dahi, loperamid profilaktik olarak verilmemelidir." Aynı belgede loperamid geç diyarenin önerilen tedavisi (s.5 "Geç diyarede önerilen diyare tedavisi yüksek doz loperamiddir"); hastanın ilacı taburculukta temin etmesi isteniyor. K156-4 zamanla nitelenmiş yasağı WARN'a çeviriyor ama bunun ilaç-ilaç çifti mi, hastalık yönetimi mi olduğunu söylemiyor. K164'ün "kolitte peristaltik ilaç yasağı yazılmaz" kuralı kolit bağlamına özgü. Araç profilaktik ve terapötik kullanımı ayıramaz, yani WARN her önerilen tedavi reçetesini işaretler. Taslakta güvenli seçenek WARN kaldı. |

İkinci tarama: lab TBil ÜSN [1.5,3) WARN / [3,null) CI; gebelik CI; böbrek ifadesi derecesiz, bant yok; bevasizumab DOSE_LIMIT (K155-1, K156-3); deksametazon WARN (K156-5 advers artış); CYP3A4 örnekleri ayrı partner (K140-3); "non- depolarizan ilaçlar" belgedeki yazımla aynen (K142-16). Yeni bulgu yok.

## klindamisin_6993b8bb263f7321

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ2 | normal_max_mg_per_day | 2700 → **ONAY** | Belgede günlük doz için "maksimum / aşmamalı" yok, bu yüzden K140-2 uygulanır: en yüksek önerilen aralığın üst ucu, s.2 "günde 1,2-2,7 g". s.2'deki "günde 4,8 g’a kadar varan dozlar intravenöz olarak uygulanmıştır" bir bildirim, öneri değil (K157-3'teki "çıkabilir" ise öneri fiiliydi). Kurallar çözüyor; ortak karar 4. |

İkinci tarama: §4.4'teki nefrotoksik ilaç listesi hasta grubu maddesi, yazılmaz (K156-2). Peristaltizmi önleyen ilaçlar kolit bağlamında geçtiği için yazılmaz (K164). Yeni bulgu yok.

## lakozamid_0edd659b058f8825

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | **ikinci tarama** | bands[1] [31,null) | NO_ISSUE → **DÜZELT** | WARN | §4.2 s.2 aynı paragrafta: "Hafif ve orta şiddette böbrek yetmezliği olan hastalarda (kreatinin klirensi> 30 ml/dak) herhangi bir doz ayarlamasına gerek yoktur. Hafif veya orta şiddette böbrek yetmezliği olan hastalarda 200 mg’lık yükleme dozu düşünülebilir ancak daha sonraki doz titrasyonu (günlük 200 mg’dan fazla) dikkatle uygulanmalıdır." Aynı hasta grubu için iki ifade var, K37 gereği ağır olan WARN (ortak karar 1; K162 kandesartan ve bu partideki seleksipag bands[0] emsali). Notun "sayısal bant esas, WARN'a çevrilmedi" gerekçesi §5 önceliğini yanlış uyguluyordu. Alıntı iki ardışık cümleyi birlikte taşıyor, artık alanı tek başına destekliyor. Not güncellendi. |
| 2 | **ikinci tarama** (DÜZELT 1'in sonucu) | bands[1] üst ucu | null → **UÇ** | null (taslakta) | NO_ISSUE'da açık üst uç zararsızdı. WARN'da ise ≥90 normal böbrek işlevini de işaretliyor. Sayısal ifade yalnız alt ucu veriyor (">30", K140-7). Sözel "hafif ve orta" KDIGO üst ucu 90'ı ima ediyor, ama §5 "sayısal esas" kuralı açık üst ucu sözel derece adıyla kesmeyi açıkça düzenlemiyor (gefitinib/pramipeksol emsalleri NO_ISSUE'du). Taslakta daha geniş WARN kaldı. |

İkinci tarama, öteki alanlar ONAY: bands[0] [null,31) DOSE_LIMIT 250 ("maksimum idame dozu"); normal_max 600 (K156-8: "önerilen maksimum günlük doz", monoterapi 600 ve ek tedavi 400 içinde en yüksek erişkin değer); gebelik WARN; PR aralığını uzatan ilaçlar, antiaritmikler ve sodyum kanal blokörleri WARN; güçlü CYP2C9/CYP3A4 inhibitörleri WARN (K164); kuvvetli enzim indükleyicileri ve rifampisin WARN; enzim indükleyici AED'ler WARN; alkol WARN (K156-1). Midazolam yazılmadı, doğru: Cmaks %30 artıyor ama aynı pasajda "Lakozamid in vivo olarak CYP2C19 ve CYP3A4 enzimlerini klinik açıdan anlamlı bir ölçüde inhibe etmez veya indüklemez" deniyor (K142-14, K156-5). Omeprazol de yazılmadı, doğru ("klinik açıdan anlamlı bir değişikliğe neden olmamıştır").

## propofol_0ce2c1843571a691

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[20] intravenöz lipid | DOSE_LIMIT, kaynak §4.2 s.4 → **DÜZELT** (yalnız kaynak) | DOSE_LIMIT, KÜB §4.4 s.11 | §4.4 s.11 "Eğer hasta aynı zamanda başka bir intravenöz lipid alıyorsa miktarı, propofol formülündeki infüze edilen lipid miktarı hesaba alınarak, azaltılmalıdır." Etkileşim §4.3-§4.5'ten alınır (K140-4, K162 ramipril emsali). §4.2 s.4'teki aynı cümle kaynak değil; source ve field_sources §4.4'e çevrildi. Eylem kaldı: doz azaltım fiili → DOSE_LIMIT (K155-1). Eylem çifte ait, azaltılanın öteki ürün olması bunu değiştirmez. Review'in "yazılmaz" seçeneği reddedildi: i.v. lipid emülsiyonu reçeteli bir üründür, cümlede açık doz fiili var. |
| 2 | okuyucu-6 UÇ3 | interactions[8] alkol | WARN → **ONAY** | — | §4.4 s.9 "... en az 8 saat boyunca hastalar alkol alınmaması konusunda bilgilendirilmelidir." Ana fiil "bilgilendirilmelidir" (danışmanlık); yasak bu fiilin içeriği (K156-3: ana fiil geçerli). K157-1'in zaman penceresi kuralı yasak hükmü içindir. §4.5'te alkol SSS depresanı örneği olarak eylemsiz WARN (K156-1). Kurallar çözüyor; ortak karar 6. |

## risedronat_b7f9de478a64eefe

Bulgu yok. Doğrulama: bands[0] [null,30) CI (§4.2 ve §4.3); bands[1] [30,90) NO_ISSUE (sözel hafif-orta, K143); normal_max 5; gebelik CI; polivalan katyonlar ile kalsiyum, magnezyum, demir ve alüminyum WARN ("aynı zamanda alınmamalıdır" zamanla nitelenmiş yasak, K156-4); hipokalsemi için sayısal eşik yok, lab yazılmadı.

## sefprozil_ad0d189570d5cbee

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review Minor | normal_max_mg_per_day | 1000 → **ONAY** | §4.2 s.2 "En yüksek günlük pediyatrik doz, yetişkinler için önerilen günlük en yüksek dozu geçmemelidir." Belge erişkin günlük en yüksek dozu "geçmemelidir" kalıbıyla bir sınır olarak tanımlıyor; sayısı §4.6 s.5'te "en yüksek günlük insan dozunun (1000 mg)" diye veriliyor. "En yüksek" = maksimum, bu yüzden K156-8 uygulanır (ortak karar 4). Değer §4.2 rejimleriyle (12 saatte bir 500 mg) tutarlı ama hesapla değil açık sayıyla alındı. Alıntının hayvan çalışması cümlesinde olması değeri değiştirmez, nota yazıldı. |

Öteki alanlar review ile aynı: ONAY.

## sertralin_4c36e5b917d1b1dc

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ4, review Minor | interactions[28] antibiyotikler | WARN → **ONAY** | §4.5 s.10 "QTc aralığını uzatan ilaçlar (bazı antipsikotikler ve antibiyotikler gibi) ile eş zamanlı kullanımı ... riskini arttırabilir". Örnek listesindeki alt sınıf ayrı partner (K140-3, K142-13); "bazı" niteleyicisi kuralı değiştirmez, "antipsikotikler" de aynı muameleyi görüyor. Aşırı genişlik sınıf → etken tablosunun işidir. Review'in (b) eğilimi reddedildi; kurallar çözüyor. |

## tenofovir-disoproksil_9eb3bd35dcd33873

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ5 | bands[2] [50,81) | WARN → **ONAY** | §4.2 s.3 "... hafif böbrekyetmezliği (kreatinin klerensi 50-80 mL/dak) için uzun süreli güvenlilik verisi değerlendirilmemiştir. Bu nedenle, böbrek yetmezliği olan yetişkin hastalarda, tenofovir disoproksil fumarat yalnızca tedavinin olası faydalarının olası risklerden daha ağır bastığı düşünülüyorsa kullanılmalıdır." Hafif derece sayıyla adlandırılmış ve "Bu nedenle" ile fiile bağlanmış: sınırlı veri + fiil → WARN (K149-2). Hafif alt başlıktaki "245 mg ... desteklemektedir" cümlesi kısıtı kaldırmaz (K164: eylemsiz yön alt başlıkları başlığın kapsamını bitirmez). Kurallar çözüyor. |
| 2 | okuyucu-6 UÇ6 | interactions lamivudin, abakavir | yazılmaz → **UÇ** | §4.4 s.5 "Tenofovir disoproksil fumarat, günde tek doz rejimi halinde lamivudin ve abakavirin yanı sıra lamivudin ve didanozinle de kombine edildiğinde, HIV hastalarında yüksek oranda virolojik yetmezlik ve erken evrede direnç geliştiği rapor edilmiştir." Gerekçe etkililik kaybı: P18 belirsiz kural 11 karara bağlanmadı. Kombinasyon ikili değil, üçlü rejim. K156-5 "advers olay artışı → WARN" güvenlilik içindir. §4.5'e göre lamivudin ile klinik anlamlı PK etkileşimi yok. Taslakta güvenli seçenek "yazma" kaldı; didanozin zaten WARN. |

## Bant örtüşme taraması (16 belge)

`bands` ve ölçü başına `lab` aralıkları sıralanıp komşu çiftlerde örtüşme ve `lower >= upper` arandı. Lakozamid'in iki bandı ([null,31) / [31,null)) ve amikasin'in üç bandı ([null,20) / [20,30) / [30,50)) DÜZELT'ten sonra komşu ve örtüşmesiz. Son tarama 16/16 temiz. Lab kuralı olan tek belge irinotekan (TBil [1.5,3) / [3,null)), temiz.

## Doğrulama

16 belgenin her birinde (değişen üçü dahil) `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166a/_packets.json` çıkış 0: şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0. Lakozamid bands[1]'in iki cümlelik yeni alıntısı ve propofol interactions[20]'nin §4.4 alıntısı, boşlukları sıkıştırılmış metinde birebir bulundu.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| granisetron | 0 | 0 | 0 |
| nebivolol | 4 | 0 | 0 |
| seleksipag | 1 | 0 | 0 |
| vankomisin | 1 | 0 | 0 |
| diltiazem | 0 | 0 | 0 |
| telmisartan | 0 | 0 | 0 |
| temozolomid | 1 | 0 | 0 |
| amikasin | 0 | 1 | 0 |
| irinotekan | 0 | 0 | 1 |
| klindamisin | 1 | 0 | 0 |
| lakozamid | 0 | 1 | 1 |
| propofol | 1 | 1 | 0 |
| risedronat | 0 | 0 | 0 |
| sefprozil | 1 | 0 | 0 |
| sertralin | 1 | 0 | 0 |
| tenofovir-disoproksil | 1 | 0 | 1 |
| **toplam** | **12** | **3** | **3** |

İkinci taramada yeni bulgu: 2 (amikasin bands[2] DÜZELT; lakozamid bands[1] DÜZELT, bunun doğurduğu üst uç UÇ'u ayrı satırda).

Değişen dosyalar (`rules/kub/on_dolum_k166a/`): `amikasin_dae0e9440aefba80.json` + `.notes.json`, `lakozamid_0edd659b058f8825.json` + `.notes.json`, `propofol_0ce2c1843571a691.json` + `.notes.json` (yalnız kaynak, alıntı ve not).

## Yazara giden uç durumlar

1. **irinotekan_7c0a91517a8f1ff3 · interactions[14] loperamid** · (a) WARN (K156-4, zamanla nitelenmiş yasak) · (b) yazılmaz (önerilen geç diyare tedavisi; hastalık yönetimi, K164 kolit kuralının ruhu) · alıntı §4.4 s.5 "Hasta daha önceki kürlerde geç diyare geçirmiş olsa dahi, loperamid profilaktik olarak verilmemelidir." · taslak (a), **öneri (b)**: araç profilaksiyi tedaviden ayıramaz, WARN önerilen tedavinin her reçetesini işaretler.
2. **lakozamid_0edd659b058f8825 · bands[1] üst ucu** · (a) [31,null) WARN (sayısal ">30" açık uç, K140-7) · (b) [31,90) WARN (sözel "hafif ve orta" KDIGO üst ucu; ≥90 bantsız) · alıntı §4.2 s.2 "Hafif ve orta şiddette böbrek yetmezliği olan hastalarda (kreatinin klirensi> 30 ml/dak) ..." · taslak (a), **öneri (b)**: dikkat yönergesi böbrek yetmezliği olan gruba ait, normal işlevli hastayı WARN'lamamalı.
3. **tenofovir-disoproksil_9eb3bd35dcd33873 · interactions lamivudin, abakavir** · (a) yazılmaz · (b) ikisi de WARN (K156-5) · alıntı §4.4 s.5 "... günde tek doz rejimi halinde lamivudin ve abakavirin yanı sıra lamivudin ve didanozinle de kombine edildiğinde, HIV hastalarında yüksek oranda virolojik yetmezlik ..." · taslak (a), **öneri (a)**: gerekçe etkililik (P18-11) ve üçlü rejim; ikili çift standart eş ilaç lamivudini her reçetede işaretler.
