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


def run_tools(reading: Reading, rule_base: RuleBase) -> ToolOutput:
    """Saf ve deterministik. Sıra: KAPSAM, KIMLIK, BOBREK, LAB, MUKERRER, ETKILESIM, GEBELIK,
    ALERJI, ANTIBIYOGRAM, EK4D, EK4E, SKOR."""
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.ilaclar]
    interval = renal_ranges(reading)
    scores, score_b = score_findings(reading, resolutions)
    eucast_interpretations, antibiogram_b = antibiogram_findings(
        rule_base, reading, resolutions
    )
    findings = [
        *scope_findings(reading, rule_base),
        *(b for c in resolutions for b in c.bulgular),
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
        ilaclar=[c.kimlik for c in resolutions],
        bobrek=renal_measurement(interval),
        lab_isaretleri=ke.lab_flags(rule_base, reading),
        skorlar=scores,
        bulgular=findings,
        celiskiler=ke.interaction_conflicts(rule_base, resolutions),
        eucast_yorumlari=eucast_interpretations,
        kural_surumleri=rule_base.reading_table_metas(reading),
    )
