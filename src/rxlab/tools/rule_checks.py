"""Kural motoru: KÜB bantları, lab, mükerrer, etkileşim, gebelik, alerji, EK-4/D, EK-4/E.

Her işlev bulgu listesi döner; karar vermez (K26). Eksik alan taraması `tools.sweep` ile.
Bölümler: ortak, böbrek (3.5), lab (3.5), T1 (EK-4/D), T3 (mükerrer, etkileşim, gebelik, alerji, EK-4/E).
"""

import difflib
import operator
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations
from math import inf, nextafter

from rxlab.contracts.drug_class_ingredients import DrugClass
from rxlab.contracts.ek4e import Ek4eRow
from rxlab.contracts.enums import CheckType, FindingAction, RenalMeasure
from rxlab.contracts.kub import Band
from rxlab.contracts.ozarda import OzardaTest
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Conflict, Finding, LabFlag
from rxlab.parsers.icd import icd_covers
from rxlab.text import (
    normalize_class_key,
    normalize_icd10,
    normalize_name,
    normalize_unit,
)
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import RenalRanges
from rxlab.tools.lab_engine import creatinine_mg_dl
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.sweep import AGE_ENDPOINTS, PREGNANCY_AGE_RANGE, action_set

Endpoints = tuple[float, float]

# --- ortak ---------------------------------------------------------------------------


def _finding(check, drugs, rule, source, actions, missing=(), value=None) -> Finding:
    return Finding(
        check=check, drugs=list(drugs), rule=rule, source=source,
        action_set=list(actions), missing_fields=list(missing), value=value,
    )  # fmt: skip


def _point_action(
    bands: Sequence[Band], normal_max: float | None, x: float, dose: float
) -> FindingAction:
    """x ölçü değerindeki eylem. Bant [alt, ust); bantların dışı NO_ISSUE, normal_max_mg_per_day aşımı DOSE_LIMIT (D8, K59-10)."""
    matched = [
        b for b in bands
        if (b.lower is None or x >= b.lower) and (b.upper is None or x < b.upper)
    ]  # fmt: skip
    if not matched:
        overshoot = normal_max is not None and dose > normal_max
        return FindingAction.DOSE_LIMIT if overshoot else FindingAction.NO_ISSUE
    # Why: örtüşen bantta en ağır eylem alınır (FindingAction sırası ağırdan hafife)
    return min(
        (
            FindingAction.NO_ISSUE
            if b.action is FindingAction.DOSE_LIMIT and dose <= b.max_mg_per_day
            else b.action
            for b in matched
        ),
        key=list(FindingAction).index,
    )


def _set(
    bands: Sequence[Band],
    normal_max: float | None,
    candidate_points: Sequence[float],
    doz: Endpoints,
    missing_names: Mapping[str, Sequence[str]],
) -> tuple[list[FindingAction], list[str]]:
    """Ölçü noktaları × günlük doz uçlarının eylem kümesi (sweep.eylem_kumesi) ve eksik Okuma alanları.

    eksik_adlari: "olcu" ve "doz" eksenlerinin belirsizse hangi Okuma alanlarına karşılık geldiği.
    Doz ekseni yalnız doza duyarlı kuralda (DOSE_LIMIT bandı ya da normal_max_mg_per_day) taranır.
    """
    dose_susceptible = normal_max is not None or any(
        b.action is FindingAction.DOSE_LIMIT for b in bands
    )
    doses = sorted(set(doz)) if dose_susceptible else [doz[0]]
    sorted_items, uncertain = action_set(
        {"measure": list(candidate_points), "doz": doses},
        lambda measure, doz: _point_action(bands, normal_max, measure, doz),
    )
    return sorted_items, list(
        dict.fromkeys(n for a in uncertain for n in missing_names[a])
    )


# --- böbrek (3.5) --------------------------------------------------------------------

_RENAL_RELATED_MISSING = {
    RenalMeasure.GFR: ("age", "sex", "creatinine", "creatinine_unit"),
    RenalMeasure.CRCL: ("age", "sex", "weight_kg", "creatinine", "creatinine_unit"),
    RenalMeasure.SCR: ("creatinine", "creatinine_unit"),
}


def _points_in_interval(lo: float, hi: float, bands: Sequence[Band]) -> set[float]:
    """[lo, hi] içindeki her bant ve boşluk bölgesinden en az bir nokta: uçlar, bant sınırları ve hemen altları."""
    candidate_points = {lo, hi}
    for b in bands:
        for s in (b.lower, b.upper):
            if s is not None and lo <= s <= hi:
                candidate_points.add(s)
                if s > lo:
                    candidate_points.add(nextafter(s, -inf))
    return candidate_points


def renal_findings(
    rule_base: RuleBase, resolutions: Sequence[Resolution], renal: RenalRanges
) -> list[Finding]:
    """Etken başına en çok bir RENAL bulgusu: KÜB kuralı yoksa RULE_MISSING (K7); kimliği çözülemeyen ilaç bulgu üretmez."""
    findings = []
    for c in resolutions:
        for ingredient in c.ingredients:
            rule = rule_base.kub_rule(ingredient)
            if rule is None:
                findings.append(_finding(
                    CheckType.RENAL, [ingredient], "KÜB kuralı yok (K7)",
                    "KÜB kural tabanı", [FindingAction.RULE_MISSING],
                ))  # fmt: skip
                continue
            if not rule.bands and rule.normal_max_mg_per_day is None:
                continue
            if rule.bands:
                ranges = {
                    RenalMeasure.GFR: renal.egfr,
                    RenalMeasure.CRCL: renal.crcl,
                    RenalMeasure.SCR: (renal.creatinine_mg_dl or (0.0, inf),),
                }[rule.measure]  # fmt: skip
                related = _RENAL_RELATED_MISSING[rule.measure]
            else:  # yalnız normal_max_mg_per_day: ölçüden bağımsız
                ranges, related = ((0.0, inf),), ()
            candidate_points = {
                n for lo, hi in ranges for n in _points_in_interval(lo, hi, rule.bands)
            }  # fmt: skip
            sorted_items, missing = _set(
                rule.bands, rule.normal_max_mg_per_day, sorted(candidate_points), (c.dose_low, c.dose_high),
                {"measure": [e for e in renal.missing if e in related], "doz": c.dose_missing_fields},
            )  # fmt: skip
            name = rule.measure.value if rule.bands else "normal_max_mg_per_day"
            findings.append(_finding(
                CheckType.RENAL, [ingredient], f"KÜB böbrek kademesi ({name})", rule.source, sorted_items, missing,
                value=f"{name} {min(a for a, _ in ranges):g}-{max(u for _, u in ranges):g}",
            ))  # fmt: skip
    return findings


