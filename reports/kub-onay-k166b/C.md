# K166 b partisi ön-dolum onay kararları: C grubu (paket 34..49, 16 belge)

Karar ajanı: opus-karar-C (K148 yolu; K153, K162, K166). Kural kaynağı: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164; emsal `reports/kub-onay-k162/C.md`, `reports/kub-onay-k166a/{A,B,C}.md`.
Girdiler: `reports/kub-onay-k166b/review-C.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-5.md` (paket 34..41) ve `okuyucu-6.md` (paket 42..49).
Karar türleri: **ONAY** (değer kalır) · **DÜZELT** (kural ya da emsalle değişti) · **UÇ** (kurallar iki yönü de destekliyor; taslakta güvenli seçenek, yazara sorulur).
Her karar için KÜB metni (`sources/kub/txt/<id>.txt`) yeniden okundu.

## Ortak kararlar

1. **Zamanla nitelenmiş başlangıç yasağı (bosentan lab).** §4.3'te "başlangıç değerleri" diye verilen kontrendikasyon yalnız tedavi öncesi değere uygulanır. K156-4 ve K157-1'e göre zamanla daraltılmış yasak `WARN` gücündedir. Aynı aralıkta §4.4 tablosu da `WARN` veriyorsa tablo değişmeden kalır. K156-10 bu eşiği lab'e sokar ama ağır eylem vermez.
2. **Belge içi kaçış (fingolimod kortikosteroid).** Koşulsuz bir yasağı aynı belge aynı partner için başka bir cümlede açıkça yumuşatıyorsa ("kararı dikkatle değerlendirildikten sonra alınmalıdır", "kısa kür enfeksiyon oranını artırmamıştır"), bu bir kaçıştır ve satır `WARN` olur (K157-1). Kaçış, partnere açıkça adıyla verildiği için "ağır olan kalır" kuralını (K141-12) ezer. Kaçış verilmeyen kardeş sınıflar `CONTRAINDICATED` kalır.
3. **Adsız ya da bağlamsız grup adları** ("bu izoenzimler ile metabolize olan ilaçlar", "Anti-neoplastik", "immünosupresif") belgede aynen geçiyorsa yazılır, silinmez. Belgede aynen geçmeyen ad da kurulmaz (K142-16, K147-3; k166a B ortak (e) ve "bağlamsız ad için silme kuralı yok" emsali). Çözüm sınıf → etken tablosuna kalır, 9.10'da eşleşmeyen partner sayımına girer. k166b A.md ve B.md bu karar yazılırken yoktu. Tutarlılık k166a A/B/C ortak kararlarına göre sağlandı.
4. **`normal_max_mg_per_day` (K156-8 harfiyen).** "Maksimum / aşmamalı / geçmemelidir" ile verilen en yüksek erişkin değer yazılır. Partide bu kuralla yazılanlar: repaglinid 16, sunitinib 75, vildagliptin 100, tramadol 400, asetilsalisilik asit 4000. Açık maksimum yoksa K140-2 uygulanır: tek değer ya da aralığın üst ucu (leflunomid 20, progesteron 25, fingolimod 0,5); hesap gerekiyorsa ya da endikasyona göre değişiyorsa null kalır (bosentan, apremilast, metronidazol, traneksamik asit, levokarnitin, laktuloz, trimebutin). Yalnız çocuk için verilen üst sınır alınmaz (palonosetron 1500 mikrogram, levokarnitin 3 g). Gözlem fiili de öneri sayılmaz (bosentan "250 mg'a çıkarıldığında ... gözlenmiştir"). Bu partideki 16 belgede §4.2 ayrıca tarandı, sapma yok.

