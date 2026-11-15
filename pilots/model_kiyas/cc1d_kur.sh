# A2 devamı: causal-conv1d'yi CUDA 13.0 ile derler (Qwen3.5 Gated DeltaNet'in hızlı yolu). sm_120 = RTX 5070 Ti.
export CUDA_HOME=~/code/cuda-13.0 PATH=~/code/cuda-13.0/bin:$PATH TORCH_CUDA_ARCH_LIST=12.0 MAX_JOBS=16
nvcc --version | tail -1
~/code/kiyas_venv/bin/pip install causal-conv1d --no-build-isolation 2>&1 | tail -15
~/code/kiyas_venv/bin/python -c 'import causal_conv1d; print("causal_conv1d", causal_conv1d.__version__)'
echo CC1D_BITTI
