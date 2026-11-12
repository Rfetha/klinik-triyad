"""Değişmezlik etiketi + SFT ısınma verisi pilotu (yalnız stdlib, CPU).

Eksik/belirsiz alan için olası okumaları sırala, doğrulayıcıyı her okumada çalıştır:
karar kümesi tek elemanlıysa o karar, değilse SOR. Taban çizgisi: "gerekli alan eksikse SOR".
Kurallar örnek amaçlıdır (pilot.py ile aynı tablo). Kullanım: python degismezlik.py <çıktı.jsonl>
"""
import json, random, sys, time, collections

RULES = {
    "metformin": dict(ticari=["Glifor", "Matofin"], kontr=30, azalt=45, tavan=1000, dozlar=[500, 850, 1000]),
    "dabigatran": dict(ticari=["Pradaxa"], kontr=30, azalt=50, tavan=220, dozlar=[75, 110, 150]),
    "gabapentin": dict(ticari=["Neurontin"], kontr=0, azalt=60, tavan=900, dozlar=[300, 400, 600]),
    "ibuprofen": dict(ticari=["Brufen", "Pedifen"], kontr=30, azalt=60, tavan=1200, dozlar=[200, 400, 600]),
}
YAS_ARALIK, EGFR_ARALIK = (18, 90), range(5, 121)


def ckd_epi_2021(scr, yas, kadin):
    k, a = (0.7, -0.241) if kadin else (0.9, -0.302)
    return 142 * min(scr / k, 1) ** a * max(scr / k, 1) ** -1.2 * 0.9938 ** yas * (1.012 if kadin else 1)


def karar(etken, egfr, gunluk_mg):
    r = RULES[etken]
    if egfr < r["kontr"]:
        return "KONTRENDIKASYON"
    return "DOZ_DUZELT" if egfr < r["azalt"] and gunluk_mg > r["tavan"] else "ONAYLA"


def okumalar(c):
    """(egfr, gunluk_mg) okumaları. Why: eGFR yaşla monoton azalır → yaş eksikse uç noktalar yeter."""
    if c["egfr"] is not None:
        egfrs = [c["egfr"]]
    elif c["kre"] is not None:
        yaslar = [c["yas"]] if c["yas"] is not None else list(YAS_ARALIK)
        kadinlar = [c["kadin"]] if c["kadin"] is not None else [True, False]
        egfrs = [ckd_epi_2021(c["kre"], y, k) for y in yaslar for k in kadinlar]
    else:
        egfrs = list(EGFR_ARALIK)
    dozlar = [c["doz"]] if c["doz"] is not None else RULES[c["etken"]]["dozlar"]
    return [(e, d * c["kez"]) for e in egfrs for d in dozlar]


def etiketle(c):
    kararlar = {karar(c["etken"], e, g) for e, g in okumalar(c)}
    return kararlar.pop() if len(kararlar) == 1 else "SOR", len(okumalar(c))


def taban(c):
    eksik_egfr = c["egfr"] is None and (c["kre"] is None or c["yas"] is None or c["kadin"] is None)
    if eksik_egfr or c["doz"] is None:
        return "SOR"
    return etiketle(c)[0]


def vaka(rng):
    etken = rng.choice(list(RULES)); r = RULES[etken]
    c = dict(etken=etken, ad=rng.choice(r["ticari"]), kez=rng.choice([1, 2, 3]), doz=rng.choice(r["dozlar"]),
             yas=rng.randint(*YAS_ARALIK), kadin=rng.random() < 0.5, egfr=None, kre=None)
    if rng.random() < 0.6:
        c["egfr"] = rng.randint(10, 110)
    elif rng.random() < 0.6:
        c["kre"] = round(rng.uniform(0.6, 4.0), 1)
    if rng.random() < 0.2: c["yas"] = None
    if rng.random() < 0.2: c["kadin"] = None
    if rng.random() < 0.15: c["doz"] = None
    return c


