"""Araç katmanının tek giriş noktası: okuma → araç çıktısı (K26: karar yok)."""

from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import ToolOutput
from rxlab.tools import rule_checks as ke
from rxlab.tools.antibiogram_engine import antibiogram_findings
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import renal_measurement, renal_ranges
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.scope import scope_findings
from rxlab.tools.score_engine import score_findings


def run_checks(reading: Reading, rule_base: RuleBase) -> ToolOutput:
    """Saf ve deterministik. Sıra: SCOPE, IDENTITY, RENAL, LAB, DUPLICATE_THERAPY, INTERACTION, PREGNANCY,
    ALLERGY, ANTIBIOGRAM, EK4D, EK4E, RISK_SCORE."""
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.drugs]
    interval = renal_ranges(reading)
    scores, score_b = score_findings(reading, resolutions)
    eucast_interpretations, antibiogram_b = antibiogram_findings(
        rule_base, reading, resolutions
    )
    findings = [
        *scope_findings(reading, rule_base),
        *(b for c in resolutions for b in c.findings),
        *ke.renal_findings(rule_base, resolutions, interval),
        *ke.lab_findings(rule_base, reading, resolutions),
        *ke.duplicate_therapy_findings(resolutions),
        *ke.interaction_findings(rule_base, resolutions),
        *ke.pregnancy_findings(rule_base, reading, resolutions),
        *ke.allergy_findings(rule_base, reading, resolutions),
        *antibiogram_b,
        *ke.ek4d_findings(rule_base, reading, resolutions),
        *ke.ek4e_findings(rule_base, reading, resolutions),
        *score_b,
    ]
    return ToolOutput(
        drugs=[c.identity for c in resolutions],
        renal=renal_measurement(interval),
        lab_flags=ke.lab_flags(rule_base, reading),
        scores=scores,
        findings=findings,
        conflicts=ke.interaction_conflicts(rule_base, resolutions),
        eucast_interpretations=eucast_interpretations,
        rule_versions=rule_base.reading_table_metas(reading),
    )
