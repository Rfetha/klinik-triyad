"""Not üreticisi: altın okuma çizer, onu Türkçe poliklinik notuna döker (Kart 1.8.a-b, K104).

Altın okuma notta yazanın alanlara dökülmüşüdür: altında olan her değer notta görünür,
`diagnosis_icd10` yalnız notta yazılı kodlardır (K127); vakanın gerçek kodları `Case.true_icd10`'dadır.
Yazım kalıpları `pilots/dergipark/sonuc.md` §2'den alınmıştır.
"""

import random
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from rxlab.contracts.reading import (
    AntibiogramResult,
    CultureResult,
    DrugReading,
    LabResult,
    Reading,
)
from rxlab.contracts.reading_schema import note_icd10_codes
from rxlab.generator.hard_case import HardCaseType
from rxlab.parsers.icd import icd_covers
from rxlab.text import normalize_name, normalize_unit
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.lab_engine import UMOL_DIVISOR, ckd_epi_2021
from rxlab.tools.rule_base import RuleBase


class NoteStyle(StrEnum):
    PLAIN = "PLAIN"  # düz cümleler
    TABLE = "TABLE"  # satır satır alan: değer; lab tablosu
    UNITLESS = "UNITLESS"  # birimsiz telegrafik kısaltma (P13)


@dataclass(frozen=True)
class GeneratorConfig:
    umol_share: float = 1 / 3  # kreatinin µmol/L yazılan vaka payı (P13)
    unitless_share: float = 1 / 3  # birimsiz kısaltma formatı payı (P13)
    no_kub_drug_share: float = (
        0.1  # KÜB kuralı olmayan ilaç payı (araç KURAL_EKSIK verir)
    )
    max_drugs: int = 4
    diagnosis_match_share: float = (
        0.8  # K105: EK-4/D'de ilacın ATC'sini kapsayan tanı payı
    )
    date_span_days: int = (
        90  # reçete tarihi: tabloların başlangıcından sonraki gün sayısı
    )
    # Why: K173 OOD şablonu; tezde belirtilmemiş
    excluded_styles: frozenset[NoteStyle] = frozenset()


def allowed_styles(
    options: Sequence[NoteStyle], config: GeneratorConfig
) -> list[NoteStyle]:
    """`options` içinden dışlanmayanlar (sırası korunur); hiçbiri kalmazsa ValueError."""
    allowed = [s for s in options if s not in config.excluded_styles]
    if not allowed:
        raise ValueError(f"tüm stiller dışlandı: {sorted(options)}")
    return allowed


@dataclass(frozen=True)
class Case:
    note_text: str
    gold_reading: Reading
    hard_case_type: HardCaseType | None
    # K127, K137: vakanın gerçek kodları; yalnız analiz için, etikete girmez
    true_icd10: list[str] | None = None

    @property
    def true_reading(self) -> Reading:
        """Altın okuma, tanı kodları vakanın gerçek kodları (K127; analiz için)."""
        if self.true_icd10 is None:
            return self.gold_reading
        return self.gold_reading.model_copy(update={"diagnosis_icd10": self.true_icd10})


def make_case(
    note_text: str,
    reading: Reading,
    hard_case_type: HardCaseType | None,
    true_icd10: list[str] | None = None,
) -> Case:
    """Altına yalnız not metninde yazılı kodlar girer (K127). Gerçek kodlar `true_icd10`, yoksa
    `reading`'inkidir; etikete girmez (K137)."""
    gold = reading.model_copy(update={"diagnosis_icd10": note_icd10_codes(note_text)})
    return Case(
        note_text,
        gold,
        hard_case_type,
        reading.diagnosis_icd10 if true_icd10 is None else true_icd10,
    )


