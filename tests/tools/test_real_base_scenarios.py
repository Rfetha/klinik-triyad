"""K159-1: sözel KÜB dereceleri gerçek onaylı tabanda mevcut eylemlerle çalışır (Kart 1.7.h, 9.10)."""

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.tools.tool_output import run_checks
from rxlab.verifier import decide

A = FindingAction
K = DecisionLabel


@pytest.mark.parametrize(
    ("drug", "egfr", "ingredient", "action", "label"),
    [
        # pembrolizumab KÜB §4.2: "doz ayarlaması gerekmemektedir" (hafif/orta, sözel -> [30, 90))
        (("Keytruda", 200, 1), 60, "pembrolizumab", A.NO_ISSUE, K.APPROVE),
        # aynı KÜB: "şiddetli böbrek yetmezliği olan hastalarda çalışılmamıştır" -> LIMITED_DATA
        (("Keytruda", 200, 1), 20, "pembrolizumab", A.LIMITED_DATA, K.DEFER),
        # emicizumab KÜB: "veri sınırlıdır"
        (("Hemlibra", 100, 1), 20, "emicizumab", A.LIMITED_DATA, K.DEFER),
        # kapsam dışı etken (50 etkenlik tabanda yok): kural yok -> DEVRET
        (("Pradaxa", 110, 2), 60, "dabigatran eteksilat", A.RULE_MISSING, K.DEFER),
    ],
)
def test_real_base_verbal_band_and_out_of_scope_actions(
    real_rule_base, make_reading, drug, egfr, ingredient, action, label
):
    output = run_checks(make_reading([drug], egfr_stated=egfr), real_rule_base)
    renal = [f for f in output.findings if f.check is CheckType.RENAL]
    assert [(f.drugs, f.action_set) for f in renal] == [([ingredient], [action])]
    assert decide(renal).label is label
