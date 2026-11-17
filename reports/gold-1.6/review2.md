# Sonnet review 2 (tur 2 değişiklikleri) — 2026-11-17

Genel: D1, D2, D7, D8 doğru ve tutarlı. Turda eklenen sayısal değerler alıntıdan okunuyor (tamsulosin 0,4 §2'den, notlu). Sorunlar D3/D4/D6 etkileşimlerinde ve D5'in "başlangıç koşulu" yorumunda. Aynı etkenin iki belgesinde (ibuprofen, spironolakton, gabapentin ×2) metinle açıklanamayan değer farkı yok.

## Belge bulguları (tur 3 düzeltme listesi)

| # | Belge · alan | Bulgu | Önerilen | Güven | Mevcut karar |
|---|---|---|---|---|---|
| 1 | gentamisin · interactions | §4.4 s.5 "Peristaltizmi inhibe eden ilaçlar kullanılmamalıdır" alınmamış; not "4.5'te yok" diyor | ekle: "peristaltizmi inhibe eden ilaçlar", CONTRAINDICATED, §4.4 s.5; notu sil | KESİN | D4 |
| 2 | vilazodon · int[33] mefenitoin | %11 artış; aynı başlık "klinik olarak önemli değişiklik beklenmez" | sil | OLASI | D6 istisnası |
| 2b | vilazodon · int[29] "CYP3A4 indükleyicileri" | int[25] "güçlü CYP3A4 indükleyicileri" ile yinelenen; "değerlendirilmemiştir" | sil | OLASI | D12 |
| 2c | vilazodon · int[32] CYP2C8, int[34] plazma proteini | D6 sınırında ("artışa yol açabilir", "değerlendirilmemiştir") | yazar kararı | OLASI düşük | yeni soru |
| 3 | feksofenadin · int[0] P-gp inh., [2] eritromisin, [3] ketokonazol | 2-3 kat artış ama "QT etkisi yok, istenmeyen olay artışı yok"; tamsulosin/paroksetin "klinik önem yok" yazılmamış | yazar kararı (tutarsızlık 3) | OLASI | yeni soru |
| 4 | pemetrekset · lab[0..3] | kür öncesi koşul (ertele), "durdur" değil; [1,5,∞) sınırı 1,5'i de kapsıyor | sil, not | OLASI | yeni soru (tutarsızlık 5) |
| 5 | alendronat · int[4] kortikosteroidler, [5] anjiyogenez inh.; gefitinib · int[20] steroidler, [21] NSAİİ | risk faktörü listesi | sil | OLASI | **D10: sil** |
| 5b | alendronat · int[3] glukokortikoidler vs [4] kortikosteroidler | yineleme | [4] D10 ile zaten siliniyor | | D10 |
| 6 | filgrastim · int[3-5] melfalan/karmustin/karboplatin | önceki kullanım; sonraki cümle birlikte uygulama etkili diyor | sil | OLASI | D10 benzeri |
| 6b | filgrastim · int[7] miyelosupresif ilaçlar | alıntıda "miyelosupresif" yok | alıntıya önceki cümleyi ekle ("Tek başına LEUKOPLUS® ile tedavi, miyelosupresif ilaçlara bağlı trombositopeni ve anemiyi düzeltmez.") | KESİN | — |
| 7 | ibuprofen_a846 · int[22], ibuprofen_466a · int[21] kolestiramin | alıntıda "kolestiramin" yok | alıntıyı aynı sayfadan genişlet (a846 s.12, 466a s.10), betikle denetle | KESİN | — |
| 8 | spironolakton_46b3 · int[12]/[31] aldosteron blokörleri ×2; NSAİİ [5]/[32]; ARB [11]/[30]; potasyum [13]/[29]/[33] | yineleme | tek satır, ağır eylem | KESİN | **D12** |
| 9 | spironolakton ×2 · eplerenon | alıntıda eylem sözcüğü yok (§4.3 madde başlığından CONTRAINDICATED; biçim bozuk) | yazar kabul edebilir | OLASI düşük | onayda bak |
| 10 | emicizumab · int[8] bypass edici ajanlar | yalnız başlama zamanlaması; aPCC/rFVIIa satırları kapsıyor | silinebilir; int[3] anti-fibrinolitik yazar onayı | OLASI düşük | onayda bak |
| 11 | silodosin · int[7], [8] | partner adı KÜB'de aynen geçmiyor | yazar onayı | OLASI düşük | onayda bak |
| 12 | vilazodon · int[19-21] itrakonazol/klaritromisin/vorikonazol | alıntı eylemi içermiyor ("aşmamalıdır" s.9) | s.11 "…dozu 20 mg'a düşürülmelidir." cümlesine bağla | OLASI | — |

## Yeni kural soruları (yazara)

1. **D3 alt sınıf adları:** örnek listesindeki alt sınıflar (SSRI, SNRI, TCA, triptan, barbitürat, proteaz inhibitörü, opioid) ayrı partner mi? Şu an karışık: venlafaksin SSRI/SNRI/triptan/fentanil analogları, silodosin barbitüratlar almış; vilazodon, siklobenzaprin, gefitinib almamış. "Hayır" → venlafaksin [2],[3],[4], silodosin [11] silinir; "evet" → vilazodon, siklobenzaprin, gefitinib'e eklenir.
2. **D6 "klinik etki yok" kapsamı:** aynı pasaj "QT etkisi yok / istenmeyen olay artışı yok / klinik önem yok" diyorsa PK satırı yazılmaz mı? (feksofenadin ×3, vilazodon mefenitoin, CYP2C8, plazma proteini)
3. **D5 başlangıç koşulu:** kür öncesi / başlangıç eşikleri (ertele, ara ver) lab'e yazılmaz, yalnız not mu? (pemetrekset lab ×4; spironolakton RALES ve pembrolizumab dışlama zaten yazılmadı)
4. **Partner adı kanonik biçim:** belge içi ve belgeler arası yazım farkları (ACE/ADE inhibitörleri, "anjiyotensin II (reseptör) antagonistleri", beta bloker/blokör, COX-2 seçici/selektif, kinolon antibiyotikleri/türevleri, antihipertansifler/ajanlar/ilaçlar) tek biçime mi çevrilsin, yoksa belgenin ifadesi mi kalsın? (Kılavuz "belgenin kendi ifadesiyle" diyor; sınıf → etken tablosu takma adlarla eşler, K138.)

## Kapsam sınırları (review'un kendisi)

§4.5 eksik çift taraması yalnız gentamisin, vilazodon, feksofenadin, gefitinib (kısmen), venlafaksin (kısmen), tamsulosin, pirazinamid, spironolakton ×2, emicizumab, filgrastim, ibuprofen kolestiramin'de; skopolamin, konestat, levokloperastin, risdiplam, silodosin, pemetrekset, alendronat, siklobenzaprin §4.5 eksik-çift taranmadı. Pemetrekset'te "sisplatin ile kombine … şiddetli dehidrasyon" ve "diğer kemoterapötik ajanlarla … ciddi böbrek bozuklukları" atlanmış olabilir (düşük güven). Alıntı sayfa birebirliği yalnız örneklerde. Körlük ihlali yok.
