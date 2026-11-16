# schemas/

JSON Schema dosyaları (Kart 1.5). Elle düzenlenmez: `src/rxlab/contracts/` altındaki Pydantic modellerinden üretilir ve bir test ikisinin aynı kaldığını denetler.

| Dosya | Model | Ne için |
|---|---|---|
| `reading.schema.json` | `Reading` | 1. çağrının JSON'u; llama-server'da `json_schema` olarak zorlanır |
| `kub.schema.json` | `KubTable` | KÜB kural dosyaları (`rules/kub/`, `tests/fixtures/kub/`) |
| `table_meta.schema.json` | `TableMeta` | her kural tablosunun ortak üst verisi (geçerlilik aralığı, K52) |
| `tool_output.schema.json` | `ToolOutput` | aracın çıktısı (bulgular, değerler) |
| `decision.regex.md` | `parse_decision` | 2. çağrının metin biçimi (elle yazılır) |

Kural tablolarının ve ilaç kimliği dosyalarının şemaları da burada, dosya adıyla eşleşir (`ek4d.schema.json`, `drug_identity.schema.json` vb.).

- Üretmek: `uv run python -m rxlab.contracts.generate_schemas`
- Doğrulamak: `uv run python -m rxlab.contracts.validate <şema adı> <dosya>...`
- `examples/<şema adı>.example.json`: şemadan geçmesi gereken örnek belgeler.
