# K166c ön-dolum onay kararları: B grubu (paket 17..33, 17 belge)

Karar ajanı: opus-karar-B (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164, K167, K168; emsal biçim `reports/kub-onay-k166b/B.md`.
Girdiler: `review-B.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-2.md` (UÇ 3-5 kolistimetat), `okuyucu-3.md` (paket 18..25, UÇ 1-9), `okuyucu-4.md` (paket 26..33, UÇ 1-11).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı) · **DÜŞÜR** (mükerrer etken, taslak silindi).
Her madde için KÜB metni (`text_path`) okundu. Rapor yazılırken `A.md` ve `C.md` tamamlandı; ortak kararlar onlarla hizalandı (aşağıda her maddede atıf var).

## Ortak kararlar

1. **Adsız ve "bazı X" grup satırları kalır** (K168-2, K142-16; C ortak karar 2 ile aynı). Belgenin "sınıf + ör./gibi" yapısıyla adlandırdığı grup, nitelemesiyle birlikte yazılır: haloperidol ve paliperidon "bazı antibiyotikler", "bazı antimalaryaller"; ketokonazol "Bazı immünosüpresif ilaçlar", "bazı antineoplastik ilaçlar"; tolvaptan "dispepsi için sodyum içeren belirli tedaviler"; kolistimetat "diğer kolistimetat sodyum formülasyonları" (K166b B lamotrijin "başka preparat" emsali). Review'un "bazı X bütün sınıfa yayılır" kaygısı eşleme sorunudur. Ad "bazı" nitelemesini taşıdığı için sınıf → etken tablosu bunu bütün sınıfa açmaz (K35, K161-4). Yazılmayanlar: tablo satır başı kategori etiketleri (C ortak 2; metilprednisolon Tablo 1, morfin "Antiaritmikler:"). Tek başına ad olmayan anaforik ifade de yazılmaz (paliperidon "bu potansiyeline sahip başka tıbbi ürünler").
2. **`normal_max_mg_per_day`** (K156-8, K168-2; C ortak 1 ve A (F) ile aynı). Değer, belgede açık yazılan en yüksek erişkin günlük değerdir. Çarpım gerektiren maksimum null kalır: miglitol "günde üç defa 100 mg" (kılavuz §2, K140-2; K166b B ofloksasin emsali). Artış tavanı açık üst sınırdır: mikafungin 300 (K157-3).
3. **Sınıf üyesi sınıfın eylemini alır** (K168-2, K140-3 "aynı eylem"; A ortak C ölçütü). Bu kural, ad sınıfın örneği olarak ("ör./gibi") ya da sınıfı tanımlayan nitelikle verildiğinde uygulanır. Üyenin kendi cümlesinin eylemsiz ya da "çalışılmamış" olması üyeliği kaldırmaz. Yalnız bir PK çalışmasında geçen ad üye sayılmaz. Uygulamalar: linagliptin karbamazepin, fenobarbital ve fenitoin; haloperidol QT örnek listesi; morfin selegilin, moklobemid ve linezolid; tolvaptan hipertonik salin ve rosuvastatin.
4. **Aynı çift için iki hüküm: ağır eylem kalır** (K141-12, K37; A dapoksetin PDE5 emsali). Öteki hüküm `conflicts`'a ve nota düşer. Bu kural, hükümlerden biri başka bölümde kaçış verse de geçerlidir: palbosiklib güçlü CYP3A inhibitörleri CI (§4.4 "zorunda ise 75 mg"), morfin MAO inhibitörleri CI (§4.5 "dikkatle ... gerekirse dozun azaltılması"). **Koordinatöre:** K166b B paroksetin–linezolid satırında karar ajanı kaçışı esas almıştı ("kaçış veren hüküm esas alınır", WARN). Bu parti ve A partisi K141-12'yi harfiyen uyguladı. Yazar o emsali genel ilke olarak isterse yalnız bu iki belge (palbosiklib 14 satır, morfin 4 satır) DOSE_LIMIT'e döner.
5. **Başlık cümlesi (K155-2, K164).** Maddenin kendi eylem fiili varsa eylem o fiilden gelir: ketokonazol rapamisin "önerilmez" WARN, ranitidin kumarin "gözlemlenmesi tavsiye edilmektedir" WARN. Fiilsiz maddeler başlığın eylemini alır. Eylemsiz mekanizma alt başlıkları başlığın kapsamını bitirmez: ranitidin PK listesi DOSE_LIMIT olur.
6. **Kuramsal, eylemsiz ya da artış bildirmeyen satır yazılmaz** (K168-2, D19, K156-5). Bu yüzden silinenler: tolvaptan anti-hipertansifler ("risk göz ardı edilemez"), dekspantenol antibiyotik/narkotik/barbitürat ("yalnız başına veya ... birlikte"), miglitol digoksin (hedef hasta grubunda "değişmemiştir").
7. **Geçimsizlik listesi** (K164 harfiyen). Yalnız in vitro karışım uyumsuzluğu ile açık eylem fiili birlikte varsa satır WARN olur. Fiilsiz liste önceki cümlenin eylemini alır (K156-7). Uygulama: metilprednisolon §4.5 "Geçimsizlikler". Yalnız §6.2'de geçen karıştırma talimatı satır üretmez (K168-2 bölüm kapsamı; mikafungin). Fiilsiz "geçimsizlik saptanmamıştır" cümlesi de satır üretmez (ranitidin).
8. **Ana fiil** (K156-3). "Uyarılmalıdır" WARN'dır, uyarının içeriği eylemi belirlemez: ketokonazol alkol (K166b B nimesulid emsali). "Etkili en düşük dozu reçete edilmelidir" DOSE_LIMIT'tir: paliperidon levodopa (onaylı verapamil–statin emsali). Bantta DOSE_LIMIT mg/gün ister; mg yoksa bant WARN olur (kılavuz §4 bands; fenofibrat bands[1]).
9. **Hasta koşulu.** K156-2 yalnız §4.4'teki "X kullanan hastalar" maddesi içindir. Uygulama: ranitidin NSAİİ satırı silindi. §4.5'te hasta koşuluyla nitelenmiş açık fiilli çift cümlesi ise WARN olur (K156-4; A UÇ notu ve K166b B ortak karar 3 ile aynı). Uygulama: kolistimetat miyastenia satırı. Endikasyondaki eş ilaç olmak tek başına okuma istisnası değildir (A ortak B).
10. **Belge bir ilacı hem önerip hem sınırlıyorsa satır yazılmaz** (K167-5, K167-3; A ortak D). Uygulama: dimetil fumarat asetilsalisilik asit (§4.4 flushing için yararlı, §4.5 "potansiyel riskler ... düşünülmelidir").
11. **Böbrek ve lab.** Derecesiz ya da yalnız diyalize bağlı böbrek ifadesi bant olmaz. Uygulamalar: iloprost "diyaliz gerektiren"; tolvaptan "5. evre", çünkü sayısı yok ve kılavuz §5 tablosunda yok. Ek koşula bağlı kalıcı kesme eşiği WARN lab'dir, koşulsuz eşik CI kalır. Uygulama: tolvaptan ALT/AST [3,8) WARN + [8,null) CI (K156-4, K157-1, K141-11; K166b B eltrombopag emsali). Belge düzeyi `source` bant bölümüdür (kılavuz §4): morfin ve haloperidol düzeltildi.

