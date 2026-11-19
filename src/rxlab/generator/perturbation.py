"""Ek yazımlar (Kart 1.8.d, K104): aynı vaka başka yazılmış, doğrulayıcı kararı aynı kalmalı.

Her ek yazımın altın okuması o metinde yazanı yansıtır. Kararı değişen ek yazım atılır
(değişmezlik (a) denetimi), bu yüzden istenenden az dönebilir.
"""

import random
from enum import StrEnum

from rxlab.contracts.reading import DrugReading, LabResult, Reading
from rxlab.generator.note_generator import (
    Case,
    GeneratorConfig,
    NoteStyle,
    make_case,
    render_note,
)
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import decide


class VariantKind(StrEnum):
    DRUG_NAME = "DRUG_NAME"  # eşdeğer ilaç adı
    FORMAT = "FORMAT"  # başka NoteStyle
    ABBREVIATION = "ABBREVIATION"  # doz/tanı kısaltması
    TYPO = "TYPO"  # alan değeri taşımayan sözcükte yazım hatası


# Aynı tanıyı gösteren yazımlar; yalnız altın diagnosis metni bu kümelerden biriyle eşleşirse değişir
_DIAGNOSIS_SYNONYMS = (
    ("Tip 2 DM", "DM", "Diabetes mellitus tip 2"), ("HT", "Hipertansiyon"),
    ("KBY", "Kronik böbrek yetmezliği"), ("KKY", "Kalp yetmezliği"), ("AF", "Atrial fibrilasyon"),
)  # fmt: skip
# Alan adı sözcükleri (değer değil); "kreatin" pilot gerçek gürültüsüdür (sonuc.md §2)
_TYPOS = (("Kreatinin", "kreatin"), ("Tetkik:", "Tetkk:"), ("Branş:", "Brans:"),
          ("Reçete tarihi:", "Recete tarihi:"), ("Alerji", "Alerjı"))  # fmt: skip

_DEFAULT_CONFIG = GeneratorConfig()


def _style_of(note_text: str) -> NoteStyle:
    # Why: Case biçimi saklamaz; render_note çıktısından geri okunur (TABLE satırlı, PLAIN nokta ile biter)
    if "\n" in note_text:
        return NoteStyle.TABLE
    return NoteStyle.PLAIN if note_text.endswith(".") else NoteStyle.UNITLESS


def _drug_part(note_text: str) -> str:
    """Rp/ kısmı; ondalık ayracı farkı yazım değişikliği sayılmaz."""
    return note_text[note_text.find("Rp/") :].replace(",", ".")


def _equivalent_name(
    drug: DrugReading,
    resolver: IdentityResolver,
    rule_base: RuleBase,
    rng: random.Random,
) -> str | None:
    """Aynı etken, ATC ve (varsa) tablet gücüyle çözülen başka ürün ya da etken adı; yoksa None."""
    own = resolver.resolve(drug)
    if len(own.ingredients) != 1:
        return None
    (ingredient,) = own.ingredients
    names = {
        p.name_normalized for p in rule_base.drug_identity_raw.products
        if len(p.name_normalized) >= 3
        and (drug.dose_mg is None or p.strength_mg == drug.dose_mg)
    } | {ingredient}  # fmt: skip
    names.discard(drug.name.casefold())
    pool = sorted(names)
    rng.shuffle(pool)
    for name in pool[:12]:
        shown = rng.choice((str.title, str.upper))(name)
        new = drug.model_copy(update={"name": shown})
        r = resolver.resolve(new)
        if r.ingredients == own.ingredients and r.atc == own.atc:
            return shown
    return None


def _updated(reading: Reading, **update) -> Reading:
    return Reading.model_validate(reading.model_copy(update=update).model_dump())


