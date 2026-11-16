"""Antibiyogram motoru (Kart 1.2.i, K40): kültür S/I/R ya da MIC → EUCAST yorumu ve bulgu.

Etken adı farkı yok: tez satırları gerçek kimlik tablosuyla çözülür (siprofloksasin J01MA02,
nitrofurantoin J01XE01). EUCAST v16.1 Enterobacterales: nitrofurantoin E. coli S ≤ 64, R > 64
(xlsx satır 151, kaynaktan doğrulandı).
"""

from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.reading import AntibiogramResult, CultureResult
from rxlab.tools.antibiogram_engine import antibiogram_findings
from rxlab.tools.tool_output import run_checks
from rxlab.verifier import decide

CIPRO = ("Siprofloksasin", 500, 2)
NITRO = ("Nitrofurantoin", 100, 2)


def _culture(*results, ingredient="E. coli"):
    """sonuclar: (antibiyotik, S/I/R ya da None, mic ya da None)."""
    return [
        CultureResult(
            organism=ingredient,
            specimen="idrar",
            antibiogram=[
                AntibiogramResult(antibiotic=a, result=s, mic=m) for a, s, m in results
            ],
        )
    ]


def _run_engine(rule_base, make_reading, drugs, culture):
    reading = make_reading(drugs, culture=culture)
    resolutions = [c for c in _resolutions(rule_base, reading)]
    return antibiogram_findings(rule_base, reading, resolutions)


def _resolutions(rule_base, reading):
    from rxlab.tools.identity import IdentityResolver

    resolver = IdentityResolver(rule_base)
    return [resolver.resolve(i) for i in reading.drugs]


def test_antibiogram_no_culture_no_interpretation_and_no_finding(
    rule_base, make_reading
):
    assert _run_engine(rule_base, make_reading, [CIPRO], None) == ([], [])


def test_antibiogram_resistant_r_contraindication(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert [(y.category, y.source) for y in interpretations] == [("R", "culture")]
    assert [b.action_set for b in findings] == [[FindingAction.CONTRAINDICATED]]
    assert findings[0].check is CheckType.ANTIBIOGRAM


def test_antibiogram_i_category_dose_limit_finding_decision_adjust_dose(
    rule_base, make_reading
):
    # Zincir kilidi: bulgu tarafında DOSE_LIMIT, doğrulayıcıda ADJUST_DOSE (tez: I → ADJUST_DOSE)
    _, findings = _run_engine(
        rule_base, make_reading, [CIPRO], _culture(("siprofloksasin", "I", None))
    )
    assert [b.action_set for b in findings] == [[FindingAction.DOSE_LIMIT]]
    assert decide(findings).label is DecisionLabel.ADJUST_DOSE


def test_antibiogram_narrowest_drug_s_no_finding(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [NITRO],
        _culture(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert findings == []
    assert [
        (y.antibiotic, y.category, y.narrower_susceptible) for y in interpretations
    ] == [("nitrofurantoin", "S", [])]


def test_antibiogram_s_and_narrower_also_s_warn_de_escalation(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", "S", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert interpretations[0].narrower_susceptible == ["nitrofurantoin"]
    assert [b.action_set for b in findings] == [[FindingAction.WARN]]


def test_antibiogram_s_and_narrower_r_no_finding(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", "S", None), ("nitrofurantoin", "R", None)),
    )  # fmt: skip
    assert interpretations[0].narrower_susceptible == [] and findings == []


def test_antibiogram_absent_from_culture_not_tested_and_uncertain_set(
    rule_base, make_reading
):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO], _culture(("nitrofurantoin", "S", None))
    )
    assert [(y.category, y.source) for y in interpretations] == [(None, "not_tested")]
    (b,) = findings
    assert b.action_set == [
        FindingAction.CONTRAINDICATED,
        FindingAction.DOSE_LIMIT,
        FindingAction.WARN,
    ]
    assert b.missing_fields == ["culture"]
    assert decide(findings).label is DecisionLabel.ASK


def test_antibiogram_mic_only_s_by_eucast_breakpoint(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [NITRO], _culture(("nitrofurantoin", None, 32.0))
    )
    (y,) = interpretations
    assert (y.category, y.source, y.mic, y.s_max, y.r_above) == (
        "S", "mic", 32.0, 64.0, 64.0,
    )  # fmt: skip
    assert findings == []


def test_antibiogram_mic_only_above_breakpoint_r_contraindication(
    rule_base, make_reading
):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [NITRO], _culture(("nitrofurantoin", None, 128.0))
    )
    assert interpretations[0].category == "R"
    assert [b.action_set for b in findings] == [[FindingAction.CONTRAINDICATED]]


def test_antibiogram_written_category_outranks_mic(rule_base, make_reading):
    interpretations, _ = _run_engine(
        rule_base, make_reading, [NITRO], _culture(("nitrofurantoin", "S", 128.0))
    )
    assert (interpretations[0].category, interpretations[0].source) == ("S", "culture")


def test_antibiogram_expected_resistance_r_even_if_culture_says_s(
    rule_base, make_reading
):
    # EUCAST ERP v1.2: Proteus mirabilis nitrofurantoine doğal dirençli
    interpretations, findings = _run_engine(
        rule_base, make_reading, [NITRO],
        _culture(("nitrofurantoin", "S", None), ingredient="Proteus mirabilis"),
    )  # fmt: skip
    assert [(y.category, y.source) for y in interpretations] == [
        ("R", "expected_resistance")
    ]
    assert [b.action_set for b in findings] == [[FindingAction.CONTRAINDICATED]]


def test_antibiogram_unknown_organism_works_with_written_category(
    rule_base, make_reading
):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", "R", None), ingredient="Citrobacter freundii"),
    )  # fmt: skip
    assert interpretations[0].organism == "Citrobacter freundii"
    # RULE_MISSING: etken tabloda tanımlı değil, doğal direnç/WARN denetlenemedi
    assert [b.action_set for b in findings] == [
        [FindingAction.CONTRAINDICATED],
        [FindingAction.RULE_MISSING],
    ]


