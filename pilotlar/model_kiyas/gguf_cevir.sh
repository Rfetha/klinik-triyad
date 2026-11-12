# B1: iki modeli de önbellekteki safetensors'tan aynı yolla düz Q4_0'a çevirir (ayrı kopya b11970; ~/code/llama.cpp'ye dokunmaz).
L=~/code/kiyas_llama.cpp; B=$L/build/bin; O=~/code/kiyas_out; mkdir -p $O
PY=~/code/kiyas_venv/bin/python  # Why: LFM3 tokenizer'ı transformers 5 sınıfı (TokenizersBackend); llamacpp_venv'deki 4.x açamıyor
for m in ${@:-Qwen--Qwen3.5-2B LiquidAI--LFM3-1.7B}; do
  S=$(ls -d ~/.cache/huggingface/hub/models--$m/snapshots/*/ | head -1)
  echo "== $m"
  $PY $L/convert_hf_to_gguf.py "$S" --outtype bf16 --outfile $O/$m-bf16.gguf 2>&1 | tail -3 \
    && $B/llama-quantize $O/$m-bf16.gguf $O/$m-Q4_0.gguf Q4_0 2>&1 | tail -2
done
ls -la $O/*.gguf
echo CEVIR_BITTI
