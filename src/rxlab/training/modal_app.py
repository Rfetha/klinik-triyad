"""Modal L40S üzerinde SFT eğitimi, değerlendirme ve ölçüm (K193, K197); mevcut CLI'leri alt süreç olarak çağırır.

Yerel çağrı (modal istemcisi: uv sync --group ml --group modal --group dev):
  uv run modal run --detach src/rxlab/training/modal_app.py::train --out runs/sft-<YYYYMMDD-HHMM> [--max-steps 5] [--resume]
  uv run modal run --detach src/rxlab/training/modal_app.py::evaluate --adapter runs/sft-v1/adapter \
      --out-dir runs/sft-v1/eval --cache runs/sft-v1/eval_cache.jsonl [--code 34eea84] [--limit 20]
  uv run modal run src/rxlab/training/modal_app.py::probe --args "speed --steps 20 --gc --json runs/probe/gc.json"
  uv run modal run src/rxlab/training/modal_app.py::check          # CPU, GPU'suz imaj doğrulaması
v1 adaptörü (bir kez): modal volume create rxlab-runs; modal volume put rxlab-runs runs/sft-20261120-1034/adapter sft-v1/adapter
Çıktı indirme: modal volume get rxlab-runs <volume içi yol> runs/   (ör. sft-v1/eval  ->  runs/eval)

Volume'lar: rxlab-runs -> /app/runs (eğitim ara kayıtları, adaptör, eval çıktısı; yollar `runs/...` göreli),
rxlab-hf-cache -> HF_HOME (taban model bir kez iner; HF token gerekmez, model açık).
Fiyat (raporlama; kodda sabit değil): modal.com/pricing, 2026-11-23: Nvidia L40S 0,000542 USD/sn (~1,95 USD/sa),
CPU 0,0000131 USD/çekirdek/sn ve bellek 0,00000222 USD/GiB/sn ayrıca; bölge seçimi 1,15-1,75x, varsayılan bölgede çarpan yok.

Why: git_head: eğitim config.json'a git sonucu yazar (train_sft); imajda .git yok, bu yüzden yapı anında
anlık görüntü deposu kurulur ve yazılan git_head o anlık görüntünün hash'idir (gerçek HEAD değil), git_dirty false'tur.
"""

import os
import subprocess
import tempfile
import time
from pathlib import Path

import modal

OLD_CODE = "34eea84"  # K194-5: v1 adaptörü eski decision.txt / decision_input ile değerlendirilir
APP = Path("/app")
OLD_APP = Path("/app_old")
VENV_PY = "/opt/venv/bin/python"
# Why: kapta modül /root/modal_app.py olarak içe aktarılır; yol yalnız yerelde (imaj tanımı için) gerekir
REPO = Path(__file__).resolve().parents[3] if modal.is_local() else Path("/")
# Why: desen yalnız sft/ ve dogrulama/ altındaki kümeleri yakalar; data/test/ imaja asla girmez
DATA_FILES = [
    "drug_identity.json",
    *(
        p.relative_to(REPO / "data").as_posix()
        for pat in ("sft/**/*.jsonl", "dogrulama/**/*.jsonl")
        for p in sorted((REPO / "data").glob(pat))
    ),
]

runs_volume = modal.Volume.from_name("rxlab-runs", create_if_missing=True)
hf_volume = modal.Volume.from_name("rxlab-hf-cache", create_if_missing=True)

# Why: tahmin edilebilir paylaşımlı yol yerine her çalıştırmada 0700 yeni dizin (yabancı kod girmesin)
old_src = Path(tempfile.mkdtemp(prefix="rxlab-old-"))
if modal.is_local():
    archive = subprocess.run(
        ["git", "archive", OLD_CODE, "src"], cwd=REPO, check=True, capture_output=True
    ).stdout
    subprocess.run(["tar", "-x", "-C", old_src], input=archive, check=True)

# Why: torch 2.14.0+cu130 ve causal-conv1d (nvcc ile derlenir, sm_89 = L40S) uv.lock'tan birebir;
# vllm kurulmaz (SFT/eval/probe kullanmıyor; yalnız grpo_vram.py'de geçer), bağımlılıkları kalır.
UV_SYNC = "cd /build && uv sync --frozen --no-install-project --no-install-package vllm --group ml"


def build_causal_conv1d():
    # Why: derleme tüm sm hedeflerini kurar ve varsayılan yapı CPU'sunda saatler sürdü; 16 çekirdek ayrı adım
    env = {**os.environ, "CC": "gcc", "CXX": "g++", "TORCH_CUDA_ARCH_LIST": "8.9"}
    env |= {"CAUSAL_CONV1D_FORCE_BUILD": "TRUE", "MAX_JOBS": "12"}
    subprocess.run(UV_SYNC, shell=True, env=env, check=True)


