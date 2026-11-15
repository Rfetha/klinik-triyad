# A5 LFM3: vLLM'li GRPO, sonra adil kıyas için aynı ortamda HF üretimli GRPO (P17'nin eski ortam değeri yerine).
cd "$(dirname "$0")"
VLLM_ORAN=0.5 bash calistir.sh elenen vllm
bash calistir.sh elenen grpo
