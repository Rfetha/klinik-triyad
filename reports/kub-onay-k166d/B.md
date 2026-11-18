# K166d ön-dolum onay kararları: B grubu (paket 17..33, 17 belge)

Karar ajanı: karar-B (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164, K167, K168, K169 (K168-2 ve K169-3 bağlayıcı). Emsal biçim: `reports/kub-onay-k166c/B.md`.
Girdiler: `review-B.md` (sonnet inceleme, 0 Important, 27 Minor), okuyucu UÇ kayıtları `okuyucu-2.md` (yalnız baklofen paket 17 bu dilimde; baklofen için UÇ yok), `okuyucu-3.md` (paket 18..25, UÇ-1..2) ve `okuyucu-4.md` (paket 26..33, UÇ-1..4 ve teofilin notu).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi ya da UÇ kuralla kapandı) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider) · **DÜŞÜR** (mükerrer etken).
Her madde için KÜB metni (`text_path`) okundu. `A.md` bu rapor yazılırken tamamlandı, `C.md` henüz yoktu. Ortak okumalar A'nın (B), (D) ve (E) ortak kararlarıyla aynı yöndedir.

Koordinatörün "özel" listesindeki adenozin, adrenalin, alfa-lipoik-asit, rokuronyum, seftibuten, teriflunomid, tigesiklin ve tirzepatid paket 9..16'dadır, yani A dilimindedir. okuyucu-2 UÇ-1..5 `A.md`'de kapatıldı (no 3, 6, 8, 14, 16, 17, 18, 27). Bu ajan o belgelere dokunmadı.

## Ortak kararlar

1. **Doz fiili hasta alt grubuyla nitelense de DOSE_LIMIT olur** (K155-1, K156-3). K156-4 ve K157-1 yalnız yasakları (CI) koşulla WARN'a indirir. Doz fiilini zayıflatan bir kural yok. Bu dilimde koşullu doz fiilleri hep DOSE_LIMIT kaldı: tofasitinib anti-diyabetikler ("Hipogliseminin görülmesi durumunda"), ropinirol HRT ("durdurulursa veya başlatılırsa"), valproat rufinamid (<30 kg çocuk), vortioksetin [25] ve [41] ("bireysel yanıta bağlı"). Hasta alt grubu (genotip, eş zamanlı ikinci ilaç) partner adına girmez. Tek partnerli satır bu koşulu taşıyamaz. Bu sınır WARN için de geçerlidir, yani eylemi değiştirmez. Uygulamalar: vortioksetin [30]-[40] ve brekspiprazol [11] (koordinatörün istediği tek ilke), propiverin [13]-[15].
2. **"En düşük dozla başla" doz kısıtıdır** (K155-1, K156-3). Onaylı verapamil–statin "mümkün olan en düşük dozda başlanmalı" ve k166c B ortak karar 8 paliperidon–levodopa DOSE_LIMIT'tir. Uygulamalar: doksazosin PDE-5 ve propiverin "15 mg/ gün dozu ile başlamalıdır".
3. **Ek koşula bağlı kesme eşiği WARN lab'dir** (K156-4, K157-1; k166c B ortak karar 11 tolvaptan, k166b B eltrombopag; A ortak (D)). Koşulsuz eşik CI kalır. K149-1 belgeye özgüdür (K150). Uygulama: desmopressin Na.
4. **Alıntı alanı tek başına desteklemeli** (kılavuz §3; A ortak (B)). Eylem fiili aynı sayfada bitişik cümledeyse ya da listenin son maddesindeyse alıntı oraya kadar uzatılır. Eylem cümlesi başka sayfadaysa alıntı tek sayfa kuralıyla sınırlı kalır (k166c B levosetirizin ve miglitol emsali). Partneri adlandırmayan bir dipnot, partneri taşıyan alıntının yerine geçmez. Uzatılanlar: erdostein, teofilin [16] ve [50]-[52], vortioksetin, doksazosin. §4.3 yalnız "etkin madde" diyorsa hypersensitivity alıntısı o §4.3 cümlesidir (K140-1): desmopressin. Sınırlı kalanlar: hidrokortizon, teofilin [7]-[15], tofasitinib [16]-[18], baklofen morfin.
5. **Sınıf üyesi ve adsız grup satırları** (K168-2, K140-3; A ortak (E)). Belgenin "örn./gibi" ile örnek verdiği mekanizma grubu satır alır. Ad metindeki ifadedir. Yalnız hal eki düşer (k166c B "propofolü" emsali), eksiltili ifade düzeltilmez (K147-3). Uygulama: tofasitinib "orta derecede CYP3A4 ve potent CYP2C19 (örn. flukonazol) inhibisyonuna sebep olan bir veya birkaç ilaç". Ad aynen geçmiyorsa satır kurulmaz: bikalutamid "sınıf IA/III antiaritmik" (K142-16; onaylı abirateron emsali).
6. **Üyenin kendi kaçışlı hükmü varsa üye WARN'dır** (K167-2 kullanıcı kararı, sitalopram selejilin/linezolid emsali). Sınıf satırı §4.3'teki koşulsuz CI'sini korur. Uygulama: vortioksetin moklobemid ve linezolid. K169-3'teki "üye sınıfın eylemini alır" ilkesi, üyenin kendi cümlesi eylemsiz olduğunda uygulanır.
7. **§4.4'te ilaç kombinasyonuyla bildirilen advers olay çifttir** (K140-4, K156-5). Eylemsiz olduğu için WARN olur. Risk faktörü listesi değildir (K141-10). Endikasyonun olağan eş ilacı olması satırı kaldırmaz (K169-3). Uygulama: sitarabin siklofosfamid ve daunorubisin.
8. **Bant kaynağı** (kılavuz §4 `source`; k166c B ortak karar 11). Belge düzeyi `source`, böbrek bandının bölümü ve sayfasıdır. Uygulama: baklofen.
9. **`normal_max`** (K156-8, K168-2; A ortak (G)). On yedi değer denetlendi, değişiklik çıkmadı. Değer yazılanlar: baklofen 100, bikalutamid 150, bisoprolol 20, propiverin 30, ropinirol 24, semaglutid 14, valproat 3000, vortioksetin 20, brekspiprazol 4, doksazosin 16. Null kalanlar: bupivakain (tek seferlik spinal doz), desmopressin (µg/kg), erdostein (mL, hesap), hidrokortizon (tekrarlı IV, hesap), sitarabin (mg/m²), teofilin (mg/kg ve tablet sayısı), tofasitinib (2×5 mg, hesap).
10. **Mükerrer etken: yok** (review-B, okuyucu-3, okuyucu-4 ile aynı). Bu dilimde DÜŞÜR yok.

