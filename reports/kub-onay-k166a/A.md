# K166a ön-dolum onay kararları: A grubu (paket 0..16, 17 belge)

Karar ajanı: opus-karar-A (K148 yolu; K153, K162, K166). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164; emsal `reports/kub-onay-k162/A.md`.
Girdiler: `review-A.md` (sonnet inceleme), okuyucu UÇ kayıtları `okuyucu-1.md` (paket 0..8, UÇ 1-9) ve `okuyucu-2.md` (paket 9..16, UÇ 1, 3-6; UÇ 2 famotidin paket 17, kapsam dışı).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı) · **DÜŞÜR** (mükerrer, taslak silinir).
Her madde için KÜB metni (`text_path`) okundu.

## Belgeler arası ortak kararlar

- **(A) Etkileşim kaynağı §4.3-§4.5'tir; §4.2 ve §4.7 etkileşim satırı üretmez.** Kılavuz §4 interactions "§4.5'ten çıkarılan çiftler" der, K140-4 yalnız §4.3/§4.4'ü ekler. Emsaller: K153 B rosuvastatin/tikagrelor, K162 A no 24 sildenafil ("§4.2'yi saymaz"), K162 B karboplatin. Onaylı tabandaki 102 belgede §4.2 ya da §4.7 kaynaklı etkileşim yok. Aynı pasajdaki doz tablosu ya da araç kullanma cümlesi nota düşer. Uygulandığı yerler: dasatinib sınıf satırı (no 2), takrolimus alkol (no 5). Paralel B ve C kararları aynı ilkeyi bağımsız uyguladı (empagliflozin sülfonilüre/insülin, propofol intravenöz lipid). Aynı desen K166b taslaklarında da var: vildagliptin, sitagliptin, sunitinib, kaspofungin.
- **(B) `normal_max_mg_per_day`: K156-8 harfiyen uygulandı.** "maksimum / aşmamalı / en fazla" ile verilmiş açık bir maksimum varsa en yüksek erişkin değer yazılır, endikasyon ya da süre koşulu nota gider: atomoksetin 100, meloksikam 15, venlafaksin 375 (MDD; YAB/sosyal fobi/panik 225 notta), apiksaban 20 (DVT/PE ilk 7 gün notta). Pioglitazon 45 ("45 mg’a kadar artırılabilir") her iki okumada da aynı. Açık maksimum yoksa K140-2 uygulanır: tek değer ya da aralığın üst ucu (betahistin 48, mirtazapin 45); hesap gerekiyorsa null (butamirat, levodropropizin, oseltamivir). Endikasyona göre farklı, mg/kg ya da mg/m2 olan doz da null kalır (dasatinib, takrolimus, entekavir, lenalidomid, azitromisin, gemsitabin, okzaliplatin). 17 değerin hepsi bu kurala uyuyor, hiçbiri değişmedi.
- **(C) Endikasyona göre farklı doz taşıyan bantlarda WARN'ın dayanağı K164 değil.** Dayanak, kılavuz §4 bands kuralıdır ("sayı belgede günlük mg olarak yoksa o bandı DOSE_LIMIT yapma, WARN yap") ve K162 C no 2 enoksaparin emsalidir. K164 bu konuyu içermiyor. Yalnız not metni düzeltildi: oseltamivir, entekavir, lenalidomid, apiksaban.
- **(D) Kuramsal ya da çalışılmamış etkileşim, eylem fiili yoksa yazılmaz.** "Teorik olarak ... bildirilmemiştir" ya da "azaltabilir ... bu konuda yapılmış bir çalışma yoktur" cümleleri gözlenmiş PK bildirimi değildir. Dayanak D19/K146 ve K164 genel ilkesidir (klinik dışı bulgu ancak açık eylem fiiliyle yazılır; flukonazol-amfoterisin B emsali). Eylem fiili varsa satır kalır, ör. azitromisin "Teorik olarak ergotizm olasılığı ... önerilmez" WARN. Uygulandığı yerler: betahistin antihistaminikler (no 9), okzaliplatin nefrotoksik ilaçlar (no 28). Gözlenmiş PK değişikliği ise "klinik önemi açık değil" dense de K140-6 ile WARN kalır (azitromisin zidovudin, no 22).
- **(E) Belgenin kendisinin adlandırdığı sınıf üyesi sınıfın eylemini alır (K140-3, K141-12).** "Güçlü bir CYP3A4 inhibitörü olan ketokonazol" ya da "CYP3A4 indükleyicileri olan karbamazepin ve fenitoin" gibi bir kalıpta, üyenin kendi cümlesi eylemsiz PK ise sınıfın eylemi geçer (K162 A no 34 terbinafin emsali). Sınıfı etkene biz açmayız (K35); üyeliği belgenin cümlesi kurar. Mirtazapin (no 26) bu ilkeyle düzeltildi. Dasatinib örnekleri (no 1) de aynı ilkeyle sınıfla birlikte WARN.

