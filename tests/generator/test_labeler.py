"""Kart 1.8.e-f: etiketleyici ve model tarafı hedefleri (K104)."""

import json
import re

import pytest

from rxlab.contracts import model_boundary as mb
from rxlab.contracts.decision import parse_decision
from rxlab.contracts.enums import (
    CheckType,
    DecisionLabel,
    FindingAction,
)
from rxlab.contracts.kub import Band
from rxlab.contracts.reading import DrugReading, LabResult, Reading
from rxlab.contracts.tool_output import (
    DrugIdentity,
    EucastInterpretation,
    Finding,
    Range,
    ToolOutput,
)
from rxlab.generator import note_generator as ng
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.labeler import (
    _antibiogram,
    _Context,
    _lab,
    _max_dose,
    approx,
    decision_target,
    is_problematic,
    label_case,
    reading_target,
)
from rxlab.tools.rule_checks import _RENAL_RELATED_MISSING, _convert

_EMPTY = {
    "age": None, "sex": None, "weight_kg": None, "pregnancy": None, "allergies": [],
    "creatinine": None, "creatinine_unit": None, "egfr_stated": None, "lab": [],
    "culture": None, "diagnosis": [], "diagnosis_icd10": [], "drugs": [],
    "physician_specialty": None, "prescription_date": None,
}  # fmt: skip
CONFIG = ng.GeneratorConfig()


def _case(reading: Reading) -> ng.Case:
    return ng.Case(note_text="", gold_reading=reading, hard_case_type=None)


def _reading(drugs, **field) -> Reading:
    items = [DrugReading(name=a, dose_mg=d, times_per_day=k) for a, d, k in drugs]
    return Reading(**{**_EMPTY, "drugs": items, **field})


def test_label_case_thesis_multi_finding_example_is_adjust_dose_with_all_findings(
    rule_base,
):
    reading = _reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
        diagnosis=["HT"], diagnosis_icd10=["I10"],
    )  # fmt: skip
    labeled = label_case(_case(reading), rule_base)
    assert labeled.decision.label is DecisionLabel.ADJUST_DOSE
    target = decision_target(labeled)
    assert "[AKSIYON: DOZ_DÜZELT]" in target
    out = parse_decision(target)
    assert out.decision is DecisionLabel.ADJUST_DOSE
    assert "KÜB §4.2: eGFR ~" in out.rationale
    assert "metformin en fazla 1000 mg/gün (DOZ_DÜZELT)" in out.rationale
    assert "ATC M01A: mükerrer tedavi, " in out.rationale and "(UYAR)" in out.rationale
    assert "SUT EK-4/D 7.2.1.2: metformin" in out.rationale
    assert "katılım payı hastadan alınır (MEVZUAT_UYUMSUZ)" in out.rationale


def test_decision_target_no_findings_approve_rationale_is_fixed_sentence(rule_base):
    labeled = label_case(_case(_reading([])), rule_base)
    target = decision_target(labeled)
    assert "[GEREKÇE: sorun bulunmadı]" in target
    out = parse_decision(target)
    assert out.decision is DecisionLabel.APPROVE
    assert out.lab == "" and out.missing == ""
    assert out.thinking


def test_decision_target_lab_flag_writes_thesis_format_without_reference_range(
    rule_base,
):
    reading = _reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="K", value=5.9, unit="mmol/L")]
    )
    labeled = label_case(_case(reading), rule_base)
    assert labeled.tool_output.lab_flags
    out = parse_decision(decision_target(labeled))
    assert out.lab == "K 5,9 mmol/L (yüksek)"


def test_decision_target_lab_line_keeps_value_unrounded_and_joins_flags(rule_base):
    reading = _reading(
        [("Glifor", 1000, 1)],
        lab=[
            LabResult(test="Mg", value=0.45, unit="mmol/L"),
            LabResult(test="Na", value=148, unit="mmol/L"),
        ],
    )
    out = parse_decision(decision_target(label_case(_case(reading), rule_base)))
    assert "Mg 0,45 mmol/L (düşük)" in out.lab
    assert "Na 148 mmol/L (yüksek)" in out.lab and "; " in out.lab


def test_decision_target_ask_lists_turkish_missing_fields(rule_base):
    reading = _reading(
        [("varfarin", 5, 1)], age=32, sex="K", diagnosis=[], diagnosis_icd10=[]
    )
    labeled = label_case(_case(reading), rule_base)
    assert labeled.decision.label is DecisionLabel.ASK
    out = parse_decision(decision_target(labeled))
    assert "gebelik durumu" in out.missing
    assert "pregnancy" not in decision_target(labeled)


