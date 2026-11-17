# Sonnet review 3 (tur 3 + 1.6.b) — 2026-11-17

Doğrulama: `evidence_all.py` -> dolu alan 509, hata 0, kaynak %100. `field_sources` anahtarları kayıt indeksleriyle birebir (eksik/artık anahtar yok), `source` alanı ile alıntı bölüm/sayfası tutarlı, not `field` yolları aralık dışı değil, K144 boş alan notu eksiği yok, bant/lab örtüşmesi yok (D11 temiz). Yeniden numaralamada kayma saptanmadı.

## 1. Review 2 tablosu: uygulama durumu

| Bulgu | Belge | Durum |
|---|---|---|
| 1 | gentamisin peristaltizmi inhibe eden ilaçlar (CONTRAINDICATED, §4.4 s.5) | uygulandı; "4.5'te yok" notu silinmiş |
| 2 | vilazodon mefenitoin | uygulandı (silindi) |
| 2b | vilazodon "CYP3A4 indükleyicileri" yinelemesi | uygulandı (silindi) |
| 2c | vilazodon CYP2C8, plazma proteini | silindi (D14); CYP2C8 için bkz. bulgu 7 |
| 3 | feksofenadin P-gp inh./eritromisin/ketokonazol | uygulandı (silindi); tutarlılık için bkz. bulgu 6 |
| 4 | pemetrekset lab | uygulandı (D15; lab ve conflicts boşaltıldı, not var) |
| 5/5b | alendronat kortikosteroidler, anjiyogenez; gefitinib steroidler, NSAİİ | uygulandı; alendronat glukokortikoidler [3] bilerek kaldı |
| 6/6b | filgrastim melfalan/karmustin/karboplatin silindi; miyelosupresif alıntısı genişletildi | uygulandı |
| 7 | ibuprofen ×2 kolestiramin alıntısı | uygulandı (alıntıda kolestiramin + "2 saat ara" var) |
| 8 | spironolakton_46b3 D12 yinelemeleri | EKSİK (yalnız aldosteron blokörleri tek satıra indi; bkz. bulgu 2) |
| 9 | eplerenon eylemsiz alıntı | 46b3'te aynı (sayfa bölünmesi, notlu); 7828'de genişletildi; açıklanabilir |
| 10 | emicizumab bypass ajanlar | değişmedi (yazar onayı) |
| 11 | silodosin partner adları | uygulandı (belge ifadesi) |
| 12 | vilazodon itrakonazol/klaritromisin/vorikonazol | uygulandı (alıntı eylem cümlesi s.11; partner alıntıda yok, notlu) |

## 2. Yeni bulgular

