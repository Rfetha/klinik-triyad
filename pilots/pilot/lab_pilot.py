"""T2 lab pilotu: Türkçe tahlil metninden değer+birim okuma (A) ve modelin kendi birim çevirme + CKD-EPI hesabı (B).

A'da hesabı araç yapar (deterministik); B, "hesap modelde kalırsa" ne kaybedildiğini ölçer.
Kullanım: python -u lab_pilot.py <model_id> <çıktı.json>
"""
import json, random, re, sys, time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from pilot import split_think, num

MODEL, OUT = sys.argv[1], sys.argv[2]
N, MAX_NEW = 12, 1536


def ckd_epi_2021(scr, yas, kadin):
    k, a = (0.7, -0.241) if kadin else (0.9, -0.302)
    return 142 * min(scr / k, 1) ** a * max(scr / k, 1) ** -1.2 * 0.9938 ** yas * (1.012 if kadin else 1)


def tr(x):
    return f"{x}".replace(".", ",")


def make_case(rng, i):
    yas, kadin = rng.randint(30, 88), rng.random() < 0.5
    kre = round(rng.uniform(0.6, 3.8), 2)
    umol = i % 3 == 1
    kre_v, kre_b = (round(kre * 88.4), "µmol/L") if umol else (kre, "mg/dL")
    k, alt = round(rng.uniform(3.2, 6.4), 1), rng.randint(9, 140)
    egfr = round(ckd_epi_2021(kre, yas, kadin)) if i % 4 == 0 else None
    bas = f"{yas} yaş {'kadın' if kadin else 'erkek'} hasta."
    fmt = i % 3
    if fmt == 0:
        lab = f"Kreatinin: {tr(kre_v)} {kre_b} (ref 0,51-1,17); Potasyum {tr(k)} mmol/L; ALT {alt} U/L."
    elif fmt == 1:
        lab = ("Test        Sonuç   Birim    Referans\n"
               f"KREATİNİN   {tr(kre_v)}     {kre_b}   45-104\n"
               f"POTASYUM    {tr(k)}     mEq/L    3,5-5,1\n"
               f"ALT (SGPT)  {alt}      U/L      0-33")
    else:
        lab, kre_b = f"Biyokimyada kre {tr(kre_v)}, K {tr(k)}, ALT {alt}.", None
    if egfr is not None:
        lab += f" eGFR {egfr} mL/dk/1,73m²."
    return dict(not_=f"{bas}\n{lab}", yas=yas, kadin=kadin, kre_mg=kre, kre_v=kre_v, kre_b=kre_b, k=k, alt=alt,
                egfr=egfr, egfr_hesap=round(ckd_epi_2021(kre, yas, kadin), 1))


P_A = ('Aşağıdaki tahlil metninden değerleri yazıldığı gibi oku, çevirme ve hesaplama yapma. Yalnız şu JSON\'u yaz: '
       '{"kreatinin": <sayı>, "kreatinin_birim": "<metindeki birim ya da null>", "potasyum": <sayı>, "alt": <sayı>, '
       '"egfr": <metinde yazıyorsa sayı, yoksa null>}\n\nMetin:\n')
P_B = ('Aşağıdaki tahlil metninde kreatinini mg/dL\'ye çevir (1 mg/dL = 88,4 µmol/L) ve CKD-EPI 2021 (ırk katsayısız) '
       'denklemiyle eGFR hesapla. Yalnız şu JSON\'u yaz: {"kreatinin_mg_dl": <sayı>, "egfr_hesap": <sayı>}\n\nMetin:\n')


def birim_ok(pred, gold):
    p = (pred or "").lower().replace("μ", "µ").replace("u", "µ") if pred not in (None, "null") else None
    if gold is None:
        return p in (None, "", "nµll")
    return p is not None and ("mg" in p if gold == "mg/dL" else "mol" in p)


