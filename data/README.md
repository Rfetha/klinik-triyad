# data/

Üretilen veri setleri (jsonl) küme/sürüm ağacında durur: `data/<küme>/v<n>/`. Her jsonl'un yanında `<ad>.manifest.json` vardır. Yeni sürüm = yeni `v<n>` klasörü; eski sürümün dosyaları değişmez.

```
data/
├── README.md
├── drug_identity.json   ilaç kimliği birleşik dosyası (uv run python -m rxlab.parsers.drug_identity)
├── sft/
│   ├── v1/   sft_ilk.jsonl (600), sft_ilk.manifest.json
│   └── v2/   sft_v2_1200.jsonl (1.200), sft_v2_1200.manifest.json (K194)
├── dogrulama/
│   ├── v1/   dogrulama_400.jsonl, dogrulama_400.manifest.json
│   └── v2/   dogrulama_400_v2.jsonl, dogrulama_400_v2.manifest.json
├── test/
│   └── v1/   test_id_2500.jsonl, test_ood_2500.jsonl (+ .manifest.json), test_hashes.json (sha256 kilidi), test_bilesim.md (bileşim raporu)
├── gold/     İnsan Altın Standardı Tablosu (Kart 1.6) ve seçim dosyaları
└── docs/     real_language_rules.md (gerçek dil kuralları)
```

Test kümeleri donmuş ve kördür: içerikleri okunmaz, değiştirilmez; yalnız `tests/generator/test_test_set_frozen.py` hash'i doğrular. Test bileşimi İP1'de sabitlenir ve sonradan değiştirilmez (çalışma kuralı 7).

Modal imajına yalnız `drug_identity.json`, `sft/**` ve `dogrulama/**` altındaki jsonl dosyaları girer; `data/test/` asla girmez (`src/rxlab/training/modal_app.py` `DATA_FILES`).
