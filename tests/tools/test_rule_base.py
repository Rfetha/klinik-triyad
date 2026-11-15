import json
import shutil
from pathlib import Path

import pytest

from rxlab.contracts.drug_correction import DrugCorrection
from rxlab.contracts.tool_output import Range
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase

from .conftest import ILAC_DOSYASI, sentetik_ilac_dosyasi

ROOT = Path(__file__).resolve().parents[2]

ZORUNLU = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_name_mapping.json", "spectrum_table.json",
    "expected_resistance_manual.json",
)  # fmt: skip
ORNEK_KUB = ROOT / "schemas" / "examples" / "kub.metformin.json"
ORNEK_SINIF = ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture
def rule_dir(tmp_path):
    for name in ZORUNLU:
        shutil.copy(ROOT / "rules" / name, tmp_path / name)
    return tmp_path


def _yukle(directory, drug=ILAC_DOSYASI) -> RuleBase:
    return RuleBase.load(directory, ORNEK_KUB, ORNEK_SINIF, drug)


def _barkodlar(n):
    return [
        u["barkod"] for u in json.loads(ILAC_DOSYASI.read_text("utf-8"))["urunler"][:n]
    ]


def _sentetik(directory, **ayar):
    return _yukle(directory, sentetik_ilac_dosyasi(directory / "ilac.json", **ayar))


def test_taban_ornek_kimlik_tablosu_yuklenir(taban_ornek, kimlik_tablosu):
    assert taban_ornek.ilac_kimlik == kimlik_tablosu.model_copy(
        update={"ust": taban_ornek.ilac.ust}
    )
    assert len(taban_ornek.ilac.urunler) == 7987


def test_kub_kurali_ornek_tabanda_metformin_bulunur(taban_ornek):
    assert taban_ornek.kub_rule("metformin") is not None
    assert taban_ornek.kub_ingredients() == frozenset({"metformin"})


def test_kub_kurali_bilinmeyen_etken_none_doner(taban_ornek):
    assert taban_ornek.kub_rule("yok") is None


def test_ust_veriler_ek4d_atc_dahil_alti_tablo(taban_ornek):
    names = [u.tablo for u in taban_ornek.table_metas()]
    assert len(names) == 6
    assert taban_ornek.ek4d_atc.ust in taban_ornek.table_metas()


def test_yukle_onaysiz_birlesik_dosyada_duzeltme_ve_tutarsiz_yok(rule_dir):
    rule_base = _sentetik(rule_dir)
    assert rule_base.correction(_barkodlar(1)[0]) is None
    assert not any(rule_base.is_unapproved_inconsistent(b) for b in _barkodlar(50))


def test_onaysiz_tutarsiz_mi_duzeltmesiz_tutarsiz_barkod_true(rule_dir):
    a, b, c = _barkodlar(3)
    rule_base = _sentetik(rule_dir, tutarsiz=[a, b])
    assert rule_base.is_unapproved_inconsistent(a) and rule_base.is_unapproved_inconsistent(b)
    assert not rule_base.is_unapproved_inconsistent(c) and not rule_base.is_unapproved_inconsistent(111)


def test_onaysiz_tutarsiz_mi_onayli_duzeltmesi_olan_false_ve_duzeltme_doner(
    rule_dir,
):
    a, b = _barkodlar(2)
    rule_base = _sentetik(
        rule_dir,
        tutarsiz=[a, b],
        correction={a: {"atc": "A10BK01", "etkenler": ["Dapagliflozin"]}},
    )
    assert not rule_base.is_unapproved_inconsistent(a)
    assert rule_base.is_unapproved_inconsistent(b)
    assert isinstance(rule_base.correction(a), DrugCorrection)
    assert rule_base.correction(a).atc == "A10BK01"


def test_onaysiz_tutarsiz_mi_gercek_birlesik_dosya_duzeltmeli_false_digeri_true():
    rule_base = _yukle(ROOT / "rules")
    tutarsiz = [u for u in rule_base.ilac.urunler if u.sinif == "tutarsiz"]
    duzeltilen = next(u.barkod for u in tutarsiz if u.onayli)
    digeri = next(u.barkod for u in tutarsiz if not u.onayli)
    assert not rule_base.is_unapproved_inconsistent(duzeltilen)
    assert rule_base.is_unapproved_inconsistent(digeri)


def test_denetim_disi_mi_onaysiz_denetim_disi_barkod_true(rule_dir):
    a, b, c = _barkodlar(3)
    rule_base = _sentetik(rule_dir, tutarsiz=[a], denetim_disi=[b, c])
    assert rule_base.is_out_of_audit(b) and rule_base.is_out_of_audit(c)
    assert not rule_base.is_out_of_audit(a) and not rule_base.is_out_of_audit(555)
    assert not rule_base.is_unapproved_inconsistent(b)


def test_denetim_disi_mi_onayli_duzeltmesi_olan_false(rule_dir):
    a, b = _barkodlar(2)
    rule_base = _sentetik(
        rule_dir,
        denetim_disi=[a, b],
        correction={a: {"atc": "A10BK01", "etkenler": ["Dapagliflozin"]}},
    )
    assert not rule_base.is_out_of_audit(a) and rule_base.is_out_of_audit(b)


def test_yukle_eksik_dosya_dosya_adini_soyler(rule_dir):
    (rule_dir / "ozarda.json").unlink()
    with pytest.raises(FileNotFoundError, match="ozarda.json"):
        _yukle(rule_dir)


def test_yukle_bozuk_json_dosya_adini_soyler(rule_dir):
    (rule_dir / "ek4e.json").write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="ek4e.json"):
        _yukle(rule_dir)


def test_yukle_yinelenen_kub_etkeni_acik_hata_verir(rule_dir, tmp_path_factory):
    document = json.loads(ORNEK_KUB.read_text("utf-8"))
    document["kurallar"].append(document["kurallar"][0])
    kub = tmp_path_factory.mktemp("kub") / "kub_yinelenen.json"
    kub.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ValueError, match="kub_yinelenen.json"):
        RuleBase.load(rule_dir, kub, ORNEK_SINIF, ILAC_DOSYASI)


def test_cozum_kimlik_doz_ust_sonsuzsa_aralik_none():
    c = Resolution("Glifor", ("metformin",), "A10BA02", 0.0, float("inf"), ("doz_mg",), ())
    assert c.kimlik.gunluk_doz_mg is None and c.ad == "metformin"


def test_cozum_kimlik_doz_sonluysa_aralik_doner():
    c = Resolution("Glifor", ("metformin",), "A10BA02", 2000.0, 2000.0, (), ())
    assert c.kimlik.gunluk_doz_mg == Range.exact(2000.0)
    assert c.kimlik.etken == "metformin"


def test_okuma_yap_verilmeyen_alan_none_ilaclar_okuma_olur(okuma_yap):
    reading = okuma_yap(ilaclar=[("Glifor", 1000, 2)], yas=68)
    assert reading.yas == 68 and reading.kilo_kg is None
    assert reading.ilaclar[0].ad == "Glifor"


def test_yukle_birlesik_dosya_yoksa_file_not_found(rule_dir, tmp_path):
    with pytest.raises(FileNotFoundError, match="yok.json"):
        _yukle(rule_dir, tmp_path / "yok.json")


def test_yukle_birlesik_dosya_bozuksa_dosya_adini_soyler(rule_dir, tmp_path):
    bozuk = tmp_path / "bozuk_ilac.json"
    bozuk.write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="bozuk_ilac.json"):
        _yukle(rule_dir, bozuk)
