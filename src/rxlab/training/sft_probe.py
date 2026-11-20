"""SFT ölçüm aracı (K188 profil, K189 kapılı denemeler): eğitim sonucunu değiştirmez, yalnız ölçer.

Kullanım: uv run --group ml python -m rxlab.training.sft_probe run --out reports/egitim/sft_probe
Alt komutlar: `equiv` (padding_free denkliği), `speed` (hız/VRAM), `profile` (CUDA süre grupları), `run` (hepsi;
her ölçüm ayrı alt süreç: bellek temiz, OOM sonrakini bozmaz). Çıktı: `<out>/sft_probe.json` + `sft_probe.md`,
ham alt süreç çıktıları `<out>/raw/`. Eğitimle ortak parçalar `train_sft`'ten içe aktarılır (kopya yok).
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from rxlab.training.train_sft import (
    DATA,
    GRAD_ACCUM,
    PER_DEVICE_BATCH,
    ROOT,
    SEED,
    SFT_MAX_LENGTH,
)

DEFAULT_ADAPTER = ROOT / "runs" / "sft-20261120-1034" / "adapter"
# Why: dizi başı kısa conv penceresi 4 (GDN); örnekler arası sızıntı ilk 3 konumda görünür.
EDGE = 3

# Profil gruplama kuralı: çekirdek adı (küçük harf) sırayla ilk eşleşen kurala girer.
GROUP_RULES: tuple[tuple[str, str], ...] = (
    (
        "attention",
        r"flash|sdpa|scaled_dot|fmha|efficient_attention|mem_eff|attention|softmax",
    ),
    (
        "gdn",
        (
            r"delta|gated|recompute_w_u|solve_tril|causal_conv1d|conv1d|kkt|cumsum|prepare_wy|fused_recurrent|"
            r"fwd_kernel|bwd_kernel|l2norm|chunk_"
        ),
    ),
    (
        "matmul",
        r"gemm|cutlass|cublas|nvjet|xmma|sm\d+_|ampere_|matmul|splitk|gemv|s16816",
    ),
    (
        "elementwise",
        r"elementwise|vectorized|norm|silu|mul|add|copy|cat|index|reduce|fill|sigmoid|neg|rsqrt|pow|where|clamp|exp|memcpy|memset",
    ),
)
GROUP_ORDER = ("attention", "gdn", "matmul", "elementwise", "other")


def kernel_group(name: str) -> str:
    low = name.lower()
    for group, pattern in GROUP_RULES:
        if re.search(pattern, low):
            return group
    return "other"


def group_totals(kernels: dict[str, float]) -> dict[str, dict]:
    """{çekirdek adı: µs} → grup başına toplam µs, oran ve en büyük 8 çekirdek."""
    total = sum(kernels.values()) or 1.0
    out = {g: {"us": 0.0, "top": []} for g in GROUP_ORDER}
    for name, us in sorted(kernels.items(), key=lambda kv: -kv[1]):
        g = out[kernel_group(name)]
        g["us"] += us
        if len(g["top"]) < 8:
            g["top"].append([name[:110], round(us)])
    for g in out.values():
        g["us"] = round(g["us"])
        g["ratio"] = round(g["us"] / total, 4)
    return out


def longest_first_order(lengths: list[int]) -> list[int]:
    """Uzunluğa göre azalan indeks sırası (eşitlikte özgün sıra)."""
    return sorted(range(len(lengths)), key=lambda i: -lengths[i])


def summarize_steps(seconds: list[float]) -> dict:
    """İlk adım (ısınma) ayrı; ortalama 2. adımdan."""
    rest = seconds[1:]
    return {
        "first_step_s": round(seconds[0], 2) if seconds else None,
        "mean_s_per_step": round(sum(rest) / len(rest), 2) if rest else None,
    }


class Acc:
    """Fark istatistiği toplayıcı: max |Δ|, ort |Δ|, argmax uyuşması."""

    def __init__(self):
        self.max_abs = 0.0
        self.sum_abs = 0.0
        self.n_elems = 0
        self.agree = 0
        self.n_pos = 0

    def add(self, max_abs: float, sum_abs: float, n_elems: int, agree: int, n_pos: int):
        self.max_abs = max(self.max_abs, max_abs)
        self.sum_abs += sum_abs
        self.n_elems += n_elems
        self.agree += agree
        self.n_pos += n_pos

    def result(self) -> dict:
        return {
            "max_abs": self.max_abs,
            "mean_abs": self.sum_abs / self.n_elems if self.n_elems else None,
            "argmax_agree": self.agree / self.n_pos if self.n_pos else None,
            "n_positions": self.n_pos,
        }


# ---------------------------------------------------------------- ortak hazırlık (GPU/ML)


def prepare_rendered(limit: int | None = None):
    """(tokenizer, rendered, lengths): train_sft ile aynı örnek kurma yolu."""
    from transformers import AutoTokenizer

    from rxlab.selected_config import MODEL_ID
    from rxlab.tools.rule_base import RuleBase
    from rxlab.training.sft_data import build_examples, load_records, render
    from rxlab.training.train_sft import check_lengths

    rule_base = RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    examples = build_examples(load_records(DATA), rule_base)
    rendered = [render(ex, tokenizer) for ex in examples]
    lengths = check_lengths(examples, rendered, tokenizer)
    return tokenizer, rendered, lengths


def sft_args(
    out_dir: str, max_steps: int, padding_free: bool, gc: bool, sequential: bool
):
    """train_sft'in SFTConfig'i; yalnız ölçülen değişkenler farklı (padding_free, GC, örnekleyici, kayıt yok)."""
    from trl import SFTConfig

    return SFTConfig(
        output_dir=out_dir,
        num_train_epochs=1,
        max_steps=max_steps,
        learning_rate=2e-4,
        bf16=True,
        gradient_checkpointing=gc,
        gradient_checkpointing_kwargs={"use_reentrant": False} if gc else None,
        # Why: TRL padding_free'de max_length'i uygulamaz ve verilirse ValueError (sft_trainer.py:999-1004);
        # veri zaten ≤ SFT_MAX_LENGTH (check_lengths).
        max_length=None if padding_free else SFT_MAX_LENGTH,
        padding_free=padding_free,
        per_device_train_batch_size=PER_DEVICE_BATCH,
        gradient_accumulation_steps=GRAD_ACCUM,
        seed=SEED,
        logging_steps=1,
        report_to="none",
        save_strategy="no",
        # Why: SFTTrainer veri karıştırmaz (shuffle_dataset=False), örnekleyici Trainer'ın; "sequential"
        # önceden uzunluğa göre dizilmiş veriyi sırayla verir (transformers trainer.py:1139).
        train_sampling_strategy="sequential" if sequential else "random",
    )


# ---------------------------------------------------------------- 1. padding_free denkliği


def run_equiv(out: Path, adapter: Path | None) -> None:
    import torch
    from datasets import Dataset
    from peft import PeftModel, get_peft_model
    from trl import SFTTrainer
    from trl.trainer.sft_trainer import DataCollatorForLanguageModeling

    from rxlab.training.kernels import gdn_path
    from rxlab.training.train_sft import load_base_model, lora_config

    path = gdn_path()
    if path != "fla":
        raise RuntimeError(f"GDN yolu {path!r}; packed girdi fla ister")
    tokenizer, rendered, _ = prepare_rendered()
    base = load_base_model("cuda")
    if adapter is not None:
        model = PeftModel.from_pretrained(base, str(adapter))
    else:
        model = get_peft_model(base, lora_config())
    model.eval()
    dataset = Dataset.from_list(rendered).shuffle(seed=SEED)
    # Why: TRL'nin kendi veri hazırlığı (token + completion_mask → labels) ve dolgulu collator'ı yeniden kullanılır.
    trainer = SFTTrainer(
        model=model,
        args=sft_args(
            tempfile.mkdtemp(), 1, padding_free=False, gc=False, sequential=True
        ),
        train_dataset=dataset,
        processing_class=tokenizer,
    )
    ds = trainer.train_dataset
    padded_collator = trainer.data_collator
    free_collator = DataCollatorForLanguageModeling(
        pad_token_id=padded_collator.pad_token_id, padding_free=True
    )
    ds_len = [len(r["input_ids"]) for r in ds]
    by_len = longest_first_order(ds_len)
    batches = {
        "train_order_first4": list(range(4)),
        "longest4": by_len[:4],
        "shortest4": by_len[-4:],
    }
    inner, head = model.base_model.model.model, model.base_model.model.lm_head

    def hidden(inputs):
        inputs = {
            k: v.to("cuda") if hasattr(v, "to") else v
            for k, v in inputs.items()
            if k != "labels"
        }
        with torch.no_grad():
            return inner(**inputs).last_hidden_state

    report = {}
    for bname, idxs in batches.items():
        items = [ds[i] for i in idxs]
        Ls = [len(it["input_ids"]) for it in items]
        h_pad = hidden(padded_collator(items))
        h_free = hidden(free_collator(items))
        offs = [sum(Ls[:i]) for i in range(len(Ls))]
        stats: dict[str, dict[str, Acc]] = {}
        loss = {"padded": 0.0, "free": 0.0, "single": 0.0}
        n_lab = 0
        for i, it in enumerate(items):
            labels = torch.tensor(it["labels"])
            comp = (
                (labels[1:] != -100).nonzero().flatten()
            )  # t: logit t tahmin eder token t+1
            groups = {
                "completion_all": comp,
                "seq_start": torch.arange(min(EDGE, Ls[i])),
                "completion_start": comp[:EDGE],
            }
            h_single = hidden(padded_collator([it]))[0, : Ls[i]]
            hs = {
                "padded": h_pad[i, : Ls[i]],
                "free": h_free[0, offs[i] : offs[i] + Ls[i]],
                "single": h_single,
            }
            n_lab += len(comp)
            for gname, pos in groups.items():
                for chunk in torch.split(pos, 256):
                    c = chunk.to("cuda")
                    lg = {k: head(v[c]).float() for k, v in hs.items()}
                    if gname == "completion_all":
                        tgt = labels[chunk + 1].to("cuda")
                        for k, v in lg.items():
                            loss[k] += torch.nn.functional.cross_entropy(
                                v, tgt, reduction="sum"
                            ).item()
                    for pair in (
                        ("padded", "single"),
                        ("free", "single"),
                        ("free", "padded"),
                    ):
                        d = (lg[pair[0]] - lg[pair[1]]).abs()
                        agree = (
                            (lg[pair[0]].argmax(-1) == lg[pair[1]].argmax(-1))
                            .sum()
                            .item()
                        )
                        keys = [gname] + (
                            [f"{gname}/ex{i}"] if gname != "completion_all" else []
                        )
                        for key in keys:
                            stats.setdefault("-".join(pair) + " | " + key, Acc()).add(
                                d.max().item(),
                                d.sum().item(),
                                d.numel(),
                                agree,
                                len(chunk),
                            )
                    del lg
        report[bname] = {
            "indices": idxs,
            "lengths": Ls,
            "completion_tokens": n_lab,
            "loss_mean": {k: v / n_lab for k, v in loss.items()},
            "loss_abs_diff": {
                "free-padded": abs(loss["free"] - loss["padded"]) / n_lab,
                "padded-single": abs(loss["padded"] - loss["single"]) / n_lab,
                "free-single": abs(loss["free"] - loss["single"]) / n_lab,
            },
            "logit_diff": {k: a.result() for k, a in stats.items()},
        }
    out.write_text(
        json.dumps(
            {
                "adapter": str(adapter) if adapter else None,
                "gdn_path": path,
                "batches": report,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------- 2. hız ve tepe VRAM / 3. profil


def run_train(
    out: Path,
    steps: int,
    padding_free: bool,
    gc: bool,
    longest: bool,
    profile: bool = False,
) -> None:
    import torch
    from datasets import Dataset
    from transformers import TrainerCallback
    from trl import SFTTrainer

    from rxlab.training.kernels import gdn_path
    from rxlab.training.train_sft import load_base_model, lora_config

    tokenizer, rendered, lengths = prepare_rendered()
    if longest:
        rendered = [rendered[i] for i in longest_first_order(lengths)]
        dataset = Dataset.from_list(rendered)
    else:
        dataset = Dataset.from_list(rendered).shuffle(seed=SEED)
    trainer = SFTTrainer(
        model=load_base_model(),
        args=sft_args(tempfile.mkdtemp(), steps, padding_free, gc, sequential=longest),
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=lora_config(),
    )
    times: list[float] = []
    peaks: list[list[int]] = []
    prof = None
    if profile:
        from torch.profiler import ProfilerActivity, schedule
        from torch.profiler import profile as torch_profile

        # adım 1 bekleme, 2 ısınma, sonrası ölçülen
        prof = torch_profile(
            activities=[ProfilerActivity.CUDA, ProfilerActivity.CPU],
            schedule=schedule(wait=1, warmup=1, active=steps - 2),
        )

    class Timer(TrainerCallback):
        def on_step_begin(self, args, state, control, **kw):
            torch.cuda.synchronize()
            self.t0 = time.perf_counter()

        def on_step_end(self, args, state, control, **kw):
            torch.cuda.synchronize()
            times.append(time.perf_counter() - self.t0)
            peaks.append(
                [torch.cuda.max_memory_allocated(), torch.cuda.max_memory_reserved()]
            )
            if prof is not None:
                prof.step()

    trainer.add_callback(Timer())
    result = {
        "padding_free": padding_free,
        "gradient_checkpointing": gc,
        "longest_first": longest,
        "steps_requested": steps,
        "gdn_path": gdn_path(),
        "oom": None,
    }
    torch.cuda.reset_peak_memory_stats()
    try:
        if prof is not None:
            prof.start()
        trainer.train()
    except (torch.OutOfMemoryError, torch.AcceleratorError) as e:
        # Why: WSL sürücüsü bellek bitince OutOfMemoryError yerine AcceleratorError("out of memory") verebilir.
        if "out of memory" not in str(e).lower():
            raise
        result["oom"] = {"step": len(times) + 1, "message": str(e)[:200]}
    finally:
        if prof is not None:
            prof.stop()
    gib = 1024**3
    result.update(
        {
            "step_seconds": [round(t, 2) for t in times],
            **summarize_steps(times),
            "peak_allocated_gb": round(peaks[-1][0] / gib, 2) if peaks else None,
            "peak_reserved_gb": round(peaks[-1][1] / gib, 2) if peaks else None,
            "peak_after_oom_allocated_gb": round(
                torch.cuda.max_memory_allocated() / gib, 2
            ),
            "peak_after_oom_reserved_gb": round(
                torch.cuda.max_memory_reserved() / gib, 2
            ),
            "losses": [e["loss"] for e in trainer.state.log_history if "loss" in e],
        }
    )
    if prof is not None:
        from torch.autograd import DeviceType

        kernels: dict[str, float] = {}
        for e in prof.events():
            if e.device_type == DeviceType.CUDA:
                kernels[e.name] = kernels.get(e.name, 0.0) + e.device_time_total
        result["kernels_us"] = kernels
        result["groups"] = group_totals(kernels)
        result["profiled_steps"] = steps - 2
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")


# ---------------------------------------------------------------- orkestrasyon ve rapor


def _sub(raw: Path, name: str, args: list[str]) -> dict:
    path = raw / f"{name}.json"
    cmd = [sys.executable, "-m", "rxlab.training.sft_probe", *args, "--json", str(path)]
    with (raw / f"{name}.log").open("w") as log:
        rc = subprocess.run(
            cmd, check=False, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT
        ).returncode
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"error": f"alt süreç json yazmadan bitti (rc={rc}); bkz. {name}.log"}


def render_md(rep: dict) -> str:
    L = ["# SFT ölçüm raporu (K188, K189)", ""]
    eq = rep.get("equiv", {})
    L += [
        f"## 1. padding_free denkliği (GDN yolu: {eq.get('gdn_path')}, adaptör: {eq.get('adapter')})",
        "",
    ]
    for b, d in eq.get("batches", {}).items():
        L += [
            f"### {b} (uzunluklar {d['lengths']}, completion token {d['completion_tokens']})",
            f"Kayıp ort: {d['loss_mean']} · |Δ kayıp|: {d['loss_abs_diff']}",
            "",
            "| çift \\| grup | max abs | ort abs | argmax uyuşma | konum |",
            "|---|---|---|---|---|",
        ]
        for k, v in d["logit_diff"].items():
            L.append(
                f"| {k} | {v['max_abs']:.4g} | {v['mean_abs']:.4g} | {v['argmax_agree']:.4f} | {v['n_positions']} |"
            )
        L.append("")
    L += [
        "## 2. Hız ve tepe VRAM",
        "",
        "| varyant | tekrar | ilk adım s | s/adım (2.+) | tepe alloc GB | tepe rezerv GB | OOM | kayıplar |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, r in rep.get("speed", {}).items():
        if "error" in r:
            L.append(f"| {name} | | | | | | {r['error']} | |")
            continue
        oom = f"OOM adım {r['oom']['step']}" if r["oom"] else "-"
        L.append(
            f"| {name} | | {r['first_step_s']} | {r['mean_s_per_step']} | {r['peak_allocated_gb']} | {r['peak_reserved_gb']} | {oom} | {r['losses']} |"
        )
    pr = rep.get("profile", {})
    L += ["", "## 3. Profil (fla, GC açık, varsayılan)", ""]
    if "groups" in pr:
        L += [
            f"Ölçülen adım: {pr['profiled_steps']}; yalnız CUDA çekirdek olayları. Gruplama: çekirdek adı (küçük harf) sırayla ilk eşleşen kurala girer, hiçbiri değilse `other`:",
            "",
        ]
        L += [f"- `{g}`: `{p}`" for g, p in GROUP_RULES]
        L += ["", "| grup | CUDA µs | oran |", "|---|---|---|"]
        for g in GROUP_ORDER:
            L.append(
                f"| {g} | {pr['groups'][g]['us']} | {pr['groups'][g]['ratio']:.1%} |"
            )
        L.append("")
        for g in GROUP_ORDER:
            L.append(f"**{g}** en büyük çekirdekler: {pr['groups'][g]['top']}")
            L.append("")
    else:
        L.append(str(pr))
    return "\n".join(L) + "\n"


def run_all(
    out: Path, steps: int, repeats: int, longest_steps: int, adapter: Path | None
) -> None:
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rep: dict = {
        "settings": {"steps": steps, "repeats": repeats, "longest_steps": longest_steps}
    }
    ad = ["--adapter", str(adapter)] if adapter else []
    rep["equiv"] = _sub(raw, "equiv", ["equiv", *ad])
    rep["speed"] = {}
    variants = [(pf, gc) for pf in (False, True) for gc in (True, False)]
    for rep_i in range(1, repeats + 1):
        for pf, gc in variants:
            name = f"pf{int(pf)}_gc{int(gc)}_random_r{rep_i}"
            rep["speed"][name] = _sub(
                raw,
                name,
                [
                    "speed",
                    "--steps",
                    str(steps),
                    *(["--padding-free"] if pf else []),
                    *(["--gc"] if gc else []),
                ],
            )
    for pf, gc in variants:
        name = f"pf{int(pf)}_gc{int(gc)}_longest"
        rep["speed"][name] = _sub(
            raw,
            name,
            [
                "speed",
                "--longest-first",
                "--steps",
                str(longest_steps),
                *(["--padding-free"] if pf else []),
                *(["--gc"] if gc else []),
            ],
        )
    rep["profile"] = _sub(raw, "profile", ["profile", "--steps", "5"])
    (out / "sft_probe.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    (out / "sft_probe.md").write_text(render_md(rep), encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="mode", required=True)
    for m in ("equiv", "speed", "profile", "run"):
        s = sub.add_parser(m)
        s.add_argument("--json", type=Path)
        s.add_argument("--out", type=Path)
        s.add_argument("--steps", type=int, default=20)
        s.add_argument("--repeats", type=int, default=2)
        s.add_argument("--longest-steps", type=int, default=6)
        s.add_argument("--padding-free", action="store_true")
        s.add_argument("--gc", action="store_true")
        s.add_argument("--longest-first", action="store_true")
        s.add_argument(
            "--adapter",
            type=Path,
            default=DEFAULT_ADAPTER if DEFAULT_ADAPTER.exists() else None,
        )
    ns = p.parse_args()
    if ns.mode == "equiv":
        run_equiv(ns.json, ns.adapter)
    elif ns.mode == "speed":
        run_train(ns.json, ns.steps, ns.padding_free, ns.gc, ns.longest_first)
    elif ns.mode == "profile":
        run_train(ns.json, ns.steps, False, True, False, profile=True)
    else:
        run_all(ns.out, ns.steps, ns.repeats, ns.longest_steps, ns.adapter)
