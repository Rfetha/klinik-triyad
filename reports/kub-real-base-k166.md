# Gerçek taban ölçümü: K166 ilerlemesi (a ve b birleştirildi)

Komut: `uv run python -m rxlab.parsers.kub_base_measure` (taban `rules/kub/kub.json`). Önceki: K165 sonrası (100 etken, `reports/kub-real-base-k162.md`). Başlangıç %31,8, tahmin (tüm dört parti) %56,0.

## a ve b sonrası (199 etken: 17 altın + 33 + 50 K162 + 50 K166a + 49 K166b)

| Ölçü | K165 sonrası (100) | a+b sonrası (199) |
|---|---|---|
| etkeni olan ürün | 6.957 | 6.957 |
| en az bir etkeni kurallı ürün | 2.213 (%31,8) | 3.291 (%47,3) |
| tüm etkenleri kurallı ürün | 1.898 (%27,3) | 2.959 (%42,5) |
| benzersiz etken kökü | 1.436 | 1.406 |
| kuralı olan etken kökü | 93 (%6,5) | 190 (%13,5) |
| sözel bant etkeni (alt sınır) | 15 / 100 | 39 / 199 |
| etkileşim partneri eşleşmeyen | 1.264 / 2.543 (%49,7) | 2.362 / 4.671 (%50,6) |
| kimlikte "ilaç adı belirsiz" KÜB etkeni | 3 | 10 |

Notlar:
- b partisi 50 değil 49 etken: alendronat tabandaki `alendronik_asit` ile aynı ATC (M05BA04), mükerrer sayılıp düşürüldü (K168-3). Yeri a-d bitince sondaki sıradan bir etkenle doldurulur.
- "İlaç adı belirsiz" 10 etken: budesonid, flurbiprofen, metotreksat (K165'ten kalan) + yeni 7: atropin, benzidamin, fentanil, lidokain, metronidazol, ornidazol, salbutamol. Hepsi birden çok yol/formda (sistemik + topikal/inhalasyon/oftalmik) ürünü olan etkenler. Bu etkenlerde RENAL bulgusu RULE_MISSING "ilaç adı belirsiz" olur. K163/K165 emsali önek elemesi ayrı karar; yazara aittir (4 parti bitince birlikte ele alınır).
- Ürün kapsamı = etkeni bilinen ürünlerden en az bir etkeni kurallı olanların oranı.

## Doğrulama
`validate_rules` 18 OK / 0 HATA; `pytest tests/tools tests/verifier tests/parsers`: 1540 passed, 6 xfailed (K160 strict xfail'lar, değişmedi); `ruff check` ve `ruff format --check` temiz.

## c sonrası (249 etken: 17 altın + 33 + 50 K162 + 50 K166a + 49 K166b + 50 K166c)

| Ölçü | a+b sonrası (199) | a+b+c sonrası (249) |
|---|---|---|
| en az bir etkeni kurallı ürün | 3.291 (%47,3) | 3.660 (%52,6) |
| tüm etkenleri kurallı ürün | 2.959 (%42,5) | 3.318 (%47,7) |
| kuralı olan etken kökü | 190 / 1.406 (%13,5) | 235 / 1.394 (%16,9) |
| etkileşim partneri eşleşmeyen | 2.362 / 4.671 (%50,6) | 3.021 / 5.986 (%50,5) |
| kimlikte "ilaç adı belirsiz" KÜB etkeni | 10 | 10 (aynı liste) |

Notlar:
- Trimetazidin esas belgesi (Carmetadin) bozuk OCR olduğu için K169-1 ile Vastarel belgesinden kodlandı; kapsam öğesinde `doc_id_override` (primary.json üretilmiş dosya, dokunulmadı). `kub_scope_batch` yeniden üretilirse bu alan elle geri eklenmeli.
- Doğrulama: `validate_rules` 18 OK / 0 HATA; `pytest tests/tools tests/verifier tests/parsers` 1541 passed, 6 xfailed; `ruff check` ve `format --check` temiz.

## d sonrası, K166 son durum (296 etken: 17 altın + 33 + 50 K162 + 50 K166a + 49 K166b + 50 K166c + 47 K166d)

| Ölçü | K165 sonrası (100) | a+b+c (249) | K166 sonu (296) |
|---|---|---|---|
| en az bir etkeni kurallı ürün | 2.213 (%31,8) | 3.660 (%52,6) | 3.894 (%56,0) |
| tüm etkenleri kurallı ürün | 1.898 (%27,3) | 3.318 (%47,7) | 3.564 (%51,2) |
| kuralı olan etken kökü | 93 / 1.436 (%6,5) | 235 / 1.394 (%16,9) | 278 / 1.384 (%20,1) |
| etkileşim partneri eşleşmeyen | 1.264 / 2.543 (%49,7) | 3.021 / 5.986 (%50,5) | 3.522 / 6.969 (%50,5) |
| kimlikte "ilaç adı belirsiz" KÜB etkeni | 3 | 10 | 10 (aynı liste) |

Notlar:
- Ürün kapsamı tahmini (%56,0, `kub_scope_batch` seçimi) tuttu: %56,0.
- 296 etken: 200 hedefinden 4 mükerrer düştü (alendronat, ibandronat, metilprednizolon, hiyosin-n-butilbromür; K168-3, `reports/kub-onay-k166d/C.md`).
- "İlaç adı belirsiz" 10 etken K170-6 gereği üretici havuzundan çıkarılır.
- Doğrulama: `validate_rules` 18 OK / 0 HATA; `pytest tests/tools tests/verifier tests/parsers` 1541 passed, 6 xfailed; `ruff check` ve `format --check` temiz.
