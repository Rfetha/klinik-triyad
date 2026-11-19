# Veri kümesi fizibilite ölçümü (Faz 10, 10.1)

- Normal tohum aralığı: 900000-902499 (2500); zor tür tohum aralığı: 900000-900299 (300, tür başına)
- kub.json sha256: fdd6dd35a5bea1312f8861a8726da322be30c077e4fc95119a2aa7c54466ae2e
- Ayar: varsayılan `GeneratorConfig`; gerçek taban (`rules/kub/kub.json`)

## 1. Normal üretici: etiket dağılımı

Tohum 2500, hata 0, vaka 2500, tekil note_text 2500.

| Etiket | Vaka | Pay |
|---|---|---|
| APPROVE | 295 | %11,80 |
| WARN | 370 | %14,80 |
| ADJUST_DOSE | 344 | %13,76 |
| CONTRAINDICATED | 251 | %10,04 |
| REGULATORY_MISMATCH | 66 | %2,64 |
| ASK | 833 | %33,32 |
| DEFER | 341 | %13,64 |

Karar7 raporuyla karşılaştırma (karar7: 2.000 tohum, 900000-901999). Aynı aralık değil: ölçülen 900000-902499, karar7'nin 2.000 tohumunu kapsıyor, 500 tohum fazla. Fark puan:

| Etiket | Karar7 | Şimdi | Fark (puan) |
|---|---|---|---|
| ASK | %32,70 | %33,32 | +0,62 |
| WARN | %15,90 | %14,80 | -1,10 |
| DEFER | %14,40 | %13,64 | -0,76 |
| ADJUST_DOSE | %13,00 | %13,76 | +0,76 |
| APPROVE | %11,50 | %11,80 | +0,30 |
| CONTRAINDICATED | %9,90 | %10,04 | +0,14 |
| REGULATORY_MISMATCH | %2,75 | %2,64 | -0,11 |

## 2. Sorunlu bulgu türü başına vaka payı (normal üretici)

Sorunlu: bulgunun eylem kümesi yalnız NO_ISSUE değil. Bir vaka birden çok türde sayılır.

| Bulgu türü | Vaka | Pay |
|---|---|---|
| IDENTITY | 101 | %4,04 |
| RENAL | 1739 | %69,56 |
| LAB | 1 | %0,04 |
| INTERACTION | 211 | %8,44 |
| DUPLICATE_THERAPY | 63 | %2,52 |
| PREGNANCY | 447 | %17,88 |
| ALLERGY | 57 | %2,28 |
| EK4D | 1383 | %55,32 |
| EK4E | 612 | %24,48 |
| RISK_SCORE | 83 | %3,32 |
| ANTIBIOGRAM | 98 | %3,92 |
| SCOPE | 0 | %0,00 |

T1/T2/T3/alerji/EK-4 gruplaması: eşleme kodda yok (`docs/thesis/mapping.md` §2.3 yalnız `CheckType` adlarını çevirir; kodda yalnız `REGULATORY_CHECKS` = EK4D, EK4E vardır). Türler yukarıda olduğu gibi raporlandı.

## 3. NoteStyle ve doz yazım biçimi (normal üretici)

Stil, not metninden `perturbation._style_of` ile geri okunur (Case stili saklamaz).

| Stil | Vaka | APPROVE | WARN | ADJUST_DOSE | CONTRAINDICATED | REGULATORY_MISMATCH | ASK | DEFER |
|---|---|---|---|---|---|---|---|---|
| PLAIN | 855 | 108 | 134 | 117 | 81 | 15 | 285 | 115 |
| TABLE | 833 | 99 | 108 | 110 | 84 | 21 | 285 | 126 |
| UNITLESS | 812 | 88 | 128 | 117 | 86 | 30 | 263 | 100 |

Doz yazım biçimi (ilaç başına, `_drug_text` rng ile seçer; not metninden desenle sınıflandı; pay paydası = sınıflanan + sınıflanamayan = 5083 ilaç):

| Biçim | İlaç | Pay |
|---|---|---|
| gram (NxG gr, N*G gr/gün) | 173 | %3,40 |
| mg NxM | 1226 | %24,12 |
| mg günde N kez | 1303 | %25,63 |
| sayı NxM (mg yok) | 1240 | %24,40 |
| yalnız doz mg | 312 | %6,14 |
| sınıflanamayan (dozsuz ya da desen dışı) | 829 | %16,31 |

## 4. Etken kapsamı (normal üretici)

- Tabandaki etken: 296
- Vakalarda geçen tekil etken (efektif etken): 275
- Hiç üretilmeyen etken: 21
- `kub_drug_name` 20 denemede None dönen etken: 23: asetilsalisilik asit, dalteparin, filgrastim rekombinant insan granulosit koloni stimule edici faktoru, folinat, fusidat, indapamid, konestat alfa rhc inh, lantanyum oktahidrat, lauromacrogol, levokloperastin fendizoat, miglitol, paliperidon palmitat, pemetrekset hemipentahidrat, ranitidin, repaglinid, simetikon, simvastatin, skopolamin n butil, temozolomid, tirzepatid, valproat, venlafaksine, vilazodon

## 5. Zor türler

