from collections import Counter
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.parsers.drug_identity import ARCHIVE, OUTPUT, SOURCES, combine
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
KUB = ROOT / "schemas" / "examples" / "kub.metformin.json"
SINIF = ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture(scope="module")
def kaynaklar():
    return [
        m.model_validate_json((ARCHIVE / name).read_bytes()) for name, m in SOURCES.items()
    ]


@pytest.fixture(scope="module")
def birlesik() -> DrugIdentityTable:
    return DrugIdentityTable.model_validate_json(OUTPUT.read_bytes())


def test_birlesik_dosya_kaynaklardan_yeniden_uretilenle_ayni(kaynaklar, birlesik):
    assert combine(*kaynaklar) == birlesik


def test_birlesik_7987_urun_sayilar_denetim_sayimiyla_esit(kaynaklar, birlesik):
    raw, _, _, audit_result = kaynaklar
    assert [u.barkod for u in birlesik.urunler] == [u.barkod for u in raw.urunler]
    assert len(birlesik.urunler) == 7987
    count = Counter(u.sinif for u in birlesik.urunler)
    assert dict(count) == audit_result.sayim
    assert count["tutarli"] == 4873 and count["tutarsiz"] == 391
    assert count["belirsiz"] == 143 and count["denetim_disi"] == 345
    assert count["denetlenmedi"] == 2164


def test_taban_birlesik_dosyadan_eski_ayri_dosya_yoluyla_birebir_ayni_sonuc(
    kaynaklar,
):
    """Eski yol (K60, K64): tutarsız ve denetim dışı liste + onaylı düzeltme dosyası, çalışma anında."""
    raw, correction, _, audit_result = kaynaklar
    eski_tutarsiz = {u.barkod for u in audit_result.tutarsiz}
    eski_denetim_disi = {u.barkod for u in audit_result.denetim_disi}
    eski_duzeltme = {d.barkod: d for d in correction.duzeltmeler}
    rule_base = RuleBase.load(ROOT / "rules", KUB, SINIF, OUTPUT)

    assert rule_base.ilac_kimlik.urunler == raw.urunler
    for u in raw.urunler:
        b = u.barkod
        assert rule_base.correction(b) == eski_duzeltme.get(b)
        assert rule_base.is_unapproved_inconsistent(b) == (
            b in eski_tutarsiz and b not in eski_duzeltme
        )
        assert rule_base.is_out_of_audit(b) == (
            b in eski_denetim_disi and b not in eski_duzeltme
        )
    # Why: karşılaştırma boş kümeler üzerinde geçmesin
    assert sum(rule_base.is_unapproved_inconsistent(u.barkod) for u in raw.urunler) > 0
    assert sum(rule_base.is_out_of_audit(u.barkod) for u in raw.urunler) > 0


def test_birlesik_ham_ve_duzeltilmis_denetim_ayri_alanlar(birlesik):
    onayli = [u for u in birlesik.urunler if u.onayli]
    assert onayli and all(u.duzeltilmis_denetim for u in onayli)
    assert not any(u.duzeltilmis_denetim for u in birlesik.urunler if not u.onayli)
    assert all(u.atc == u.onayli.atc for u in onayli)


def test_birlestir_tabloyla_tutmayan_barkod_reddedilir(kaynaklar):
    raw, correction, different, audit_result = kaynaklar
    missing = raw.model_copy(update={"urunler": raw.urunler[:-1]})
    with pytest.raises(ValueError, match="denetim"):
        combine(missing, correction, different, audit_result)


def test_birlesik_tablo_yinelenen_barkod_reddedilir(birlesik):
    document = birlesik.model_dump(mode="json")
    document["urunler"][1]["barkod"] = document["urunler"][0]["barkod"]
    with pytest.raises(ValueError, match="barkod"):
        DrugIdentityTable.model_validate(document)


def test_birlesik_tablo_bos_urunler_reddedilir(birlesik):
    document = birlesik.model_dump(mode="json") | {"urunler": []}
    with pytest.raises(ValueError, match="urunler"):
        DrugIdentityTable.model_validate(document)


def test_birlesik_urun_onaylida_atc_onayli_atcyle_tutmazsa_reddedilir(birlesik):
    document = birlesik.model_dump(mode="json")
    u = next(u for u in document["urunler"] if u["onayli"])
    u["atc"] = u["onayli"]["atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_birlesik_urun_onaysizda_atc_ham_atcyle_tutmazsa_reddedilir(birlesik):
    document = birlesik.model_dump(mode="json")
    u = next(u for u in document["urunler"] if not u["onayli"])
    u["atc"] = u["ham_atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_birlestir_duzeltme_barkodu_hamda_yoksa_reddedilir(kaynaklar):
    raw, correction, different, audit_result = kaynaklar
    missing = raw.model_copy(update={"urunler": raw.urunler[1:]})
    audit_result = audit_result.model_copy(
        update={
            "urunler": [d for d in audit_result.urunler if d.barkod != raw.urunler[0].barkod]
        }
    )
    flat = correction.duzeltmeler[0].model_copy(update={"barkod": raw.urunler[0].barkod})
    correction = correction.model_copy(update={"duzeltmeler": [flat]})
    with pytest.raises(ValueError, match="düzeltme"):
        combine(missing, correction, different, audit_result)


def test_birlestir_kub_farkli_barkodu_hamda_yoksa_reddedilir(kaynaklar):
    raw, correction, different, audit_result = kaynaklar
    k = different.kararlar[0].model_copy(update={"barkod": 1})
    different = different.model_copy(update={"kararlar": [k]})
    with pytest.raises(ValueError, match="KÜB farklı"):
        combine(raw, correction, different, audit_result)


def test_birlestir_yinelenen_ham_barkod_reddedilir(kaynaklar):
    raw, correction, different, audit_result = kaynaklar
    yinelenen = raw.model_copy(update={"urunler": [*raw.urunler, raw.urunler[0]]})
    with pytest.raises(ValueError, match="yinelenen"):
        combine(yinelenen, correction, different, audit_result)
