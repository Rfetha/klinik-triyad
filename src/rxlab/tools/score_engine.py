"""Risk skorları (K51, K56, K57): CHA₂DS₂-VA ve HAS-BLED. Kaynak: rules/score_guideline.md."""

from collections.abc import Sequence
from itertools import combinations, product

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Finding, Range, ScoreResult
from rxlab.parsers.icd import icd_covers
from rxlab.text import normalize_name
from rxlab.tools.lab_engine import UMOL_DIVISOR, creatinine_mg_dl
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_checks import valid_icd_codes
from rxlab.tools.sweep import AGE_ENDPOINTS, action_set

# Bileşen → ICD-10 kural kodları ve normalize_name edilmiş tanı yazımları: kılavuzda yoktur,
# planın seçimidir (Ö6). normalize_name rakamı atar ("Tip 2 DM" → "tip dm").
_ICD = {
    "af": ["I48"], "ky": ["I50"], "ht": ["I10-I15"], "dm": ["E10-E14"],
    "inme": ["I63", "I64", "G45", "I74"],  # CHA2DS2-VA S: inme/TIA/arteriyel tromboembolizm
    "inme_hs": ["I60-I62", "I63", "I64"],  # HAS-BLED S: "ischaemic or haemorrhagic stroke" (ehaa612 Table 10, s.404)
    "damar": ["I20-I25", "I70-I73"],
    "kanama": ["D50-D64", "D69.6", "K92", "I60-I62"],  # B: anaemia, thrombocytopenia (D69.6), kanama; dipnot a: hemorajik inme B de alır (Table 10 ile aynı sayfa, s.404)
    "siroz": ["K70.3", "K74.3", "K74.4", "K74.5", "K74.6"],  # A karaciğer: "cirrhosis"
    "bobrek_ileri": ["Z49.1", "Z49.2", "Z99.2", "Z94.0", "N18.6"],  # N18.6: ICD-10-CM son dönem böbrek hastalığı; WHO ICD-10'da yok, K68; A böbrek: "dialysis" (Z49.1, Z49.2, Z99.2; Z49.0 diyaliz öncesi hazırlık değil), "transplant" = böbrek nakli (Z94.0; Z94.1 kalp nakli değil)
}  # fmt: skip
_NAME = {
    "af": {"af", "atriyal fibrilasyon", "atrial fibrilasyon"},
    "ky": {"ky", "kalp yetmezligi"}, "ht": {"ht", "hipertansiyon"},
    "dm": {"dm", "diabetes mellitus", "diyabet", "tip dm"},
    "inme": {"inme", "tia", "sve"},
    "inme_hs": {"inme", "sve", "hemorajik inme"},
    "damar": {"kah", "koroner arter hastaligi", "periferik arter hastaligi"},
    "kanama": {"kanama", "anemi", "trombositopeni", "hemorajik inme"}, "siroz": {"siroz"},
    "bobrek_ileri": {"diyaliz", "bobrek nakli"},
}  # fmt: skip
_ANTICOAGULANT = (
    "B01AA",
    "B01AE",
    "B01AF",
)  # WHO ATC: VKA, direkt trombin ve Xa inhibitörleri
_VKA = "B01AA"
_NSAI_ANTIPLATELET = ("M01A", "B01AC")
_CREATININE_THRESHOLD_MG_DL = 200 / UMOL_DIVISOR  # Table 10: >200 µmol/L = 2,262 mg/dL

_CHA_RULE = {
    2: "CHA2DS2-VA >= 2: OAK önerilir (I/C, s.3342)",
    1: "CHA2DS2-VA 1: IIa/C: OAK düşünülmelidir (s.3342)",
}
_SOURCE_CHA = "ESC 2024 Table 10 / Rec. Table 6, s.3342 (rules/score_guideline.md §1)"
_SOURCE_HAS = "ESC 2020 s.409 IIa/B (rules/score_guideline.md §2.2); K56"


def _var(reading: Reading, component: str) -> bool:
    # K66: geçersiz biçimli kod eşlenemeyen tanıdır, sayılmaz; icd_covers'a yalnız geçerli kod gider
    return any(
        icd_covers(k, code)
        for code in valid_icd_codes(reading)
        for k in _ICD[component]
    ) or any(normalize_name(t) in _NAME[component] for t in reading.diagnosis)


def _unknown(reading: Reading, components: Sequence[str]) -> list[str]:
    """K66/K41: geçersiz biçimli kod varsa kesinleşmemiş bileşenler "bilinmiyor"dur ({var, yok} denenir)."""
    invalid = len(valid_icd_codes(reading)) < len(reading.diagnosis_icd10)
    return [c for c in components if invalid and not _var(reading, c)]


def _assumptions(unknown: Sequence[str]) -> list[frozenset[str]]:
    """Bilinmeyen bileşenlerin her alt kümesi "var" varsayımıdır; bilinmeyen yoksa tek boş küme."""
    return [
        frozenset(c) for n in range(len(unknown) + 1) for c in combinations(unknown, n)
    ]


def _holds(reading: Reading, component: str, assumed: frozenset[str]) -> bool:
    return component in assumed or _var(reading, component)


def _has_atc(resolutions: Sequence[Resolution], prefixes: tuple[str, ...]) -> bool:
    return any(c.atc is not None and c.atc.startswith(prefixes) for c in resolutions)


def _age_candidates(reading: Reading) -> list[float]:
    return [reading.age] if reading.age is not None else list(AGE_ENDPOINTS)


def _cha2ds2_va_points(reading: Reading, age: float, assumed: frozenset[str]) -> int:
    point = sum(
        p * _holds(reading, b, assumed)
        for b, p in (("ky", 1), ("ht", 1), ("dm", 1), ("inme", 2), ("damar", 1))
    )
    return point + (
        2 if age >= 75 else 1 if age >= 65 else 0
    )  # yaş basamaklarından yalnız biri


