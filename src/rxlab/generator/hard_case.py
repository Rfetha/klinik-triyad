"""Zor vakalar (K104-1, Kart 1.8.c): taban vakadan türün özelliğini kuran üreticiler.

Yol: `generate_case` ile taban vaka → türün alanları `model_copy` ile kurulur → metin yeniden dökülür.
Polifarmasi dışındaki türlerde alerji ve kültür temizlenir; ilaç listesi yalnız türün ilaçlarıdır
(başka bulgu türün beklenen kararını gölgelemesin).
"""

# Why: ek açıklamalar tembel değerlendirilir; `ng.Case` gibi adlar döngüsel içe aktarımda
# tanım anında henüz yok.
from __future__ import annotations

import bisect
import math
import random
from collections.abc import Callable
from enum import StrEnum

from rxlab.contracts.enums import RenalMeasure
from rxlab.contracts.reading import (
    AntibiogramResult,
    CultureResult,
    DrugReading,
    LabResult,
    Reading,
)
from rxlab.parsers.icd import icd_covers
from rxlab.text import normalize_unit
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.lab_engine import (
    UMOL_DIVISOR,
    ckd_epi_2021,
    cockcroft_gault,
    creatinine_mg_dl,
)
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.sweep import AGE_ENDPOINTS, PREGNANCY_AGE_RANGE, WEIGHT_ENDPOINTS
from rxlab.tools.tool_output import run_checks


class HardCaseType(StrEnum):
    POLYPHARMACY = "POLYPHARMACY"
    EGFR_NEAR_THRESHOLD = "EGFR_NEAR_THRESHOLD"
    UNITLESS_VALUE = "UNITLESS_VALUE"
    MEASURE_MISMATCH = "MEASURE_MISMATCH"
    MISSING_WEIGHT = "MISSING_WEIGHT"
    INTERACTING_PAIR = "INTERACTING_PAIR"
    LAB_NEAR_THRESHOLD = "LAB_NEAR_THRESHOLD"
    PREGNANCY_UNSTATED = "PREGNANCY_UNSTATED"
    INTERMEDIATE_SUSCEPTIBILITY = "INTERMEDIATE_SUSCEPTIBILITY"


# Why: note_generator HardCaseType'ı bu modülden alır; enum tanımlandıktan sonra, modül nesnesi
# olarak içe aktarılır (adlara çağrı anında erişilir) ki döngü kırılsın.
from rxlab.generator import note_generator as ng

_EGFR_MARGIN = 3  # tez/plan: "eşiğe ±3 eGFR"
_SPECIMENS = ("idrar", "kan", "balgam")
_ISOLATED = {"allergies": [], "culture": None}


def _drug(
    ingredient: str, rng: random.Random, rule_base: RuleBase, resolver: IdentityResolver
) -> DrugReading:
    for _ in range(20):
        drawn = ng.kub_drug_name(ingredient, rule_base, resolver, rng)
        if drawn:
            return DrugReading(
                name=drawn[0], dose_mg=drawn[1], times_per_day=rng.choice((1, 2, 3))
            )
    raise ValueError(f"{ingredient}: çözülen ürün adı bulunamadı")


def _renal_ingredients(
    rule_base: RuleBase,
    resolver: IdentityResolver,
    measure: RenalMeasure | None = None,
) -> list[str]:
    return sorted(
        i for i in ng.generator_ingredients(rule_base, resolver)
        if (rule := rule_base.kub_rule(i)).bands and measure in (None, rule.measure)
    )  # fmt: skip


def _thresholds(rule_base: RuleBase, ingredient: str) -> list[float]:
    bands = rule_base.kub_rule(ingredient).bands
    return sorted({s for b in bands for s in (b.lower, b.upper) if s is not None})


def _patient(
    base: Reading, age: int, sex: str, rng: random.Random | None = None
) -> dict:
    """Yaş ve cinsiyetle çelişen alanlar (gebelik, kadın doğum branşı) düşer."""
    pregnant_ok = sex == "K" and age <= 45
    return {
        "age": age, "sex": sex,
        "pregnancy": base.pregnancy if pregnant_ok else None,
        "pregnancy_weeks": base.pregnancy_weeks if pregnant_ok else None,
        "physician_specialty": base.physician_specialty if sex == base.sex else None,
    }  # fmt: skip


def _creatinine(mg_dl: float, unit: str) -> float:
    return float(round(mg_dl * UMOL_DIVISOR)) if unit == "µmol/L" else round(mg_dl, 2)


def _renal_values(rng: random.Random, unit: str | None) -> dict:
    mg_dl = rng.uniform(0.6, 4.0)
    return {
        "creatinine": _creatinine(mg_dl, unit or "mg/dL"), "creatinine_unit": unit,
        "egfr_stated": None, "renal_normal_stated": None,
    }  # fmt: skip


