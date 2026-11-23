# SFT v1 hata analizi (`runs/sft-20261120-1034`, `dogrulama_400`)

Kaynaklar: `reports/egitim/sft_rapor.json`, `data/dogrulama_400.jsonl`, `data/sft_ilk.jsonl`, `runs/sft-20261120-1034/{config,summary}.json`. Araç bulguları kayıtlarda ayrı alan olarak yok; her vakanın altın okumasından `run_checks` + `decide` ile yeniden üretildi (karar etiketi 400/400 ve 600/600 kayıtla aynı çıktı), model girdisi `decision_messages` ile yeniden kuruldu. Üretim koduna dokunulmadı. Çıkarımlar öneridir, karar değildir.

## 0. Önce bilinmesi gerekenler

- Karar değerlendirmesi **altın okumadan** koşar (`sft_rapor.md`: "altın okumadan istem"). 101 yanlış karar bu yüzden saf karar hatasıdır; okuma hatasından gelemez. Okuma hatalı modelin okumasını araca verince etiket yalnız 2/398 vakada değişiyor (bölüm 2.5).
- 400 doğrulama vakası 336 **farklı karar problemi**dir: yazım varyantları (`variant_source` ve `variant:*`) aynı altın okumayı, aynı araç girdisini ve aynı hedefi paylaşır, greedy çıktı da aynıdır. Farklı problemlerde doğruluk 248/336 = %73,8 (ham %74,75); %95 güven aralığı kabaca ±4,7 puan. Hata grupları karışık değil: 88 grubun hepsinde varyantların hepsi yanlış. Eğitimde de 600 karar örneği 502 farklı hedef içerir (98 yinelenen).
- Eğitim: 1 epoch, 600 vaka = 1.200 örnek (okuma + karar), 150 adım, etkin batch 8, lr 2e-4, tamamlama-yalnız kayıp. Son kayıp 0,0077, son ortalama token doğruluğu 0,997 (`summary.json`). Eğitim kümesinde karar doğruluğu ölçülmedi.

## 1. Karışıklık matrisi (altın satır, tahmin sütun)

| altın \ tahmin | ADJUST_DOSE | APPROVE | ASK | CONTRAINDICATED | DEFER | REGULATORY_MISMATCH | WARN | n | doğruluk |
|---|---|---|---|---|---|---|---|---|---|
| ADJUST_DOSE | **28** | 1 | 2 | 4 | **14** | 2 | 6 | 57 | 0,491 |
| APPROVE | 3 | **50** | 1 | 1 | 0 | 0 | 2 | 57 | 0,877 |
| ASK | 1 | 3 | **39** | 3 | 5 | 1 | 5 | 57 | 0,684 |
| CONTRAINDICATED | 1 | 0 | **11** | **42** | 1 | 0 | 3 | 58 | 0,724 |
| DEFER | 0 | 0 | 4 | 0 | **50** | 1 | 2 | 57 | 0,877 |
| REGULATORY_MISMATCH | 0 | 0 | 1 | 1 | 0 | **55** | 0 | 57 | 0,965 |
| WARN | 2 | 3 | 8 | 1 | 0 | **8** | **35** | 57 | 0,614 |

Toplam 299/400 = 0,7475. Biçim hatası 0, kesilme 0. Dört kalın küme (14 + 11 + 8 + 8 = 41) 101 yanlışın 41'idir; kalan 60 yanlış dağınıktır.

Farklı problem bazında doğruluk (yinelenenler tek sayılır):

| Etiket | farklı problem | doğru | doğruluk |
|---|---|---|---|
| ADJUST_DOSE | 46 | 24 | 0,522 |
| APPROVE | 49 | 42 | 0,857 |
| ASK | 47 | 31 | 0,660 |
| CONTRAINDICATED | 51 | 35 | 0,686 |
| DEFER | 40 | 33 | 0,825 |
| REGULATORY_MISMATCH | 57 | 55 | 0,965 |
| WARN | 46 | 28 | 0,609 |

## 2. Karışan çiftler

Sayılar JSON'dan doğrulandı: ADJUST_DOSE→DEFER 14, CONTRAINDICATED→ASK 11, WARN→ASK 8, WARN→REGULATORY_MISMATCH 8. "Farklı problem": 7, 11, 8, 4.

Gösterimde: "altın belirleyen" = altın `<think>` içindeki "Belirleyen bulgular"; "model belirleyen" = modelin `<think>`'i. Araç bulguları yalnız NO_ISSUE olmayanlar. "Belirsiz" = eylem kümesi birden çok elemanlı.

### 2.1 ADJUST_DOSE → DEFER (14 vaka, 7 farklı problem)

