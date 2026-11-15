# P20 koşuları. Kullanım: bash calistir.sh <secilen|elenen> <sft|grpo|vllm>   (eşleme: README.md)
# Pilot betikleri (../pilot) aynen kullanılır; yalnız model kimliği ve çıktı yolları değişir.
cd "$(dirname "$0")"
PY=~/code/kiyas_venv/bin/python
D=../degismezlik/sft.jsonl
A=~/code/kiyas_out; mkdir -p $A
case $1 in
  secilen) M=Qwen/Qwen3.5-2B; W=secilen_ayar.py ;;  # Why: düşünme kapalı varsayılan + görsel sınıf paketi (ayrıntı secilen_ayar.py)
  elenen) M=LiquidAI/LFM3-1.7B ;;
  *) echo "model: secilen|elenen"; exit 2 ;;
esac
L=$2_$1.log
case $2 in
  sft)  $PY -u $W ../pilot/sft_isinma.py $M $D $A/$1_sft_lora sft_$1.json > $L 2>&1 ;;
  grpo) $PY -u $W ../pilot/grpo_smoke.py $M $D grpo_$1.json 20 $A/$1_sft_lora > $L 2>&1 ;;
  vllm) $PY -u $W grpo_vllm.py $M $D vllm_$1.json 20 $A/$1_sft_lora > $L 2>&1 ;;
  *) echo "aşama: sft|grpo|vllm"; exit 2 ;;
esac
echo "EXIT=$?" >> $L
grep -E "SONUÇ|BİTTİ|Error|EXIT" $L | tail -4