## kolistimetat_680143a8623d8472

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[7] "diğer kolistimetat sodyum formülasyonları" | WARN → **ONAY** | — | Ortak karar 1. §4.5 s.6 "... eş zamanlı kullanımında dikkatli olunmalıdır": açık fiil. |
| 2 | okuyucu-2 UÇ-3 | bands | [null,70) WARN → **ONAY** (UÇ kuralla kapandı) | — | §4.2 s.3 tablosu nokta değerler veriyor (CrCl 60/50/40/30/20/≤10; 11-19 tanımsız) ve dozlar formülle hesaplanmış. Bant sınırı kurmak uydurma olur (kılavuz §2). Açık okunan hüküm "≥ 70 mL/dk" normal + "günlük dozun azaltılması gerekir"; mg/gün tek değer değil → WARN (§6 genel ilke). Not eklendi. |
| 3 | okuyucu-2 UÇ-4 | normal_max_mg_per_day 475 | → **ONAY** (UÇ kuralla kapandı) | — | s.2 "Önerilen maksimum günlük doz 14.250.000 IU (475 mg)’dır" (K156-8). Ürün gücü ("4.500.000 IU (150 mg)") ve bütün dozlar aynı birimde (kolistin baz aktivitesi), yani reçete dozu da bu birimle gelir. Birim notu taslakta var. |
| 4 | okuyucu-2 UÇ-5 | interactions[11]-[16] makrolid/florokinolon | WARN → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 9. §4.5 s.6 "miyastenia gravisli hastalarda dikkatli yapılmalıdır". |