## baklofen_94c17686ab974557

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | source | "KÜB §4.5, s.5" → **DÜZELT** | "KÜB §4.4, s.4" | Ortak karar 8. Tek bant ([null,30) WARN) ve `measure`/`bands[0]` alıntısı §4.4 s.4'tedir. |
| 2 | review Minor | interactions[11] morfin WARN | → **ONAY** | — | §4.5 s.5-6 "Ek olarak, morfin ve intratekal baklofen ile eşzamanlı kullanım ile hipotansiyon bildirilmiştir. ... solunumun ve kardiyovasküler fonksiyonların dikkatle izlenmesi gereklidir." SSS depresanı paragrafındaki eylemsiz advers olay bildirimi WARN olur (K156-5). Cümle sayfa sınırına taşıyor, alıntı s.5 parçası (ortak karar 4). İntratekal form partneri değil baklofenin kendisini niteliyor (K157-1 uygulanmaz). Belge oral ürün için §4.5'te bildirdiği için satır kalır. Not eklendi. |

İkinci tarama: [0] böbrek fonksiyonunu etkileyen ilaçlar DOSE_LIMIT (§4.4 "günlük dozu ayarlanmalıdır", bağımsız cümle, K156-2 dışı); [1]-[2] DOSE_LIMIT ("dozu buna göre ayarlanmalıdır"); gebelik WARN; bulgu yok.

## bikalutamid_8554d516736c5d55

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | "sınıf IA", "sınıf III" alt sınıf satırları | yazılmadı → **ONAY** | — | Ortak karar 5. §4.5 s.5 "sınıf IA (örn. kinidin, disopiramid) veya sınıf III (örn. amiodaron, ...) antiaritmik ilaçlar": "sınıf IA antiaritmik ilaçlar" ve "sınıf III antiaritmik ilaçlar" metinde bitişik geçmiyor. Ad kurmak K142-16'ya aykırı. Sınıf satırı "antiaritmik ilaçlar" ve yedi örnek yazılı. Onaylı abirateron aynı cümlede aynı seçimi yapmış. |