def _random_patient(base: Reading, rng: random.Random) -> dict:
    return _patient(base, rng.randint(18, 90), rng.choice(("K", "E")))


# --- tür üreticileri: (rng, taban okuma, ayar, kural tabanı, çözücü) → alan güncellemeleri ------


def _polypharmacy(rng, base, config, rule_base, resolver) -> dict:
    ingredients = ng.generator_ingredients(rule_base, resolver)
    rng.shuffle(ingredients)
    count = config.max_drugs + rng.randint(1, 2)
    drugs = []
    for ingredient in ingredients:
        try:
            drugs.append(_drug(ingredient, rng, rule_base, resolver))
        except (
            ValueError
        ):  # Why: yalnız kombinasyon ürünü olan etken (ör. dapagliflozin) atlanır
            continue
        if len(drugs) == count:
            return {"drugs": drugs}
    raise ValueError(f"{count} ilaç için KÜB'de yeterli etken yok")


def _creatinine_where(
    rng: random.Random,
    base: Reading,
    unit: str,
    accepts: Callable[[float, int, str], bool],
) -> tuple[dict, float]:
    """Rastgele yaş ve cinsiyet için `accepts(mg/dL, yaş, cinsiyet)` doğru olan yazılabilir kreatinin."""
    grid = (
        [float(v) for v in range(25, 900)]
        if unit == "µmol/L"
        else [v / 100 for v in range(30, 1000)]
    )
    for _ in range(100):  # Why: yaş ve cinsiyet koşulu tutturamıyorsa yenisi çekilir
        patient = _random_patient(base, rng)
        found = [
            v for v in grid
            if accepts(creatinine_mg_dl(v, unit), patient["age"], patient["sex"])
        ]  # fmt: skip
        if found:
            return patient, rng.choice(found)
    raise ValueError("koşulu sağlayan kreatinin bulunamadı")


def _egfr_near_threshold(rng, base, config, rule_base, resolver) -> dict:
    ingredient = rng.choice(_renal_ingredients(rule_base, resolver, RenalMeasure.GFR))
    threshold = rng.choice(_thresholds(rule_base, ingredient))
    unit = rng.choice(("mg/dL", "µmol/L"))
    patient, creatinine = _creatinine_where(
        rng, base, unit,
        lambda scr, age, sex: abs(ckd_epi_2021(scr, age, sex) - threshold) <= _EGFR_MARGIN,
    )  # fmt: skip
    return {
        **patient, "creatinine": creatinine, "creatinine_unit": unit,
        "egfr_stated": None, "renal_normal_stated": None,
        "drugs": [_drug(ingredient, rng, rule_base, resolver)],
    }  # fmt: skip


def _unitless_value(rng, base, config, rule_base, resolver) -> dict:
    ingredient = rng.choice(_renal_ingredients(rule_base, resolver))
    return {
        **_random_patient(base, rng), **_renal_values(rng, None),
        "lab": [lab.model_copy(update={"unit": None}) for lab in base.lab],
        "drugs": [_drug(ingredient, rng, rule_base, resolver)],
    }  # fmt: skip


def _measure_mismatch(rng, base, config, rule_base, resolver) -> dict:
    patient = _random_patient(base, rng)
    if rng.random() < 0.5:
        # KÜB CrCl ister, notta yalnız eGFR yazılı
        # Why: yazılı eGFR 15-90 ve aşağıdaki bant orta noktaları tezde belirtilmemiş, üretici ayarı
        ingredient = rng.choice(
            _renal_ingredients(rule_base, resolver, RenalMeasure.CRCL)
        )
        return {
            **patient, "creatinine": None, "creatinine_unit": None,
            "egfr_stated": float(rng.randint(15, 90)), "renal_normal_stated": None,
            "drugs": [_drug(ingredient, rng, rule_base, resolver)],
        }  # fmt: skip
    # yazılı eGFR, kreatininden hesaplanandan başka KÜB bandında (K59-8: hesaplanan esas)
    ingredient = rng.choice(_renal_ingredients(rule_base, resolver, RenalMeasure.GFR))
    thresholds = _thresholds(rule_base, ingredient)
    renal = _renal_values(rng, "mg/dL")
    computed = ckd_epi_2021(renal["creatinine"], patient["age"], patient["sex"])
    other = rng.choice(
        [r for r in range(len(thresholds) + 1) if r != bisect.bisect_right(thresholds, computed)]
    )  # fmt: skip
    if other == 0:
        stated = thresholds[0] / 2
    elif other == len(thresholds):
        stated = thresholds[-1] * 1.5
    else:
        stated = (thresholds[other - 1] + thresholds[other]) / 2
    return {
        **patient, **renal, "egfr_stated": float(round(stated)),
        "drugs": [_drug(ingredient, rng, rule_base, resolver)],
    }  # fmt: skip