## repaglinid_14d9d6d8ebb88247

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[12] "selektif olmayan beta blokörler" | → **ONAY** | Ad s.4 sonu "selektif" / s.5 "olmayan beta blokörler..." olarak bölünüyor. Alıntı sayfa işaretini içeremez (kılavuz §3). Liste başlığı ("Aşağıda belirtilen maddeler ... artırabilir ve/veya uzatabilirler:", s.4) WARN'ı veriyor (K155-2, K156-7). Ad belgenin ifadesi (K142-16); k162 siklosporin emsalinde de bölünen alıntı kabul edildi. |
| 2 | review M2 | interactions[4]-[5] itrakonazol, ketokonazol | WARN → **ONAY** | Eylem s.4 "artırabilir ve/veya uzatabilirler" listesinden geliyor. s.5 PK pasajındaki "kan glukoz konsantrasyon profilleri %8’den daha az değişmiştir" yalnız o pasajdaki PK çiftini dışlar (K142-14, K156-5: "aynı pasajda"). Ayrı ve eylemli liste cümlesini geri almaz. |
| 3 | review M3 | interactions[33] metformin | WARN → **ONAY** | §4.4 s.4 "Repaglinidin metformin ile kombine kullanımında hipoglisemi riskinde artış söz konusudur." §4.4'teki ilaç-ilaç risk cümlesi WARN olur (K140-4, "etkisi artabilir → WARN"). §4.1'deki onaylı kombinasyon için kuralda bir istisna yok. |

## sunitinib-malat_128c32167b7616b0

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ3, review | bands[0] [null,60) | NO_ISSUE → **ONAY** | §4.2 s.2 "Orta-ciddi böbrek yetmezliği ... başlangıç doz ayarlaması gerekli değildir. Takip eden dozlar güvenlilik ve tolerabiliteye göre ayarlanmalıdır". Açık "doz ayarı gerekmez" ifadesi NO_ISSUE olur (K155-3, K143). K156-8 bantlarda titrasyon öncesi sınırı alır, yani başlangıç dozu bandın değeridir. Takip cümlesi bütün hastalara uygulanan genel titrasyondur (§4.2 genel doz modifikasyonu), böbreğe özgü bir kısıt değildir. "Dikkat" fiili yok. |

## vildagliptin_e7b85815f57a7b52

Review: bulgu yok. Okuyucu UÇ'u yok. Bant taraması: [null,50) DOSE_LIMIT 50, [50,null) NO_ISSUE; lab ALT/AST [3,null) CI; örtüşme yok.

## laktuloz_396e1689f8338073

Review: bulgu yok. Okuyucu UÇ'u yok. Bant yok, lab yok.

## leflunomid_2da31a0abcc02b80

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-5 UÇ1, review | lab[0] ALT [2,3) | DOSE_LIMIT 10 → **ONAY** | §4.2 s.2 "Normal sınırların 2-3 kat üzerinde ALT (SGPT) yükselmeleri için, dozun 20 mg’dan 10 mg’a indirilmesi düşünülebilir." Lab yapısı `Band` gibidir ve `DOSE_LIMIT`'e izin verir (kılavuz §4 lab). Günlük mg açıktır (günde bir kez 10 mg). P18 kural 6 (koşullu azaltım) K155-1 ile karara bağlandı. Genel ilke §6: sayı ve eylem açıksa bant yazılır. Aynı aralığa düşen "2 katının üzerinde yükselmeler devam ederse ... kesilmeli" süreklilik koşuluyla daraltılmış, yani K156-4'e göre WARN gücünde; ağır olan DOSE_LIMIT kalır (K37). [3,null) CI (D5). |
| 2 | okuyucu-5 UÇ2, review | interactions[3]-[10] antimalaryal ilaçlar ... diğer immünosupresif ajanlar | WARN → **ONAY** | §4.4 s.4: ilk cümle "yeterli çalışma yapılmamıştır" (D19 türü), ardından "Bu tip tedaviler aditif veya hatta sinerjistik toksisiteye neden olabileceğinden (örn. hepato- veya hematotoksisite)". Gerekçe yan cümlesi listeye "Bu tip tedaviler" diye gönderme yapıyor ve listelenen ilaçlarla birlikte kullanımda toksisite artışını açıkça bildiriyor. Bu bir eylemsiz risk bildirimidir ("etkisi artabilir → WARN", T3). WARN için K156-7'nin geri gönderme yönüne gerek kalmıyor. D19 yalnız PK değişikliği bildirmeyen cümleleri dışlar. |

