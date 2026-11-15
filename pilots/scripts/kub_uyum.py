"""KÜB okuyucular arası uyum: P9/P10 altını (1. okuyucu) ile kör 2. okuyucunun okuma.json'u.

Kullanım: python -I -X utf8 kub_uyum.py <pilotlar_kökü>
"""
import json, re, sys
from collections import Counter
from pathlib import Path

ALANLAR = ("kontr", "azalt", "azalt_maks", "normal", "birim")


def p10_turler(kok):
    """sonuc.md tablosundaki Tür sütunu; satır sırası secim.json sırasıyla aynı."""
    secim = json.load(open(kok / "kub_genis/data/secim.json", encoding="utf-8"))
    satirlar = [l for l in open(kok / "kub_genis/sonuc.md", encoding="utf-8") if re.match(r"\| \d+ \|", l)][:40]
    stem = {p.stem.rsplit("_", 1)[1]: p.stem for p in (kok / "kub_genis/txt").glob("*.txt")}
    return {stem[s["doc_id"]]: l.split("|")[6].strip() for s, l in zip(secim, satirlar)}


def esit(alan, a, b):
    if alan == "azalt_maks":
        return sorted(a or []) == sorted(b or [])
    return a == b


def kappa(ciftler):
    n = len(ciftler)
    po = sum(a == b for a, b in ciftler) / n
    ca, cb = Counter(a for a, _ in ciftler), Counter(b for _, b in ciftler)
    pe = sum(ca[k] * cb[k] for k in ca) / n**2
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    kok = Path(sys.argv[1])
    ikinci = json.load(open(kok / "ikinci_okuyucu/okuma.json", encoding="utf-8"))
    altin = {k: v for f in ("kub/data/altin.json", "kub/data/altin_holdout.json", "kub_genis/data/altin_sayisal.json")
             for k, v in json.load(open(kok / f, encoding="utf-8")).items() if not k.startswith("_")}

    turler = {k: t for k, t in p10_turler(kok).items() if k in ikinci}
    ciftler = [(t, ikinci[k]["tur"]) for k, t in turler.items()]
    po, k = kappa(ciftler)
    eylem = [(a == "i-E", b == "i-E") for a, b in ciftler]
    print(f"P10 tür: {sum(a == b for a, b in ciftler)}/{len(ciftler)} uyum (%{po*100:.0f}), Cohen κ {k:.2f}")
    print(f"P10 'eşiğe bağlı eylem var mı' (i-E): {sum(a == b for a, b in eylem)}/{len(eylem)}")
    print("  tür farkları:", [(kk, t, ikinci[kk]["tur"]) for kk, t in turler.items() if t != ikinci[kk]["tur"]])

    ortak = [kk for kk in altin if kk in ikinci and "kontr" in altin[kk]]
    sayac, farklar = Counter(), []
    for kk in ortak:
        for alan in ALANLAR:
            ok = esit(alan, altin[kk].get(alan), ikinci[kk].get(alan))
            sayac[alan] += ok
            if not ok:
                farklar.append((kk, alan, altin[kk].get(alan), ikinci[kk].get(alan)))
    toplam = sum(sayac.values())
    print(f"Sayısal alanlar ({len(ortak)} belge × {len(ALANLAR)}): {toplam}/{len(ortak)*len(ALANLAR)} uyum")
    print("  alan bazında:", {a: f"{sayac[a]}/{len(ortak)}" for a in ALANLAR})
    tam = sum(all(esit(a, altin[kk].get(a), ikinci[kk].get(a)) for a in ALANLAR) for kk in ortak)
    print(f"  bütün alanı uyuşan belge: {tam}/{len(ortak)}")
    print("  farklar:")
    for f in farklar:
        print("   ", f)
    json.dump(dict(tur_ciftleri=ciftler, farklar=farklar), open(kok / "ikinci_okuyucu/uyum.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    # Why: assert'li kendi kendini sınama — kappa ve alan eşitliği kuralları
    assert kappa([("a", "a"), ("b", "b")])[1] == 1.0
    assert esit("azalt_maks", [900, 1800], [1800, 900]) and not esit("kontr", 30, None)
    main()
