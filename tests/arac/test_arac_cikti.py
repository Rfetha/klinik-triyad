import json
import time

import pytest

from rxlab.arac.arac_cikti import calistir
from rxlab.sozlesme.dogrula import hatalar
from rxlab.sozlesme.etiketler import KontrolTuru
from rxlab.sozlesme.okuma import LabSonucu
from tests.arac.conftest import KOK

OGELER = {
    "etken_ve_atc": lambda c: all(i.etken and i.atc for i in c.ilaclar),
    "egfr_crcl": lambda c: c.bobrek.egfr is not None and c.bobrek.crcl is not None,
    "gunluk_doz": lambda c: all(i.gunluk_doz_mg is not None for i in c.ilaclar),
    "kub_bantlari_ve_kaynagi": lambda c: any(
        b.kontrol is KontrolTuru.BOBREK and b.kaynak for b in c.bulgular
    ),
    "ozarda_isaretleri": lambda c: len(c.lab_isaretleri) >= 1,
    "etkilesen_ciftler": lambda c: any(
        b.kontrol is KontrolTuru.ETKILESIM for b in c.bulgular
    ),
    "mukerrer_sinif": lambda c: any(
        b.kontrol is KontrolTuru.MUKERRER for b in c.bulgular
    ),
    "gebelik_asiri_duyarlilik": lambda c: any(
        b.kontrol in (KontrolTuru.GEBELIK, KontrolTuru.ALERJI) for b in c.bulgular
    ),
    "risk_skorlari": lambda c: len(c.skorlar) >= 1,
    "ek4d_dugum_sonucu": lambda c: any(
        b.kontrol is KontrolTuru.EK4D for b in c.bulgular
    ),
    "ek4e_yetki_kosulu": lambda c: any(
        b.kontrol is KontrolTuru.EK4E for b in c.bulgular
    ),
    "kural_surum_tarihi": lambda c: len(c.kural_surumleri) >= 5,
}


def _vaka(okuma_yap):
    """72 y E, kre 1,8; HT, AF; Glifor + Arveles + Voltaren + Warfmadin; K 5,9 (§3.5 vakası).

    Plandan sapma: fikstürde yalnız verapamil/kolşisin/klaritromisin etkileşim taşıdığından
    vakaya Isoptin + Kolsin eklendi; aşırı duyarlılık öğesi için alerji varfarine yazıldı.
    """
    return okuma_yap(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2),
         ("Warfmadin", 5, 1),
         ("Isoptin", 120, 2), ("Kolsin", 0.5, 2)],
        yas=72, cinsiyet="E", kreatinin=1.8, kreatinin_birim="mg/dL",
        kilo_kg=80, tani=["HT", "AF"], tani_icd10=["I10", "I48"],
        alerjiler=["varfarin"], hekim_brans="Dahiliye",
        lab=[LabSonucu(test="K", deger=5.9, birim="mmol/L")],
    )  # fmt: skip


@pytest.fixture
def cikti(taban, okuma_yap):
    return calistir(_vaka(okuma_yap), taban)


def test_calistir_cikti_sema_gecer(cikti):
    assert hatalar("arac_cikti", cikti.model_dump(mode="json")) == []


@pytest.mark.parametrize("ad", [a for a in OGELER if a != "ek4e_yetki_kosulu"])
def test_calistir_13_ogeden_12si_dolu_ek4e_ayri_testte(cikti, ad):
    assert OGELER[ad](cikti), ad


def test_calistir_ek4e_ogesi_sentetik_satirla_dolar(taban, okuma_yap):
    from dataclasses import replace
    from datetime import date

    from rxlab.sozlesme.ek4e import Ek4eSatiri, Ek4eTablosu

    # SENTETİK satır (3.6 ile aynı gerekçe): gerçek tabloda glifor için saf branş satırı yok
    satir = Ek4eSatiri(
        sira=0, bolum="sentetik", no="S1", ilac="Metformin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=["endokrinoloji"], rapor_gerekli=None,
        ek_kosul=None, serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    t = replace(
        taban, ek4e=Ek4eTablosu(ust=taban.ek4e.ust, kod_tanimlari={}, satirlar=[satir])
    )
    assert OGELER["ek4e_yetki_kosulu"](calistir(_vaka(okuma_yap), t))


def test_calistir_tekrar_calistirinca_ayni_cikti_verir(taban, okuma_yap):
    o = _vaka(okuma_yap)
    assert calistir(o, taban) == calistir(o, taban)


def test_calistir_kural_surumleri_tabandan_gelir(taban, cikti):
    assert cikti.kural_surumleri == taban.ust_veriler()


def test_calistir_celiskiler_etkilesim_celiskilerinden_gelir(taban, okuma_yap):
    o = okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    assert len(calistir(o, taban).celiskiler) == 1


def test_calistir_vaka_basina_sure_ms_olculur(taban, okuma_yap, capsys):
    # Yalnız ölçer ve raporlar: tezde süre ölçütü yok (eşik assert'ü yok)
    o = _vaka(okuma_yap)
    n = 20
    t0 = time.perf_counter()
    for _ in range(n):
        calistir(o, taban)
    with capsys.disabled():
        print(f"\nvaka_basina_ms={(time.perf_counter() - t0) / n * 1000:.2f}")


P13 = json.loads((KOK / "tests" / "fikstur" / "p13.json").read_text(encoding="utf-8"))


# Why: pilot eGFR'yi 2 basamağa yuvarlanmış kre_mg ile hesaplar (110 µmol/L → 1,24; araç tam
# 1,2443 kullanır) ve bir vakada fark 0,24 olur; tez ±0,2 der. Beklenti gevşetilmedi,
# kullanıcı kararına bırakıldı.
_PILOT_YUVARLAMA = pytest.mark.xfail(
    strict=True, reason="pilot kre_mg yuvarlaması: fark 0,24 > 0,2"
)


@pytest.mark.parametrize(
    "v",
    [
        pytest.param(
            v,
            marks=_PILOT_YUVARLAMA if v["kre_v"] == 110 else (),
            id=f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}",
        )
        for v in P13
    ],
)
def test_calistir_p13_vakasinda_egfr_alt_pilot_degerinden_0_2_icinde(
    taban, okuma_yap, v
):
    o = okuma_yap(
        yas=v["yas"], cinsiyet=v["cinsiyet"],
        kreatinin=v["kre_v"], kreatinin_birim=v["kre_b"],
    )  # fmt: skip
    egfr = calistir(o, taban).bobrek.egfr
    assert egfr.alt == pytest.approx(v["egfr_hesap"], abs=0.2), v