| # | Belge · alan | Bulgu | Önerilen | Güven | Dayanak kural |
|---|---|---|---|---|---|
| 1 | spironolakton_7828 · interactions | Metin §4.5 s.6 "Spironolakton, nöroadrenaline vasküler cevabı azaltır" (belgedeki yazım hatası) alınmamış. İkiz 46b3'te `nöradrenalin` WARN var. Yazım hatası nedeniyle gözden kaçmış görünüyor | `nöradrenalin` (ya da D16 ile belge yazımı "nöroadrenalin") WARN, §4.5 s.6, alıntı o cümle | KESİN | §4.5 çift tarama; D16; ikiz tutarlılığı |
| 2 | spironolakton_46b3 · interactions[11]/[30] ARB, [5]/[31] NSAİİ, [6]/[33] asetil salisilik asit/aspirin, [2] antihipertansif ilaçlar (+ notta açılmamış "antihipertansif ajanlar"), [13]/[29]/[32] potasyum takviyesi/sağlayıcı | Aynı sınıf, aynı eylem (WARN), farklı yazımla yinelenmiş. İkiz 7828'de aynı yinelemeler tek satıra indirilmiş (not: "non-steroid"/"Non steroidal" = [3]; "Aspirin" = [14]; ARB = [4]). Aynı etkenin iki belgesi aynı kuralı farklı uygulamış. Review 2 bulgu 8 bu belgede yarım uygulandı | Tek politika seç: (a) D12 geniş okunur: 46b3'ü 7828 gibi indir; (b) D16 sıkı okunur: 7828'de yazım varyantlarını geri aç. Yazar kararı gerekir (yeni soru 1) | KESİN (tutarsızlık); hangisinin doğru olduğu yazara ait | D12 vs D16; review 2 #8 |
| 3 | ibuprofen_466a · interactions | `loop-diüretikleri` yok. Metin §4.5 s.10 satır başlığı "Tiazid, tiazid preperasyonları ve loop-diüretikleri: NSAİİ'ler ... furosemid ve bumetanidin diüretik etkisini yok eder". İkiz a846'da `loop-diüretikleri` (s.12) var. Not "466a'da 'loop-diüretikleri' yok" yanlış | `loop-diüretikleri` WARN ekle (s.10, başlık cümlesi); notu düzelt/sil. `tiazid preperasyonları` aynı başlıkta (D16 ile ayrı ad; yazar) | KESİN | §4.5 çift tarama; ikiz tutarlılığı |
| 4 | gentamisin · bands[0], bands[1] | Tablo "hemodiyaliz < 5" ve "5 – 10": `<5` -> [null,5), `5-10` -> 5 ortak uç değil, [5,10) olmalı. Kayıtta [null,6) ve [6,10): 5 değeri "<5" bandına düşmüş. İki bant da WARN olduğu için işlevsel fark yok, şekil kılavuza (`<a` -> upper a; `a-b` -> [a,b+1), ortak uç yalnız gerçekten buluşunca) uymuyor. Not bands[2] "5-10 -> [6,10)" bunu kasten yapmış görünüyor | [null,5), [5,10) (ya da ikisi WARN olduğundan birleştir [null,10)); notu güncelle | OLASI (etkisiz) | §4 bands sınır kuralı |
| 5 | feksofenadin · interactions | Silinen `P-gp inhibitörleri` satırı ile kalan `P-gp indükleyicileri` [0] aynı cümleye dayanıyor ("P-gp inhibitörleri veya indükleyicileri ile birlikte kullanımı feksofenadin maruziyetini etkileyebilir", §4.5 s.2). D14 istisnası ("QT etkisi yok") bir sonraki paragrafta (eritromisin/ketokonazol). Yani genel cümle iki sınıfı birlikte destekliyor, biri silinip biri tutulmuş | Ya ikisi de (genel cümle, D14 dışı) ya da ikisi de silinsin; yazar kararı | OLASI | D14 sınırı |
| 6 | vilazodon · interactions[19-21] | Alıntı (s.11 "Güçlü bir CYP3A4 inhibitörü ... 20 mg'a düşürülmelidir") eylemi taşıyor, itrakonazol/klaritromisin/vorikonazol adlarını taşımıyor (adlar s.8 tablo satırında, bölünmüş). Notlu; review 2 #12 önerisiyle uyumlu ama "alıntı tek başına partneri desteklemeli" ihlali kalıyor | Yazar: alıntıyı s.8 tablo parçasına çevir (eylem düşer) ya da mevcut hali kabul | OLASI düşük | §3 alıntı kuralı |
| 7 | vilazodon · CYP2C8 substratları (silinen) | "CYP2C8 substratının birlikte uygulanması diğer ilacın konsantrasyonunda artışa yol açabilir" bir PK artışı bildiriyor; D14 istisna ifadeleri (QT yok / istenmeyen olay yok / klinik önem yok) yok, yalnız "in vivo test edilmemiştir". Literal D6 -> WARN, literal D14 -> silme gerekçesi yok. Onay notunda zaten var; kural sorusu olarak netleşmeli | Yazar kararı (yeni soru 2) | OLASI | D6/D14 |
| 8 | vilazodon · interactions[30] | Partner "SSS üzerine etkili ilaçlar" belgede aynen yok ("santral sinir sistemi (SSS) üzerine etkili ilaçlar") | "santral sinir sistemi (SSS) üzerine etkili ilaçlar" (D16) | OLASI düşük | D16 |
| 9 | spironolakton_46b3 · interactions[11] | Alıntı "antagonistleri, aldosteron blokörleri, ..." partner adını ("anjiyotensin II reseptör") içermiyor (sayfa bölünmesi). Notlu; bulgu 2 çözülürse satır siliniyor | bulgu 2 ile birlikte | OLASI düşük | §3 |
| 10 | venlafaksin · notes "bands" | "Hemodiyaliz ... %50 azaltılmalı: [null,10) içinde kalıyor" ifadesi dayanaksız: diyaliz hastasının GFR'si 10'un altında olmak zorunda değil; bölge [10,71) ile de örtüşebilir. Bant değişmez, yalnız not yanıltıcı | Notu "GFR eşiği yok, bant yazılmadı" olarak yumuşat | OLASI düşük | §5 diyaliz (not) |

