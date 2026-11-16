#!/usr/bin/env bash
# llama-server'ı yerelde başlatır (OpenAI uyumlu uç nokta, §3.6).
# Kullanım: bash scripts/start_server.sh [gguf] [port]
#   GPU: RXLAB_GPU=1 bash scripts/start_server.sh   (build-cuda derlemesi, bütün katmanlar GPU'da)
set -euo pipefail

LLAMA="${LLAMA_DIZIN:-$HOME/code/rxlab-llama.cpp}"
GGUF="${1:-ckpt/ckpt0/qwen3.5-2b-q4_0.gguf}"
PORT="${2:-8080}"

# Why: --jinja modelin kendi sohbet şablonunu kullanır; düşünme bayrağı istek başına verilir (K53)
if [[ "${RXLAB_GPU:-0}" == "1" ]]; then
  # Why: geliştirme ve testler için; tezin süre ölçümü (1.3.g, §3.6) CPU derlemesiyle yapılır
  exec "$LLAMA/build-cuda/bin/llama-server" -m "$GGUF" --port "$PORT" --jinja -c 4096 -ngl 99
fi
exec "$LLAMA/build/bin/llama-server" -m "$GGUF" --port "$PORT" --jinja -c 4096 -t 16