# K58: poliklinikte sık 10 etken
_ORGANISMS = (
    "Escherichia coli", "Klebsiella pneumoniae", "Proteus mirabilis", "Enterococcus faecalis",
    "Pseudomonas aeruginosa", "Staphylococcus aureus", "Streptococcus pyogenes",
    "Streptococcus pneumoniae", "Haemophilus influenzae", "Moraxella catarrhalis",
)  # fmt: skip
_SPECIMENS = ("idrar", "balgam", "kan", "yara", "boğaz")
_ALLERGENS = (
    "penisilin",
    "sefalosporin",
    "aspirin",
    "ibuprofen",
    "lateks",
    "polen",
    "ev tozu",
)
# (ICD-10, notta yazılabilen adlar); kodlar rules/ek4d.json satırlarında vardır (testle sabit)
_COMMON_DIAGNOSES = (
    ("E11", ("Tip 2 DM", "DM", "Diabetes mellitus tip 2")), ("I10", ("HT", "Hipertansiyon")),
    ("J44", ("KOAH",)), ("J45", ("Astım",)), ("N18", ("KBY", "Kronik böbrek yetmezliği")),
    ("I50", ("KKY", "Kalp yetmezliği")), ("I48", ("AF", "Atrial fibrilasyon")), ("G40", ("Epilepsi",)),
)  # fmt: skip
# tool'un tanıdığı lab yazımları (rule_checks._TEST_CODE)
_LAB_ALIASES = {
    "K": ("K", "Potasyum"),
    "Na": ("Na", "Sodyum"),
    "ALT": ("ALT", "SGPT"),
    "AST": ("AST", "SGOT"),
}
# ek4e branş adlarından hasta uyumu: çocuk branşları yalnız yaş < 18, kadın doğum yalnız K
_CHILD_SPECIALTIES = frozenset(
    {"çocuk cerrahisi", "çocuk hastalıkları", "çocuk sağlığı ve hastalıkları"}
)
_OBGYN_SPECIALTY = "kadın hastalıkları ve doğum"
_NOISE = 0.15  # tek bir yazım hatası kalıbının uygulanma olasılığı


def _display_name(name_normalized: str, rng: random.Random) -> str:
    return rng.choice((str.title, str.upper))(name_normalized)


def _ingredients(rule_base: RuleBase, product) -> list[str]:
    # Why: ham etiket tutarsız olabilir (dapagliflozin ürünleri "Flurbiprofen" yazılı); onaylı düzeltme esastır (K60)
    corrected = rule_base.correction(product.barcode)
    return corrected.ingredients if corrected else product.ingredients


def _ingredient_products(ingredient: str, rule_base: RuleBase) -> list:
    """Adı ≥ 3 harf, etken alanında `ingredient` alt dizgisi geçen ürünler (ürün sırasıyla).

    Normalize edilmiş etken alanları ve etken başına sonuç `rule_base` örneğine önbelleklenir."""
    cache = rule_base.__dict__.setdefault("_generator_product_cache", ({}, []))
    by_ingredient, normalized = cache
    if not normalized:
        normalized.extend(
            (p, [normalize_name(i) for i in _ingredients(rule_base, p)])
            for p in rule_base.drug_identity_raw.products
            if len(p.name_normalized) >= 3
        )
    if ingredient not in by_ingredient:
        by_ingredient[ingredient] = [
            p for p, names in normalized if any(ingredient in n for n in names)
        ]
    return by_ingredient[ingredient]


def kub_drug_name(
    ingredient: str,
    rule_base: RuleBase,
    resolver: IdentityResolver,
    rng: random.Random,
) -> tuple[str, float | None] | None:
    """Etkenin bir ürününden (ad, tablet gücü mg); ad `resolver` ile aynı etkene çözülür.

    None: bu etken için çözülen ad bulunamadı (çağıran başka etken seçer)."""
    products = list(_ingredient_products(ingredient, rule_base))
    rng.shuffle(products)
    for p in products[:8]:
        name = _display_name(p.name_normalized, rng)
        if resolver.resolve(
            DrugReading(name=name, dose_mg=None, times_per_day=None)
        ).ingredients == (ingredient,):
            return name, p.strength_mg
    return None


# Why: K170-6 ad çözümlemesi belirsiz; reports/kimlik-belirsiz-k162.md
_AMBIGUOUS_NAME_INGREDIENTS = frozenset(
    {
        "atropin", "benzidamin", "budesonid", "fentanil", "flurbiprofen",
        "lidokain", "metotreksat", "metronidazol", "ornidazol", "salbutamol",
    }
)  # fmt: skip


