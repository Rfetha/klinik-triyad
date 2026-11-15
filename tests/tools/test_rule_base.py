import json
import shutil
from pathlib import Path

import pytest

from rxlab.contracts.drug_correction import DrugCorrection
from rxlab.contracts.tool_output import Range
from rxlab.tools.resolution import Cozum
from rxlab.tools.rule_base import KuralTabani

from .conftest import ILAC_DOSYASI, sentetik_ilac_dosyasi

KOK = Path(__file__).resolve().parents[2]

ZORUNLU = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_name_mapping.json", "spectrum_table.json",
    "expected_resistance_manual.json",
)  # fmt: skip
ORNEK_KUB = KOK / "schemas" / "examples" / "kub.metformin.json"
ORNEK_SINIF = KOK / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture
def kural_dizini(tmp_path):
    for ad in ZORUNLU:
        shutil.copy(KOK / "rules" / ad, tmp_path / ad)
    return tmp_path


def _yukle(dizin, ilac=ILAC_DOSYASI) -> KuralTabani:
    return KuralTabani.yukle(dizin, ORNEK_KUB, ORNEK_SINIF, ilac)


def _barkodlar(n):
    return [
        u["barkod"] for u in json.loads(ILAC_DOSYASI.read_text("utf-8"))["urunler"][:n]
    ]


def _sentetik(dizin, **ayar):
    return _yukle(dizin, sentetik_ilac_dosyasi(dizin / "ilac.json", **ayar))


def test_taban_ornek_kimlik_tablosu_yuklenir(taban_ornek, kimlik_tablosu):
    assert taban_ornek.ilac_kimlik == kimlik_tablosu.model_copy(
        update={"ust": taban_ornek.ilac.ust}
    )
    assert len(taban_ornek.ilac.urunler) == 7987


def test_kub_kurali_ornek_tabanda_metformin_bulunur(taban_ornek):
    assert taban_ornek.kub_kurali("metformin") is not None
    assert taban_ornek.kub_etkenleri() == frozenset({"metformin"})


def test_kub_kurali_bilinmeyen_etken_none_doner(taban_ornek):
    assert taban_ornek.kub_kurali("yok") is None


def test_ust_veriler_ek4d_atc_dahil_alti_tablo(taban_ornek):
    adlar = [u.tablo for u in taban_ornek.ust_veriler()]
    assert len(adlar) == 6
    assert taban_ornek.ek4d_atc.ust in taban_ornek.ust_veriler()


def test_yukle_onaysiz_birlesik_dosyada_duzeltme_ve_tutarsiz_yok(kural_dizini):
    taban = _sentetik(kural_dizini)
    assert taban.duzeltme(_barkodlar(1)[0]) is None
    assert not any(taban.onaysiz_tutarsiz_mi(b) for b in _barkodlar(50))


def test_onaysiz_tutarsiz_mi_duzeltmesiz_tutarsiz_barkod_true(kural_dizini):
    a, b, c = _barkodlar(3)
    taban = _sentetik(kural_dizini, tutarsiz=[a, b])
    assert taban.onaysiz_tutarsiz_mi(a) and taban.onaysiz_tutarsiz_mi(b)
    assert not taban.onaysiz_tutarsiz_mi(c) and not taban.onaysiz_tutarsiz_mi(111)


def test_onaysiz_tutarsiz_mi_onayli_duzeltmesi_olan_false_ve_duzeltme_doner(
    kural_dizini,
):
    a, b = _barkodlar(2)
    taban = _sentetik(
        kural_dizini,
        tutarsiz=[a, b],
        duzeltme={a: {"atc": "A10BK01", "etkenler": ["Dapagliflozin"]}},
    )
    assert not taban.onaysiz_tutarsiz_mi(a)
    assert taban.onaysiz_tutarsiz_mi(b)
    assert isinstance(taban.duzeltme(a), DrugCorrection)
    assert taban.duzeltme(a).atc == "A10BK01"


