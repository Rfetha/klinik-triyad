from collections import Counter
from pathlib import Path

import pytest

from rxlab.arac.taban import KuralTabani
from rxlab.parse.ilac_kimlik_birlesik import ARSIV, CIKTI, KAYNAKLAR, birlestir
from rxlab.sozlesme.ilac_kimlik_birlesik import BirlesikTablo

KOK = Path(__file__).resolve().parents[2]
KUB = KOK / "sema" / "ornekler" / "kub.metformin.json"
SINIF = KOK / "sema" / "ornekler" / "sinif_etken.ornek.json"


@pytest.fixture(scope="module")
def kaynaklar():
    return [
        m.model_validate_json((ARSIV / ad).read_bytes()) for ad, m in KAYNAKLAR.items()
    ]


@pytest.fixture(scope="module")
def birlesik() -> BirlesikTablo:
    return BirlesikTablo.model_validate_json(CIKTI.read_bytes())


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
    taban = KuralTabani.yukle(KOK / "kural", KUB, SINIF, CIKTI)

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