def _has_solo_product(
    ingredient: str, rule_base: RuleBase, resolver: IdentityResolver
) -> bool:
    """Etkenin bir ürün adı resolver'da tam `(ingredient,)`'a çözülür mü (`kub_drug_name` ön koşulu).

    normalize_name harf boyutunu eşitler; `_display_name` seçimi sonucu değiştirmez."""
    return any(
        resolver.resolve(
            DrugReading(name=p.name_normalized, dose_mg=None, times_per_day=None)
        ).ingredients
        == (ingredient,)
        for p in _ingredient_products(ingredient, rule_base)
    )


def generator_ingredients(rule_base: RuleBase) -> list[str]:
    """Üretici etken havuzu (sıralı, yeni liste): K170-6 etkenleri ve tek etkene çözülen ürünü
    olmayanlar dışlanır. Tohumdan bağımsızdır; sonuç `rule_base` örneğine önbelleklenir."""
    pool = rule_base.__dict__.get("_generator_pool")
    if pool is None:
        resolver = IdentityResolver(rule_base)
        pool = tuple(
            i
            for i in sorted(rule_base.kub_ingredients() - _AMBIGUOUS_NAME_INGREDIENTS)
            if _has_solo_product(i, rule_base, resolver)
        )
        # Why: RuleBase donuk; rule_base.py __post_init__ da aynı yolla alan yazar
        object.__setattr__(rule_base, "_generator_pool", pool)
    return list(pool)


def _draw_drugs(
    rng: random.Random,
    config: GeneratorConfig,
    rule_base: RuleBase,
    resolver: IdentityResolver,
) -> list[tuple[DrugReading, str | None]]:
    """(ilaç, çözülen ATC); aynı etken iki kez yazılmaz (istemsiz mükerrer bulgu olmasın)."""
    weights = ([7, 7, 4, 2] + [1] * max(0, config.max_drugs - 4))[: config.max_drugs]
    count = rng.choices(range(1, config.max_drugs + 1), weights=weights)[0]
    ingredients = generator_ingredients(rule_base)
    all_products = rule_base.drug_identity_raw.products
    excluded = _AMBIGUOUS_NAME_INGREDIENTS & rule_base.kub_ingredients()
    drugs: list[tuple[DrugReading, str | None]] = []
    used: set[str] = set()
    while len(drugs) < count:
        if rng.random() < config.no_kub_drug_share:
            p = rng.choice(all_products)
            if len(p.name_normalized) < 3:
                continue
            drawn = _display_name(p.name_normalized, rng), p.strength_mg
        else:
            drawn = kub_drug_name(rng.choice(ingredients), rule_base, resolver, rng)
            if drawn is None:
                continue
        name, strength = drawn
        times = rng.choices((1, 2, 3, 4, None), weights=[4, 5, 3, 1, 1])[0]
        drug = DrugReading(name=name, dose_mg=strength, times_per_day=times)
        resolution = resolver.resolve(drug)
        if excluded & set(resolution.ingredients):
            continue
        keys = set(resolution.ingredients) or {normalize_name(name)}
        if keys & used:
            continue
        used |= keys
        drugs.append((drug, resolution.atc))
    return drugs


def _star_icd(rule_base: RuleBase) -> list[str]:
    return [i for n in rule_base.ek4d.nodes if n.star for i in n.icd]


def ek4d_atc_icd_specs(atc: str, rule_base: RuleBase) -> list[str]:
    """İlacın ATC'sini kapsayan EK-4/D yapraklarının ICD kuralları (rule_checks.ek4d_findings ile aynı seçim).

    K48: (*) yaprak ve birleşim düğümü ("Yalnızca bu hastalıkların...") atlanır."""
    nodes = {n.no: n for n in rule_base.ek4d.nodes}
    specs: list[str] = []
    for link in rule_base.ek4d_atc.links:
        leaf = nodes.get(link.no)
        if leaf is None or leaf.star or not any(atc.startswith(o) for o in link.atc):
            continue
        disease = nodes.get(leaf.disease) if leaf.disease else None
        if disease is None or normalize_name(disease.name).startswith(
            "yalnizca bu hastaliklarin"
        ):
            continue
        specs += leaf.icd or disease.icd
    return specs


