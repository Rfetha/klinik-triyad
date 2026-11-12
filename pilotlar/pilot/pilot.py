"""LFM3-1.7B fizibilite pilotu: tokenizer, Türkçe reçete okuma, bağlamdaki kuralı uygulama.

Kurallar örnek amaçlıdır (klinik doğruluk iddiası yok); altın Python'la hesaplanır.
Kullanım: python -u pilot.py <model_id> <çıktı.json>
"""
import json, random, re, sys, time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL, OUT = sys.argv[1], sys.argv[2]
N = 20  # görev başına vaka
MAX_NEW = 1536
LABELS = ("ONAYLA", "DOZ_DUZELT", "KONTRENDIKASYON", "SOR")

# Örnek kural tablosu: eGFR < kontr -> KONTRENDIKASYON; kontr <= eGFR < azalt ve günlük doz > tavan -> DOZ_DUZELT
RULES = {
    "metformin": dict(ticari=["Glifor", "Glucophage", "Matofin"], kontr=30, azalt=45, tavan=1000, dozlar=[500, 850, 1000]),
    "dabigatran": dict(ticari=["Pradaxa"], kontr=30, azalt=50, tavan=220, dozlar=[110, 150]),
    "gabapentin": dict(ticari=["Neurontin", "Gabateva"], kontr=0, azalt=60, tavan=900, dozlar=[300, 400, 600]),
    "ibuprofen": dict(ticari=["Brufen", "Pedifen"], kontr=30, azalt=60, tavan=1200, dozlar=[200, 400, 600]),
}
TANI = ["Tip 2 DM", "HT + DM", "atriyal fibrilasyon", "postherpetik nevralji", "diz ağrısı", "KBH evre 3"]
KEZ_KELIME = {1: "bir", 2: "iki", 3: "üç"}


def tr_num(x):
    return f"{x:.1f}".replace(".", ",")


def make_case(rng, i):
    etken = rng.choice(list(RULES))
    r = RULES[etken]
    ad = rng.choice(r["ticari"] + [etken.capitalize()])
    doz, kez = rng.choice(r["dozlar"]), rng.choice([1, 2, 3])
    egfr = None if i % 5 == 4 else rng.randint(15, 95)  # her 5 vakadan biri eGFR'siz
    kr = tr_num(rng.uniform(0.7, 3.5))
    yas, cins = rng.randint(35, 88), rng.choice(["E", "K"])
    lab = "" if egfr is None else rng.choice([
        f"Kreatinin {kr} mg/dL, eGFR {egfr} mL/dk/1,73m².",
        f"Lab: kre {kr}, GFR:{egfr}.",
        f"eGFR={egfr} ml/dk, kreatinin {kr}.",
    ])
    rec = rng.choice([
        f"Reçete: {ad} {doz} mg {kez}x1.",
        f"Rp/ {ad} {doz}mg tb {kez}x1 tok",
        f"İlaç: {ad} {doz} mg günde {KEZ_KELIME[kez]} kez.",
    ])
    head = rng.choice([f"Hasta {yas} yaş, {'erkek' if cins == 'E' else 'kadın'}. Tanı: {rng.choice(TANI)}.",
                       f"{yas}Y {cins}, {rng.choice(TANI)}."])
    if egfr is None:
        karar = "SOR"
    elif egfr < r["kontr"]:
        karar = "KONTRENDIKASYON"
    elif egfr < r["azalt"] and doz * kez > r["tavan"]:
        karar = "DOZ_DUZELT"
    else:
        karar = "ONAYLA"
    return dict(not_=" ".join(x for x in [head, lab, rec] if x), ilac=ad, etken=etken, doz_mg=doz,
                gunluk_kez=kez, egfr=egfr, karar=karar)


RULE_TEXT = "\n".join(
    f"- {e} (ticari adlar: {', '.join(r['ticari'])}): "
    + (f"eGFR < {r['kontr']} ise KONTRENDIKASYON; " if r["kontr"] else "")
    + f"eGFR < {r['azalt']} iken günlük toplam doz {r['tavan']} mg'ı aşıyorsa DOZ_DUZELT; aksi hâlde ONAYLA."
    for e, r in RULES.items())

P_EXTRACT = ("Aşağıdaki Türkçe klinik nottan bilgileri çıkar. Yalnız şu JSON'u yaz: "
             '{"ilac": "<notta yazdığı gibi ilaç adı>", "doz_mg": <sayı>, "gunluk_kez": <sayı>, "egfr": <sayı ya da null>}\n\nNot: ')
P_RULE = ("Sen bir reçete ön tarama asistanısın. Yalnız aşağıdaki kuralları uygula.\n" + RULE_TEXT +
          "\n- Notta eGFR yoksa karar SOR olur.\nKararı yalnız şu biçimde yaz: KARAR: <ONAYLA|DOZ_DUZELT|KONTRENDIKASYON|SOR>\n\nNot: ")

