"""Etiketleyici ve eğitim hedefleri (Kart 1.8.e-f, K104, K106-K109, K113).

Etiket yalnız araç + doğrulayıcıdan gelir (K30); burada karar mantığı yoktur. Hedefler
yalnız modelin yazacağı kısımdır: 1. çağrı = altın okumanın Türkçe anahtarlı JSON'u,
2. çağrı = <think> + etiket satırları. Modelin gördüğü her ad Türkçedir
(`contracts/model_boundary.py`); `Finding.rule` ve `Finding.source` metni hedefe girmez,
gerekçe cümleleri yapısal alanlardan Türkçe şablonla kurulur. İstem şablonu Faz 5'indir.
"""

import re
from dataclasses import dataclass
from math import floor

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.kub import Band
from rxlab.contracts.model_boundary import (
    ACTION_TR,
    CHECK_TR,
    DECISION_LABEL_TR,
    LAB_STATUS_TR,
    LINE_ACTION,
    LINE_LAB,
    LINE_MISSING,
    LINE_RATIONALE,
    MISSING_FIELD_TR,
)
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Finding, Range, ToolOutput
from rxlab.generator.note_generator import Case
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.rule_checks import _lab_measurements
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import Decision, decide

# decision.regex.md: [GEREKÇE] boş olamaz; yalnız sorunlu bulgular yazılır (K109)
_NO_PROBLEM_RATIONALE = "sorun bulunmadı"
_KUB_SECTION = re.compile(r"§4\.\d+")
_RENAL_MEASURE_NAME = {"GFR": "eGFR", "CrCl": "CrCl"}


@dataclass(frozen=True)
class LabeledCase:
    case: Case
    decision: Decision
    tool_output: ToolOutput
    think_target: str
    rationale_target: str


def num(value: float) -> str:
    # Why: araç değeri aynen aktarılır; yalnız float gürültüsü (4 ondalık sonrası) atılır
    return f"{round(value, 4):g}".replace(".", ",")


def range_text(r: Range) -> str:
    if r.lower == r.upper:
        return num(r.lower)
    return f"{num(r.lower)}-{num(r.upper)}"


def approx(r: Range) -> str:
    """Hesaplanan değer (eGFR, CrCl): "~" ile tam sayı ya da aralık (K108)."""
    lower, upper = floor(r.lower + 0.5), floor(r.upper + 0.5)
    return f"~{lower}" if lower == upper else f"~{lower}-{upper}"


def is_problematic(finding: Finding) -> bool:
    return set(finding.action_set) != {FindingAction.NO_ISSUE}


def actions_text(finding: Finding) -> str:
    return "/".join(ACTION_TR[a] for a in finding.action_set)


def _drugs(finding: Finding) -> str:
    return " + ".join(finding.drugs)


def _hit_bands(bands: list[Band], r: Range) -> list[Band]:
    return [
        b
        for b in bands
        if (b.lower is None or b.lower <= r.upper)
        and (b.upper is None or r.lower < b.upper)
    ]


def _max_dose(
    bands: list[Band],
    normal_max: float | None,
    measure: Range | None,
    dose: Range | None = None,
) -> float | None:
    """Gerekçedeki azami doz: ölçünün düştüğü tek DOSE_LIMIT bandı ve reçete dozunun aştığı
    normal_max'ın küçüğü (K200); KONTRENDİKASYON ya da belirsiz DOSE_LIMIT bandında None."""
    if not bands:
        return normal_max
    if measure is None:
        return None
    hit = _hit_bands(bands, measure)
    dose_bands = [b for b in hit if b.action is FindingAction.DOSE_LIMIT]
    if any(b.action is FindingAction.CONTRAINDICATED for b in hit) or (
        len(hit) > 1 and dose_bands
    ):
        return (
            None  # kontrendikasyon ya da birden çok bantta farklı azami doz: belirsiz
        )
    limits = [b.max_mg_per_day for b in dose_bands]
    if normal_max is not None and (not hit or (dose and dose.lower > normal_max)):
        limits.append(normal_max)
    return min(limits, default=None)


def _renal_measure(rule_measure, tool_output: ToolOutput) -> tuple[str, Range | None]:
    renal = tool_output.renal
    if rule_measure.value == "SCr":
        r = renal.creatinine_mg_dl
        return (f"kreatinin {range_text(r)} mg/dL" if r else "kreatinin"), r
    r = renal.egfr if rule_measure.value == "GFR" else renal.crcl
    name = _RENAL_MEASURE_NAME[rule_measure.value]
    return (f"{name} {approx(r)}" if r else name), r


