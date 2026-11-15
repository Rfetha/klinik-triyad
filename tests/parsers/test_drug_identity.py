from collections import Counter
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.parsers.drug_identity import ARSIV, CIKTI, KAYNAKLAR, birlestir
from rxlab.tools.rule_base import KuralTabani

KOK = Path(__file__).resolve().parents[2]
KUB = KOK / "schemas" / "examples" / "kub.metformin.json"
SINIF = KOK / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture(scope="module")
def kaynaklar():
    return [
        m.model_validate_json((ARSIV / ad).read_bytes()) for ad, m in KAYNAKLAR.items()
    ]


@pytest.fixture(scope="module")
def birlesik() -> DrugIdentityTable:
    return DrugIdentityTable.model_validate_json(CIKTI.read_bytes())


def test_birlesik_dosya_kaynaklardan_yeniden_uretilenle_ayni(kaynaklar, birlesik):
    assert birlestir(*kaynaklar) == birlesik


def test_birlesik_7987_urun_sayilar_denetim_sayimiyla_esit(kaynaklar, birlesik):
    ham, _, _, denetim = kaynaklar
    assert [u.barkod for u in birlesik.urunler] == [u.barkod for u in ham.urunler]
    assert len(birlesik.urunler) == 7987
    sayim = Counter(u.sinif for u in birlesik.urunler)
    assert dict(sayim) == denetim.sayim
    assert sayim["tutarli"] == 4873 and sayim["tutarsiz"] == 391
    assert sayim["belirsiz"] == 143 and sayim["denetim_disi"] == 345
    assert sayim["denetlenmedi"] == 2164


def test_taban_birlesik_dosyadan_eski_ayri_dosya_yoluyla_birebir_ayni_sonuc(
    kaynaklar,
):
    """Eski yol (K60, K64): tutarsız ve denetim dışı liste + onaylı düzeltme dosyası, çalışma anında."""
    ham, duzeltme, _, denetim = kaynaklar
    eski_tutarsiz = {u.barkod for u in denetim.tutarsiz}
    eski_denetim_disi = {u.barkod for u in denetim.denetim_disi}
    eski_duzeltme = {d.barkod: d for d in duzeltme.duzeltmeler}
    taban = KuralTabani.yukle(KOK / "rules", KUB, SINIF, CIKTI)

    assert taban.ilac_kimlik.urunler == ham.urunler
    for u in ham.urunler:
        b = u.barkod
        assert taban.duzeltme(b) == eski_duzeltme.get(b)
        assert taban.onaysiz_tutarsiz_mi(b) == (
            b in eski_tutarsiz and b not in eski_duzeltme
        )
        assert taban.denetim_disi_mi(b) == (
            b in eski_denetim_disi and b not in eski_duzeltme
        )
    # Why: karşılaştırma boş kümeler üzerinde geçmesin
    assert sum(taban.onaysiz_tutarsiz_mi(u.barkod) for u in ham.urunler) > 0
    assert sum(taban.denetim_disi_mi(u.barkod) for u in ham.urunler) > 0


def test_birlesik_ham_ve_duzeltilmis_denetim_ayri_alanlar(birlesik):
    onayli = [u for u in birlesik.urunler if u.onayli]
    assert onayli and all(u.duzeltilmis_denetim for u in onayli)
    assert not any(u.duzeltilmis_denetim for u in birlesik.urunler if not u.onayli)
    assert all(u.atc == u.onayli.atc for u in onayli)


def test_birlestir_tabloyla_tutmayan_barkod_reddedilir(kaynaklar):
    ham, duzeltme, farkli, denetim = kaynaklar
    eksik = ham.model_copy(update={"urunler": ham.urunler[:-1]})
    with pytest.raises(ValueError, match="denetim"):
        birlestir(eksik, duzeltme, farkli, denetim)


def test_birlesik_tablo_yinelenen_barkod_reddedilir(birlesik):
    belge = birlesik.model_dump(mode="json")
    belge["urunler"][1]["barkod"] = belge["urunler"][0]["barkod"]
    with pytest.raises(ValueError, match="barkod"):
        DrugIdentityTable.model_validate(belge)


def test_birlesik_tablo_bos_urunler_reddedilir(birlesik):
    belge = birlesik.model_dump(mode="json") | {"urunler": []}
    with pytest.raises(ValueError, match="urunler"):
        DrugIdentityTable.model_validate(belge)


def test_birlesik_urun_onaylida_atc_onayli_atcyle_tutmazsa_reddedilir(birlesik):
    belge = birlesik.model_dump(mode="json")
    u = next(u for u in belge["urunler"] if u["onayli"])
    u["atc"] = u["onayli"]["atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(belge)


def test_birlesik_urun_onaysizda_atc_ham_atcyle_tutmazsa_reddedilir(birlesik):
    belge = birlesik.model_dump(mode="json")
    u = next(u for u in belge["urunler"] if not u["onayli"])
    u["atc"] = u["ham_atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(belge)


def test_birlestir_duzeltme_barkodu_hamda_yoksa_reddedilir(kaynaklar):
    ham, duzeltme, farkli, denetim = kaynaklar
    eksik = ham.model_copy(update={"urunler": ham.urunler[1:]})
    denetim = denetim.model_copy(
        update={
            "urunler": [d for d in denetim.urunler if d.barkod != ham.urunler[0].barkod]
        }
    )
    duz = duzeltme.duzeltmeler[0].model_copy(update={"barkod": ham.urunler[0].barkod})
    duzeltme = duzeltme.model_copy(update={"duzeltmeler": [duz]})
    with pytest.raises(ValueError, match="düzeltme"):
        birlestir(eksik, duzeltme, farkli, denetim)


def test_birlestir_kub_farkli_barkodu_hamda_yoksa_reddedilir(kaynaklar):
    ham, duzeltme, farkli, denetim = kaynaklar
    k = farkli.kararlar[0].model_copy(update={"barkod": 1})
    farkli = farkli.model_copy(update={"kararlar": [k]})
    with pytest.raises(ValueError, match="KÜB farklı"):
        birlestir(ham, duzeltme, farkli, denetim)


def test_birlestir_yinelenen_ham_barkod_reddedilir(kaynaklar):
    ham, duzeltme, farkli, denetim = kaynaklar
    yinelenen = ham.model_copy(update={"urunler": [*ham.urunler, ham.urunler[0]]})
    with pytest.raises(ValueError, match="yinelenen"):
        birlestir(yinelenen, duzeltme, farkli, denetim)