def _matching_row(atc: str, rule_base: RuleBase, rng: random.Random):
    """İlacın EK-4/D yaprağının kapsadığı bir tanı satırı; yoksa None (K105)."""
    specs = ek4d_atc_icd_specs(atc, rule_base)
    rng.shuffle(specs)
    star_icd = _star_icd(rule_base)
    rows = [r for r in rule_base.ek4d.rows if r.icd and "*" not in r.name]
    for spec in specs:
        covered = [
            r for r in rows if icd_covers(spec, r.icd)
            and not any(icd_covers(i, r.icd) for i in star_icd)
        ]  # fmt: skip
        if covered:
            return rng.choice(covered)
    return None


def _draw_diagnoses(
    rng: random.Random, rule_base: RuleBase, matched=None
) -> tuple[list[str], list[str]]:
    # K48: (*) işaretli EK-4/D düğümünün ICD'sini kapsayan tanı kullanılmaz (endikasyon verisi yok)
    star_icd = _star_icd(rule_base)
    rows = [r for r in rule_base.ek4d.rows if r.icd and "*" not in r.name]
    texts, codes = ([], []) if matched is None else ([matched.name], [matched.icd])
    for _ in range(rng.choices((1, 2, 3), weights=[5, 4, 1])[0] - len(codes)):
        if rng.random() < 0.6:
            code, names = rng.choice(_COMMON_DIAGNOSES)
            text = rng.choice(names)
        else:
            row = rng.choice(rows)
            code, text = row.icd, row.name
        if code not in codes and not any(icd_covers(i, code) for i in star_icd):
            codes.append(code)
            texts.append(text)
    return texts, codes


def _date_window(rule_base: RuleBase) -> tuple[date, date | None]:
    metas = [
        *rule_base.table_metas(), rule_base.eucast.meta, rule_base.eucast_name_mapping.meta,
        rule_base.spectrum.meta, rule_base.expected_resistance.meta,
    ]  # fmt: skip
    ends = [m.valid_until for m in metas if m.valid_until]
    return max(m.rule_version_date for m in metas), min(ends) if ends else None


def _draw_labs(
    rng: random.Random, rule_base: RuleBase, sex: str | None, with_unit: bool
) -> list[LabResult]:
    usable = []
    for test in rule_base.ozarda.tests:
        ranges = [
            r for r in test.ranges if r.age is None and r.sex == (sex or "E+K")
        ] or [r for r in test.ranges if r.age is None and r.sex == "E+K"]
        if test.code != "CRE" and ranges:
            usable.append((test, ranges[0]))
    labs = []
    for test, r in rng.sample(usable, rng.choice((0, 1, 2, 2, 3, 4))):
        width = r.upper - r.lower
        value = rng.uniform(r.lower, r.upper)
        kind = rng.random()
        if kind < 0.15 and r.lower - 0.4 * width > 0:
            value = r.lower - rng.uniform(0.05, 0.4) * width
        elif kind > 0.85:
            value = r.upper + rng.uniform(0.05, 0.6) * width
        unit = normalize_unit(test.unit)
        if test.code in ("K", "Na") and rng.random() < 0.25:
            unit = "mEq/L"
        labs.append(LabResult(
            test=rng.choice(_LAB_ALIASES.get(test.code, (test.code,))),
            value=round(value, 0 if r.upper >= 30 else 1 if r.upper >= 3 else 2),
            unit=unit if with_unit else None,
        ))  # fmt: skip
    return labs


