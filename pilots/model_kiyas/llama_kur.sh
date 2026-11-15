# B1 hazırlık: P3 ile aynı llama.cpp sürümü (b11970), ayrı kopya, CPU derlemesi. Mevcut ~/code/llama.cpp'ye dokunmaz.
set -x
L=~/code/kiyas_llama.cpp
[ -d $L ] || git clone --depth 1 --branch b11970 https://github.com/ggml-org/llama.cpp $L || git clone https://github.com/ggml-org/llama.cpp $L
cd $L && git log -1 --format='%h %cd %d'
export PATH=~/code/llamacpp_venv/bin:$PATH  # Why: sistemde cmake yok; mevcut build-cuda da bu venv'deki cmake ile derlenmiş
cmake -B build -DGGML_CUDA=OFF -DLLAMA_CURL=OFF > /dev/null && cmake --build build -j 24 --target llama-bench llama-quantize llama-cli 2>&1 | tail -3
ls build/bin
echo LLAMA_BITTI
