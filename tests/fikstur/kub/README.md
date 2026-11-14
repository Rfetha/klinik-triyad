# KÜB fikstürü (kural tabanı DEĞİL)

Test fikstürüdür; üretim kural tabanı Kart 1.7'den gelir. Tezdeki tablo değerleri örnektir (CLAUDE.md kural 3); gerçek değer yalnız pilot metinlerinden alındı. Üst veri tarihi 2026-08-25 (en yeni metformin KÜB'ü, `pilotlar/kub/data/manifest.json`).

| Etken | Durum | Kaynak (pilotlar/kub/) | Bölüm / sayfa |
|---|---|---|---|
| metformin | gerçek | data/altin.json metformin_342ded9d0e221b1e; txt/metformin_342ded9d0e221b1e.txt (Diaformin) | §4.2 sayfa 2 (satır 86), §4.3 |
| gabapentin | gerçek | data/altin.json gabapentin_5d29ff6457f67300; txt/gabapentin_5d29ff6457f67300.txt (Gabateva) | §4.2 Tablo 2, sayfa 3 (satır 154-170); dipnot a sayfa 4 |
| ibuprofen | gerçek | data/altin.json ibuprofen_ed4eacc211abfcb2; txt/ibuprofen_ed4eacc211abfcb2.txt (Dufen, 2020-02-06) | §4.3 sayfa 2 (satır 99) |
| spironolakton | kısmen gerçek | txt/spironolakton_21c7af3d57526547.txt (Aldactone-A) | §4.3 sayfa 3 (satır 132); K lab kuralı örnek amaçlı |
| dabigatran | kısmen gerçek | data/altin.json dabigatran_d4c3140179acb4b9 (Pradaxa) | kontr 30 CrCl; 30-50 yalnız `kosul` |

Gabapentin: Tablo 2 sınırları 80/50/30/15; günlük doz sınırları 3600/1800/900/600/300. Dipnot "<79" ile tablonun "≥80" sınırı 1 birim çelişir; bant sınırı olarak tablo esas alındı (`cakisma` alanında).

## Örnek amaçlı kurallar (KÜB metni yok)

dapagliflozin, varfarin, kolsisin, klaritromisin, verapamil, amoksisilin, deksketoprofen, diklofenak, metoprolol. Ayrıca spironolakton'un K lab kuralı ("K > ÜSN" yorumu, Ö7). `sinif_etken_fikstur.json` tümüyle örnek amaçlıdır.
