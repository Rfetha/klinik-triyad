"""Etiketleyici ve eğitim hedefleri (Kart 1.8.e-f, K104).

Etiket yalnız araç + doğrulayıcıdan gelir (K30); burada karar mantığı yoktur. Hedefler
yalnız modelin yazacağı kısımdır: 1. çağrı = altın okumanın JSON'u, 2. çağrı = <think> + etiket
satırları. İstem şablonu Faz 5'indir (orchestrator/prompts/).
"""

from dataclasses import dataclass

from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.tool_output import Finding, Range, ToolOutput
from rxlab.generator.note_generator import Case
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import Decision, decide

# decision.regex.md: bulgu yoksa da [RATIONALE] boş olamaz
_NO_FINDING_RATIONALE = "Kural tabanında bu reçete için bulgu yok."


@dataclass(frozen=True)
class LabeledCase:
    case: Case
    decision: Decision
    tool_output: ToolOutput
    think_target: str


def _num(value: float) -> str:
    # Why: araç değeri aynen aktarılır; yalnız float gürültüsü (4 ondalık sonrası) atılır
    return f"{round(value, 4):g}".replace(".", ",")


def _range(r: Range) -> str:
    if r.lower == r.upper:
        return _num(r.lower)
    return f"{_num(r.lower)}-{_num(r.upper)}"


def _actions(finding: Finding) -> str:
    return "/".join(a.value for a in finding.action_set)


def _finding_text(finding: Finding) -> str:
    value = f" ({finding.value})" if finding.value else ""
    return (
        f"{finding.rule} [{finding.check.value}] {' + '.join(finding.drugs)}: "
        f"{_actions(finding)}{value}; kaynak: {finding.source}"
    )


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _think(decision: Decision, tool_output: ToolOutput) -> str:
    parts = []
    renal = tool_output.renal
    values = [
        f"{n} {_range(r)}" for n, r in (("eGFR", renal.egfr), ("CrCl", renal.crcl)) if r
    ]
    if values:
        parts.append(", ".join(values) + ".")
    shown = {d for f in decision.determining_findings for d in f.drugs}
    doses = [
        f"{i.active_ingredient} {_range(i.daily_dose_mg)} mg/gün"
        for i in tool_output.drugs
        if i.daily_dose_mg and i.active_ingredient in shown
    ]
    if doses:
        parts.append("Günlük doz: " + ", ".join(doses) + ".")
    if decision.determining_findings:
        parts.append(
            "Belirleyen bulgular: "
            + "; ".join(
                f"{f.check.value} {' + '.join(f.drugs)} {_actions(f)}"
                for f in decision.determining_findings
            )
            + "."
        )
    else:
        parts.append("Bulgu yok.")
    others = len(tool_output.findings) - len(decision.determining_findings)
    if others:
        parts.append(f"Diğer {others} bulgu gerekçede.")
    if decision.missing:
        parts.append("Eksik: " + ", ".join(decision.missing) + ".")
    parts.append(f"Karar: {decision.label.value}.")
    return " ".join(parts)


def label_case(case: Case, rule_base: RuleBase) -> LabeledCase:
    tool_output = run_checks(case.gold_reading, rule_base)
    decision = decide(tool_output.findings)
    return LabeledCase(case, decision, tool_output, _think(decision, tool_output))


def reading_target(case: Case) -> str:
    return case.gold_reading.model_dump_json()


def decision_target(labeled: LabeledCase) -> str:
    """2. çağrı hedefi; parse_decision ile ayrışır, ayrışan etiket decision.label'dır."""
    findings = labeled.tool_output.findings
    rationale = (
        "; ".join(_one_line(_finding_text(f)) for f in findings)
        if findings
        else _NO_FINDING_RATIONALE
    )
    lines = [
        f"<think>{labeled.think_target}</think>",
        f"[DECISION: {labeled.decision.label.value}]",
        f"[RATIONALE: {rationale}]",
    ]
    lab = "; ".join(
        f"{f.test} {_num(f.value)} {f.unit} {f.status} (referans {_num(f.lower_limit)}-{_num(f.upper_limit)})"
        for f in labeled.tool_output.lab_flags
    )
    if lab:
        lines.append(f"[LAB: {lab}]")
    if labeled.decision.label is DecisionLabel.ASK:
        lines.append(f"[MISSING: {', '.join(labeled.decision.missing)}]")
    return "\n".join(lines)