def test_onaysiz_tutarsiz_mi_gercek_birlesik_dosya_duzeltmeli_false_digeri_true():
    taban = _yukle(KOK / "rules")
    tutarsiz = [u for u in taban.ilac.urunler if u.sinif == "tutarsiz"]
    duzeltilen = next(u.barkod for u in tutarsiz if u.onayli)
    digeri = next(u.barkod for u in tutarsiz if not u.onayli)
    assert not taban.onaysiz_tutarsiz_mi(duzeltilen)
    assert taban.onaysiz_tutarsiz_mi(digeri)


def test_denetim_disi_mi_onaysiz_denetim_disi_barkod_true(kural_dizini):
    a, b, c = _barkodlar(3)
    taban = _sentetik(kural_dizini, tutarsiz=[a], denetim_disi=[b, c])
    assert taban.denetim_disi_mi(b) and taban.denetim_disi_mi(c)
    assert not taban.denetim_disi_mi(a) and not taban.denetim_disi_mi(555)
    assert not taban.onaysiz_tutarsiz_mi(b)


def test_denetim_disi_mi_onayli_duzeltmesi_olan_false(kural_dizini):
    a, b = _barkodlar(2)
    taban = _sentetik(
        kural_dizini,
        denetim_disi=[a, b],
        duzeltme={a: {"atc": "A10BK01", "etkenler": ["Dapagliflozin"]}},
    )
    assert not taban.denetim_disi_mi(a) and taban.denetim_disi_mi(b)


def test_yukle_eksik_dosya_dosya_adini_soyler(kural_dizini):
    (kural_dizini / "ozarda.json").unlink()
    with pytest.raises(FileNotFoundError, match="ozarda.json"):
        _yukle(kural_dizini)


def test_yukle_bozuk_json_dosya_adini_soyler(kural_dizini):
    (kural_dizini / "ek4e.json").write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="ek4e.json"):
        _yukle(kural_dizini)


def test_yukle_yinelenen_kub_etkeni_acik_hata_verir(kural_dizini, tmp_path_factory):
    belge = json.loads(ORNEK_KUB.read_text("utf-8"))
    belge["kurallar"].append(belge["kurallar"][0])
    kub = tmp_path_factory.mktemp("kub") / "kub_yinelenen.json"
    kub.write_text(json.dumps(belge), encoding="utf-8")
    with pytest.raises(ValueError, match="kub_yinelenen.json"):
        KuralTabani.yukle(kural_dizini, kub, ORNEK_SINIF, ILAC_DOSYASI)


def test_cozum_kimlik_doz_ust_sonsuzsa_aralik_none():
    c = Cozum("Glifor", ("metformin",), "A10BA02", 0.0, float("inf"), ("doz_mg",), ())
    assert c.kimlik.gunluk_doz_mg is None and c.ad == "metformin"


def test_cozum_kimlik_doz_sonluysa_aralik_doner():
    c = Cozum("Glifor", ("metformin",), "A10BA02", 2000.0, 2000.0, (), ())
    assert c.kimlik.gunluk_doz_mg == Range.exact(2000.0)
    assert c.kimlik.etken == "metformin"


def test_okuma_yap_verilmeyen_alan_none_ilaclar_okuma_olur(okuma_yap):
    okuma = okuma_yap(ilaclar=[("Glifor", 1000, 2)], yas=68)
    assert okuma.yas == 68 and okuma.kilo_kg is None
    assert okuma.ilaclar[0].ad == "Glifor"


def test_yukle_birlesik_dosya_yoksa_file_not_found(kural_dizini, tmp_path):
    with pytest.raises(FileNotFoundError, match="yok.json"):
        _yukle(kural_dizini, tmp_path / "yok.json")


def test_yukle_birlesik_dosya_bozuksa_dosya_adini_soyler(kural_dizini, tmp_path):
    bozuk = tmp_path / "bozuk_ilac.json"
    bozuk.write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="bozuk_ilac.json"):
        _yukle(kural_dizini, bozuk)
