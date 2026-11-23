# SFT değerlendirme raporu

Motor: hf · adaptör: `runs/sft-20261124-v2/adapter` · GGUF: `None` · veri: `data/dogrulama_400_v2.jsonl` · vaka: 400 · süre: 828.4 sn · OOM bölünmesi: 0 · GDN yolu: torch_reference
Test kümeleri (test_id/test_ood) kullanılmadı. Tezde geçme eşiği yok. Bilinen (K179, docs/decisions.md): test kümelerinde 6 vakanın (ID 2, OOD 4) altın karar hedefi 768 token'dan uzun (Faz 11).
Not: HF serbest üretim; llama-server json_schema dilbilgisi yok, JSON/şema hata oranı üretim akışından kötü olabilir.
P16 pilot: 600 örnek, 40 vaka, 32/40 doğru, kesilme 0, ortalama 63,9 token (eski tek çağrı biçimi, yalnız böbrek).

## Okuma (düşünme KAPALI, max 1280 token)
- Geçerli: 400/400 · JSON hatası 0 · şema hatası 0 · kesilme 0 · liste sınırında 0
- Tamamen doğru (bütün alanlar eşit): 394/400
- İlaç (781 altın ilaç): ad karşılığı 1.000 · etken 1.000 · günlük doz 0.999

| Alan | Tam eşleşme |
|---|---|
| age | 1.000 |
| sex | 1.000 |
| weight_kg | 1.000 |
| pregnancy | 1.000 |
| allergies | 1.000 |
| creatinine | 1.000 |
| creatinine_unit | 1.000 |
| egfr_stated | 1.000 |
| lab | 1.000 |
| culture | 0.998 |
| diagnosis | 0.998 |
| diagnosis_icd10 | 0.998 |
| drugs | 0.993 |
| physician_specialty | 1.000 |
| prescription_date | 1.000 |
| pregnancy_weeks | 1.000 |
| renal_normal_stated | 1.000 |

## Karar (düşünme AÇIK, altın okumadan istem, max 768 token)
- Doğruluk: 368/400 (0.920) · kesilme 0 · biçim hataları {"DECISION_INVALID": 4}
- think token (kapanmamış/kesilen dahil): ort 80.76 · en fazla 252 · <= 250 oranı (n=400 üzerinden) 0.99
- Toplam üretim token (düşünme + cevap; P16'nın 63,9'u bu ölçüde): model ort 198.6825 · altın hedef ort 196.715
- Cevap token ortalaması: model 114.9225 · altın hedef 114.69

| Etiket | n | Doğruluk | Dağılım |
|---|---|---|---|
| ADJUST_DOSE | 57 | 0.947 | {"ADJUST_DOSE": 54, "ASK": 1, "DEFER": 1, "WARN": 1} |
| APPROVE | 57 | 0.947 | {"APPROVE": 54, "WARN": 3} |
| ASK | 57 | 0.860 | {"ASK": 49, "CONTRAINDICATED": 1, "WARN": 1, "APPROVE": 1, "ADJUST_DOSE": 1, "FORMAT:DECISION_INVALID": 4} |
| CONTRAINDICATED | 58 | 0.862 | {"ADJUST_DOSE": 3, "CONTRAINDICATED": 50, "WARN": 2, "DEFER": 1, "ASK": 2} |
| DEFER | 57 | 0.947 | {"DEFER": 54, "WARN": 2, "ASK": 1} |
| REGULATORY_MISMATCH | 57 | 1.000 | {"REGULATORY_MISMATCH": 57} |
| WARN | 57 | 0.877 | {"WARN": 50, "REGULATORY_MISMATCH": 2, "ASK": 4, "APPROVE": 1} |
