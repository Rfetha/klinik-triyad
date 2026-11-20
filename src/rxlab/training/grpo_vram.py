"""GRPO VRAM ölçümü (ÇK.4.b / Faz 6.6, K181): gerçek GRPO koşu ayarıyla 2 optimizer adımı, tepe VRAM.

Kullanım: uv run --group ml python -m rxlab.training.grpo_vram --model <HF klasörü|MODEL_ID> \
--max-model-len {2048|3072} --out runs/grpo-vram-<bağlam>-<YYYYMMDD-HHMM>
Yalnız ölçüm: eğitim sonucu kullanılmaz, adaptör kaydedilmez. Veri dosyası yok; istemler GRPO_SEEDS'ten
anlık üretilir (K170-5). Yan etki: `<out>/config.json` ve `<out>/summary.json` yazar.
"""

import argparse
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

from rxlab.contracts.decision import FormatError, parse_decision
from rxlab.selected_config import (
    DECISION_THINKING,
    MODEL_CLASS,
    VLLM_ENABLE_SLEEP_MODE,
    VLLM_GPU_MEMORY_UTILIZATION,
    VLLM_LANGUAGE_MODEL_ONLY,
    VLLM_MAX_MODEL_LEN,
)

ROOT = Path(__file__).resolve().parents[3]

PROMPTS_PER_ROUND = 8
NUM_GENERATIONS = 8
MAX_COMPLETION = 768
MAX_STEPS = 2
CANDIDATE_SEEDS = 200
LEARNING_RATE = 5e-6  # pilot (grpo_smoke.py)
# Why: TRL 1.16 grpo_config.py:1098-1112: generation_batch_size verilmezse
# per_device_train_batch_size * grad_accum olur (tek süreç) ve num_generations'a bölünmelidir (1131);
# 4 × 16 = 64 = 8 istem × 8 cevap, üretim turu başına tek tur, her adımda bir tur.
PER_DEVICE_BATCH = 4  # pilot değeri; mikro-batch bellek tepesini belirler
GRAD_ACCUM = 16
GENERATION_BATCH = PER_DEVICE_BATCH * GRAD_ACCUM


def select_longest_fitting(
    candidates: list[tuple[int, int]], max_model_len: int, k: int = PROMPTS_PER_ROUND
) -> tuple[list[int], int]:
    """(tohum, istem token) adaylarından, istem + MAX_COMPLETION bağlama sığanlar arasında en uzun k tohum.

    Dönüş: (seçilen tohumlar uzunluğa göre azalan, sığmayan sayısı). k'dan az sığarsa ValueError.
    """
    limit = max_model_len - MAX_COMPLETION
    fitting = [c for c in candidates if c[1] <= limit]
    if len(fitting) < k:
        raise ValueError(f"sığan istem {len(fitting)} < {k} (sınır {limit} token)")
    fitting.sort(key=lambda c: (-c[1], c[0]))
    return [s for s, _ in fitting[:k]], len(candidates) - len(fitting)


def decision_reward(completions: list[str], label: list[str], **_) -> list[float]:
    """Yalnız VRAM ölçümü, tez ödülü değil: karar etiketi altınla aynıysa 1, değilse (FormatError dahil) 0.

    İstem `<think>\\n` ile bittiği için cevap düşünme metniyle başlar; `<think>` başa eklenir.
    """
    rewards = []
    for text, gold in zip(completions, label, strict=True):
        try:
            hit = parse_decision("<think>" + text).decision == gold
        except FormatError:
            hit = False
        rewards.append(float(hit))
    return rewards


class PeakMonitor:
    """Arka plan iş parçacığı: torch ayırıcısı dışındaki (vLLM) belleği de görmek için kart düzeyi tepe."""

    def __init__(self, interval: float = 0.1):
        import torch

        self._mem_get_info = torch.cuda.mem_get_info
        self._interval = interval
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self.total = self._mem_get_info()[1]
        self.baseline = self.total - self._mem_get_info()[0]
        self.peak = self.baseline

    def _run(self):
        while not self._stop.wait(self._interval):
            self.peak = max(self.peak, self.total - self._mem_get_info()[0])

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()


def load_model(path: str):
    """Modeli MODEL_CLASS ile yükler; eşleşmeyen ağırlık varsa ValueError (R19, train_sft.load_base_model ile aynı denetim)."""
    import torch
    import transformers

    model, info = getattr(transformers, MODEL_CLASS).from_pretrained(
        path, dtype=torch.bfloat16, output_loading_info=True
    )
    problems = {k: v for k, v in info.items() if v}
    if problems:
        raise ValueError(f"model yüklemesi eşleşmeyen ağırlık bildirdi: {problems}")
    return model


def build_prompts(tokenizer):
    """GRPO_SEEDS'in başından CANDIDATE_SEEDS vaka → (tohum, karar istemi, token, altın etiket) listesi."""
    from rxlab.generator.dataset import GRPO_SEEDS
    from rxlab.generator.labeler import decision_target, label_case
    from rxlab.generator.note_generator import GeneratorConfig, generate_case
    from rxlab.orchestrator.decision_input import decision_messages
    from rxlab.tools.rule_base import RuleBase
    from rxlab.training.sft_data import SftExample, render

    rule_base = RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )
    config = GeneratorConfig()
    rows = []
    for seed in list(GRPO_SEEDS)[:CANDIDATE_SEEDS]:
        labeled = label_case(generate_case(seed, config, rule_base), rule_base)
        reading = labeled.case.gold_reading
        example = SftExample(
            "decision",
            decision_messages(reading, labeled.tool_output, rule_base),
            decision_target(labeled),
            DECISION_THINKING,
            seed,
            "grpo_candidate",
        )
        prompt = render(example, tokenizer)["prompt"]
        n_tokens = len(tokenizer(prompt)["input_ids"])
        rows.append((seed, prompt, n_tokens, labeled.decision.label.value))
    return rows


