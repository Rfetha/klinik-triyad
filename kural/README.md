# kural/

Ayrıştırıcıların ürettiği, sürüm tarihli JSON kural tabanları (`kural_surum_tarihi`, K31). Şemaları `sema/` altında.

- SUT EK-4/D, EK-4/E, EK-4/A; ilaç kimliği (marka → etken madde → ATC); Özarda; EUCAST; skor kılavuzu (Kart 1.1)
- `kub/taslak/`: büyük model KÜB taslakları; `kub/onayli/`: insan onaylı KÜB kuralları (Kart 1.7)
- `archive/`: ilaç kimliği birleşik dosyasının kaynak tabloları (`ilac_ilaclardb_ham`, `ilac_etken_duzeltme_onayli`, `ilac_kub_farkli_onayli`, `ilac_tutarlilik_denetim`); yeni onaylar buradaki ilgili dosyaya yazılır, birleşik dosya bunlardan üretilir. Şema eşlemesi dosya adıyladır (`validate_kural` bu klasörü de tarar).
