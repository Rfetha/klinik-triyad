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
from rxlab.contracts.table_meta import TableMeta

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "rules" / "archive"
OUTPUT = ROOT / "data" / "drug_identity.json"
SOURCES = {
    "drug_ilaclardb_raw.json": DrugIdentityRawTable,
    "drug_ingredient_correction_approved.json": DrugCorrectionTable,
    "drug_kub_mismatch_approved.json": KubMismatchManualTable,
    "drug_consistency_audit.json": DrugConsistencyTable,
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
) -> DrugIdentityTable:
    """Ürün başına bir satır; tablolar birbiriyle tutmuyorsa ValueError."""
    corrections = {d.barkod: d for d in correction.duzeltmeler}
    different = {k.barkod: k for k in kub_different.kararlar}
    audits = {d.barkod: d for d in audit_result.urunler}
    kub = {s.barkod: s.kub for s in audit_result.kub_sonuclari}
    for items in (
        audit_result.tutarsiz,
        audit_result.belirsiz,
        audit_result.denetim_disi,
    ):
        kub.update({u.barkod: u.kub for u in items if u.kub})
    barcodes = [u.barkod for u in raw.urunler]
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
    products = []
    for u in raw.urunler:
        d, f, manual_audit = (
            corrections.get(u.barkod),
            different.get(u.barkod),
            audits[u.barkod],
        )
        products.append(
            DrugIdentityProduct(
                barkod=u.barkod, ad=u.ad, ad_normal=u.ad_normal, guc_mg=u.guc_mg,
                ham_etkenler=u.etkenler, etken_kaynagi=u.etken_kaynagi, ham_atc=u.atc,
                onayli=d and ApprovedCorrection(
                    ad=d.ad, etkenler=d.etkenler, atc=d.atc, ek_atc=d.ek_atc,
                    grup_kodu=d.grup_kodu, gerekce=d.gerekce,
                    karar=(_decisions(d.gerekce) or [None])[0],
                ),
                atc=d.atc if d else u.atc,
                sinif=manual_audit.ham.sinif, neden=manual_audit.ham.neden,
                ham_denetim=manual_audit.ham, duzeltilmis_denetim=manual_audit.duzeltilmis,
                kub=kub.get(u.barkod),
                kub_farkli=f and KubMismatchApproval(
                    sinif=f.sinif, gerekce=f.gerekce,
                    kub_etkin_madde_satiri=f.kub_etkin_madde_satiri,
                    karar=(_decisions(f.gerekce) or [None])[-1],
                ),
            )
        )  # fmt: skip
    return DrugIdentityTable(
        ust=TableMeta(
            tablo="ilac_kimlik_birlesik",
            kaynak="rules/archive/: " + ", ".join(SOURCES),
            kural_surum_tarihi=raw.ust.kural_surum_tarihi,
            gecerlilik_son=None,
        ),
        kaynak_surumleri={
            "drug_ilaclardb_raw.json": raw.ust.kural_surum_tarihi,
            "drug_ingredient_correction_approved.json": correction.ust.kural_surum_tarihi,
            "drug_kub_mismatch_approved.json": kub_different.ust.kural_surum_tarihi,
            "drug_consistency_audit.json": audit_result.ust.kural_surum_tarihi,
        },
        onay_tarihi=correction.onay_tarihi,
        urunler=products,
    )


def main() -> None:
    raw, flat, different, manual_audit = (
        m.model_validate_json((ARCHIVE / name).read_bytes())
        for name, m in SOURCES.items()
    )
    table = combine(raw, flat, different, manual_audit)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"{OUTPUT}: {len(table.urunler)} ürün")


if __name__ == "__main__":
    main()