def _draw_culture(rng: random.Random, rule_base: RuleBase) -> list[CultureResult]:
    names = [
        n for m in rule_base.eucast_name_mapping.mapping if m.atc and m.atc.startswith("J01")
        for n in (m.eucast_name, *(m.ilaclardb_ingredients if m.status == "single_ingredient" else ()))
    ]  # fmt: skip
    culture = []
    for organism in rng.sample(_ORGANISMS, rng.choice((1, 1, 2))):
        antibiogram = []
        for antibiotic in rng.sample(names, rng.randint(2, 4)):
            if rng.random() < 0.5:
                antibiogram.append(AntibiogramResult(
                    antibiotic=antibiotic, result=rng.choices("SIR", weights=[10, 3, 7])[0], mic=None))  # fmt: skip
            else:
                antibiogram.append(AntibiogramResult(antibiotic=antibiotic, result=None, mic=2.0 ** rng.randint(-4, 8)))  # fmt: skip
        short = f"{organism[0]}. {organism.split()[1]}"
        culture.append(CultureResult(
            organism=rng.choice((organism, short)), specimen=rng.choice((*_SPECIMENS, None)),
            antibiogram=antibiogram,
        ))  # fmt: skip
    return culture


def _draw_reading(
    rng: random.Random, config: GeneratorConfig, rule_base: RuleBase
) -> tuple[Reading, NoteStyle]:
    # Why: biçim ve kreatinin birimi birlikte çekilir: birimsiz formatta birim yoktur ve değer mg/dL ölçeğindedir
    kind = rng.random()
    if kind < config.umol_share:
        unit = "µmol/L"
        style = rng.choice(allowed_styles((NoteStyle.PLAIN, NoteStyle.TABLE), config))
    elif kind < config.umol_share + config.unitless_share:
        unit, (style,) = None, allowed_styles((NoteStyle.UNITLESS,), config)
    else:
        unit = "mg/dL"
        style = rng.choice(allowed_styles((NoteStyle.PLAIN, NoteStyle.TABLE), config))

    age = rng.randint(18, 90) if rng.random() < 0.9 else None
    sex = rng.choice(("K", "E")) if rng.random() < 0.92 else None
    weight = float(rng.randint(45, 120)) if rng.random() < 0.45 else None
    pregnancy = weeks = None
    if sex == "K" and age is not None and age <= 45 and rng.random() < 0.5:
        pregnancy = rng.random() < 0.4
        weeks = rng.randint(4, 40) if pregnancy and rng.random() < 0.7 else None
    allergies = rng.sample(_ALLERGENS, rng.choice((1, 2))) if rng.random() < 0.3 else []

    creatinine = egfr = None
    if rng.random() < 0.88:
        mg_dl = round(rng.uniform(0.6, 4.0), 2)
        creatinine = float(round(mg_dl * UMOL_DIVISOR)) if unit == "µmol/L" else mg_dl
    if rng.random() < 0.25:
        if creatinine is None:
            egfr = float(rng.randint(5, 120))
        elif age is not None and sex is not None:
            # Why: normal vakada yazılı eGFR kreatininle çelişmez; çelişki MEASURE_MISMATCH zor vakasındadır (4.2)
            mg_dl = creatinine / UMOL_DIVISOR if unit == "µmol/L" else creatinine
            egfr = float(round(ckd_epi_2021(mg_dl, age, sex)))
    renal_normal = (
        True if creatinine is None and egfr is None and rng.random() < 0.35 else None
    )

    resolver = IdentityResolver(rule_base)
    drugs = _draw_drugs(rng, config, rule_base, resolver)
    matched = None
    if rng.random() < config.diagnosis_match_share:
        atcs = [atc for _, atc in drugs if atc]
        rng.shuffle(atcs)
        matched = next(
            (r for a in atcs if (r := _matching_row(a, rule_base, rng))), None
        )
    diagnosis, icd10 = _draw_diagnoses(rng, rule_base, matched)
    culture = _draw_culture(rng, rule_base) if rng.random() < 0.22 else None
    specialties = sorted(
        {
            s for r in rule_base.ek4e.rows for s in r.specialties
            if (age is not None and age < 18 or s not in _CHILD_SPECIALTIES)
            and (sex == "K" or s != _OBGYN_SPECIALTY)
        }
    )  # fmt: skip
    prescription_date = None
    if rng.random() < 0.9:
        start, end = _date_window(rule_base)
        last = start + timedelta(days=config.date_span_days)
        prescription_date = start + timedelta(
            days=rng.randint(0, ((min(last, end) if end else last) - start).days)
        )

    reading = Reading(
        age=age, sex=sex, weight_kg=weight, pregnancy=pregnancy, allergies=allergies,
        creatinine=creatinine, creatinine_unit=unit if creatinine is not None else None, egfr_stated=egfr,
        lab=_draw_labs(rng, rule_base, sex, unit is not None), culture=culture,
        diagnosis=diagnosis, diagnosis_icd10=icd10, drugs=[d for d, _ in drugs],
        physician_specialty=rng.choice(specialties) if rng.random() < 0.7 else None,
        prescription_date=prescription_date, pregnancy_weeks=weeks, renal_normal_stated=renal_normal,
    )  # fmt: skip
    return reading, style