image = (
    modal.Image.from_registry(
        "nvidia/cuda:13.0.3-cudnn-devel-ubuntu24.04", add_python="3.12"
    )
    .apt_install("git", "ninja-build", "build-essential")
    .pip_install("uv==0.13.7")
    .env({"UV_PROJECT_ENVIRONMENT": "/opt/venv", "CUDA_HOME": "/usr/local/cuda"})
    .add_local_file(REPO / "pyproject.toml", "/build/pyproject.toml", copy=True)
    .add_local_file(REPO / "uv.lock", "/build/uv.lock", copy=True)
    # önce causal-conv1d'siz (torch kurulsun); derleme ayrı adımda çok çekirdekli (kaynaktan, no-build-isolation)
    .run_commands(UV_SYNC + " --no-install-package causal-conv1d")
    .run_function(build_causal_conv1d, cpu=16, memory=48 * 1024, timeout=3 * 3600)
    .add_local_dir(REPO / "src", f"{APP}/src", copy=True, ignore=["**/__pycache__"])
    .add_local_dir(REPO / "rules", f"{APP}/rules", copy=True, ignore=["archive/**"])
    .run_commands(f"mkdir -p {APP}/data")
)
for name in DATA_FILES:
    image = image.add_local_file(REPO / "data" / name, f"{APP}/data/{name}", copy=True)
image = image.add_local_dir(old_src / "src", f"{OLD_APP}/src", copy=True).run_commands(
    f"ln -s {APP}/rules {OLD_APP}/rules && ln -s {APP}/data {OLD_APP}/data",
    f"cd {APP} && echo runs/ > .gitignore && git init -q && git add -A"
    " && git -c user.name=snapshot -c user.email=snapshot@modal commit -qm snapshot",
)

app = modal.App("rxlab-sft", image=image)
GPU = {
    "gpu": "L40S",
    "volumes": {f"{APP}/runs": runs_volume, "/hf-cache": hf_volume},
    "env": {"HF_HOME": "/hf-cache"},
    "retries": 0,  # kesinti -> elle `--resume`
}


def run_cli(module: str, args: list[str], code: str = "current") -> None:
    """Alt süreçte `python -m module args`; çıktı akar, volume'lar periyodik ve sonda commit edilir."""
    src = {"current": APP, OLD_CODE: OLD_APP}[code] / "src"
    t0 = time.time()
    subprocess.run(["nvidia-smi"], check=False)
    proc = subprocess.Popen(
        [VENV_PY, "-m", module, *args],
        cwd=APP,
        env={**os.environ, "PYTHONPATH": str(src)},
    )
    while proc.poll() is None:
        time.sleep(60)
        runs_volume.commit()
    runs_volume.commit()
    hf_volume.commit()
    subprocess.run(["nvidia-smi"], check=False)
    print(
        f"[modal_app] {module} kod={code} duvar süresi: {time.time() - t0:.0f} sn (çıkış {proc.returncode})"
    )
    if proc.returncode:
        raise RuntimeError(f"{module} çıkış kodu {proc.returncode}")


# Why: v1 eğitimi yerelde 1625 sn/150 adım; v2 verisi daha büyük, ilk indirme + L40S farkı payıyla 4 sa tavan
@app.function(timeout=4 * 3600, **GPU)
def train(out: str, max_steps: int = -1, resume: bool = False):
    args = ["--out", out, "--max-steps", str(max_steps)]
    run_cli("rxlab.training.train_sft", args + (["--resume"] if resume else []))


# Why: 400 örnek, HF referans yol batch 8; önbellekli yeniden başlatma olduğundan 2 sa yeter
@app.function(timeout=2 * 3600, **GPU)
def evaluate(
    adapter: str,
    data: str = "data/dogrulama/v2/dogrulama_400_v2.jsonl",
    out_dir: str = "runs/eval",
    cache: str = "",
    limit: int = 0,
    code: str = "current",
):
    args = [
        "--adapter",
        adapter,
        "--data",
        data,
        "--out-dir",
        out_dir,
        "--batch-size",
        "8",
    ]
    args += ["--cache", cache] if cache else []
    args += ["--limit", str(limit)] if limit else []
    run_cli("rxlab.training.eval_sft", args, code)


@app.function(timeout=3600, **GPU)
def probe(args: str):
    import shlex

    run_cli("rxlab.training.sft_probe", shlex.split(args))


CHECK = """
import importlib.metadata as m
for p in ["torch","transformers","trl","peft","fla-core","causal-conv1d"]: print(p, m.version(p))
import torch, fla, transformers, trl, peft
from pathlib import Path
from rxlab.training.train_sft import ROOT
print("ROOT", ROOT, "cuda_build", torch.version.cuda)
print("data", sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "data").rglob("*") if p.is_file()))
print("rules", sorted(p.name for p in (ROOT / "rules").iterdir()))
print("test dosyası var mı:", [p.name for p in (ROOT / "data").rglob("test*")])
try:
    import causal_conv1d; print("causal_conv1d import ok")
except Exception as e: print("causal_conv1d import (CPU):", type(e).__name__, e)
"""


@app.function(timeout=600)
def check():
    subprocess.run(
        [VENV_PY, "-c", CHECK], cwd=APP, env={"PYTHONPATH": f"{APP}/src"}, check=True
    )