def test_antibiogram_non_antibiotic_drug_ignored(rule_base, make_reading):
    assert _run_engine(
        rule_base,
        make_reading,
        [("Glifor", 1000, 2)],
        _culture(("siprofloksasin", "R", None)),
    ) == ([], [])


def test_run_checks_reading_with_culture_fills_interpretations_and_sources(
    rule_base, make_reading
):
    o = make_reading(
        [CIPRO], culture=_culture(("siprofloksasin", "R", None)),
        prescription_date=date(2026, 11, 1),
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert [y.category for y in c.eucast_interpretations] == ["R"]
    assert {
        "eucast",
        "eucast_name_mapping",
        "spectrum_table",
        "expected_resistance_manual",
    } <= {u.table for u in c.rule_versions}


def test_run_checks_prescription_after_eucast_validity_out_of_scope_only_if_culture(
    rule_base, make_reading
):
    # Güncel tabloda geçerlilik sonu boş (K52); biten tablo fikstür olarak yerelde kurulur
    upper = rule_base.eucast.meta.model_copy(update={"valid_until": date(2026, 12, 31)})
    rule_base = replace(
        rule_base, eucast=rule_base.eucast.model_copy(update={"meta": upper})
    )
    culture = _culture(("siprofloksasin", "R", None))
    with_culture = run_checks(
        make_reading([CIPRO], culture=culture, prescription_date=date(2027, 1, 1)),
        rule_base,
    )
    without_culture = run_checks(
        make_reading([CIPRO], prescription_date=date(2027, 1, 1)), rule_base
    )
    scope = lambda c: [b.rule for b in c.findings if b.check is CheckType.SCOPE]
    assert any("eucast" in k for k in scope(with_culture))
    assert not any("eucast" in k for k in scope(without_culture))


# --- inceleme düzeltmeleri (fail-open kapatıldı) ---
@pytest.mark.parametrize("order", [("S", "R"), ("R", "S"), ("S", "I"), ("I", "S")])
def test_antibiogram_duplicate_row_worst_category_wins(rule_base, make_reading, order):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(*[("siprofloksasin", k, None) for k in order]),
    )  # fmt: skip
    worst = "R" if "R" in order else "I"
    assert interpretations[0].category == worst
    assert [b.action_set for b in findings] == [
        [FindingAction.CONTRAINDICATED if worst == "R" else FindingAction.DOSE_LIMIT]
    ]


