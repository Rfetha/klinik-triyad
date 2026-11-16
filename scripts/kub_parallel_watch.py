"""Paralel KÜB indirmesini izler: parça manifestlerini okur, ilerleme, hız, kalan süre ve başarısızları yazar.

Kullanım (repo kökünden): python3 -I scripts/kub_parallel_watch.py [refresh_s] [part_dir]
Çıkış: Ctrl+C. Dosyalara yazmaz.
"""

import glob
import json
import sys
import time
from pathlib import Path

PART_DIR = sys.argv[2] if len(sys.argv) > 2 else "sources/kub/parca16"


def count():
    targets = downloaded = 0
    failed = []
    for i in sorted(glob.glob(f"{PART_DIR}/hedef_*.json")):
        h = json.loads(Path(i).read_text(encoding="utf-8"))
        targets += len(h["root"]) + len(h["combination"])
    for f in sorted(glob.glob(f"{PART_DIR}/manifest_*.json")):
        try:
            m = json.loads(Path(f).read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue  # Why: süreç o an atomik yazımın ortasında olabilir; bir sonraki turda okunur
        downloaded += len(m["downloaded"])
        failed += [(f[-15:-5], b["reason"]) for b in m["failed"]]
    return targets, downloaded, failed


def main(interval):
    t0, first = time.monotonic(), None
    while True:
        targets, downloaded, failed = count()
        if first is None:
            first = downloaded
        elapsed = time.monotonic() - t0
        rate = (downloaded - first) / elapsed * 60 if elapsed > 0 else 0.0
        remaining = targets - downloaded - len(failed)
        eta = f"{remaining / rate:.0f} dk" if rate > 0 else "?"
        percent = 100 * (downloaded + len(failed)) / targets if targets else 0
        print(
            f"\r{time.strftime('%H:%M:%S')}  {downloaded}/{targets} indi ({percent:.1f}%)  "
            f"başarısız {len(failed)}  hız {rate:.0f}/dk  kalan ~{eta}      ",
            end="",
            flush=True,
        )
        if remaining <= 0:
            print("\nbitti.")
            for part, reason in failed:
                print(f"  {part}: {reason}")
            return
        time.sleep(interval)


if __name__ == "__main__":
    try:
        main(float(sys.argv[1]) if len(sys.argv) > 1 else 10.0)
    except KeyboardInterrupt:
        print()