def _missing_weight(rng, base, config, rule_base, resolver) -> dict:
    low, high = WEIGHT_ENDPOINTS
    unit = rng.choice(("mg/dL", "µmol/L"))
    for _ in range(50):
        ingredient = rng.choice(
            _renal_ingredients(rule_base, resolver, RenalMeasure.CRCL)
        )
        threshold = rng.choice(_thresholds(rule_base, ingredient))
        # Kilo bilinmeyince CrCl aralığı eşiği keser
        patient, creatinine = _creatinine_where(
            rng, base, unit,
            lambda scr, age, sex, threshold=threshold: cockcroft_gault(scr, age, low, sex) < threshold <= cockcroft_gault(scr, age, high, sex),
        )  # fmt: skip
        updates = {
            **patient, "creatinine": creatinine, "creatinine_unit": unit,
            "egfr_stated": None, "renal_normal_stated": None, "weight_kg": None,
            "drugs": [_drug(ingredient, rng, rule_base, resolver)],
        }  # fmt: skip
        # Why: kilonun karara etkisi doza da bağlıdır (DOSE_LIMIT bandı); aracın kendisi sorulur
        findings = run_checks(base.model_copy(update=updates), rule_base).findings
        if any("weight_kg" in f.missing_fields for f in findings):
            return updates
    raise ValueError("kilonun karara etki ettiği vaka bulunamadı")


def _interacting_pair(rng, base, config, rule_base, resolver) -> dict:
    pool = ng.generator_ingredients(rule_base, resolver)
    pairs = sorted(
        {
            tuple(sorted((a, i.partner)))
            for a in pool
            for i in rule_base.kub_rule(a).interactions
            if i.partner in pool
        }
    )
    return {"drugs": [_drug(i, rng, rule_base, resolver) for i in rng.choice(pairs)]}


def _lab_near_threshold(rng, base, config, rule_base, resolver) -> dict:
    tests = {t.code: t for t in rule_base.ozarda.tests}
    options = [
        (i, k) for i in ng.generator_ingredients(rule_base, resolver) for k in rule_base.kub_rule(i).lab
        if k.measure in tests and k.lower is not None
    ]  # fmt: skip
    ingredient, rule = rng.choice(options)
    test, sex = tests[rule.measure], rng.choice(("K", "E"))
    ageless = [r for r in test.ranges if r.age is None]
    uln = (
        next(r for r in ageless if r.sex == sex)
        if any(r.sex == sex for r in ageless)
        else None
    )
    uln = (uln or next(r for r in ageless if r.sex == "E+K")).upper
    threshold = rule.lower * uln if rule.uln_multiple else rule.lower
    # Why: yazım çözünürlüğü okuma üreticisiyle aynı (ÜSN ≥ 30: tam sayı, ≥ 3: 1, altı: 2 ondalık)
    decimals = 0 if uln >= 30 else 1 if uln >= 3 else 2
    step = 10**-decimals
    at = round(
        math.ceil(round(threshold / step, 9)) * step, decimals
    )  # eşiği ya da üstünü sağlayan ilk değer
    value = rng.choice((round(at - step, decimals), at, round(at + step, decimals)))
    unit = normalize_unit(test.unit) if rng.random() < 0.7 else None
    return {
        **_patient(base, base.age or rng.randint(18, 90), sex),
        "lab": [LabResult(test=test.code, value=value, unit=unit)],
        "drugs": [_drug(ingredient, rng, rule_base, resolver)],
    }  # fmt: skip


def _pregnancy_unstated(rng, base, config, rule_base, resolver) -> dict:
    ingredient = rng.choice(
        sorted(
            i
            for i in ng.generator_ingredients(rule_base, resolver)
            if rule_base.kub_rule(i).pregnancy
        )
    )
    # Why: yaş < 18 çocuk hasta kapsam dışıdır (K49); gebelik aralığının erişkin kısmı alınır
    age = rng.randint(
        max(PREGNANCY_AGE_RANGE[0], int(AGE_ENDPOINTS[0])), PREGNANCY_AGE_RANGE[1]
    )
    return {
        **_patient(base, age, "K"), "pregnancy": None, "pregnancy_weeks": None,
        "drugs": [_drug(ingredient, rng, rule_base, resolver)],
    }  # fmt: skip


