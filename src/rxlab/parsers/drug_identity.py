"""rules/archive/ kaynak tablolarından data/drug_identity.json (K89).

Kullanım: uv run python -m rxlab.parsers.drug_identity
Çıktı deterministiktir (tarih alanları kaynaklardan gelir); onay yazılınca yeniden üretilir.
"""

import json
import re
from pathlib import Path

from rxlab.contracts.drug_consistency import (
    DrugConsistencyTable,
    KubMismatchManualTable,
)
from rxlab.contracts.drug_correction import DrugCorrectionTable
from rxlab.contracts.drug_identity import (
    ApprovedCorrection,
    DrugIdentityProduct,
    DrugIdentityTable,
    KubMismatchApproval,
)
from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.drug_unsourced import DrugUnsourcedTable
from rxlab.contracts.table_meta import TableMeta

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "rules" / "archive"
OUTPUT = ROOT / "data" / "drug_identity.json"
SOURCES = {
    "drug_ilaclardb_raw.json": DrugIdentityRawTable,
    "drug_ingredient_correction_approved.json": DrugCorrectionTable,
    "drug_kub_mismatch_approved.json": KubMismatchManualTable,
    "drug_consistency_audit.json": DrugConsistencyTable,
    "drug_unsourced_approved.json": DrugUnsourcedTable,
}
# Why: iki haneli ve üstü; "K1" (vitamin K1) karar numarası değildir
_K = re.compile(r"\bK\d{2,}\b(?! emsali)")


def _decisions(rationale: str) -> list[str]:
    return _K.findall(rationale)


def combine(
    raw: DrugIdentityRawTable,
    correction: DrugCorrectionTable,
    kub_different: KubMismatchManualTable,
    audit_result: DrugConsistencyTable,
    unsourced: DrugUnsourcedTable,
) -> DrugIdentityTable:
    """Ürün başına bir satır; tablolar birbiriyle tutmuyorsa ValueError."""
    corrections = {d.barcode: d for d in correction.corrections}
    different = {k.barcode: k for k in kub_different.decisions}
    audits = {d.barcode: d for d in audit_result.products}
    kub = {s.barcode: s.kub for s in audit_result.kub_results}
    for items in (
        audit_result.inconsistent,
        audit_result.uncertain,
        audit_result.out_of_audit,
    ):
        kub.update({u.barcode: u.kub for u in items if u.kub})
    barcodes = [u.barcode for u in raw.products]
    if len(set(barcodes)) != len(barcodes):
        raise ValueError("ilaclardb ham tablosunda yinelenen barkod")
    for name, item_set in (
        ("denetim", audits), ("düzeltme", corrections), ("KÜB farklı", different)
    ):  # fmt: skip
        if (missing := set(item_set) - set(barcodes)) or (
            name == "denetim" and set(barcodes) - set(item_set)
        ):
            raise ValueError(
                f"{name} tablosu ham tabloyla tutmuyor: {sorted(missing)[:5]}"
            )
    raw_by_barcode = {u.barcode: u for u in raw.products}
    for m in unsourced.products:
        u = raw_by_barcode.get(m.barcode)
        if u is None:
            raise ValueError(f"işaretli ürün ham tabloda yok: {m.barcode}")
        if u.ingredients or m.barcode in corrections:
            raise ValueError(f"işaretli ürünün etkeni dolu ya da onaylı: {m.barcode}")
        raw_audit = audits[m.barcode].raw
        if raw_audit.reason != m.reason:
            raise ValueError(f"işaret ile denetim tutmuyor: {m.barcode}")
    products = []
    for u in raw.products:
        d, f, manual_audit = (
            corrections.get(u.barcode),
            different.get(u.barcode),
            audits[u.barcode],
        )
        products.append(
            DrugIdentityProduct(
                barcode=u.barcode, name=u.name, name_normalized=u.name_normalized, strength_mg=u.strength_mg,
                raw_ingredients=u.ingredients, ingredient_source=u.ingredient_source, raw_atc=u.atc,
                approved=d and ApprovedCorrection(
                    name=d.name, ingredients=d.ingredients, atc=d.atc, extra_atc=d.extra_atc,
                    is_group_code=d.is_group_code, rationale=d.rationale,
                    decision_ref=(_decisions(d.rationale) or [None])[0],
                ),
                atc=d.atc if d else u.atc,
                consistency_class=manual_audit.raw.consistency_class, reason=manual_audit.raw.reason,
                raw_audit=manual_audit.raw, corrected_audit=manual_audit.corrected,
                kub=kub.get(u.barcode),
                kub_mismatch=f and KubMismatchApproval(
                    mismatch_class=f.mismatch_class, rationale=f.rationale,
                    kub_active_ingredient_line=f.kub_active_ingredient_line,
                    decision_ref=(_decisions(f.rationale) or [None])[-1],
                ),
            )
        )  # fmt: skip
    return DrugIdentityTable(
        meta=TableMeta(
            table="drug_identity",
            source="rules/archive/: " + ", ".join(SOURCES),
            rule_version_date=raw.meta.rule_version_date,
            valid_until=None,
        ),
        source_versions={
            "drug_ilaclardb_raw.json": raw.meta.rule_version_date,
            "drug_ingredient_correction_approved.json": correction.meta.rule_version_date,
            "drug_kub_mismatch_approved.json": kub_different.meta.rule_version_date,
            "drug_consistency_audit.json": audit_result.meta.rule_version_date,
            "drug_unsourced_approved.json": unsourced.meta.rule_version_date,
        },
        approval_date=correction.approval_date,
        products=products,
    )


def main() -> None:
    raw, flat, different, manual_audit, unsourced = (
        m.model_validate_json((ARCHIVE / name).read_bytes())
        for name, m in SOURCES.items()
    )
    table = combine(raw, flat, different, manual_audit, unsourced)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"{OUTPUT}: {len(table.products)} ürün")


if __name__ == "__main__":
    main()
