"""A4 denklik ölçümü (K187 kapısı): fla Gated DeltaNet çekirdekleri ↔ transformers referans PyTorch yolu.

Kullanım: uv run --group ml python -m rxlab.training.fla_equivalence --out reports/egitim/fla_denklik
Yan etki: `<out>/fla_denklik.json` ve `fla_denklik.md` yazar. Tolerans yok: yalnız fark ölçüleri raporlanır.
Çekirdek: sarmalı işlev fla'ya çözülür, `__wrapped__` saf PyTorch referanstır. Model düzeyi: referans yolu
`sys.modules["fla"] = None` ile alt süreçte koşar (transformers dekoratörü import anında çözer).
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ADAPTER = ROOT / "runs" / "sft-20261120-1034" / "adapter"
DATA = ROOT / "data" / "sft" / "v1" / "sft_ilk.jsonl"
KERNEL_T = (512, 1024, 2048, 3072)
KERNEL_B = 4
RECURRENT_STEPS = 64
MODEL_EXAMPLES = 8
MODEL_MICRO_BATCH = 4
FALLBACK_MARK = "is falling back to its reference PyTorch implementation"
GRADS = ("q", "k", "v", "g", "beta")


def diff_stats(a, b) -> dict:
    """a ↔ b: max/ortalama mutlak fark, bağıl fark ‖a−b‖/‖b‖ ve a'daki NaN/Inf sayısı (fp32'de hesaplanır)."""
    a, b = a.detach().float(), b.detach().float()
    d = (a - b).abs()
    return {
        "max_abs": d.max().item(),
        "mean_abs": d.mean().item(),
        "rel": ((a - b).norm() / b.norm()).item(),
        "nonfinite": int((~a.isfinite()).sum().item()),
    }


# ---------------------------------------------------------------- çekirdek düzeyi


def _kernel_shapes() -> tuple[int, int, int]:
    from transformers import AutoConfig

    from rxlab.selected_config import MODEL_ID

    c = AutoConfig.from_pretrained(MODEL_ID).text_config
    # Why: GDN forward q/k'yi num_v_heads'e tekrarlar (modeling_qwen3_5.py:608); çekirdek H = value head sayısı.
    return c.linear_num_value_heads, c.linear_key_head_dim, c.linear_value_head_dim


def _kernel_inputs(b, t, h, k, v, device):
    import torch

    gen = torch.Generator(device=device).manual_seed(0)

    def rn(*shape):
        return torch.randn(*shape, device=device, generator=gen)

    return {
        "q": rn(b, t, h, k),
        "k": rn(b, t, h, k),
        "v": rn(b, t, h, v),
        "g": -(torch.rand(b, t, h, device=device, generator=gen) * 0.5 + 0.01),
        "beta": rn(b, t, h).sigmoid(),
        "w": rn(b, t, h, v),
    }


def _run_chunk(fn, base, dtype):
    """Modeldeki çağrı imzası (modeling_qwen3_5.py:626); g her zaman fp32, kayıp = Σ çıktı·w."""
    import torch

    leaves = {
        n: base[n].to(torch.float32 if n == "g" else dtype).requires_grad_()
        for n in GRADS
    }
    out, _ = fn(
        leaves["q"],
        leaves["k"],
        leaves["v"],
        g=leaves["g"],
        beta=leaves["beta"],
        initial_state=None,
        output_final_state=False,
        use_qk_l2norm_in_kernel=True,
        cu_seqlens=None,
    )
    (out.float() * base["w"]).sum().backward()
    return {"out": out.detach(), **{n: leaves[n].grad for n in GRADS}}


def _pair(a: dict, b: dict) -> dict:
    return {name: diff_stats(a[name], b[name]) for name in ("out", *GRADS)}


def _chunk_case(t, b, h, k, v, device) -> dict:
    import torch
    from transformers.models.qwen3_5 import modeling_qwen3_5 as m

    base = _kernel_inputs(b, t, h, k, v, device)
    fla = _run_chunk(m.torch_chunk_gated_delta_rule, base, torch.bfloat16)
    ref = _run_chunk(m.torch_chunk_gated_delta_rule.__wrapped__, base, torch.bfloat16)
    ref32 = _run_chunk(m.torch_chunk_gated_delta_rule.__wrapped__, base, torch.float32)
    return {
        "T": t,
        "B": b,
        "fla_vs_ref_bf16": _pair(fla, ref),
        "ref_bf16_vs_ref_fp32": _pair(ref, ref32),
        "fla_vs_ref_fp32": _pair(fla, ref32),
    }


def _recurrent_case(h, k, v, device) -> dict:
    import torch
    from transformers.models.qwen3_5 import modeling_qwen3_5 as m

    base = _kernel_inputs(KERNEL_B, RECURRENT_STEPS, h, k, v, device)

    def run(fn):
        state = torch.zeros(KERNEL_B, h, k, v, device=device)
        outs = []
        with torch.no_grad():
            for i in range(RECURRENT_STEPS):
                s = slice(i, i + 1)
                o, state = fn(
                    base["q"][:, s].bfloat16(),
                    base["k"][:, s].bfloat16(),
                    base["v"][:, s].bfloat16(),
                    g=base["g"][:, s],
                    beta=base["beta"][:, s].bfloat16(),
                    initial_state=state,
                    output_final_state=True,
                    use_qk_l2norm_in_kernel=True,
                    cu_seqlens=None,
                )
                outs.append(o)
        return torch.cat(outs, dim=1), state

    fla_o, fla_s = run(m.torch_recurrent_gated_delta_rule)
    ref_o, ref_s = run(m.torch_recurrent_gated_delta_rule.__wrapped__)
    return {
        "steps": RECURRENT_STEPS,
        "B": KERNEL_B,
        "out": diff_stats(fla_o, ref_o),
        "final_state": diff_stats(fla_s, ref_s),
    }


def run_kernel_level(device="cuda") -> dict:
    import torch

    h, k, v = _kernel_shapes()
    cases = []
    for t in KERNEL_T:
        for b in (KERNEL_B, KERNEL_B // 2):
            try:
                cases.append(_chunk_case(t, b, h, k, v, device))
                break
            except torch.OutOfMemoryError:
                torch.cuda.empty_cache()
                print(f"OOM T={t} B={b}", flush=True)
        else:
            cases.append({"T": t, "oom": True})
    return {
        "H": h,
        "K": k,
        "V": v,
        "chunk": cases,
        "recurrent": _recurrent_case(h, k, v, device),
    }


# ---------------------------------------------------------------- model düzeyi


def _batches(examples, tokenizer, max_length):
    """TRL ile aynı: completion-only maske = prompt token sayısı kadar başı atla; sağ dolgu."""
    import torch

    from rxlab.training.sft_data import render

    rows = []
    for ex in examples:
        r = render(ex, tokenizer)
        n_prompt = len(tokenizer(r["prompt"])["input_ids"])
        ids = tokenizer(r["prompt"] + r["completion"])["input_ids"][:max_length]
        rows.append((ids, n_prompt))
    for s in range(0, len(rows), MODEL_MICRO_BATCH):
        chunk = rows[s : s + MODEL_MICRO_BATCH]
        width = max(len(i) for i, _ in chunk)
        pad = tokenizer.pad_token_id
        ids = torch.tensor([i + [pad] * (width - len(i)) for i, _ in chunk])
        mask = torch.tensor([[1] * len(i) + [0] * (width - len(i)) for i, _ in chunk])
        comp = torch.zeros_like(mask)
        for j, (i, n) in enumerate(chunk):
            comp[j, n : len(i)] = 1
        yield ids, mask, comp


def model_worker(mode: str, out: Path) -> None:
    """Tek yol (fla | ref) için logit ve kayıp üretir. `ref`te fla import edilemez kılınır."""
    if mode == "ref":
        sys.modules["fla"] = None  # hub_kernels.py:1010-1018 → torch referansı
    import torch
    import torch.nn.functional as F
    from peft import PeftModel
    from transformers import AutoTokenizer

    from rxlab.selected_config import MODEL_ID
    from rxlab.tools.rule_base import RuleBase
    from rxlab.training.sft_data import build_examples, load_records
    from rxlab.training.train_sft import (
        SFT_MAX_LENGTH,
        load_base_model,
        verify_adapter_keys,
    )

    rule_base = RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    examples = build_examples(load_records(DATA), rule_base)[:MODEL_EXAMPLES]
    model = PeftModel.from_pretrained(load_base_model(), str(ADAPTER))
    verify_adapter_keys(ADAPTER, model)
    model = model.to("cuda").eval()
    inner = model.base_model.model  # Qwen3_5ForConditionalGeneration (LoRA yerinde)
    for i, (ids, mask, comp) in enumerate(
        _batches(examples, tokenizer, SFT_MAX_LENGTH)
    ):
        with torch.no_grad():
            hidden = inner.model(
                input_ids=ids.cuda(), attention_mask=mask.cuda()
            ).last_hidden_state
            # t konumunun logit'i t+1'i tahmin eder
            sel = comp[:, 1:].bool().cuda()
            logits = inner.lm_head(hidden[:, :-1][sel])
            labels = ids[:, 1:].cuda()[sel]
            loss = F.cross_entropy(logits.float(), labels)
        torch.save(
            {"logits": logits.cpu(), "labels": labels.cpu(), "loss": loss.item()},
            out / f"{mode}_{i}.pt",
        )
        del hidden, logits


def _spawn_worker(mode: str, tmp: Path) -> str:
    log = tmp / f"{mode}.log"
    with log.open("w") as f:
        r = subprocess.run(
            [
                sys.executable,
                "-m",
                "rxlab.training.fla_equivalence",
                "--worker",
                mode,
                "--out",
                str(tmp),
            ],
            stdout=f,
            stderr=subprocess.STDOUT,
            check=False,
            cwd=ROOT,
        )
    text = log.read_text(errors="replace")
    if r.returncode:
        raise RuntimeError(f"{mode} işçisi başarısız:\n{text[-3000:]}")
    return text


def run_model_level() -> dict:
    import torch

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        logs = {m: _spawn_worker(m, tmp) for m in ("fla", "ref")}
        mbs = []
        for i in range(MODEL_EXAMPLES // MODEL_MICRO_BATCH):
            a, b = (torch.load(tmp / f"{m}_{i}.pt") for m in ("fla", "ref"))
            assert torch.equal(a["labels"], b["labels"])
            la, lb = a["logits"].float(), b["logits"].float()
            mbs.append(
                {
                    "tokens": int(la.shape[0]),
                    "logits": diff_stats(la, lb),
                    "argmax_agreement": (la.argmax(-1) == lb.argmax(-1))
                    .float()
                    .mean()
                    .item(),
                    "loss_fla": a["loss"],
                    "loss_ref": b["loss"],
                    "loss_abs_diff": abs(a["loss"] - b["loss"]),
                }
            )
    return {
        "examples": MODEL_EXAMPLES,
        "micro_batch": MODEL_MICRO_BATCH,
        "micro_batches": mbs,
        "fallback_warning_in_fla_run": FALLBACK_MARK in logs["fla"],
        "fallback_warning_in_ref_run": FALLBACK_MARK in logs["ref"],
    }


# ---------------------------------------------------------------- rapor


def render_md(rep: dict) -> str:
    k = rep["kernel"]
    f = lambda x: f"{x:.3e}"
    lines = [
        "# A4 fla denklik ölçümü",
        "",
        f"Şekil: H={k['H']} K={k['K']} V={k['V']}, bf16 girdi (g fp32). Karar kullanıcıda; tolerans yok.",
        "",
        "## Çekirdek (chunk, ileri + geri)",
        "",
        "| T | B | ölçü | fla↔ref_bf16 maxabs | rel | ref_bf16↔ref_fp32 maxabs | rel | NaN/Inf (fla) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in k["chunk"]:
        if c.get("oom"):
            lines.append(f"| {c['T']} | OOM | | | | | | |")
            continue
        for name in ("out", *GRADS):
            a, n = c["fla_vs_ref_bf16"][name], c["ref_bf16_vs_ref_fp32"][name]
            lines.append(
                f"| {c['T']} | {c['B']} | {name} | {f(a['max_abs'])} | {f(a['rel'])} | {f(n['max_abs'])} | {f(n['rel'])} | {a['nonfinite']} |"
            )
    r = k["recurrent"]
    lines += [
        "",
        f"## Recurrent ({r['steps']} tek-token adım, ileri)",
        f"- çıktı: {r['out']}",
        f"- son durum: {r['final_state']}",
        "",
        "## Model düzeyi",
    ]
    m = rep.get("model")
    if m:
        lines.append(
            f"fla uyarısı fla koşusunda: {m['fallback_warning_in_fla_run']}; referans koşusunda: {m['fallback_warning_in_ref_run']}"
        )
        for i, b in enumerate(m["micro_batches"]):
            lines.append(
                f"- mb{i}: token={b['tokens']} logit maxabs={f(b['logits']['max_abs'])} meanabs={f(b['logits']['mean_abs'])} "
                f"argmax uyuşma={b['argmax_agreement']:.6f} kayıp fla={b['loss_fla']:.6f} ref={b['loss_ref']:.6f} |fark|={f(b['loss_abs_diff'])}"
            )
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--worker", choices=("fla", "ref"))
    ns = p.parse_args()
    if ns.worker:
        model_worker(ns.worker, ns.out)
        return
    ns.out.mkdir(parents=True, exist_ok=True)
    rep = {"kernel": run_kernel_level()}
    rep["model"] = run_model_level()
    (ns.out / "fla_denklik.json").write_text(
        json.dumps(rep, indent=2), encoding="utf-8"
    )
    (ns.out / "fla_denklik.md").write_text(render_md(rep), encoding="utf-8")


if __name__ == "__main__":
    main()