@pytest.mark.parametrize(
    "drug, ab, mic",
    [
        (("Amikozit", 500, 1), "amikacin", 4.0),  # sistemik satır parantezli (ECOFF)
        (CIPRO, "siprofloksasin", 0.25),  # menenjit satırı farklı kategori verir
    ],
)
def test_antibiogram_mic_uncertain_row_category_not_derived_indication_asked(
    rule_base, make_reading, drug, ab, mic
):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [drug], _culture((ab, None, mic))
    )
    assert [(y.category, y.source, y.mic) for y in interpretations] == [
        (None, "not_tested", mic)
    ]
    (b,) = findings
    assert b.missing_fields == ["indication"]
    assert decide(findings).label is DecisionLabel.ASK


def _rule_missing(findings):
    return [b for b in findings if b.action_set == [FindingAction.RULE_MISSING]]


def test_antibiogram_organism_unrecognized_missing_rule_finding_also_produced(
    rule_base, make_reading
):
    _, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", "S", None), ingredient="Citrobacter freundii"),
    )  # fmt: skip
    assert len(_rule_missing(findings)) == 1
    assert decide(findings).label is DecisionLabel.DEFER


def test_antibiogram_known_organism_produces_no_missing_rule(rule_base, make_reading):
    _, findings = _run_engine(
        rule_base, make_reading, [CIPRO], _culture(("siprofloksasin", "R", None))
    )
    assert _rule_missing(findings) == []


def test_antibiogram_antibiotic_absent_from_mapping_with_culture_missing_rule(
    rule_base, make_reading
):
    # J01CE02 (fenoksimetilpenisilin) eucast_name_mapping'de yok
    interpretations, findings = _run_engine(
        rule_base, make_reading, [("Fenopen", 1200000, 2)], _culture(("siprofloksasin", "R", None))
    )  # fmt: skip
    assert interpretations == [] and len(_rule_missing(findings)) == 1


def test_antibiogram_antibiotic_absent_from_mapping_without_culture_no_finding(
    rule_base, make_reading
):
    assert _run_engine(rule_base, make_reading, [("Fenopen", 1200000, 2)], None) == (
        [],
        [],
    )


@pytest.mark.parametrize(
    "drug, ab, uncertain_mic",
    [(CIPRO, "siprofloksasin", 0.25), (("Amikozit", 500, 1), "amikacin", 4.0)],
)
@pytest.mark.parametrize("exact", ["S", "I"])
def test_antibiogram_definite_s_or_i_with_uncertain_mic_row_ask_indication(
    rule_base, make_reading, drug, ab, uncertain_mic, exact
):
    interpretations, findings = _run_engine(
        rule_base,
        make_reading,
        [drug],
        _culture((ab, exact, None), (ab, None, uncertain_mic)),
    )
    assert [(y.category, y.source, y.mic) for y in interpretations] == [
        (None, "not_tested", uncertain_mic)
    ]
    assert [b.missing_fields for b in findings] == [["indication"]]
    assert decide(findings).label is DecisionLabel.ASK


def test_antibiogram_definite_r_with_uncertain_mic_row_stays_r(rule_base, make_reading):
    interpretations, findings = _run_engine(
        rule_base, make_reading, [CIPRO],
        _culture(("siprofloksasin", None, 0.25), ("siprofloksasin", "R", None)),
    )  # fmt: skip
    assert interpretations[0].category == "R"
    assert [b.action_set for b in findings] == [[FindingAction.CONTRAINDICATED]]