## linagliptin_titck_b86fdc5a8c609e52

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | karbamazepin, fenobarbital, fenitoin | yazılmadı → **DÜZELT** | +interactions[4] Karbamazepin, [5] fenobarbital, [6] fenitoin WARN; FS §4.5 s.4 "Karbamazepin, fenobarbital ve fenitoin gibi diğer güçlü P-glikoprotein ve CYP3A4 indükleyicileri ile birlikte kullanım çalışılmamıştır." | Ortak karar 3. Belge üç adı "gibi diğer güçlü P-glikoprotein ... indükleyicileri" diye [2] "güçlü P-glikoprotein indükleyicileri" sınıfının örneği olarak veriyor. Sınıfın WARN'ı rifampisinle ölçülen PK azalmasından ve "tam etkililiği sağlanamayabilir" cümlesinden geliyor (K140-6). "Çalışılmamıştır" bu etkiyi kaldırmıyor. D19 dışlaması, etkileşimin tek dayanağı çalışılmamış cümle olduğunda uygulanır. K168-1 (paroksetin indükleyici üyeleri WARN) ile aynı yön. Not güncellendi. |

## metilprednisolon_4bf5fd971a1b8403

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ 1, review | interactions[25] KLARİTROMİSİN, [26] ERİTROMİSİN (ve [24] siklosporin) | WARN → **UÇ** | — (WARN kaldı) | Aşağıda, UÇ listesi 1. |
| 2 | okuyucu-3 UÇ 2, review Minor | §4.5 "Geçimsizlikler" listesi | yazılmadı → **DÜZELT** | +interactions[47]-[54] WARN: allopurinol sodyum, dosakpram hidroklorür, tigesiklin, kalsiyum glukonat, roküronyum bromür, sisatraküryum besilat, glikopirolat, propofol; FS §4.5 s.16 (eylem cümlesi + liste, iki cümle) | Ortak karar 7. s.16 "metilprednizolon sodyum süksinatın IV uygulama yolu ile uygulanan diğer bileşenlerden ayrı olarak uygulanması önerilmektedir. Çözeltideki ... fiziksel olarak geçimsiz ilaçlar; ...". Bu, K164 ampisilin–aminoglikozit emsalinin türüdür: in vitro karışım uyumsuzluğu ve açık fiil. Fiilsiz liste önceki cümlenin eylemini alır (K156-7). "diltiazem hidroklorür" [22] DİLTİAZEM (DOSE_LIMIT) ile, "veküronyum bromür" [34] veküronyum ile aynı etkendir. İlk geçen ad ve ağır eylem kaldı, tuz adları nota (K156-6). "propofolü" hal ekiyle geçiyor, ad "propofol" (K166b B "oral hipoglisemik ilaç" emsali). Not güncellendi. |

İkinci tarama: canlı aşı WARN (§4.3 "İmmunosüpresif kortikosteroid dozu alan hastalarda" doz koşullu, K156-4); Tablo 1 kategori etiketleri yazılmamış (ortak karar 1); bulgu yok.

## miglitol_21d5112ea6268389

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[4]-[6] alıntı (s.5 parçası) | → **ONAY** | — | Cümle s.5'ten s.6'ya taşıyor. Kılavuz §3 alıntıyı tek sayfayla sınırlar. Adı taşıyan parça seçilmiş ve notta açıklanmış (K166b B levosetirizin emsali). |
| 2 | okuyucu-3 UÇ 3 | normal_max_mg_per_day | null → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 2. "günde üç defa 100 mg (önerilen maksimum günlük doz)" toplamı çarpım ister. Not güncellendi. |
| 3 | okuyucu-3 UÇ 4 | interactions[1] digoksin | WARN → **DÜZELT** | satır silindi; [2]-[8] → [1]-[7]; not `interactions` | Ortak karar 6. §4.5 s.5'te önce sağlıklı gönüllüde %19 ve %28 düşüş bildiriliyor. Aynı pasaj hedef hasta grubunda "digoksin tedavisi gören diyabet hastalarında ... digoksinin plazma konsantrasyonu değişmemiştir" diyor. Bu, K156-5'in "aktif fraksiyon etkilenmez" genişlemesinin türüdür: klinik ölçü etkilenmiyor (K142-14). |

## mi-kafungi-n-sodyum_2e533c62947d0b0d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | koordinatör özel | normal_max_mg_per_day 300 | → **ONAY** | — | Ortak karar 2. §4.2 s.2 "Ağır vakalarda ... doz 300 mg/gün’e çıkartılabilir" erişkin üst sınırıdır (K157-3 seftriakson emsali); endikasyona göre 50/100/150/200 nota. §6.2'deki "karıştırılmamalıdır" satır üretmez (ortak karar 7). |

İkinci tarama: sirolimus, nifedipin ve itrakonazol DOSE_LIMIT ("gerekirse ... dozu azaltılmalıdır", K155-1); "dozun ayarlanmasına gerek yoktur" satırları yazılmamış (K142-14); bulgu yok.