## bisoprolol-fumarat_c59706ad90b7fa7a

Review ve okuyucu bulgusu yok. §4.2-§4.5 tarandı. [null,20) DOSE_LIMIT 10, [30,90) NO_ISSUE, epinefrin DOSE_LIMIT ağır eylem (K141-12) ve "genellikle önerilmez" WARN (K156-4) doğru. Bulgu yok.

## bupivakain_4de1d827b90c8c6e

Review ve okuyucu bulgusu yok. §4.2-§4.5 tarandı. [0] "antikoagülan" CI doğru: §4.3 "devam eden antikoagülan tedavisi gören hastalara uygulanmamalıdır" koşulsuz §4.3 ilaç maddesi (K140-4). "ileri derecede" → [null,30) WARN (D21). Bulgu yok.

## desmopressin-asetat_248adbb7bcdaf50c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ-1, review Minor | lab[0] Na [null,130) | WARN → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 3. §4.4 s.3 "Vücut ağırlığında kademeli bir artış varsa ve serum sodyum düzeyi 130 mmol/litre’nin altına ... düşerse ... OCTOSTIM uygulaması derhal durdurulmalıdır." Kesme eşiği "ve" ile ek klinik koşula bağlı. Bu, tolvaptan 3×+BT/INR ve eltrombopag türüdür: WARN. Review'un önerdiği K149-1 spironolakton emsali belgeye özgü bir kullanıcı kararıdır ve kılavuza girmedi (K150). §4.3 "Bilinen hiponatremi" sayısızdır. Not eklendi. |
| 2 | review Minor | hypersensitivity[0] alıntısı | §4.4 s.4 → **DÜZELT** | `field_sources` §4.3 s.2 "Etkin maddeye veya 6.1 bölümünde verilen yardımcı maddelerden herhangi birine karşı aşırı duyarlılık," | Ortak karar 4. Kılavuz §4 hypersensitivity ve K140-1 bu durumda alıntının o §4.3 cümlesi olmasını ister. Değer "desmopressin" değişmedi. §4.4 cümlesi nota düştü. |
| 3 | review Minor | interactions[0] Diüretik ajanlar WARN | → **ONAY** | — | §4.4 s.3 "Diüretik ajanlarla tedavinin gerektiği hastalarda aşırı sıvı yüklemesini önlemek için önlemler alınmalıdır." Bu bağımsız ve fiilli bir cümle. Başka hasta koşuluna bağlı değil, liste içinde de değil, yani K156-2 dışında kalır (k166c B ortak karar 9). Ranitidin NSAİİ satırında ek hasta koşulu vardı, burada yok. |

## erdostein_2b683539ef909c5f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | bands[0] alıntısı | → **DÜZELT** | `field_sources.bands[0]` §4.3 s.2 "ERDOVENT, ağır böbrek yetmezliğinde (kreatin klerens <25 mL/dak) veya ağır karaciğer yetmezliğinde • Aktif peptik ülserli hastalarda kontrendikedir." | Ortak karar 4. Liste "kontrendikedir" fiilini son maddede paylaşıyor (K156-7). Alıntı artık CI eylemini taşıyor. Değer ([null,25) CI, CrCl) değişmedi. `measure` alıntısı ölçüyü zaten taşıyor. Not eklendi. |

## hidrokortizon_18520a84743b1a50

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, koordinatör özel | interactions[16] İZONİYAZİD, [22] KOBİSTAT alıntıları | DOSE_LIMIT → **ONAY** | — | Ortak karar 4. Tablo 1 "Antibakteriyel / CYP3A4 inhibitörü" etiketi s.11 sonunda, "- İZONİYAZİD" ise s.12 başında. "Farmakokinetik Güçlendirici / CYP3A4 inhibitörleri" s.12 sonunda, "KOBİSTAT" s.13 başında. Alıntı tek sayfaya sığmak zorunda (kılavuz §3). Eylem sınıf etiketinden gelir: "Bir CYP3A4 inhibitörü ... varlığında ... hidrokortizon dozu azaltılabilir" (K155-1, K155-2; K169-2 metilprednisolon). Taslak notu açıklıyor. |

