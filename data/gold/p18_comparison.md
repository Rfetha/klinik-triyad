P18 ikinci okuması LLM okumasıdır (R9); bu tablo doğruluk değil, uyum bilgisidir. Eşleme K145: azalt = DOSE_LIMIT (yoksa WARN) bantlarının en büyük upper'ı; altın P18'den tam 1 büyükse 'yön farkı' (yarı açık bant, K140-7).

Hücre: eşitse `değer ✓`, boşsa `-`, aksi halde `altın / P18`.

| belge | tur | kontr | azalt | azalt_maks | normal | birim |
|---|---|---|---|---|---|---|
| emicizumab_830aed8ccb5963e4 | ii-U | - | - | - | - | GFR / - |
| risdiplam_98cba75cdc1f03a6 | ii-U | - | - | - | 5.0 / - | - |
| etanersept_f0b73df9eea482ff | ii-U | - | - | - | - | - |
| pembrolizumab_5575e1b5a8d1c258 | ii-U | - | - | - | - | GFR / - |
| tamsulosin_d71eacfe08e5078b | i-B | - | 10.0 / - | - | 0.4 ✓ | CrCl ✓ |
| filgrastim-rekombinant-insan-g_3ef0fa219ff6019a | iii | - | - | - | - | GFR / - |
| vilazodon_61f3bbdc40277c3b | iii | - | - | - | 40.0 / - | GFR / - |
| spironolakton_46b323315df23e19 | i-E | - / - | - | - | - / 400 | SCr ✓ |
| levokloperastin-fendizoat_16b3fe37fd077a93 | ii-U | - | - | - | - | - |
| ibuprofen_a8468ca7d015bf59 | i-E | 30.0 ✓ | - | - | 2400.0 ✓ | GFR ✓ |
| pemetrekset-hemipentahidrat_032c4b5e1b1079c3 | i-E | - | 45.0 / - | - | - | CrCl ✓ |
| ibuprofen_466a1c985270dc16 | i-E | 30.0 ✓ | - | - | 2400.0 ✓ | GFR ✓ |
| siklobenzaprin_4de92979c9dc62da | ii-U | - | - | - | - | - |
| alendronik-asit_761683161a003788 | i-E | - | 36.0 / - | - | - | CrCl ✓ |
| spironolakton_7828cad9b8a8a870 | i-E | - / - | - | - | - / 400 | SCr ✓ |
| feksofenadin_befb6fbe8994b978 | ii-U | - | - | - | 180.0 / - | - |
| skopolamin-n-butil_757d6e4f74677c53 | ii-U | - | - | - | - | - |
| pirazinamid_91152a81ece3cfa8 | i-E | - | 30.0 ✓ | - | 3000.0 ✓ | CrCl ✓ |
| silodosin_a111599e0901358c | i-E | - | 51.0 / 50 | [] / [4] | 8.0 ✓ | CrCl ✓ |
| konestat-alfa-rhc1inh_6d8672f518bbbc45 | iii | - | - | - | - | - |
| gabapentin_e0dfc731a44c6c7e | i-E | - | 80.0 ✓ | [1800.0, 900.0, 600.0, 300.0] ✓ | 3600.0 ✓ | CrCl ✓ |
| gentamisin_04e0fa2fed5fa8d2 | i-E | - | 31.0 / 70 | [80.0] / [160, 80, 40] | - | CrCl ✓ |
| gabapentin_f66466dec0bdbb93 | i-E | - | 80.0 ✓ | [1800.0, 900.0, 600.0, 300.0] ✓ | 3600.0 ✓ | CrCl ✓ |
| venlafaksine_2af1ea7ca1e2472e | i-E | - | 71.0 / 70 | - | - / 375 | GFR ✓ |
| gefitinib_de8a1e834a802984 | i-B | - | 21.0 / - | - | 250.0 ✓ | CrCl ✓ |

Alan başına sayılar:

- kontr: eşit 2, farklı 0, yön farkı 0, ikisi de boş 21, karşılaştırılamaz 2
- azalt: eşit 3, farklı 5, yön farkı 2, ikisi de boş 15, karşılaştırılamaz 0
- azalt_maks: eşit 2, farklı 2, yön farkı 0, ikisi de boş 21, karşılaştırılamaz 0
- normal: eşit 8, farklı 6, yön farkı 0, ikisi de boş 11, karşılaştırılamaz 0
- birim: eşit 14, farklı 4, yön farkı 0, ikisi de boş 7, karşılaştırılamaz 0

Notlar:

- spironolakton_46b323315df23e19 kontr: yukarı yönlü kontrendikasyon bandı var; P18'de karşılığı yok
- spironolakton_7828cad9b8a8a870 kontr: yukarı yönlü kontrendikasyon bandı var; P18'de karşılığı yok
