# sema/

JSON Schema dosyaları (Kart 1.5). Elle düzenlenmez: `src/rxlab/sozlesme/` altındaki Pydantic modellerinden üretilir ve bir test ikisinin aynı kaldığını denetler.

| Dosya | Model | Ne için |
|---|---|---|
| `okuma.schema.json` | `Okuma` | 1. çağrının JSON'u; llama-server'da `json_schema` olarak zorlanır |
| `kub.schema.json` | `KubTablosu` | KÜB kural dosyaları (`kural/kub/`, `tests/fikstur/kub/`) |
| `kural_tablo.schema.json` | `TabloUstVeri` | her kural tablosunun ortak üst verisi (geçerlilik aralığı, K52) |
| `arac_cikti.schema.json` | `AracCiktisi` | aracın çıktısı (bulgular, değerler) |
| `karar.regex.md` | `ayristir_karar` | 2. çağrının metin biçimi (elle yazılır) |

- Üretmek: `uv run python -m rxlab.contracts.generate_schemas`
- Doğrulamak: `uv run python -m rxlab.contracts.validate <şema adı> <dosya>...`
- `ornekler/<şema adı>.<ad>.json`: şemadan geçmesi gereken örnek belgeler.