## 3. D9-D16 uygulama denetimi (soru 2)

- Silinen satırlar kapsamında: emicizumab TMA/kinin/siklosporin/takrolimus (hasta durumu cümlesi, D4/D10; cümlede "dikkatli olunmalıdır" var, onay notunda belirtilmiş), alendronat/gefitinib risk faktörü listeleri (D10), etanersept anti-diyabetik (D4), filgrastim önceki-kullanım satırları (D10), vilazodon mefenitoin/plazma proteini (D14), spironolakton yinelemeleri (D12; eksiklik bulgu 2). Dışarıda kalan yanlış silme: bulgu 5 (tutarsız), bulgu 7 (tartışmalı).
- Eklenen partnerler metinde var; yazar-kurmuş adlar yalnız notlu D16 sınırları (feksofenadin, levokloperastin, skopolamin, silodosin, risdiplam, pirazinamid, emicizumab "sistemik anti-fibrinolitikler" ise metinde "anti- fibrinolitiklerin" biçiminde mevcut). Metinde bulunmayan ek ad saptanmadı.
- Eylemler K131 ile tutarlı: "kaçınılmalıdır" WARN (emicizumab aPCC, gefitinib barbitüratlar), "kullanılmamalıdır" koşulsuz CONTRAINDICATED (gentamisin peristaltizm), "20 mg'a düşürülmelidir" DOSE_LIMIT (vilazodon), "önerilir/önerilmez" WARN.
- D9: ondalık/ÜSN katı sınırları (pembrolizumab lab, pirazinamid ALT/AST, spironolakton SCr ve K) lower=a; D7 tamsayı GFR/CrCl (gentamisin >70 -> 71, gefitinib >20 -> 21, alendronat >35 -> 36, silodosin 51/81) doğru. D11: pirazinamid ALT [3,5) WARN + [5,∞) CONTRAINDICATED temiz.
- D13: siklobenzaprin SSRI/SNRI/TCA, skopolamin atropin benzeri bileşikler, gefitinib proteaz inhibitörleri/barbitüratlar, vilazodon SSRI/SNRI/TCA/opioid/amfetamin eklenmiş. Atlanan alt sınıf adı saptanmadı.
- Atlanan §4.4 pemetrekset "radyosensitif ajanlar" WARN D4'ün "hasta durumu cümlesi alınmaz" ayrımına yakın; onay notunda zaten var, yeniden bulgu yazılmadı.

## 4. D17 denetimi (soru 3)

