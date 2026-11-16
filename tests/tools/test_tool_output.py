import json
import time

import pytest

from rxlab.contracts.enums import CheckType
from rxlab.contracts.reading import LabResult
from rxlab.contracts.validate import errors
from rxlab.tools.tool_output import run_checks
from tests.tools.conftest import ROOT

ITEMS = {
    "etken_ve_atc": lambda c: all(i.active_ingredient and i.atc for i in c.drugs),
    "egfr_crcl": lambda c: c.renal.egfr is not None and c.renal.crcl is not None,
    "gunluk_doz": lambda c: all(i.daily_dose_mg is not None for i in c.drugs),
    "kub_bantlari_ve_kaynagi": lambda c: any(
        b.check is CheckType.RENAL and b.source for b in c.findings
    ),
    "ozarda_isaretleri": lambda c: len(c.lab_flags) >= 1,
    "etkilesen_ciftler": lambda c: any(
        b.check is CheckType.INTERACTION for b in c.findings
    ),
    "mukerrer_sinif": lambda c: any(
        b.check is CheckType.DUPLICATE_THERAPY for b in c.findings
    ),
    "gebelik_asiri_duyarlilik": lambda c: any(
        b.check in (CheckType.PREGNANCY, CheckType.ALLERGY) for b in c.findings
    ),
    "risk_skorlari": lambda c: len(c.scores) >= 1,
    "ek4d_dugum_sonucu": lambda c: any(b.check is CheckType.EK4D for b in c.findings),
    "ek4e_yetki_kosulu": lambda c: any(b.check is CheckType.EK4E for b in c.findings),
    "rule_version_date": lambda c: len(c.rule_versions) >= 5,
}


def _case(make_reading):
    """72 y E, kre 1,8; HT, AF; Glifor + Arveles + Voltaren + Warfmadin; K 5,9 (§3.5 vakası).

    Plandan sapma: fikstürde yalnız verapamil/kolşisin/klaritromisin etkileşim taşıdığından
    vakaya Isoptin + Kolsin eklendi; aşırı duyarlılık öğesi için alerji varfarine yazıldı.
    """
    return make_reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2),
         ("Warfmadin", 5, 1),
         ("Isoptin", 120, 2), ("Kolsin", 0.5, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
        weight_kg=80, diagnosis=["HT", "AF"], diagnosis_icd10=["I10", "I48"],
        allergies=["varfarin"], physician_specialty="Dahiliye",
        lab=[LabResult(test="K", value=5.9, unit="mmol/L")],
    )  # fmt: skip


@pytest.fixture
def output(rule_base, make_reading):
    return run_checks(_case(make_reading), rule_base)


def test_run_checks_output_passes_schema(output):
    assert errors("tool_output", output.model_dump(mode="json")) == []


@pytest.mark.parametrize("name", [a for a in ITEMS if a != "ek4e_yetki_kosulu"])
def test_run_checks_12_of_13_items_filled_ek4e_in_separate_test(output, name):
    assert ITEMS[name](output), name


def test_run_checks_ek4e_item_filled_with_synthetic_row(rule_base, make_reading):
    from dataclasses import replace
    from datetime import date

    from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable

    # SENTETİK satır (3.6 ile aynı gerekçe): gerçek tabloda glifor için saf branş satırı yok
    row = Ek4eRow(
        index=0, section="sentetik", no="S1", drug="Metformin", raw_rule="x", rule="x",
        valid=True, codes=[], specialties=["endokrinoloji"], report_required=None,
        extra_condition=None, free_text=True, defer=False, structured_on=date(2026, 11, 14),
    )  # fmt: skip
    t = replace(
        rule_base,
        ek4e=Ek4eTable(meta=rule_base.ek4e.meta, code_definitions={}, rows=[row]),
    )
    assert ITEMS["ek4e_yetki_kosulu"](run_checks(_case(make_reading), t))


def test_run_checks_rerun_gives_same_output(rule_base, make_reading):
    o = _case(make_reading)
    assert run_checks(o, rule_base) == run_checks(o, rule_base)


def test_run_checks_rule_versions_come_from_rule_base(rule_base, output):
    assert output.rule_versions == rule_base.table_metas()


def test_run_checks_conflicts_come_from_interaction_conflicts(rule_base, make_reading):
    o = make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    assert len(run_checks(o, rule_base).conflicts) == 1


def test_run_checks_per_case_duration_ms_measured(rule_base, make_reading, capsys):
    # Yalnız ölçer ve raporlar: tezde süre ölçütü yok (eşik assert'ü yok)
    o = _case(make_reading)
    n = 20
    t0 = time.perf_counter()
    for _ in range(n):
        run_checks(o, rule_base)
    with capsys.disabled():
        print(f"\nvaka_basina_ms={(time.perf_counter() - t0) / n * 1000:.2f}")


P13 = json.loads((ROOT / "tests" / "fixtures" / "p13.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "v",
    [pytest.param(v, id=f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}") for v in P13],
)
def test_run_checks_p13_case_egfr_lower_within_0_2_of_pilot_value(
    rule_base, make_reading, v
):
    # pilot girdisi 2 basamağa yuvarlanmış (K65): kre_mg mg/dL olarak verilir, araç yuvarlamaz
    o = make_reading(
        age=v["yas"], sex=v["cinsiyet"],
        creatinine=v["kre_mg"], creatinine_unit="mg/dL",
    )  # fmt: skip
    egfr = run_checks(o, rule_base).renal.egfr
    assert egfr.lower == pytest.approx(v["egfr_hesap"], abs=0.2), v