# --- gerekçe cümleleri: kontrol türü başına Türkçe şablon -----------------------------


def _renal(f: Finding, ctx) -> str:
    drug = _drugs(f)
    if f.action_set == [FindingAction.RULE_MISSING]:
        return f"{drug} için KÜB kuralı bulunamadı"
    rule = ctx.rule_base.kub_rule(f.drugs[0])
    measure_text, measure = (
        _renal_measure(rule.measure, ctx.tool_output) if rule.bands else (None, None)
    )
    limit = _max_dose(
        rule.bands,
        rule.normal_max_mg_per_day,
        measure,
        _daily_dose(f.drugs[0], ctx.tool_output),
    )
    if limit is not None:
        tail = f"{drug} en fazla {num(limit)} mg/gün"
    elif set(f.action_set) == {FindingAction.CONTRAINDICATED}:
        tail = f"{drug} kullanılmamalı"
    else:
        tail = f"{drug} için böbrek kademesi"
    return f"{measure_text}, {tail}" if measure_text else tail


def _lab(f: Finding, ctx) -> str:
    if f.value is None:
        # Why: birimi çevrilemeyen değerde rule_checks value yazmaz; kural "<test>: birim çevrilemedi"
        test = f.rule.split(": ", 1)[0]
        return (
            f"{test} birimi çevrilemedi, {_drugs(f)} için KÜB lab kuralı denetlenemedi"
        )
    # Why: rule_checks Finding.value'yu "<kod> <değer> <birim>" yazar; o biçime bağlı
    code, value, unit = re.fullmatch(r"(\S+) (\S+) (.+)", f.value).groups()
    return f"{code} {num(float(value))} {unit}, {_drugs(f)} için KÜB lab kuralı"


def _pregnancy(f: Finding, ctx) -> str:
    if FindingAction.CONTRAINDICATED in f.action_set:
        return f"{_drugs(f)} gebelikte kullanılmamalı"
    return f"{_drugs(f)} gebelikte izlem gerektirir"


def _allergy(f: Finding, ctx) -> str:
    # Why: rule_checks kuralı "alerji: <ad> (...)" yazar; alerjen adı yapısal alanda yok
    allergen = re.match(r"alerji(?: metni tanınmadı)?: (.*?)(?: \(.*\))?$", f.rule)[1]
    drug = _drugs(f)
    if f.action_set == [FindingAction.RULE_MISSING]:
        return f"{allergen} alerjisi ilaç sınıfıyla eşlenemedi, {drug} denetlenemedi"
    if f.action_set == [FindingAction.WARN]:
        return f"{allergen} alerjisi var, {drug} farklı etken ama çapraz reaksiyon olabilir"
    return f"{allergen} alerjisi var, {drug} kullanılmamalı"


def _interaction(f: Finding, ctx) -> str:
    pair = " ile ".join(f.drugs)
    if FindingAction.CONTRAINDICATED in f.action_set:
        return f"{pair} birlikte kullanılmamalı"
    return f"{pair} etkileşimi"


def _duplicate(f: Finding, ctx) -> str:
    return f"mükerrer tedavi, {_drugs(f)}"


def _ek4d(f: Finding, ctx) -> str:
    drug = _drugs(f)
    if FindingAction.REGULATORY_MISMATCH in f.action_set:
        if len(f.action_set) == 1:
            return (
                f"{drug} yazılı tanının düğümünde değil, katılım payı hastadan alınır"
            )
        return f"{drug} için katılım payı muafiyeti yazılı tanıya bağlı"
    return f"{drug} için EK-4/D düğümü belirlenemedi"


def _ek4e(f: Finding, ctx) -> str:
    drug = _drugs(f)
    if f.action_set == [FindingAction.REGULATORY_MISMATCH]:
        return f"{drug} için reçeteyi yazan hekimin branşı koşulu sağlamıyor"
    return f"{drug} için hekim branşı koşulu belirsiz"


def _risk_score(f: Finding, ctx) -> str:
    # Why: score_engine Finding.value'yu "<skor adı> <sayı ya da aralık>" yazar
    name, number = f.value.rsplit(" ", 1)
    return f"{name} skoru {number}"