def _intermediate_susceptibility(rng, base, config, rule_base, resolver) -> dict:
    ingredients = ng.generator_ingredients(rule_base, resolver)
    rng.shuffle(ingredients)
    for ingredient in ingredients:
        try:
            drug = _drug(ingredient, rng, rule_base, resolver)
        except ValueError:  # Why: yalnız kombinasyon ürünü olan etken atlanır
            continue
        atc = resolver.resolve(drug).atc or ""
        mapping = next(
            (m for m in rule_base.eucast_name_mapping.mapping if m.atc == atc), None
        )
        if atc.startswith("J01") and mapping:
            break
    else:
        raise ValueError("KÜB etkenlerinde EUCAST eşlemesi olan antibiyotik yok")
    organisms = [
        e.organism for e in rule_base.expected_resistance.organisms
        if not any(atc.startswith(c) for a in e.agents for c in a.atc)
    ]  # fmt: skip
    culture = CultureResult(
        organism=rng.choice(organisms), specimen=rng.choice(_SPECIMENS),
        antibiogram=[AntibiogramResult(antibiotic=mapping.eucast_name, result="I", mic=None)],
    )  # fmt: skip
    return {"culture": [culture], "drugs": [drug]}


_BUILDERS: dict[HardCaseType, Callable[..., dict]] = {
    HardCaseType.POLYPHARMACY: _polypharmacy,
    HardCaseType.EGFR_NEAR_THRESHOLD: _egfr_near_threshold,
    HardCaseType.UNITLESS_VALUE: _unitless_value,
    HardCaseType.MEASURE_MISMATCH: _measure_mismatch,
    HardCaseType.MISSING_WEIGHT: _missing_weight,
    HardCaseType.INTERACTING_PAIR: _interacting_pair,
    HardCaseType.LAB_NEAR_THRESHOLD: _lab_near_threshold,
    HardCaseType.PREGNANCY_UNSTATED: _pregnancy_unstated,
    HardCaseType.INTERMEDIATE_SUSCEPTIBILITY: _intermediate_susceptibility,
}


def _matched_diagnosis(
    rng: random.Random,
    drugs: list[DrugReading],
    rule_base: RuleBase,
    resolver: IdentityResolver,
) -> dict:
    """K105: ilaçlardan birinin ATC'sini kapsayan EK-4/D tanısı (note_generator._matching_row ile aynı seçim); yoksa {}."""
    star_icd = [i for n in rule_base.ek4d.nodes if n.star for i in n.icd]
    rows = [r for r in rule_base.ek4d.rows if r.icd and "*" not in r.name]
    atcs = [a for d in drugs if (a := resolver.resolve(d).atc)]
    rng.shuffle(atcs)
    for atc in atcs:
        specs = ng.ek4d_atc_icd_specs(atc, rule_base)
        rng.shuffle(specs)
        for spec in specs:
            covered = [
                r for r in rows if icd_covers(spec, r.icd)
                and not any(icd_covers(i, r.icd) for i in star_icd)
            ]  # fmt: skip
            if covered:
                row = rng.choice(covered)
                return {"diagnosis": [row.name], "diagnosis_icd10": [row.icd]}
    return {}


def _style(reading: Reading, rng: random.Random):
    """Birimsiz biçim yalnız hiçbir değerin birimi yoksa (P13); kreatinini birimsiz vaka bunu seçer."""
    unitless = reading.creatinine_unit is None and all(
        l.unit is None for l in reading.lab
    )
    if unitless and reading.creatinine is not None:
        return ng.NoteStyle.UNITLESS
    choices = [ng.NoteStyle.PLAIN, ng.NoteStyle.TABLE]
    return rng.choice([*choices, ng.NoteStyle.UNITLESS] if unitless else choices)


def generate_hard_case(
    seed: int, kind: HardCaseType, config: ng.GeneratorConfig, rule_base: RuleBase
) -> ng.Case:
    """Aynı (seed, kind, config) → aynı vaka; altın okuma Reading şemasından geçer."""
    rng = random.Random(f"{kind.value}:{seed}")
    base = ng.generate_case(seed, config, rule_base).true_reading
    resolver = IdentityResolver(rule_base)
    updates = _BUILDERS[kind](rng, base, config, rule_base, resolver)
    if kind is not HardCaseType.POLYPHARMACY:
        updates = {**_ISOLATED, **updates}
    if (
        rng.random() < config.diagnosis_match_share
    ):  # drugs değişti: tanı yeniden seçilir
        updates = {
            **updates,
            **_matched_diagnosis(rng, updates["drugs"], rule_base, resolver),
        }
    reading = Reading.model_validate(base.model_copy(update=updates).model_dump())
    return ng.make_case(
        ng.render_note(reading, _style(reading, rng), rng), reading, kind
    )