def generate_case(seed: int, config: GeneratorConfig, rule_base: RuleBase) -> Case:
    rng = random.Random(seed)
    reading, style = _draw_reading(rng, config, rule_base)
    return make_case(render_note(reading, style, rng), reading, None)


# --- metne dökme: yalnız Reading, stil ve rng'ye bağlı ----------------------------------------


def _join(items: list[str], separator: str) -> str:
    # Why: öğenin kendisinde ayraç geçerse (ör. "Sülfametoksazol, trimetoprim") listeden çıkarılamaz; " | " kullanılır
    return (" | " if any(separator in i for i in items) else separator).join(items)


def _num(value: float, rng: random.Random) -> str:
    text = f"{value:g}"
    return text if rng.random() < 0.15 else text.replace(".", ",")


def _drug_text(drug: DrugReading, rng: random.Random) -> str:
    name, dose, times = drug.name, drug.dose_mg, drug.times_per_day
    if dose is not None and times is not None:
        forms = [f"{name} {_num(dose, rng)} {times}x1", f"{name} {_num(dose, rng)} mg {times}x1",
                 f"{name} {_num(dose, rng)} mg günde {times} kez"]  # fmt: skip
        if dose >= 500:
            gram = _num(dose / 1000, rng)
            forms += [f"{name} {times}X{gram} gr", f"{name} {times}*{gram} gr/gün"]
        return rng.choice(forms)
    if dose is not None:
        return f"{name} {_num(dose, rng)} mg"
    return f"{name} {times}x1" if times is not None else name


def _demographics(r: Reading, style: NoteStyle, rng: random.Random) -> list[str]:
    weight = None if r.weight_kg is None else f"{_num(r.weight_kg, rng)} kg"
    if style is NoteStyle.TABLE:
        rows = [("Yaş", r.age), ("Cinsiyet", r.sex), ("Kilo", weight)]
        return [f"{k}: {v}" for k, v in rows if v is not None]
    if style is NoteStyle.UNITLESS:
        parts = [
            f"{r.age}Y" if r.age is not None else None,
            r.sex,
            weight.replace(" ", "") if weight else None,
        ]
        return [" ".join(p for p in parts if p) or "hasta"]
    word = {"K": "kadın", "E": "erkek"}.get(r.sex or "")
    who = " ".join(
        p
        for p in (f"{r.age} yaşında" if r.age is not None else None, word, "hasta")
        if p
    )
    return [f"{who}, {weight}" if weight else who]


def _pregnancy(r: Reading, style: NoteStyle) -> list[str]:
    if r.pregnancy is None:
        return []
    weeks = f"{r.pregnancy_weeks}. hafta" if r.pregnancy_weeks is not None else None
    if style is NoteStyle.TABLE:
        return [
            f"Gebelik: {'var' if r.pregnancy else 'yok'}"
            + (f" ({weeks})" if weeks else "")
        ]
    if not r.pregnancy:
        return ["gebelik yok" if style is NoteStyle.UNITLESS else "Gebelik yok"]
    return [
        f"{'gebe' if style is NoteStyle.UNITLESS else 'Gebe'}{', ' + weeks if weeks else ''}"
    ]


