from pathlib import Path

import pytest

from rxlab.arac.taban import KuralTabani
from rxlab.sozlesme.ilac_kimlik import IlacKimlikTablosu
from rxlab.sozlesme.okuma import IlacOkumasi, Okuma

KOK = Path(__file__).resolve().parents[2]
_BOS = {
    "yas": None, "cinsiyet": None, "kilo_kg": None, "gebelik": None, "alerjiler": [],
    "kreatinin": None, "kreatinin_birim": None, "egfr_yazili": None, "lab": [],
    "kultur": None, "tani": [], "tani_icd10": [], "ilaclar": [], "hekim_brans": None,
    "recete_tarihi": None,
}  # fmt: skip


@pytest.fixture(scope="session")
def kimlik_tablosu() -> IlacKimlikTablosu:
    return IlacKimlikTablosu.model_validate_json(
        (KOK / "kural" / "archive" / "ilac_ilaclardb_ham.json").read_bytes()
    )


@pytest.fixture(scope="session")
def taban_ornek() -> KuralTabani:
    """Yalnız sema/ornekler (metformin KÜB'ü); 3-A task'ları 3.1'i beklemeden bunu kullanır."""
    return KuralTabani.yukle(
        KOK / "kural",
        KOK / "sema" / "ornekler" / "kub.metformin.json",
        KOK / "sema" / "ornekler" / "sinif_etken.ornek.json",
    )


@pytest.fixture(scope="session")
def taban() -> KuralTabani:
    """3.1'in KÜB fikstürü (tests/fikstur/kub); 3-B'den itibaren kullanılır."""
    fikstur = KOK / "tests" / "fikstur" / "kub"
    return KuralTabani.yukle(
        KOK / "kural",
        fikstur / "kub_fikstur.json",
        fikstur / "sinif_etken_fikstur.json",
    )


@pytest.fixture
def okuma_yap():
    """okuma_yap(ilaclar=[("Glifor", 1000, 2)], yas=68, ...) → Okuma; verilmeyen alan None."""

    def yap(ilaclar=(), **alan) -> Okuma:
        liste = [IlacOkumasi(ad=a, doz_mg=d, kez_gun=k) for a, d, k in ilaclar]
        return Okuma(**{**_BOS, "ilaclar": liste, **alan})

    return yap