def test_approx_writes_rounded_integers_with_tilde_and_ranges():
    assert (approx(Range(lower=40.4, upper=40.4)), approx(Range.exact(25.869))) == (
        "~40",
        "~26",
    )
    assert approx(Range(lower=12.135, upper=36.405)) == "~12-36"
    assert approx(Range(lower=24.2, upper=24.4)) == "~24"


def test_dose_limit_text_requires_single_intersecting_dose_limit_band():
    low = Band(lower=None, upper=30, action=FindingAction.CONTRAINDICATED)
    mid = Band(lower=30, upper=45, action=FindingAction.DOSE_LIMIT, max_mg_per_day=1000)
    high = Band(
        lower=45, upper=60, action=FindingAction.DOSE_LIMIT, max_mg_per_day=2000
    )
    assert _max_dose([low, mid, high], None, Range(lower=31, upper=40)) == 1000
    assert _max_dose([low, mid, high], None, Range(lower=40, upper=50)) is None
    assert _max_dose([low, mid, high], None, Range(lower=5, upper=20)) is None
    assert _max_dose([low, mid, high], None, Range(lower=25, upper=40)) is None
    assert _max_dose([], 3000, None) == 3000


def test_reading_target_roundtrips_through_schema(rule_base):
    case = ng.generate_case(3, CONFIG, rule_base)
    assert Reading.model_validate_json(reading_target(case)) == case.gold_reading


def test_reading_target_uses_turkish_keys(rule_base):
    target = json.loads(reading_target(ng.generate_case(3, CONFIG, rule_base)))
    assert set(target) >= {"yas", "kilo_kg", "ilaclar", "tani_icd10", "recete_tarihi"}
    assert not {"age", "drugs", "weight_kg"} & set(target)
    assert set(target["ilaclar"][0]) == {"ad", "doz_mg", "kez_gun"}


def test_decision_target_roundtrip_every_label_ask_has_missing(many):
    seen = set()
    for labeled in many:
        out = parse_decision(decision_target(labeled))
        assert out.decision is labeled.decision.label
        if out.decision is DecisionLabel.ASK:
            assert out.missing
        seen.add(out.decision)
    assert seen == set(DecisionLabel)


def test_num_keeps_two_decimals_and_drops_float_noise():
    from rxlab.generator.labeler import num

    assert [num(v) for v in (0.27, 0.05, 1.45, 4.25, 0.25, 2.0, 0.1 + 0.2)] == [
        "0,27", "0,05", "1,45", "4,25", "0,25", "2", "0,3",
    ]  # fmt: skip


NORMAL_CASES = 500  # 500 normal + 9 x 6 zor vaka; fikstür kurulumu ~28 sn
# Why: araç kodunda eksik alan olarak geçen, her koşuda görülmeyebilecek adlar
PINNED_MISSING = {
    "dose_mg", "times_per_day", "diagnosis_icd10", "physician_specialty",
    "prescription_date", "culture", "indication", "systolic_bp", "inr_ttr",
    "alcohol", "pregnancy",
}  # fmt: skip


@pytest.fixture(scope="module")
def many(rule_base):
    cases = [ng.generate_case(seed, CONFIG, rule_base) for seed in range(NORMAL_CASES)]
    cases += [
        generate_hard_case(seed, kind, CONFIG, rule_base)
        for kind in HardCaseType
        for seed in range(6)
    ]
    return [label_case(c, rule_base) for c in cases]


def _forbidden_patterns() -> list[re.Pattern]:
    english = {e.value for e in (*FindingAction, *DecisionLabel, *CheckType)}
    english |= {"HIGH", "LOW"}
    english |= {k for k in mb.READING_KEYS if len(k) >= 7}
    words = rf"\b(?:{'|'.join(sorted(english))})\b"
    return [re.compile(r"rules/|pilots/|sources/|\.json|\.txt|RG "), re.compile(words)]


def test_targets_have_no_file_paths_or_english_enum_and_field_names(many):
    patterns = _forbidden_patterns()
    for labeled in many:
        # "LAB" yalnız [LAB: …] satır etiketi olarak geçer; sözcük olarak yasak kalır
        text = decision_target(labeled).replace("[LAB:", "[")
        for pattern in patterns:
            assert not pattern.search(text), (pattern.pattern, text)
        assert not any(p.search(labeled.think_target) for p in patterns)


def test_rationale_has_exactly_the_problematic_findings(many):
    for labeled in many:
        problematic = [
            f
            for f in labeled.tool_output.findings
            if set(f.action_set) != {FindingAction.NO_ISSUE}
        ]
        rationale = parse_decision(decision_target(labeled)).rationale
        segments = rationale.split("; ")
        if problematic:
            assert len(segments) == len(problematic), rationale
        else:
            assert rationale == "sorun bulunmadı"
    assert any(
        f.action_set == [FindingAction.NO_ISSUE]
        for labeled in many
        for f in labeled.tool_output.findings
    )


