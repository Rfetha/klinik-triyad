"""SFT ısınması (Kart 1.4 / Faz 6.3b): TRL SFTTrainer + LoRA, yalnız dil modeli doğrusal katmanları.

Kullanım: uv run --group ml python -m rxlab.training.train_sft --out runs/sft-<YYYYMMDD-HHMM> [--max-steps N]
          [--save-steps N] [--resume]
Yan etki: `<out>/` altına config.json, summary.json, checkpoints/ (K190 ara kayıt) ve adapter/ yazar (ikisi git dışı).
`--resume` en son checkpoint'ten devam eder; checkpoint varken `--resume` yoksa ya da yokken varsa hata verir.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from rxlab.selected_config import MODEL_CLASS, MODEL_ID
from rxlab.training.sft_data import build_examples, load_records, render

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "sft" / "v2" / "sft_v2_1200.jsonl"

# Why: K180 — ölçüm: en uzun örnek 3.072'ye sığıyor, kesilen 0.
SFT_MAX_LENGTH = 3072
SEED = 42
PER_DEVICE_BATCH = (
    4  # Why: ölçüm (en uzun batch): 8×1 tepe 10,64 GB, 4×2 7,5 GB (12 GB kart)
)
GRAD_ACCUM = 2  # etkin batch 8 = PER_DEVICE_BATCH × GRAD_ACCUM
SAVE_STEPS = 25  # K190: ara kayıt aralığı (adım)
LORA_R = 16
LORA_ALPHA = 32
# Why: `all-linear` görsel kuleye de takılır, SFT adaptörü sessizce yanlış yüklenir (R19); bu desen
# yalnız model.language_model altındaki bütün nn.Linear'leri (tam dikkat + DeltaNet + MLP) seçer, lm_head'i seçmez.
LORA_TARGET_REGEX = (
    r"model\.language_model\.layers\.\d+\."
    r"(self_attn\.(q|k|v|o)_proj|linear_attn\.(in_proj_qkv|in_proj_z|in_proj_a|in_proj_b|out_proj)"
    r"|mlp\.(gate|up|down)_proj)"
)


def lora_config():
    from peft import LoraConfig

    # lora_dropout verilmez: pilot de vermedi, peft varsayılanı (0.0).
    return LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=LORA_TARGET_REGEX,
        task_type="CAUSAL_LM",
    )


def check_lengths(examples, rendered: list[dict[str, str]], tokenizer) -> list[int]:
    """Her örneğin token sayısı; SFT_MAX_LENGTH'i aşan ya da prompt'u önek olmayan varsa ValueError."""
    lengths, too_long, not_prefix = [], [], []
    for ex, r in zip(examples, rendered, strict=True):
        prompt_ids = tokenizer(r["prompt"])["input_ids"]
        full_ids = tokenizer(r["prompt"] + r["completion"])["input_ids"]
        lengths.append(len(full_ids))
        if len(full_ids) > SFT_MAX_LENGTH:
            too_long.append(ex.seed)
        if full_ids[: len(prompt_ids)] != prompt_ids:
            not_prefix.append(ex.seed)
    if too_long or not_prefix:
        raise ValueError(
            f"kesilen {len(too_long)} (tohumlar {too_long}); prompt önek değil {len(not_prefix)} "
            f"(tohumlar {not_prefix})"
        )
    return lengths


_ADAPTER_KEY_PREFIX = "base_model.model.model.language_model.layers."


def verify_adapter_keys(adapter_dir: Path, peft_model) -> int:
    """Kaydedilen adaptör anahtarları = eğitilen modelin LoRA parametreleri ve MODEL_CLASS biçiminde (R19)."""
    from safetensors import safe_open

    with safe_open(adapter_dir / "adapter_model.safetensors", "np") as f:
        saved = set(f.keys())
    trained = {
        n.replace(".default", "")
        for n, _ in peft_model.named_parameters()
        if "lora_" in n
    }
    if saved != trained or not saved:
        raise ValueError(
            f"adaptör anahtarları tutmuyor: dosyada fazla {sorted(saved - trained)[:3]}, "
            f"eksik {sorted(trained - saved)[:3]}"
        )
    bad = sorted(k for k in saved if not k.startswith(_ADAPTER_KEY_PREFIX))
    if bad:
        raise ValueError(
            f"{len(bad)} adaptör anahtarı {_ADAPTER_KEY_PREFIX!r} ile başlamıyor: {bad[:3]}"
        )
    return len(saved)


def load_base_model(device=None):
    """Taban modeli MODEL_CLASS ile yükler; eşleşmeyen ağırlık (eksik/fazla/uyumsuz) varsa ValueError (R19)."""
    import torch
    import transformers

    model, info = getattr(transformers, MODEL_CLASS).from_pretrained(
        MODEL_ID, dtype=torch.bfloat16, output_loading_info=True
    )
    problems = {k: v for k, v in info.items() if v}
    if problems:
        raise ValueError(
            f"taban model yüklemesi eşleşmeyen ağırlık bildirdi: {problems}"
        )
    return model if device is None else model.to(device)


def _git_dirty() -> bool:
    return bool(
        subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )


def _git_head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def checkpoint_resume_step(checkpoints: Path, resume: bool) -> int | None:
    """`--resume` ile en son checkpoint adımı; devam yoksa None. Checkpoint durumu bayrakla çelişirse ValueError
    (sessiz baştan başlama ya da üzerine yazma yok)."""
    steps = [
        int(p.name.removeprefix("checkpoint-"))
        for p in checkpoints.glob("checkpoint-*")
        if p.name.removeprefix("checkpoint-").isdigit()
    ]
    if resume and not steps:
        raise ValueError(f"--resume verildi ama checkpoint yok: {checkpoints}")
    if steps and not resume:
        raise ValueError(
            f"checkpoint var ({checkpoints}); devam için --resume, yeni koşu için başka --out ver"
        )
    return max(steps) if resume else None


_RESUME_ARG_KEYS = (
    "learning_rate",
    "per_device_train_batch_size",
    "gradient_accumulation_steps",
    "seed",
    "max_length",
    "max_steps",
    "save_steps",
)


def merge_resume_config(old: dict, new: dict, entry: dict) -> dict:
    """Devamda eğitim sonucunu belirleyen alanlar (veri özeti, lr/batch/seed/uzunluk/adım, LoRA) başlangıç
    config'iyle aynı olmalı, yoksa ValueError; aynıysa eski config'e `resumes` kaydı eklenir."""
    new = json.loads(json.dumps(new, default=str))
    pairs = {
        "data_sha256": (old["data_sha256"], new["data_sha256"]),
        "lora": (old["lora"], new["lora"]),
        **{k: (old["args"][k], new["args"][k]) for k in _RESUME_ARG_KEYS},
    }
    diff = {k: v for k, v in pairs.items() if v[0] != v[1]}
    if diff:
        raise ValueError(
            f"devam config'i başlangıçtakiyle uyuşmuyor (eski, yeni): {diff}"
        )
    return {**old, "resumes": [*old.get("resumes", []), entry]}


def main(out: Path, max_steps: int, save_steps: int, resume: bool) -> None:
    import peft
    import torch
    import transformers
    import trl
    from datasets import Dataset
    from transformers import AutoTokenizer
    from trl import SFTConfig, SFTTrainer

    from rxlab.tools.rule_base import RuleBase

    rule_base = RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )
    resumed_from_step = checkpoint_resume_step(out / "checkpoints", resume)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    examples = build_examples(load_records(DATA), rule_base)
    rendered = [render(ex, tokenizer) for ex in examples]
    lengths = check_lengths(examples, rendered, tokenizer)
    dataset = Dataset.from_list(rendered).shuffle(seed=SEED)

    model = load_base_model()
    args = SFTConfig(
        output_dir=str(out / "checkpoints"),
        num_train_epochs=2,
        max_steps=max_steps,
        learning_rate=2e-4,
        bf16=True,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        max_length=SFT_MAX_LENGTH,
        per_device_train_batch_size=PER_DEVICE_BATCH,
        gradient_accumulation_steps=GRAD_ACCUM,
        seed=SEED,
        logging_steps=5,
        report_to="none",
        save_strategy="steps",
        save_steps=save_steps,
        save_total_limit=2,
        # Why: True olursa optimizer/RNG yazılmaz, tam devam olmaz
        save_only_model=False,
    )
    trainer = SFTTrainer(
        model=model,
        args=args,
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=lora_config(),
    )
    out.mkdir(parents=True, exist_ok=True)
    config = {
        "args": args.to_dict(),
        "lora": {
            "r": LORA_R,
            "alpha": LORA_ALPHA,
            "dropout": trainer.model.peft_config["default"].lora_dropout,
            "target_regex": LORA_TARGET_REGEX,
        },
        "data": str(DATA.relative_to(ROOT)),
        "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
        "git_head": _git_head(),
        "git_dirty": _git_dirty(),
        "versions": {
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "trl": trl.__version__,
            "peft": peft.__version__,
        },
    }
    config_path = out / "config.json"
    if resume:
        entry = {
            "git_head": config["git_head"],
            "git_dirty": config["git_dirty"],
            "time": datetime.now().isoformat(timespec="seconds"),
        }
        config = merge_resume_config(
            json.loads(config_path.read_text(encoding="utf-8")), config, entry
        )
    config_path.write_text(json.dumps(config, indent=2, default=str), encoding="utf-8")

    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    result = trainer.train(resume_from_checkpoint=resume or None)
    seconds = time.time() - t0
    adapter_dir = out / "adapter"
    trainer.save_model(str(adapter_dir))
    n_keys = verify_adapter_keys(adapter_dir, trainer.model)

    log = trainer.state.log_history
    losses = [e["loss"] for e in log if "loss" in e]
    summary = {
        "examples": len(dataset),
        "steps": trainer.state.global_step,
        # Why: devamda train_loss ve süre yalnız bu oturumu kapsar (transformers); log_history tüm koşudur
        "resumed_from_step": resumed_from_step,
        "session_seconds": round(seconds, 1),
        "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1024**3, 2),
        "last_loss": losses[-1] if losses else None,
        "train_loss": result.training_loss,
        "truncated": sum(n > SFT_MAX_LENGTH for n in lengths),
        "max_tokens": max(lengths),
        "per_device_batch": PER_DEVICE_BATCH,
        "grad_accum": GRAD_ACCUM,
        "completion_only_loss": trainer.completion_only_loss,
        "adapter_keys": n_keys,
        "log_history": log,
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "log_history"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--max-steps", type=int, default=-1)
    p.add_argument("--save-steps", type=int, default=SAVE_STEPS)
    p.add_argument("--resume", action="store_true")
    ns = p.parse_args(sys.argv[1:])
    main(ns.out, ns.max_steps, ns.save_steps, ns.resume)
