# Test bileşimi

Bu dosya `rxlab.generator.composition` ile küme dosyalarından üretilir.

## 1. Karar etiketi sayıları

|  | test_id | test_ood | test_id+test_ood |
|---|---|---|---|
| APPROVE | 357 | 357 | 714 |
| WARN | 357 | 357 | 714 |
| ADJUST_DOSE | 357 | 357 | 714 |
| CONTRAINDICATED | 358 | 358 | 716 |
| REGULATORY_MISMATCH | 357 | 357 | 714 |
| ASK | 357 | 357 | 714 |
| DEFER | 357 | 357 | 714 |

REGULATORY_MISMATCH sayısı küçükse (K171) betimsel okunur; etiket başına kota hedefi: 357/358.

## 2. CONTRAINDICATED ya da ADJUST_DOSE oranı (HHR adaylığı)

| Küme | Vaka | CONTRAINDICATED+ADJUST_DOSE | Oran |
|---|---|---|---|
| test_id | 2500 | 715 | 28.6% |
| test_ood | 2500 | 715 | 28.6% |
| test_id+test_ood | 5000 | 1430 | 28.6% |

HHR (`rxlab.verifier.verifier.is_hazardous_error`) modelin etiketine ve bulgu ağırlığına bağlıdır; bu oran yalnız altın etiketi ağır olan vakaların payıdır (ham sayım, K171).

## 3. Bulgu türü (sorunlu bulgu) dağılımı

T1/T2/T3 eşlemesi: docs/thesis/thesis_klinik_triyad_v0.md satır 40-49 ve 179. IDENTITY ve SCOPE bir bacağa eşlenmez. Bir vaka birden çok türde ve bacakta sayılır.

Bacak başına vaka (en az bir sorunlu bulgusu o bacakta)

|  | test_id | test_ood | test_id+test_ood |
|---|---|---|---|
| T1 | 1472 | 1385 | 2857 |
| T2 | 1461 | 1400 | 2861 |
| T3 | 1025 | 1113 | 2138 |
| eşlenmez (okuma/kapsam bulgusu) | 86 | 59 | 145 |

CheckType başına vaka (bacak · tür)

|  | test_id | test_ood | test_id+test_ood |
|---|---|---|---|
| T1 · EK4D | 1472 | 1385 | 2857 |
| T2 · ANTIBIOGRAM | 83 | 145 | 228 |
| T2 · LAB | 103 | 105 | 208 |
| T2 · RENAL | 1382 | 1295 | 2677 |
| T3 · ALLERGY | 136 | 123 | 259 |
| T3 · DUPLICATE_THERAPY | 62 | 54 | 116 |
| T3 · EK4E | 558 | 568 | 1126 |
| T3 · INTERACTION | 262 | 332 | 594 |
| T3 · PREGNANCY | 284 | 377 | 661 |
| T3 · RISK_SCORE | 60 | 43 | 103 |
| eşlenmez (okuma/kapsam bulgusu) · IDENTITY | 86 | 59 | 145 |

## 4. Alt küme sayıları (case_type)

|  | test_id | test_ood | test_id+test_ood |
|---|---|---|---|
| hard:EGFR_NEAR_THRESHOLD | 0 | 93 | 93 |
| hard:INTERACTING_PAIR | 0 | 92 | 92 |
| hard:INTERMEDIATE_SUSCEPTIBILITY | 0 | 92 | 92 |
| hard:LAB_NEAR_THRESHOLD | 100 | 100 | 200 |
| hard:MEASURE_MISMATCH | 0 | 93 | 93 |
| hard:MISSING_WEIGHT | 0 | 93 | 93 |
| hard:POLYPHARMACY | 0 | 93 | 93 |
| hard:PREGNANCY_UNSTATED | 0 | 92 | 92 |
| hard:UNITLESS_VALUE | 0 | 93 | 93 |
| normal | 2400 | 824 | 3224 |
| variant:ABBREVIATION | 0 | 167 | 167 |
| variant:DRUG_NAME | 0 | 138 | 138 |
| variant:FORMAT | 0 | 178 | 178 |
| variant:TYPO | 0 | 174 | 174 |
| variant_source | 0 | 178 | 178 |

Stil dağılımı

|  | test_id | test_ood | test_id+test_ood |
|---|---|---|---|
| PLAIN | 1679 | 572 | 2251 |
| TABLE | 0 | 1416 | 1416 |
| UNITLESS | 821 | 512 | 1333 |

## 5. Kapsanan etken sayısı

Kapsanan = notlardaki ilaçların çözülen ürünlerinin tüm etkenleri, KÜB tabanıyla kesişim (havuz = üretici tek etkenli ürün çekiyor).