## Review A Important 1-7: açık kararlar

| # | belge · alan | review önerisi | karar |
|---|---|---|---|
| I-1 | dasatinib · interactions[1]-[6] | WARN → DOSE_LIMIT | **ONAY** (bulgu reddedildi; sınıf satırı ortak karar (A) ile WARN'a indi, no 1-2) |
| I-2 | betahistin · antihistaminikler | yazma | **DÜZELT** silindi (no 9) |
| I-3 | meloksikam · bands[0] [null,26) CI | WARN | **UÇ** (yer tutucu WARN, no 17) |
| I-4 | venlafaksin · mükerrer kayıt | paketten çıkar / birleştir | **ONAY: sakla, DÜŞÜR değil** (no 19) |
| I-5 | azitromisin · antasit CI | WARN | **DÜZELT** WARN (no 21) |
| I-6 | mirtazapin · ketokonazol, fenitoin | DOSE_LIMIT | **DÜZELT** DOSE_LIMIT, ayrıca `CYP3A4 indükleyicileri` (no 26) |
| I-7 | okzaliplatin · 5-fluorourasil | yazma | **ONAY** WARN kalır (bulgu reddedildi, no 27) |

## dasatinib_8e277d1142e3edff

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review I-1, okuyucu-1 UÇ-9 | interactions[1]-[6] ketokonazol, itrakonazol, eritromisin, klaritromisin, ritonavir, telitromisin | WARN → **ONAY** | — | s.7 §4.4 "Dasatinibin CYP3A4’ü kuvvetle inhibe eden tıbbi ürünler veya maddeler (örn., ketokonazol, ...) ... Bu yüzden, SPRYTİNİB alan hastalarda güçlü bir CYP3A4 inhibitörünün eşzamanlı uygulaması önerilmez". §4.5 s.11'de de aynı "önerilmez". Örnekler sınıfla aynı eylemi alır (K140-3). Sınıfın §4.3-4.5'teki eylemi WARN; DOSE_LIMIT yalnız §4.2'den geliyordu (no 2). |
| 2 | ortak karar (A) | interactions[0] Güçlü CYP3A4 inhibitörleri | DOSE_LIMIT (§4.2 s.6) → **DÜZELT** | WARN, KÜB §4.4, s.7, alıntı üyelerle aynı (s.7 iki cümle) | §4.2 s.6 "kullanılması gerekiyorsa, dozun aşağıdaki şekilde azaltılması düşünülmelidir: Günlük 140 mg ... 40 mg" doz bölümüdür, etkileşim kaynağı değildir. Not güncellendi. Ad "Güçlü CYP3A4 inhibitörleri" belgedeki s.6 yazımıdır; eylem cümlesi aynı sınıfın tekil çekimini taşır (K142-16). |

## takrolimus_3c9ef3b23537fa49

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 3 | review Minor | interactions[57] omeprazole | → **ONAY** | — | Belgede tek yazım s.13 "omeprazole, HCV". "omeprazol" hiç geçmiyor. K158'e göre doğrusu belgede yoksa belgedeki ad kalır. |
| 4 | okuyucu-1 UÇ-7 | pregnancy WARN | → **ONAY** | — | s.17 "Daha güvenli bir alternatif olmadığında ve beklenen fayda fetüs üzerindeki potansiyel riski haklı çıkardığında takrolimus kullanımı gebe kadınlarda düşünülebilir." Bu, K133 listesindeki "yarar riski mazur gösterirse" türünden koşullu izindir, yani WARN. K140-8 yalnız koşulsuz izin cümlesini null yapar. |
| 5 | okuyucu-1 UÇ-8 | interactions[125] alkol (§4.7 s.18) | WARN → **DÜZELT** | silindi (son öğe, yeniden numaralandırma yok) | s.18 §4.7 "PROGRAF alkol ile birlikte alındığında bu etkiler güçlenebilir." Ortak karar (A): §4.7 etkileşim kaynağı değil. K156-1 alkolü partner sayar ama bölüm kapsamını genişletmez. Not eklendi. |

## atomoksetin_2e088168305c1a7a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 6 | review Minor | interactions[8]-[9] salbutamol, beta2 adrenoseptör agonistleri | DOSE_LIMIT → **DÜZELT** | WARN ×2 (alıntı aynı, s.8) | Ana yönerge izlem/dikkat: s.8 "dikkatle uygulanmalıdır", "kalp atımı ve kan basıncının izlenmesine dikkat edilmeli". Doz cümlesi belirli bir klinik olaya bağlı: "kalp hızında veya kan basıncında anlamlı yükselmeler olması durumunda ... doz ayarlaması yapılabilir". K156-3 ve K162 A no 3 flukonazol-statin emsali geçerli (CK/miyopati koşuluna bağlı doz → WARN). Genel bir "gerekirse" koşulu olmadığından K153 metformin OKT emsali uygulanmaz. Not güncellendi. |
| 7 | okuyucu-1 UÇ-3 | bands (yok) | → **ONAY** | — | s.3 "... son dönem böbrek hastalığı veya daha hafif düzeyde böbrek yetmezliği bulunan DEHB hastalarında normal doz rejimi kullanılarak uygulanabilir". Bu "olağan doz" kalıbıdır, açık "doz ayarı gerekmez" değildir. K155-3'e göre NO_ISSUE bandı yazılmaz. |
| 8 | okuyucu-1 UÇ-4 | interactions[39]-[42] serotonerjik grup WARN | → **ONAY** | — | s.7 "Serotonin sendromundan şüpheleniliyorsa ... doz azaltımı veya tedavinin kesilmesi düşünülmelidir" sendrom koşuluna bağlı ve partnersiz. Çiftin ana yönergesi s.9 "dikkatli kullanılmalıdır" (K156-3). |

## betahistin_171e2b9c7ac9ff24

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 9 | review I-2, okuyucu-1 UÇ-1 | interactions[3] antihistaminikler | WARN → **DÜZELT** | silindi (salbutamol [4] → [3]; alan ve not yolları yeniden numaralandı) | s.3 "betahistin ile antihistaminiklerin etkileşimi teorik olarak bu ilaçların etkililiğini değiştirebilir" + "Teorik olarak ... bir antagonizma beklenebilse de bu tür bir etkileşim bildirilmemiştir". Yalnız kuramsal, gözlenmemiş, eylem fiili yok: ortak karar (D). K140-6 gözlenmiş PK bildirimi içindir. Not eklendi. |
| 10 | review Minor | interactions[3] (eski [4]) salbutamol WARN | → **ONAY** | — | s.3 "salbutamol ile etkisinin artışına ilişkin bir diğer olgu raporu bulunmaktadır". Klinik olgu, yönü belli (etki artışı); T3 "etkisi artabilir" → WARN (K140-6). |
| 11 | okuyucu-1 UÇ-2 | etanol / dapson / pirimetamin (yazılmadı) | → **ONAY** | — | s.3 "... etanol ve dapson ile beraber pirimetamin içeren bir bileşik ile etkileşimine ilişkin bir olgu raporu". Tek bir bileşik üründür, etkinin yönü ve eylem yok, PK ya da advers olay bildirmiyor (D19, K142-14). Alkollü içecek bağlamı olmadığından K156-1 uygulanmaz. |

## entekavir_c8ca69e7e7eebc9d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 12 | review Minor | interactions[0]-[1] iki renal sınıf | → **ONAY** | — | s.7 "böbrek fonksiyonunu azaltan veya aktif tübüler sekresyon için rekabete giren tıbbi ürünler" ile "renal yoldan atılan ya da renal fonksiyonu etkileyen ilaçlar" farklı kümelerdir (tübüler sekresyon rekabeti ≠ renal atılım), eş ad değildir. K156-6 uygulanmaz; ikisi de WARN, çelişki yok. |
| 13 | ortak karar (C) | bands notu | → **DÜZELT** (yalnız not) | atıf "K164" → "§4 bands: günlük mg yoksa WARN; K162 C no 2 emsali" | Değer değişmedi. |

## lenalidomid_1633f750e6c4a1ce

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 14 | review Minor | bands[2] [50,60) WARN | → **ONAY** | — | s.15 FL tablosu "Orta derecede böbrek bozukluğunda (30 ≤ KlKR <60 mL/dakika) Günde bir defa 10 mg". 50-60 aralığında sayısal bant yalnız FL'de var; §5 öncelik kuralına göre sayısal bant esastır. MM/MDS/MHL için bu aralıkta ayar yok, yani aynı aralıkta endikasyona göre farklı hüküm var. Tek günlük mg bütün hastalara uymadığı için WARN (§4 bands). Sözel "hafif" [60,90) NO_ISSUE bu aralığa girmez. |
| 15 | review Minor | interactions[3]-[4] kombine oral kontraseptif haplar, oral kontraseptifler | → **ONAY** | — | Alt sınıf ile üst sınıf farklı partnerdir (K141-12), eş ad değildir (K156-6). Kaynaklar da farklı: §4.4 s.19 VTE "önerilmemektedir", §4.5 s.31 etkililik. İkisi de WARN. |
| 16 | ortak karar (C) | bands notu | → **DÜZELT** (yalnız not) | atıf düzeltildi | Değer değişmedi. |

## meloksi-kam_87e512ba37789748

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 17 | review I-3, okuyucu-1 UÇ-5 | bands[0] [null,26) | CONTRAINDICATED → **UÇ** (yer tutucu WARN) | `bands[0]` action WARN (sınır ve alıntı aynı) | Aşağıdaki UÇ listesine bakın. Not güncellendi. |
| 18 | okuyucu-1 UÇ-6 | interactions[36] digoksin WARN | → **ONAY** | — | s.11 "Simetidin, digoksin ve antasitlerin eş zamanlı kullanımı ile klinik olarak ilişkili herhangi bir farmakokinetik ilaç etkileşmesi tayin edilmemiştir, ancak serum digoksin seviyelerinde artış görülebilir." "ancak" digoksini genel "klinik ilişki yok" hükmünün dışına çıkarır. Kalan şey eylemsiz bir PK artışıdır ve K140-6'ya göre WARN olur. Simetidin ve antasitler genel hükümde kaldığı için yazılmadı (K142-14). |

## pioglitazon_089b91ad8cd99fcf

Review bulgu yok, okuyucu UÇ'u yok. `normal_max_mg_per_day` 45 ortak karar (B) ile uyumlu. Karar maddesi yok.

## venlafaksin_36e6a4d2673d44df

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 19 | review I-4, koordinatör özel (1) | belge / active_ingredient (onaylı `venlafaksine.json` ile mükerrer mi) | → **ONAY: saklandı (DÜŞÜR değil)** | yalnız `active_ingredient` notuna karar eklendi | Gerçek mükerrer değil. (i) Kapsam kökleri ayrı: `VENLAFAKSIN` (scope rank 88, 30 ürün, ATC N06AX16) ve `VENLAFAKSINE` (rank 1039, 2 ürün, ATC yok). (ii) K8 esas belgeleri farklı (`primary.json`): bu belge 36e6a4d2673d44df (ABDİ, SULİNEX XR 225 mg uzatılmış salımlı tablet, 2025-12-29); onaylı kayıt 2af1ea7ca1e2472e (EGİS, VENEGİS XR 37,5 mg uzatılmış salımlı sert kapsül, 2014-07-25). (iii) `data/drug_identity.json` ürünleri `venlafaksin` / `venlafaksin hcl` etkenine çözüyor; `venlafaksine` adına çözülen ürün yok. Onaylı kayıt bu kökün 30 ürününü karşılamıyor, bu taslak düşerse kök RULE_MISSING kalır. K154'e göre kökün kuralı kendi esas KÜB'ünden gelir. Aynı molekül için iki kaydın birleştirilmesi ya da onaylı kaydın yeniden anahtarlanması koordinatör/yazar kararıdır. İki belge arasındaki değer farkları (normal_max 375 / null, bant eşikleri) firmalar arası K8 çelişkisidir, `conflicts.json`'a aittir. |
| 20 | review Minor | interactions[2]-[3] moklobemid, geri dönüşümlü ve seçici MAO inhibitörü WARN | → **ONAY** | — | s.9 "venlafaksinin moklobemid gibi bir geri dönüşümlü ve seçici MAO inhibitörüyle birlikte kullanılması önerilmez" alt sınıfa özgü hükümdür. Sınıf (`Monoamin oksidaz inhibitörleri` CI, §4.3 s.4) ile alt sınıf/üye ayrı partnerdir (K141-12). Belge alt sınıf için açıkça daha hafif hüküm veriyor; sınıfın CI'si üyeye taşınmaz, çünkü üyenin kendi eylem cümlesi var (K155-2 mantığı). |

## azitromisin-dihidrat_f70d5232c08cc113

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 21 | review I-5 | interactions[3] antasit | CONTRAINDICATED → **DÜZELT** | WARN (alıntı aynı, s.5) | s.5 "Hem azitromisin hem de antasit alan hastalarda, ilaçlar beraber kullanılmamalıdır." Cümlenin öznesi iki ilacı birlikte alan hastadır. Bu yüzden yasak birlikte tedaviyi değil aynı anda alımı hedefler; aksi okuma kendi öznesiyle çelişir. Zaman niteliği cümlenin kendisinden gelir ve K156-4'e göre WARN olur. K157-1'in CI dalı (zaman penceresi yasağı uzatıyor) uygulanmaz. Aynı pasajda "toplam biyoyararlanım üzerine bir etki görülmemiştir" (yalnız Cmaks %25 düşük). Dasatinib antasit "2 saat" satırıyla tutarlı. Not güncellendi. |
| 22 | review Minor, okuyucu-2 UÇ-4 | interactions[7] Zidovudin WARN | → **ONAY** | — | s.5 "... fosforlanmış zidovudin konsantrasyonlarını arttırmıştır. Bu sonucun klinik önemi açık olmamakla beraber, hastalar için faydalı olabilir." İnsanda gözlenmiş PK değişikliği var. "Klinik önemi açık değil", K142-14/K156-5 dışlamalarından ("klinik önem yok / ihtimali yok") değildir. K140-6'ya göre WARN. K164 flukonazol-amfoterisin B yalnız hayvan verisiydi (D19). |

## butamirat_d626a44e24b1937d

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 23 | review Minor | interactions[1]-[2] güçlü enzim inhibitörleri, terapötik indeksi dar olan tıbbi ürünler CI | → **ONAY** | — | s.3 "butamirat güçlü enzim inhibitörleriyle birlikte kullanılmamalıdır" ve "terapötik indeksi dar olan tıbbi ürünler ... butamirat ile birlikte kullanılmamalıdır" koşulsuzdur (K131). "araştırılmamıştır / bilgi yoktur" gerekçedir, eylemi değiştirmez (K162 A no 15 tadalafil emsali). Sınıfın etkene eşlenebilmesi K138 sınıf tablosunun işidir, okuma kararı değildir. |

## levodropropizin_9cdb1cf581485b6e

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 24 | okuyucu-2 UÇ-1 | hypersensitivity[0] levodropropizin | → **ONAY** | — | s.2 §4.3 "İlaca karşı bilinen veya şüphelenilen aşırı duyarlılık vakalarında ... kontrendikedir." "İlaca" ürünün kendisidir ve etkin maddesini zorunlu olarak kapsar. K140-1'in amacı (etken adı geçmeyen §4.3 aşırı duyarlılık cümlesinde etkenin yazılması) aynen geçerli; onaylı imatinib "Aktif maddeye" de aynı genişlemeyle yazıldı. Yalnız yardımcı maddelere işaret eden "bileşenlerinden herhangi birine" kalıbı bu değildir. |

## gemsitabin_2341ef772ddbf7bf

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 25 | review Minor | interactions[0] kemoterapötikler WARN | → **ONAY** | — | s.5 "diğer kemoterapötiklerle birlikte uygulandığında kümülatif kemik iliği supresyonu riski göz önünde bulundurulmalıdır." "göz önünde bulundurulmalıdır" eylem fiilidir (K162 A no 2 sefazolin emsali), hasta koşuluna bağlı değildir (K156-2 uygulanmaz). Belgenin sınıf adı aynen kalır (K35). |

## mirtazapin_b5495d44c24e45a9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 26 | review I-6, okuyucu-2 UÇ-3 | interactions[19] CYP3A4 indükleyicileri, [20] fenitoin, [24] ketokonazol | WARN → **DÜZELT** | DOSE_LIMIT ×3 (alıntılar kendi PK cümleleri, s.6) | s.6 "CYP3A4 indükleyicileri olan karbamazepin ve fenitoin ile mirtazapin klerensi yaklaşık iki kat artar ... Karbamazepin ya da diğer hepatik metabolizma indükleyicileri (rifampisin gibi) mirtazapin tedavisine eklendiğinde, mirtazapin dozunun artırılması gerekebilir. Bu ilaçlar ile tedavi kesildiğinde, mirtazapin dozunun azaltılması gerekebilir." Aynı paragrafta "diğer" ve "bu ilaçlar" önceki cümlenin indükleyicilerine döner. Ketokonazol için s.6 "Güçlü bir CYP3A4 inhibitörü olan ketokonazol ..." ve doz cümlesi "güçlü CYP3A4 inhibitörleri, HIV proteaz inhibitörleri, azol antifungaller ... doz azaltılmalıdır" geçerli. Ortak karar (E): üyeliği belge kuruyor, eylemsiz PK satırında sınıfın ağır eylemi kalır (K140-3, K141-12, K155-1; K162 A no 34 terbinafin). Okuyucunun K156-7 itirazı (liste sonra değil önce geliyor) üyeliği belgenin cümlesi kurduğu için belirleyici değil. Not güncellendi. |

## okzaliplatin_10ab5a7fabaa6ff4

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 27 | review I-7, okuyucu-2 UÇ-6 | interactions[2] (eski [3]) 5-fluorourasil WARN | → **ONAY** (bulgu reddedildi) | — (nota karar eklendi) | s.7 "3 haftada bir, 130 mg/m2’lik PLOXAL-S dozu verilen hastalarda, 5-FU plazma konsantrasyonları yaklaşık % 20 düzeyinde artmıştır." Eylemsiz, gözlenmiş PK artışı K140-6'ya göre WARN olur. Pasajda dışlama ifadesi yok (85 mg/m2'deki "hiçbir değişim" ayrı doz). Kurallarda "endikasyon eşi" istisnası yok. Review'un dayandığı lenalidomid-deksametazon, eş olduğu için değil "klinik açıdan anlamlı bir etkisi olmamıştır" dendiği için yazılmadı (K142-14). Folinik asit, bevasizumab ve kapesitabin için PK cümlesi yok, o yüzden yazılmadı. |
| 28 | review Minor, okuyucu-2 UÇ-5 | interactions[2] nefrotoksik ilaçlar | WARN → **DÜZELT** | silindi ([3]-[4] → [2]-[3]; yollar yeniden numaralandı) | s.7 "Platin bileşikleri esas itibariyle böbreklerden elimine edildiğinden, PLOXAL-S’in nefrotoksik ilaçlarla aynı anda kullanımı klirensini azaltabilir. Bununla birlikte, bu konuda yapılmış bir çalışma yoktur." Eliminasyon yolundan çıkarılmış kuramsal PK var, çalışılmamış ve eylem fiili yok: ortak karar (D) ile D19/K146. Böbrek riski `bands[1]`'de. Not eklendi. |

