"""2. çağrı girdisi: okunan alanlar + araç çıktısının kısa Türkçe metni (K26, K31, K114).

İstemci içe aktarmaz; Kart 1.4 SFT verisi bunu çağırır, tek tanım burasıdır. Kısa kaynak ve
bulgu cümlesi etiketleyiciyle aynı işlevlerden gelir: hedef gerekçesiyle birebir tutarlıdır.
"""

import re

from rxlab.contracts.enums import CheckType, FindingAction, RenalMeasure
from rxlab.contracts.kub import Band, KubRule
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
    uln_text,
)
from rxlab.orchestrator.reading_input import load_prompt
from rxlab.tools.invariance import renal_ranges
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.rule_checks import _RENAL_RELATED_MISSING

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


def _band_text(b: Band, suffix: str = "") -> str:
    if b.lower is None:
        interval = f"<{num(b.upper)}"
    elif b.upper is None:
        interval = f"≥{num(b.lower)}"
    else:
        interval = f"{num(b.lower)}-<{num(b.upper)}"
    if b.action is FindingAction.DOSE_LIMIT:
        outcome = f"en fazla {num(b.max_mg_per_day)} mg/gün"
    else:
        outcome = ACTION_TR[b.action]
    return f"{interval}{suffix} {outcome}"


def _missing_text(names: list[str]) -> str:
    return f" (eksik: {', '.join(MISSING_FIELD_TR[n] for n in dict.fromkeys(names))})"


def _renal_measure_text(
    rule: KubRule, tool_output: ToolOutput
) -> tuple[str, bool, tuple[str, ...]]:
    """Ölçü metni, ölçü kesin mi, ölçüyle ilgili okuma alanları."""
    renal = tool_output.renal
    measure = rule.measure
    r = {
        RenalMeasure.GFR: renal.egfr,
        RenalMeasure.CRCL: renal.crcl,
        RenalMeasure.SCR: renal.creatinine_mg_dl,
    }[measure]
    name = {
        RenalMeasure.GFR: "eGFR",
        RenalMeasure.CRCL: "CrCl",
        RenalMeasure.SCR: "kreatinin",
    }[measure]
    related = _RENAL_RELATED_MISSING[measure]
    if r is None:
        return f"{name} hesaplanamadı", False, related
    value = f"{range_text(r)} mg/dL" if measure is RenalMeasure.SCR else approx(r)
    return f"{name} {value}", r.lower == r.upper, related


def _dose_text(ingredient: str, reading: Reading, tool_output: ToolOutput):
    """Reçetedeki günlük doz metni ve doz belirsizse eksik okuma alanları."""
    identity = next(
        (
            i
            for i in tool_output.drugs
            if i.active_ingredient and ingredient in i.active_ingredient.split(" + ")
        ),
        None,
    )
    if identity is None:
        return "reçete günlük doz yok", []
    drug = next((d for d in reading.drugs if d.name == identity.read_name), None)
    missing = [
        n
        for n, v in (("dose_mg", drug.dose_mg), ("times_per_day", drug.times_per_day))
        if drug and v is None
    ]
    if identity.daily_dose_mg is None:
        return "reçete günlük doz yok", missing
    return f"reçete {range_text(identity.daily_dose_mg)} mg/gün", missing


def _band_finding_line(
    f: Finding, reading: Reading, tool_output: ToolOutput, rule_base: RuleBase
) -> str:
    """Böbrek/lab bulgusu: etken adı + değer + KÜB bantları + reçete dozu; sonuç etiketi yok (K118, K26, K195).

    Eksik alan, ölçü aralıksa ve ilgili okuma alanı boşsa her zaman yazılır (aralığın bant
    sınırını aşıp aşmaması fark etmez); Finding.missing_fields SOR'u ele verir, kullanılmaz."""
    rule = rule_base.kub_rule(f.drugs[0])
    dose_text, dose_missing = _dose_text(f.drugs[0], reading, tool_output)
    dose_susceptible = rule.normal_max_mg_per_day is not None or any(
        b.action is FindingAction.DOSE_LIMIT for b in [*rule.bands, *rule.lab]
    )
    if dose_susceptible and dose_missing:
        dose_text += _missing_text(dose_missing)
    parts = []
    if f.check is CheckType.RENAL:
        if rule.bands:
            measure_text, is_exact, related = _renal_measure_text(rule, tool_output)
            if not is_exact:
                absent = set(renal_ranges(reading).missing)
                if missing := [n for n in related if n in absent]:
                    measure_text += _missing_text(missing)
            parts += [
                measure_text,
                "bantlar: " + "; ".join(map(_band_text, rule.bands)),
            ]
        if rule.normal_max_mg_per_day is not None:
            parts.append(f"bant dışı en fazla {num(rule.normal_max_mg_per_day)} mg/gün")
    else:
        code, value, unit = re.fullmatch(r"(\S+) (\S+) (.+)", f.value).groups()
        bands = [b for b in rule.lab if b.measure == code]
        suffix = " × ÜSN" if any(b.uln_multiple for b in bands) else ""
        measure_text = f"{code} {num(float(value))} {unit}"
        if suffix and (uln := uln_text(reading, rule_base, code, value)):
            measure_text += (
                f" (ÜSN {uln} {unit})"  # cinsiyet yoksa iki cinsiyetin aralığı
            )
        if suffix and reading.sex is None:
            measure_text += _missing_text(["sex"])  # ÜSN cinsiyete göre değişir
        parts += [
            measure_text,
            "bantlar: " + "; ".join(_band_text(b, suffix) for b in bands),
        ]
    head = f"- {CHECK_TR[f.check]} {' + '.join(f.drugs)}: {short_source(f)}"
    return f"{head}: {', '.join([*parts, dose_text])}"


def _is_band_finding(f: Finding) -> bool:
    return f.check in (CheckType.RENAL, CheckType.LAB) and f.action_set != [
        FindingAction.RULE_MISSING
    ]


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
    # Why: bant kuralı olan her böbrek/lab satırı sorun olsun olmasın listelenir; sorunsuzları
    # gizlemek "sorun var" demek olurdu (K118). Diğer kontrollerde yalnız sorunlular yazılır (K109).
    listed = [
        f for f in tool_output.findings if _is_band_finding(f) or is_problematic(f)
    ]
    if listed:
        lines += [
            "Bulgular:",
            *(
                _band_finding_line(f, reading, tool_output, rule_base)
                if _is_band_finding(f)
                else _finding_line(f, reading, tool_output, rule_base)
                for f in listed
            ),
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
