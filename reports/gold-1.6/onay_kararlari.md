# Ajan onay kararları (K148)

## emicizumab_830aed8ccb5963e4
- K143 bantları [null,30) LIMITED_DATA, [30,60) LIMITED_DATA, [60,90) NO_ISSUE; [30,60) alıntısı §5.2 s.30 → ONAY: §4.2 orta derece cümlesi s.3-4 arasında bölünüyor ve s.4 parçası dereceyi taşımıyor; §5.2 cümlesi derece + "veri sınırlıdır" eylemini tek başına taşıyor (§3 alıntı kuralı, §5 eylem: veri sınırlı → LIMITED_DATA). Ölçü D20 ile §4.2'den (GFR), bant alıntısının bölümü ölçüyü belirlemez.
- interactions[0] aPCC WARN ("kaçınılmalıdır"), U/kg doz sınırı DOSE_LIMIT yapılmadı → ONAY: K133-2 "kaçınılmalıdır" → WARN; DOSE_LIMIT mg/gün ister (§4 bands/interactions), U/kg sınırı notta.

## gabapentin_e0dfc731a44c6c7e
- Antasit partneri "magnezyum ya da alüminyum içeren ilaçlar (antasit)", alıntı s.9 iki cümle → DÜZELT: partner belgede bitişik yazılmıyor (K147-3); §4.5'teki aynen biçim "magnezyum ya da alüminyum içeren ilaçlar" yazıldı, "(antasit)" ve §4.2 doz bölümündeki "Magnezyum veya alüminyum içeren antasitler" D18 yazım varyantı olarak nota. §4.2 etkileşim kaynağı bölümü değil (D4 yalnız §4.3/§4.4'ü ekler), bu yüzden ilk geçen ifade etkileşim bölümlerinde arandı. İki cümlelik alıntı ONAY: eylem ("en az 2 saat geçmeden önce kullanılmamalıdır") ikinci cümlede.
- Opioid WARN (§4.4 "dikkatli olunması önerilir") / morfin DOSE_LIMIT (§4.5 "morfin dozu ... azaltılmalıdır") → ONAY: bu belgede doz azaltımı yalnız morfine söyleniyor; tez 413 (doz azaltılmalı → DOSE_LIMIT, dikkat → WARN). İkiz f664 farkı metin farkı.
- Bant max_mg_per_day aralığın üst ucu ("600-1.800" → 1800) → ONAY: tablo "toplam günlük doz sınırları" diyor; D2'nin aralıkta üst uç emsali, üst uç günlük üst sınırdır.

## gabapentin_f66466dec0bdbb93
- Antasit partneri "magnezyum ya da alüminyum içeren ilaçlar (antasit)" → DÜZELT: e0df ile aynı gerekçe (K147-3, D18); "magnezyum ya da alüminyum içeren ilaçlar" yazıldı, varyantlar nota.
- Opioidler DOSE_LIMIT (§4.5 "gabapentin veya opioid dozu uygun olarak azaltılmalıdır") ve SSS depresanları DOSE_LIMIT (§4.4) → ONAY: bu belgede azaltım sınıfa söyleniyor; tez 413, ağır olan (§4 interactions).
- Bant max_mg_per_day aralığın üst ucu → ONAY: e0df ile aynı gerekçe.

