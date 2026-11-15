from dataclasses import replace
from datetime import date, timedelta

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.scope import scope_findings


def test_scope_pediatric_patient_out_of_scope_k49(make_reading, example_rule_base):
    b = scope_findings(make_reading(yas=12), example_rule_base)
    assert [(x.kontrol, x.eylem_kumesi) for x in b] == [
        (CheckType.KAPSAM, [FindingAction.KAPSAM_DISI])
    ]


def test_scope_no_age_and_adult_produces_no_finding(make_reading, example_rule_base):
    assert scope_findings(make_reading(), example_rule_base) == []
    assert scope_findings(make_reading(yas=18), example_rule_base) == []


def _old_ek4d(rule_base):
    # example_rule_base'te hiçbir tablonun gecerlilik_son'u yok; K52 RS3 örneği (2025-12 tablosu).
    upper = rule_base.ek4d.ust.model_copy(update={"gecerlilik_son": date(2026, 4, 16)})
    return replace(rule_base, ek4d=rule_base.ek4d.model_copy(update={"ust": upper}))


def test_scope_t1_row_5_prescription_2026_06_table_2025_12_out_of_scope_k52(
    make_reading, example_rule_base
):
    b = scope_findings(
        make_reading(recete_tarihi=date(2026, 6, 15)), _old_ek4d(example_rule_base)
    )
    assert [x.eylem_kumesi for x in b] == [[FindingAction.KAPSAM_DISI]]
    assert "ek4d" in b[0].kural


def test_scope_prescription_at_and_before_valid_until_produces_no_finding(
    make_reading, example_rule_base
):
    old = _old_ek4d(example_rule_base)
    assert scope_findings(make_reading(recete_tarihi=date(2026, 3, 1)), old) == []
    assert scope_findings(make_reading(recete_tarihi=date(2026, 4, 16)), old) == []


def test_scope_no_prescription_date_and_expired_table_uncertain_set(
    make_reading, example_rule_base
):
    b = scope_findings(make_reading(), _old_ek4d(example_rule_base))
    assert b[0].eylem_kumesi == [FindingAction.UYGUN, FindingAction.KAPSAM_DISI]
    assert b[0].eksik_alanlar == ["recete_tarihi"]


def test_scope_no_expired_table_without_prescription_date_produces_no_finding(
    make_reading, example_rule_base
):
    assert (
        scope_findings(make_reading(recete_tarihi=date(2030, 1, 1)), example_rule_base)
        == []
    )
    assert scope_findings(make_reading(), example_rule_base) == []


def test_scope_prescription_before_rule_version_date_produces_no_finding(
    make_reading, example_rule_base
):
    previous = min(
        u.kural_surum_tarihi for u in example_rule_base.table_metas()
    ) - timedelta(days=1)
    assert scope_findings(make_reading(recete_tarihi=previous), example_rule_base) == []
    assert (
        scope_findings(
            make_reading(recete_tarihi=previous), _old_ek4d(example_rule_base)
        )
        == []
    )


def test_scope_age_17_out_of_scope(make_reading, example_rule_base):
    b = scope_findings(make_reading(yas=17), example_rule_base)
    assert [x.eylem_kumesi for x in b] == [[FindingAction.KAPSAM_DISI]]


def test_scope_pediatric_and_expired_table_produce_two_findings(
    make_reading, example_rule_base
):
    b = scope_findings(
        make_reading(yas=12, recete_tarihi=date(2026, 6, 15)),
        _old_ek4d(example_rule_base),
    )
    assert b[0].kaynak == "K49"
    assert {x.kaynak for x in b} == {"K49", "K52"}
