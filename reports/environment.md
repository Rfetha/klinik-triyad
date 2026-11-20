# Ortam kaydı

Tekrarlanabilirlik için kullanılan araç ve model sürümleri (ÇK.4, R7).

| Bileşen | Sürüm / kaynak | Kayıt tarihi |
|---|---|---|
| llama.cpp | `v0.9.0` (kararlı sürüm, 04.11.2026), commit `cd959bae99ff4bed22bef2604f45241c09bbb8c8`; CPU derlemesi (`betikler/llama_kur.sh`), `$HOME/code/rxlab-llama.cpp` | 2026-11-12 |
| llama.cpp CUDA | Aynı commit (`cd959ba`), ayrı dizin `$HOME/code/rxlab-llama.cpp/build-cuda`; CUDA 13.0 (nvcc 13.0.88, `$HOME/code/cuda-13.0`, kütüphaneler `lib/` altında), `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120` (RTX 5070 Ti Laptop, 12 GB; WSL sürücüsü 617.14), bağlayıcı `-L$C/lib -Wl,-rpath,$C/lib` (exe ve shared; yoksa `libcudart.so.13` bağlanamaz). Başlatma `RXLAB_GPU=1 bash scripts/start_server.sh` (`-ngl 99`). Ölçüm: tek istekte üretim 261 tok/s (CPU P3: 17-23). Geliştirme ve testler içindir; tezin süre ölçümü (1.3.g, §3.6) CPU derlemesiyle yapılır | 2026-11-16 |
| cmake | 4.4.4 (`uv tool install cmake`) | 2026-11-12 |
| ckpt0 GGUF | `Qwen/Qwen3.5-2B` (HF snapshot `15852e8c16360a2fea060d615a32b45270f8a8fc`) → bf16 → Q4_0, `betikler/gguf_cevir.sh` (llama.cpp v0.9.0); 1.236.741.216 bayt (P3: 1,14 GiB); sha256 `8ae5bd25dd07db9c4bc1c7bb11a88afbbbc5b1b0758ca8bbc81b01c3cc1d2a16`; `ckpt/ckpt0/qwen3.5-2b-q4_0.gguf` | 2026-11-12 |

Notlar:
- Pilotun P3 GGUF'u (`~/code/kiyas_out`) artık yok ve Qwen resmî GGUF yayınlamıyor; ckpt0 bu yüzden yeniden dönüştürüldü (kullanıcı kararı 2026-11-12).
- Dönüştürücünün transformers 4.57'si `qwen3_5` mimarisini tanımıyor, `config.json`'u doğrudan okuyarak devam ediyor. Doğrulama: 5 Türkçe tıbbi metinde llama-server `/tokenize` ile HF `tokenizer.json` token dizileri birebir aynı; sohbet şablonu `enable_thinking=false` iken boş `<think>\n\n</think>` ekliyor, `true` iken `<think>` açık bırakıyor (K53).
- llama.cpp derlemesinde web arayüzü dosyaları indirilemedi ("UI: download dist.tar.gz.sha256 from b1 failed"). Tezde yalnız OpenAI uyumlu API kullanılır; arayüz gerekmez.

## ML yığını (ÇK.4.a, K136)

Sabitleme dosyaları: `pyproject.toml` + `uv.lock`; ML yığını `ml` bağımlılık grubundadır: `uv sync --group ml` (temel kurulum hafif kalır). causal-conv1d derlemesi için yukarıdaki ortam değişkenleri gerekir. Modal L40S'te aynı kilidin çalıştığı henüz doğrulanmadı. Ortam dosyası tezle birlikte `uv.lock` olarak verilir (R7, P20).

| Bileşen | Sürüm |
|---|---|
| torch | 2.14.0+cu130 (`download.pytorch.org/whl/cu130`; arch listesi sm_75..sm_120) |
| torchvision / torchaudio | 0.29.0 / 2.11.0 (kilit dosyasında PyPI'dan, +cu130 eki yok; vLLM'in sabitlediği sürümler) |
| transformers | 5.22.2 (vLLM'in `<5.21` kısıtı `override-dependencies` ile geçersiz kılındı) |
| TRL / vLLM | 1.16.0 / 0.33.0 |
| peft | 0.19.1 |
| causal-conv1d | 1.7.0, kaynaktan derlendi (nvcc 13.0.88 (`nvcc --version` ile ölçüldü 2026-11-17), `CUDA_HOME=$HOME/code/cuda-13.0`, `TORCH_CUDA_ARCH_LIST=12.0`, `CAUSAL_CONV1D_FORCE_BUILD=TRUE`; `no-build-isolation-package`; derleme süresi ölçülmedi, önceki "8 dk 49 sn" kaydı kanıtsızdı) |
| fla-core | 0.6.0, PyPI saf Python wheel (`py3-none-any`); requires_dist yalnız `einops`; Qwen3.5 GDN çekirdekleri için (K187). Kapı: A4 denkliği (fla yolu ↔ referans PyTorch yolu) bekleniyor |
| Python | 3.12 |
| GPU / sürücü | RTX 5070 Ti Laptop (sm_120), 12 GB; sürücü 615.78.02 (WSL, KMD 617.14), CUDA UMD 13.4 (`nvidia-smi` ile ölçüldü 2026-11-17) |

Duman testi: `uv run --group ml pytest -m slow tests/test_ml_environment.py` (3 geçti, 1 atlandı: `ckpt/` altında yalnız GGUF var, HF tokenizer yok). GPU varken `torch.__version__ == "2.14.0+cu130"` ve `torch.version.cuda == "13.0"` tam eşitliği doğrulanır; fla-core 0.6.0 eşitliği ve transformers'ın Qwen3.5 GDN fonksiyonlarının referans PyTorch yoluna değil fla'ya çözüldüğü de doğrulanır; `RXLAB_GPU=1` iken GPU görünmezse test başarısız olur, atlama yalnız GPU beklenmiyorken olur.
