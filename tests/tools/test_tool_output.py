import json
import time

import pytest

from rxlab.contracts.enums import CheckType
from rxlab.contracts.reading import LabResult
from rxlab.contracts.validate import errors
from rxlab.tools.tool_output import run_tools
from tests.tools.conftest import ROOT

OGELER = {
    "etken_ve_atc": lambda c: all(i.etken and i.atc for i in c.ilaclar),
    "egfr_crcl": lambda c: c.bobrek.egfr is not None and c.bobrek.crcl is not None,
    "gunluk_doz": lambda c: all(i.gunluk_doz_mg is not None for i in c.ilaclar),
    "kub_bantlari_ve_kaynagi": lambda c: any(
        b.kontrol is CheckType.BOBREK and b.kaynak for b in c.bulgular
    ),
    "ozarda_isaretleri": lambda c: len(c.lab_isaretleri) >= 1,
    "etkilesen_ciftler": lambda c: any(
        b.kontrol is CheckType.ETKILESIM for b in c.bulgular
    ),
    "mukerrer_sinif": lambda c: any(
        b.kontrol is CheckType.MUKERRER for b in c.bulgular
    ),
    "gebelik_asiri_duyarlilik": lambda c: any(
        b.kontrol in (CheckType.GEBELIK, CheckType.ALERJI) for b in c.bulgular
    ),
    "risk_skorlari": lambda c: len(c.skorlar) >= 1,
    "ek4d_dugum_sonucu": lambda c: any(
        b.kontrol is CheckType.EK4D for b in c.bulgular
    ),
    "ek4e_yetki_kosulu": lambda c: any(
        b.kontrol is CheckType.EK4E for b in c.bulgular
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
        lab=[LabResult(test="K", deger=5.9, birim="mmol/L")],
    )  # fmt: skip


@pytest.fixture
def output(rule_base, okuma_yap):
    return run_tools(_vaka(okuma_yap), rule_base)


def test_calistir_cikti_sema_gecer(output):
    assert errors("tool_output", output.model_dump(mode="json")) == []


@pytest.mark.parametrize("name", [a for a in OGELER if a != "ek4e_yetki_kosulu"])
def test_calistir_13_ogeden_12si_dolu_ek4e_ayri_testte(output, name):
    assert OGELER[name](output), name


def test_calistir_ek4e_ogesi_sentetik_satirla_dolar(rule_base, okuma_yap):
    from dataclasses import replace
    from datetime import date

    from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable

    # SENTETİK satır (3.6 ile aynı gerekçe): gerçek tabloda glifor için saf branş satırı yok
    row = Ek4eRow(
        sira=0, bolum="sentetik", no="S1", ilac="Metformin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=["endokrinoloji"], rapor_gerekli=None,
        ek_kosul=None, serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    t = replace(
        rule_base, ek4e=Ek4eTable(ust=rule_base.ek4e.ust, kod_tanimlari={}, satirlar=[row])
    )
    assert OGELER["ek4e_yetki_kosulu"](run_tools(_vaka(okuma_yap), t))


def test_calistir_tekrar_calistirinca_ayni_cikti_verir(rule_base, okuma_yap):
    o = _vaka(okuma_yap)
    assert run_tools(o, rule_base) == run_tools(o, rule_base)


def test_calistir_kural_surumleri_tabandan_gelir(rule_base, output):
    assert output.kural_surumleri == rule_base.table_metas()


def test_calistir_celiskiler_etkilesim_celiskilerinden_gelir(rule_base, okuma_yap):
    o = okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    assert len(run_tools(o, rule_base).celiskiler) == 1


def test_calistir_vaka_basina_sure_ms_olculur(rule_base, okuma_yap, capsys):
    # Yalnız ölçer ve raporlar: tezde süre ölçütü yok (eşik assert'ü yok)
    o = _vaka(okuma_yap)
    n = 20
    t0 = time.perf_counter()
    for _ in range(n):
        run_tools(o, rule_base)
    with capsys.disabled():
        print(f"\nvaka_basina_ms={(time.perf_counter() - t0) / n * 1000:.2f}")


P13 = json.loads((ROOT / "tests" / "fixtures" / "p13.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "v",
    [pytest.param(v, id=f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}") for v in P13],
)
def test_calistir_p13_vakasinda_egfr_alt_pilot_degerinden_0_2_icinde(
    rule_base, okuma_yap, v
):
    # pilot girdisi 2 basamağa yuvarlanmış (K65): kre_mg mg/dL olarak verilir, araç yuvarlamaz
    o = okuma_yap(
        yas=v["yas"], cinsiyet=v["cinsiyet"],
        kreatinin=v["kre_mg"], kreatinin_birim="mg/dL",
    )  # fmt: skip
    egfr = run_tools(o, rule_base).bobrek.egfr
    assert egfr.alt == pytest.approx(v["egfr_hesap"], abs=0.2), v