def metin(c, rng):
    f = lambda x: f"{x}".replace(".", ",")
    bas = " ".join(p for p in [f"{c['yas']}Y" if c["yas"] is not None else "",
                               {True: "K", False: "E", None: ""}[c["kadin"]]] if p) or "Hasta"
    lab = (f"eGFR {c['egfr']} mL/dk." if c["egfr"] is not None else
           f"Kreatinin {f(c['kre'])} mg/dL." if c["kre"] is not None else "")
    rec = rng.choice(["Rp/ {ad} {doz}{kez}x1", "Reçete: {ad} {doz}günde {kez} kez"]).format(
        ad=c["ad"], doz=f"{c['doz']} mg " if c["doz"] is not None else "", kez=c["kez"])
    return " ".join(p for p in [bas + ",", lab, rec] if p)


def dusunme(c, lbl):
    """Kısa Türkçe gerekçe — SFT hedefinin <think> kısmı."""
    oks = okumalar(c)
    egfrs = sorted({round(e) for e, _ in oks}); gs = sorted({g for _, g in oks})
    e_txt = f"eGFR {egfrs[0]}" if len(egfrs) == 1 else f"eGFR {egfrs[0]}–{egfrs[-1]} arası olabilir"
    g_txt = f"günlük {gs[0]} mg" if len(gs) == 1 else f"günlük {gs[0]}–{gs[-1]} mg olabilir"
    r = RULES[c["etken"]]
    son = "okumalara göre karar değişiyor → SOR." if lbl == "SOR" else f"tüm okumalarda {lbl}."
    return f"{c['etken']}: kontr <{r['kontr']}, azalt <{r['azalt']}, tavan {r['tavan']} mg. {e_txt}; {g_txt}; {son}"


def demo():
    assert 63 < ckd_epi_2021(1.0, 60, True) < 66  # NKF hesaplayıcısı: 64
    base = dict(etken="gabapentin", ad="Neurontin", kez=1, doz=300, yas=70, kadin=True, egfr=None, kre=None)
    assert etiketle(base)[0] == "ONAYLA"   # eGFR yok ama 300 mg her eGFR'de güvenli → sormaya gerek yok
    assert taban(base) == "SOR"
    assert etiketle({**base, "etken": "metformin", "doz": 1000, "kez": 2})[0] == "SOR"


def main():
    demo()
    rng, t0 = random.Random(11), time.time()
    cases = [vaka(rng) for _ in range(5000)]
    rows, n_okuma = [], 0
    for c in cases:
        lbl, n = etiketle(c); n_okuma += n
        rows.append(dict(c, not_=metin(c, rng), etiket=lbl, taban=taban(c)))
    dt = time.time() - t0
    D = collections.Counter
    print(f"vaka {len(rows)} | süre {dt:.2f} sn | ort. okuma/vaka {n_okuma / len(rows):.1f}")
    print("değişmezlik etiketi:", dict(D(r["etiket"] for r in rows)))
    print("taban (eksikse SOR):", dict(D(r["taban"] for r in rows)))
    fark = [r for r in rows if r["etiket"] != r["taban"]]
    print(f"farklı etiket: {len(fark)} ({len(fark) / len(rows):.1%}) |", dict(D((r['taban'], r['etiket']) for r in fark)))
    eksik = [r for r in rows if r["taban"] == "SOR"]
    print(f"tabanın SOR dediği {len(eksik)} vakanın {sum(r['etiket'] != 'SOR' for r in eksik)} tanesi değişmezlikle kararlaştırılabiliyor")
    print("etken × değişmezlik-SOR:", {e: sum(r["etiket"] == "SOR" for r in rows if r["etken"] == e) for e in RULES})
    notlar = [r["not_"] for r in rows]
    print(f"tekil not: {len(set(notlar))}/{len(notlar)} | ort. not uzunluğu {sum(map(len, notlar)) / len(notlar):.0f} karakter")
    with open(sys.argv[1], "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(dict(not_=r["not_"], dusunme=dusunme(r, r["etiket"]), etiket=r["etiket"],
                                     taban=r["taban"]), ensure_ascii=False) + "\n")
    for r in fark[:3]:
        print("  örnek:", r["not_"], "→ taban", r["taban"], "| değişmezlik", r["etiket"], "|", dusunme(r, r["etiket"]))


if __name__ == "__main__":
    main()