- Yazılan 5 belge doğru: emicizumab [null,30) LIMITED_DATA, [30,60) LIMITED_DATA, [60,90) NO_ISSUE (CrCl, §5.2 KrKl); pembrolizumab [null,30) LIMITED_DATA + [30,90) NO_ISSUE ("hafif veya orta" birleşik, GFR); vilazodon [null,90) NO_ISSUE (GFR); filgrastim [null,30) NO_ISSUE (GFR); venlafaksin [null,10) WARN (birleşik "orta veya ciddi" [null,60) sayısal [10,71) ile çakışan kısım kırpılmış, D11/öncelik kuralına uygun). Sınırlar §5 tablosuyla, eylemler §5 eylem kuralıyla ve K37 sırasıyla uyuşuyor; sayısal bantla örtüşme/boşluk yok.
- Yazılmayanlar için metin tarandı (tüm 25 belgede böbrek/renal cümlesi + hafif/orta/şiddetli/ağır/ciddi/ileri): atlanmış sözel derece YOK. Derecesiz olanlar doğru (risdiplam, etanersept, feksofenadin, levokloperastin, siklobenzaprin, skopolamin, konestat, gabapentin, gentamisin). Sayısal bandı tüm aralığı kapsayanlar doğru (alendronat, gefitinib, pemetrekset, silodosin, pirazinamid, ibuprofen ×2 "ileri/ciddi" ifadeleri <30 CONTRAINDICATED/WARN içinde; tamsulosin "şiddetli" belgenin kendi sayısıyla [null,10)). Spironolakton ×2: "ciddi böbrek fonksiyon bozukluğu ... kontrendike" gerçekten sözel ve atlanmış değil; SCr ölçüsü nedeniyle bilerek yazılmadı (tek measure kuralı, notlu, onay noktası).
- Not: spironolakton ×2 için bu karar tutarlı (her iki belge de aynı); alternatif (SCr bandını bırakıp KDIGO yazmak) yazar kararı, yeniden bulgu yazılmadı.

## 5. İkiz belge karşılaştırması (soru 5)

- gabapentin ×2: gebelik farkı (f664 null, e0df WARN) metinle açıklanıyor (f664 §4.6 yalnız izin veriyor; e0df "açıkça fazla olmadığı sürece kullanılmamalıdır"); opioid/SSS depresanı DOSE_LIMIT vs WARN metin farkı (onay notunda); bantlar ve nmax aynı. Sorun yok.
- ibuprofen ×2: yalnız loop-diüretikleri farkı açıklanamıyor (bulgu 3). Kalan farklar yazım varyantı (D16) ve 466a'da olmayan "hafif ve orta ağrılar" endikasyonu (metin §4.1 farkı).
- spironolakton ×2: nöradrenalin (bulgu 1) ve D12 uygulama tutarsızlığı (bulgu 2). `trimetoprim / sülfametoksazol` vs `... (kotrimoksazol)` yazımı da belgeye göre farklı (46b3 metni "(cotrimoksazol)" yazıyor; D16 açısından iki belgede biçim farkı düşük önemli).

## Yeni kural soruları (yazara)

1. **D12 sınırı:** aynı sınıfın farklı yazımları (ARB: "anjiyotensin II (reseptör) antagonistleri"; NSAİİ: "non-steroid antienflamatuar" / "non steroidal anti-inflamatuar"; "aspirin" / "asetil salisilik asit"; "potasyum takviye ediciler" / "potasyum sağlayıcılar") D12 mi (tek satır) D16 mı (ayrı satır)? Cevap spironolakton_46b3 ve 7828'i tek biçime getirir.
2. **D14 kapsamı:** "PK değişikliği artış bildiriyor + 'in vivo test edilmemiştir/in vitro' " (vilazodon CYP2C8) D6 WARN mi, D14 istisnası mı? Aynı pasajda yalnız bir inhibitör sınıfı için "etki yok" varsa, genel cümledeki öteki sınıf (feksofenadin P-gp indükleyicileri) yazılır mı?

## Kapsam sınırları

- Tüm yeni/silinen interaction satırları ve bütün bands/lab alanları tarandı; D17 için tüm 25 metinde böbrek cümleleri regex'le tarandı (OCR bozuk metinlerde — levokloperastin, pirazinamid — gözle kısmi). Notların tamamı satır satır okunmadı; yalnız bands/measure/ilgili interactions notları ve indeks-ad uyumu otomatik denetlendi.
- §4.5 eksik-çift taraması yeniden yapılmadı (review 2 kapsamına bırakıldı); yalnız ikiz karşılaştırması ve tur 3 satırları. Alıntı birebirliği evidence_all'a güvenildi, ayrıca elle yalnız vilazodon/emicizumab/ibuprofen/spironolakton alıntıları okundu.
- hypersensitivity, indication, kub_date, pregnancy alanları yalnız ikiz karşılaştırması ve D8 için bakıldı. Körlük ihlali yok (`rules/kub/taslak`, `onayli` açılmadı); hiçbir dosya değiştirilmedi.
