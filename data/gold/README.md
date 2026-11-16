# İnsan altın tablosu (Kart 1.6, K24, K112, K115)

Bu klasör yalnız **seçimi ve boş şablonu** içerir. Hiçbir KÜB değeri burada hazır yazılmadı; değerleri yazar belgeden elle doldurur (R9). Büyük modelin KÜB taslağı (Kart 1.7) bu tabloyla ölçülür.

| Dosya | İçerik |
|---|---|
| `selection.json` | tohum (20261116), yöntem cümlesi; `p18_documents` (5), `random_documents` (20), `development_documents` (27); her belgede `document_id`, `active_ingredient`, `text_path` |
| `human_gold_25.template.json` | `kub.schema.json` biçiminde iskelet: `meta` + 25 `rules` (sıra: önce 5 P18, sonra 20 rastgele). Yalnız `active_ingredient` dolu |

Üretim: `uv run python -m rxlab.parsers.gold_selection` (aynı çıktıyı verir).

## Belgeler nereden

- 5 belge: P18'de iki okumanın ayrıştığı belgeler (emicizumab, risdiplam, etanersept, pembrolizumab: tür farkı; tamsulosin: alan farkı). Adlar tez §3.2 satır 521'den.
- 20 belge: P18'in okuduğu 52 metinli KÜB'ün kalan 47'sinden tohumlu rastgele örneklem.
- Kalan 27 belge geliştirme kümesidir; altın tabloya girmez.
- ii-U/iii sınır kılavuz kuralı (Kart 1.6.b) bu klasörün işi değildir; bkz. tez P18 bölümü ve pano Kart 1.6.b.

## Nasıl doldurulur

1. Her kural için `selection.json`'daki aynı sıradaki belgenin `text_path` metnini oku.
2. Kart 1.6.c: böbrek alanları (`measure`, `bands`, `normal_max_mg_per_day`); yalnız belgeden.
3. Kart 1.6.d: K38 alanları: `lab`, `pregnancy` (§4.6), `hypersensitivity` (§4.3), `interactions` (§4.5), `indication`, `condition`.
4. Kart 1.6.e: her satırda `source` = `"KÜB §4.x, s.N"`; `kub_date` KÜB'ün tarihi.
5. `meta`: `source` ve `rule_version_date` şablonda boş bırakıldı (tarih uydurulmadı); yazar KÜB hattının gerçek değerleriyle doldurur. Şablon `null`/boş değerler yüzünden şemadan geçmez; bu beklenir.
6. Aynı etken adı birden çok belgede geçer (ibuprofen, spironolakton, gabapentin: 25 satırda 22 farklı etken). Şema etken başına tek kural ister (K8); bu satırlar için yazar hangisinin tutulacağını belirler ve kullanıcıya bildirir.

## Gerekçeli `null`

Şemada gerekçe alanı yok. Öneri (yazarın onayına kalır): `data/gold/null_reasons.json`, `{"<etken>": {"<alan>": "<neden>"}}` biçiminde; gerekçesiz `null` kabul edilmez. Onaylanmazsa alternatif: bu README'de tablo.

## Doğrulama

```bash
uv run python -m rxlab.contracts.validate kub data/gold/human_gold_25.json
```

Çıkış kodu 0 ise şemaya uygundur. Doldurulan dosya `human_gold_25.json` adıyla kaydedilir; yazarın elle doldurduğu not edilir (R9).
