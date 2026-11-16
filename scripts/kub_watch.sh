#!/usr/bin/env bash
# KÜB toplu indirmesini canlı izler (salt-okunur; indirmeye dokunmaz). Çıkış: Ctrl+C
# Kullanım: scripts/kub_watch.sh [manifest.json] [hedef.json] [aralık_sn]
cd "$(dirname "$0")/.." || exit 1
exec python3 -I - "${1:-sources/kub/manifest.json}" "${2:-sources/kub/hedef.json}" "${3:-10}" <<'EOF'
import json, os, sys, time

manifest, hedef, aralik = sys.argv[1], sys.argv[2], float(sys.argv[3])
toplam = sum(len(json.load(open(hedef, encoding="utf-8"))[k]) for k in ("kok", "kombinasyon"))
gecmis = []  # (zaman, indirilen) — hız son ~5 dakikadan hesaplanır
while True:
    try:
        m = json.load(open(manifest, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        m = {"indirilen": [], "basarisiz": []}
    n, b = len(m["indirilen"]), len(m["basarisiz"])
    simdi = time.time()
    gecmis = [(t, k) for t, k in gecmis if simdi - t <= 300] + [(simdi, n)]
    t0, k0 = gecmis[0]
    hiz = (n - k0) / (simdi - t0) if simdi > t0 else 0  # PDF/sn
    kalan = toplam - n - b
    eta = f"{kalan / hiz / 60:.0f} dk" if hiz > 0 else "hesaplanıyor…"
    bayt = sum(x.get("bayt", 0) for x in m["indirilen"])
    yuzde = 100 * (n + b) / toplam
    cubuk = "█" * int(yuzde // 2.5) + "░" * (40 - int(yuzde // 2.5))
    os.system("clear")
    print(f"KÜB indirme · {time.strftime('%H:%M:%S')} · {manifest}\n")
    print(f"  {cubuk} %{yuzde:.1f}")
    print(f"  İndirilen : {n} / {toplam}")
    print(f"  Başarısız : {b}")
    print(f"  Kalan     : {kalan}")
    print(f"  Boyut     : {bayt / 1e9:.2f} GB")
    print(f"  Hız       : {hiz * 60:.1f} PDF/dk  ·  tahmini bitiş: {eta}")
    eski = sum(1 for x in m["indirilen"] if x.get("eski_2015_oncesi"))
    print(f"  2015 öncesi işaretli: {eski}")
    if m["indirilen"]:
        s = m["indirilen"][-1]
        print(f"\n  Son: {s.get('kok') or s.get('kombinasyon')} · {s['dosya']} · {s.get('sure_sn')} sn")
    for x in m["basarisiz"][-5:]:
        print(f"  ✗ {x['doc_id']} · {x['neden']}")
    if kalan == 0:
        print("\n  Bitti.")
        break
    sys.stdout.flush()
    time.sleep(aralik)
EOF