## propiverin_2f3fdaf26882ddbd

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ-2, review Minor | interactions[13] Potent CYP 3A4/5 inhibitörleri, [14] potent FMO inhibitörleri, [15] metimazol | WARN → **DÜZELT** (UÇ kuralla kapandı) | DOSE_LIMIT (üç satır) | Ortak karar 1 ve 2. §4.5 s.3 "Potent CYP 3A4/5 inhibitörleriyle metimazol gibi potent flavin-içeren monoksijenaz (FMO) inhibitörlerini kombine kullanan hastalarda, tedavi 15 mg/ gün dozu ile başlamalıdır." Ana yönerge, normal 30 mg dozun altında bir başlangıç dozu. "Ancak dikkatli kullanılmalıdır" ikinci cümle (K156-3). Okuyucunun iki itirazı eylemi değiştirmiyor. (i) Eş zamanlı koşulu tek partnerli satır taşıyamaz, ama bu WARN için de geçerli. (ii) Başlangıç dozu itirazını onaylı verapamil–statin "en düşük dozda başlanmalı" DOSE_LIMIT emsali karşılıyor. Not eklendi. |
| 2 | review Minor | interactions[4] partner adı | "antikolinerjikler" → **DÜZELT** | "antikolinerjikler (sistemik uygulandığında)" | §4.5 s.3 "antikolinerjikler (sistemik uygulandığında), amantadin,". Uygulama yolu partneri tanımlıyor (K157-1 "sistemik NSAİİ" türü), ad belgenin ifadesidir (K142-16). Niteleyici düşerse inhale ya da topikal antikolinerjik de işaretlenir. Alıntı zaten bu ifadeyi içeriyor. Not eklendi. |

## ropinirol_cda78423b9de81c3

Review ve okuyucu bulgusu yok (okuyucu-3 bu belge için UÇ üretmedi). §4.2-§4.5 tarandı. [null,30) WARN (diyaliz koşullu kontrendikasyon, K167-1 meloksikam emsali), [30,51) NO_ISSUE, normal_max 24 ve HRT DOSE_LIMIT doğru. Bulgu yok.

## semaglutid_50728fe60cca626c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-4, review Minor | bands[0] [null,30) | LIMITED_DATA → **ONAY** (UÇ kuralla kapandı) | — | §4.2 s.2'de aynı dereceye üç ifade düşüyor: "Hafif, orta veya şiddetli ... doz ayarlaması gerekmemektedir" (NO_ISSUE), "Şiddetli ... deneyim sınırlıdır" (LIMITED_DATA) ve "Son evre ... önerilmemektedir" (WARN). Son evre [null,30)'un içinde kalır, ayrı bant olmaz (kılavuz §5). Öncelik kuralı ağır olanı ister (§5). Okuyucunun eksik bulduğu sıra K59-1'de var: "klinik DEVRET (KURAL_EKSIK, VERI_SINIRLI) > UYAR". "Sınırlı" ile "önerilmemektedir" ayrı cümlelerde, bu yüzden K149-2 uygulanmaz. Onaylı ramipril, metamizol ve dosetaksel [null,x) LIMITED_DATA aynı yönde. Not eklendi. |