| Tür | Tohum | Hata | Hata oranı | Hata türü | LAB payı (başarılı) | APPROVE | WARN | ADJUST_DOSE | CONTRAINDICATED | REGULATORY_MISMATCH | ASK | DEFER |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| POLYPHARMACY | 300 | 0 | %0,00 | - | %0,67 | 0 | 25 | 85 | 63 | 0 | 116 | 11 |
| EGFR_NEAR_THRESHOLD | 300 | 19 | %6,33 | çözülen ürün adı bulunamadı → 19 | %0,00 | 62 | 81 | 29 | 24 | 10 | 54 | 21 |
| UNITLESS_VALUE | 300 | 29 | %9,67 | çözülen ürün adı bulunamadı → 29 | %0,00 | 52 | 67 | 21 | 13 | 5 | 96 | 17 |
| MEASURE_MISMATCH | 300 | 13 | %4,33 | çözülen ürün adı bulunamadı → 13 | %0,00 | 32 | 51 | 11 | 15 | 9 | 152 | 17 |
| MISSING_WEIGHT | 300 | 15 | %5,00 | çözülen ürün adı bulunamadı → 15 | %0,00 | 0 | 2 | 0 | 0 | 0 | 283 | 0 |
| INTERACTING_PAIR | 300 | 22 | %7,33 | çözülen ürün adı bulunamadı → 22 | %0,00 | 0 | 108 | 83 | 47 | 0 | 40 | 0 |
| LAB_NEAR_THRESHOLD | 300 | 13 | %4,33 | çözülen ürün adı bulunamadı → 13 | %74,22 | 17 | 88 | 12 | 113 | 5 | 44 | 8 |
| PREGNANCY_UNSTATED | 300 | 23 | %7,67 | çözülen ürün adı bulunamadı → 23 | %0,00 | 0 | 18 | 23 | 7 | 0 | 222 | 7 |
| INTERMEDIATE_SUSCEPTIBILITY | 300 | 0 | %0,00 | - | %0,00 | 0 | 0 | 289 | 2 | 0 | 9 | 0 |

## 6. Kota maliyeti (beklenen tohum)

Beklenen tohum = hedef × tohum / isabet; isabet 0 ise ölçülemez. Zor türde oran hata veren tohumlar dahil tohum başınadır. Normal ve zor örneklem büyüklükleri farklıdır (tabloda isabet/tohum yazılı); isabet < 10 ise tahmin gürültülüdür. Süre karşılığı "Koşu bilgisi ve süre" bölümünde.

| Hedef | Kaynak | Hedef vaka | İsabet / tohum | Beklenen tohum |
|---|---|---|---|---|
| REGULATORY_MISMATCH, test kotası (K171) | normal | 357 | 66/2500 | 13523 |
| REGULATORY_MISMATCH, SFT kotası (K170-1) | normal | 86 | 66/2500 | 3258 |
| LAB bulgusu | normal | 100 | 1/2500 | 250000 (gürültülü tahmin) |
| LAB bulgusu | LAB_NEAR_THRESHOLD | 100 | 213/300 | 141 |
| ALLERGY bulgusu | normal | 100 | 57/2500 | 4386 |
| ALLERGY bulgusu | zor tür yok | 100 | - | zor tür yok |
| INTERACTION bulgusu | normal | 100 | 211/2500 | 1185 |
| INTERACTION bulgusu | INTERACTING_PAIR | 100 | 278/300 | 108 |

## Koşu bilgisi ve süre

Bu bölüm koşudan koşuya değişir; rapordaki başka hiçbir sayı değişmez.

- Tarih: 2026-11-19
- Git commit: 4e19ae5eff3c348641c543565c8fbf3d0f6be69f
- Komut: `uv run python -m rxlab.generator.feasibility --start 900000 --count 2500 --hard-count 300 --out reports/veri-fizibilite.md`

Tohum başına ortalama (üretim + etiketleme + istatistik), sn:

| Kaynak | Tohum | sn/tohum |
|---|---|---|
| normal | 2500 | 0.175 |
| POLYPHARMACY | 300 | 0.741 |
| EGFR_NEAR_THRESHOLD | 300 | 0.196 |
| UNITLESS_VALUE | 300 | 0.219 |
| MEASURE_MISMATCH | 300 | 0.182 |
| MISSING_WEIGHT | 300 | 0.266 |
| INTERACTING_PAIR | 300 | 0.275 |
| LAB_NEAR_THRESHOLD | 300 | 0.183 |
| PREGNANCY_UNSTATED | 300 | 0.202 |
| INTERMEDIATE_SUSCEPTIBILITY | 300 | 1.143 |

Kota için beklenen süre (beklenen tohum × sn/tohum):

| Hedef | Kaynak | Süre |
|---|---|---|
| REGULATORY_MISMATCH, test kotası (K171) | normal | 39.5 dk |
| REGULATORY_MISMATCH, SFT kotası (K170-1) | normal | 9.5 dk |
| LAB bulgusu | normal | 730.1 dk |
| LAB bulgusu | LAB_NEAR_THRESHOLD | 26 sn |
| ALLERGY bulgusu | normal | 12.8 dk |
| ALLERGY bulgusu | zor tür yok | zor tür yok |
| INTERACTION bulgusu | normal | 3.5 dk |
| INTERACTION bulgusu | INTERACTING_PAIR | 30 sn |
