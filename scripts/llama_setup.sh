#!/usr/bin/env bash
# llama.cpp'yi sabit bir sürümde, llama-server dahil, CPU için derler.
# Kullanım: bash scripts/llama_setup.sh [hedef_dizin]   (sürüm: LLAMA_SURUM=v0.9.0)
set -euo pipefail

SURUM="${LLAMA_SURUM:-v0.9.0}"
HEDEF="${1:-$HOME/code/rxlab-llama.cpp}"

if [ ! -d "$HEDEF/.git" ]; then
  git clone --depth 1 --branch "$SURUM" https://github.com/ggml-org/llama.cpp "$HEDEF"
fi
git -C "$HEDEF" fetch --depth 1 origin tag "$SURUM"
git -C "$HEDEF" checkout --quiet "$SURUM"

# Why: P3 ölçümü CPU'daydı ve demo CPU'da koşar (§3.6); CUDA derlemesi gerekirse ayrı yapılır
cmake -S "$HEDEF" -B "$HEDEF/build" -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=OFF -DLLAMA_CURL=OFF
cmake --build "$HEDEF/build" -j --target llama-server llama-cli llama-bench llama-quantize

"$HEDEF/build/bin/llama-server" --version