## levokarnitin_139252d34f54edeb

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | bands[0] [null,30) alıntısı | WARN (alıntı §4.4 s.3) → **ONAY** | s.3 "T-KARNİT infüzyon çözeltisi, konjestif kalp yetmezliği, şiddetli böbrek yetmezliği olan hastalarda ... büyük dikkatle" cümlesi ürünün kendi formu (infüzyon/ampul) için dereceyi ("şiddetli") ve eylemi ("dikkatle") taşıyor. Fiil s.4'te bitiyor, sayfa kuralı uygulandı. Önerilen s.4 cümlesi ise "oral formülasyonların yüksek dozlarda uzun süreli kullanımı önerilmemektedir" diyor; başka bir formu nitelediği için ürünün bandını daha zayıf destekler. Eylem iki cümlede de WARN, değer değişmez. Liste maddesi bir hasta durumu (böbrek derecesi), "X kullanan hastalar" maddesi değil; K156-2 kapsamında değil. |

## metronidazol_4d0dbe06a2a584f5

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review M1 | interactions[0] Alkol | CONTRAINDICATED → **ONAY** | §4.5 s.5 "-Alkol (içecek veya yardımcı madde): ... Hastalar alkollü içecek veya alkol içeren tıbbi ürünler tüketmemelidir. Alkollü içecekler veya alkol içeren tıbbi ürünler vücuttan tamamen atılana kadar tekrar alınmamalıdır." Maddenin kendi fiili başlığın ("Önerilmeyen kombinasyonlar") WARN'ını geçersiz kılar (K155-2). Fiil koşulsuz yasaktır (K131) ve zaman penceresi yasağı uzatır (K157-1 → CI). Alkol, eylemiyle birlikte partner olur (K156-1). §4.4 s.4 "önerilmemektedir" daha hafif, ağır olan kalır (K141-12). Onaylı tabanda alkol için ilk CI satırı olur; bu fark kuraldan doğuyor, kural ihlali değil. |
| 2 | review M2 | interactions[1] "alkol içeren tıbbi ürünler" | CONTRAINDICATED → **ONAY** | Ad belgenin ifadesi (K142-16). "X içeren ilaçlar" partnerleri onaylı emsallerde ayrı satır olarak tutuldu (K153 kolekalsiferol "D vitamini içeren başka ilaçlar", k162 duloksetin "Duloksetin içeren ilaçlar"). Eylem aynı cümleden geliyor. |
| 3 | review M3 | conflicts[0] / pregnancy | → **ONAY** | §4.6 s.7 1. trimester kontrendike → CI (K133, K156-11). İzin veren cümle bir alan değeri değil, `conflicts` cümlesinde sayfasıyla anılıyor. Değer değişmez. |

## palonosetron_39065acc5ceabdff

Review: bulgu yok. Okuyucu UÇ'u yok. Bant yok; normal_max null (1500 mikrogram yalnız pediyatrik, ortak karar 4).

## progesteron_b19d568871fb0905

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ1, review | pregnancy | null → **ONAY** | §4.6 s.3-4'te sınırlayıcı hüküm yok, yalnız "sınırlı ve kesin olmayan veriler" var (fiil yok). Bu durumda `pregnancy` alanı null kalır (kılavuz §4 pregnancy, K140-8). §4.3 s.2'deki "Bilinen gecikmiş düşük veya ektopik gebelik" ve "Gebelik döneminde idiyopatik sarılık ... öyküsü" maddeleri gebeliğin kendisine değil, belirli bir patoloji ya da öyküye bağlı hasta koşullarıdır (K156-2 mantığı). K156-11 gebeliğin kendisine verilen en ağır hükmü ister. Ürün erken gebelikte luteal destek için endike (§4.2 "12. haftaya kadar"); CI yazılırsa endikasyonun kendisi yasaklı görünürdü. |

## tramadol_752904e742cef155

Review: bulgu yok. Okuyucu UÇ'u yok. Bant yok; normal_max 400 ("aşmamalıdır", K156-8).

## trimebutin_1a03cc1202b7f71c

Review: bulgu yok. Okuyucu UÇ'u yok. Bant yok, etkileşim yok ("Herhangi bir etkileşim bildirilmemiştir").

