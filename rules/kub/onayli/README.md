# Onaylı KÜB kuralları (K153 kapsamı, 50 etken)

Kaynak kuralı (K153, K159): etken başına esas KÜB (`rules/kub/primary.json`) ön-dolum belgesi varsa `rules/kub/on_dolum/` dosyası (33), yoksa insan altını `data/gold/human_gold_25.json` (17). Etken → kaynak eşlemesi `_sources.json`. Kaynak adı kapsam etkeninden farklıysa `active_ingredient` kapsam etkeni yazılır (K159-2).

Yeniden üretim (dizini baştan yazar): `uv run python -m rxlab.parsers.kub_approved build`

Onay kaydı: `reports/kub-onay-k153/`.
