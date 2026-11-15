"""KÜB hedef listesini (kub_targets.py çıktısı) titck.gov.tr'den indirir; devam edilebilir, nazik, TLS açık.

Dosya adı `<kök-slug>_<doc_id>.pdf` (pilot kub_genis ile aynı): slug insan okuması için, doc_id tekilleştirme için.
Kullanım: python -m rxlab.parsers.kub_download <hedef.json> <pdf_dizini> <manifest.json> [--limit N]
"""

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx

IZINLI_SUNUCULAR = {"titck.gov.tr", "www.titck.gov.tr"}
DENEME_SAYISI = 4


def url_izinli_mi(url):
    u = urlparse(url)
    return (
        u.scheme == "https"
        and u.hostname in IZINLI_SUNUCULAR
        and u.path.startswith("/storage/")
    )


def url_kodla(url):
    """Hex çiftiyle devam etmeyen '%' harfini '%25' yapar; geçerli %XX kodlarına dokunmaz."""
    return re.sub(r"%(?![0-9A-Fa-f]{2})", "%25", url)


def dosya_adi(hedef):
    ad = hedef.get("kok") or hedef["kombinasyon"]
    return (
        re.sub(r"[^a-z0-9]+", "-", ad.lower()).strip("-")[:30]
        + f"_{hedef['doc_id']}.pdf"
    )


def _yaz_atomik(yol, veri: bytes):
    gecici = f"{yol}.tmp"
    with open(gecici, "wb") as f:
        f.write(veri)
    os.replace(gecici, yol)


def _getir(client, url, sleep):
    """(bayt, None) ya da (None, hata_nedeni). Geçici hatada geri çekilerek yeniden dener."""
    neden = ""
    for deneme in range(DENEME_SAYISI):
        if deneme:
            sleep(2**deneme)
        try:
            r = client.get(url_kodla(url))
        except httpx.TransportError as e:  # zaman aşımı, bağlantı kopması
            neden = f"{type(e).__name__}"
            continue
        if r.status_code == 429 or r.status_code >= 500:
            neden = f"HTTP {r.status_code}"
            continue
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}"
        if not r.content.startswith(b"%PDF-"):
            return None, "PDF değil"
        return r.content, None
    return None, f"{neden} ({DENEME_SAYISI} deneme)"


def indir(
    hedef_yolu,
    pdf_dizini,
    manifest_yolu,
    *,
    limit=None,
    aralik=1.0,
    client=None,
    sleep=time.sleep,
):
    """Hedefleri sırayla indirir. Manifestte sha256'sı tutan, dosyası duran kayıtlar atlanır.
    Her dosyadan sonra manifest atomik yazılır. Dönüş: (indirilen, atlanan, basarisiz) sayıları."""
    hedef = json.loads(Path(hedef_yolu).read_text(encoding="utf-8"))
    hedefler = hedef["kok"] + hedef["kombinasyon"]
    manifest = {"indirilen": [], "basarisiz": []}
    if os.path.exists(manifest_yolu):
        manifest = json.loads(Path(manifest_yolu).read_text(encoding="utf-8"))
    tamam = {m["doc_id"]: m for m in manifest["indirilen"]}
    Path(pdf_dizini).mkdir(parents=True, exist_ok=True)
    client = client or httpx.Client(timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    sayim = {"indirilen": 0, "atlanan": 0, "basarisiz": 0}
    son_istek = None
    for h in hedefler[:limit]:
        yol = Path(pdf_dizini) / dosya_adi(h)
        eski = tamam.get(h["doc_id"])
        if (
            eski
            and yol.exists()
            and hashlib.sha256(yol.read_bytes()).hexdigest() == eski["sha256"]
        ):
            sayim["atlanan"] += 1
            continue
        manifest["basarisiz"] = [
            b for b in manifest["basarisiz"] if b["doc_id"] != h["doc_id"]
        ]
        if not url_izinli_mi(h["url"]):
            veri, neden = None, "URL izinli değil"
        else:
            if son_istek is not None:
                sleep(max(0.0, aralik - (time.monotonic() - son_istek)))
            t0 = time.monotonic()
            veri, neden = _getir(client, h["url"], sleep)
            son_istek = time.monotonic()
        if veri is None:
            manifest["basarisiz"].append(
                {"doc_id": h["doc_id"], "url": h["url"], "neden": neden}
            )
            sayim["basarisiz"] += 1
        else:
            _yaz_atomik(yol, veri)
            kayit = {
                k: h.get(k)
                for k in (
                    "kok",
                    "kombinasyon",
                    "doc_id",
                    "urun",
                    "firma",
                    "kub_tarihi",
                    "url",
                )
            }
            tarih = h.get("kub_tarihi")
            kayit.update(
                # Why: kullanıcı kararı 2026-11-13, 2015 öncesi KÜB indirilir ama işaretlenir
                eski_2015_oncesi=tarih < "2015" if tarih else None,
                dosya=yol.name,
                sha256=hashlib.sha256(veri).hexdigest(),
                bayt=len(veri),
                sure_sn=round(son_istek - t0, 2),
            )
            tamam[h["doc_id"]] = kayit
            manifest["indirilen"] = list(tamam.values())
            sayim["indirilen"] += 1
        _yaz_json(manifest_yolu, manifest)
    return sayim


def _yaz_json(yol, veri):
    _yaz_atomik(yol, json.dumps(veri, ensure_ascii=False, indent=1).encode("utf-8"))


if __name__ == "__main__":
    limit = (
        int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    )
    print(indir(sys.argv[1], sys.argv[2], sys.argv[3], limit=limit))