def _renal(r: Reading, style: NoteStyle, rng: random.Random) -> list[str]:
    out = []
    sep = ": " if style is NoteStyle.TABLE else " "
    if r.creatinine is not None:
        label = (
            "kre"
            if style is NoteStyle.UNITLESS
            else ("kreatin" if rng.random() < _NOISE else "Kreatinin")
        )
        unit = (
            f" {rng.choice((r.creatinine_unit, r.creatinine_unit.replace('dL', 'dl')))}"
            if r.creatinine_unit
            else ""
        )
        out.append(f"{label}{sep}{_num(r.creatinine, rng)}{unit}")
    if r.egfr_stated is not None:
        label = "egfr" if style is NoteStyle.UNITLESS else rng.choice(("eGFR", "GFR"))
        unit = (
            ""
            if style is NoteStyle.UNITLESS
            else " " + ("ml/sn" if rng.random() < _NOISE else "mL/dk")
        )
        out.append(f"{label}{sep}{_num(r.egfr_stated, rng)}{unit}")
    if r.renal_normal_stated:
        out.append(
            "Böbrek fonksiyonları: normal"
            if style is NoteStyle.TABLE
            else "Böbrek fonksiyonları normal"
        )
    return out


def _labs(r: Reading, style: NoteStyle, rng: random.Random) -> list[str]:
    cells = [(lab.test, _num(lab.value, rng), lab.unit) for lab in r.lab]
    if not cells:
        return []
    if style is NoteStyle.TABLE:
        rows = [f"{t} | {v} | {u or ''}".rstrip() for t, v, u in cells]
        return ["Tetkik | Değer | Birim\n" + "\n".join(rows)]
    body = ", ".join(f"{t} {v}" + (f" {u}" if u else "") for t, v, u in cells)
    return [body if style is NoteStyle.UNITLESS else f"Tetkik: {body}"]


def _culture(r: Reading, style: NoteStyle, rng: random.Random) -> list[str]:
    out = []
    for k in r.culture or []:
        results = [
            f"{a.antibiotic} {a.result if a.result else 'MIC ' + _num(a.mic, rng)}" for a in k.antibiogram
        ]  # fmt: skip
        head = "kültür" if style is NoteStyle.UNITLESS else "Kültür"
        specimen = f" ({k.specimen})" if k.specimen else ""
        out.append(f"{head}{specimen}: {k.organism}; " + _join(results, ", "))
    return out


def render_note(reading: Reading, style: NoteStyle, rng: random.Random) -> str:
    """Okumayı Türkçe nota döker; yazım gürültüsü rng'den gelir, altın okumayı değiştirmez.

    Okumadaki her değer metinde görünür, None alan görünmez; birim yalnız okumada varsa yazılır.
    Aynı (okuma, stil, rng durumu) → aynı metin.
    """
    unitless, table = style is NoteStyle.UNITLESS, style is NoteStyle.TABLE
    chunks = _demographics(reading, style, rng) + _pregnancy(reading, style)
    if reading.allergies:
        chunks.append(
            f"{'alerji' if unitless else 'Alerji'}{': ' if not unitless else ' '}{_join(reading.allergies, ', ')}"
        )
    elif rng.random() < 0.4:
        chunks.append(
            "alerji yok"
            if unitless
            else "Alerji: yok"
            if table
            else "Bilinen alerjisi yok"
        )
    if reading.diagnosis:
        chunks.append(
            f"{'tanı' if unitless else 'Tanı'}: "
            + _join(reading.diagnosis, ", " if not table else "; ")
        )
    chunks += (
        _renal(reading, style, rng)
        + _labs(reading, style, rng)
        + _culture(reading, style, rng)
    )
    if reading.physician_specialty:
        chunks.append(
            f"{'branş' if unitless else 'Branş'}: {reading.physician_specialty}"
        )
    if reading.prescription_date:
        d = reading.prescription_date
        chunks.append(
            f"Reçete tarihi: {rng.choice((d.strftime('%d.%m.%Y'), d.isoformat()))}"
        )
    drugs = [_drug_text(d, rng) for d in reading.drugs]
    if drugs:
        chunks += (
            [f"Rp/ {d}" for d in drugs] if table else ["Rp/ " + _join(drugs, ", ")]
        )
    return (
        "\n".join(chunks)
        if table
        else ("; " if unitless else ". ").join(chunks) + ("" if unitless else ".")
    )