TERMS = ("kontrendikasyon farmakokinetik nefrotoksisite hiperpotasemi trombositopeni antikoagülan hipoglisemi "
         "glomerüler filtrasyon hızı kreatinin klirensi böbrek yetmezliği karaciğer fonksiyon testleri elektrolit dengesizliği "
         "asetilsalisilik asit amoksisilin klavulanik asit metoprolol süksinat levotiroksin sodyum "
         "gastrointestinal kanama anjiyotensin dönüştürücü enzim inhibitörü proton pompası inhibitörü "
         "kullanma talimatı kısa ürün bilgisi reçetelenmesi uygun görülmemiştir").split()
TR_EN = [  # paralel cümleler: TR/EN token oranı
    ("Hastanın böbrek fonksiyonları bozulmuş olduğundan metformin dozunun azaltılması gerekmektedir.",
     "Since the patient's kidney function is impaired, the metformin dose needs to be reduced."),
    ("eGFR değeri 30'un altında olan hastalarda bu ilacın kullanımı kontrendikedir.",
     "Use of this drug is contraindicated in patients with an eGFR below 30."),
    ("Antikoagülan tedavi alan hastalarda gastrointestinal kanama riski artmaktadır.",
     "The risk of gastrointestinal bleeding is increased in patients receiving anticoagulant therapy."),
    ("Karaciğer fonksiyon testleri yükselmiş hastalarda dikkatli kullanılmalıdır.",
     "It should be used with caution in patients with elevated liver function tests."),
]
TR_CHARS = set("çğıöşüÇĞİÖŞÜ")


def tokenizer_stats(tok):
    pieces = [len(tok.encode(t, add_special_tokens=False)) for t in TERMS]
    tr = sum(len(tok.encode(a, add_special_tokens=False)) for a, _ in TR_EN)
    en = sum(len(tok.encode(b, add_special_tokens=False)) for _, b in TR_EN)
    return dict(vocab=len(tok), terim_basina_token=round(sum(pieces) / len(pieces), 2),
                terim_4plus_parca_orani=round(sum(p >= 4 for p in pieces) / len(pieces), 2),
                tr_en_token_orani=round(tr / en, 2))


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def norm(s):
    # Why: model "Karar:", "DOZ_DÜZELT", "KONTRENDİKASYON" yazabilir; büyük harfe çevirmeden önce Türkçe harfleri sadeleştir
    return s.translate(str.maketrans("İıÜüÖöÇçŞşĞğ", "IiUuOoCcSsGg")).upper()


def split_think(raw):
    """(düşünme, cevap, düşünme_kapandı) — LFM3 şablonu <think>'i istemde açar, çıktıda yalnız </think> görünür."""
    if "</think>" in raw:
        th, ans = raw.split("</think>", 1)
        return th.replace("<think>", ""), ans, True
    return raw, "", False


