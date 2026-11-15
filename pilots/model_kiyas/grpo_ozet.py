"""GRPO koşu özetleri yan yana: toplam süre, adım başı süre, VRAM, sinyalli adım (frac_reward_zero_std < 1), ort. ödül, ort. uzunluk."""
import json, sys

for f in sys.argv[1:]:
    d = json.load(open(f, encoding="utf-8"))
    log = [l for l in d["log"] if "reward" in l]
    sinyal = sum(l.get("frac_reward_zero_std", 0) < 1 for l in log)
    ort = lambda k: round(sum(l.get(k, 0) for l in log) / max(len(log), 1), 3)
    uz = next((k for k in log[0] if "mean_length" in k), None) if log else None
    print(f"{f}: {d['adim']} adım, {d['toplam_sn']} sn ({d['toplam_sn'] / d['adim']:.1f} sn/adım), VRAM {d['vram_tepe_gb']} GB, "
          f"sinyalli {sinyal}/{len(log)}, ort. ödül {ort('reward')}, ort. uzunluk {ort(uz) if uz else '-'}")