## morfin_97038a5dfacd613c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | source | "KÜB §4.5, s.5" → **DÜZELT** | "KÜB §4.2, s.2" | Ortak karar 11. Tek bant §4.2 s.2'de. |
| 2 | review Minor, koordinatör özel | interactions[0]-[3] MAO inhibitörleri, Selegilin, moklobemid, linezolid | CI (eylem) → **DÜZELT** (yalnız `conflicts` ve alıntı; eylem CI kaldı) | `conflicts` +1 cümle; [1]-[3] FS alıntısı §4.5 s.5 doz cümlesini de kapsayacak biçimde uzatıldı | Ortak karar 3 ve 4. §4.3 s.3 "MAO inhibitörleri kullanıyor olmak veya son 14 gün içinde kullanmış olmak" hükmü, zaman penceresi yasağı uzattığı için koşulsuzdur (K157-1). §4.5 s.5 "MAO inhibitörü almakta olan hastalarda morfin dikkatle kullanılmalı ve gerekirse dozun azaltılması düşünülmelidir" (DOSE_LIMIT) aynı çiftin ikinci hükmüdür; ağır eylem kalır (K141-12). Belge içi çelişki kılavuz §4 gereği `conflicts`'a yazıldı. Çelişen alıntı artık [1]-[3]'ün `field_sources`'unda. Üyeler sınıfın CI'sını alır. |

İkinci tarama: ritonavir ("veri mevcut olmamasına rağmen ... indükleyebilir") yazılmamış (K168-2); alkol WARN (K156-1); bulgu yok.

## paliperidon-palmitat_583db1940f0ebb0c

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-3 UÇ 5, review Minor | interactions[20] levodopa, [21] dopamin agonistleri | WARN → **DÜZELT** | DOSE_LIMIT | Ortak karar 8. §4.5 s.10 "Eğer bu kombinasyon ... gerekli görülürse, her tedavinin etkili en düşük dozu reçete edilmelidir". Ana yönerge doz kısıtıdır; koşul eylemi değiştirmez (K155-1, K156-3). Onaylı verapamil–statin "mümkün olan en düşük dozda başlanmalı" DOSE_LIMIT. P18 kural 12 bant içindir. Haloperidolün levodopa satırında doz fiili yok, orada WARN doğru. |
| 2 | review Minor | ortostatik hipotansiyon grup satırı | yazılmadı → **ONAY** | — | Ortak karar 1. "bu potansiyeline sahip başka tıbbi ürünler" anaforik; tam ad belgede yok (K142-16). Üyeler (diğer antipsikotikler, trisiklikler) yazılı. Not eklendi. |
| 3 | ortak (haloperidol ile tutarlılık) | interactions[9], [10], [13] "bazı ..." | WARN → **ONAY** | — | Ortak karar 1. QT sınıfı ve üyeleri bu belgede tutarlı biçimde WARN ("dikkatli olunmalıdır"). |

## ranitidin_83c7b8b9fbbd92fd

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[0] steroid olmayan antienflamatuar ilaçlar | WARN → **DÜZELT** | satır silindi; [1]-[12] → [0]-[11]; not `interactions` | Ortak karar 9. §4.4 s.6 "Özellikle yaşlı ve peptik ülser hikayesi olan, steroid olmayan antienflamatuar ilaçlarla birlikte ranitidin kullanan hastaların, düzenli kontrolü önerilmektedir." Hasta koşulu "hastalar"ı doğrudan niteliyor ve izlem bu gruba yönelik. Bu, K156-2'nin "X kullanan hastalar" maddesidir. §4.5'te NSAİİ geçmiyor. |
| 2 | okuyucu-3 UÇ 6, review Minor | interactions[2]-[10] (eski [3]-[11]) prokainamid ... gefitnib | WARN → **DÜZELT** | DOSE_LIMIT | Ortak karar 5. §4.5 s.6'daki giriş, başlık cümlesidir: "Değiştirilmiş farmakokinetikleri, etkilenen ilaçların doz ayarlamalarını ya da tedavinin kesilmesini gerektirebilir." ve "Etkileşimler aşağıdakileri içeren çeşitli mekanizmalar ile gerçekleşir:". Fiilsiz maddeler başlığın eylemini alır (K155-2). Eylemsiz mekanizma alt başlıkları kapsamı bitirmez (K164). "Doz ayarlamalarını ... gerektirebilir" ana yüklemdir ve DOSE_LIMIT'tir (K155-1, K156-3; K162 terbinafin emsali). Kumarin ve varfarin kendi fiilleriyle WARN kaldı. Sukralfat ters yönde (ranitidinin emilimi), başlığın içeriğine girmez, WARN kaldı. Not güncellendi. |