def make_variant(
    case: Case,
    kind: VariantKind,
    rng: random.Random,
    rule_base: RuleBase,
    resolver: IdentityResolver | None = None,
    config: GeneratorConfig = _DEFAULT_CONFIG,
) -> Case | None:
    """Tek ek yazım; bu vakada uygulanamazsa None (FORMAT'ta dışlanmamış başka stil yoksa da).
    Karar denetimi çağıranındır."""
    resolver = resolver or IdentityResolver(rule_base)
    reading, style = case.gold_reading, _style_of(case.note_text)
    if kind is VariantKind.DRUG_NAME and reading.drugs:
        i = rng.randrange(len(reading.drugs))
        name = _equivalent_name(reading.drugs[i], resolver, rule_base, rng)
        if name is None:
            return None
        drugs = list(reading.drugs)
        drugs[i] = drugs[i].model_copy(update={"name": name})
        reading = _updated(reading, drugs=drugs)
    elif kind is VariantKind.FORMAT:
        # Why: birimsiz değerler mg/dL ölçeğinde okunur; µmol/L değer çevrilmeden birimsiz yazılamaz
        micromolar = reading.creatinine_unit == "µmol/L"
        others = [
            s
            for s in NoteStyle
            if s is not style
            and s not in config.excluded_styles
            and not (micromolar and s is NoteStyle.UNITLESS)
        ]
        if not others:
            return None
        style = rng.choice(others)
        if (
            style is NoteStyle.UNITLESS
        ):  # birimsiz biçim birim yazmaz; altın da yazanı yansıtır
            labs = [
                LabResult(test=x.test, value=x.value, unit=None) for x in reading.lab
            ]
            reading = _updated(reading, creatinine_unit=None, lab=labs)
    elif kind is VariantKind.ABBREVIATION:
        group = next(
            (g for g in _DIAGNOSIS_SYNONYMS if set(reading.diagnosis) & set(g)), None
        )
        if group and rng.random() < 0.5:
            diagnosis = [rng.choice([x for x in group if x != d]) if d in group else d
                         for d in reading.diagnosis]  # fmt: skip
            reading = _updated(reading, diagnosis=diagnosis)
        # öbür kısaltma türü ("2x1" ↔ "günde 2 kez"): ilaç satırı yazımı değişene kadar yeniden dök
        changed = reading != case.gold_reading
        for _ in range(8):
            text = render_note(reading, style, rng)
            if changed or _drug_part(text) != _drug_part(case.note_text):
                return make_case(text, reading, case.hard_case_type, case.true_icd10)
        return None
    text = render_note(reading, style, rng)
    if kind is VariantKind.TYPO:
        found = [(a, b) for a, b in _TYPOS if a in text]
        if not found:
            return None
        a, b = rng.choice(found)
        text = text.replace(a, b, 1)
    return make_case(text, reading, case.hard_case_type, case.true_icd10)


def _decision(reading: Reading, rule_base: RuleBase):
    d = decide(run_checks(reading, rule_base).findings)
    return d.label, d.missing


def variant_cases(
    case: Case,
    n: int,
    seed: int,
    rule_base: RuleBase,
    config: GeneratorConfig = _DEFAULT_CONFIG,
) -> list[Case]:
    """En çok n ek yazım; metni özgünden ve birbirinden farklı, kararı özgünle aynı.

    Tohum aynıysa çıktı aynıdır. Üretilemeyen kadarı eksik döner (tekrarla doldurulmaz)."""
    rng, resolver = random.Random(seed), IdentityResolver(rule_base)
    expected = _decision(case.gold_reading, rule_base)
    kinds, seen, out = list(VariantKind), {case.note_text}, []
    for _ in range(10 * n):
        if len(out) == n:
            break
        v = make_variant(case, rng.choice(kinds), rng, rule_base, resolver, config)
        if v is None or v.note_text in seen:
            continue
        seen.add(v.note_text)
        if _decision(v.gold_reading, rule_base) == expected:
            out.append(v)
    return out


def variant_notes(case: Case, n: int, seed: int, rule_base: RuleBase) -> list[str]:
    return [v.note_text for v in variant_cases(case, n, seed, rule_base)]
