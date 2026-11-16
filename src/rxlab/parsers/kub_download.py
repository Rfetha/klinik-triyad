"""KÜB hedef listesini (kub_targets.py çıktısı) titck.gov.tr'den indirir; devam edilebilir, nazik, TLS açık.

Dosya adı `<kök-slug>_<doc_id>.pdf` (pilot kub_genis ile aynı): slug insan okuması için, doc_id tekilleştirme için.
Kullanım: python -m rxlab.parsers.kub_download <targets.json> <pdf_dizini> <manifest.json> [--limit N]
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

ALLOWED_HOSTS = {"titck.gov.tr", "www.titck.gov.tr"}
RETRY_COUNT = 4


def is_url_allowed(url):
    u = urlparse(url)
    return (
        u.scheme == "https"
        and u.hostname in ALLOWED_HOSTS
        and u.path.startswith("/storage/")
    )


def encode_url(url):
    """Hex çiftiyle devam etmeyen '%' harfini '%25' yapar; geçerli %XX kodlarına dokunmaz."""
    return re.sub(r"%(?![0-9A-Fa-f]{2})", "%25", url)


def file_name(target):
    name = target.get("root") or target["combination"]
    return (
        re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:30]
        + f"_{target['doc_id']}.pdf"
    )


def _write_atomic(path, data: bytes):
    temp_path = f"{path}.tmp"
    with open(temp_path, "wb") as f:
        f.write(data)
    os.replace(temp_path, path)


def _get(client, url, sleep):
    """(bytes, None) ya da (None, error_reason). Geçici hatada geri çekilerek yeniden dener."""
    reason = ""
    for attempt in range(RETRY_COUNT):
        if attempt:
            sleep(2**attempt)
        try:
            r = client.get(encode_url(url))
        except httpx.TransportError as e:  # zaman aşımı, bağlantı kopması
            reason = f"{type(e).__name__}"
            continue
        if r.status_code == 429 or r.status_code >= 500:
            reason = f"HTTP {r.status_code}"
            continue
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}"
        if not r.content.startswith(b"%PDF-"):
            return None, "not a PDF"
        return r.content, None
    return None, f"{reason} ({RETRY_COUNT} attempts)"


def download(
    target_path,
    pdf_dir,
    manifest_path,
    *,
    limit=None,
    interval=1.0,
    client=None,
    sleep=time.sleep,
):
    """Hedefleri sırayla indirir. Manifestte sha256'sı tutan, dosyası duran kayıtlar atlanır.
    Her dosyadan sonra manifest atomik yazılır. Dönüş: {downloaded, skipped, failed} sayıları."""
    target = json.loads(Path(target_path).read_text(encoding="utf-8"))
    targets = target["root"] + target["combination"]
    manifest = {"downloaded": [], "failed": []}
    if os.path.exists(manifest_path):
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    complete = {m["doc_id"]: m for m in manifest["downloaded"]}
    Path(pdf_dir).mkdir(parents=True, exist_ok=True)
    client = client or httpx.Client(timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    count = {"downloaded": 0, "skipped": 0, "failed": 0}
    last_request = None
    for h in targets[:limit]:
        path = Path(pdf_dir) / file_name(h)
        old = complete.get(h["doc_id"])
        if (
            old
            and path.exists()
            and hashlib.sha256(path.read_bytes()).hexdigest() == old["sha256"]
        ):
            count["skipped"] += 1
            continue
        manifest["failed"] = [
            b for b in manifest["failed"] if b["doc_id"] != h["doc_id"]
        ]
        if not is_url_allowed(h["url"]):
            data, reason = None, "URL not allowed"
        else:
            if last_request is not None:
                sleep(max(0.0, interval - (time.monotonic() - last_request)))
            t0 = time.monotonic()
            data, reason = _get(client, h["url"], sleep)
            last_request = time.monotonic()
        if data is None:
            manifest["failed"].append(
                {"doc_id": h["doc_id"], "url": h["url"], "reason": reason}
            )
            count["failed"] += 1
        else:
            _write_atomic(path, data)
            record = {
                k: h.get(k)
                for k in (
                    "root",
                    "combination",
                    "doc_id",
                    "product",
                    "firm",
                    "kub_date",
                    "url",
                )
            }
            date = h.get("kub_date")
            record.update(
                # Why: kullanıcı kararı 2026-11-13, 2015 öncesi KÜB indirilir ama işaretlenir
                is_pre_2015=date < "2015" if date else None,
                file=path.name,
                sha256=hashlib.sha256(data).hexdigest(),
                size_bytes=len(data),
                duration_s=round(last_request - t0, 2),
            )
            complete[h["doc_id"]] = record
            manifest["downloaded"] = list(complete.values())
            count["downloaded"] += 1
        _write_json(manifest_path, manifest)
    return count


def _write_json(path, data):
    _write_atomic(path, json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))


if __name__ == "__main__":
    limit = (
        int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    )
    print(download(sys.argv[1], sys.argv[2], sys.argv[3], limit=limit))
