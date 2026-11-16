"""Antibiyogram kontrolü: kültürdeki etken × reçetedeki antibiyotik → EUCAST yorumu ve bulgu (§3.5, K40)."""

from typing import Literal, NamedTuple

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.eucast import MicBreakpoint
from rxlab.contracts.eucast_name_mapping import NameMapping
from rxlab.contracts.reading import CultureResult, Reading
from rxlab.contracts.tool_output import EucastInterpretation, Finding
from rxlab.text import normalize_name
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.sweep import action_set

Category = Literal["S", "I", "R"]

# Why: MIC sınıflaması EUCAST sayfa adı ister; expected_resistance_manual.json'daki 10 etken için
# sayfalar xlsx'ten alındı. Listede olmayan etkenin MIC'i çevrilmez (test edilmemiş sayılır).
_PAGE = {
    "Escherichia coli": "Enterobacterales",
    "Klebsiella pneumoniae": "Enterobacterales",
    "Proteus mirabilis": "Enterobacterales",
    "Enterococcus faecalis": "Enterococcus",
    "Pseudomonas aeruginosa": "Pseudomonas",
    "Staphylococcus aureus": "Staphylococcus",
    "Streptococcus pyogenes": "Streptococcus A,B,C,G",
    "Streptococcus pneumoniae": "S.pneumoniae",
    "Haemophilus influenzae": "H.influenzae",
    "Moraxella catarrhalis": "M.catarrhalis",
}
# "e coli" ve "escherichia coli" aynı etken
_CANONICAL = {
    normalize_name(spelling): organism
    for organism in _PAGE
    for spelling in (organism, f"{organism[0]}. {organism.split()[1]}")
}
_SOURCE = (
    "rules/eucast.json, rules/eucast_name_mapping.json, rules/spectrum_table.json (K40)"
)
_ANTIBIOTIC_ATC = ("J01", "J04AB")
_SOURCE_ERP = "rules/expected_resistance_manual.json (EUCAST ERP v1.2, K40)"


class _Measurement(NamedTuple):
    """kategori None: MIC var ama EUCAST satırı tek kategoriye varmıyor (kaynak not_tested)."""

    category: Category | None
    source: Literal["culture", "mic", "not_tested"]
    mic: float | None
    breakpoint: MicBreakpoint | None


_WEIGHT = {"S": 0, "I": 1, "R": 2}


def _names(e: NameMapping) -> frozenset[str]:
    names = {normalize_name(e.eucast_name)}
    if e.status == "single_ingredient":
        names |= {normalize_name(x) for x in e.ilaclardb_ingredients}
    return frozenset(names)


def _limit_category(
    rule_base: RuleBase, organism: str, mapping: NameMapping, mic: float
) -> tuple[Category, MicBreakpoint | None] | None:
    """Tek bir kategoriye varan sınır satırlarından; belirsizse None.

    Belirsiz: ilgili satır yok, satırlardan biri sayısal değil (parantez/IE/not) ya da
    sayısal satırlar farklı kategori veriyor (endikasyon belli değil).

    shortcut: türe özgü satır kapsamın son ", " sonrasından okunur; parantez içi virgül
    (N.meningitidis gibi) yanlış dışlar, bu etkenler _SAYFA'da yok; eklenirken gözden geçir.
    """
    short = f"{organism[0]}. {organism.split()[1]}"
    candidates = [
        s for s in rule_base.eucast.breakpoints
        if s.page == _PAGE.get(organism) and s.antibiotic == mapping.eucast_name
        and ("," not in s.scope or short in s.scope.rpartition(",")[2])
    ]  # fmt: skip
    if not candidates or any(s.status != "numeric" for s in candidates):
        return None
    categories = {s.interpret(mic) for s in candidates}
    if len(categories) != 1:
        return None
    return categories.pop(), candidates[0] if len(candidates) == 1 else None


def _measurement(
    rule_base: RuleBase, culture: CultureResult, organism: str, mapping: NameMapping
) -> _Measurement | None:
    """Aynı ilaç için birden çok satırda en ağır kategori (R > I > S); belirsiz MIC satırı kesin S/I'yi gölgeler. Kültürde yazılı kategori,
    yoksa MIC'in EUCAST çevirisi; MIC çevrilemezse kategori None; satır yoksa None (test edilmedi)."""
    measurements = []
    for a in culture.antibiogram:
        if normalize_name(a.antibiotic) not in _names(mapping):
            continue
        if a.result is not None:
            measurements.append(_Measurement(a.result, "culture", a.mic, None))
        elif a.mic is not None:
            c = _limit_category(rule_base, organism, mapping, a.mic)
            measurements.append(
                _Measurement(c[0], "mic", a.mic, c[1])
                if c
                else _Measurement(None, "not_tested", a.mic, None)
            )
    exact = [o for o in measurements if o.category]
    worst = max(exact, key=lambda o: _WEIGHT[o.category], default=None)
    # Why: belirsiz satır en kötü ihtimalde R'dir; kesin en kötü R ise sonuç değişmez, S/I ise
    # belirsiz satır onu gölgeleyebilir, kategori çıkarılmaz.
    if worst is not None and worst.category == "R":
        return worst
    uncertain = [o for o in measurements if o.category is None]
    return uncertain[0] if uncertain else worst