## bosentan_4f479e4ae227bec3

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | review I1, okuyucu-6 UÇ2 | lab[0]-[5] ALT/AST [3,5) WARN, [5,8) CI, [8,null) CI | → **ONAY** | Ortak karar 1. §4.3 s.3 "Normalin üst limitinden 3 kat daha fazla olan karaciğer aminotransferaz başlangıç değerleri" bir kontrendikasyon, ama "başlangıç" ile yalnız tedavi öncesine daraltılmış. K156-10 bu eşiği lab'e sokar; K156-4 ve K157-1'e göre zamanla daraltılmış yasak WARN gücündedir. §4.4 s.4 tablosu >3-≤5 için "azaltılmış dozda devam edilmesi veya ... durdurulmasına bireysel bazda karar verilmelidir" (sayısız doz → WARN) diyor. İki hüküm aynı eylemde birleşiyor, [3,5) WARN kalır (K141-11 örneğiyle de aynı). >5-≤8 "doğrulanması halinde tedavi durdurulmalı" ve >8 "Tedavi durdurulmalıdır ve yeniden ... başlanması düşünülmemelidir" → CI (D5; fiil "durdur", "ara ver" değil; yeniden başlama yalnız değerlendirme koşulu). Not güncellendi. |
| 2 | review M1 | interactions[5] "bu izoenzimler ile metabolize olan ilaçlar" | DOSE_LIMIT → **ONAY** | Ortak karar 3. §4.5 s.7 "Bu ürünlerin dozajı ... ayarlanmalıdır" → K155-1. Ad belgede aynen geçiyor. |
| 3 | review M2 | interactions[7]-[11] güçlü bir CYP3A4 inhibitörü, ketokonazol, itrakonazol, ritonavir, vorikonazol | WARN → **ONAY** | §4.5 s.7 "... DİAMOND ile birlikte kullanımı tavsiye edilmemektedir" → WARN; sınıf ve örnekler ayrı (K140-3). Ketokonazol başlığındaki "doz ayarı yapılması gerekli görülmemektedir" (s.9) DOSE_LIMIT'i dışlar ama ayrı eylem cümlesini geri almaz. Ağır olan kalır (K141-12). |
| 4 | okuyucu-6 UÇ3, review | interactions[1] glibenklamid | CONTRAINDICATED (alıntı s.8) → **ONAY** | §4.5 "Glibenklamid:" başlığı altında "Bu bağlamda, bu / kombinasyon kullanılmamalıdır" koşulsuz → CI (K131, K155-2). §4.4 s.6 "tavsiye edilmez" daha hafif (K141-12). Cümle s.7-s.8 arasında bölünüyor. Alıntı sayfa işaretini içeremediği için (kılavuz §3) eylemi taşıyan s.8 parçası alındı; partner adını başlık veriyor. K157-2 tek sayfalık parça içinde bir ad seçimi gerektirmiyor, sayfa kuralı biçimseldir. |
| 5 | okuyucu-6 UÇ4, review | interactions[14]-[17] CYP3A4 indükleyiciler, karbamazepin, fenobarbital, fenitoin | WARN → **ONAY** | §4.5 s.8 "... ait veri yoktur ama beraber kullanılmaları durumunda bosentana sistemik maruz kalmada azalmaya sebep olması beklenir. Klinik olarak anlamlı bir etki azalması göz ardı edilemez." D19 ve K142-14 PK değişikliği bildirmeyen ya da yalnız in vitro kalan cümleleri dışlar. Bu cümle ise yönü belli bir maruziyet azalması bildiriyor; çıkarım, aynı paragraftaki in vivo rifampisin bulgusuna dayanıyor ve klinik anlamlılık açıkça dışlanmıyor. Eylemsiz PK → WARN (K140-6). K164 flukonazol–amfoterisin B "klinik anlamı bilinmiyor → yazılmaz" emsalinin tersi. St. John's Wort bitkisel (K35). |