def _git_head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def main(model_path: str, max_model_len: int, out: Path) -> None:
    import peft
    import torch
    import transformers
    import trl
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoTokenizer, TrainerCallback
    from trl import GRPOConfig, GRPOTrainer
    from trl.generation import vllm_generation

    from rxlab.training.train_sft import (
        LORA_ALPHA,
        LORA_R,
        LORA_TARGET_REGEX,
    )

    out.mkdir(parents=True, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    rows = build_prompts(tokenizer)
    chosen_seeds, unfit = select_longest_fitting(
        [(s, n) for s, _, n, _ in rows], max_model_len
    )
    by_seed = {s: (p, n, lab) for s, p, n, lab in rows}
    dataset = Dataset.from_list(
        [{"prompt": by_seed[s][0], "label": by_seed[s][2]} for s in chosen_seeds]
    )

    # Why: K182 — TRL 1.16 LLM(...) çağrısı language_model_only/enforce_eager sunmaz ve max_num_batched_tokens'i 4096'ya
    # sabitler (vllm_generation.py:347-361); §3.7 dört ayarı sabit kalır, yalnız vLLM ek yükü kısılır. max_num_seqs TRL'de
    # zaten per_device × steps_per_generation = 64 (grpo_trainer.py:1124).
    vllm_overrides = {
        "language_model_only": VLLM_LANGUAGE_MODEL_ONLY,
        "enforce_eager": True,
        "max_num_batched_tokens": max_model_len,
    }
    original_llm = vllm_generation.LLM
    vllm_generation.LLM = lambda **kw: original_llm(**{**kw, **vllm_overrides})

    args = GRPOConfig(
        output_dir=str(out / "trainer"),
        max_steps=MAX_STEPS,
        per_device_train_batch_size=PER_DEVICE_BATCH,
        gradient_accumulation_steps=GRAD_ACCUM,
        num_generations=NUM_GENERATIONS,
        max_completion_length=MAX_COMPLETION,
        learning_rate=LEARNING_RATE,
        temperature=1.0,
        bf16=True,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        use_vllm=True,
        vllm_mode="colocate",
        vllm_gpu_memory_utilization=VLLM_GPU_MEMORY_UTILIZATION,
        vllm_enable_sleep_mode=VLLM_ENABLE_SLEEP_MODE,
        vllm_max_model_length=max_model_len,
        logging_steps=1,
        report_to="none",
        save_strategy="no",
    )
    if (args.generation_batch_size, args.steps_per_generation) != (
        PROMPTS_PER_ROUND * NUM_GENERATIONS,
        GRAD_ACCUM,
    ):
        raise ValueError(
            f"8×8 sağlanmadı: generation_batch_size={args.generation_batch_size}, "
            f"steps_per_generation={args.steps_per_generation}"
        )
    lora = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=LORA_TARGET_REGEX,
        task_type="CAUSAL_LM",
    )
    config = {
        "model": model_path,
        "max_model_len": max_model_len,
        "generation_batch_size": args.generation_batch_size,
        "steps_per_generation": args.steps_per_generation,
        "per_device_train_batch_size": PER_DEVICE_BATCH,
        "gradient_accumulation_steps": GRAD_ACCUM,
        "num_generations": NUM_GENERATIONS,
        "max_completion_length": MAX_COMPLETION,
        "chosen_seeds": chosen_seeds,
        "prompt_tokens": [by_seed[s][1] for s in chosen_seeds],
        "candidates": len(rows),
        "unfit_prompts": unfit,
        "vllm_overrides": vllm_overrides,
        "args": args.to_dict(),
        "git_head": _git_head(),
        "versions": {
            m.__name__: m.__version__ for m in (torch, transformers, trl, peft)
        },
    }
    (out / "config.json").write_text(
        json.dumps(config, indent=2, default=str), encoding="utf-8"
    )

    step_seconds: list[float] = []

    class StepTimer(TrainerCallback):
        def on_step_begin(self, *_, **__):
            self.t0 = time.time()

        def on_step_end(self, *_, **__):
            step_seconds.append(round(time.time() - self.t0, 1))

    summary: dict = {"error": None}
    torch.cuda.reset_peak_memory_stats()
    try:
        with PeakMonitor() as monitor:
            model = load_model(model_path)
            trainer = GRPOTrainer(
                model=model,
                reward_funcs=decision_reward,
                args=args,
                train_dataset=dataset,
                processing_class=tokenizer,
                peft_config=lora,
                callbacks=[StepTimer()],
            )
            trainer.train()
    except BaseException as e:
        summary["error"] = f"{type(e).__name__}: {e}"
        raise
    finally:
        gb = 1024**3
        summary |= {
            "max_model_len": max_model_len,
            "unfit_prompts": unfit,
            "steps_done": len(step_seconds),
            "step_seconds": step_seconds,
            "torch_peak_allocated_gb": round(torch.cuda.max_memory_allocated() / gb, 2),
            "torch_peak_reserved_gb": round(torch.cuda.max_memory_reserved() / gb, 2),
            "card_peak_used_gb": round(monitor.peak / gb, 2),
            "card_baseline_used_gb": round(monitor.baseline / gb, 2),
            "card_total_gb": round(monitor.total / gb, 2),
        }
        (out / "summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(json.dumps(summary))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--max-model-len", type=int, default=VLLM_MAX_MODEL_LEN)
    p.add_argument("--out", type=Path, required=True)
    ns = p.parse_args(sys.argv[1:])
    main(ns.model, ns.max_model_len, ns.out)