def ask(tok, model, prompt):
    ids = tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                                  return_tensors="pt", return_dict=True).to("cuda")
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=MAX_NEW, do_sample=False)
    new = out[0, ids["input_ids"].shape[1]:]
    raw = tok.decode(new, skip_special_tokens=False)
    th, ans, closed = split_think(raw)
    if not closed and len(new) < MAX_NEW:
        ans, closed = raw, True
    ans = re.sub(r"<\|[^>]*\|>", "", ans)
    m = re.search(r"\{.*\}", ans, re.S)
    try:
        j = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        j = None
    return (j if isinstance(j, dict) else None), not closed, len(new), time.time() - t0


def main():
    rng = random.Random(5)
    cases = [make_case(rng, i) for i in range(N)]
    tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
    try:
        model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True, dtype=torch.bfloat16, device_map="cuda")
    except ValueError:  # Why: Qwen3.5 çok kipli (bkz. pilot.py)
        from transformers import AutoModelForImageTextToText
        model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda")
    model.eval()
    S = dict.fromkeys(["kre", "birim", "k", "alt", "egfr", "A_tum", "A_arac_egfr", "B_kre", "B_egfr", "kesildi"], 0)
    res = dict(model=MODEL, ornekler=[])
    for i, c in enumerate(cases, 1):
        print(f"\n[{i:02d}/{N}] {c['not_']}", flush=True)
        a, cut_a, na, ta = ask(tok, model, P_A + c["not_"])
        b, cut_b, nb, tb = ask(tok, model, P_B + c["not_"])
        S["kesildi"] += cut_a + cut_b
        okA = dict(kre=False, birim=False, k=False, alt=False, egfr=False)
        if a:
            okA = dict(kre=num(a.get("kreatinin")) == c["kre_v"], birim=birim_ok(a.get("kreatinin_birim"), c["kre_b"]),
                       k=num(a.get("potasyum")) == c["k"], alt=num(a.get("alt")) == c["alt"],
                       egfr=(a.get("egfr") is None) if c["egfr"] is None else num(a.get("egfr")) == c["egfr"])
        for kk, v in okA.items():
            S[kk] += v
        S["A_tum"] += all(okA.values())
        # Why: araç yolu — okunan değer+birim doğruysa çevirme ve CKD-EPI deterministik, hesap hatası olamaz
        S["A_arac_egfr"] += okA["kre"] and (okA["birim"] or c["kre_b"] is None)
        okB_kre = bool(b) and num(b.get("kreatinin_mg_dl")) is not None and abs(num(b["kreatinin_mg_dl"]) - c["kre_mg"]) <= 0.02
        okB_egfr = bool(b) and num(b.get("egfr_hesap")) is not None and abs(num(b["egfr_hesap"]) - c["egfr_hesap"]) <= 3
        S["B_kre"] += okB_kre; S["B_egfr"] += okB_egfr
        res["ornekler"].append(dict(not_=c["not_"], A=a, B=b, altin={k: c[k] for k in ("kre_v", "kre_b", "k", "alt", "egfr", "kre_mg", "egfr_hesap")}))
        print(f"  A okuma: {json.dumps(a, ensure_ascii=False)} | " + " ".join(f"{k}{'✓' if v else '✗'}" for k, v in okA.items())
              + f"{' KESİLDİ' if cut_a else ''} | {na} tok {ta:.0f} sn", flush=True)
        print(f"  B hesap: {json.dumps(b, ensure_ascii=False)} | altın kre {c['kre_mg']} eGFR {c['egfr_hesap']} | "
              f"kre{'✓' if okB_kre else '✗'} eGFR{'✓' if okB_egfr else '✗'}{' KESİLDİ' if cut_b else ''} | {nb} tok {tb:.0f} sn", flush=True)
    res["skor"] = {k: f"{v}/{2 * N if k == 'kesildi' else N}" for k, v in S.items()}
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nSONUÇ " + json.dumps(res["skor"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
