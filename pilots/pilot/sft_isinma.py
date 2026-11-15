"""SFT ısınma pilotu: kısa Türkçe düşünme + KARAR hedefiyle LoRA SFT, sonra ayrı 40 vakada doğruluk/uzunluk/kesilme.

Kullanım: python -u sft_isinma.py <model_id> <sft.jsonl> <adaptör_dizini> <çıktı.json>
"""
import json, random, sys, time

import torch
from datasets import Dataset
from peft import LoraConfig
from transformers import AutoTokenizer
from trl import SFTConfig, SFTTrainer

from grpo_smoke import AYRIM, LABELS, PROMPT, odul

MODEL, SFT, ADAPTER, OUT = sys.argv[1:5]
N_ETIKET, N_TEST, MAX_NEW = 150, 10, 256


def main():
    rows = [json.loads(l) for l in open(SFT, encoding="utf-8")]
    rng = random.Random(1)
    egitim = [r for lb in LABELS for r in rng.sample([r for r in rows[:AYRIM] if r["etiket"] == lb], N_ETIKET)]
    test = [r for lb in LABELS for r in rng.sample([r for r in rows[AYRIM:] if r["etiket"] == lb], N_TEST)]
    rng.shuffle(egitim)
    ds = Dataset.from_list([{"prompt": [{"role": "user", "content": PROMPT + r["not_"]}],
                             "completion": [{"role": "assistant", "content": f"<think>\n{r['dusunme']}\n</think>\n\nKARAR: {r['etiket']}"}]}
                            for r in egitim])
    cfg = SFTConfig(output_dir="/tmp/sft_isinma", num_train_epochs=1, per_device_train_batch_size=8, learning_rate=2e-4,
                    bf16=True, gradient_checkpointing=True, logging_steps=10, report_to="none", save_strategy="no",
                    max_length=1024, model_init_kwargs={"dtype": torch.bfloat16, "trust_remote_code": True})
    lora = LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", task_type="CAUSAL_LM")
    tr = SFTTrainer(model=MODEL, args=cfg, train_dataset=ds, peft_config=lora)
    t0 = time.time()
    tr.train()
    sft_sn = time.time() - t0
    tr.save_model(ADAPTER)
    print(f"SFT bitti: {len(egitim)} örnek, {sft_sn:.0f} sn", flush=True)

    tok, model = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True), tr.model.eval()
    sonuc, t1 = [], time.time()
    for r in test:
        ids = tok.apply_chat_template([{"role": "user", "content": PROMPT + r["not_"]}], add_generation_prompt=True,
                                      return_tensors="pt", return_dict=True).to("cuda")
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=MAX_NEW, do_sample=False)
        new = out[0, ids["input_ids"].shape[1]:]
        text = tok.decode(new, skip_special_tokens=True)
        puan = odul([text], [r["etiket"]])[0]
        sonuc.append(dict(not_=r["not_"], altin=r["etiket"], cevap=text[-200:], token=len(new), kesildi=len(new) >= MAX_NEW, odul=puan))
        print(f"  [{len(sonuc):02d}] altın {r['etiket']:15s} | ödül {puan:+.1f} | {len(new)} tok | {text[-90:]!r}", flush=True)
    ozet = dict(sft_ornek=len(egitim), sft_sn=round(sft_sn), test=len(test),
                dogru=sum(s["odul"] == 1.0 for s in sonuc), kesilen=sum(s["kesildi"] for s in sonuc),
                ort_token=round(sum(s["token"] for s in sonuc) / len(sonuc), 1),
                etiket_dogru={lb: sum(s["odul"] == 1.0 for s in sonuc if s["altin"] == lb) for lb in LABELS},
                test_sn=round(time.time() - t1))
    json.dump(dict(ozet=ozet, ornekler=sonuc), open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("SONUÇ " + json.dumps(ozet, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
