# A2: kıyas venv'i. vLLM önce kurulur (kendi torch'unu getirir), sonra P15 sürümleri ve hibrit mimari çekirdekleri.
# Çakışma çıkarsa bu da bir bulgudur: log'a düşer, günlüğe yazılır.
set -x
V=~/code/kiyas_venv
[ -d $V ] || python3 -m venv $V
P=$V/bin/pip
$P install -q -U pip wheel
$P install vllm
$P install "transformers>=5.21" "trl==1.16.0" "peft==0.19.1" datasets
$P install flash-linear-attention
$P install causal-conv1d --no-build-isolation
$V/bin/python - <<'EOF'
import importlib
for m in ("torch", "transformers", "trl", "peft", "vllm", "fla", "causal_conv1d"):
    try:
        print(m, importlib.import_module(m).__version__)
    except Exception as e:
        print(m, "HATA", type(e).__name__, e)
import torch; print("cuda", torch.cuda.is_available(), torch.version.cuda, torch.cuda.get_device_capability())
EOF
echo KURULUM_BITTI
