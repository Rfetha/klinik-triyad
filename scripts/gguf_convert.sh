#!/usr/bin/env bash
# HF safetensors'u llama.cpp ile önce bf16 GGUF'a, sonra (varsayılan Q4_0) kuantize eder (P3 ile aynı yol; 1.4.g'de ckpt1 için de).
# Kullanım: bash scripts/gguf_convert.sh <hf_model_dizini> <cikti.gguf> [kuantizasyon=Q4_0]
#   kuantizasyon=bf16: llama-quantize atlanır, bf16 GGUF doğrudan <cikti.gguf> olur
set -euo pipefail

KAYNAK="$1"
CIKTI="$2"
LLAMA="${LLAMA_DIZIN:-$HOME/code/rxlab-llama.cpp}"
KUANT="${3:-Q4_0}"
ARA="${CIKTI%.gguf}-bf16.gguf"
[[ "$KUANT" == "bf16" ]] && ARA="$CIKTI"

mkdir -p "$(dirname "$CIKTI")"
# Why: dönüştürücünün bağımlılıkları (CPU torch, transformers 4.57) proje ortamına girmez; geçici uv ortamı
# Why: uv, requirements dosyasının içindeki --extra-index-url satırını yok sayar; CPU torch için komutta verilir
uv run --no-project --python 3.12 \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  --with-requirements "$LLAMA/requirements/requirements-convert_hf_to_gguf.txt" \
  python "$LLAMA/convert_hf_to_gguf.py" "$KAYNAK" --outtype bf16 --outfile "$ARA"
if [[ "$KUANT" != "bf16" ]]; then
  "$LLAMA/build/bin/llama-quantize" "$ARA" "$CIKTI" "$KUANT"
  rm -f "$ARA"
fi
sha256sum "$CIKTI"
