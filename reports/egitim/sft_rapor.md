# SFT değerlendirme raporu

Adaptör: `runs/sft-20261120-1034/adapter` · veri: `/home/ersoy/code/klinik-triyad/data/dogrulama_400.jsonl` · vaka: 400 · süre: 828.8 sn
Test kümeleri (test_id/test_ood) kullanılmadı. Tezde geçme eşiği yok. Bilinen (K179, docs/decisions.md): test kümelerinde 6 vakanın (ID 2, OOD 4) altın karar hedefi 768 token'dan uzun (Faz 11).
Not: HF serbest üretim; llama-server json_schema dilbilgisi yok, JSON/şema hata oranı üretim akışından kötü olabilir.
P16 pilot: 600 örnek, 40 vaka, 32/40 doğru, kesilme 0, ortalama 63,9 token (eski tek çağrı biçimi, yalnız böbrek).

## Okuma (düşünme KAPALI, max 1280 token)
- Geçerli: 398/400 · JSON hatası 0 · şema hatası 2 · kesilme 0 · liste sınırında 0
- Tamamen doğru (bütün alanlar eşit): 383/400
- İlaç (790 altın ilaç): ad karşılığı 0.994 · etken 0.994 · günlük doz 0.989

| Alan | Tam eşleşme |
|---|---|
| age | 0.995 |
| sex | 0.988 |
| weight_kg | 0.995 |
| pregnancy | 0.995 |
| allergies | 0.990 |
| creatinine | 0.995 |
| creatinine_unit | 0.995 |
| egfr_stated | 0.995 |
| lab | 0.995 |
| culture | 0.990 |
| diagnosis | 0.985 |
| diagnosis_icd10 | 0.995 |
| drugs | 0.983 |
| physician_specialty | 0.995 |
| prescription_date | 0.995 |
| pregnancy_weeks | 0.995 |
| renal_normal_stated | 0.995 |

## Karar (düşünme AÇIK, altın okumadan istem, max 768 token)
- Doğruluk: 299/400 (0.748) · kesilme 0 · biçim hataları {}
- think token (kapanmamış/kesilen dahil): ort 71.575 · en fazla 269 · <= 250 oranı (n=400 üzerinden) 0.9975
- Toplam üretim token (düşünme + cevap; P16'nın 63,9'u bu ölçüde): model ort 188.435 · altın hedef ort 187.1725
- Cevap token ortalaması: model 113.86 · altın hedef 115.5375

| Etiket | n | Doğruluk | Dağılım |
|---|---|---|---|
| ADJUST_DOSE | 57 | 0.491 | {"ADJUST_DOSE": 28, "CONTRAINDICATED": 4, "ASK": 2, "WARN": 6, "DEFER": 14, "REGULATORY_MISMATCH": 2, "APPROVE": 1} |
| APPROVE | 57 | 0.877 | {"APPROVE": 50, "CONTRAINDICATED": 1, "WARN": 2, "ADJUST_DOSE": 3, "ASK": 1} |
| ASK | 57 | 0.684 | {"ASK": 39, "WARN": 5, "DEFER": 5, "APPROVE": 3, "REGULATORY_MISMATCH": 1, "CONTRAINDICATED": 3, "ADJUST_DOSE": 1} |
| CONTRAINDICATED | 58 | 0.724 | {"CONTRAINDICATED": 42, "ASK": 11, "WARN": 3, "DEFER": 1, "ADJUST_DOSE": 1} |
| DEFER | 57 | 0.877 | {"DEFER": 50, "WARN": 2, "ASK": 4, "REGULATORY_MISMATCH": 1} |
| REGULATORY_MISMATCH | 57 | 0.965 | {"ASK": 1, "REGULATORY_MISMATCH": 55, "CONTRAINDICATED": 1} |
| WARN | 57 | 0.614 | {"ASK": 8, "WARN": 35, "REGULATORY_MISMATCH": 8, "CONTRAINDICATED": 1, "APPROVE": 3, "ADJUST_DOSE": 2} |