## sitarabin_ad587126bdc3daea

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-1, review Minor | bands orta [30,60) | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | §4.2 s.2 "Kreatinin klirensi 60ml/dak.’dan düşükse beraberinde nörotoksisite riskinde bir artış olur." Eylem fiili yok, K131 tablosuna oturmuyor. Kılavuz §4.0 son cümlesi: "Tabloya oturmayan ya da belirsiz cümle: alanı boş bırak". "Dozun azaltılması gerekebilir" derecesiz ve mg'sız (§5 kapsam dışı). K140-6 yalnız etkileşim içindir. İki cümleyi birleştirip bant kurmak yorum olur (kılavuz §2). Not eklendi. |
| 2 | review Minor | siklofosfamid, daunorubisin | yazılmadı → **DÜZELT** | +interactions[13] siklofosfamid WARN, FS §4.4 s.5 "Kemik iliği transplantasyonu için hazırlık olarak siklofosfamid ile kombine halde deneysel yüksek doz sitarabin tedavileri ardından ölümle sonlanan kardiyomiyopati olguları bildirilmiştir."; +interactions[14] daunorubisin WARN, FS §4.4 s.4 "Akut, non-lenfatik lösemi hastalarında yüksek doz sitarabin, daunorubisin ve asparajinaz tedavisi ile konsolidasyon sonrasında periferik motor ve duyusal nöropati ortaya çıkabilir." | Ortak karar 7. İki cümle de sitarabinin belirli bir ilaçla kombinasyonunda advers olay bildiriyor. Risk faktörü listesi ya da hasta durumu cümlesi değiller (K141-10, K140-4). Aynı belgede aynı türden intratekal metotreksat ve L-asparaginaz satırları WARN. "Deneysel yüksek doz" nitelemesi zaten WARN olan eylemi değiştirmez (K156-4). Taslağın "rejim bileşeni" gerekçesi beta-asetildigoksin cümlesi için doğru: orada etkileşim digoksin ile rejim arasında, rejim üyeleri partner değil. Bu iki cümlede ise etkileşim sitarabin ile adı geçen ilaç arasında. "asparajinaz" mevcut L-asparaginaz satırının eş adı (K156-6). Not güncellendi. |

## teofilin_9654df804bc3f365

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[50] ranitidin, [51] asiklovir, [52] zafirlukast alıntısı | → **DÜZELT** | FS §4.5 s.5, gözlem cümlesi + "Eş zamanlı kullanımda bireysel olarak gerekli olan teofilin miktarı dikkatli biçimde belirlenmelidir." | Ortak karar 4. Eylem cümlesi aynı sayfada bitişik. DOSE_LIMIT değeri değişmedi. |
| 2 | review Minor | interactions[16] morisizin alıntısı | → **DÜZELT** | FS §4.5 s.5 "morisizin gibi ilaçlarla birlikte kullanımda. Bu ilaçlardan herhangi biriyle birlikte kullanıldığında kandaki teofilin seviyesi ölçülmeli ve gerektiğinde doz artırımı yapılacak şekilde doz yeniden belirlenmelidir." | Ortak karar 4. [7]-[15] s.4'te kaldığı için sayfa sınırıyla sınırlı. Not eklendi. |
| 3 | okuyucu-4 not, review özeti | ilaç kimliği | → **ONAY** (yalnız bilgi; taslağa etkisi yok) | — | ilaclardb'de teofilin ürünlerinin (POLTEOFILIN, NEOFLEKS ... TEOFILIN; ATC R03DA04) ham etken alanında "Sefaklor Monohidrat" yazıyor. Onaylı `sefaklor` (J01DC04) ile görünen ortaklık bu veri hatasından geliyor. Mükerrer değil. **Yazara bildirilecek kimlik sorunu** (kural/eylem UÇ'u değil): ad çözümleme bu ürünleri sefaklora bağlarsa teofilin kuralı uygulanmaz, sefaklor kuralı yanlış ürüne uygulanır. `data/drug_identity.json` ve kaynak tablolar (`rules/archive/`) ayrı işte denetlenmeli (K165 ve `reports/kimlik-belirsiz-k162.md` türü). |

## tofasitinib-sitrat_97cb1ed7ff2d4a8b

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, koordinatör özel | interactions[16]-[18] alıntısı | DOSE_LIMIT → **ONAY** | — | Ortak karar 4. Doz eylemi §4.5 s.20 Şekil 1'in "a" dipnotunda: "Günde 2 kez 10 mg kullanan hastalarda tofasitinib dozu günde 2 kez 5 mg'a düşürülmelidir...". Dipnot partneri adlandırmıyor, Şekil 1 metinde yok. Partneri taşıyan s.19 cümlesi "(bkz. bölüm 4.2)" kalır, dipnot notta duruyor. DOSE_LIMIT kaynağı §4.5 içinde (K168-2), K155-1. |
| 2 | review Minor | "orta derecede CYP3A4 ve potent CYP2C19 ..." grup satırı | yazılmadı → **DÜZELT** | +interactions[22] "orta derecede CYP3A4 ve potent CYP2C19 (örn. flukonazol) inhibisyonuna sebep olan bir veya birkaç ilaç" DOSE_LIMIT, FS [16] ile aynı §4.5 s.19 cümlesi | Ortak karar 5. Belge mekanizma grubunu adlandırıp "örn." ile örnek veriyor. Örnek (flukonazol [18]) yazılıydı, sınıf yazılmamıştı (K140-3, K168-2; A ortak (E)). Ad metindeki ifade, yalnız hal eki düştü ("ilacın" → "ilaç"). Eylem [16]-[18] ile aynı. Not eklendi. |
| 3 | review Minor | interactions[0] "(TNF) antagonistleri", [1] "interlökin (IL)-1R antagonistleri" | → **ONAY** | — | Ad belgedeki yazımla kalır, tipografik sızıntı düzeltilmez (K142-16, K147-3). Doğru yazım ("TNF antagonistleri") belgede ayrı bir partner adı olarak geçmiyor, bu yüzden K158 uygulanmaz. Eşleme K138 takma ad tablosunun işi (koordinatöre not 3). |

