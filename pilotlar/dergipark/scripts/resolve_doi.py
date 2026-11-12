"""Resolve DOIs of non-DergiPark candidates via doi.org handle API -> cache json {doi: url}.
Usage: python -I -X utf8 resolve_doi.py <candidates.json> <cache.json>"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

cands = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
cache_p = Path(sys.argv[2])
cache = json.loads(cache_p.read_text(encoding="utf8")) if cache_p.exists() else {}
todo = sorted({d for c in cands if not c["is_dergipark"] for d in c["dois"]} - set(cache))
for doi in todo:
    try:
        with urllib.request.urlopen("https://doi.org/api/handles/" + urllib.parse.quote(doi), timeout=30) as r:
            vals = json.loads(r.read())["values"]
        cache[doi] = next((v["data"]["value"] for v in vals if v["type"] == "URL"), "")
    except urllib.error.HTTPError as e:
        cache[doi] = f"ERROR {e.code}"
    print(doi, "->", cache[doi][:80], flush=True)
    time.sleep(1)
cache_p.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf8")
