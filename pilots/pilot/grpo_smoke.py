"""GRPO deneme koşusu: LFM3 + LoRA, ödül = doğrulayıcı (değişmezlik etiketi). Soru: çalışıyor mu, adım kaç sn, VRAM?

Kullanım: python -u grpo_smoke.py <model_id> <sft.jsonl> <çıktı.json> [adım] [sft_adaptörü]
"""
import json, random, re, sys, time, os

import torch
from datasets import Dataset
from peft import LoraConfig, PeftModel
from transformers import AutoModelForCausalLM, TrainerCallback
from trl import GRPOConfig, GRPOTrainer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from degismezlik import RULES  # noqa: E402

AYRIM = 2500  # Why: ilk 2500 satır SFT ısınmasına, kalanı GRPO ve değerlendirmeye — ezber ölçüme karışmasın
LABELS = ("ONAYLA", "DOZ_DUZELT", "KONTRENDIKASYON", "SOR")
RULE_TEXT = "\n".join(f"- {e} ({', '.join(r['ticari'])}; tabletler {r['dozlar']} mg): "
                      + (f"eGFR < {r['kontr']} → KONTRENDIKASYON; " if r["kontr"] else "")
                      + f"eGFR < {r['azalt']} ve günlük doz > {r['tavan']} mg → DOZ_DUZELT; aksi hâlde ONAYLA." for e, r in RULES.items())
PROMPT = ("Reçete ön tarama asistanısın. Kurallar:\n" + RULE_TEXT +
          "\n- eGFR yoksa kreatinin, yaş ve cinsiyetten CKD-EPI 2021 ile hesaplanır. Eksik bilgi kararı değiştirebiliyorsa SOR, "
          "değiştiremiyorsa kararı ver.\nKısa düşün. Son satıra yalnız şunu yaz: KARAR: <ONAYLA|DOZ_DUZELT|KONTRENDIKASYON|SOR>\n\nNot: ")


def norm(s):
    return s.translate(str.maketrans("İıÜüÖöÇçŞşĞğ", "IiUuOoCcSsGg")).upper()


def odul(completions, etiket, **_):
    """+1 doğru; yanlış SOR -0.3 (gereksiz soru); yanlış karar -1; etiket yok/kesik -1."""
    out = []
    for c, gold in zip(completions, etiket):
        text = c[0]["content"] if isinstance(c, list) else c
        tail = norm(text.split("</think>")[-1])
        m = re.findall(r"KARAR\s*:\s*\**\s*(ONAYLA|DOZ_DUZELT|KONTRENDIKASYON|SOR)\b", tail)
        if not m:
            out.append(-1.0)
        elif m[-1] == gold:
            out.append(1.0)
        else:
            out.append(-0.3 if m[-1] == "SOR" else -1.0)
    return out


class Saat(TrainerCallback):
    def on_step_begin(self, args, state, control, **kw):
        self.t0 = time.time()

    def on_step_end(self, args, state, control, **kw):
        print(f"ADIM {state.global_step}/{state.max_steps} | {time.time() - self.t0:.1f} sn | VRAM tepe "
              f"{torch.cuda.max_memory_allocated() / 2**30:.2f} GB", flush=True)

    def on_log(self, args, state, control, logs=None, **kw):
        keep = {k: round(v, 3) for k, v in (logs or {}).items() if isinstance(v, (int, float)) and
                any(s in k for s in ("reward", "length", "zero_std", "clip", "kl", "loss"))}
        print("  LOG", json.dumps(keep), flush=True)


def main():
    MODEL, SFT, OUT = sys.argv[1:4]
    STEPS = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    ADAPTER = sys.argv[5] if len(sys.argv) > 5 else None
    rows = [json.loads(l) for l in open(SFT, encoding="utf-8")][AYRIM:]
    rng = random.Random(3)
    by = {lb: [r for r in rows if r["etiket"] == lb] for lb in LABELS}
    pick = [r for lb in LABELS for r in rng.sample(by[lb], 16)]
    rng.shuffle(pick)
    ds = Dataset.from_list([{"prompt": [{"role": "user", "content": PROMPT + r["not_"]}], "etiket": r["etiket"]} for r in pick])
    cfg = GRPOConfig(output_dir="/tmp/grpo_smoke", max_steps=STEPS, per_device_train_batch_size=4, num_generations=4,
                     max_completion_length=768, learning_rate=5e-6, bf16=True, gradient_checkpointing=True,
                     logging_steps=1, report_to="none", save_strategy="no", temperature=1.0,
                     model_init_kwargs=None if ADAPTER else {"dtype": torch.bfloat16, "trust_remote_code": True})
    lora = LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", task_type="CAUSAL_LM")
    model = MODEL
    if ADAPTER:  # Why: SFT ısınmasını ağırlıklara göm, GRPO onun üstüne yeni LoRA açsın
        model = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(
            MODEL, dtype=torch.bfloat16, trust_remote_code=True), ADAPTER).merge_and_unload()
    tr = GRPOTrainer(model=model, reward_funcs=odul, args=cfg, train_dataset=ds, peft_config=lora, callbacks=[Saat()])
    t0 = time.time()
    tr.train()
    json.dump(dict(model=MODEL, adim=STEPS, toplam_sn=round(time.time() - t0, 1),
                   vram_tepe_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2), log=tr.state.log_history),
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("BİTTİ", round(time.time() - t0, 1), "sn", flush=True)


if __name__ == "__main__":
    main()