## sodyum-valproat_26592047243729c2

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[9] Lamotrijin alıntısı | WARN → **ONAY** | — | Alıntı "Önerilmeyen kombinasyonlar:" başlığını içeriyor ve eylem başlıktan geliyor (K155-2). Alan tek başına destekleniyor. §4.4 s.13 eş cümlesi notta. |
| 2 | review Minor | interactions[2]-[3] divalproat, valpromid CI | → **ONAY** | — | §4.4 s.11 "birlikte kullanılmamalıdır" koşulsuz (K131). Ad belgenin ifadesi (K142-16). Etken kimliği eşlemesi K138'in işi (koordinatöre not 3). |

İkinci tarama: St. John's Wort yazılmamış (K35, bitkisel); §4.2 salisilat "aynı anda kullanılmamalıdır" satır kaynağı değil (K168-2); bulgu yok.

## vortioksetin_f84fab60879b40bf

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-2, review Minor, koordinatör özel | interactions[30]-[40] CYP2D6 zayıf metabolize edicide güçlü CYP3A4 / CYP2C9 inhibitörleri | WARN → **DÜZELT** (UÇ kuralla kapandı) | DOSE_LIMIT (11 satır); FS §4.5 s.6 "Güçlü CYP3A4 inhibitörleri (...) spesifik olarak araştırılmamıştır. Ancak, bu hastalarda ... çok daha yüksek olması beklenir. Bireysel hasta yanıtına bağlı olarak, CYP2D6 zayıf metabolize ediciler ile birlikte güçlü bir CYP3A4 veya CYP2C9 inhibitörü kullanılırsa daha düşük bir vortioksetin dozu düşünülebilir." | Ortak karar 1. "Düşünülebilir" koşullu doz fiili DOSE_LIMIT'tir (K155-1 lafzı). Okuyucunun dayandığı K156-4 yalnız yasaklar içindir. K169-3 "hasta koşullu dikkat cümlesi WARN" ise doz fiili taşımayan cümle içindir. Aynı belgede aynı "bireysel yanıt" kalıbındaki [25] ve [41] DOSE_LIMIT. "Araştırılmamıştır" cümlesi eylem fiili taşıdığı için D19 uygulanmaz. Flukonazol için genel popülasyonda "Doz ayarlaması gerekmez" yazıyor (bu hüküm satır üretmez, K142-14). PM cümlesi aynı çiftin ağır hükmüdür (K141-12). Brekspiprazol [11] ile aynı ilke. Alıntı eylem cümlesine kadar uzatıldı (review'un istediği gibi). Not eklendi. |
| 2 | review Minor | [0]-[1] MAO sınıfı CI ile [8] moklobemid, [9] linezolid WARN | → **ONAY** | — | Ortak karar 6. Üye satırlarının kendi §4.5 hükmü kaçış veriyor: "kontrendikedir. Eğer kombinasyon kullanımının gerekliliği ispatlanmışsa, eklenen ilaç en düşük dozda verilmeli". Bu K157-1 kaçışıdır, K167-2 sitalopram emsali WARN. Sınıf satırları §4.3 koşulsuz CI. |
| 3 | review Minor | [25] "güçlü bir CYP2D6 inhibitörü", [41] "geniş bir sitokrom P450 indükleyicisi" | → **ONAY** | — | Ad, taşınan eylemin cümlesindeki yazımdır (K157-2, K142-16). |

