# runs/

Eğitim ve değerlendirme koşuları: koşu başına bir klasör, ad `sft-<YYYYMMDD>[-<ad>]` (ör. `sft-20261120-1034` ilk SFT, `sft-20261124-v2` 2 epok, `sft-20261124-v2e1` 1 epok) ya da ölçüm için `modal-probe/`. İçinde `config.json`, `summary.json`, `eval/` (rapor ve önbellek) ve günlük dosyaları git'tedir. `*/adapter/` (LoRA ağırlıkları) git dışıdır; Modal koşularının adaptör ve ara kayıtları Modal volume `rxlab-runs`'tadır. Birleştirilmiş checkpoint ve GGUF `ckpt/` altındadır (git dışı).