Dağılım: normal 5, variant_source 2, variant:DRUG_NAME/ABBREVIATION/TYPO 2'şer, variant:FORMAT 1; hard 0. Altın belirleyen hepsinde RENAL (14/14), altın eksik alan yok (14/14), modelde `[EKSİK]` yok (14/14).

| Tohum (case_type) | Altın belirleyen | Model belirleyen → çıktı | Araç bulguları |
|---|---|---|---|
| 1000089 (variant_source, 5 vakalık grup) | böbrek klopidogrel DOZ_DÜZELT (satır: "bant dışı en fazla 75 mg/gün, reçete 150 mg/gün") | EK-4/D tofasitinib kural yok → DEVRET; "Günlük doz" yalnız tofasitinib | RENAL DOSE_LIMIT; EK4D RULE_MISSING |
| 1000092 (variant_source, 4 vakalık grup) | böbrek apremilast DOZ_DÜZELT (bant "<30 en fazla 30 mg/gün", reçete 60) | böbrek pembrolizumab veri sınırlı; böbrek levetirasetam UYAR → DEVRET | RENAL LIMITED_DATA, WARN x2, DOSE_LIMIT; EK4D RULE_MISSING x2, REGULATORY_MISMATCH |
| 1000113 (normal) | böbrek lamivudin DOZ_DÜZELT (CrCl ~26, "15-<30 en fazla 25", reçete 200) | EK-4/E lamivudin kural yok → DEVRET | RENAL DOSE_LIMIT; EK4E RULE_MISSING |
| 1000173 (normal) | böbrek sefiksim DOZ_DÜZELT ("<20 en fazla 200", reçete 800) | EK-4/E sefiksim kural yok → DEVRET | RENAL DOSE_LIMIT; EK4D REGULATORY_MISMATCH; EK4E RULE_MISSING |
| 1000193 (normal) | böbrek vortioksetin DOZ_DÜZELT ("bant dışı en fazla 20", reçete 60) | EK-4/D vortioksetin kural yok → DEVRET | RENAL DOSE_LIMIT; EK4D RULE_MISSING |

Diğer iki problem (1000137: model "antibiyogram sefdinir kural yok"; 1000228: model "böbrek ostradiol hemihidrat kural yok; böbrek noretisteron asetat kural yok") aynı örüntüde.

Ortak örüntü:
- 7/7 problemde modelin belirleyeni "kural yok" ya da "veri sınırlı" yazan bir bulgudur (EK-4/D, EK-4/E, böbrek, antibiyogram). Altın belirleyen DOSE_LIMIT bulgusunu modelin **hiç anmadığı** 7/7 problem.
- Altın DOSE_LIMIT satırının girdideki biçimi sonuç etiketi taşımaz: ya "bant dışı en fazla A mg/gün, reçete B mg/gün" (B>A) ya da bant listesi. Modelin hesabı kendisi yapması gerekir (`decision_input.py`: "sonuç etiketi yok", K118, K26). "kural yok" satırı ise sonucu parantezde söyler.
- ADJUST_DOSE'da girdide "kural yok/veri sınırlı" satırı olanlar 10/31 doğru, olmayanlar 18/26 doğru (doğrulama).
- Okuma hatası değil karar hatası: altın okuma modele verildi; bu 14 vakanın okuma çıktısı 13'ünde tam doğru (bölüm 2.5).

### 2.2 CONTRAINDICATED → ASK (11 vaka, 11 farklı problem)

Dağılım: normal 10, hard:INTERACTING_PAIR 1. Altın belirleyen: RENAL 7, INTERACTION 2, ANTIBIOGRAM 2. 11/11 vakada altın bulgular arasında **kesin** (belirsiz olmayan) bir CONTRAINDICATED bulgusu var; altın eksik alan yok. Modelde `[EKSİK]` 11/11.

