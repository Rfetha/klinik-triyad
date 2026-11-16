# rules/

Ayrıştırıcıların ürettiği, sürüm tarihli JSON kural tabanları (`rule_version_date`, K31). Şemaları `schemas/` altında.

- SUT EK-4/D, EK-4/E, EK-4/A; ilaç kimliği (marka → etken madde → ATC); Özarda; EUCAST; skor kılavuzu (Kart 1.1)
- `kub/taslak/`: büyük model KÜB taslakları; `kub/onayli/`: insan onaylı KÜB kuralları (Kart 1.7)
- `archive/`: ilaç kimliği birleşik dosyasının (`data/drug_identity.json`) kaynak tabloları (`drug_ilaclardb_raw`, `drug_ingredient_correction_approved`, `drug_kub_mismatch_approved`, `drug_consistency_audit`); yeni onaylar buradaki ilgili dosyaya yazılır, birleşik dosya bunlardan üretilir. Şema eşlemesi dosya adıyladır (`validate_rules` bu klasörü de tarar).
- Doğrulamak: `uv run python -m rxlab.parsers.validate_rules rules`