## oseltamivir-fosfat_bd98437bfab050d5

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 29 | review Minor | bands notu (K164 atfı) | → **DÜZELT** (yalnız not) | iki "K164" atfı → "§4 bands: günlük mg yoksa WARN; K162 C no 2 emsali" | Ortak karar (C). Bant değerleri doğru, değişmedi. |

## apiksaban_57c77b60660e6033

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 30 | ortak karar (C) | bands notu | → **DÜZELT** (yalnız not) | atıf düzeltildi | Review bulgu yok; değer değişmedi. `normal_max_mg_per_day` 20 ortak karar (B) ile uyumlu. |

## UÇ listesi (yazara)

| # | belge · alan | seçenek a | seçenek b | seçenek c | alıntı | neden kurallar çözmüyor | taslakta bırakılan |
|---|---|---|---|---|---|---|---|
| UÇ-1 | meloksikam · bands[0] [null,26) | CONTRAINDICATED (çoğunluk diyalizsiz hasta; diyaliz yalnız notta, §5 son madde "ayrı koşulsa not düşülür") | WARN (K156-4/K157-1: yasak "diyalize girmeyen" koşuluyla daraltılmış) | DOSE_LIMIT 7,5 (diyaliz satırı) | s.2 §4.2 "Bu ilaç, diyalize girmeyen şiddetli böbrek yetmezliği olan hastalarda kontrendikedir" / "Son dönem, şiddetli böbrek yetmezliği olan diyaliz hastalarında günlük doz 7,5 mg’ı geçmemelidir." (§4.3 s.2 ve §4.4 s.7 aynı) | Aynı bantta iki hüküm var ve şema diyaliz durumunu ayıramıyor. Kılavuz bu durumu P18 kural 10 ("Koşullu kontrendikasyon, örn. GFR < 30 VE diyaliz bağımlı") olarak karara bağlanmamış sayıyor. K156-4 genel ama örnekleri etkileşim; §5 son madde ise diyalizi nota gönderiyor ve bandın eylemini belirtmiyor. a diyaliz hastasında yanlış CI, c diyalizsiz hastada yanlış izin, b diyalizsiz hastada hafif sonuç üretir. **Önerim: b (WARN)**; CI isteniyorsa kural 10 için genel karar gerekir (renal bantlarda koşullu CI). | b) WARN |

