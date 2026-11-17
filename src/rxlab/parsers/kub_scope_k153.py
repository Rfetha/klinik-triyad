"""Kart 1.7.g (K152, K153): ~50 etkenlik elle kodlama kapsamı; yalnız seçim, kural değeri yok.

Kullanım: `python -m rxlab.parsers.kub_scope_k153` rules/kub/scope_k153.json'u yazar.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KUB = ROOT / "rules" / "kub"
GOLD = ROOT / "data" / "gold" / "human_gold_25.json"
OUT = KUB / "scope_k153.json"
TARGET = 50
DATE = "2026-11-17"
_TXT_DIRS = ("sources/kub/txt", "pilots/kub_genis/txt", "pilots/kub/txt")

# Why: tests/tools/test_thesis_rows_end_to_end.py tez T1-T3 satırlarını gerçek KÜB fikstür
# etkenleriyle koşar (tests/fixtures/kub/kub_fixture.json); verifier HHR testleri (test_verifier.py)
# elle kurulmuş bulgularla çalışır, etken gerektirmez.
THESIS_ROOTS = (
    "METFORMIN", "DAPAGLIFLOZIN", "GABAPENTIN", "SPIRONOLAKTON", "DIKLOFENAK",
    "VERAPAMIL", "KOLSISIN", "KLARITROMISIN", "DEKSKETOPROFEN", "VARFARIN",
    "AMOKSISILIN", "METOPROLOL", "IBUPROFEN",
)  # fmt: skip


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _text_path(doc_id):
    for d in _TXT_DIRS:
        for p in sorted((ROOT / d).glob(f"*_{doc_id}.txt")):
            return p.relative_to(ROOT).as_posix()
    return None


def _item(root, reason, doc_ids, counts, textless):
    paths = [_text_path(d) for d in doc_ids]
    kept = [(d, p) for d, p in zip(doc_ids, paths, strict=True) if p]
    item = {"etken": root, "neden": reason, "product_count": counts.get(root)}
    if not kept:
        return item | {"document_id": doc_ids[0], "textless": True}
    # Why: K120: metinli belge yoksa DEVRET; textless.json ile çelişen kayıt tutarsızlıktır
    assert root not in textless, root
    ids, ps = zip(*kept, strict=True)
    if len(ids) == 1:
        return item | {"document_id": ids[0], "text_path": ps[0]}
    return item | {"document_ids": list(ids), "text_paths": list(ps)}


def build():
    primary_rows = _load(KUB / "primary.json")["roots"]
    primary = {r["root"]: r["doc_id"] for r in primary_rows}
    root_of_doc = {
        d: r["root"] for r in primary_rows for d in (r["doc_id"], r["target_doc_id"])
    }
    scope_roots = sorted(_load(KUB / "scope.json")["roots"], key=lambda r: r["rank"])
    counts = {r["root"]: r["product_count"] for r in scope_roots}
    frequent = [
        r["root"]
        for r in scope_roots
        if r["in_frequent_list"] and not r["invalid_root"]
    ]
    textless = {r["root"] for r in _load(KUB / "textless.json")["roots"]}
    gold = {}  # etken kökü -> altın belge kimlikleri
    for key in _load(GOLD)["documents"]:
        slug, doc_id = key.rsplit("_", 1)
        # Why: aynı etkenin 2 altın belgesi primary'de yok; dosya adı slug'ı ile kökü bulunur
        root = root_of_doc.get(doc_id) or next(
            r for r in primary if _slug_of(r) == slug
        )
        gold.setdefault(root, []).append(doc_id)
    items = [_item(r, "gold", d, counts, textless) for r, d in gold.items()]
    seen = {i["etken"] for i in items}
    for r in THESIS_ROOTS:
        if r not in seen:
            items.append(_item(r, "thesis_row", [primary[r]], counts, textless))
            seen.add(r)
    for r in frequent:
        if len(items) >= TARGET:
            break
        if r not in seen and r in primary:
            items.append(_item(r, "frequency", [primary[r]], counts, textless))
            seen.add(r)
    meta = {
        "karar": "K153",
        "tarih": DATE,
        "kurallar": [
            "1 onaylı altın 25 belgenin etkenleri",
            "2 tez satırları ve HHR testlerinin gerektirdiği etkenler",
            "3 kalan yer scope.json in_frequent_list kökleri rank (product_count azalan) sırasıyla 50'ye",
        ],
    }
    return {"meta": meta, "items": items}


def _slug_of(root):
    return root.lower().replace(" ", "-")


if __name__ == "__main__":
    OUT.write_text(
        json.dumps(build(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
