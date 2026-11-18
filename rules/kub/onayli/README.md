# Onaylı KÜB kuralları (K153, K162 ve K166 a/b/c kapsamları, 249 etken)

Kaynak kuralı (K153, K159): etken başına esas KÜB (`rules/kub/primary.json`) ön-dolum belgesi varsa `rules/kub/on_dolum/` dosyası (33, K153 kapsamı), yoksa insan altını `data/gold/human_gold_25.json` (17); K162 kapsamı (`rules/kub/scope_k162.json`) 50 etkenin hepsi `rules/kub/on_dolum_k162/` dosyasıdır (kaynak adı `on_dolum_k162`). K166 partileri `rules/kub/scope_k166{a,b,c}.json` ve `rules/kub/on_dolum_k166{a,b,c}/` (kaynak adları `on_dolum_k166a/b/c`; 50 + 49 + 50). Toplam 17 altın + 33 + 50 + 50 + 49 + 50 = 249. Kapsam öğesi `doc_id_override` taşırsa belge `primary.json` yerine o olur (K169-1: trimetazidin). `kub_scope_batch.py` bu alanı üretmez; scope_k166c.json yeniden üretilirse alan elle geri eklenmeli. Etken → kaynak eşlemesi `_sources.json`. Kaynak adı kapsam etkeninden farklıysa `active_ingredient` kapsam etkeni yazılır (K159-2).

Yeniden üretim (dizini baştan yazar): `uv run python -m rxlab.parsers.kub_approved build`

Onay kaydı: `reports/kub-onay-k153/`; K162 onayı K164 ve `rules/kub/on_dolum_k162/`.
