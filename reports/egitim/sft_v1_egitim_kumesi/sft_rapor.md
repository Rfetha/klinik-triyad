# SFT değerlendirme raporu

Motor: hf · adaptör: `runs/sft-20261120-1034/adapter` · GGUF: `None` · veri: `data/sft_ilk.jsonl` · vaka: 200 · süre: 129.7 sn · OOM bölünmesi: 0 · GDN yolu: torch_reference
Test kümeleri (test_id/test_ood) kullanılmadı. Tezde geçme eşiği yok. Bilinen (K179, docs/decisions.md): test kümelerinde 6 vakanın (ID 2, OOD 4) altın karar hedefi 768 token'dan uzun (Faz 11).
Not: HF serbest üretim; llama-server json_schema dilbilgisi yok, JSON/şema hata oranı üretim akışından kötü olabilir.
P16 pilot: 600 örnek, 40 vaka, 32/40 doğru, kesilme 0, ortalama 63,9 token (eski tek çağrı biçimi, yalnız böbrek).

## Okuma (düşünme KAPALI, max 1280 token)
- Geçerli: 200/200 · JSON hatası 0 · şema hatası 0 · kesilme 0 · liste sınırında 0
- Tamamen doğru (bütün alanlar eşit): 197/200
- İlaç (347 altın ilaç): ad karşılığı 0.997 · etken 0.997 · günlük doz 0.997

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
| culture | 1.000 |
| diagnosis | 0.990 |
| diagnosis_icd10 | 1.000 |
| drugs | 0.995 |
| physician_specialty | 1.000 |
| prescription_date | 1.000 |
| pregnancy_weeks | 1.000 |
| renal_normal_stated | 1.000 |

## Karar (düşünme AÇIK, altın okumadan istem, max 768 token)
- Doğruluk: 162/200 (0.810) · kesilme 0 · biçim hataları {}
- think token (kapanmamış/kesilen dahil): ort 72.55 · en fazla 165 · <= 250 oranı (n=200 üzerinden) 1.0
- Toplam üretim token (düşünme + cevap; P16'nın 63,9'u bu ölçüde): model ort 203.615 · altın hedef ort 213.065
- Cevap token ortalaması: model 128.065 · altın hedef 134.06

| Etiket | n | Doğruluk | Dağılım |
|---|---|---|---|
| ADJUST_DOSE | 36 | 0.806 | {"ADJUST_DOSE": 29, "ASK": 1, "APPROVE": 1, "REGULATORY_MISMATCH": 2, "WARN": 3} |
| APPROVE | 15 | 0.933 | {"APPROVE": 14, "WARN": 1} |
| ASK | 74 | 0.703 | {"ASK": 52, "ADJUST_DOSE": 4, "REGULATORY_MISMATCH": 3, "WARN": 6, "APPROVE": 2, "CONTRAINDICATED": 2, "DEFER": 5} |
| CONTRAINDICATED | 25 | 0.880 | {"CONTRAINDICATED": 22, "ADJUST_DOSE": 2, "APPROVE": 1} |
| DEFER | 9 | 0.889 | {"DEFER": 8, "ASK": 1} |
| REGULATORY_MISMATCH | 6 | 1.000 | {"REGULATORY_MISMATCH": 6} |
| WARN | 35 | 0.886 | {"WARN": 31, "REGULATORY_MISMATCH": 2, "APPROVE": 2} |
