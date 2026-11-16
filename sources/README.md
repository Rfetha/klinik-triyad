# sources/

İndirilen ham kaynaklar. **Git dışıdır** (yalnız bu dosya izlenir); hepsi yeniden indirilebilir.

| Alt klasör | Kaynak | Kart |
|---|---|---|
| `kub/pdf/`, `kub/txt/` | TİTCK KÜB belgeleri ve çıkarılmış metinleri | 1.7 |
| `ilaclardb/` | TABİP ilaclardb (CC0, `ilac.json`) | 1.1 |
| `sut/` | SUT ve ekleri (EK-4/D'nin .doc aslı, EK-4/E, EK-4/A) | 1.1 |
| `eucast/` | EUCAST klinik sınır değer tabloları (tek sürüm, K40) | 1.1 |
| `ozarda/` | Özarda 2014 (CCLM) Türk referans aralıkları | 1.1 |
| `dergipark/` | DergiPark olgu sunumları (gerçek dil dilimi) | ÇK.1 |

Pilot indirme betikleri: `pilots/kub/scripts/indir.py`, `pilots/kub_genis/scripts/indir.py`, `pilots/dergipark/scripts/fetch_articles.py`. Üretim karşılıkları ilgili kartta `src/rxlab/parsers/` altına gelir.
