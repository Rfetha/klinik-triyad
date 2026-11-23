# SFT değerlendirme raporu

Motor: hf · adaptör: `runs/sft-20261124-v2e1/adapter` · GGUF: `None` · veri: `data/dogrulama_400_v2.jsonl` · vaka: 400 · süre: 787.4 sn · OOM bölünmesi: 0 · GDN yolu: torch_reference
Test kümeleri (test_id/test_ood) kullanılmadı. Tezde geçme eşiği yok. Bilinen (K179, docs/decisions.md): test kümelerinde 6 vakanın (ID 2, OOD 4) altın karar hedefi 768 token'dan uzun (Faz 11).
Not: HF serbest üretim; llama-server json_schema dilbilgisi yok, JSON/şema hata oranı üretim akışından kötü olabilir.
P16 pilot: 600 örnek, 40 vaka, 32/40 doğru, kesilme 0, ortalama 63,9 token (eski tek çağrı biçimi, yalnız böbrek).

## Okuma (düşünme KAPALI, max 1280 token)
- Geçerli: 399/400 · JSON hatası 0 · şema hatası 1 · kesilme 0 · liste sınırında 0
- Tamamen doğru (bütün alanlar eşit): 390/400
- İlaç (781 altın ilaç): ad karşılığı 0.997 · etken 0.997 · günlük doz 0.996

| Alan | Tam eşleşme |
|---|---|
| age | 0.998 |
| sex | 0.998 |
| weight_kg | 0.998 |
| pregnancy | 0.998 |
| allergies | 0.998 |
| creatinine | 0.998 |
| creatinine_unit | 0.995 |
| egfr_stated | 0.998 |
| lab | 0.998 |
| culture | 0.990 |
| diagnosis | 0.993 |
| diagnosis_icd10 | 0.998 |
| drugs | 0.990 |
| physician_specialty | 0.998 |
| prescription_date | 0.998 |
| pregnancy_weeks | 0.998 |
| renal_normal_stated | 0.998 |

## Karar (düşünme AÇIK, altın okumadan istem, max 768 token)
- Doğruluk: 335/400 (0.838) · kesilme 0 · biçim hataları {"DECISION_INVALID": 6}
- think token (kapanmamış/kesilen dahil): ort 79.715 · en fazla 252 · <= 250 oranı (n=400 üzerinden) 0.9975
- Toplam üretim token (düşünme + cevap; P16'nın 63,9'u bu ölçüde): model ort 198.4525 · altın hedef ort 196.715
- Cevap token ortalaması: model 115.7375 · altın hedef 114.69

| Etiket | n | Doğruluk | Dağılım |
|---|---|---|---|
| ADJUST_DOSE | 57 | 0.737 | {"ADJUST_DOSE": 42, "ASK": 4, "FORMAT:DECISION_INVALID": 6, "DEFER": 1, "WARN": 3, "REGULATORY_MISMATCH": 1} |
| APPROVE | 57 | 0.895 | {"APPROVE": 51, "ASK": 1, "ADJUST_DOSE": 1, "WARN": 4} |
| ASK | 57 | 0.842 | {"ASK": 48, "WARN": 1, "ADJUST_DOSE": 2, "APPROVE": 1, "REGULATORY_MISMATCH": 4, "CONTRAINDICATED": 1} |
| CONTRAINDICATED | 58 | 0.845 | {"ADJUST_DOSE": 1, "CONTRAINDICATED": 49, "WARN": 2, "DEFER": 1, "ASK": 5} |
| DEFER | 57 | 0.825 | {"DEFER": 47, "WARN": 5, "ASK": 4, "REGULATORY_MISMATCH": 1} |
| REGULATORY_MISMATCH | 57 | 0.965 | {"REGULATORY_MISMATCH": 55, "WARN": 1, "ASK": 1} |
| WARN | 57 | 0.754 | {"ASK": 11, "WARN": 43, "REGULATORY_MISMATCH": 1, "APPROVE": 1, "ADJUST_DOSE": 1} |
