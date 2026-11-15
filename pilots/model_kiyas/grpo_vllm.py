"""A5: pilot/grpo_smoke.py'yi değiştirmeden vLLM üretimiyle koşturur. Argümanlar grpo_smoke.py ile aynı."""
import functools, os, sys

import trl

# Why: grpo_smoke `from trl import GRPOConfig` yapıyor; import'tan önce yamalanınca betiğe dokunmadan vLLM açılır.
# Why: 12 GB'ta eğitim (~5 GB) ile vLLM aynı kartı paylaşıyor; %35 Qwen'e yetmedi. Uyku modu eğitim adımında vLLM belleğini boşaltır.
trl.GRPOConfig = functools.partial(trl.GRPOConfig, use_vllm=True, vllm_mode="colocate",
                                   vllm_gpu_memory_utilization=float(os.environ.get("VLLM_ORAN", "0.55")),
                                   vllm_max_model_length=2048, vllm_enable_sleep_mode=True)
if "Qwen" in sys.argv[1]:
    # Why: Qwen3.5 görsel paket; vLLM görsel kuleyi yükleyip büyük örnek görüntülerle bellek ölçünce 12 GB'ta önbelleğe yer kalmıyor.
    import trl.generation.vllm_generation as vg
    vg.LLM = functools.partial(vg.LLM, language_model_only=True)
else:
    # Why: hazır model nesnesi verilince TRL vLLM'e trust_remote_code=False geçiyor; LFM3 uzak kodsuz yüklenemiyor.
    import trl.generation.vllm_generation as vg
    _llm = vg.LLM
    # Why: vLLM 0.33 Lfm3ForCausalLM'i yerel olarak desteklemiyor; son deneme transformers arka ucu.
    vg.LLM = lambda *a, **kw: _llm(*a, **{**kw, "trust_remote_code": True, "model_impl": "transformers"})
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))

import grpo_smoke  # noqa: E402

grpo_smoke.main()
