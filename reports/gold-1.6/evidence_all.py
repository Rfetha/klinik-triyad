"""Altın şablonundaki 25 belgenin alıntılarını kub_evidence_check ile denetler (Kart 1.6.f, kaynak %100)."""

import json
import sys
from pathlib import Path

from rxlab.contracts.kub import KubRule
from rxlab.parsers.kub_evidence_check import _filled_paths, check_evidence

ROOT = Path(__file__).resolve().parents[2]
gold = json.loads(
    (
        ROOT
        / (
            sys.argv[1]
            if len(sys.argv) > 1
            else "data/gold/human_gold_25.template.json"
        )
    ).read_text()
)
sel = json.loads((ROOT / "data/gold/selection.json").read_text())
paths = {
    d["document_id"]: d["text_path"]
    for k in ("p18_documents", "random_documents")
    for d in sel[k]
}
filled = errors = 0
for doc_id, raw in gold["documents"].items():
    rule = KubRule.model_validate(raw)
    errs = check_evidence(rule, (ROOT / paths[doc_id]).read_text())
    filled += len(_filled_paths(rule))
    errors += len(errs)
    for e in errs:
        print(doc_id, e.kind, e.field)
print(
    f"dolu alan {filled}, hata {errors}, kaynak %{100 * (filled - errors) / filled:.1f}"
)
sys.exit(1 if errors else 0)