def _antibiogram(f: Finding, ctx) -> str:
    # Why: antibiogram_engine kuralı "<etken>: <ilaç> ..." yazar; etken adı yapısal alanda yok
    organism = f.rule.split(": ", 1)[0]
    read_name = f.drugs[0]
    identity = next(d for d in ctx.tool_output.drugs if d.read_name == read_name)
    drug = identity.active_ingredient or read_name
    if f.action_set == [FindingAction.RULE_MISSING]:
        return f"{organism} için {drug} EUCAST'te değerlendirilemedi"
    interpretation = next(
        i
        for i in ctx.tool_output.eucast_interpretations
        if i.organism == organism and i.antibiotic == drug
    )
    if interpretation.source == "expected_resistance":
        return f"{organism} için {drug} doğal dirençli"
    if interpretation.source == "not_tested":
        return f"{organism} için {drug} kültürde test edilmedi"
    text = f"{organism} için {drug} kültür sonucu {interpretation.category}"
    if interpretation.narrower_susceptible:
        narrow = ", ".join(interpretation.narrower_susceptible)
        text += f", daha dar spektrumlu {narrow} duyarlı"  # Why: "; " gerekçe ayracıdır
    return text


def _identity(f: Finding, ctx) -> str:
    return f"{_drugs(f)} etken maddeye eşlenemedi"


def _scope(f: Finding, ctx) -> str:
    age = ctx.reading.age
    if age is not None and age < 18:
        return "hasta 18 yaşından küçük, çocuk hastalar kapsam dışı"
    if f.missing_fields:
        return "reçete tarihi yok, kural tablosunun geçerlilik süresi denetlenemedi"
    return "reçete tarihi bir kural tablosunun geçerlilik süresinden sonra"


_SENTENCE = {
    CheckType.IDENTITY: _identity,
    CheckType.RENAL: _renal,
    CheckType.LAB: _lab,
    CheckType.INTERACTION: _interaction,
    CheckType.DUPLICATE_THERAPY: _duplicate,
    CheckType.PREGNANCY: _pregnancy,
    CheckType.ALLERGY: _allergy,
    CheckType.EK4D: _ek4d,
    CheckType.EK4E: _ek4e,
    CheckType.RISK_SCORE: _risk_score,
    CheckType.ANTIBIOGRAM: _antibiogram,
    CheckType.SCOPE: _scope,
}


def _kub_source(finding: Finding) -> str:
    section = _KUB_SECTION.search(finding.source)
    return f"KÜB {section[0]}" if section else "KÜB"


def short_source(f: Finding) -> str:
    """Kısa kaynak (K107, K113-3); dosya yolu, RG tarihi ve tam atıf hedefe girmez."""
    match f.check:
        case (
            CheckType.RENAL
            | CheckType.LAB
            | CheckType.PREGNANCY
            | CheckType.INTERACTION
        ):
            return _kub_source(f)
        case CheckType.ALLERGY:
            return _kub_source(f) if "KÜB" in f.source else "Alerji kaydı"
        case CheckType.EK4D:
            # Why: rule_checks kuralı "EK-4/D yaprak a, b" yazar
            leaves = re.search(r"yaprak (.+)", f.rule)[1].split(", ")
            return "SUT EK-4/D" + (f" {', '.join(leaves)}" if len(leaves) <= 2 else "")
        case CheckType.EK4E:
            return "SUT EK-4/E"
        case CheckType.ANTIBIOGRAM:
            return "EUCAST"
        case CheckType.RISK_SCORE:
            return "ESC 2024" if "ESC 2024" in f.source else "ESC 2020"
        case CheckType.DUPLICATE_THERAPY:
            # Why: rule_checks kuralı "ATC <kod> tekrarı" yazar
            return f"ATC {re.search(r'ATC (\S+)', f.rule)[1]}"
        case CheckType.IDENTITY:
            return "İlaç kimliği"
        case CheckType.SCOPE:
            return "Kapsam"


@dataclass(frozen=True)
class _Context:
    reading: Reading
    tool_output: ToolOutput
    rule_base: RuleBase


def finding_sentence(
    f: Finding, reading: Reading, tool_output: ToolOutput, rule_base: RuleBase
) -> str:
    """Bulgunun Türkçe cümlesi (yapısal alanlardan); hedef gerekçesi ve araç çıktısı metni aynı cümleyi kullanır."""
    return _SENTENCE[f.check](f, _Context(reading, tool_output, rule_base))


