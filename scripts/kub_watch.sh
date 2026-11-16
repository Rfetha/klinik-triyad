#!/usr/bin/env bash
# KÜB toplu indirmesini canlı izler (salt-okunur; indirmeye dokunmaz). Çıkış: Ctrl+C
# Kullanım: scripts/kub_watch.sh [manifest.json] [hedef.json] [interval_s]
cd "$(dirname "$0")/.." || exit 1
exec python3 -I - "${1:-sources/kub/manifest.json}" "${2:-sources/kub/hedef.json}" "${3:-10}" <<'EOF'
import json, os, sys, time

manifest, targets_path, interval = sys.argv[1], sys.argv[2], float(sys.argv[3])
total = sum(len(json.load(open(targets_path, encoding="utf-8"))[k]) for k in ("root", "combination"))
history = []  # (time, downloaded) — hız son ~5 dakikadan hesaplanır
while True:
    try:
        m = json.load(open(manifest, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        m = {"downloaded": [], "failed": []}
    n, b = len(m["downloaded"]), len(m["failed"])
    now = time.time()
    history = [(t, k) for t, k in history if now - t <= 300] + [(now, n)]
    t0, k0 = history[0]
    rate = (n - k0) / (now - t0) if now > t0 else 0  # PDF/sn
    remaining = total - n - b
    eta = f"{remaining / rate / 60:.0f} dk" if rate > 0 else "hesaplanıyor…"
    size_bytes = sum(x.get("size_bytes", 0) for x in m["downloaded"])
    percent = 100 * (n + b) / total
    bar = "█" * int(percent // 2.5) + "░" * (40 - int(percent // 2.5))
    os.system("clear")
    print(f"KÜB indirme · {time.strftime('%H:%M:%S')} · {manifest}\n")
    print(f"  {bar} %{percent:.1f}")
    print(f"  İndirilen : {n} / {total}")
    print(f"  Başarısız : {b}")
    print(f"  Kalan     : {remaining}")
    print(f"  Boyut     : {size_bytes / 1e9:.2f} GB")
    print(f"  Hız       : {rate * 60:.1f} PDF/dk  ·  tahmini bitiş: {eta}")
    old = sum(1 for x in m["downloaded"] if x.get("is_pre_2015"))
    print(f"  2015 öncesi işaretli: {old}")
    if m["downloaded"]:
        s = m["downloaded"][-1]
        print(f"\n  Son: {s.get('root') or s.get('combination')} · {s['file']} · {s.get('duration_s')} sn")
    for x in m["failed"][-5:]:
        print(f"  ✗ {x['doc_id']} · {x['reason']}")
    if remaining == 0:
        print("\n  Bitti.")
        break
    sys.stdout.flush()
    time.sleep(interval)
EOF
