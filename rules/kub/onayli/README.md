# Onaylı KÜB kuralları (K153 ve K162 kapsamları, 100 etken)

Kaynak kuralı (K153, K159): etken başına esas KÜB (`rules/kub/primary.json`) ön-dolum belgesi varsa `rules/kub/on_dolum/` dosyası (33, K153 kapsamı), yoksa insan altını `data/gold/human_gold_25.json` (17); K162 kapsamı (`rules/kub/scope_k162.json`) 50 etkenin hepsi `rules/kub/on_dolum_k162/` dosyasıdır (kaynak adı `on_dolum_k162`). Toplam 17 altın + 33 + 50 = 100. Etken → kaynak eşlemesi `_sources.json`. Kaynak adı kapsam etkeninden farklıysa `active_ingredient` kapsam etkeni yazılır (K159-2).

Yeniden üretim (dizini baştan yazar): `uv run python -m rxlab.parsers.kub_approved build`

Onay kaydı: `reports/kub-onay-k153/`; K162 onayı K164 ve `rules/kub/on_dolum_k162/`.