def _rationale(reading: Reading, tool_output: ToolOutput, rule_base: RuleBase) -> str:
    items = [
        f"{short_source(f)}: {finding_sentence(f, reading, tool_output, rule_base)} ({actions_text(f)})"
        for f in tool_output.findings
        if is_problematic(f)
    ]
    return "; ".join(items) or _NO_PROBLEM_RATIONALE


def uln_text(
    reading: Reading, rule_base: RuleBase, code: str, value: str
) -> str | None:
    """Lab değerinin ÜSN'si (Özarda üst sınırı); cinsiyet bilinmiyorsa iki cinsiyetin değeri "35-41"."""
    # Why: lab_findings ÜSN'yi aynı satırlardan alır (`_lab_measurements`); kopya hesap yok
    for o in _lab_measurements(rule_base, reading):
        if o.code == code and f"{o.value:g}" == value:
            ulns = sorted({u for _, u in o.rows})
            return "-".join(dict.fromkeys(num(u) for u in (ulns[0], ulns[-1])))
    return None


def _interval_compare(measure: str, b: Band, suffix: str = "") -> str:
    """Ölçünün düştüğü bant, girdideki bant yazımıyla aynı sınırlarla: "CrCl ~20 < 30", "eGFR ~32 ≥ 15"."""
    if b.lower is None:
        return f"{measure} < {num(b.upper)}{suffix}"
    if b.upper is None:
        return f"{measure} ≥ {num(b.lower)}{suffix}"
    return f"{measure} ∈ {num(b.lower)}-<{num(b.upper)}{suffix}"


def _daily_dose(ingredient: str, tool_output: ToolOutput) -> Range | None:
    return next(
        (
            i.daily_dose_mg
            for i in tool_output.drugs
            if i.active_ingredient and ingredient in i.active_ingredient.split(" + ")
        ),
        None,
    )


def _band_step(
    f: Finding, reading: Reading, tool_output: ToolOutput, rule_base: RuleBase
) -> str | None:
    """Kesin sonuçlu böbrek/lab bulgusunda modelin yapacağı bant karşılaştırması ve sonucu (H1).

    Yalnız araç çıktısındaki ölçü, bant ve doz gösterilir; bandı tek başına çözemeyen bulguda None."""
    if f.check not in (CheckType.RENAL, CheckType.LAB) or len(f.action_set) != 1:
        return None
    action = f.action_set[0]
    rule = rule_base.kub_rule(f.drugs[0])
    if rule is None or action in (FindingAction.RULE_MISSING, FindingAction.NO_ISSUE):
        return None
    outcome = f"→ {ACTION_TR[action]}"
    if f.check is CheckType.LAB:
        code, value, unit = re.fullmatch(r"(\S+) (\S+) (.+)", f.value).groups()
        bands = [b for b in rule.lab if b.measure == code and b.action is action]
        if len(bands) != 1 or action is FindingAction.DOSE_LIMIT:
            return None
        b = bands[0]
        uln = uln_text(reading, rule_base, code, value) if b.uln_multiple else None
        if uln:  # girdideki "ÜSN 35 U/L" ile aynı sayı: bant katı açıkça çarpılır
            measure_text, suffix = f"{code} {num(float(value))}", f" × {uln} {unit}"
        else:
            measure_text = f"{code} {num(float(value))} {unit}"
            suffix = " × ÜSN" if b.uln_multiple else ""
        return f"{f.drugs[0]} {_interval_compare(measure_text, b, suffix)} {outcome}"
    measure_text, measure = (
        _renal_measure(rule.measure, tool_output) if rule.bands else (None, None)
    )
    hit = _hit_bands(rule.bands, measure) if measure else []
    dose = _daily_dose(f.drugs[0], tool_output)
    if action is FindingAction.DOSE_LIMIT:
        if not dose:
            return None
        limit = _max_dose(rule.bands, rule.normal_max_mg_per_day, measure, dose)
        if limit is None:
            return None
        return f"{f.drugs[0]} {range_text(dose)} > {num(limit)} mg/gün {outcome}"
    if len(hit) == 1 and hit[0].action is action:
        return f"{f.drugs[0]} {_interval_compare(measure_text, hit[0])} {outcome}"
    if len(hit) > 1 and all(b.action is action for b in hit):
        return f"{f.drugs[0]} {measure_text}, tüm bantlar {outcome}"
    return None