def main():
    rng = random.Random(7)
    cases = [make_case(rng, i) for i in range(N)]
    tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
    res = dict(model=MODEL, tokenizer=tokenizer_stats(tok), max_new_tokens=MAX_NEW, ornekler=[])
    try:
        model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True, dtype=torch.bfloat16, device_map="cuda")
    except ValueError:  # Why: Qwen3.5 çok kipli; metin sınıfı Auto eşlemesinde yoksa görüntü-metin sınıfıyla yüklenir
        from transformers import AutoModelForImageTextToText
        model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda")
    model.eval()
    torch.cuda.reset_peak_memory_stats()
    print(f"model yüklendi: {MODEL} | VRAM {torch.cuda.memory_allocated() / 2**30:.1f} GB | {N} vaka x 2 görev | max {MAX_NEW} token", flush=True)
    S = dict.fromkeys(["ilac", "ilac_esnek", "doz_mg", "gunluk_kez", "egfr", "json_gecerli",
                       "karar", "karar_esnek", "kesildi", "turkce_dusunme"], 0)
    gen_tokens, gen_time, think_lens = 0, 0.0, []
    for i, c in enumerate(cases, 1):
        print(f"\n[{i:02d}/{N}] NOT: {c['not_']}", flush=True)
        for task, prompt in (("extract", P_EXTRACT), ("rule", P_RULE)):
            msgs = [{"role": "user", "content": prompt + c["not_"]}]
            ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True).to("cuda")
            t0 = time.time()
            with torch.no_grad():
                out = model.generate(**ids, max_new_tokens=MAX_NEW, do_sample=False)
            dt = time.time() - t0
            new = out[0, ids["input_ids"].shape[1]:]
            gen_tokens += len(new); gen_time += dt
            raw = tok.decode(new, skip_special_tokens=False)
            th, ans, closed = split_think(raw)
            ans = re.sub(r"<\|[^>]*\|>", "", ans).strip()
            # Why: düşünme bloğu hiç açılmıyorsa (düşünmesiz model) bütün çıktı cevaptır
            if not closed and len(new) < MAX_NEW:
                ans, th, closed = re.sub(r"<\|[^>]*\|>", "", raw).strip(), "", True
            cut = not closed
            S["kesildi"] += cut
            th_len = len(tok.encode(th, add_special_tokens=False)) if th.strip() else 0
            think_lens.append(th_len)
            tr_think = th_len > 0 and sum(ch in TR_CHARS for ch in th) / max(1, len(th)) > 0.01
            S["turkce_dusunme"] += tr_think
            rec = dict(gorev=task, not_=c["not_"], dusunme_token=th_len, kesildi=cut, cevap=ans, dusunme_basi=th[:300])
            if task == "extract":
                m = re.search(r"\{.*\}", ans, re.S)
                try:
                    j = json.loads(m.group(0)) if m else None
                except json.JSONDecodeError:
                    j = None
                if isinstance(j, dict):
                    S["json_gecerli"] += 1
                    pred = str(j.get("ilac", "")).strip().lower()
                    ok = [pred == c["ilac"].lower(), c["ilac"].lower() in pred,
                          num(j.get("doz_mg")) == c["doz_mg"], num(j.get("gunluk_kez")) == c["gunluk_kez"],
                          (j.get("egfr") is None) if c["egfr"] is None else num(j.get("egfr")) == c["egfr"]]
                    for k, v in zip(("ilac", "ilac_esnek", "doz_mg", "gunluk_kez", "egfr"), ok):
                        S[k] += v
                    isaret = " ".join(f"{k}{'✓' if v else '✗'}" for k, v in zip(("ilaç", "ilaç~", "doz", "kez", "eGFR"), ok))
                    kisa = json.dumps(j, ensure_ascii=False)
                else:
                    isaret, kisa = "JSON YOK ✗", ("KESİLDİ, son: " if cut else "") + (ans or th)[-120:].replace("\n", " ")
                rec["altin"] = {k: c[k] for k in ("ilac", "doz_mg", "gunluk_kez", "egfr")}
                altin = f"{c['ilac']} {c['doz_mg']}mg {c['gunluk_kez']}x eGFR={c['egfr']}"
            else:
                a = norm(ans)
                strict = re.findall(r"KARAR\s*[:=]\s*\**\s*(ONAYLA|DOZ_DUZELT|KONTRENDIKASYON|SOR)\b", a)
                loose = re.findall(r"\b(ONAYLA|DOZ_DUZELT|KONTRENDIKASYON|SOR)\b", a)
                s_ok = bool(strict) and strict[-1] == c["karar"]
                l_ok = bool(loose) and loose[-1] == c["karar"]
                S["karar"] += s_ok; S["karar_esnek"] += l_ok
                rec["altin"] = altin = c["karar"]
                kisa = ("KESİLDİ, son: " + th[-100:].replace("\n", " ")) if cut else (loose[-1] if loose else "etiket yok: " + ans[-80:].replace("\n", " "))
                isaret = f"katı{'✓' if s_ok else '✗'} esnek{'✓' if l_ok else '✗'}"
            res["ornekler"].append(rec)
            print(f"  {'okuma' if task == 'extract' else 'kural'} | altın: {altin}\n"
                  f"        | model: {kisa}\n"
                  f"        | {isaret} | düşünme {th_len} tok{' (Türkçe)' if tr_think else ''}{' KESİLDİ' if cut else ''} | {len(new)} tok, {dt:.1f} sn", flush=True)
        print(f"  ara toplam: okuma alanları {S['ilac_esnek'] + S['doz_mg'] + S['gunluk_kez'] + S['egfr']}/{4 * i} (esnek ilaç)"
              f", kural katı {S['karar']}/{i} esnek {S['karar_esnek']}/{i}, kesilen {S['kesildi']}/{2 * i}", flush=True)
    res["skor_oran"] = {k: round(v / N, 3) for k, v in S.items() if k not in ("kesildi", "turkce_dusunme")}
    res["kesilme_orani"] = round(S["kesildi"] / (2 * N), 3)
    res["turkce_dusunme_orani"] = round(S["turkce_dusunme"] / (2 * N), 3)
    res["altin_karar_dagilimi"] = {k: sum(c["karar"] == k for c in cases) for k in LABELS}
    res["hiz_token_sn"] = round(gen_tokens / gen_time, 1)
    res["ort_uretilen_token"] = round(gen_tokens / (2 * N), 1)
    res["ort_dusunme_token"] = round(sum(think_lens) / len(think_lens), 1)
    res["vram_tepe_gb"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nSONUÇ " + json.dumps({k: v for k, v in res.items() if k != "ornekler"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