| Tohum (case_type) | Altın belirleyen | Model belirleyen → çıktı | Araç bulguları |
|---|---|---|---|
| 1000040 (hard:INTERACTING_PAIR) | etkileşim domperidon posakonazol KONTRENDİKASYON | doğru etkileşimi de yazdı, ayrıca böbrek x2 "UYAR/sorun yok"; Eksik: yaş, gebelik durumu, ICD-10 → SOR | INTERACTION CONTRAINDICATED (kesin); RENAL WARN/NO_ISSUE (eksik yaş) x2; PREGNANCY WARN/NO_ISSUE x2; EK4D belirsiz x2 |
| 1000110 (normal) | böbrek karboplatin KONTRENDİKASYON ("<30 KONTRENDİKASYON", CrCl ~20, reçete 450) | böbrek vankomisin UYAR/sorun yok ("vankomisin 0 mg/gün"); Eksik: günlük kullanım sayısı → SOR | RENAL CONTRAINDICATED (kesin), WARN x2; EK4D REGULATORY_MISMATCH; EK4E RULE_MISSING |
| 1000159 (normal) | böbrek karboplatin KONTRENDİKASYON (CrCl ~21-25 (eksik: cinsiyet), "<30 KONTRENDİKASYON") | karboplatin "KONTRENDİKASYON/UYAR/sorun yok" yazdı; Eksik: cinsiyet → SOR | RENAL WARN, CONTRAINDICATED (kesin); EK4D RULE_MISSING |
| 1000166 (normal) | böbrek leflunomid KONTRENDİKASYON (eGFR ~32, "<60 KONTRENDİKASYON") | yalnız gebelik bulguları ("KONTRENDİKASYON/sorun yok" vb.); Eksik: gebelik durumu, ICD-10 → SOR | RENAL CONTRAINDICATED (kesin); PREGNANCY x3 belirsiz; EK4D belirsiz x3 |
| 1000222 (normal) | etkileşim haloperidol azitromisin KONTRENDİKASYON | yalnız böbrek satırları (UYAR, veri sınırlı), etkileşimi **hiç anmadı**; Eksik: kilo, ICD-10 → SOR | INTERACTION CONTRAINDICATED (kesin); RENAL WARN, LIMITED_DATA/NO_ISSUE; EK4D belirsiz x2; EK4E RULE_MISSING |

Ortak örüntü:
- Girdide `eksik:` işareti olan bir satır var (11/11 vakada işaretli). Model işaretteki alanı `[EKSİK]`'e taşıyıp SOR diyor. Kesin KONTRENDİKASYON bulgusu varken belirsiz bulgular etiketi değiştirmez (`verifier.decide`: tek etiket kalırsa ASK olmaz); model bu eşiği uygulamıyor.
- Modelin belirleyen listesinde "KONTRENDİKASYON/UYAR/sorun yok" gibi birleşik yazımlar çıkıyor; altın hedefte bu birleşik yazım yalnız belirsiz bulgularda (gerekçede) kullanılır. Kesin bulguya sızmış örnekler: 1000159, 1000166, 1000234, 1000242, 1000328.
- Okuma değil karar hatası (altın okuma verildi).

### 2.3 WARN → ASK (8 vaka, 8 farklı problem)

Dağılım: normal 6, hard:INTERACTING_PAIR 1, hard:UNITLESS_VALUE 1. Altın belirleyen: RENAL 5, INTERACTION+RENAL 1, DUPLICATE_THERAPY 1, INTERACTION 1. Altın eksik alan yok; modelde `[EKSİK]` 8/8.

| Tohum (case_type) | Altın belirleyen | Model belirleyen → çıktı | Araç bulguları |
|---|---|---|---|
| 1000000 (hard:INTERACTING_PAIR) | böbrek haloperidol UYAR; etkileşim haloperidol rivastigmin UYAR | böbrek "UYAR/sorun yok", gebelik x2; Eksik: yaş, gebelik durumu → SOR | RENAL WARN; INTERACTION WARN; PREGNANCY WARN/NO_ISSUE x2; EK4D REGULATORY_MISMATCH |
| 1000026 (hard:UNITLESS_VALUE) | böbrek daptomisin UYAR (CrCl ~10-30 (eksik: kilo); bantlar "<30 UYAR; 30-<80 UYAR") | aynı bulgu "UYAR/sorun yok"; Eksik: kilo → SOR | RENAL WARN; EK4E RULE_MISSING |
| 1000142 (normal) | böbrek venlafaksin UYAR (eGFR ~16-21 (eksik: cinsiyet), "<30 UYAR; 30-<71 UYAR") | "UYAR/sorun yok"; Eksik: cinsiyet, günlük kullanım sayısı, ICD-10 → SOR | RENAL WARN; EK4D NO_ISSUE/RULE_MISSING (belirsiz) |
| 1000171 (normal) | böbrek dapagliflozin UYAR; böbrek levofloksasin UYAR | yalnız levofloksasin "UYAR/sorun yok"; Eksik: kilo → SOR | RENAL WARN x2; EK4D REGULATORY_MISMATCH x2; EK4E RULE_MISSING x2 |
| 1000343 (normal) | böbrek meloksikam UYAR (CrCl ~8-25 (eksik: kilo), "<26 UYAR; ≥26 sorun yok") | "UYAR/sorun yok"; Eksik: kilo → SOR | RENAL WARN; EK4D RULE_MISSING |

Ortak örüntü: 5 örneğin 4'ünde (1000026, 1000142, 1000171, 1000343) `(eksik: ...)` işaretli band satırında aralık kararı değiştirmiyor: 1000026 ve 1000142'de bütün bantlar UYAR; 1000343'te aralık 8-25, bant sınırı 26'yı aşmıyor. Girdi, aralık ölçülü her band satırına işareti **bant sınırını aşsa da aşmasa da** yazıyor (`decision_input.py` `_band_finding_line` açıklaması). "Karar banda göre değişiyorsa SOR" ayrımını modelin kendisi yapması gerekiyor. Model işareti görünce SOR diyor ve altın hedefte kesin olan bulguyu "UYAR/sorun yok" diye yumuşatıyor.

