"""2. çağrı girdisi: okunan alanlar + araç çıktısının kısa Türkçe metni (K26, K31, K114).

İstemci içe aktarmaz; Kart 1.4 SFT verisi bunu çağırır, tek tanım burasıdır. Kısa kaynak ve
bulgu cümlesi etiketleyiciyle aynı işlevlerden gelir: hedef gerekçesiyle birebir tutarlıdır.
"""

from rxlab.contracts.model_boundary import (
    ACTION_TR,
    CHECK_TR,
    LAB_STATUS_TR,
    LINE_LAB,
    MISSING_FIELD_TR,
)
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import (
    Conflict,
    EucastInterpretation,
    Finding,
    ToolOutput,
)
from rxlab.generator.labeler import (
    actions_text,
    approx,
    finding_sentence,
    is_problematic,
    num,
    range_text,
    short_source,
)
from rxlab.orchestrator.reading_input import load_prompt
from rxlab.tools.rule_base import RuleBase

DECISION_PROMPT = load_prompt("decision.txt")

_EUCAST_SOURCE_TR = {
    "culture": "kültür sonucu",
    "mic": "MIC'ten",
    "expected_resistance": "doğal dirençli",
    "not_tested": "kültürde test edilmedi",
}


def _drug_line(i) -> str:
    if i.active_ingredient is None:
        return f"- {i.read_name} → etken madde bulunamadı"
    dose = (
        f"{range_text(i.daily_dose_mg)} mg/gün" if i.daily_dose_mg else "günlük doz yok"
    )
    return f"- {i.read_name} → {i.active_ingredient}, ATC {i.atc or 'yok'}, {dose}"


def _renal_line(tool_output: ToolOutput) -> str | None:
    renal = tool_output.renal
    parts = [
        f"{name} {approx(r)}"
        for name, r in (("eGFR", renal.egfr), ("CrCl", renal.crcl))
        if r
    ]
    return "; ".join(parts) or None


def _finding_line(
    f: Finding, reading: Reading, tool_output: ToolOutput, rule_base: RuleBase
) -> str:
    sentence = finding_sentence(f, reading, tool_output, rule_base)
    head = f"- {CHECK_TR[f.check]}: {short_source(f)}: {sentence}"
    if len(f.action_set) == 1:
        return f"{head} ({actions_text(f)})"
    # Why: eylem kümesi birden çoksa model belirsizliği buradan görüp SOR der (K26)
    missing = ", ".join(MISSING_FIELD_TR[m] for m in f.missing_fields)
    return f"{head} (eylem belirsiz: {' / '.join(ACTION_TR[a] for a in f.action_set)}; eksik: {missing})"


def _eucast_line(e: EucastInterpretation) -> str:
    text = f"{e.organism} için {e.antibiotic}: "
    text += f"{e.category}, " if e.category else ""
    text += _EUCAST_SOURCE_TR[e.source]
    if e.narrower_susceptible:
        text += f", daha dar spektrumlu {', '.join(e.narrower_susceptible)} duyarlı"
    return f"- {text}"


def _conflict_line(c: Conflict) -> str:
    return f"- {' ile '.join(c.drugs)}: kaynaklar farklı şiddet verdi ({' / '.join(ACTION_TR[a] for a in c.severities)})"


def _tool_text(reading: Reading, tool_output: ToolOutput, rule_base: RuleBase) -> str:
    lines = ["İlaçlar:", *map(_drug_line, tool_output.drugs)]
    if renal := _renal_line(tool_output):
        lines.append(renal)
    if tool_output.lab_flags:
        flags = "; ".join(
            f"{f.test} {num(f.value)} {f.unit} ({LAB_STATUS_TR[f.status]})"
            for f in tool_output.lab_flags
        )
        lines.append(f"[{LINE_LAB}] {flags}")
    problematic = [f for f in tool_output.findings if is_problematic(f)]
    if problematic:
        lines += [
            "Bulgular:",
            *(_finding_line(f, reading, tool_output, rule_base) for f in problematic),
        ]
    else:
        lines.append("Bulgular: sorun bulunmadı")
    if tool_output.eucast_interpretations:
        lines += ["EUCAST:", *map(_eucast_line, tool_output.eucast_interpretations)]
    if tool_output.conflicts:
        lines += ["Çelişkiler:", *map(_conflict_line, tool_output.conflicts)]
    # Why: tezde hangi tablonun tarihinin yazılacağı belirtilmemiş; en eski geçerli tarih
    # yazılır (en eski tablo geçerliliği ilk bitendir, DEVRET'i o belirler, K52)
    versions = [m.rule_version_date for m in tool_output.rule_versions]
    version = min(versions).isoformat() if versions else "yok"
    date = reading.prescription_date.isoformat() if reading.prescription_date else "yok"
    lines.append(f"Kural sürümü: {version}; reçete tarihi: {date}")
    return "\n".join(lines)


def decision_messages(
    reading: Reading, tool_output: ToolOutput, rule_base: RuleBase
) -> list[dict[str, str]]:
    # Why: boş alanlar atılır (istem kısalır); eksik bilgiyi bulguların "eksik" kısmı söyler
    fields = reading.model_dump_json(exclude_none=True)
    user = f"Okunan alanlar:\n{fields}\n\nAraç çıktısı:\n{_tool_text(reading, tool_output, rule_base)}"
    return [
        {"role": "system", "content": DECISION_PROMPT},
        {"role": "user", "content": user},
    ]