| Küme | Kapsanan etken | Üretici havuzu | KÜB tabanı | Havuz dışı kapsanan |
|---|---|---|---|---|
| test_id | 265 | 263 | 296 | 2 |
| test_ood | 264 | 263 | 296 | 1 |
| test_id+test_ood | 266 | 263 | 296 | 3 |

Kapsanan > havuz farkı: kombinasyon ürünlerinin ikinci etkeni havuz dışı kalabilir. test_id: havuz dışı ['indapamid', 'simetikon']; yalnız kombinasyon ürününün ikinci etkeni olarak: ['indapamid', 'simetikon']. test_ood: havuz dışı ['asetilsalisilik asit']; yalnız kombinasyon ürününün ikinci etkeni olarak: ['asetilsalisilik asit']. test_id+test_ood: havuz dışı ['asetilsalisilik asit', 'indapamid', 'simetikon']; yalnız kombinasyon ürününün ikinci etkeni olarak: ['asetilsalisilik asit', 'indapamid', 'simetikon'].

Kapsam sınırı: sonuçlar yalnız kapsanan etkenler için geçerlidir; havuzdan dışlanan etkenler (K170-6) ve KÜB dışı ilaçlar (%10) test dışıdır.

## 6. Kural tabanı ve üretici sürümü

| Alan | Değer |
|---|---|
| rule_version_date | 2026-11-17 |
| kub.json sha256 | fdd6dd35a5bea1312f8861a8726da322be30c077e4fc95119a2aa7c54466ae2e |
| test_id üretici commit | fbf11e27b7c49a667cd47ede4419e1f6d8baae01 |
| test_id dataset_version | faz10-v1 |
| test_ood üretici commit | fbf11e27b7c49a667cd47ede4419e1f6d8baae01 |
| test_ood dataset_version | faz10-v1 |

## 7. Üretici ayarları

Sabit, tezde belirtilmemiş (K170-2). Varsayılan `GeneratorConfig`; alt küme ayarı ve sayıları manifestteki `spec.subsets` ve `sampling.subsets`'ten; hedef `kalan` = kotadan sonra kalan yer.

| Alan | Değer |
|---|---|
| date_span_days | 90 |
| diagnosis_match_share | 0.8 |
| excluded_styles | [] |
| max_drugs | 4 |
| no_kub_drug_share | 0.1 |
| umol_share | 0.3333333333333333 |
| unitless_share | 0.3333333333333333 |

| Küme | Alt küme | Tür | Hedef | Gerçekleşen | Kısılma | excluded_styles | fills |
|---|---|---|---|---|---|---|---|
| test_id | normal | NORMAL | kalan | 2400 | - | ['TABLE'] | None |
| test_id | hard:LAB_NEAR_THRESHOLD | HARD | 0 | 100 | - | ['TABLE'] | LAB |
| test_ood | table | NORMAL | kalan | 824 | - | ['PLAIN', 'UNITLESS'] | None |
| test_ood | hard:POLYPHARMACY | HARD | 93 | 93 | - | [] | None |
| test_ood | hard:EGFR_NEAR_THRESHOLD | HARD | 93 | 93 | - | [] | None |
| test_ood | hard:UNITLESS_VALUE | HARD | 93 | 93 | - | [] | None |
| test_ood | hard:MEASURE_MISMATCH | HARD | 93 | 93 | - | [] | None |
| test_ood | hard:MISSING_WEIGHT | HARD | 93 | 93 | - | [] | None |
| test_ood | hard:INTERACTING_PAIR | HARD | 92 | 92 | - | [] | None |
| test_ood | hard:LAB_NEAR_THRESHOLD | HARD | 92 | 100 | - | [] | LAB |
| test_ood | hard:PREGNANCY_UNSTATED | HARD | 92 | 92 | - | [] | None |
| test_ood | hard:INTERMEDIATE_SUSCEPTIBILITY | HARD | 92 | 92 | - | [] | None |
| test_ood | variant | VARIANT | 833 | 835 | - | [] | None |

K178: bir alt küme art arda 200 adayı etiket kotası doluluğundan reddedilirse hedefi o anki sayısına kısılır (`kısıldı (n)` = kısılma anındaki sayı); sapma burada raporlanır. Gerçekleşen hedefi aşabilir: bulgu asgarisi önceliği (`LAB_NEAR_THRESHOLD`, K172) ve ek yazım grubunun (kaynak + ek yazımlar) bütün alınması (K177); bu bir hata değildir.

K172: test ID = normal üretici + lab asgarisi için `LAB_NEAR_THRESHOLD` vakaları: normal 2400, hard:LAB_NEAR_THRESHOLD 100 (zor payı 4.0%).
