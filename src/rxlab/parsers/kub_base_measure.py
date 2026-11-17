"""Kart 1.7.e/9.10 ölçümleri: onaylı tabanda sınıf oranı, RULE_MISSING kapsamı, sözel bant oranı.

Kullanım: uv run python -m rxlab.parsers.kub_base_measure
"""

import json
from collections import Counter
from pathlib import Path

from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.contracts.kub import KubTable
from rxlab.text import normalize_class_key, normalize_name

ROOT = Path(__file__).resolve().parents[3]
KUB = ROOT / "rules/kub"


def _root(words: list[str], known: frozenset[str]) -> str:
    for i in range(len(words), 0, -1):
        if (c := " ".join(words[:i])) in known:
            return c
    return " ".join(words)


def partner_classes(
    table: KubTable, classes: DrugClassIngredientTable, drug: DrugIdentityTable
):
    """Etkileşim partnerlerini sınıf / etken / eşleşmeyen diye ayırır (sınıf önce, K35, K138)."""
    keys = {k for k, c in classes.drug_classes.items() for k in (k, *c.aliases)}
    known = {normalize_name(r.active_ingredient) for r in table.rules}
    for u in drug.products:
        ings = u.approved.ingredients if u.approved else u.raw_ingredients
        known.update(normalize_name(i) for i in ings)
    counts, unmatched = Counter(), Counter()
    for rule in table.rules:
        for i in rule.interactions:
            if normalize_class_key(i.partner) in keys:
                counts["class"] += 1
            elif (n := normalize_name(i.partner)) in known or any(
                k.startswith(n + " ") for k in known
            ):
                counts["ingredient"] += 1
            else:
                counts["none"] += 1
                unmatched[i.partner] += 1
    return counts, unmatched


def rule_coverage(table: KubTable, drug: DrugIdentityTable):
    """Ürün ve etken bazında KÜB kuralı olanlar; etken kökü KÜB etkeninin sözcük öneki."""
    known = frozenset(normalize_name(r.active_ingredient) for r in table.rules)
    roots_by_product = []
    for u in drug.products:
        ings = u.approved.ingredients if u.approved else u.raw_ingredients
        roots_by_product.append(
            [_root(normalize_name(i).split(), known) for i in ings if normalize_name(i)]
        )
    with_roots = [r for r in roots_by_product if r]
    all_roots = {x for r in with_roots for x in r}
    return {
        "products": len(roots_by_product),
        "products_with_ingredient": len(with_roots),
        "products_all_rule": sum(all(x in known for x in r) for r in with_roots),
        "products_any_rule": sum(any(x in known for x in r) for r in with_roots),
        "ingredients": len(all_roots),
        "ingredients_with_rule": len(all_roots & known),
    }


def verbal_band_docs() -> dict:
    """Onaylı tabanın kaynak notlarında böbrek bandı sözel dereceden (KDIGO/K143 eşlemesi) gelenler."""
    gold = json.loads((ROOT / "data/gold/human_gold_25.notes.json").read_text("utf-8"))
    sources = json.loads((KUB / "onayli/_sources.json").read_text("utf-8"))
    verbal = {}
    for etken, s in sources.items():
        if s["source"] == "gold":
            notes = gold.get(s["document_id"], [])
        else:
            notes = json.loads(
                (KUB / f"{s['source']}/{s['document_id']}.notes.json").read_text(
                    "utf-8"
                )
            )
        if any(
            n["field"].startswith(("bands", "measure"))
            and "sözel" in n["note"].lower()
            and ("KDIGO" in n["note"] or "K143" in n["note"])
            for n in notes
        ):
            verbal[etken] = s["source"]
    return {"total": len(sources), "verbal": verbal}


def main() -> int:
    table = KubTable.model_validate_json((KUB / "kub.json").read_bytes())
    classes = DrugClassIngredientTable.model_validate_json(
        (ROOT / "rules/drug_class_ingredient.json").read_bytes()
    )
    drug = DrugIdentityTable.model_validate_json(
        (ROOT / "data/drug_identity.json").read_bytes()
    )
    counts, unmatched = partner_classes(table, classes, drug)
    print("partner:", dict(counts), "toplam", sum(counts.values()))
    print("eşleşmeyen benzersiz:", len(unmatched))
    for name, n in unmatched.most_common():
        print(f"  {n}\t{name}")
    print("kapsam:", rule_coverage(table, drug))
    print("sözel:", verbal_band_docs())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