def _narrower_susceptible(
    rule_base: RuleBase, culture: CultureResult, organism: str, name: str
) -> list[str]:
    candidates = rule_base.spectrum.narrower(organism, name)
    mappings = {
        d: next(
            (e for e in rule_base.eucast_name_mapping.mapping if d in _names(e)), None
        )
        for d in candidates
    }
    return [
        d for d, e in mappings.items()
        if e is not None and (o := _measurement(rule_base, culture, organism, e)) and o.category == "S"
    ]  # fmt: skip


def _action(category: Category, narrower: list[str]) -> FindingAction:
    if category == "R":
        return FindingAction.CONTRAINDICATED
    if category == "I":
        return FindingAction.DOSE_LIMIT
    return FindingAction.WARN if narrower else FindingAction.NO_ISSUE


def _is_expected_resistance(rule_base: RuleBase, organism: str, atc: str) -> bool:
    return any(
        atc.startswith(code)
        for e in rule_base.expected_resistance.organisms if e.organism == organism
        for agent in e.agents for code in agent.atc
    )  # fmt: skip


def _finding(
    c: Resolution, organism: str, rule: str, source: str, actions, missing
) -> Finding:
    return Finding(
        check=CheckType.ANTIBIOGRAM, drugs=[c.read_name], rule=f"{organism}: {c.name} {rule}",
        source=source, action_set=actions, missing_fields=missing,
    )  # fmt: skip


def _interpret(
    organism: str,
    c: Resolution,
    category,
    source,
    narrow: list[str],
    measurement: _Measurement | None = None,
) -> EucastInterpretation:
    bound = measurement.breakpoint if measurement else None
    return EucastInterpretation(
        organism=organism, antibiotic=c.name, category=category, source=source, narrower_susceptible=narrow,
        mic=measurement.mic if measurement else None,
        s_max=bound.s_max if bound else None,
        r_above=bound.r_above if bound else None,
    )  # fmt: skip


def _rule_missing(c: Resolution, organism: str, reason: str) -> Finding:
    return _finding(c, organism, reason, _SOURCE, [FindingAction.RULE_MISSING], [])


def _drug(
    rule_base: RuleBase, culture: CultureResult, organism: str, c: Resolution
) -> tuple[EucastInterpretation | None, list[Finding]]:
    if c.atc is None or not c.atc.startswith(_ANTIBIOTIC_ATC):
        return None, []
    ek = []
    if organism not in _PAGE:
        # Why: K58 liste dışı etken: doğal direnç ve de-eskalasyon denetlenemedi, sessiz geçilmez
        ek.append(_rule_missing(c, organism, "etken EUCAST tablolarında tanımlı değil"))
    if _is_expected_resistance(rule_base, organism, c.atc):
        finding = _finding(
            c,
            organism,
            "beklenen doğal direnç (R)",
            _SOURCE_ERP,
            [FindingAction.CONTRAINDICATED],
            [],
        )
        return _interpret(organism, c, "R", "expected_resistance", []), [finding, *ek]
    mapping = next(
        (e for e in rule_base.eucast_name_mapping.mapping if e.atc == c.atc), None
    )
    if mapping is None:
        return None, [
            *ek,
            _rule_missing(c, organism, "antibiyotik EUCAST ad eşlemesinde yok"),
        ]
    narrow = _narrower_susceptible(rule_base, culture, organism, c.name)
    measurement = _measurement(rule_base, culture, organism, mapping)
    if measurement is None or measurement.category is None:
        # Why: test edilmemiş ya da MIC çevrilemedi; S, I ve R denenir (değişmezlik b)
        missing = "culture" if measurement is None else "indication"
        item_set, uncertain = action_set(
            {"category": ("S", "I", "R")}, lambda category: _action(category, narrow)
        )
        reason = (
            "kültürde test edilmedi"
            if measurement is None
            else f"MIC {measurement.mic} EUCAST'te tek kategoriye çevrilemedi"
        )
        finding = _finding(
            c, organism, reason, _SOURCE, item_set, [missing] if uncertain else []
        )
        return _interpret(organism, c, None, "not_tested", narrow, measurement), [
            finding,
            *ek,
        ]
    interpretation = _interpret(
        organism, c, measurement.category, measurement.source, narrow, measurement
    )
    action = _action(measurement.category, narrow)
    if action is FindingAction.NO_ISSUE:
        return interpretation, ek
    return interpretation, [
        _finding(
            c,
            organism,
            f"{measurement.category} ({measurement.source})",
            _SOURCE,
            [action],
            [],
        ),
        *ek,
    ]


def antibiogram_findings(
    rule_base: RuleBase, reading: Reading, resolutions: list[Resolution]
) -> tuple[list[EucastInterpretation], list[Finding]]:
    """Kültürdeki her etken × reçetedeki her antibiyotik (ATC J01, J04AB). Kültür yoksa boş.

    Etkenin beklenen doğal direnci, kültürde yazılandan önce gelir (R sayılır). Kural bulunamayan
    durumlar RULE_MISSING bulgusudur, sessiz atlanmaz.
    """
    results = [
        _drug(rule_base, culture, organism, c)
        for culture in reading.culture or []
        for organism in [
            _CANONICAL.get(normalize_name(culture.organism), culture.organism.strip())
        ]
        for c in resolutions
    ]
    return (
        [y for y, _ in results if y is not None],
        [b for _, bs in results for b in bs],
    )