# --- lab (3.5) -----------------------------------------------------------------------

# Why: P13 not yazımları → Özarda kodu; tablo tezde yok (Ö10). Kodla doğrudan eşleşen ad da kabul.
_TEST_CODE = {
    "k": "K", "potasyum": "K", "na": "Na", "sodyum": "Na", "alt": "ALT", "sgpt": "ALT",
    "ast": "AST", "sgot": "AST", "kre": "CRE", "kreatinin": "CRE",
}  # fmt: skip
_SINGLE_VALUED = frozenset({"K", "Na", "Cl"})  # mEq/L = mmol/L yalnız bunlarda
_UMOL_FACTOR = 88.4  # mg/dL → µmol/L (tez §3.2)


@dataclass(frozen=True)
class _LabMeasurement:
    test: str  # notta yazıldığı gibi
    code: str  # Özarda kodu
    value: float | None  # Özarda biriminde; None = birim çevrilemedi
    unit: str  # Özarda birimi (normalize)
    rows: tuple[
        Endpoints, ...
    ]  # geçerli referans aralıkları: cinsiyet adayı başına (alt, ust)


def _ozarda_test(rule_base: RuleBase, name: str) -> OzardaTest | None:
    codes = {t.code: t for t in rule_base.ozarda.tests}
    normal = normalize_name(name)
    first = normal.split()[0] if normal else ""
    code = _TEST_CODE.get(first) or next(
        (k for k in codes if normalize_name(k) == normal), None
    )
    return codes.get(code)


def _convert(value: float, unit: str | None, test: OzardaTest) -> float | None:
    # K69: enzim aktivitesinde IU/L ≡ U/L (1 IU = 1 U = 1 µmol/dk)
    target = normalize_unit(test.unit).casefold().replace("iu/l", "u/l")
    if unit is None:
        # K68: birimsiz kreatinin 0,2-20 ise mg/dL (lab_engine.kreatinin_mg_dl ile aynı), dışı çevrilemez
        if test.code == "CRE":
            mg_dl = creatinine_mg_dl(value, None)
            return None if mg_dl is None else mg_dl * _UMOL_FACTOR
        return value
    source = normalize_unit(unit).casefold().replace("iu/l", "u/l")
    if source == target:
        return value
    if source == "meq/l" and target == "mmol/l" and test.code in _SINGLE_VALUED:
        return value
    if source == "mg/dl" and target == "µmol/l".casefold() and test.code == "CRE":
        return value * _UMOL_FACTOR
    return None


def _rows(test: OzardaTest, sex: str | None) -> tuple[Endpoints, ...]:
    """Yaş kırılımsız (Table 6) satırlar; yaş kırılımı (Table 5) Faz 3'te yok."""
    ageless = [a for a in test.ranges if a.age is None]
    shared = [a for a in ageless if a.sex == "E+K"]
    own = [a for a in ageless if a.sex == sex]
    chosen = own or shared or ([] if sex else ageless)
    return tuple((a.lower, a.upper) for a in chosen)


def _lab_measurements(rule_base: RuleBase, reading: Reading) -> list[_LabMeasurement]:
    measurements = []
    for s in reading.lab:
        test = _ozarda_test(rule_base, s.test)
        if test is None:
            continue
        rows = _rows(test, reading.sex)
        if rows:
            measurements.append(_LabMeasurement(
                s.test, test.code, _convert(s.value, s.unit, test),
                normalize_unit(test.unit), rows,
            ))  # fmt: skip
    return measurements


def lab_flags(rule_base: RuleBase, reading: Reading) -> list[LabFlag]:
    """Özarda referans aralığı dışındaki değerler (K39).

    Cinsiyet bilinmiyorsa değer hiçbir adayın aralığında değilse işaretlenir; iki cinsiyet
    aralığı ayrıksa aradaki boşluk da işarettir (en yakın aralığa göre LOW/HIGH).
    """
    flags = []
    for o in _lab_measurements(rule_base, reading):
        if o.value is None or any(a <= o.value <= u for a, u in o.rows):
            continue
        lower, upper = min(
            o.rows, key=lambda r: min(abs(o.value - r[0]), abs(o.value - r[1]))
        )
        flags.append(LabFlag(
            test=o.code, value=o.value, unit=o.unit,
            status="LOW" if o.value < lower else "HIGH", lower_limit=lower, upper_limit=upper,
        ))  # fmt: skip
    return flags