def test_computed_values_are_tilde_integers_in_think_and_rationale(many):
    seen = 0
    for labeled in many:
        text = decision_target(labeled)
        assert not re.search(r"\b(?:eGFR|CrCl) (?!~)", text), text
        assert not re.search(r"~\d+[,.]\d", text), text
        seen += "eGFR ~" in text or "CrCl ~" in text
    assert seen > 50


def test_short_sources_never_carry_paths_dates_or_full_citations(many):
    allowed = re.compile(
        r"(KÜB( §4\.\d+)?|SUT EK-4/[DE]( [\d.]+(, [\d.]+)?)?|EUCAST|ESC 20(24|20)"
        r"|ATC [A-Z]\d{2}[A-Z]{0,2}|İlaç kimliği|Kapsam|Alerji kaydı)"
    )
    for labeled in many:
        rationale = parse_decision(decision_target(labeled)).rationale
        if rationale == "sorun bulunmadı":
            continue
        for segment in rationale.split("; "):
            source = segment.split(": ", 1)[0]
            assert allowed.fullmatch(source), segment


def test_think_token_estimate_stays_under_limit_with_fake_counter(many):
    # Why: sahte sayaç (3 karakter ≈ 1 token); gerçek ölçüm slow testte (llama-server)
    longest = max(len(c.think_target) for c in many) / 3
    assert longest <= 250, longest


def test_missing_field_table_covers_every_name_the_tools_emit(many):
    names = set(PINNED_MISSING)
    names |= {n for group in _RENAL_RELATED_MISSING.values() for n in group}
    names |= {m for c in many for f in c.tool_output.findings for m in f.missing_fields}
    assert names <= set(mb.MISSING_FIELD_TR)


def test_antibiogram_sentence_with_narrower_susceptible_has_no_rationale_separator():
    interpretation = EucastInterpretation(
        organism="E. coli", antibiotic="meropenem", category="S", source="culture",
        mic=None, s_max=None, r_above=None, narrower_susceptible=["sefuroksim", "ampisilin"],
    )  # fmt: skip
    tool_output = ToolOutput(
        drugs=[DrugIdentity(read_name="Meronem", active_ingredient="meropenem", atc="J01DH02", daily_dose_mg=None)],
        renal={"creatinine_mg_dl": None, "egfr": None, "crcl": None},
        lab_flags=[], scores=[], findings=[], conflicts=[],
        eucast_interpretations=[interpretation], rule_versions=[],
    )  # fmt: skip
    finding = Finding(
        check=CheckType.ANTIBIOGRAM, drugs=["Meronem"], rule="E. coli: meropenem S (culture)",
        source="x", action_set=[FindingAction.WARN], missing_fields=[],
    )  # fmt: skip
    text = _antibiogram(finding, _Context(None, tool_output, None))
    assert "daha dar spektrumlu sefuroksim, ampisilin duyarlı" in text
    assert ";" not in text


def test_label_case_label_comes_from_note_faithful_gold_reading_k137(rule_base):
    from rxlab.generator import note_generator as ng
    from rxlab.tools.tool_output import run_checks
    from rxlab.verifier.verifier import decide

    for seed in range(1000):
        case = ng.generate_case(seed, ng.GeneratorConfig(), rule_base)
        expected = decide(run_checks(case.gold_reading, rule_base).findings)
        assert label_case(case, rule_base).decision == expected, seed


def test_lab_sentence_rule_missing_without_value_names_test_and_drug():
    finding = Finding(
        check=CheckType.LAB, drugs=["pembrolizumab"], rule="CRE: birim çevrilemedi",
        source="rules/ozarda.json", action_set=[FindingAction.RULE_MISSING], missing_fields=[],
    )  # fmt: skip
    assert (
        _lab(finding, None)
        == "CRE birimi çevrilemedi, pembrolizumab için KÜB lab kuralı denetlenemedi"
    )


def test_label_case_lab_near_threshold_unconvertible_unit_names_unit_not_crash(
    real_rule_base,
):
    case = generate_hard_case(
        0, HardCaseType.LAB_NEAR_THRESHOLD, CONFIG, real_rule_base
    )
    assert case.gold_reading.lab, "LAB_NEAR_THRESHOLD vakasında lab satırı olmalı"
    lab = case.gold_reading.lab[0].model_copy(update={"unit": "xyz/qq"})
    test = next(t for t in real_rule_base.ozarda.tests if t.code == lab.test)
    assert _convert(lab.value, lab.unit, test) is None
    reading = case.gold_reading.model_copy(update={"lab": [lab]})
    broken = ng.make_case(case.note_text, reading, case.hard_case_type)
    assert "birimi çevrilemedi" in label_case(broken, real_rule_base).rationale_target