## silodosin_a111599e0901358c
- "bu enzim ve taşıyıcılarını inhibe/indükleyen maddeler" → DÜZELT: K147-3 eksiltili ifade düzeltilmez; belgedeki bitişik biçimler "bu enzim ve taşıyıcılarını inhibe eden" ve "indükleyen" yazıldı (ortak baş ad "maddeler" ve referans enzimler notta). Cümle in vivo PK etkisi bildiriyor ("plazma konsantrasyonlarını etkileyebilir"), D19 kapsamı değil; WARN kalır (D6).
- "barbiruratlar", "PDE - 5 inhibitörleri" belgedeki yazım → ONAY: K147-3 (yazım hatası düzeltilmez).
- bands[1] [30,51) WARN (başlangıç 4 mg, 1 hafta sonra 8 mg'a yükseltilebilir) → ONAY: titre edilmiş doz normal doza (8 mg) çıkabildiği için 4 mg günlük üst sınır değil; DOSE_LIMIT 4 metnin izin verdiği 8 mg'ı yasaklardı. §4 bands: üst sınır yoksa WARN + not; ortak uç 50 ağır eylemli (WARN) banda (K133-3), D7 emsaliyle [30,51), [51,81).

## konestat-alfa-rhc1inh_6d8672f518bbbc45
- Sorulmamış madde kalmadı (tPA A5/K147 ile WARN yapıldı).

## pirazinamid_91152a81ece3cfa8
- CrCl <30: "haftada 3 defa 20-30 mg/kg" → WARN → ONAY: doz mg/kg ve haftalık; günlük mg yok, DOSE_LIMIT yapılamaz, §4 bands "WARN yap ve not düş" (not bands[0] rule 8 mevcut).
- (D11 ALT bölünmesi ve lab[0] D15 maddeleri K147-2 ile kapandı: ALT [3,5) silindi, ALT/AST [5,∞) CONTRAINDICATED; "hepatotoksik daclar" K147-3 ile OCR biçimine çevrildi.)

## filgrastim-rekombinant-insan-g_3ef0fa219ff6019a
- Melfalan/karmustin/karboplatin satırlarının silinmesi → ONAY: §4.4 s.8 mobilizasyondan önceki uzun süreli kullanımın verimi düşürdüğünü söylüyor (öykü/hasta durumu, eylemsiz; D10, D4); hemen sonraki cümle filgrastimle birlikte uygulamanın etkili olduğunu belirtiyor, çift oluşmuyor.
- interactions[3] partner belgenin uzun ifadesi ("ciddi trombositopeniye neden oldukları bilinen ... kemoterapötik maddeler") → ONAY: D16/K147-3 belgenin ifadesi aynen; verbatim denetimi temiz.
- D17: [null,30) NO_ISSUE ("ağır derecede bozulmuş ... doz ayarlaması gerekli değildir"), measure GFR → ONAY: §5 tablo ağır → [null,30), "ayar gerekmez" → NO_ISSUE; D20 ölçü yalnız §4.2'den, orada ölçü adı yok → GFR (§5.2 "kreatin klerensi 30-60" hem başka bölüm hem kıyas grubu).
- Son dönem böbrek yetmezliğinde "yüksek sistemik maruziyete doğru eğilim" (§5.2) [null,30) NO_ISSUE içinde → ONAY: eylemsiz PK gözlemi, K131 tablosuna oturan ifade yok; §5 diyaliz/son dönem [null,30) içinde kalır; aynı derece için ikinci bir sözel eylem yok (öncelik kuralı tetiklenmez).

## gentamisin_04e0fa2fed5fa8d2
- interactions[15] "peristaltizmi inhibe eden ilaçlar" CONTRAINDICATED (§4.4 s.5) → ONAY: §4.4'te ilaç sınıfı + koşulsuz "kullanılmamalıdır" (D4, K131). Cümle antibiyotikle ilişkili ishal pasajında (koşullu); koşullu çiftler tutuluyor (emicizumab anti-fibrinolitik emsali), koşul rule 10 notuyla eklendi.
- measure CrCl (tablo başlığı "Kreatinin klirensi (GFR)") → ONAY: baş ad kreatinin klirensi, parantez açıklama; §4 measure "kreatinin klirensi → CrCl".
- bands[2] [10,31) DOSE_LIMIT 80 ("Günde 80 mg") → ONAY: günlük mg açık; ortak uçlar 10 ve 30 ağır eylemli banda (K133-3).
- bands[3] [31,71) WARN ("12 saatte bir 80 mg") → ONAY: günlük mg yazmıyor, toplam hesap yasak (§2); §4 bands "günlük mg yoksa WARN".
- bands[4] [71,∞) NO_ISSUE (">70: 8 saatte bir 80 mg") → ONAY: tablonun en üst satırı normal rejim ("İlk doz normal hastalardaki gibi olmalı"), azaltım değil; ">70" → 71 (D7); gabapentin "≥80" normal satırı NO_ISSUE emsali.

## pembrolizumab_5575e1b5a8d1c258
- interactions[2] aksitinib WARN, alıntıda eylem fiili yok → ONAY: §4.4 s.12 cümlesi kombinasyonda 3.-4. derece ALT/AST yükselmesinin arttığını bildiriyor ("etkisi artabilir" → WARN, §4 interactions; D4 §4.4 çifti). "karaciğer enzimleri izlenmelidir" s.13'e bölünüyor; alıntı sayfa aşamaz (§3).
- interactions[0]/[1] kortikosteroid/immünosupresan WARN (kaçınma yalnız başlamadan önce) → ONAY: "kaçınılmalıdır" → WARN (K133-2); başlama öncesi koşul notta.
- Aksitinib kombinasyonu kalıcı kesme eşikleri (§4.2 s.7) lab'e yazılmadı → ONAY: ">3 ÜNL + bilirubin ≥2 ÜNL" bileşik koşul LabRule'la ifade edilemez; tekli ≥10 ÜNL eşiği Tablo 1'in >5 ÜNL CONTRAINDICATED satırı içinde kalır (D5 sonucu değişmez).
- lab ">"/"≥" ayrımı ve "Derece ≥3" koşulu kodlanmadı → ONAY: D9 (ÜSN katında lower=katsayı); derece koşulu şemada alan değil, notta.
- pregnancy WARN ("mutlaka gerektirmedikçe ... kullanılmamalıdır"; kategori D) → ONAY: "gerekmedikçe kullanılmamalıdır" ile eş (K131, K133-1); gebelik kategorisi eylem cümlesi değil.
- D17: measure GFR, [null,30) LIMITED_DATA, [30,90) NO_ISSUE, ≥90 hükümsüz → ONAY: §4.2 böbrek paragrafında ölçü adı yok (D20 → GFR); "hafif veya orta" birleşik [30,90), "çalışılmamıştır" LIMITED_DATA (K143).

## vilazodon_61f3bbdc40277c3b
- (A, K147-4 uygulandı: itrakonazol/klaritromisin/vorikonazol satırları silindi, "güçlü CYP3A4 inhibitörleri" DOSE_LIMIT duruyor; "Santral Sinir Sistemi (SSS) üzerine etkili ilaçlar" belgedeki ifade, alıntı başlıktan genişletildi; A6: "NSAİİ’ler" kıvrık kesme işaretiyle, alıntı §4.5 s.9 başlığından.)
- CYP2C8 substratları silindi → ONAY: D19 ("in vitro", "in vivo olarak test edilmemiştir"); not D19'a güncellendi.
- mefenitoin silindi → ONAY: D14; aynı pasajın başlığı CYP2C19 substratlarını sayıyor ve "klinik olarak önemli değişiklikler ... beklenmez" diyor, artış "küçük (%11)".
- Koşullu DOSE_LIMIT eritromisin (orta CYP3A4, "tolere edilemeyen yan etki gelişirse 20 mg'a düşürülmelidir") ve digoksin ("gerekirse digoksin dozunu azaltın") → ONAY: ikisinde de doz azaltım fiili var (tez 413 → DOSE_LIMIT); koşul notta (P18 kural 6, §6 en açık okunan hal). "Düşünülebilir" artırım (CYP3A4 indükleyicileri) WARN kaldı, tutarlı.
- D17 [null,90) NO_ISSUE, measure GFR → ONAY: "Hafif, orta veya şiddetli ... doz ayarlaması önerilmez" birleşik aralık, "ayar gerekmez" anlamında NO_ISSUE (K143); §4.2'de ölçü adı yok (D20).

## risdiplam_98cba75cdc1f03a6
- (MATE partner adı A6 istisnası, dokunulmadı.)
- MATE koşullu DOSE_LIMIT → ONAY: aynı çiftte "toksisiteler izlenmeli" (WARN) ve "dozunun azaltılması dikkate alınmalıdır" (DOSE_LIMIT) var, ağır olan yazılır (§4 interactions); koşul notta (P18 kural 6). D19 uygulanmaz: pasaj in vitro dayanaklı ama açık eylem cümlesi taşıyor, D19 yalnız eylemsiz PK cümlesi içindir (D6/D14 alanı).
- normal_max 5 yalnız ≥2 yaş ve ≥20 kg için → ONAY: D2 tek değerli önerilen günlük doz; aynı satır "Günlük 5 mg üzeri doz ile tedavi çalışılmamıştır" diyor; mg/kg kısım notta.
- D17: derecesiz ("böbrek yetmezliği olan hastalarda doz ayarlaması yapmaya gerek yoktur"), bant yok → ONAY: §5 derecesiz ifade bant olmaz.

## gefitinib_de8a1e834a802984
- (A6 uygulandı: "kuvvetli CYP2D6 inhibitörleri" → belgedeki biçim "kuvvetli bir CYP2D6 inhibitörü".)
- bands[0] bozuk karakter (U+F0A3) "≤20" okundu, ">20" → 21 → ONAY: U+F0A3 Symbol fontunun 0xA3 kodu, yani "≤"; aynı paragraftaki ">20 ml/dak ayar gerekmez" ile tamamlayıcı; D7 → [null,21), [21,∞).
- bands[0] WARN ("sınırlı veri ... dikkatli olunması tavsiye edilmektedir"; notta LIMITED_DATA alternatifi) → ONAY: cümlenin eylemi "dikkatli" → WARN (K131); "sınırlı veri" gerekçe yan cümlesi. Alendronat bands[0] ("sınırlı deneyim olduğundan ... önerilmez") ile aynı okuma.
- dar terapötik indeksli CYP2D6 substratları koşullu DOSE_LIMIT ("doz modifikasyonu yapılması düşünülmelidir") → ONAY: doz ayarı fiili (tez 413 → DOSE_LIMIT), "düşünülmelidir" koşulu notta (P18 kural 6); risdiplam MATE ile tutarlı.
- D17: sayısal CrCl bantları bütün aralığı kapsıyor → ONAY.

## alendronik-asit_761683161a003788
- interactions[3] glukokortikoidler (§4.4 s.4) → DÜZELT: silindi. Cümle "kalsiyum emilimi azalabilen glukokortikoidler alan hastalarda ... serum kalsiyum ve fosfatında azalmalar ortaya çıkabilir" eylemsiz "X alan hastalarda" hasta durumu cümlesi; D4'ün dışlanan örneği ("antikolinerjik tedavi alan hastada dikkat") ile aynı kalıp, D10. Glukokortikoid aynı zamanda endikasyon bağlamı (GIO). Gerekçe nota eklendi.

## siklobenzaprin_4de92979c9dc62da
- (A6 uygulandı: "SSRI’ler", "SNRI’ler", "TCA’lar" kıvrık kesme işaretiyle.)
- guanetidin yazılmadı → ONAY: §4.5 cümlesinin öznesi "Trisiklik antidepresanlar", siklobenzaprin değil; belgede çift açıkça yazılmamış (K24, §6 "belgede açıkça yazan kadar").
- naproksen yazılmadı → ONAY: cümle §4.2'de ve eylemsiz ("daha fazla yan etki ile ilişkili"); D4 yalnız §4.3/§4.4'ü ekler.
- alkol partner değil → ONAY: ilaç/etken değil (§4 interactions partner tanımı).
- normal_max null notu → ONAY: not mevcut; "günde üç kez 5 mg ... 7,5 ya da 10 mg" günlük toplam hesap ister (D2).

## skopolamin-n-butil_757d6e4f74677c53
- (trisiklik/tetrasiklik bölünmesi A6 istisnası, dokunulmadı.)
- normal_max null notu → ONAY: not mevcut; "günde 3-4 kez 1-2 film tablet" hesap ister (D2).

## feksofenadin_befb6fbe8994b978
- (A2/D19 uygulandı: "P-gp indükleyicileri" silindi, gerekçe "Yazılmayanlar" notunda; review 3 bulgu 5 bununla kapandı.)
- P-gp inhibitörleri/eritromisin/ketokonazol silindi → ONAY: D14; aynı pasaj "QT aralığı üzerinde herhangi bir etki gözlenmemiştir" ve "istenmeyen olaylarda herhangi bir artışla ilişkili bulunmamıştır" diyor.
- "antasitler" ayrı satır → ONAY: §4.5 s.3 eylem cümlesi genel "antasitlerin" diyor; "alüminyum ve magnezyum hidroksit içeren antasitler" alt küme (D12 sınıf/üye ayrı), D18 yazım varyantı değil.
- D17: derecesiz ("çok sınırlı veri ... dikkatle uygulanmalıdır"), bant yok → ONAY.

## levokloperastin-fendizoat_16b3fe37fd077a93
- "merkezi sinir sistemini deprese eden maddeler" ve "papaverin türlerini içeren kas gevşeticiler" → DÜZELT (K147-3/A6): belgedeki biçimler "deprese eden maddeler" (eksiltili) ve "papaverin türlerini içeren kas gevúeticiler" (OCR) yazıldı; notlar güncellendi.
- D17: derecesiz ("değerlendirilmediğinden dikkatli kullanılmalıdır"), bant yok → ONAY.

## ibuprofen_a8468ca7d015bf59
- kolestiramin WARN ("klinik önemi bilinmemektedir" + "en az 2 saat ara ile verilmelidir") → ONAY: "bilinmemektedir" D14 istisnası değil (önemsiz denmiyor); cümlede zamanlama talimatı var, WARN (D6, tez 413).
- §4.4 "Oral kortikosteroidler, varfarin gibi antikoagülanlar, SSRI ya da aspirin gibi antitrombosit ilaçlar" yazımları ayrı satır açılmadı → ONAY: D18 (aynı sınıfın yazımı tek satır); ayrıca cümle "X kullanan hastalarda dikkatli olunmalıdır" kalıbında (D4 örneği), ilk geçen ad sayılmadı.
- Şemsiye sınıf ile üyeleri birlikte (dikumarol grubu/varfarin/antikoagülanlar; antihipertansifler/ACE/ARB/beta bloker/diüretik) → ONAY: D12 (sınıf ile üyesi ayrı partner), D3.
- Gebelik 3. trimester CONTRAINDICATED → ONAY: K133-4 (en ağır trimester), ayrım notta.
- §5.2 "hafif" yalnız PK, bant yok; §4.4 "ileri" sayısal [null,30) içinde → ONAY: "hafif" yazar onaylı (A7); "ileri" = şiddetli (D21), sayısal bant esas (§5).
- D18 uygulaması (A1, onay listesinde yoktu) → DÜZELT: ilk geçen ifadeler yazıldı: "NSAİİ’ler" ve "siklooksijenaz-2 enziminin seçici inhibitörleri" (§4.4 s.4), "anjiyotensin-II antagonistleri", "selektif serotonin geri-alım inhibitörleri", "tiazid" (§4.5 başlıkları); varyantlar notta. Satır sayısı ve eylemler değişmedi.

## ibuprofen_466a1c985270dc16
- kolestiramin WARN → ONAY: "en az 2 saat ara ile verilmelidir" eylem cümlesi (WARN).
- §4.4 farklı yazımlar ayrı satır açılmadı → ONAY: D18; §4.4 cümlesi D4 "X kullanan hastada dikkat" kalıbı.
- "loop-diüretikleri" eklendi, şemsiye sınıf + üyeler (dikumarol/varfarin/antikoagülanlar) → ONAY: §4.5 s.10 başlık, D12/D3. "tiazid preperasyonları" ayrı satır açılmadı → ONAY: D18 ("tiazid" sınıfının yazımı).
- Gebelik 3. trimester CONTRAINDICATED → ONAY: K133-4.
- §4.4 "İleri böbrek yetmezliği ... önerilmez" → ONAY: D21 şiddetli, [null,30) zaten CONTRAINDICATED (K37), bant değişmez; "hafif" yalnız PK (A7).
- D18 uygulaması (A1) → DÜZELT: "selektif siklooksigenaz-2 (COX-2) inhibitörleri" ve "NSAİ ilaçlar" (§4.4 s.5), "aspirin" (§4.5 başlık "Aspirin (Asetil salisilik asit)"), "selektif serotonin geri-alım inhibitörleri", "tiazid"; partner_verbatim uyarıları (siklooksijenaz- 2, NSAİİ'ler) bununla kalktı.

## spironolakton_46b323315df23e19
- §4.3 "aldosteron blokörleri" yinelemesi silindi, aspirin D3 ile eklendi, "kolostiramin" belge yazımı → ONAY: D12/D18, D3, K147-3.
- Açılmamış yazım varyantları ("Non steroidal antienflamatuar ilaçlar", "ADE inhibitörleri", "antihipertansif ajanlar", "mefanamik asid", §4.4 "Diğer potasyum tutucu diüretikler") → ONAY: D18, eklenmez; nota yazıldı. Ayrıca A1 ile var olan varyant satırları birleştirildi (DÜZELT): "non-steroid antienflamatuar ilaçlar" → "non steroidal anti-inflamatuar ilaçlar" (§4.3), "asetil salisilik asit" → "aspirin", "anjiyotensin II reseptör antagonistleri" → "anjiyotensin II antagonistleri" (§4.3), "potasyum takviye ediciler" ve "oral potasyum takviyeleri" → "potasyum sağlayıcılar" (§4.3); 5 satır silindi, hepsi WARN. "antihipertansif ilaçlar" → "antihipertansif ilaç" (A6, belgede aynen).
- "potasyum-tutucu" / "potasyum tutucu" aynı ad → ONAY: D18; ad belgede ilk geçen §4.3 "potasyum tutucu diüretikler".
- interactions (potasyum tutucu diüretikler) alıntısı eylemsiz (sayfa bölünmesi) → DÜZELT: alıntı §4.3 s.4 liste cümlesi (ad ve "şiddetli hiperkalemiye neden olabilir" birlikte), kaynak KÜB §4.3, s.4.
- eplerenon alıntısı eylemsiz (§4.3 başlığı s.3, madde s.4) → ONAY: sayfa aşılamaz (§3), eylem A7 ile onaylı, not var.
- Review 3 [11] ARB alıntısı adı içermiyor → DÜZELT: satır D18 ile silindi; ARB tek satır "anjiyotensin II antagonistleri", alıntısı §4.3 s.4 (ad içinde).
- SCr [4,∞) ve K [5,∞) CONTRAINDICATED, yalnız "Şiddetli Kalp Yetmezliğinde Hiperkalemi" bağlamı; KDIGO bandı SCr ölçüsü yüzünden yazılmadı → UÇ: D5 "durdurulmalı + sayısal eşik" CONTRAINDICATED der, ama bağlam koşullu kontrendikasyondur (P18 kural 10, kılavuz §6'da yazara ayrılmış) ve seçim ölçüyü, dolayısıyla yetişkin "ciddi böbrek fonksiyon bozukluğunda kontrendike" (D21 [null,30)) bandını belirliyor.
- D18 uygulaması → (yukarıda) DÜZELT.

## spironolakton_7828cad9b8a8a870
- eplerenon alıntısı §4.3 başlığından maddeye uzatıldı; pediyatrik böbrek koşullu okuma → ONAY: eplerenon koşulsuz CONTRAINDICATED yazar onaylı (A7, K147); not kalır.
- 1.6.b "ciddi böbrek fonksiyon bozukluğunda kontrendike" GFR bandı, kayıttaki SCr ölçüsüyle çatışır → UÇ: 46b3 ile aynı soru (şiddetli KY bağlamındaki SCr>4/K>5 eşiği kalırsa ölçü SCr, sözel bant yazılamaz).
- D18 uygulaması (A1; "7828 tek satır" sayılıyordu ama iki varyant kalmıştı) → DÜZELT: "oral potasyum takviyeleri" satırı "potasyum sağlayıcılar"a birleşti (46b3 ile aynı), "asetil salisilik asit" → "aspirin" (§4.5 s.6 ilk geçen), "antihipertansif ajanlar" → "antihipertansif ilaç" (ilk geçen, DOSE_LIMIT aynı); "non steroidal anti- inflamatuar ilaçlar" belgedeki biçim (A6).

## tamsulosin_d71eacfe08e5078b
- normal_max 0,4 ("günde bir kapsül" + §2 gücü) → ONAY: D2'nin açık örneği; güç notta.
- Gebelik null ("kadınlarda kullanım için endike değildir") → ONAY: K131 tablosuna oturmuyor, hüküm yok; null + not (K144).
- D18 uygulaması → DÜZELT: "orta derecede CYP3A4 inhibitörleri" → belgede ilk geçen §4.4 s.2 "orta dereceli CYP3A4 inhibitörleri" (WARN aynı).

## etanersept_f0b73df9eea482ff
- "anti-diyabetik ilaçlar" silindi → ONAY: §4.4 "Diyabet nedeniyle ilaç tedavisi gören hastalarda ... hipoglisemi bildirimleri olmuştur" eylemsiz bildirim ve "X tedavisi alan hastada" hasta durumu kalıbı (D4 örneği, D10).
- Derecesiz böbrek ifadesi ("doz ayarlaması gerekmez", "deneyim sınırlı"), bant yok → ONAY: D17 derecesiz ifade bant olmaz, not var.

## pemetrekset-hemipentahidrat_032c4b5e1b1079c3
- lab boşaltıldı, conflicts boş (kür öncesi eşikler, CrCl ≥45 koşulu) → ONAY: D15.
- "aminogligozid" belge yazımı → ONAY: K147-3.
- "radyosensitif (radyasyona duyarlaştırıcı) ajanlar" WARN (§4.4 s.6) → DÜZELT: satır silindi, nota taşındı; "diğer radyosensitif ajanların kullanıldığı hastalarda özellikle dikkat" D4'ün "antikolinerjik tedavi alan hastada dikkat" örneğiyle aynı kalıpta hasta durumu cümlesi.
- "uzun yarılanma ömürlü NSAİİ" WARN ("kesilmelidir") → ONAY: yalnız hafif-orta böbrek yetmezliğinde ve uygulama çevresindeki zaman aralığında; metin "eş zamanlı kullanım gerekli ise ... yakından izlenmelidir" diyerek birlikte kullanıma izin veriyor, koşulsuz değil (K131). D18 ile ad §4.4 s.5 "eliminasyon yarılanma ömrü uzun olan NSAİİ’ler".
- Sisplatin dehidrasyonu ve "diğer kemoterapötik ajanlar" eklenmedi → ONAY: eylemsiz bildirim / endikasyon eşi (D4, D10).
- Sayısal CrCl bantları tüm aralığı kapsıyor, sözel bant yok → ONAY: §5 öncelik.
- D18 uygulaması → DÜZELT: "NSAİİ" → ilk geçen §4.4 s.5 "nonsteroidal antiinflamatuar ilaçlar" (WARN aynı).

## venlafaksine_2af1ea7ca1e2472e
- Eş anlamlı sınıf ifadeleri (D12 sayılmış, §4.5 adları yazılmıştı) → DÜZELT: D18, belgede ilk geçen §4.4 s.4 adları: "serotonerjik ilaçlar", "selektif noradrenalin geri alım inhibitörleri", "5-hidroksitriptamin reseptör antagonistleri", "serotonin metabolizmasını etkileyen ilaçlar"; §4.5 yazımları notta. Satır sayısı ve eylemler aynı.
- "serotonerjik ve/veya dopaminerjik nörotransmiter sistemlerini etkileyebilen diğer ajanlar" ayrı satır → ONAY: dopaminerjik ajanları da kapsayan farklı sınıf, D18 kapsamı dışı (WARN, eylem farkı yok).
- simetidin WARN ("hastaların çoğunda sadece hafif derecede artış olması beklenir") → ONAY: D14 ifadesi ("klinik olarak önemli değişiklik beklenmez") değil, yaşlı/karaciğer bozukluğunda daha sık; D6 WARN.
- indinavir WARN ("klinik önemi bilinmemektedir") → ONAY: D6; bilinmiyor ≠ önemsiz (ibuprofen kolestiraminle aynı okuma).
- Hemodiyaliz notu "[null,10) içinde kalıyor" dayanaksız (Review 3) → DÜZELT: not "GFR eşiği yok, ayrı koşul, bant yazılmadı (§5 diyaliz)" olarak düzeltildi.
- "orta şiddette veya ciddi renal yetmezlik ... düşük doz gerekli olabilir" [null,10) WARN → ONAY: yazar onaylı (A7); notta "ciddi" = şiddetli D21 olarak güncellendi.
