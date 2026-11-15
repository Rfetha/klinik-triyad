cd "$(dirname "$0")/.."
PYTHONPATH=/tmp/tf521 ${PYTHON:-python3} -I -c '
import sys; sys.path[:0] = ["/tmp/tf521"]
import json, statistics as st
from transformers import AutoTokenizer
rows = [json.loads(l) for l in open("degismezlik/sft.jsonl", encoding="utf-8")]
for m in ("LiquidAI/LFM3-1.7B", "Qwen/Qwen3.5-2B"):
    tok = AutoTokenizer.from_pretrained(m, trust_remote_code=True)
    th = [len(tok.encode(r["dusunme"], add_special_tokens=False)) for r in rows]
    nt = [len(tok.encode(r["not_"], add_special_tokens=False)) for r in rows]
    q = st.quantiles(th, n=20)
    print(m, "| hedef düşünme token ort", round(st.mean(th), 1), "p95", round(q[-1]), "maks", max(th), "| not token ort", round(st.mean(nt), 1))
' 2>&1 | grep -v -i warn
