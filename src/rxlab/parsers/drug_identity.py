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

KOK = Path(__file__).resolve().parents[3]
ARSIV = KOK / "rules" / "archive"
CIKTI = KOK / "data" / "drug_identity.json"
KAYNAKLAR = {
    "drug_ilaclardb_raw.json": DrugIdentityRawTable,
    "drug_ingredient_correction_approved.json": DrugCorrectionTable,
    "drug_kub_mismatch_approved.json": KubMismatchManualTable,
    "drug_consistency_audit.json": DrugConsistencyTable,
}
# Why: iki haneli ve üstü; "K1" (vitamin K1) karar numarası değildir
_K = re.compile(r"\bK\d{2,}\b(?! emsali)")


def _kararlar(gerekce: str) -> list[str]:
    return _K.findall(gerekce)


def birlestir(
    ham: DrugIdentityRawTable,
    duzeltme: DrugCorrectionTable,
    kub_farkli: KubMismatchManualTable,
    denetim: DrugConsistencyTable,
) -> DrugIdentityTable:
    """Ürün başına bir satır; tablolar birbiriyle tutmuyorsa ValueError."""
    duzeltmeler = {d.barkod: d for d in duzeltme.duzeltmeler}
    farkli = {k.barkod: k for k in kub_farkli.kararlar}
    denetimler = {d.barkod: d for d in denetim.urunler}
    kub = {s.barkod: s.kub for s in denetim.kub_sonuclari}
    for liste in (denetim.tutarsiz, denetim.belirsiz, denetim.denetim_disi):
        kub.update({u.barkod: u.kub for u in liste if u.kub})
    barkodlar = [u.barkod for u in ham.urunler]
    if len(set(barkodlar)) != len(barkodlar):
        raise ValueError("ilaclardb ham tablosunda yinelenen barkod")
    for ad, kume in (
        ("denetim", denetimler), ("düzeltme", duzeltmeler), ("KÜB farklı", farkli)
    ):  # fmt: skip
        if (eksik := set(kume) - set(barkodlar)) or (
            ad == "denetim" and set(barkodlar) - set(kume)
        ):
            raise ValueError(f"{ad} tablosu ham tabloyla tutmuyor: {sorted(eksik)[:5]}")
    urunler = []
    for u in ham.urunler:
        d, f, den = (
            duzeltmeler.get(u.barkod),
            farkli.get(u.barkod),
            denetimler[u.barkod],
        )
        urunler.append(
            DrugIdentityProduct(
                barkod=u.barkod, ad=u.ad, ad_normal=u.ad_normal, guc_mg=u.guc_mg,
                ham_etkenler=u.etkenler, etken_kaynagi=u.etken_kaynagi, ham_atc=u.atc,
                onayli=d and ApprovedCorrection(
                    ad=d.ad, etkenler=d.etkenler, atc=d.atc, ek_atc=d.ek_atc,
                    grup_kodu=d.grup_kodu, gerekce=d.gerekce,
                    karar=(_kararlar(d.gerekce) or [None])[0],
                ),
                atc=d.atc if d else u.atc,
                sinif=den.ham.sinif, neden=den.ham.neden,
                ham_denetim=den.ham, duzeltilmis_denetim=den.duzeltilmis,
                kub=kub.get(u.barkod),
                kub_farkli=f and KubMismatchApproval(
                    sinif=f.sinif, gerekce=f.gerekce,
                    kub_etkin_madde_satiri=f.kub_etkin_madde_satiri,
                    karar=(_kararlar(f.gerekce) or [None])[-1],
                ),
            )
        )  # fmt: skip
    return DrugIdentityTable(
        ust=TableMeta(
            tablo="ilac_kimlik_birlesik",
            kaynak="rules/archive/: " + ", ".join(KAYNAKLAR),
            kural_surum_tarihi=ham.ust.kural_surum_tarihi,
            gecerlilik_son=None,
        ),
        kaynak_surumleri={
            "drug_ilaclardb_raw.json": ham.ust.kural_surum_tarihi,
            "drug_ingredient_correction_approved.json": duzeltme.ust.kural_surum_tarihi,
            "drug_kub_mismatch_approved.json": kub_farkli.ust.kural_surum_tarihi,
            "drug_consistency_audit.json": denetim.ust.kural_surum_tarihi,
        },
        onay_tarihi=duzeltme.onay_tarihi,
        urunler=urunler,
    )


def main() -> None:
    ham, duz, farkli, den = (
        m.model_validate_json((ARSIV / ad).read_bytes()) for ad, m in KAYNAKLAR.items()
    )
    tablo = birlestir(ham, duz, farkli, den)
    CIKTI.parent.mkdir(exist_ok=True)
    CIKTI.write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"{CIKTI}: {len(tablo.urunler)} ürün")


if __name__ == "__main__":
    main()