def lab_findings(
    rule_base: RuleBase, reading: Reading, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """KÜB'de eşiği olmayan test bulgu üretmez (K39). Birimi çevrilemeyen değer, yalnız reçetedeki
    bir etkenin KÜB kuralı o testi kullanıyorsa LAB RULE_MISSING olur.

    Ö7/K59-7: spironolakton "K > ÜSN" yorumu fikstürdedir; bant [alt, ust) olduğundan K = ÜSN
    (oran tam 1,0) da kuralı uygular (CONTRAINDICATED). KÜB "> 3 × ÜSN" yazan kuralda da tam
    3,0 × ÜSN uygulanır; sınır değeri yorumu kullanıcı onayına bağlıdır.
    """
    findings = []
    for o in _lab_measurements(rule_base, reading):
        for c in resolutions:
            for ingredient in c.ingredients:
                rule = rule_base.kub_rule(ingredient)
                bands = [k for k in rule.lab if k.measure == o.code] if rule else []
                if not bands:
                    continue
                if o.value is None:
                    findings.append(_finding(
                        CheckType.LAB, [ingredient], f"{o.test}: birim çevrilemedi",
                        "rules/ozarda.json", [FindingAction.RULE_MISSING],
                    ))  # fmt: skip
                    continue
                # ÜSN cinsiyet adayına göre değişir; usn_kati olmayan kuralda değer olduğu gibi
                uln_values = (
                    sorted({u for _, u in o.rows})
                    if any(b.uln_multiple for b in bands)
                    else [1.0]
                )
                sorted_items, missing = _set(
                    bands, None, sorted({o.value / u for u in uln_values}), (c.dose_low, c.dose_high),
                    {"measure": ["sex"], "doz": c.dose_missing_fields},
                )  # fmt: skip
                findings.append(_finding(
                    CheckType.LAB, [ingredient], f"KÜB lab kuralı ({o.code})", rule.source, sorted_items, missing,
                    value=f"{o.code} {o.value:g} {o.unit}",
                ))  # fmt: skip
    return findings


# --- T1: EK-4/D (3.6) ----------------------------------------------------------------

_COVERS, _NOT_COVERS = "kapsar", "kapsamaz"  # bilinmeyen tanının iki temsilcisi


_ICD_FORMAT = re.compile(r"[A-Z]\d{2}(\.\d{1,2})?")


def valid_icd_codes(reading: Reading) -> list[str]:
    """K66 normalleştirmesinden sonra geçerli biçimde olan tanı kodları; geçersizler atlanır."""
    codes = (normalize_icd10(raw) for raw in reading.diagnosis_icd10)
    return [c for c in codes if _ICD_FORMAT.fullmatch(c)]


def _diagnosis_candidates(
    rule_base: RuleBase, reading: Reading
) -> dict[str, list[str]]:
    """Tanı başına aday ICD kodları.

    ICD yazılıysa yalnız ICD esas alınır (K65); biçimi geçersiz kod eşlenemeyen tanıdır (sınırda
    büyük harfe çevrilir, noktasız "E119" K66 ile E11.9 okunur). ICD yoksa serbest metin K28 ile:
    EK-4/D adıyla tam eşleşme (aynı adlı bütün kodlar) ya da yakın ad; eşleşmezse bilinmeyen tanı.
    """
    if reading.diagnosis_icd10:
        return {
            f"icd_{i}": [code] if _ICD_FORMAT.fullmatch(code := normalize_icd10(raw)) else [_COVERS, _NOT_COVERS]
            for i, raw in enumerate(reading.diagnosis_icd10)
        }  # fmt: skip
    name_code: dict[str, list[str]] = {}
    for s in rule_base.ek4d.rows:
        if s.icd:
            name_code.setdefault(normalize_name(s.name), []).append(s.icd)
    candidates = {}
    for i, text in enumerate(reading.diagnosis):
        n = normalize_name(text)
        if n in name_code:
            candidates[f"tani_{i}"] = name_code[n]
        else:
            # cutoff=0.8, n=5: tezde belirtilmemiş (K28 yalnız difflib der); değeri değiştirme
            near = difflib.get_close_matches(n, name_code, n=5, cutoff=0.8)
            candidates[f"tani_{i}"] = [k for y in near for k in name_code[y]] or [
                _COVERS,
                _NOT_COVERS,
            ]
    return candidates or {"tani_yok": [_COVERS, _NOT_COVERS]}


def _combine(statuses: Sequence[FindingAction]) -> FindingAction:
    """Alternatif yapraklar/satırlar: biri NO_ISSUE ise NO_ISSUE; değilse biri RULE_MISSING ise o; değilse REGULATORY_MISMATCH."""
    for e in (FindingAction.NO_ISSUE, FindingAction.RULE_MISSING):
        if e in statuses:
            return e
    return FindingAction.REGULATORY_MISMATCH


_UNION_NODE_NAME = "yalnizca bu hastaliklarin"


def ek4d_findings(
    rule_base: RuleBase, reading: Reading, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """İlaç başına en çok bir EK-4/D bulgusu (mevzuat, K23). EK-4/D'de bağı olmayan ilaç bulgu üretmez.

    Yaprak ATC bağı: ilacın ATC'si bağın ATC önekiyle başlar. Hastalık düğümünün ICD'si yoksa,
    ya da (*) yaprakta KÜB endikasyonu yoksa (K48) yaprak RULE_MISSING'tir.
    """
    nodes = {d.no: d for d in rule_base.ek4d.nodes}
    candidates = _diagnosis_candidates(rule_base, reading)
    findings = []
    for c in resolutions:
        if c.atc is None:
            continue
        yapraklar = {
            b.no: nodes[b.no] for b in rule_base.ek4d_atc.links
            if b.no in nodes and any(c.atc.startswith(o) for o in b.atc)
        }  # fmt: skip
        if not yapraklar:
            continue
        endikasyonlar = [
            k.indication for e in c.ingredients if (k := rule_base.kub_rule(e)) and k.indication
        ]  # fmt: skip

        def leaf_status(y, codes, endikasyonlar=endikasyonlar) -> FindingAction:
            disease = nodes.get(y.disease) if y.disease else None
            # K66: yaprağın kendi ICD'si (ör. 4.3.3 AF: I48, I49.5) hastalık düğümününkinden önce gelir
            icd = y.icd or (disease.icd if disease else [])
            if disease is None or not icd or (y.star and not endikasyonlar):
                return FindingAction.RULE_MISSING
            # K67: birleşim düğümü ("Yalnızca bu hastalıkların...") hastalık adı değildir; endikasyon eşleşmesi denenmez
            if y.star and normalize_name(disease.name).startswith(_UNION_NODE_NAME):
                return FindingAction.RULE_MISSING
            compatible = not y.star or any(
                set(normalize_name(disease.name).split()) == set(normalize_name(e).split())
                for items in endikasyonlar for e in items
            )  # fmt: skip
            covers = compatible and any(
                k == _COVERS or (k != _NOT_COVERS and any(icd_covers(i, k) for i in icd))
                for k in codes
            )  # fmt: skip
            return (
                FindingAction.NO_ISSUE if covers else FindingAction.REGULATORY_MISMATCH
            )

        sorted_items, uncertain = action_set(
            candidates,
            lambda yapraklar=yapraklar, **selection: _combine(
                [leaf_status(y, list(selection.values())) for y in yapraklar.values()]
            ),
        )
        findings.append(_finding(
            CheckType.EK4D, [c.name], "EK-4/D yaprak " + ", ".join(yapraklar),
            rule_base.ek4d.meta.source, sorted_items, ["diagnosis_icd10"] if uncertain else [],
        ))  # fmt: skip
    return findings


# --- T3: mükerrer, etkileşim, gebelik, alerji, EK-4/E (3.6) --------------------------


def duplicate_therapy_findings(resolutions: Sequence[Resolution]) -> list[Finding]:
    """ATC 3. düzey (ilk 4 karakter) aynı olan her çift WARN (K50)."""
    return [
        _finding(CheckType.DUPLICATE_THERAPY, [a.name, b.name], f"ATC {a.atc[:4]} tekrarı",
               "ATC 3. düzey (K50)", [FindingAction.WARN])
        for a, b in combinations(resolutions, 2)
        if a.atc is not None and b.atc is not None and a.atc[:4] == b.atc[:4]
    ]  # fmt: skip


def _find_drug_class(rule_base: RuleBase, partner: str) -> DrugClass | None:
    """Sınıf anahtarı ya da takma adı (normalize_class_key, rakam korunur) partner'a eşit olan sınıf (K138)."""
    key = normalize_class_key(partner)
    return next(
        (c for k, c in rule_base.drug_class_ingredients.drug_classes.items() if key == k or key in c.aliases),
        None,
    )  # fmt: skip


def _matches_target(
    rule_base: RuleBase,
    partner: str,
    target: Resolution,
    same_ingredient: Callable[[str, str], bool] = operator.eq,
) -> bool:
    """KÜB etkileşim `ile` öğesi hedef ilacın etkeni ya da sınıfı mı (sınıf anahtarı normalize_class_key + takma adlar, K35, K138).

    same_ingredient(hedef etkeni, ad): varsayılan eşitlik (alerji, K75); etkileşim `_component_matches`
    geçirir (tuz/bağlaç artığı eşleşir, etken sözcüğü artığı eşleşmez; K67)."""

    def has(name: str) -> bool:
        return any(same_ingredient(e, normalize_name(name)) for e in target.ingredients)

    if has(partner):
        return True
    drug_class = _find_drug_class(rule_base, partner)
    return drug_class is not None and (
        any(has(e) for e in drug_class.ingredients)
        or (target.atc is not None and any(target.atc.startswith(o) for o in drug_class.atc_prefixes))
    )  # fmt: skip


def _interactions(
    rule_base: RuleBase, resolutions: Sequence[Resolution]
) -> list[tuple[Finding, Conflict | None]]:
    result = []
    for a, b in combinations(resolutions, 2):
        matches = []  # (eylem, kaynak, KÜB etkeni): her iki ilacın KÜB'ünden gelen eşleşmeler
        for source_drug, target in ((a, b), (b, a)):
            for ingredient in source_drug.ingredients:
                rule = rule_base.kub_rule(ingredient)
                for e in rule.interactions if rule else []:
                    if _matches_target(
                        rule_base, e.partner, target, _component_matches
                    ):
                        matches.append((e.action, e.source, ingredient))
        if not matches:
            continue
        severities = sorted({e for e, _, _ in matches}, key=list(FindingAction).index)
        # Why: çelişki iki KÜB'ün ayrışmasıdır; aynı KÜB'ün doğrudan etken ve sınıf satırları ayrışırsa
        # o KÜB'ün ağır şiddeti sayılır, çelişki üretilmez
        kub_severity: dict[str, FindingAction] = {}
        for e, _, kub in matches:
            kub_severity[kub] = min(
                e, kub_severity.get(kub, e), key=list(FindingAction).index
            )
        kub_diff = sorted(set(kub_severity.values()), key=list(FindingAction).index)
        finding = _finding(
            CheckType.INTERACTION, [a.name, b.name], "KÜB etkileşim", "; ".join(dict.fromkeys(k for _, k, _ in matches)),
            [severities[0]], value=f"{a.name} + {b.name}",
        )  # fmt: skip
        conflict = (
            Conflict(drugs=[a.name, b.name], severities=kub_diff,
                    sources=list(dict.fromkeys(k for _, k, _ in matches)))
            if len(kub_diff) > 1 else None
        )  # fmt: skip
        result.append((finding, conflict))
    return result


def interaction_findings(
    rule_base: RuleBase, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """Çift başına tek bulgu; iki KÜB farklı şiddet verirse ağır olan (CONTRAINDICATED > DOSE_LIMIT > WARN)."""
    return [b for b, _ in _interactions(rule_base, resolutions)]


def interaction_conflicts(
    rule_base: RuleBase, resolutions: Sequence[Resolution]
) -> list[Conflict]:
    """İki KÜB'ün aynı çifte farklı şiddet verdiği çiftler; ToolOutput.celiskiler'e konur (§3.2)."""
    return [c for _, c in _interactions(rule_base, resolutions) if c is not None]


def pregnancy_findings(
    rule_base: RuleBase, reading: Reading, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """K43: yalnız K cinsiyet ve yaş adaylarından biri 15-49 ise; gebelik bilinmiyorsa {True, False} denenir."""
    if reading.sex != "K":
        return []
    ages = [reading.age] if reading.age is not None else list(AGE_ENDPOINTS)
    if not any(PREGNANCY_AGE_RANGE[0] <= y <= PREGNANCY_AGE_RANGE[1] for y in ages):
        return []
    findings = []
    for c in resolutions:
        for ingredient in c.ingredients:
            rule = rule_base.kub_rule(ingredient)
            if rule is None or rule.pregnancy is None:
                continue
            sorted_items, uncertain = action_set(
                {
                    "age": ages,
                    "pregnancy": [reading.pregnancy] if reading.pregnancy is not None else [True, False],
                },
                lambda age, pregnancy, rule=rule: (
                    rule.pregnancy
                    if pregnancy and PREGNANCY_AGE_RANGE[0] <= age <= PREGNANCY_AGE_RANGE[1]
                    else FindingAction.NO_ISSUE
                ),
            )  # fmt: skip
            findings.append(_finding(
                CheckType.PREGNANCY, [c.name], "KÜB gebelik (K43)", rule.source, sorted_items, uncertain,
            ))  # fmt: skip
    return findings


# Alerji sınıf adı → ATC önekleri. Kaynak: WHO ATC/DDD Index (sources/who_atc/J01*.html):
# J01C "Beta-lactam antibacterials, penicillins"; J01D "Other beta-lactam antibacterials" (J01DB-DE
# 1.-4. kuşak sefalosporinler, J01DH karbapenemler, J01DI "Other cephalosporins and penems").
# Sefalosporin (K66) = J01DB-DE + J01DI'daki sefalosporinler; J01DI'daki penem faropenem (J01DI03)
# dışarıda. Yerel WHO html'i yalnız J01DI54'ü taşır ("ceftolozane ... Refers to ceftolozane");
# J01DI01 ceftobiprole, 02 ceftaroline, 04 cefiderocol rules/eucast_name_mapping.json'dan (K62, WHO
# ile doğrulanmış). Yeni J01DI kodu çıkarsa listeye elle eklenir.
# "Beta-laktam" WHO adlarına göre J01C + J01D'dir. Sınıflar arası çapraz reaksiyon (penisilin →
# sefalosporin) kaynaksız klinik karar olduğundan EKLENMEDİ.
_ALLERGY_DRUG_CLASS_ATC = {
    "penisilin": ("J01C",),
    "sefalosporin": ("J01DB", "J01DC", "J01DD", "J01DE")
    + ("J01DI01", "J01DI02", "J01DI04", "J01DI54"),
    "karbapenem": ("J01DH",),  # K72, Khan 2022; aztreonam (J01DF) sınıfsız
    "beta laktam": ("J01C", "J01D"),
    "betalaktam": ("J01C", "J01D"),
}
# Üyelik hedefi: penisilin, sefalosporin, karbapenem. "beta laktam" üyelik sınıfı değildir, ampisilin
# alerjisi sefalosporine sıçrardı (K66: sınıflar arası geçiş yok).
_ALLERGY_MEMBERSHIP_CLASSES = ("penisilin", "sefalosporin", "karbapenem")
# K73: çapraz sınıfı tanımlı aile → (sistemik önekler, topikal önekler). Tanınan alerjenin ATC'si aileye
# yalnız topikal ya da kombinasyon koduyla bağlanıyorsa sınıf üyeliği belirlenemez (RULE_MISSING).
# WHO ATC/DDD Index (sources/who_atc): M01A "Antiinflammatory and antirheumatic products, non-steroids";
# M02AA "Antiinflammatory preparations, non-steroids for topical use"; S01BC "Antiinflammatory agents,
# non-steroids" (göz; S01BC11 bromfenak); A01AD "Other agents for local oral treatment" (flurbiprofen
# ağız spreyi/pastili). Beta-laktam ailelerinde yerel WHO kopyasında topikal kod yok: yalnız kombinasyon kuralı.
_ALLERGY_FAMILIES = (
    (("M01A",), ("M02AA", "S01BC", "A01AD")),
    (_ALLERGY_DRUG_CLASS_ATC["penisilin"], ()),
    (_ALLERGY_DRUG_CLASS_ATC["sefalosporin"], ()),
    (_ALLERGY_DRUG_CLASS_ATC["karbapenem"], ()),
)
_FAMILY_PREFIXES = tuple(
    o for systemic, topical in _ALLERGY_FAMILIES for o in systemic + topical
)
_FAMILY_SYSTEMIC_PREFIXES = tuple(
    o for systemic, _ in _ALLERGY_FAMILIES for o in systemic
)


def _is_combination_code(atc: str) -> bool:
    """WHO ATC 50-serisi: 5. düzeyde 50 ve üstü kombinasyon ürünü (N02BA01 notu "50-series"; N02AJ de kombinasyon grubudur)."""
    return atc.startswith("N02AJ") or (
        len(atc) == 7 and atc[5:].isdigit() and int(atc[5:]) >= 50
    )


def _cannot_link_to_family(allergen_atc: set[str]) -> bool:
    """ATC kümesi boş ya da aileye bağlı ama hiçbir kod sistemik ve kombinasyon dışı değil (K72, K73)."""
    if not allergen_atc:
        return True
    return any(a.startswith(_FAMILY_PREFIXES) for a in allergen_atc) and not any(
        a.startswith(_FAMILY_SYSTEMIC_PREFIXES) and not _is_combination_code(a)
        for a in allergen_atc
    )


def _is_aspirin(name: str) -> bool:
    """Yazım farkı (boşluk, tire, büyük/küçük harf) fark etmez; tek dizgi kombinasyon etkeni de aspirin içerir."""
    return "asetilsalisilikasit" in normalize_name(name).replace(" ", "")


# K71/K74: WHO ATC M01A "Antiinflammatory and antirheumatic products, non-steroids"; M02AA topikal NSAİİ;
# N02BA salisilatlar (diflunisal N02BA11).
_NSAII_ATC = ("M01A", "M02AA", "N02BA")
# Alerjen tarafı sistemik kodlarla sınırlı: yalnız topikal kodlu alerjen sınıf belirlenemez (K73, DEFER).
_NSAII_ALLERGEN_ATC = ("M01A", "N02BA")

# İlaç dışı alerjen (K71, K72 onaylı): normalize_name edilmiş tam eşleşme; bulgu üretmez.
# iyot (kontrast, povidon iyot), sülfa (sülfonamid ilaç sınıfı), "gıda", "ilaç", yumurta (propofol),
# fıstık (yer fıstığı yağı yardımcı madde) ve deniz ürünleri BİLEREK yok (K67/K72: DEFER).
_NON_DRUG_ALLERGENS = frozenset({
    "lateks",  # doğal kauçuk lateksi: ilaç etkeni değil, ATC yok
    "polen",  # çevresel solunum alerjeni
    "ev tozu",  # çevresel solunum alerjeni
})  # fmt: skip
# Resmî ad çifti: WHO ATC N02BA01 adı "acetylsalicylic acid"; "aspirin" K71'in onayladığı yaygın ad.
_ALLERGY_SYNONYM = {"aspirin": "asetilsalisilik asit"}
_ALLERGY_EK_PREFIXES = (
    "alerji", "allerji", "alerjik", "antibiyotik", "grup", "grub", "duyarlilik", "hassasiyet", "bilinen",
)  # fmt: skip
_ALLERGY_CASE_SUFFIXES = (
    "lerden",
    "lardan",
    "lere",
    "lara",
    "ler",
    "lar",
    "den",
    "dan",
    "ye",
    "ya",
    "e",
    "a",
)
# K75: etken kısım metalin kendisi olduğundan alerjen tarafında tuz eki atılmaz. Liste: _EK4E_SALT'daki metal adları
# (sodyum, potasyum, kalsiyum, magnezyum) ve K75'in andığı demir, çinko.
_ALLERGY_METAL_ROOTS = frozenset(
    {"demir", "cinko", "kalsiyum", "magnezyum", "sodyum", "potasyum"}
)
_ALLERGY_ITEM_SEPARATOR = re.compile(r";")
_ALLERGY_AND = re.compile(r"\s+ve\s+", re.IGNORECASE)
_ALLERGY_PART_SEPARATOR = re.compile(r",|\s+ve\s+", re.IGNORECASE)


def _allergy_formats(word: str) -> list[str]:
    """Hal/çoğul ekleri soyulmuş bicimler: "penisilinlere" → "penisilinlere", "penisilinler", "penisilin"."""
    formats = [word]
    for f in formats:
        formats += [
            k for ek in _ALLERGY_CASE_SUFFIXES
            if f.endswith(ek) and len(k := f[: -len(ek)]) > 3 and k not in formats
        ]  # fmt: skip
    return formats


_ALLERGY_POSITIVE = frozenset({"var", "mevcut", "pozitif", "olan", "hasta"})
_ALLERGY_NEGATIVE_PREFIXES = (
    "yok",
    "degil",
    "hayir",
    "olmad",
    "olmay",
    "bulunmam",
    "nkda",
)


def _allergy_candidates(rule_base: RuleBase, text: str) -> list[tuple[str, list[str]]]:
    """Alerji öğesi → (parça, aday alerjen adları) listesi (K67, K74).

    Araç olumsuzluk aramaz: olumsuz ifade taşıyan ("yok", "değil", "hayır", "(-)" vb.) ya da ad
    çıkarılamayan parçanın aday listesi boştur (tanınmayan, RULE_MISSING); sessizce atlanan parça yok.
    ';' öğeyi böler; "X ve Y" ve "X, Y" yalnız bütün parçalar tanınırsa bölünür, yoksa öğenin tamamı tanınmaz.
    """
    result = []
    for item in _ALLERGY_ITEM_SEPARATOR.split(text):
        parts = [_allergy_part(p) for p in _ALLERGY_PART_SEPARATOR.split(item)]
        if len(parts) > 1 and not all(
            _allergy_part_recognized(rule_base, a) for _, a in parts
        ):
            parts = [(item.strip(), [])]
        result += parts
    return result


def _allergy_part(part: str) -> tuple[str, list[str]]:
    words = normalize_name(part).split()
    names = [
        w for w in words
        if w not in _ALLERGY_POSITIVE and not w.startswith(_ALLERGY_EK_PREFIXES)
    ]  # fmt: skip
    negative = re.search(r"\(\s*-\s*\)", part) or any(
        w.startswith(_ALLERGY_NEGATIVE_PREFIXES) for w in words
    )
    if negative or not names:
        return part.strip(), []
    # normalize_name "beta-laktam" yazımını "beta laktam" yapar; "betalaktam" ayrı anahtardır (_ALLERGY_DRUG_CLASS_ATC)
    start, last = " ".join(names[:-1]), names[-1]
    formats = [f"{start} {b}".strip() for b in _allergy_formats(last)]
    # K74: alerjen tuz/ester eki ("diklofenak sodyum") atılmış biçim de aday; ürün tarafıyla aynı _EK4E_SALT
    saltless = [
        " ".join(w for w in b.split() if w not in _EK4E_SALT)
        for b in formats
        if b.split()[0] not in _ALLERGY_METAL_ROOTS
    ]
    return part.strip(), formats + [t for t in saltless if t and t not in formats]


def _allergy_part_recognized(rule_base: RuleBase, candidates: list[str]) -> bool:
    return any(
        x in _NON_DRUG_ALLERGENS
        or _allergy_recognized(rule_base, _ALLERGY_SYNONYM.get(x, x))
        for x in candidates
    )


def _allergy_recognized(rule_base: RuleBase, x: str) -> bool:
    """x bir etken, sınıf ya da KÜB aşırı duyarlılık adı mı (bilinen alerjen; bu ilaçla ilgisi sorulmaz).

    Etkileşim sınıf tablosu (drug_class_ingredients) burada kullanılmaz: "nsaii", "statinler" gibi
    anahtarlar alerjen sayılıp RULE_MISSING'i bastırırdı (K138 ölçümü)."""
    return (
        x in rule_base.kub_ingredients()
        or x in _ALLERGY_DRUG_CLASS_ATC
        or any(x == normalize_name(d) for k in rule_base.kub.rules for d in k.hypersensitivity)
        or any(
            n == x or n.startswith(x + " ")
            for u in rule_base.drug_identity_raw.products for e in u.ingredients
            if (n := normalize_name(e))
        )
    )  # fmt: skip


def _is_nsaii_drug(resolver: IdentityResolver, c: Resolution) -> bool:
    """Ürün kodu ya da bileşen etkenlerden biri NSAİİ ATC'sinde mi (K74): kombinasyon (N02AJ09) bileşenden yakalanır."""
    return (c.atc is not None and c.atc.startswith(_NSAII_ATC)) or any(
        atc.startswith(_NSAII_ATC)
        for ingredient in c.ingredients
        for component in _ALLERGY_AND.split(ingredient)
        for atc in resolver.atc_set(component)
    )


def allergy_findings(
    rule_base: RuleBase, reading: Reading, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """Alerji eşleşmesi CONTRAINDICATED (K43): etken, sınıf (tablo ya da WHO ATC öneki) ya da KÜB aşırı duyarlılık.

    Tanınmayan alerjen (etken/sınıf/aşırı duyarlılık değil) sessiz geçilmez: her ilaç için RULE_MISSING.
    """
    findings = []
    resolver = IdentityResolver(rule_base)
    for part, candidates in (
        p for a in reading.allergies for p in _allergy_candidates(rule_base, a)
    ):
        candidates = [_ALLERGY_SYNONYM.get(x, x) for x in candidates]
        drug_out_of = any(x in _NON_DRUG_ALLERGENS for x in candidates)
        recognized = any(_allergy_recognized(rule_base, x) for x in candidates)
        allergen_atc = {
            atc
            for x in candidates
            if x not in _ALLERGY_DRUG_CLASS_ATC
            for atc in resolver.atc_set(x)
        }
        membership = [
            drug_class for drug_class in _ALLERGY_MEMBERSHIP_CLASSES
            if any(atc.startswith(o) for atc in allergen_atc for o in _ALLERGY_DRUG_CLASS_ATC[drug_class])
        ]  # fmt: skip
        nsaii = any(atc.startswith(_NSAII_ALLERGEN_ATC) for atc in allergen_atc)
        aspirin = any(
            _is_aspirin(x) for x in candidates
        )  # K72: aspirin ↔ M01A iki yönlü WARN (Khan 2022)
        # K72: tanınan etken ama sınıf üyeliği belirlenemiyor (ATC kümesi boş: yalnız kombinasyonda geçer;
        # ya da yalnız topikal kodlu): ilaç başına RULE_MISSING. Sınıf adı ve aspirin (ATC bilinir) hariç.
        atc_uncertain = (
            recognized and not aspirin and _cannot_link_to_family(allergen_atc)
            and not any(x in _ALLERGY_DRUG_CLASS_ATC for x in candidates)
        )  # fmt: skip
        for c in resolutions:
            rules = [k for e in c.ingredients if (k := rule_base.kub_rule(e))]
            if any(
                any(
                    e == x or e.startswith(x + " ") for e in c.ingredients
                )  # K72: tuz/ester ekli etken
                or (aspirin and any(_is_aspirin(e) for e in c.ingredients))
                or _matches_target(rule_base, x, c)
                or any(
                    x == normalize_name(d) for k in rules for d in k.hypersensitivity
                )
                or (
                    c.atc is not None
                    and any(
                        c.atc.startswith(o) for o in _ALLERGY_DRUG_CLASS_ATC.get(x, ())
                    )
                )
                for x in candidates
            ):
                findings.append(_finding(
                    CheckType.ALLERGY, [c.name], f"alerji: {part}", "okuma.alerjiler ve KÜB (K43)",
                    [FindingAction.CONTRAINDICATED],
                ))  # fmt: skip
            elif drug_out_of:
                continue
            elif c.atc is not None and any(
                c.atc.startswith(o)
                for drug_class in membership
                for o in _ALLERGY_DRUG_CLASS_ATC[drug_class]
            ):
                findings.append(_finding(
                    CheckType.ALLERGY, [c.name], f"alerji: {part} (aynı sınıf)",
                    "okuma.alerjiler, WHO ATC sınıf üyeliği (K71)", [FindingAction.CONTRAINDICATED],
                ))  # fmt: skip
            elif ((nsaii or aspirin) and _is_nsaii_drug(resolver, c)) or (
                nsaii and any(_is_aspirin(e) for e in c.ingredients)
            ):
                findings.append(_finding(
                    CheckType.ALLERGY, [c.name], f"alerji: {part} (NSAİİ/aspirin, farklı etken)",
                    "okuma.alerjiler, ATC M01A/M02AA/N02BA, Khan 2022 (K71, K74)", [FindingAction.WARN],
                ))  # fmt: skip
            elif not recognized or atc_uncertain:
                findings.append(_finding(
                    CheckType.ALLERGY, [c.name], f"alerji metni tanınmadı: {part}",
                    "okuma.alerjiler: etken, sınıf (ATC) ya da KÜB aşırı duyarlılıkla eşlenemedi (K67, K72)",
                    [FindingAction.RULE_MISSING],
                ))  # fmt: skip
    return findings


_EK4E_PATHS = frozenset({"oral", "parenteral", "topikal", "topik"})
_EK4E_NOISE = _EK4E_PATHS | {"ve", "diger", "formlari", "tuzlari", "kombinasyonlari"}
# Why: kaynak WHO INN "Names for radicals, groups & others" (WHO/EMP/RHT/TSN/2015.1, sources/who_inn/, K67).
# Kitapta KARŞILIĞI VAR (sözcük başlığı): sodyum, potasyum, sulfat, asetat, asetonit (acetonide), tartarat,
# bromur, besilat, mesilat, valerat, aksetil (axetil). nitrat ve fosfat yalnız bileşik radikal adlarında geçer.
# Kitapta YOK: kalsiyum, magnezyum, hidroklorur, hcl, hidrobromur, maleat, fumarat, suksinat, sitrat,
# propiyonat, dipropiyonat ve hidrat sözcükleri. Kitap (s.3) "tuz ve ester adları kullanıcıya bırakılır,
# normal kimya uygulamasıyla türetilir" der; sözcükler tutuldu, çıkarma kararı kullanıcıda (K67 raporu).
# Tek dizgideki kombinasyonu bölerken atılan tuz sözcükleri ("Piperasilin sodyum Tazobaktam sodyum")
_EK4E_SALT = frozenset({
    "sodyum", "potasyum", "kalsiyum", "magnezyum", "hidroklorur", "hcl", "sulfat", "nitrat", "asetat",
    "asetonit", "fosfat", "maleat", "tartarat", "bromur", "hidrobromur", "besilat", "mesilat",
    "fumarat", "suksinat", "sitrat", "valerat", "propiyonat", "dipropiyonat", "propionat", "dipropionat", "monohidrat",
    "dihidrat", "trihidrat", "pentahidrat", "aksetil",
})  # fmt: skip
_EK4E_CONJUNCTION = frozenset({"ve"})
# Aynı madde, tuz adı: EK-4/E "Klavulanat", ilaclardb/KÜB "klavulanik asit"
_EK4E_SYNONYM = {"klavulanat": "klavulanik asit"}


def _parse_ek4e_row(drug: str) -> tuple[list[frozenset[str]], str | None]:
    """Satır ilaç adı → (alternatifler, uygulama yolu). ',' ve '/' alternatif, '+' ve '-' bileşim ayırır.

    Parantez içi (koşul, "formları") bileşen sayılmaz; yol parantez dahil adın her yerinden okunur.
    """
    path = next((y for y in normalize_name(drug).split() if y in _EK4E_PATHS), None)
    plain = re.sub(r"\([^)]*\)", " ", drug)
    alternatives = []
    for lower in re.split(r"[,/]", plain):
        parts = {
            _EK4E_SYNONYM.get(name, name)
            for p in re.split(r"\+|(?<!\d)\s*-\s*", lower)
            if (name := " ".join(w for w in normalize_name(p).split() if w not in _EK4E_NOISE))
        }  # fmt: skip
        if parts:
            alternatives.append(frozenset(parts))
    return alternatives, path


def _prefix_remainder(a: str, b: str) -> list[str] | None:
    """Biri ötekinin sözcük öneki ise uzun olanın artık sözcükleri ([] = eşit); önek değilse None."""
    if a == b:
        return []
    long, short = (a, b) if len(a) > len(b) else (b, a)
    return long[len(short) + 1 :].split() if long.startswith(short + " ") else None


def _ek4e_forms(drug: str) -> frozenset[str]:
    """Satır adının bütün sözcükleri (parantez içi dahil): K70 form sözcüğü yalnız satır sayıyorsa eşlenir."""
    return frozenset(normalize_name(drug).split())


def _component_matches(a: str, b: str, forms: frozenset[str] = frozenset()) -> bool:
    """a ürün etkeni, b satır bileşeni. Tam eşitlik ya da yalnız tuz/bağlaç sözcüğü artığı
    ("sefuroksim" ↔ "sefuroksim aksetil").

    K67: etken sözcüğü artığı ("imipenem monohidrat silastatin sodyum" ↔ "imipenem") eşleşme sayılmaz.
    K70: artık sözcük satırın `formlar` kümesindeyse eşleşir ("penisilin prokain", "fenoksimetilpenisilin"
    ↔ "penisilin"; "amfoterisin b lipozomal" ↔ "lipozomal ... amfoterisin b"); satır o formu saymıyorsa eşleşmez.
    """
    remainder = _prefix_remainder(a, b)
    if remainder is not None:
        return (
            not set(remainder)
            - _EK4E_SALT
            - _EK4E_CONJUNCTION
            - (forms if len(a) > len(b) else frozenset())
        )
    body = [w for w in a.split() if w not in _EK4E_SALT and w not in _EK4E_CONJUNCTION]
    words_b = b.split()
    # kaynaşık form ("fenoksimetilpenisilin" = fenoksimetil + penisilin) ayrılır
    body = [x for w in body for x in next(
        ((w[: -len(k)], k) for k in words_b if w.endswith(k) and w[: -len(k)] in forms), (w,)
    )]  # fmt: skip
    if "veya" in words_b:
        # shortcut: "A veya B C kök" satırında yalnız A (veya'dan önceki sözcükler) form sayılır, B C değil
        return set(body) <= set(words_b) and bool(
            set(body) & set(words_b[: words_b.index("veya")])
        )
    extra = [w for w in body if w in forms and w not in words_b]
    return (
        bool(extra)
        and all(w in words_b or w in extra for w in body)
        and any(w in words_b for w in body)
    )


def _alternative_covers(
    lower: frozenset[str],
    ingredients: Sequence[str],
    forms: frozenset[str] = frozenset(),
) -> bool:
    """Ürünün bütün etkenleri satır bileşeni, satırın bütün bileşenleri ürün etkeni (çift yönlü)."""
    return all(
        any(_component_matches(e, c, forms) for c in lower) for e in ingredients
    ) and all(any(_component_matches(e, c, forms) for e in ingredients) for c in lower)


def _combination_words(
    ingredient: str,
    split_rows: Sequence[tuple[Ek4eRow, list[frozenset[str]], str | None]],
) -> frozenset[str] | None:
    """Tek etken dizgisi (ilaclardb bazen kombinasyonu tek dizgi tutar) en az iki ayrı tek sözcüklü
    EK-4/E bileşen adı ("piperasilin", "tazobaktam") taşıyorsa tuz sözcükleri atılmış sözcük kümesi, değilse None (K66)."""
    words = frozenset(ingredient.split()) - _EK4E_SALT - _EK4E_CONJUNCTION
    single_words = {
        c for _, alts, _ in split_rows for a in alts for c in a if " " not in c
    }
    return words if len(words & single_words) >= 2 else None


def ek4e_findings(
    rule_base: RuleBase, reading: Reading, resolutions: Sequence[Resolution]
) -> list[Finding]:
    """EK-4/E reçete yetkisi (mevzuat, K23). Faz 3 yalnız KY (NO_ISSUE) ve saf branş koşulunu hükme bağlar (Ö5);
    rapor, ek koşul, devret ve diğer kodlar RULE_MISSING. Satırı olmayan etken bulgu üretmez."""
    findings = []
    specialty_candidates = (
        [normalize_name(reading.physician_specialty)]
        if reading.physician_specialty
        else [_COVERS, _NOT_COVERS]
    )  # branş yoksa iki temsilci: satırın branşı / başka branş

    def row_status(s: Ek4eRow, brans: str) -> FindingAction:
        if s.defer or s.report_required is not None or s.extra_condition is not None:
            return FindingAction.RULE_MISSING
        if s.codes == ["KY"]:
            return FindingAction.NO_ISSUE
        if s.specialties and not s.codes:
            allowed = {normalize_name(b) for b in s.specialties}
            return (
                FindingAction.NO_ISSUE
                if brans == _COVERS or brans in allowed
                else FindingAction.REGULATORY_MISMATCH
            )
        return FindingAction.RULE_MISSING

    split_rows = [(s, *_parse_ek4e_row(s.drug)) for s in rule_base.ek4e.rows if s.valid]
    for c in resolutions:
        if not c.ingredients:
            continue
        combination = (
            _combination_words(c.ingredients[0], split_rows)
            if len(c.ingredients) == 1
            else None
        )
        if combination is not None:
            # Why: bileşenlerin sözcükleri ürünün sözcüklerini tam örtmeli ("ampisilin sulbaktam" tek bileşen de olabilir)
            tam = [
                (s, path) for s, alts, path in split_rows
                if any(frozenset(w for b in lower for w in b.split()) == combination for lower in alts)
            ]  # fmt: skip
        else:
            # Why: çok bileşenli ürün (K165 ayırıcısı) tek bileşenli satırla ("Ampisilin Sulbaktam") sözcük kümesi
            # tam eşitse eşleşir; satırın sözcükleri ürününkini tam örtmezse (satır 3: yalnız Ampisilin) eşleşmez
            product_words = (
                frozenset(w for e in c.ingredients for w in e.split())
                - _EK4E_SALT
                - _EK4E_CONJUNCTION
            )
            tam = [
                (s, path) for s, alts, path in split_rows
                if any(
                    _alternative_covers(lower, c.ingredients, _ek4e_forms(s.drug))
                    or (len(c.ingredients) > 1 and frozenset(w for b in lower for w in b.split()) == product_words)
                    for lower in alts
                )
            ]  # fmt: skip
        if not tam:
            # K59-5, K66: kombinasyon ürününün yalnız bir bileşeni satırlıysa bu sessiz geçilmez
            components = [
                comp for _, alts, _ in split_rows for lower in alts for comp in lower
            ]
            partial = (
                combination is not None
                or (len(c.ingredients) > 1 and any(_component_matches(e, k) for k in components for e in c.ingredients))
                # K67: artık etken sözcüğü; yalnız tuz/bağlaç artığı (heparin sodyum ↔ heparin) kısmi sayılmaz
                or any(
                    set(remainder) - _EK4E_SALT - _EK4E_CONJUNCTION
                    for k in components for e in c.ingredients if (remainder := _prefix_remainder(e, k))
                )
            )  # fmt: skip
            if partial:
                findings.append(_finding(
                    CheckType.EK4E, [c.name],
                    "EK-4/E: kombinasyonun tüm bileşenlerini kapsayan satır yok",
                    rule_base.ek4e.meta.source, [FindingAction.RULE_MISSING],
                ))  # fmt: skip
            continue

        def drug_status(physician_specialty, tam=tam) -> FindingAction:
            paths = {}
            for s, path in tam:
                paths.setdefault(path, []).append(row_status(s, physician_specialty))
            statuses = {_combine(d) for d in paths.values()}
            # Why: satırlar yola göre ayrılıyor ve ilacın yolu bilinmiyor; sonuç yola bağlıysa kural eksik
            return statuses.pop() if len(statuses) == 1 else FindingAction.RULE_MISSING

        sorted_items, uncertain = action_set(
            {"physician_specialty": specialty_candidates}, drug_status
        )
        findings.append(_finding(
            CheckType.EK4E, [c.name], "EK-4/E satır " + ", ".join(s.no for s, _ in tam),
            rule_base.ek4e.meta.source, sorted_items, uncertain,
        ))  # fmt: skip
    return findings