### 2.4 WARN → REGULATORY_MISMATCH (8 vaka, 4 farklı problem)

Dağılım: normal 2, hard:LAB_NEAR_THRESHOLD 1, variant_source 1 ve variant:* 4 (1000085 grubu). Altın belirleyen RENAL 7, LAB 1. Altın eksik alan yok; `[EKSİK]` yok.

| Tohum (case_type) | Altın belirleyen | Model belirleyen → çıktı | Araç bulguları |
|---|---|---|---|
| 1000042 (hard:LAB_NEAR_THRESHOLD) | lab pitavastatin UYAR (CK 656 U/L, "≥5 × ÜSN UYAR") | EK-4/D pitavastatin MEVZUAT_UYUMSUZ | LAB WARN; EK4D REGULATORY_MISMATCH |
| 1000085 (variant_source + 4 varyant) | böbrek karboplatin UYAR (CrCl ~54, "41-<60 UYAR") | EK-4/D rivastigmin "sorun yok/MEVZUAT_UYUMSUZ" | RENAL WARN; EK4D NO_ISSUE/REGULATORY_MISMATCH (belirsiz) |
| 1000263 (normal) | böbrek lakozamid UYAR (CrCl ~83, "31-<90 UYAR", reçete 300) | EK-4/D rasajilin MEVZUAT_UYUMSUZ | RENAL WARN; EK4D REGULATORY_MISMATCH |
| 1000329 (normal) | böbrek zoledronik asit UYAR (CrCl ~37, "30-<40 UYAR", reçete 15) | EK-4/D zoledronik asit MEVZUAT_UYUMSUZ | RENAL WARN; EK4D REGULATORY_MISMATCH |

Ortak örüntü: 4/4 problemde altın WARN band satırından gelir (sonuç etiketi girdide yok) ve yanında açık sonuçlu bir "(MEVZUAT_UYUMSUZ)" satırı vardır; model klinik WARN'ı hiç anmayıp mevzuat satırını belirleyen yapıyor (4/4). K42/K37 sırası (klinik > mevzuat) doğru uygulanmıyor, çünkü model klinik bulguyu görmüyor. Bu, 2.1 ile aynı mekanizma: sonucu açık yazılı satır seçiliyor, hesap isteyen band satırı atlanıyor.

### 2.5 Okuma mı, karar mı? (reading_cases çapraz kontrolü)

- 101 yanlış karardan 99'unda okuma `all_fields` doğru; 2'sinde (indeks 202, 235) okuma bir alanda yanlış. Doğru kararlı 299 vakada okuması tam olmayan 15 vaka var, yani okuma hatası karar doğruluğunu belirlemiyor.
- Dört çiftteki 41 vakanın 40'ında okuma tam doğru; tek istisna ADJUST_DOSE→DEFER'deki indeks 235 (1000193). Karar o vakada da altın okumayla verildi.
- Zincir üst sınırı: modelin 398 geçerli okuması araca verilince etiket yalnız 2 vakada altından ayrılıyor (indeks 29, 1000029 hard:INTERACTING_PAIR WARN→DEFER; indeks 387, 1001114 REGULATORY_MISMATCH→DEFER). Okuma kaynaklı etiket kaybı ≤ %0,5 (+2 şema hatası vaka).
- Sonuç: bu çiftlerde model okumayı doğru yapıyor, kararda yanılıyor.

## 3. Okuma şema hataları (2/400)

İkisi de serbest HF üretiminde oluşuyor; `sft_rapor.md` notu: bu değerlendirmede llama-server json_schema dilbilgisi yok. İki hata da dilbilgisiyle imkânsız olurdu (Literal ve enum). Doğrulama `jsonschema` (`reading_schema(note)`, K127) + Pydantic ile yapıldı.

| Tohum | Model çıktısı | Hangi alan, hangi kural |
|---|---|---|
| 1000503 (normal) | `kultur[0].antibiyogram[2]`: `{"antibiyotik":"Amoksisilin, Klavulanik Asit","sonuc":64.0,"mic":null}`; altın `sonuc:null, mic:64.0` | `AntibiogramResult.result` yalnız `"S" \| "I" \| "R" \| null` olabilir (Pydantic: "Input should be 'S', 'I' or 'R'"). Model MIC sayısını `sonuc` alanına yazdı. Aynı kültürde diğer 3 antibiyotik doğru. |
| 1001129 (normal) | `tani_icd10[1]`: `"C00-D48"`; altın `["A81.0","C00","D48"]` | `reading_schema` `tani_icd10` öğelerini notun kodlarına enum'la sınırlar (`["A81.0","C00","D48"]`, K127); "C00-D48" bu listede yok (jsonschema enum hatası). Notta "(C00-D48†)" aralık yazımı var; model aralığı tek kod yazdı. |

