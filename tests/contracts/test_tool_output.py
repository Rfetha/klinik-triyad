import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.tool_output import (
    Conflict,
    Finding,
    Range,
    ToolOutput,
    is_regulatory_finding,
)

ORNEKLER = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _finding(**degisen) -> Finding:
    fields = {
        "kontrol": "BOBREK",
        "ilaclar": ["metformin"],
        "kural": "eGFR < 30: KONTRENDIKASYON",
        "kaynak": "KÜB §4.2",
        "eylem_kumesi": ["KONTRENDIKASYON"],
        "eksik_alanlar": [],
    }
    return Finding(**{**fields, **degisen})


def test_aralik_alt_usttan_buyukse_reddedilir():
    with pytest.raises(ValidationError):
        Range(alt=71, ust=24)


def test_aralik_kesin_deger_tek_noktadir():
    assert Range.exact(25.2) == Range(alt=25.2, ust=25.2)


def test_bulgu_belirsiz_eylem_kumesi_eksik_alan_ister():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _finding(eylem_kumesi=["KONTRENDIKASYON", "UYGUN"])


def test_bulgu_belirli_eylem_kumesi_eksik_alan_tasimaz():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _finding(eksik_alanlar=["kilo"])


def test_bulgu_belirsiz_kume_eksik_alanla_gecer():
    finding = _finding(eylem_kumesi=["DOZ_SINIRI", "UYGUN"], eksik_alanlar=["kilo"])
    assert finding.eylem_kumesi == [FindingAction.DOZ_SINIRI, FindingAction.UYGUN]


def test_bulgu_eylem_tekrari_reddedilir():
    with pytest.raises(ValidationError, match="tekrar"):
        _finding(eylem_kumesi=["UYAR", "UYAR"], eksik_alanlar=["kilo"])


def test_arac_ciktisi_tez_t2_ornegi_gecer():
    document = json.loads((ORNEKLER / "tool_output.example.json").read_text(encoding="utf-8"))
    output = ToolOutput.model_validate(document)
    assert output.bulgular[0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert output.bobrek.egfr == Range.exact(25.2)


def test_celiski_cift_siddet_ve_kaynak_tasir():
    c = Conflict(
        ilaclar=["kolsisin", "verapamil"],
        siddetler=["KONTRENDIKASYON", "UYAR"],
        kaynaklar=["KÜB kolşisin §4.5", "KÜB verapamil §4.5"],
    )
    assert c.siddetler == [FindingAction.KONTRENDIKASYON, FindingAction.UYAR]


def test_celiski_tek_siddetle_celiski_degildir():
    with pytest.raises(ValidationError, match="şiddet"):
        Conflict(ilaclar=["a", "b"], siddetler=["UYAR"], kaynaklar=["x"])


def test_arac_ciktisi_celiskiler_zorunludur():
    document = json.loads((ORNEKLER / "tool_output.example.json").read_text(encoding="utf-8"))
    del document["celiskiler"]
    with pytest.raises(ValidationError, match="celiskiler"):
        ToolOutput.model_validate(document)


def _bulgu_kontrol(check: CheckType, action: FindingAction = FindingAction.KURAL_EKSIK) -> Finding:
    return Finding(
        kontrol=check, ilaclar=["x"], kural="k", kaynak="s",
        eylem_kumesi=[action], eksik_alanlar=[],
    )  # fmt: skip


@pytest.mark.parametrize("check", [CheckType.EK4D, CheckType.EK4E])
def test_mevzuat_bulgusu_mu_ek4d_ek4e_mevzuattir(check):
    assert is_regulatory_finding(_bulgu_kontrol(check))


@pytest.mark.parametrize(
    "check",
    [k for k in CheckType if k not in (CheckType.EK4D, CheckType.EK4E)],
)
def test_mevzuat_bulgusu_mu_diger_kontroller_klinik(check):
    assert not is_regulatory_finding(_bulgu_kontrol(check))


def test_celiski_ilac_cifti_tam_iki_ilac_ister():
    with pytest.raises(ValidationError):
        Conflict(ilaclar=["a"], siddetler=["UYAR", "UYGUN"], kaynaklar=["x"])


def test_celiski_kaynaksiz_reddedilir():
    with pytest.raises(ValidationError):
        Conflict(ilaclar=["a", "b"], siddetler=["UYAR", "UYGUN"], kaynaklar=[])