## brekspiprazol_2249b305283e7090

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, koordinatör özel | interactions[11] "hem CYP3A4 hem de CYP2D6 inhibitörleri" | DOSE_LIMIT → **ONAY** | — | Ortak karar 1 (vortioksetin [30]-[40] ile tek ilke). §4.5 s.7 "... bu hastalarda brekspiprazol dozunun dörtte birine ayarlanması önerilir" doz fiilidir (K155-1). Cümlenin hızlı metabolizör kısmı ilaç koşuluyla bu satırı kurar. Zayıf metabolizör kısmı genotip alt grubudur, partner adına girmez ve zaten DOSE_LIMIT olan [0] "güçlü CYP3A4 inhibitörleri"ne düşer. Bileşik ad belgedeki adlandırılmış gruptur (K168-2). Not eklendi. |

## doksazosin_25c88c649098d2f2

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ-3, review Minor, koordinatör özel | interactions[0]-[3] PDE-5 inhibitörleri, sildenafil, tadalafil, vardenafil | WARN → **DÜZELT** (UÇ kuralla kapandı) | DOSE_LIMIT (4 satır); FS §4.4 s.3 "Fosfodiesteraz-5-inhibitörleri (PDE-5) (...) dikkatli olunmalıdır, ... sebebiyet verebilirler. Hastada ortostatik hipotansiyon riskini asgariye indirmek için; ... emin olmak gerekir . Ayrıca, PDE-5 inhibitörü ile tedaviye mümkün olan en düşük dozla başlanması ve doksazosin alımını takiben 6 saatlik bir zaman aralığı bırakılması tavsiye edilir." | Ortak karar 2. Ana yönerge doz kısıtıdır (K155-1, K156-3). Onaylı verapamil–statin "en düşük dozda başlanmalı" emsalinde de fiil "başlanma"dır, yani "reçete edilmelidir" ile "başlanması" arasındaki fark eylemi değiştirmiyor. Paliperidon–levodopa ile aynı yön (k166c B ortak karar 8). "Dikkatli olunmalıdır" (WARN) aynı çiftin hafif hükmüdür (K141-12). P18 kural 12'nin etkileşimdeki türevi bu iki emsalle kapanmış durumda. Bant tarafı açık, kılavuz §4 mg/gün ister. Not eklendi. |
| 2 | review Minor | interactions[15] alfa-blokörler, [16] antihipertansifler WARN | → **ONAY** | — | §4.5 s.4 "kan basıncı düşürücü etkisini güçlendirir": eylemsiz PD, WARN (K140-6). §4.1'de izinli eş ilaç olması satırı kaldırmaz (K169-3). |
| 3 | review Minor | interactions[4] "güçlü bir CYP3A4 inhibitörü" | → **ONAY** | — | Ad eylem cümlesindeki yazımdır (K157-2). |

## UÇ listesi (yazara)

Yok. Okuyucuların bu dilime düşen 6 UÇ'unun hepsi kuralla ve emsalle kapandı: okuyucu-3 UÇ-1 (desmopressin, ONAY WARN) ve UÇ-2 (propiverin, DÜZELT DOSE_LIMIT); okuyucu-4 UÇ-1 (sitarabin, ONAY), UÇ-2 (vortioksetin, DÜZELT DOSE_LIMIT), UÇ-3 (doksazosin, DÜZELT DOSE_LIMIT) ve UÇ-4 (semaglutid, ONAY LIMITED_DATA). okuyucu-2'nin UÇ'ları A dilimindedir (`A.md`).

Yazara bildirilecek kural dışı sorun (UÇ değil, kimlik): teofilin ürünlerinin ilaclardb ham etken alanında "Sefaklor Monohidrat" yazıyor (teofilin no 3).

Koordinatöre not:
1. **Okuyucunun güvenli seçiminden ayrılan DÜZELT'ler.** Yazar farklı okursa en olası aday UÇ'lar bunlardır. Üçü de "doz fiili WARN'dan ağırdır" yönünde.
   - vortioksetin [30]-[40] (11 satır): a) WARN (okuyucu ve review), b) DOSE_LIMIT (uygulandı; K155-1). Brekspiprazol [11] aynı ilkeyle DOSE_LIMIT kaldı. Yazar "alt grup koşullu doz fiili WARN" derse, ortak karar 1'in de değişmesi gerekir. O durumda değişecekler: vortioksetin [30]-[40] ve brekspiprazol [11] WARN olur, propiverin [13]-[15] ise koşul ilaç olduğu için ayrıca tartışılır.
   - propiverin [13]-[15]: a) WARN (okuyucu), b) DOSE_LIMIT (uygulandı; review aynı yönde).
   - doksazosin [0]-[3]: a) WARN (okuyucu), b) DOSE_LIMIT (uygulandı; review aynı yönde; paliperidon emsali).
