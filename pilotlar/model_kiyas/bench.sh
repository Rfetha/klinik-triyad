# B2: P3 ile aynı ayar (CPU, 16 iş parçacığı, pp512 / tg128), iki model art arda, aynı llama.cpp. Tepe RAM /usr/bin/time ile.
B=~/code/kiyas_llama.cpp/build/bin; O=~/code/kiyas_out
for m in LiquidAI--LFM3-1.7B Qwen--Qwen3.5-2B; do
  echo "== $m ($(du -h $O/$m-Q4_0.gguf | cut -f1))"
  /usr/bin/time -f "tepe RAM %M KB" $B/llama-bench -m $O/$m-Q4_0.gguf -t 16 -p 512 -n 128 -r 5 2>&1 | grep -E '\|.*(pp|tg)|tepe RAM|error'
done