## fingolimod_2828947e87089267

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu-6 UÇ5, review M1 | interactions[2] kortikosteroidler | CONTRAINDICATED → **DÜZELT** | WARN (alıntı aynı, §4.5 s.14) | Ortak karar 2. §4.5 s.14 "Anti-neoplastik, immünosupresif (kortikosteroidler dahil) veya immün düzenleyici tedaviler ... eşzamanlı olarak kullanılmamalıdır." Ancak aynı belge kortikosteroid için kaçış veriyor: §4.4 s.11 "Kortikosteroidlerle eşzamanlı uzun süre tedavi kullanma kararı dikkatle değerlendirildikten sonra alınmalıdır." ve §4.5 s.14 "kısa bir kortikosteroid kürünün eşzamanlı olarak uygulanması, genel enfeksiyon oranını artırmamıştır." Belge eş kullanıma koşullu izin verdiği için yasak koşulsuz değildir → WARN (K157-1, K131: CI yalnız koşulsuz hükümdür). "Anti-neoplastik", "immünosupresif" ve "immün düzenleyici tedaviler" için kaçış yok, bunlar CI kalır. Sınıf ile üyesi ayrı partnerdir (K141-12). `conflicts` ve not güncellendi. |

Öteki alanlar review ile aynı: lab ALT/AST [3,5) WARN, [5,null) CI (bilirubin koşulu yasağı daraltıyor, K156-4); bradikardi yapan ilaçlar WARN ("ancak beklenen faydalar ... ağır bastığında" kaçışı, K157-1); "klaritsomisin" K158 gereği aynen kaldı (doğru yazım belgede yok); "Anti-neoplastik" ve "immünosupresif" adları ortak karar 3'e göre belgedeki gibi.

## traneksamik-asit_055a9b73fcf22724

| no | kaynak | alan | mevcut → karar | gerekçe |
|---|---|---|---|---|
| 1 | okuyucu-6 UÇ6, review | bands [null,15) / [15,31) / [31,76) WARN | → **ONAY** | §4.2 s.4 tablosu: CrCl "75-30 → 12 saat arayla 10 mg/kg", "30-15 → 24 saat arayla 10 mg/kg", "<15 → 48 saat arayla 10 mg/kg veya 24 saat arayla 5 mg/kg". Kılavuz §5'e göre aynı aralık için sayısal bant varsa sayısal bant esastır; sözel bant yalnız sayının olmadığı dereceyi doldurur (K143). Tablo [null,76) aralığını eksiksiz kaplıyor, §4.3 s.5 "şiddetli böbrek yetmezliğinde kontrendikedir" için boş aralık kalmıyor. Birebir emsal K149-1 (spironolakton: sayısal bant önce, sözel kontrendikasyon notta). Doz mg/kg ve aralıkla verildiği için günlük mg yok → WARN (kılavuz §4 bands). Ortak uç 30 eşit eylemde düşük işlevli banda yazıldı (K133, K140-7). K37 iki sözel ifade için yazılıdır, sayısal-sözel çatışmaya uygulanmaz. Çelişki `conflicts`'ta. |
| 2 | review M1 | interactions[0] "Hormonal doğum kontrolü" (kaynak §4.6 s.8) | CONTRAINDICATED → **ONAY** | §4.6 s.8 "Hormonal doğum kontrolü kullanan kadınlarda traneksamik asit kullanımı tromboemboli riskini arttırdığından kombine kullanım kontrendikedir." Cümle koşulsuz bir ilaç-ilaç kontrendikasyonu ("kombine kullanım"). Hasta grubu listesi ya da başka hasta koşuluna bağlı değil (K156-2 dışı). Kılavuzun bölüm kuralı (K140-4) çifti §4.5'in dışına genişletir. §4.5 dışından alınan ilaç-ilaç satırları onaylı tabanda zaten var (§4.2 kaynaklı propofol, empagliflozin, sitagliptin, kaspofungin; bu partide vildagliptin sülfonilüre). §4.6 kaynaklı ilk satır olarak not düşüldü; kılavuz bölüm listesine §4.6'nın açıkça eklenmesi yazarın işidir (aşağıda). |
| 3 | okuyucu-6 UÇ7, review | interactions[0]-[1] Hormonal doğum kontrolü CI / oral kontraseptif WARN | → **ONAY** | Sınıf ile üyesi ayrı partnerdir, ikisi de kalır (K141-12). Üyenin kendi §4.4 s.7 hükmü var ("dikkatle uygulanmalıdır" → WARN). Üyenin sınıfın eylemini devralmasını öngören bir kural yok. Ad çözümlemede ürün sınıf satırıyla da eşleşirse ağır eylem K37 ile zaten kazanır. |

