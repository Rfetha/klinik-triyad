# K14: KÜB taslak çıkarımının alan bazında doğruluğu (Kart 1.7.f, 2027-01 kontrol noktası)

**Sonuç: negatif.** Beş gruptan ikisi (etkileşim %42,9; lab %22,2) K135 eşiği %85'in altında. Kullanıcı kararı (2026-11-17, K152): tez §8 yedeği uygulanır, kapsam ~50 ilaca iner ve elle kodlanır.

- Altın: `data/gold/human_gold_25.json` (Kart 1.6, 25 belge; ölçümde değiştirilmedi).
- Taslak: `rules/kub/taslak/` (K150: D1-D21'li kılavuz `src/rxlab/parsers/prompts/kub_extract.md`, 5 sonnet okuyucu × 5 belge; validate 25/25, metinde bulunmayan alıntı 0).
- Doğruluk tanımı: K151 (`src/rxlab/parsers/kub_accuracy.py` docstring'i), ölçümden önce sabitlendi.
- Yeniden üretim: `uv run python -m rxlab.parsers.kub_accuracy --gold data/gold/human_gold_25.json --drafts rules/kub/taslak --out reports/kub-k14.md` (yalnız tablo kısmını üretir; aşağıdaki tanı bölümleri elle eklendi).

## Sonuç tablosu

Eşik: %85 (grup bazında, K135)

| Grup | Eşleşen | Karşılaştırılan | Doğruluk | Durum |
|---|---|---|---|---|
| renal | 80 | 94 | %85.1 |  |
| lab | 2 | 9 | %22.2 | DÜŞÜK |
| pregnancy | 25 | 25 | %100.0 |  |
| hypersensitivity | 26 | 30 | %86.7 |  |
| interaction | 200 | 466 | %42.9 | DÜŞÜK |

| Belge | renal | lab | pregnancy | hypersensitivity | interaction |
|---|---|---|---|---|---|
| alendronik-asit_761683161a003788 | 4/4 | 0/0 | 1/1 | 1/1 | 2/4 |
| emicizumab_830aed8ccb5963e4 | 5/5 | 0/0 | 1/1 | 1/1 | 4/6 |
| etanersept_f0b73df9eea482ff | 2/2 | 0/0 | 1/1 | 1/1 | 3/5 |
| feksofenadin_befb6fbe8994b978 | 2/2 | 0/0 | 1/1 | 0/0 | 1/5 |
| filgrastim-rekombinant-insan-g_3ef0fa219ff6019a | 3/3 | 0/0 | 1/1 | 1/1 | 1/7 |
| gabapentin_e0dfc731a44c6c7e | 6/7 | 0/0 | 1/1 | 1/1 | 5/7 |
| gabapentin_f66466dec0bdbb93 | 6/7 | 0/0 | 1/1 | 1/1 | 1/8 |
| gefitinib_de8a1e834a802984 | 4/4 | 0/0 | 1/1 | 1/1 | 17/26 |
| gentamisin_04e0fa2fed5fa8d2 | 4/9 | 0/0 | 1/1 | 2/2 | 16/16 |
| ibuprofen_466a1c985270dc16 | 3/3 | 0/0 | 1/1 | 2/4 | 14/57 |
| ibuprofen_a8468ca7d015bf59 | 3/3 | 0/0 | 1/1 | 2/4 | 12/54 |
| konestat-alfa-rhc1inh_6d8672f518bbbc45 | 2/2 | 0/0 | 1/1 | 1/1 | 0/2 |
| levokloperastin-fendizoat_16b3fe37fd077a93 | 2/2 | 0/0 | 1/1 | 1/1 | 3/5 |
| pembrolizumab_5575e1b5a8d1c258 | 4/4 | 0/4 | 1/1 | 1/1 | 2/3 |
| pemetrekset-hemipentahidrat_032c4b5e1b1079c3 | 4/4 | 0/0 | 1/1 | 1/1 | 12/21 |
| pirazinamid_91152a81ece3cfa8 | 3/3 | 2/3 | 1/1 | 1/1 | 4/12 |
| risdiplam_98cba75cdc1f03a6 | 1/2 | 0/0 | 1/1 | 1/1 | 0/3 |
| siklobenzaprin_4de92979c9dc62da | 2/2 | 0/0 | 1/1 | 0/0 | 8/15 |
| silodosin_a111599e0901358c | 4/5 | 0/0 | 1/1 | 1/1 | 3/18 |
| skopolamin-n-butil_757d6e4f74677c53 | 2/2 | 0/0 | 1/1 | 1/1 | 11/18 |
| spironolakton_46b323315df23e19 | 3/3 | 0/1 | 1/1 | 1/1 | 20/37 |
| spironolakton_7828cad9b8a8a870 | 3/3 | 0/1 | 1/1 | 1/1 | 18/43 |
| tamsulosin_d71eacfe08e5078b | 3/3 | 0/0 | 1/1 | 1/1 | 5/7 |
| venlafaksine_2af1ea7ca1e2472e | 3/4 | 0/0 | 1/1 | 1/1 | 22/39 |
| vilazodon_61f3bbdc40277c3b | 2/6 | 0/0 | 1/1 | 1/1 | 16/48 |

## Tanı (bilgi amaçlı; sayıyı değiştirmez, K151 sabit)

**Etkileşim.** Altında 347, taslakta 319 öğe var. 200'ü (partner, eylem) olarak birebir eşleşiyor. Kalan uyumsuzlukların dağılımı:

| Tür | Öğe |
|---|---|
| Yalnız ad yazımı farkı (`normalize_name` sonrası eşleşir: harf, çekim eki, kesme işareti) | 66 |
| Aynı partner, farklı eylem | 2 |
| Altında var, taslakta yok | 79 |
| Taslakta fazla | 51 |

Ad normalize edilseydi oran (200+66)/(347+319-266) = %66,5 olurdu; yine eşiğin altında. Asıl kayıp, hangi cümlenin etkileşim çifti sayılacağı kararıdır: sınıf örnekleri, risk faktörü listeleri ve PK istisnaları (K140-3/6, K141-10, K142-13/14, D19). Kılavuz bu kuralları yazılı olarak içeriyordu, yine de okuyucular arasında uygulama farkı oldu.

**Lab (n=9).** Uyumsuzluklar sistematik. Pembrolizumab'ın §4.2 Tablo 1 eşikleri (CRE, AST, ALT, TBil; 4 öğe) taslakta yok: okuyucu bunları CTCAE derecesine bağlı toksisite yönetimi saydı. Spironolakton ×2 K >5 mEq/L (2 öğe) taslakta yok: kılavuz "birim dönüştürme" diyor, altında ise K149-1 belgeye özgü kararıyla yazıldı. Pirazinamid'deki fazladan ALT [3,5) WARN satırını altında K147-2 (belgeye özgü) silmişti. Örneklem küçük, oran oynak.

**Aşırı duyarlılık.** 4 uyumsuzluğun hepsi ibuprofen ×2'de "NSAİİ'ler" yazımındaki düz ve kıvrık kesme işareti farkı (`'` / `’`).

**Böbrek.** %85,1, eşiğin hemen üstünde (80/94). Kayıplar gentamisin (4/9, sütun kaymalı CrCl tablosu), vilazodon (2/6, sözel bant), gabapentin ×2, silodosin, risdiplam ve venlafaksin'de toplanıyor.

## Sınırlar

- **R9 / K139:** Altın ile taslak aynı kılavuzdan ve aynı model ailesinden (Claude) gelir; altın opus ön-dolum + yazar onayıdır, 90 madde ajan kararıdır (K148). Uyum bu yüzden yukarı yanlı olabilir. Ölçülen negatif sonuç bu yanlılığa rağmen çıktı.
- Okuyucu sapmaları (kılavuza göre): gefitinib'de CYP3A4 için §4.5 yazımı alındı (kılavuz ilk geçeni söyler); gentamisin "diger aminoglikozitlere" kırpıldı, siklobenzaprin ve gabapentin partnerleri kök biçime indirildi (K147-3 harfi harfine değil). Bunlar kılavuzun okuyucuya bağlı uygulanmasının örnekleridir.
- `kub_date` 25 belgenin 24'ünde null (§10 başlığı boş); gruplara girmez.

## Maliyet (K150 turu, `reports/kub-extract-cost.json` round=K150)

25 belge, 5 okuyucu (sonnet): belge başı süreler toplamı 1.173 sn; en uzun ajan duvar süresi 334 sn; toplam 868.810 token.
