# sources/

İndirilen ham kaynaklar. **Git dışıdır** (yalnız bu dosya izlenir); hepsi yeniden indirilebilir.

| Alt klasör | Kaynak | Kart |
|---|---|---|
| `kub/pdf/`, `kub/txt/` | TİTCK KÜB belgeleri ve çıkarılmış metinleri | 1.7 |
| `ilaclardb/` | TABİP ilaclardb (CC0, `ilac.json`) | 1.1 |
| `sut/` | SUT ve ekleri (EK-4/D'nin .doc aslı, EK-4/E, EK-4/A) | 1.1 |
| `eucast/` | EUCAST klinik sınır değer tabloları (tek sürüm, K40) | 1.1 |
| `ozarda/` | Özarda 2014 (CCLM) Türk referans aralıkları | 1.1 |
| `dergipark/` | DergiPark olgu sunumları (gerçek dil dilimi); **diskte yok** (2026-12-03), pilot betiğiyle yeniden indirilir | ÇK.1 |
| `esc/` | ESC AF kılavuzları 2024 ve 2020 (risk skorları, K51); `KAYNAK.txt` sha256 | — |
| `literatur/` | KDIGO 2024, CKD-EPI 2021 (Inker), Delanaye 2017, Pisters 2010, Khan 2022 vb.; `MANIFEST.md` sha256 | — |
| `who_atc/` | WHO ATC/DDD sayfaları (1.297 kod + ek grup sayfaları), `parsers/atc_who.py` okur | 1.1 |
| `who_inn/` | WHO INN tuz/radikal listesi (2015), `tools/rule_checks.py` kaynağı | — |
| `fda_ddi/` | FDA ilaç etkileşimi tablo sayfaları (erişim 2026-11-16, `SOURCE.txt`) | — |

Pilot indirme betikleri: `pilots/kub/scripts/indir.py`, `pilots/kub_genis/scripts/indir.py`, `pilots/dergipark/scripts/fetch_articles.py`. Üretim karşılıkları ilgili kartta `src/rxlab/parsers/` altına gelir.