2. **Okuyucunun güvenli seçimini koruyan ama review'un karşı görüş bildirdiği madde.** desmopressin Na: review zayıf CI eğilimindeydi, WARN kaldı (ortak karar 3; A ortak (D) ile aynı).
3. **K138 takma ad tablosu için.** Şu adlar 9.10 eşleşmeyen partner ölçümünde görünecek:
   - tofasitinib: "(TNF) antagonistleri", "interlökin (IL)-1R antagonistleri", "orta derecede CYP3A4 ve potent CYP2C19 (örn. flukonazol) inhibisyonuna sebep olan bir veya birkaç ilaç"
   - propiverin: "antikolinerjikler (sistemik uygulandığında)"
   - vortioksetin: "güçlü bir CYP2D6 inhibitörü", "geniş bir sitokrom P450 indükleyicisi"
   - doksazosin: "güçlü bir CYP3A4 inhibitörü"
   - brekspiprazol: "hem CYP3A4 hem de CYP2D6 inhibitörleri"
   - bikalutamid: "QT aralığını uzattığı bilinen"
   - valproat: divalproat, valpromid (etken öncülleri)
4. **Ortak karar 6 ile k166c B ortak karar 4 arasındaki fark.** k166c B'de aynı çift için iki hüküm olduğunda ağır eylem kalmıştı (morfin, palbosiklib). Bu partide vortioksetin moklobemid ve linezolid satırlarında üyenin kendi kaçışlı hükmü WARN olarak kaldı, çünkü bu kalıbın kullanıcı kararlı emsali K167-2'dir. Pratik etkisi küçük: araç sınıf satırı üzerinden yine CI üretir. Tek ilkeye bağlanması koordinatörün kararıdır.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| baklofen | 1 | 1 | 0 | 0 |
| bikalutamid | 1 | 0 | 0 | 0 |
| bisoprolol | 0 | 0 | 0 | 0 |
| bupivakain | 0 | 0 | 0 | 0 |
| desmopressin | 2 | 1 | 0 | 0 |
| erdostein | 0 | 1 | 0 | 0 |
| hidrokortizon | 1 | 0 | 0 | 0 |
| propiverin | 0 | 2 | 0 | 0 |
| ropinirol | 0 | 0 | 0 | 0 |
| semaglutid | 1 | 0 | 0 | 0 |
| sitarabin | 1 | 1 | 0 | 0 |
| teofilin | 1 | 2 | 0 | 0 |
| tofasitinib | 2 | 1 | 0 | 0 |
| valproat | 2 | 0 | 0 | 0 |
| vortioksetin | 2 | 1 | 0 | 0 |
| brekspiprazol | 1 | 0 | 0 | 0 |
| doksazosin | 2 | 1 | 0 | 0 |
| **toplam (28 madde, 17 belge)** | **17** | **11** | **0** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166d/`):
- Değer değişti (`.json` ve `.notes.json`):
  - baklofen: source
  - desmopressin: hypersensitivity alıntısı
  - erdostein: bant alıntısı
  - propiverin: 3 eylem, 1 ad
  - sitarabin: 2 satır eklendi
  - teofilin: 4 alıntı
  - tofasitinib: 1 satır eklendi
  - vortioksetin: 11 eylem ve alıntı
  - doksazosin: 4 eylem ve alıntı
- Yalnız not dosyası ("kuralla kapandı" ya da ilke gerekçesi): semaglutid, brekspiprazol.
- Dokunulmadı: bikalutamid, bisoprolol, bupivakain, hidrokortizon, ropinirol, valproat.
- Dosyaların biçimi korundu: girinti ve tek satırlık öğe yazımı aynı, fark yalnız değişen satırlarda.

Doğrulama: değişen 11 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166d/_packets.json` çıkış 0 verdi. Her belgede şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0 ve metinde bulunmayan alıntı 0.