## Sayılar

| belge | ONAY | DÜZELT | UÇ | DÜŞÜR |
|---|---|---|---|---|
| dasatinib | 1 | 1 | 0 | 0 |
| takrolimus | 2 | 1 | 0 | 0 |
| atomoksetin | 2 | 1 | 0 | 0 |
| betahistin | 2 | 1 | 0 | 0 |
| entekavir | 1 | 1 | 0 | 0 |
| lenalidomid | 2 | 1 | 0 | 0 |
| meloksikam | 1 | 0 | 1 | 0 |
| pioglitazon | 0 | 0 | 0 | 0 |
| venlafaksin | 2 | 0 | 0 | 0 |
| azitromisin | 1 | 1 | 0 | 0 |
| butamirat | 1 | 0 | 0 | 0 |
| levodropropizin | 1 | 0 | 0 | 0 |
| gemsitabin | 1 | 0 | 0 | 0 |
| mirtazapin | 0 | 1 | 0 | 0 |
| okzaliplatin | 1 | 1 | 0 | 0 |
| oseltamivir | 0 | 1 | 0 | 0 |
| apiksaban | 0 | 1 | 0 | 0 |
| **toplam (30 madde)** | **18** | **11** | **1** | **0** |

11 DÜZELT maddesinin 4'ü yalnız not metnidir (entekavir, lenalidomid, oseltamivir, apiksaban). Değer değişen DÜZELT 7: dasatinib, takrolimus, atomoksetin, betahistin, azitromisin, mirtazapin, okzaliplatin. Bunlara UÇ yer tutucusu olarak değeri değişen meloksikam eklenir.

Değişen dosyalar (`rules/kub/on_dolum_k166a/`): `.json` ve `.notes.json` için dasatinib, takrolimus, atomoksetin, betahistin, meloksikam, azitromisin, mirtazapin, okzaliplatin; yalnız `.notes.json` için entekavir, lenalidomid, oseltamivir, apiksaban, venlafaksin. Silinen dosya yok.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k166a/_packets.json` çıkış 0 verdi. Her birinde şemadan geçen 1/1, eksik taslak 0, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0.

Koordinatöre not (karar dışı): ortak karar (A) K166b taslaklarında da tetikleniyor. Vildagliptin ve sitagliptin'de sülfonilüre/insülin §4.2, sunitinib'de CYP3A4 indükleyici/inhibitör §4.2, kaspofungin'de indükleyiciler §4.2 kaynaklı. Venlafaksin için onaylı `venlafaksine` kaydı hiçbir ürüne çözülmüyor; o kaydın yeniden anahtarlanması ya da emekliye ayrılması ayrı bir kimlik/taban kararıdır.