## apremilast_325f39ac9a6b0c21

Review: bulgu yok. Okuyucu UÇ'u yok. Bant taraması: [null,30) DOSE_LIMIT 30, [30,90) NO_ISSUE; örtüşme yok. normal_max null ("günde iki kez 30 mg" hesap ister, K140-2).

## aseti-lsali-si-li-k-asi-t_6811425989a5181d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review M1 | kök `source` | "KÜB §4.5, s.3" → **DÜZELT** | "KÜB §4.2, s.1" | Kılavuz §4 `source`: "böbrek eşiğinin ana bölümü ve sayfası"; böbrek bandı yoksa en çok alanın çıktığı bölüm yazılır. Bu belgede bant var: [null,30) CI, §4.2 s.1 "Şiddetli karaciğer veya böbrek yetmezliği olan hastalarda OPON 500 mg tablet kontrendikedir." Kanıt istemeyen alan, `field_sources` değişmedi. |
| 2 | review | interactions[0] metotreksat | WARN → **ONAY** | — | §4.3 s.2 "15 mg/hafta veya daha yüksek dozda metotreksat ile kombine kullanım" ve §4.5 "Kontrendike etkileşimler" başlığı. Yasak dozla daraltılmış; K157-1 doz koşulunu açıkça WARN tarafında sayar (K153 rosuvastatin "40 mg dozu" emsali). Düşük doz "Kullanım önlemleri gerektiren kombinasyonlar" altında, aynı partner tek satır (K141-12). Bilinen sonuç: araç doz bilgisi taşımadığından yüksek dozda da WARN verir. |

## Bant örtüşme taraması (16 belge)

`bands` ve ölçü başına `lab` aralıkları sıralanıp komşu çiftlerde `upper > lower`, açık uçlu örtüşme ve `lower >= upper` arandı. 16/16 temiz (lab kuralı olan belgeler: vildagliptin, leflunomid, bosentan, fingolimod).

## Doğrulama

16 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166b/_packets.json` çıkış 0 verdi. Her belgede şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| repaglinid | 3 | 0 | 0 |
| sunitinib malat | 1 | 0 | 0 |
| vildagliptin | 0 | 0 | 0 |
| laktuloz | 0 | 0 | 0 |
| leflunomid | 2 | 0 | 0 |
| levokarnitin | 1 | 0 | 0 |
| metronidazol | 3 | 0 | 0 |
| palonosetron | 0 | 0 | 0 |
| progesteron | 1 | 0 | 0 |
| tramadol | 0 | 0 | 0 |
| trimebutin | 0 | 0 | 0 |
| bosentan | 5 | 0 | 0 |
| fingolimod | 0 | 1 | 0 |
| traneksamik asit | 3 | 0 | 0 |
| apremilast | 0 | 0 | 0 |
| asetilsalisilik asit | 1 | 1 | 0 |
| **toplam** | **20** | **2** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k166b/`): `fingolimod_2828947e87089267.json` + `.notes.json` (kortikosteroidler WARN, conflicts), `aseti-lsali-si-li-k-asi-t_6811425989a5181d.json` (kök source), `bosentan_4f479e4ae227bec3.notes.json` (yalnız lab[0] notu, değer değişmedi).

## Yazara giden uç durum

Yok. Kurallarla çözülemeyen madde kalmadı.

Yazarın bilgisine (karar gerektirmez, kural metni boşluğu):
- Traneksamik asit "Hormonal doğum kontrolü" CI satırı §4.6'dan alındı. Kılavuzun bölüm cümlesi (§4 interactions "Bölüm") yalnız §4.3/§4.4'ü sayıyor. §4.6'daki koşulsuz ilaç-ilaç kontrendikasyonunun da alınacağı bir cümleyle eklenebilir.
- Metronidazol alkol satırı, onaylı tabandaki ilk alkol CI satırı (K155-2 madde fiili + K157-1 zaman penceresi).