def _think_drugs(f: Finding, tool_output: ToolOutput) -> list[str]:
    """Antibiyogram bulgusu okunan ürün adı taşır; think'te etken adı yazılır (K199).

    Kimliği çözülememişse (etken yok) okunan ad kalır, `_antibiogram` cümlesiyle aynı."""
    if f.check is not CheckType.ANTIBIOGRAM:
        return f.drugs
    by_read = {d.read_name: d.active_ingredient for d in tool_output.drugs}
    return [by_read[name] or name for name in f.drugs]  # KeyError = araç tutarsızlığı


def _think(
    decision: Decision,
    reading: Reading,
    tool_output: ToolOutput,
    rule_base: RuleBase,
    has_missing_marker: bool,
) -> str:
    parts = []
    renal = tool_output.renal
    values = [
        f"{n} {approx(r)}" for n, r in (("eGFR", renal.egfr), ("CrCl", renal.crcl)) if r
    ]
    if values:
        parts.append(", ".join(values) + ".")
    determining = [f for f in decision.determining_findings if is_problematic(f)]
    shown = {d for f in determining for d in f.drugs}
    doses = [
        f"{i.active_ingredient} {range_text(i.daily_dose_mg)} mg/gün"
        for i in tool_output.drugs
        if i.daily_dose_mg and i.active_ingredient in shown
    ]
    if doses:
        parts.append("Günlük doz: " + ", ".join(doses) + ".")
    steps = [
        s for f in determining if (s := _band_step(f, reading, tool_output, rule_base))
    ]
    if steps:
        parts.append("Bant: " + "; ".join(steps) + ".")
    if determining:
        parts.append(
            "Belirleyen bulgular: "
            + "; ".join(
                " ".join(
                    [CHECK_TR[f.check], *_think_drugs(f, tool_output), actions_text(f)]
                )
                for f in determining
            )
            + "."
        )
    else:
        parts.append("Sorunlu bulgu yok.")
    others = sum(1 for f in tool_output.findings if is_problematic(f)) - len(
        determining
    )
    if others:
        parts.append(f"Diğer {others} bulgu gerekçede.")
    if decision.missing:
        parts.append(
            "Eksik: " + ", ".join(MISSING_FIELD_TR[m] for m in decision.missing) + "."
        )
    elif has_missing_marker:
        parts.append("Eksik bilgi kararı değiştirmez.")
    parts.append(f"Karar: {DECISION_LABEL_TR[decision.label]}.")
    return " ".join(parts)


def _has_missing_marker(
    reading: Reading, tool_output: ToolOutput, rule_base: RuleBase, decision: Decision
) -> bool:
    """Karar ASK değilken modele giden araç metninde `eksik:` işareti var mı (H2)."""
    if decision.label is DecisionLabel.ASK:
        return False
    # Why: işaret tek yerde (decision_input) üretilir; döngüsel içe aktarmayı önlemek için geç içe aktarım
    from rxlab.orchestrator.decision_input import _tool_text

    return "eksik:" in _tool_text(reading, tool_output, rule_base)


def label_case(case: Case, rule_base: RuleBase) -> LabeledCase:
    tool_output = run_checks(case.gold_reading, rule_base)
    decision = decide(tool_output.findings)
    return LabeledCase(
        case,
        decision,
        tool_output,
        _think(
            decision,
            case.gold_reading,
            tool_output,
            rule_base,
            _has_missing_marker(case.gold_reading, tool_output, rule_base, decision),
        ),
        _rationale(case.gold_reading, tool_output, rule_base),
    )


def reading_target(case: Case) -> str:
    return case.gold_reading.model_dump_json()


def decision_target(labeled: LabeledCase) -> str:
    """2. çağrı hedefi; parse_decision ile ayrışır, ayrışan etiket decision.label'dır."""
    lines = [
        f"<think>{labeled.think_target}</think>",
        f"[{LINE_ACTION}: {DECISION_LABEL_TR[labeled.decision.label]}]",
        f"[{LINE_RATIONALE}: {labeled.rationale_target}]",
    ]
    lab = "; ".join(
        f"{f.test} {num(f.value)} {f.unit} ({LAB_STATUS_TR[f.status]})"
        for f in labeled.tool_output.lab_flags
    )
    if lab:
        lines.append(f"[{LINE_LAB}: {lab}]")
    if labeled.decision.label is DecisionLabel.ASK:
        missing = ", ".join(MISSING_FIELD_TR[m] for m in labeled.decision.missing)
        lines.append(f"[{LINE_MISSING}: {missing}]")
    return "\n".join(lines)