## tolvaptan_337ba7d0929ec8d4

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[38] anti-hipertansifler | WARN → **DÜZELT** | satır silindi ([39], [40] → [38], [39]); not `interactions` | Ortak karar 6. §4.5 s.11 "ayakta tansiyon ölçümü rutin olarak yapılmadı; ... risk göz ardı edilemez": kuramsal, eylem fiilsiz, PK/PD bulgusu yok (K168-2, D19). |
| 2 | review Minor | interactions[28] "dispepsi için sodyum içeren belirli tedaviler" | WARN → **ONAY** | — | Ortak karar 1 ve 3. Belgenin adlandırdığı, "tavsiye edilmez" eylemli sodyum arttıran ürünler sınıfının üyesi. |
| 3 | okuyucu-3 UÇ 7 | bands (5. evre KBY durdurma) | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 11. "5. evre" sayı değil ve kılavuz §5 derece tablosunda yok. Derece de yoksa bant yazılmaz (kılavuz §4 bands). 15 eşiği uydurma olur (§2). Not güncellendi. |
| 4 | okuyucu-3 UÇ 8 | lab (koşullu kalıcı kesme ölçütleri) | yalnız [8,null) CI → **DÜZELT** | +lab[2] ALT [3,8) WARN, +lab[3] AST [3,8) WARN (uln); FS §4.4 s.6 "• ALT veya AST > ULN’nin 3 katı ve (BT>ULN’nin 2 katı ya da Uluslararası Normalize Edilmiş Oran [NR]>1,5)," | Ortak karar 11. "Tedavinin tamamen kesilmesiyle ilgili ... kılavuzlar" listesinde 8× koşulsuzdur ve CI kalır (D5). 5× (2 haftadan uzun), 3×+BT/INR ve 3×+kalıcı semptom ölçütleri ek koşula bağlı kesme eşikleridir: WARN (K156-4, K157-1; K166b B eltrombopag "≥3 ... ve aşağıdaki özellikler ... kesilmelidir" → WARN emsali). En düşük koşullu eşik 3; 8× CI ile örtüşmesin diye üst uç 8 (K141-11, K141-9). INR Özarda kodu değil, yazılmadı. Not güncellendi. |
| 5 | okuyucu-3 UÇ 9 | interactions[34] rosuvastatin | WARN → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 3 ve 4. s.10'da BCRP yolunda ölçülmüş artış (Cmaks %54, EAA %69) ve BCRP sınıfının "dikkatlice takip edilmeli" eylemi var. Sonraki paragraf başka yol (OATP1B1) ve başka çalışma. Aynı çift için iki bulgu varsa ağır eylem kalır (K141-12). Not güncellendi. |

İkinci tarama: hipertonik salin ve oral sodyum formülasyonları sınıf üyesi olarak WARN (ortak karar 3); normal_max 120 ("günlük toplam dozlar 60, 90 veya 120 mg", K140-2); bulgu yok.

## dekspantenol_2becdbed3baad9ce

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ 1, review Minor | interactions[3]-[5] antibiyotikler, narkotikler, barbitüratlar | WARN → **DÜZELT** | üç satır silindi; not `interactions` | Ortak karar 6. §4.5 s.3 "nedeni bilinmemekle beraber nadir de olsa yalnız başına veya ... birlikte alındığı zaman alerjik reaksiyonlar gösterebilir". Cümle olayı tek başına kullanımda da veriyor, birlikte kullanımda artış bildirmiyor. K156-5 artış ister; PK ve eylem fiili de yok. |
| 2 | okuyucu-4 UÇ 2 | streptomisin, salisilatlar | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | "yan etkilerini azaltmaktadır": yararlı yön, eylem fiili yok (K140-6 ve K156-5 risk/PK değişikliği ister). |
| 3 | okuyucu-4 UÇ 3 | "enfeksiyon tedavisi" | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | §4.4 s.3 "Hasta eğer enfeksiyon tedavisi alıyorsa dikkatli kullanılmalıdır": partner etken ya da sınıf adı değil, tedavi türü ve hasta durumu (kılavuz §4 partner, K140-4, K142-16). |

## dimetil_60268cb099fe4460

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ 4, review | interactions[4] asetilsalisilik asit | WARN → **DÜZELT** | satır silindi ([5]-[10] → [4]-[9]); not `interactions` | Ortak karar 10. §4.5 s.10'a göre PK değişmiyor ("farmakokinetik profilini değiştirmemiştir"). "potansiyel riskler ... düşünülmelidir" ASA'nın kendi risklerine yönelik. §4.4 s.6-7 kısa süreli ASA'yı flushing için "yararlı" sayıyor. Belge ikisini hem öneriyor hem sınırlıyor, ASA da advers olay yönetimi seçeneği (K167-5 tenofovir, K167-3 irinotekan–loperamid emsali). |