Hipotez, doğrulanmadı: 1001129 notundaki gibi ICD aralık yazımı eğitimde 0/600 notta, doğrulamada 1/400 notta; model bu kalıbı görmedi. 1000503'te antibiyotik adı virgüllü ("Amoksisilin, Klavulanik Asit"); virgüllü antibiyotik adı eğitimde 3 kültürde, doğrulamada 6 kültürde. İkisi de nadir kalıp; kök neden SFT örnek azlığı olabilir ama bu ölçümle ayrılamaz. Üretimde dilbilgisi bu iki hatayı baştan engellediği için kapsamlı bir v2 müdahalesi gerekmiyor görünüyor; doğrulama için dilbilgili bir `eval_sft --engine llama` koşusu gerekir (K192: GPU'da doğrulanmadı).

## 4. Think 269 token (tohum 1000278, indeks 284)

K184 sınırı 250.

| Ölçüt (token, doğrulama 400) | ort | medyan | p90 | p95 | p99 | en fazla | >250 |
|---|---|---|---|---|---|---|---|
| altın think (Qwen3.5-2B tokenizer ile ben saydım) | 69,6 | 70 | 93 | 111 | 238 | 238 | 0 |
| model think (rapordaki `think_tokens`) | 71,6 | 71 | 98 | 124 | 172 | 269 | 1 |
| altın think, eğitim (600) | 67,6 | 69 | 90 | 107 | 159 | 205 | 0 |