def _cha2ds2_va(
    reading: Reading, af_unknown: bool
) -> tuple[ScoreResult, list[Finding]]:
    ages = _age_candidates(reading)
    unknown = _unknown(reading, ("ky", "ht", "dm", "inme", "damar")) + (
        ["af"] if af_unknown else []
    )
    assumptions = _assumptions(unknown)
    # AF "yok" varsayımında skor hesaplanmaz (AF yoksa skor da yoktur): aralık AF'li varsayımlardan
    points = [
        _cha2ds2_va_points(reading, y, a)
        for y in ages
        for a in assumptions
        if not af_unknown or "af" in a
    ]
    score = ScoreResult(
        name="CHA2DS2-VA", value=Range(lower=min(points), upper=max(points))
    )
    item_set, missing = action_set(
        {"age": ages, "diagnosis_icd10": assumptions},
        lambda age, diagnosis_icd10: (
            FindingAction.WARN
            if (not af_unknown or "af" in diagnosis_icd10)
            and _cha2ds2_va_points(reading, age, diagnosis_icd10)
            else FindingAction.NO_ISSUE
        ),
    )
    if item_set == [FindingAction.NO_ISSUE]:  # K57: skor 0 → bulgu yok
        return score, []
    rule = "; ".join(
        _CHA_RULE[digit] for digit in (2, 1) if any(min(p, 2) == digit for p in points)
    )
    value = f"CHA2DS2-VA {score.value.lower:g}" + (
        f"-{score.value.upper:g}" if score.value.lower != score.value.upper else ""
    )
    return score, [_finding(rule, _SOURCE_CHA, value, item_set, missing)]


def _creatinine_high(reading: Reading) -> bool | None:
    # Why: çeviri lab_engine ile tek yerde; None = birim belirsiz (K68), bileşen bilinmiyor
    if reading.creatinine is None:
        return False
    mg_dl = creatinine_mg_dl(reading.creatinine, reading.creatinine_unit)
    return None if mg_dl is None else mg_dl > _CREATININE_THRESHOLD_MG_DL


def _has_bled(
    reading: Reading, resolutions: Sequence[Resolution]
) -> tuple[ScoreResult, list[Finding]]:
    # Table 10 (ESC 2020 s.404): yalnız Reading'dan türetilebilen kesin bileşenler
    creatinine_high = _creatinine_high(reading)
    renal_uncertain = creatinine_high is None and not _var(reading, "bobrek_ileri")
    unknown = _unknown(reading, ("bobrek_ileri", "siroz", "inme_hs", "kanama", "ht"))
    nsai_antiplatelet = _has_atc(resolutions, _NSAI_ANTIPLATELET)
    vka = _has_atc(resolutions, (_VKA,))  # L yalnız VKA alanda (Table 10 dipnot b)
    candidates = {
        "age": _age_candidates(reading),
        "systolic_bp": [0, 1]
        if _var(reading, "ht") or "ht" in unknown
        else [0],  # H yalnız HT tanısında
        "inr_ttr": [0, 1] if vka else [0],
        "alcohol": [0, 1],
        "creatinine_unit": [0, 1] if renal_uncertain else [0],
        "diagnosis_icd10": _assumptions(unknown),
    }

    def point(age, systolic_bp, inr_ttr, alcohol, creatinine_unit, diagnosis_icd10):
        def held(c):
            return _holds(reading, c, diagnosis_icd10)

        constant = (
            (held("bobrek_ileri") or bool(creatinine_high))
            + held("siroz")
            + held("inme_hs")
            + held("kanama")
            + nsai_antiplatelet
        )
        h = systolic_bp * (held("ht") or "ht" not in unknown)
        return constant + (age > 65) + h + inr_ttr + alcohol + creatinine_unit

    def evaluate(**selection):
        return (
            FindingAction.WARN if point(**selection) >= 3 else FindingAction.NO_ISSUE
        )  # ESC 2020 s.409 eşiği

    points = [point(*s) for s in product(*candidates.values())]
    score = ScoreResult(
        name="HAS-BLED", value=Range(lower=min(points), upper=max(points))
    )
    item_set, missing = action_set(candidates, evaluate)
    if item_set == [FindingAction.NO_ISSUE]:
        return score, []
    rule = (
        "HAS-BLED >= 3: yakın izlem ve değiştirilebilir risk faktörlerinin gözden geçirilmesi; "
        "OAK kesme önerisi yok (IIa/B)"
    )
    return score, [
        _finding(
            rule,
            _SOURCE_HAS,
            f"HAS-BLED {score.value.lower:g}-{score.value.upper:g}",
            item_set,
            missing,
        )
    ]


def _finding(
    rule: str,
    source: str,
    value: str,
    item_set: list[FindingAction],
    missing: list[str],
) -> Finding:
    return Finding(
        check=CheckType.RISK_SCORE, drugs=[], rule=rule, source=source,
        action_set=item_set, missing_fields=missing, value=value,
    )  # fmt: skip


def score_findings(
    reading: Reading, resolutions: Sequence[Resolution]
) -> tuple[list[ScoreResult], list[Finding]]:
    """AF yoksa ([], []). Antikoagülan varsa HAS-BLED, yoksa CHA2DS2-VA; saf işlev."""
    af_unknown = bool(_unknown(reading, ("af",)))
    if not _var(reading, "af") and not af_unknown:
        return [], []
    score, findings = (
        _has_bled(reading, resolutions)
        if _has_atc(resolutions, _ANTICOAGULANT)
        else _cha2ds2_va(reading, af_unknown)
    )
    return [score], findings