## feniramin_6d0f7966a6e2b96a

Review ve okuyucu bulgusu yok. §4.2-4.6 tarandı. Gebelik CI ve `conflicts` kaydı (K156-11) ile SSS satırlarının CI'si ("birlikte kullanılmamalıdır", koşulsuz) doğru; bulgu yok.

## fenofibrat_1da3c76bab9a7d73

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | bands[1] [30,60) | WARN → **ONAY** (review reddedildi) | — | Ortak karar 8. Bantta DOSE_LIMIT `max_mg_per_day` ister: "sayı belgede günlük mg olarak yoksa o bandı DOSE_LIMIT yapma, WARN yap" (kılavuz §4 bands). K155-1 etkileşim içindir. |
| 2 | okuyucu-4 UÇ 5 | bands (§4.2 derecesiz yasak) | dereceli bantlar → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 11. §4.2 s.1 "böbrek yetmezliği olan hastalarda kullanılmamalıdır" derecesiz, bant olmaz (kılavuz §5 kapsam dışı). §4.3 ve §4.4 dereceli/sayısal hükümler yazılır. Not güncellendi. |
| 3 | okuyucu-4 UÇ 6 | hypersensitivity "fibratlar", "ketoprofen" | yazılmadı → **ONAY** (UÇ kuralla kapandı) | — | §4.3 s.2 "fototoksik reaksiyon veya bilinen fotosensitivite" aşırı duyarlılık maddesi değil; ilaçla geçmiş reaksiyon öyküsü, hasta durumu (kılavuz §4 hypersensitivity, K141-10). |

