"""Paralel KÜB indirmesini izler: parça manifestlerini okur, ilerleme, hız, kalan süre ve başarısızları yazar.

Kullanım (repo kökünden): python3 -I scripts/kub_parallel_watch.py [yenileme_sn] [parca_dizini]
Çıkış: Ctrl+C. Dosyalara yazmaz.
"""

import glob
import json
import sys
import time
from pathlib import Path

PARCA = sys.argv[2] if len(sys.argv) > 2 else "sources/kub/parca16"


def say():
    hedef = indi = 0
    basarisiz = []
    for i in sorted(glob.glob(f"{PARCA}/hedef_*.json")):
        h = json.loads(Path(i).read_text(encoding="utf-8"))
        hedef += len(h["kok"]) + len(h["kombinasyon"])
    for f in sorted(glob.glob(f"{PARCA}/manifest_*.json")):
        try:
            m = json.loads(Path(f).read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue  # Why: süreç o an atomik yazımın ortasında olabilir; bir sonraki turda okunur
        indi += len(m["indirilen"])
        basarisiz += [(f[-15:-5], b["neden"]) for b in m["basarisiz"]]
    return hedef, indi, basarisiz


def main(aralik):
    t0, ilk = time.monotonic(), None
    while True:
        hedef, indi, bas = say()
        if ilk is None:
            ilk = indi
        gecen = time.monotonic() - t0
        hiz = (indi - ilk) / gecen * 60 if gecen > 0 else 0.0
        kalan = hedef - indi - len(bas)
        eta = f"{kalan / hiz:.0f} dk" if hiz > 0 else "?"
        yuzde = 100 * (indi + len(bas)) / hedef if hedef else 0
        print(
            f"\r{time.strftime('%H:%M:%S')}  {indi}/{hedef} indi ({yuzde:.1f}%)  "
            f"başarısız {len(bas)}  hız {hiz:.0f}/dk  kalan ~{eta}      ",
            end="",
            flush=True,
        )
        if kalan <= 0:
            print("\nbitti.")
            for parca, neden in bas:
                print(f"  {parca}: {neden}")
            return
        time.sleep(aralik)


if __name__ == "__main__":
    try:
        main(float(sys.argv[1]) if len(sys.argv) > 1 else 10.0)
    except KeyboardInterrupt:
        print()
