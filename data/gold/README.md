# İnsan altın tablosu (Kart 1.6, K24, K112, K115)

Bu klasör seçimi, boş şablonu ve **onaylı insan altınını** (`human_gold_25.json`, 2026-11-17, Kart 1.6 `[DONE]`) içerir. Değerler opus ajan ön-dolumudur; üç bağımsız inceleme ve yazar onayından geçti (K139, K146-K149; R9 sapması, K148). Büyük modelin KÜB taslağı (Kart 1.7) bu tabloyla ölçülür.

| Dosya | İçerik |
|---|---|
| `selection.json` | tohum (20261116), yöntem cümlesi; `p18_documents` (5), `random_documents` (20), `development_documents` (27); her belgede `document_id`, `active_ingredient`, `text_path` |
| `human_gold_25.template.json` | boş iskelet (K116): `meta` + `documents` (anahtar = belge kimliği, 25 anahtar, sıra: önce 5 P18, sonra 20 rastgele; değer = `KubRule`); `gold_selection` ile yeniden üretilir |
| `human_gold_25.json` | **onaylı altın** (aynı biçim, dolu); okuma kuralları D1-D21 (`kub_extract.md`, K140-K143, K146) |
| `human_gold_25.notes.json` | belirsizlik ve **null gerekçesi** notları (K144); `{"<document_id>": [{field, rule_no, note}]}` (`kub_extract.md` §6) |
| `p18_comparison.md` | P18 ikinci okumasıyla böbrek alanı uyumu (bilgi amaçlı, K145): `uv run python -m rxlab.parsers.gold_compare` |

Üretim: `uv run python -m rxlab.parsers.gold_selection` (aynı çıktıyı verir).

## Belgeler nereden

- 5 belge: P18'de iki okumanın ayrıştığı belgeler (emicizumab, risdiplam, etanersept, pembrolizumab: tür farkı; tamsulosin: alan farkı). Adlar tez §3.2 satır 521'den.
- 20 belge: P18'in okuduğu 52 metinli KÜB'ün kalan 47'sinden tohumlu rastgele örneklem.
- Kalan 27 belge geliştirme kümesidir; altın tabloya girmez.
- ii-U/iii sınır kılavuz kuralı (Kart 1.6.b) bu klasörün işi değildir; bkz. tez P18 bölümü ve pano Kart 1.6.b.

## Nasıl doldurulur

1. Her `documents` anahtarı için `selection.json`'daki aynı kimlikli belgenin `text_path` metnini oku.
2. Kart 1.6.c: böbrek alanları (`measure`, `bands`, `normal_max_mg_per_day`); yalnız belgeden.
3. Kart 1.6.d: K38 alanları: `lab`, `pregnancy` (§4.6), `hypersensitivity` (§4.3), `interactions` (§4.5), `indication`, `condition`.
4. Kart 1.6.e: her satırda `source` = `"KÜB §4.x, s.N"`; `kub_date` KÜB'ün tarihi.
5. `meta`: `source` ve `rule_version_date` şablonda boş bırakıldı (tarih uydurulmadı); yazar KÜB hattının gerçek değerleriyle doldurur. Boş şablon doğrulamadan geçmez; bu beklenir.
6. `field_sources` (K122): doldurduğun her alan için bir kayıt; anahtar alan yolu (`measure`, `pregnancy`; liste öğesi için `bands[0]`, `lab[1]`), değer `{section, page, quote}`. `quote` KÜB metninden birebir alınır; yalnız boşluk dizileri (satır kırılması) tek boşluğa insebilir, harf, noktalama, rakam ve büyük/küçük harf aynen kalır. `page` verilirse alıntı o sayfada olmalıdır. `active_ingredient`, `kub_date`, `source`, `conflicts` kanıt istemez. Denetim: `uv run python -m rxlab.parsers.kub_evidence_check <kural.json> <kub_metni.txt>`.
7. Aynı etken adı birden çok belgede geçer (ibuprofen, spironolakton, gabapentin). K116: insan altını belge bazlıdır; her belge kendi anahtarıyla ayrı satırdır, `KubTable`'ın etken benzersizliği (K8) burada uygulanmaz.

## Gerekçeli `null`

Şemada gerekçe alanı yok. K144: gerekçeler `human_gold_25.notes.json`'dadır (ayrı `null_reasons.json` yok); `normal_max_mg_per_day` ya da `pregnancy` null, ya da `bands` boşsa o alanda not bulunur. Gerekçesiz `null` kabul edilmez.

## Doğrulama

```bash
uv run python -m rxlab.parsers.gold_selection validate data/gold/human_gold_25.json
```

`meta` → `TableMeta`, her belge → `KubRule`, anahtar kümesi `selection.json`'daki 25 kimlikle birebir; ilk hatada belge kimliğiyle hata verir (çıkış kodu 0 ise uygundur). Onaylı dosya `human_gold_25.json`'dır; doldurma yolu (ajan ön-dolumu + yazar onayı) `meta.source`'ta ve K139/K148'de kayıtlıdır (R9).