## haloperidol_cbb822e52aab5f6e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ 7, review Important | interactions[1]-[35] QT örnek listesi | WARN → **DÜZELT** | CONTRAINDICATED | Ortak karar 3. §4.5 s.9 "Diğer QT aralığını arttıran ilaçlar ... kullanımı önerilmez (bkz. Bölüm 4.3. Kontrendikasyonlar)." Ardından gelen liste "... örnek olarak verilebilir. Bu liste genişletilebilir." Liste bu sınıfın örnek tanımıdır. Sınıf, §4.3 s.6 "QT aralığını uzatan tıbbi ürünler ile eş zamanlı tedavi" ile eş addır ve interactions[0]'da CI'dır (K156-6, K157-2). Örnekler sınıfın eylemini alır (K140-3 "aynı eylem", K168-2). K156-7 listeyi önceki cümleye bağlar; o cümlenin partneri de bu sınıftır. Taslak kinidin–haloperidol çiftine aynı belgede hem CI (sınıf) hem WARN veriyordu. §4.5'teki "önerilmez" bir kaçış değil, §4.3'e atıftır; bu yüzden ortak karar 4'ün çelişki kaydı gerekmedi. Not güncellendi. |
| 2 | review Minor | interactions[10], [13], [25], [27], [29], [31] "bazı ..." | → **ONAY** | — (eylemleri no 1 ile CI) | Ortak karar 1. "bazı antidepresanlar" adı K158 düzeltmesidir (§4.4'te doğru yazım geçiyor). |
| 3 | review Minor | interactions[85] Tiroksin | WARN → **ONAY** | — | §4.4 s.8 "Tiroksin NORODOL® toksisitesine neden olabilir." Cümle kendi başına kurulmuş ve ilaç adıyla advers etki bildiriyor (K156-5). Sonraki hipertiroidizm cümlesi ayrı bir hasta durumu. "Endokrin sistem hastalığı" başlığı tek başına K156-2 bağı kurmaz (K166b B ortak karar 3). |
| 4 | review Minor | source | "KÜB §4.5, s.10" → **DÜZELT** | "KÜB §4.2, s.4" | Ortak karar 11. |

## iloprost_d4f50a192bb6f4d7

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-4 UÇ 8, review Minor | bands (diyaliz) | [] → **ONAY** (UÇ kuralla kapandı; review reddedildi) | — | Ortak karar 11. §4.2 s.4 "diyaliz gerektiren böbrek yetmezliği bulunan hastalarda ... doz azaltılması gerekmektedir" sayı da sözel derece de vermiyor. "Derece de yoksa bant yazılmaz" (kılavuz §4 bands); diyaliz yalnız var olan [null,30) bandının içinde kalır, tek başına "ayrı koşul"dur ve not olur (§5). Bant olsaydı bile mg/gün yok, DOSE_LIMIT olamazdı (review'un önerisi). Not güncellendi. |
| 2 | okuyucu-4 UÇ 9 | interactions[4]-[12] antikoagülan ve trombosit inhibitörleri | WARN → **ONAY** (UÇ kuralla kapandı) | — | §4.5 s.5 "kanama riskini artırabilir. Bu durumlarda, iloprost uygulaması durdurulmalıdır." Hüküm "bu durumlar" koşuluna bağlı; CONTRAINDICATED yalnız koşulsuz hükümdür (K156-4, K131). Belge aynı bölümde ASA premedikasyon çalışmasını aktarıyor, yani birlikte kullanımı varsayıyor. §4.3 kanama riski halleri hasta durumu. Not güncellendi. |

## ketokonazol_56f1a9be34c4921e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor, koordinatör özel | interactions[29] alkol | CONTRAINDICATED → **DÜZELT** | WARN | Ortak karar 8. §4.4 s.5 "Hastalar tedavi esnasında alkol tüketilmemesi konusunda uyarılmalıdır": ana fiil "uyarılmalıdır", "tüketilmemesi" uyarının içeriği (K156-1, K156-3; K166b B nimesulid "kullanmamaları ... uyarılmalıdır" → WARN). Onaylı CI emsallerinde (ornidazol, melatonin, benzidamin) fiil doğrudan yasaktır ("alınmamalıdır", "kullanılmamalıdır"). |
| 2 | review Minor | interactions[68] "Bazı immünosüpresif ilaçlar", [72] "bazı antineoplastik ilaçlar" | DOSE_LIMIT → **ONAY** (review reddedildi) | — | Ortak karar 1. |
| 3 | review Minor, koordinatör özel | interactions[71] rapamisin | WARN → **ONAY** (review reddedildi) | — | Ortak karar 5. Madde kendi eylemini taşıyor: "rapamisin (sirolimus-birlikte kullanımı önerilmez)" → WARN. Başlığın DOSE_LIMIT'i yalnız fiilsiz maddeye geçer (K155-2). K141-12 iki ayrı hüküm içindir; burada madde başlığın yerine kendi hükmünü koyuyor. |
| 4 | review Minor | interactions[13]-[15], [44]-[78] alıntıları | → **ONAY** | — | Başlık cümlesi s.6-7'ye bölünüyor. Adların geçtiği tek sayfa parçası alındı ve not 9'da açıklandı (kılavuz §3; K166b B levosetirizin emsali). |

## palbosiklib_4e061f88d5a3abe6

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[18] rabeprazol alıntısı | → **ONAY** | — | Cümle s.7'den s.8'e taşıyor ("kadar azaltmıştır"). Tek sayfa kuralı (kılavuz §3); s.7 parçası adı ve %62/%80 değerini taşıyor, eylemsiz PK → WARN (K140-6). |
| 2 | okuyucu-4 UÇ 10 | bands | [null,60) WARN + [60,90) NO_ISSUE → **ONAY** (UÇ kuralla kapandı) | — | K164 rivastigmin emsali birebir: "doz ayarı gerekmez" + "yakından takip ... dikkatli" → orta ve ciddi WARN, hafif NO_ISSUE. "CrCl ≥15" doz hükmünün alt sınırıdır, eylem eşiği değildir. Not güncellendi. |
| 3 | okuyucu-4 UÇ 11, koordinatör özel | interactions[0]-[12] güçlü CYP3A inhibitörleri | CI → **ONAY** (UÇ kuralla kapandı) | — | Ortak karar 4. §4.5 s.7 "birlikte kullanılmamalıdır" koşulsuz (K131). §4.4 s.6'daki "zorunda ise ... 75 mg’a düşürülmelidir" aynı çiftin ikinci hükmü. Ağır eylem kalır (K141-12, K37), çelişki `conflicts`'ta (K166c A dapoksetin emsali). Not güncellendi. Koordinatöre not: ortak karar 4. |

İkinci tarama: zorunlu eş ilaçlar (aromataz inhibitörü, LHRH agonisti, fulvestrant) §4.3-§4.5'te eylemli ya da etki bildirimli geçmiyor ("etkileşim yok"), yazılmaması doğru (A ortak B); P-gp, BCRP ve OCT1 yalnız in vitro (K164, D19); bulgu yok.

## UÇ listesi (yazara)

1. **metilprednisolon_4bf5fd971a1b8403 · interactions[24] siklosporin, [25] KLARİTROMİSİN, [26] ERİTROMİSİN.** Tablo 1 s.14'teki "İmmünosüpresan - SİKLOSPORİN / Makrolid Antibakteriyel - KLARİTROMİSİN - ERİTROMİSİN" satırının "Etkileşim" sütunu boş. Hücrede yalnız "Siklosporin" etiketi ve siklosporine özgü "1) ... karşılıklı metabolizma inhibisyonu ... plazma konsantrasyonlarını artırabilir ... 2) ... konvülziyonlar bildirilmiştir" metni var. Öteki bütün satırlar kendi Etkileşim hücresini taşıyor (CYP3A4 İNHİBİTÖRÜ, İNDÜKLEYİCİ, SUBSTRATLARI...).
   - Seçenekler: (a) WARN (taslak; satırın kendi hücresi eylemsiz PK ve advers olay bildirir, K140-6, K156-5); (b) DOSE_LIMIT (satır s.13'teki "CYP3A4 İNHİBİTÖRLERİ (ve SUBSTRATLARI) ... Doz ayarlaması gerekebilir" hücresinin sayfa sonunda bölünmüş devamıdır, K155-1); (c) makrolidler yazılmaz (hücre onlar için etki söylemiyor).
   - Neden çözülmüyor: Bölünmüş tablo satırının hangi hücreye ait olduğu metinden okunamıyor. Kılavuz §3 "en küçük tutarlı parça" alıntı içindir, eylemi belirlemez. K156-7 de fiilsiz liste ile eylem cümlesi ilişkisi içindir.
   - Önerim: (b), üç satır için. Satırda Etkileşim sütunu yok, "Siklosporin" de etki hücresinde alt başlık gibi duruyor. İki ipucu da s.13'teki birleşik hücrenin devamını gösteriyor; s.13 hücresi de HIV proteaz inhibitörleri için aynı biçimde "1) ... 2) ..." alt notları taşıyor.

Okuyucuların öteki 19 UÇ'u kuralla kapandı: okuyucu-2 UÇ 3-5; okuyucu-3 UÇ 2-9; okuyucu-4 UÇ 1-11.

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| kolistimetat | 4 | 0 | 0 | 0 |
| linagliptin | 0 | 1 | 0 | 0 |
| metilprednisolon | 0 | 1 | 1 | 0 |
| miglitol | 2 | 1 | 0 | 0 |
| mikafungin | 1 | 0 | 0 | 0 |
| morfin | 0 | 2 | 0 | 0 |
| paliperidon palmitat | 2 | 1 | 0 | 0 |
| ranitidin | 0 | 2 | 0 | 0 |
| tolvaptan | 3 | 2 | 0 | 0 |
| dekspantenol | 2 | 1 | 0 | 0 |
| dimetil fumarat | 0 | 1 | 0 | 0 |
| feniramin | 0 | 0 | 0 | 0 |
| fenofibrat | 3 | 0 | 0 | 0 |
| haloperidol | 2 | 2 | 0 | 0 |
| iloprost | 2 | 0 | 0 | 0 |
| ketokonazol | 3 | 1 | 0 | 0 |
| palbosiklib | 3 | 0 | 0 | 0 |
| **toplam (43 madde, 17 belge)** | **27** | **15** | **1** | **0** |

Mükerrer etken yok (review-B ile aynı; yalnız kombinasyon ATC örtüşmeleri var, hiçbiri `rules/kub/onayli/` etkeni değil). DÜŞÜR yok.

Değişen dosyalar (`rules/kub/on_dolum_k166c/`):
- Değer değişti (`.json` ve `.notes.json`): linagliptin (+3 satır), metilprednisolon (+8 satır), miglitol (−1), morfin (source, conflicts, alıntı), paliperidon (2 eylem), ranitidin (−1, 9 eylem), tolvaptan (−1 satır, +2 lab), dekspantenol (−3), dimetil fumarat (−1), haloperidol (35 eylem, source), ketokonazol (1 eylem).
- Yalnız not dosyası (okuyucu UÇ'larına "kuralla kapandı" gerekçesi eklendi): kolistimetat, fenofibrat, iloprost, palbosiklib.
- Dokunulmadı: mikafungin, feniramin.

Doğrulama: değişen 15 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166c/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).

Koordinatöre (karar dışı): (1) Ortak karar 4: K166b B paroksetin–linezolid kaçış okuması ile bu partideki K141-12 okuması (palbosiklib, morfin; A dapoksetin) ayrışıyor. Tek ilkeye bağlanırsa etkilenen satırlar bunlardır. (2) Ortak karar 7 (geçimsizlik → WARN) bu partide yalnız metilprednisolonda uygulandı; A ve C partilerinde §4.5'te açık fiilli geçimsizlik listesi varsa aynı okuma gerekir. (3) Ortak karar 1: "bazı X" satırları korunduğu için sınıf → etken tablosu (K161-4) bu adları bütün sınıfa açmamalıdır.