def test_think_dose_limit_finding_writes_band_step_with_dose_and_limit(rule_base):
    reading = _reading(
        [("Glifor", 1000, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
    )  # fmt: skip
    think = label_case(_case(reading), rule_base).think_target
    assert "Bant: metformin 2000 > 1000 mg/gün → DOZ_DÜZELT." in think


def test_think_band_step_has_compare_arrow_outcome_pairs(many):
    steps = 0
    for labeled in many:
        step = re.search(r"Bant: (.*?)\. (?:Belirleyen|Sorunlu)", labeled.think_target)
        if step:
            steps += 1
            assert re.fullmatch(r"[^→;]+ → [^→;]+(; [^→;]+ → [^→;]+)*", step[1]), step[
                1
            ]
    assert steps > 10


def test_think_missing_sentence_only_when_not_ask_and_input_has_missing_marker(many):
    said = 0
    for labeled in many:
        think = labeled.think_target
        if labeled.decision.label is DecisionLabel.ASK:
            assert "Eksik: " in think and "değiştirmez" not in think
        else:
            assert "Eksik: " not in think
            said += "Eksik bilgi kararı değiştirmez." in think
    assert said > 10


def _tolvaptan(real_rule_base, sex):
    from rxlab.generator.labeler import _band_step
    from rxlab.orchestrator.decision_input import decision_messages

    reading = _reading(
        [("Samsca", 15, 2)], sex=sex, lab=[LabResult(test="ALT", value=171, unit="U/L")]
    )
    out = label_case(_case(reading), real_rule_base).tool_output
    user = decision_messages(reading, out, real_rule_base)[1]["content"]
    (line,) = [x for x in user.splitlines() if x.startswith("- lab ")]
    (finding,) = [f for f in out.findings if f.check is CheckType.LAB]
    return line, _band_step(finding, reading, out, real_rule_base)


def test_uln_lab_line_and_band_step_use_same_numbers_when_sex_known(real_rule_base):
    line, step = _tolvaptan(real_rule_base, "E")
    assert "ALT 171 U/L (ÜSN 57 U/L), bantlar: ≥8 × ÜSN KONTRENDİKASYON" in line
    assert step == "tolvaptan ALT 171 ∈ 3-<8 × 57 U/L → UYAR"


def test_uln_lab_line_without_sex_shows_both_sexes_range_and_missing_marker(
    real_rule_base,
):
    line, _ = _tolvaptan(real_rule_base, None)
    assert "(ÜSN 28-57 U/L) (eksik: cinsiyet)" in line


def test_think_antibiogram_finding_names_active_ingredient_not_product(many):
    seen = 0
    for labeled in many:
        for f in labeled.decision.determining_findings:
            if f.check is not CheckType.ANTIBIOGRAM or not is_problematic(f):
                continue
            by_read = {
                d.read_name: d.active_ingredient for d in labeled.tool_output.drugs
            }
            for name in f.drugs:
                if by_read[name] and by_read[name] != name:
                    seen += 1
                    assert f"antibiyogram {by_read[name]}" in labeled.think_target
                    assert name not in labeled.think_target
    assert seen > 0


def test_max_dose_normal_max_applies_inside_no_issue_and_warn_bands_only_when_exceeded():
    clean = Band(lower=26, upper=None, action=FindingAction.NO_ISSUE)
    inside = Range(lower=40, upper=40)
    assert _max_dose([clean], 15, inside, Range(lower=30, upper=30)) == 15
    assert _max_dose([clean], 15, inside, Range(lower=15, upper=15)) is None
    dose_band = Band(
        lower=26, upper=None, action=FindingAction.DOSE_LIMIT, max_mg_per_day=1000
    )
    assert _max_dose([dose_band], 500, inside, Range(lower=800, upper=800)) == 500
    assert _max_dose([dose_band], 2000, inside, Range(lower=1500, upper=1500)) == 1000
    warn = Band(lower=None, upper=26, action=FindingAction.WARN)
    wide = Range(lower=16, upper=48)  # iki banda düşen ölçü; azami doz yine normal_max
    assert _max_dose([warn, clean], 15, wide, Range(lower=30, upper=30)) == 15
    kontr = Band(lower=26, upper=None, action=FindingAction.CONTRAINDICATED)
    assert _max_dose([kontr], 15, inside, Range(lower=30, upper=30)) is None
