#!/usr/bin/env bash
# HF safetensors'u llama.cpp ile önce bf16 GGUF'a, sonra Q4_0'a çevirir (P3 ile aynı yol; 1.4.g'de ckpt1 için de).
# Kullanım: bash scripts/gguf_convert.sh <hf_model_dizini> <cikti.gguf>
set -euo pipefail

KAYNAK="$1"
CIKTI="$2"
LLAMA="${LLAMA_DIZIN:-$HOME/code/rxlab-llama.cpp}"
ARA="${CIKTI%.gguf}-bf16.gguf"

mkdir -p "$(dirname "$CIKTI")"
# Why: dönüştürücünün bağımlılıkları (CPU torch, transformers 4.57) proje ortamına girmez; geçici uv ortamı
# Why: uv, requirements dosyasının içindeki --extra-index-url satırını yok sayar; CPU torch için komutta verilir
uv run --no-project --python 3.12 \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  --with-requirements "$LLAMA/requirements/requirements-convert_hf_to_gguf.txt" \
  python "$LLAMA/convert_hf_to_gguf.py" "$KAYNAK" --outtype bf16 --outfile "$ARA"
"$LLAMA/build/bin/llama-quantize" "$ARA" "$CIKTI" Q4_0
rm -f "$ARA"
sha256sum "$CIKTI"