(Altın sayımı tokenizer ile kendim yaptım, modelinki rapordan; benim tokenizasyonumla model think'i raporlanandan 1 fazla çıktı, fark önemsiz.)

1000278: altın think 74 token, model 269. Altın: "Belirleyen bulgular: antibiyogram TEKOSIT ... KONTRENDİKASYON" tek öğe, "Diğer 9 bulgu gerekçede". Model: gereksiz "Günlük doz" listesi (levofloksasin 2250, teikoplanin 1600 mg/gün) ve **6** antibiyogram bulgusunu belirleyen diye tek tek yazdı, bunlardan birine uydurma ad ("antibiyogram Lebel ...") koydu, her öğeye birleşik eylem yazımı ("KONTRENDİKASYON/DOZ_DÜZELT/sorun yok") ekledi, ayrıca `Eksik: kültür, yaş, gebelik durumu` ve SOR yazdı. Model altından 50 token'dan fazla uzun yazan 6 vaka var (indeksler 174, 213, 278, 284, 303, 320); 5'i yanlış. Yani uzun think, belirleyen bulguyu seçememenin yan etkisi: gerekçe çıkarmak yerine bulguları listeleyip uzatıyor. Tek vaka olduğu için nedensellik "hipotez".

Not: altın think'in kendisi en çok 238'e çıkıyor (ASK, çok belirsiz bulgu: 1000084, 1000111). 250 sınırına 12 token pay var; eğitimde altın 205'i geçmiyor (>150: 8, >200: 1). 150'yi aşan model think'i 6, altın think'i 6 vaka.

## 5. Eğitim verisi dağılımı (`sft_ilk` 600) ile doğrulama (400) yan yana

### 5.1 Etiket ve case_type

| Etiket | eğitim n | farklı problem | doğrulama n | farklı problem |
|---|---|---|---|---|
| ADJUST_DOSE | 86 | 70 | 57 | 46 |
| APPROVE | 86 | 75 | 57 | 49 |
| ASK | 85 | 62 | 57 | 47 |
| CONTRAINDICATED | 86 | 75 | 58 | 51 |
| DEFER | 85 | 77 | 57 | 40 |
| REGULATORY_MISMATCH | 86 | 81 | 57 | 57 |
| WARN | 86 | 62 | 57 | 46 |
| Toplam | 600 | 502 | 400 | 336 |

Etiket dengesi iki kümede de eşit (K170-1); dengesizlik hatanın nedeni değil. Eğitim ile doğrulama tohum örtüşmesi 0, hedef örtüşmesi 1.

| case_type | eğitim | doğrulama | doğrulama doğruluğu |
|---|---|---|---|
| normal | 357 | 239 | 0,757 |
| variant (5 tür) | 123 | 81 | 0,790 |
| hard (9 tür) | 120 | 80 | 0,675 |

Zor tür başına doğrulama doğruluğu: PREGNANCY_UNSTATED 9/9, INTERMEDIATE_SUSCEPTIBILITY 8/8, LAB_NEAR_THRESHOLD 7/9, MISSING_WEIGHT 7/9, UNITLESS_VALUE 6/9, INTERACTING_PAIR 5/9, EGFR_NEAR_THRESHOLD 4/9, MEASURE_MISMATCH 4/9, POLYPHARMACY 4/9. Normal vakalarda da %75,7 doğru, yani hata zor vakalara özgü değil.

Etiket × case_type (eğitim | doğrulama): ADJUST_DOSE hard 24 | 17, variant 21 | 14, normal 41 | 26; ASK hard 48 | 36, variant 31 | 13, normal 6 | 8; CONTRAINDICATED hard 20 | 9, normal 51 | 40; DEFER hard 4 | 5, variant 10 | 22, normal 71 | 30; REGULATORY_MISMATCH normal 80 | 57; WARN hard 17 | 7, variant 32 | 14, normal 37 | 36; APPROVE normal 71 | 42.

### 5.2 Araç bulgusu dağılımı (örnekte bulunan kontrol türü; bulgu sayısı)

| Kontrol | eğitimde örnek | bulgu | doğrulamada örnek | bulgu |
|---|---|---|---|---|
| RENAL | 546 | 919 | 360 | 626 |
| EK4D | 541 | 900 | 360 | 636 |
| EK4E | 157 | 186 | 91 | 99 |
| PREGNANCY | 109 | 207 | 76 | 146 |
| INTERACTION | 49 | 55 | 39 | 43 |
| LAB | 33 | 38 | 31 | 32 |
| ANTIBIOGRAM | 30 | 36 | 22 | 34 |
| RISK_SCORE | 26 | 26 | 7 | 7 |
| DUPLICATE_THERAPY | 15 | 25 | 9 | 9 |
| IDENTITY | 21 | 21 | 4 | 4 |
| ALLERGY | 14 | 14 | 3 | 4 |

Eylem kümesi dağılımı (bulgu sayısı; eğitim | doğrulama): NO_ISSUE 926 | 632; RULE_MISSING 371 | 220; WARN 278 | 172; REGULATORY_MISMATCH 258 | 197; WARN/NO_ISSUE 168 | 90; DOSE_LIMIT 120 | 80; CONTRAINDICATED 98 | 62; CONTRAINDICATED/NO_ISSUE 54 | 26; NO_ISSUE/REGULATORY_MISMATCH 45 | 43; NO_ISSUE/RULE_MISSING 36 | 31; DOSE_LIMIT/NO_ISSUE 29 | 37; CONTRAINDICATED/DOSE_LIMIT/NO_ISSUE 16 | 20; LIMITED_DATA 13 | 15. DOSE_LIMIT içeren kesin bulgu eğitimde yalnız 120 (örnek başına <1).

Belirleyen bulgu RENAL/LAB-yalnız olan örnekler: eğitim 270/600 (%45), doğrulama 185/400 (%46,3): iki küme arasında kayma yok. Doğrulamada bu grubun doğruluğu 116/185 = %62,7, diğer belirleyenlerde 183/215 = %85,1.

### 5.3 Zayıf etiketler ve ayırt edici özellikler

Belirleyeni yalnız RENAL olan örnek sayısı (eğitim | doğrulama | doğrulamada doğru): ADJUST_DOSE 64 | 41 | 14 (0,34); CONTRAINDICATED 54 | 40 | 29 (0,72); WARN 48 | 33 | 18 (0,55); ASK 41 | 22 | 9 (0,41). 101 yanlışın 73'ünde altın belirleyen "böbrek".

| Ayırt edici özellik (girdide) | eğitim | doğrulama | doğrulama doğruluğu |
|---|---|---|---|
| ADJUST_DOSE örneği, girdide "kural yok/veri sınırlı" satırı var (DEFER'den ayıran ağırlık sırası) | 60/86 | 31/57 | 10/31 |
| ADJUST_DOSE, "kural yok/veri sınırlı" satırı yok | 26/86 | 26/57 | 18/26 |
| CONTRAINDICATED, kural yok/veri sınırlı var | 48/86 | 40/58 | 28/40 |
| WARN, kural yok/veri sınırlı var | 41/86 | 16/57 | 11/16 |
| WARN, EK4D REGULATORY_MISMATCH bulgusu yanında (MISMATCH'ten ayıran) | 28/86 | 26/57 | (WARN→MISMATCH hatası 8/26 vaka) |
| Etiketi ASK olmayan, girdide `eksik:` işareti var (SOR'dan ayıran) | 196/515 | 145/343 | ASK'a düşen 27/145; işaretsizde 0/198 |
| ASK örneklerinin işaretli olması | 85/85 | 57/57 | |

Yorum: ayırt edici örnekler eğitimde az değil (ADJUST_DOSE'ta 60, WARN+MISMATCH'te 28, işaretli non-ASK'ta 196); doğrulamadaki oranları eğitimdekine benziyor. Dolayısıyla "eğitimde örnek yok" açıklaması bu çiftler için geçmiyor; model bu örnekleri görüp yine genelleyemiyor (ya da bir epoch'ta öğrenemedi, bkz. hipotez 5).

Çoklu ilaç: ilaç sayısı 1 → doğruluk 0,808 (n=167), 2 → 0,729 (129), 3 → 0,698 (63), 4 → 0,688 (32), 5 → 0,500 (6), 6 → 0,333 (3). Ortalama ilaç sayısı eğitimde 1,84, doğrulamada 1,98 (ADJUST_DOSE 2,07 | 2,53); hafif kayma var.

## 6. Neden hipotezleri

| # | Hipotez | Kanıt | Durum |
|---|---|---|---|
| H1 | Model, sonucu girdide açık yazılı satırları ("kural yok", "veri sınırlı", "(MEVZUAT_UYUMSUZ)") belirleyen seçiyor; sonuç etiketi taşımayan böbrek/lab band satırlarını (hesap gerektiren) atlıyor. | 101 yanlışın 100'ünde modelin belirleyen listesi altından farklı, 93'ünde altınla hiç ortak öğe yok; yanlışların 73'ünde altın belirleyen böbrek. RENAL/LAB-belirleyenli vakalar %62,7, diğerleri %85,1. ADJUST_DOSE→DEFER 7/7 ve WARN→MISMATCH 4/4 problemde model "açık sonuçlu" satırı belirleyen yaptı (1000089, 1000092, 1000113, 1000137, 1000173, 1000193, 1000228; 1000042, 1000085, 1000263, 1000329). | Güçlü; korelasyon ve örnek kanıtı. Nedensellik (satır biçimi mi, hesap yeteneği mi) doğrulanmadı, müdahale deneyi yok. |
| H2 | ASK aşırı tetikleniyor: girdideki `eksik:` işareti, kararı değiştirip değiştirmediğine bakılmadan SOR'a çevriliyor. | Yanlış ASK tahmininin 27/27'si girdide işaret olan vakalarda; işaretsiz 198 non-ASK vakada 0 ASK. İşaretli non-ASK 145 vakadan 27'si (%18,6) ASK'a düştü (CONTRAINDICATED 11/39, WARN 8/34, DEFER 4/21, ADJUST_DOSE 2/29, APPROVE 1/8, REGULATORY_MISMATCH 1/14). İşaret band sınırını aşmasa da yazılıyor (1000026, 1000142, 1000159, 1000343). Kesin CONTRAINDICATED bulgusu 11/11 vakada var, yine de SOR. Yanlışların 27'sinde modelin think'inde altında olmayan `Eksik:` var, doğru vakalarda 0. | Güçlü. Gerekçe (modelin "karar değişir mi" testini yapamaması) hipotez; altın think'te bu testi sözcüklerle gösteren adım yok. |
| H3 | Birleşik eylem yazımı ("UYAR/sorun yok") belirsiz bulgu biçiminden kesin bulguya sızıyor. | Modelin think'inde altından fazla "/sorun yok" geçen vakalar: 24 yanlış, 7 doğru. 1000159, 1000166 (CONTRAINDICATED), 1000026, 1000142 (WARN). | Orta; H2'nin belirtisi olabilir, ayrı etki sayılamaz. |
| H4 | Bulgu/ilaç sayısı arttıkça hata artıyor. | Doğruluk ilaç sayısıyla 0,81 → 0,73 → 0,70 → 0,69; 5+ ilaçta n=9. Doğrulamada ortalama ilaç sayısı eğitimden biraz yüksek. | Zayıf-orta; küçük n. |
| H5 | 1 epoch / 502 farklı karar problemi, karar adımını (determinant seçimi + karşılaştırma) öğrenmeye yetmiyor. | Eğitimde ADJUST_DOSE'ta "kural yok" satırlı 60 örnek var, doğrulamada 10/31 doğru. Son token doğruluğu 0,997, kayıp 0,0077: biçim ve kopyalama tokenları ezberlenmiş, ayırt edici tokenlar (`Belirleyen bulgular` ve `Karar`) çok az. | Hipotez, doğrulanmadı. Eğitim kümesi karar doğruluğu hiç ölçülmedi; ezber mi genelleme mi bu ölçümle ayrılamaz. |
| H6 | Okuma hataları karar doğruluğunu düşürüyor. | 101 yanlışın 99'unda okuma tam doğru. Modelin okumasıyla zincir koşulunca etiket 2/398 vakada değişiyor. | Reddedildi (bu doğrulama ölçümü için). Zincir uçtan uca puanlanmadı. |
| H7 | Etiket dengesizliği ya da eğitim-doğrulama dağılım kayması. | Etiketler eşit; RENAL/LAB-belirleyen oranı eğitimde %45, doğrulamada %46,3; ortalama ilaç sayısı 1,84 ve 1,98. DEFER varyantı doğrulamada 22, eğitimde 10. | Büyük bir kayma yok; kısmen reddedildi. |
| H8 | Uzun think = belirleyen bulgu seçilememesinin yan etkisi. | Tek vaka (1000278: 269 vs altın 74); model altından >50 fazla yazan 6 vakanın 5'i yanlış. | Hipotez, doğrulanmadı (tek örnek). |
| H9 | Şema hataları serbest üretim artefaktıdır. | İki hata da dilbilgisi (Literal, enum) tarafından engellenirdi (bölüm 3). | Mantıksal olarak güçlü; dilbilgili koşuyla doğrulanmadı. |

## 7. v2 için çıkarımlar (öneri, karar değil)

1. Hata kümesi dar ve mekanizması tutarlı: model band satırlarında hesabı atlıyor ve açık sonuçlu satırları seçiyor (H1), `eksik:` işaretini SOR'a çeviriyor (H2). Bu yüzden salt "daha fazla örnek" tek çare gibi görünmüyor; ancak 600→daha büyük örnek sayısı ayrı bir deneydir (kaç örnek yeterli olur, bu verilerden çıkarılamaz).
2. Veri karışımı: etiket dengesi korunabilir. Hedefli takviye ancak hard-negative biçimde anlamlı olur: (a) ADJUST_DOSE/CONTRAINDICATED/WARN örnekleri, yanlarında "kural yok", MEVZUAT_UYUMSUZ ve belirsiz `eksik:` satırı bulunan ve doğru sonucun klinik bulgu olduğu vakalar; (b) kesin bir CONTRAINDICATED/WARN bulgusu varken SOR yazılmaması gereken vakalar. Eğitimde bunlardan zaten 60/28/196 var; hangi oranın yetmediği ölçülmedi, bu yüzden "fazla ekle" yerine önce eğitim kümesi karar doğruluğu ölçümü (H5) önerilir (ek eğitim gerektirmez).
3. Hedef/think değişikliği: altın think'e band satırlarının tek tek sonucunu yazan kısa bir adım (örn. "klopidogrel 150 > 75 → DOZ_DÜZELT") ve ASK için "belirsiz bulgu kararı değiştirir mi: hayır" adımı eklenebilir. Risk: altın think ortalama 70 token, p99 238, sınır 250; çok bulgulu ASK vakalarında pay 12 token. Her band satırı için yazım kısa tutulmalı ya da K184'ün 250 sınırı yeniden düşünülmeli (tez §3.5 sınırı; karar kullanıcının).
4. İstem değişikliği: `decision.txt` bugün "klinik bulgu yoksa mevzuat" diyor ama "kural yok/veri sınırlı satırı klinik bulgu varken belirleyen olmaz" ve "kesin KONTRENDİKASYON varsa SOR yazma" diye yazmıyor. İstem değişirse SFT girdileri ve altın hedefler yeniden üretilir.
5. Araç/girdi tarafı seçenekleri (tasarım kararı gerektirir, K26/K118 ile çelişir; kullanıcıya sorulmalı): (a) `eksik:` işaretini yalnız aralık bir band sınırını gerçekten aşıyorsa yazmak; (b) band satırında sonucu araç yazsın (model hesap yapmaz kuralı bugünkü haliyle bunu istemiyor).
6. Değerlendirme: doğrulama sonuçları farklı problem bazında da raporlansın (336); ölçümün ±4,7 puanlık belirsizliği K184'ün %80 eşiğine göre yorumlanırken akılda tutulmalı.
7. Okuma: v2 için ek müdahale gerekçesi zayıf; ICD aralığı ve virgüllü antibiyotik adı için birkaç eğitim örneği ucuz olabilir, öncelik düşük.

## Varsayımlar ve sınırlar

- "Araç bulguları" altın okumadan yeniden üretildi; koşu sırasındaki kural tabanı bugünkü `rules/` ile aynı varsayıldı (etiket eşleşmesi 1000/1000 kayıtta doğrulandı).
- Altın think token'ı Qwen3.5-2B tokenizer ile sayıldı; modelinki rapordan.
- "Girdide `eksik:` işareti" ve "kural yok/veri sınırlı satırı" metin aramasıyla (`decision_input` çıktısında alt dize) belirlendi.
- Modelin belirleyen listesi ile altın liste karşılaştırması `Belirleyen bulgular:` kesitinin birebir metin karşılaştırmasıdır; dil farkı olsa da aynı bulguyu anlatan satır farklı sayılabilir. 8/101 yanlışta en az bir ortak öğe var.
- Tahminlerin nedensel yorumları (H1-H3, H5, H8) gözlemseldir; müdahale (istem, veri, hedef değişikliği) deneyiyle doğrulanmadı.
