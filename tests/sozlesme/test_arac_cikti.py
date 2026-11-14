import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.sozlesme.arac_cikti import AracCiktisi, Aralik, Bulgu, Celiski
from rxlab.sozlesme.etiketler import Eylem

ORNEKLER = Path(__file__).resolve().parents[2] / "sema" / "ornekler"


def _bulgu(**degisen) -> Bulgu:
    alanlar = {
        "kontrol": "BOBREK",
        "ilaclar": ["metformin"],
        "kural": "eGFR < 30: KONTRENDIKASYON",
        "kaynak": "KÜB §4.2",
        "eylem_kumesi": ["KONTRENDIKASYON"],
        "eksik_alanlar": [],
    }
    return Bulgu(**{**alanlar, **degisen})


def test_aralik_alt_usttan_buyukse_reddedilir():
    with pytest.raises(ValidationError):
        Aralik(alt=71, ust=24)


def test_aralik_kesin_deger_tek_noktadir():
    assert Aralik.kesin(25.2) == Aralik(alt=25.2, ust=25.2)


def test_bulgu_belirsiz_eylem_kumesi_eksik_alan_ister():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _bulgu(eylem_kumesi=["KONTRENDIKASYON", "UYGUN"])


def test_bulgu_belirli_eylem_kumesi_eksik_alan_tasimaz():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _bulgu(eksik_alanlar=["kilo"])


def test_bulgu_belirsiz_kume_eksik_alanla_gecer():
    bulgu = _bulgu(eylem_kumesi=["DOZ_SINIRI", "UYGUN"], eksik_alanlar=["kilo"])
    assert bulgu.eylem_kumesi == [Eylem.DOZ_SINIRI, Eylem.UYGUN]


def test_bulgu_eylem_tekrari_reddedilir():
    with pytest.raises(ValidationError, match="tekrar"):
        _bulgu(eylem_kumesi=["UYAR", "UYAR"], eksik_alanlar=["kilo"])


def test_arac_ciktisi_tez_t2_ornegi_gecer():
    belge = json.loads((ORNEKLER / "arac_cikti.ornek.json").read_text(encoding="utf-8"))
    cikti = AracCiktisi.model_validate(belge)
    assert cikti.bulgular[0].eylem_kumesi == [Eylem.KONTRENDIKASYON]
    assert cikti.bobrek.egfr == Aralik.kesin(25.2)


def test_celiski_cift_siddet_ve_kaynak_tasir():
    c = Celiski(
        ilaclar=["kolsisin", "verapamil"],
        siddetler=["KONTRENDIKASYON", "UYAR"],
        kaynaklar=["KÜB kolşisin §4.5", "KÜB verapamil §4.5"],
    )
    assert c.siddetler == [Eylem.KONTRENDIKASYON, Eylem.UYAR]


def test_celiski_tek_siddetle_celiski_degildir():
    with pytest.raises(ValidationError, match="şiddet"):
        Celiski(ilaclar=["a", "b"], siddetler=["UYAR"], kaynaklar=["x"])


def test_arac_ciktisi_celiskiler_zorunludur():
    belge = json.loads((ORNEKLER / "arac_cikti.ornek.json").read_text(encoding="utf-8"))
    del belge["celiskiler"]
    with pytest.raises(ValidationError, match="celiskiler"):
        AracCiktisi.model_validate(belge)
