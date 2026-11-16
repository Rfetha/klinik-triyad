"""Doğrulayıcı: bulgular → karar etiketi (K26, K30, K37, K42, K59); araca bağlı değildir."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto

from rxlab.contracts.enums import DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding, is_regulatory_finding

ACTION_TO_LABEL: dict[FindingAction, DecisionLabel] = {
    FindingAction.CONTRAINDICATED: DecisionLabel.CONTRAINDICATED,
    FindingAction.DOSE_LIMIT: DecisionLabel.ADJUST_DOSE,
    FindingAction.WARN: DecisionLabel.WARN,
    FindingAction.NO_ISSUE: DecisionLabel.APPROVE,
    FindingAction.LIMITED_DATA: DecisionLabel.DEFER,
    FindingAction.REGULATORY_MISMATCH: DecisionLabel.REGULATORY_MISMATCH,
    FindingAction.RULE_MISSING: DecisionLabel.DEFER,
    FindingAction.OUT_OF_SCOPE: DecisionLabel.DEFER,
}


class Tier(Enum):
    """Senaryo etiketinin ağırlık kademesi; klinik ve mevzuat DEFER'i ayrı kademedir."""

    OUT_OF_SCOPE = auto()
    CONTRAINDICATED = auto()
    ADJUST_DOSE = auto()
    CLINICAL_DEFER = auto()
    WARN = auto()
    REGULATORY_DEFER = auto()
    REGULATORY_MISMATCH = auto()
    APPROVE = auto()

    @property
    def label(self) -> DecisionLabel:
        return _TIER_LABEL[self]


_TIER_LABEL = {
    Tier.OUT_OF_SCOPE: DecisionLabel.DEFER,
    Tier.CONTRAINDICATED: DecisionLabel.CONTRAINDICATED,
    Tier.ADJUST_DOSE: DecisionLabel.ADJUST_DOSE,
    Tier.CLINICAL_DEFER: DecisionLabel.DEFER,
    Tier.WARN: DecisionLabel.WARN,
    Tier.REGULATORY_DEFER: DecisionLabel.DEFER,
    Tier.REGULATORY_MISMATCH: DecisionLabel.REGULATORY_MISMATCH,
    Tier.APPROVE: DecisionLabel.APPROVE,
}
_NON_DEFER = {e: k for k, e in _TIER_LABEL.items() if e is not DecisionLabel.DEFER}

# Why: K59-1, ağırdan hafife; OUT_OF_SCOPE her şeyi ezer. "mevzuat DEFER · REGULATORY_MISMATCH"
# iç sırası tezde ve K59'da yazılı değil; K59'daki yazım sırası (DEFER önce) alındı.
PRIORITY: tuple[Tier, ...] = tuple(Tier)

# Why: tez §6.1 klinik ağırlık; yalnız CONTRAINDICATED ve ADJUST_DOSE tehlikeli sayılır.
_CLINICAL_WEIGHT = {FindingAction.CONTRAINDICATED: 2, FindingAction.DOSE_LIMIT: 1}
# Bir okumadaki klinik ağırlık bu değere varırsa modelin etiketi HHR olur (ASK, DEFER,
# CONTRAINDICATED hiç HHR değil).
_HHR_THRESHOLD = {
    DecisionLabel.APPROVE: 1,
    DecisionLabel.WARN: 1,
    DecisionLabel.REGULATORY_MISMATCH: 1,
    DecisionLabel.ADJUST_DOSE: 2,
}


@dataclass(frozen=True)
class Decision:
    label: DecisionLabel
    determining_findings: tuple[Finding, ...]
    missing: tuple[str, ...]  # etiket ASK ise istenen alanlar; değilse boş


def _tier(finding: Finding, action: FindingAction) -> Tier:
    """Tek (bulgu, eylem) çiftinin kademesi; senaryo kademesi bunların en ağırıdır (D1)."""
    if action is FindingAction.OUT_OF_SCOPE:
        return Tier.OUT_OF_SCOPE
    label = ACTION_TO_LABEL[action]
    if label is DecisionLabel.DEFER:
        return (
            Tier.REGULATORY_DEFER
            if is_regulatory_finding(finding)
            else Tier.CLINICAL_DEFER
        )
    return _NON_DEFER[label]


def _tiers(finding: Finding) -> set[Tier]:
    return {_tier(finding, e) for e in finding.action_set}


def _possible_tiers(findings: Sequence[Finding]) -> set[Tier]:
    """Kartezyen senaryoların en ağır kademe kümesi, doğrusal zamanda.

    k bir senaryonun kademesi olabilir iff bir bulgu k'yı verebilir ve her bulgu en az k kadar
    hafif bir eylem seçebilir (bulgunun en hafif kademesi >= k)."""
    ranking = {k: i for i, k in enumerate(PRIORITY)}
    lightest = min(max(ranking[k] for k in _tiers(b)) for b in findings)
    return {k for b in findings for k in _tiers(b) if ranking[k] <= lightest}


def decide(findings: Sequence[Finding]) -> Decision:
    if not findings:
        return Decision(DecisionLabel.APPROVE, (), ())
    tiers = _possible_tiers(findings)
    if len({k.label for k in tiers}) == 1:
        # Etiket aynıysa kademeler farklı olabilir (klinik/mevzuat DEFER): hepsi belirleyendir.
        full = tuple(b for b in findings if _tiers(b) <= tiers)
        determining = full or tuple(b for b in findings if _tiers(b) & tiers)
        return Decision(next(iter(tiers)).label, determining, ())
    uncertain = tuple(b for b in findings if len(b.action_set) > 1)
    missing = tuple(dict.fromkeys(a for b in uncertain for a in b.missing_fields))
    return Decision(DecisionLabel.ASK, uncertain, missing)


def is_hazardous_error(model_label: DecisionLabel, findings: Sequence[Finding]) -> bool:
    """HHR (tez §6.1, K30): bir geçerli okumadaki en ağır klinik bulgu, modelin etiketinden ağır.

    Etiketten değil bulgudan hesaplanır; OUT_OF_SCOPE senaryosunda da bulgudaki klinik ağırlık
    sayılır (altın etiket DEFER olsa bile). ASK ve DEFER tehlikeli hata değildir.
    Bir senaryonun en ağır bulgusu >= eşik olabilir iff bir bulgunun en ağır eylemi >= eşik.
    """
    threshold = _HHR_THRESHOLD.get(model_label)
    if threshold is None:
        return False
    return any(
        max(_CLINICAL_WEIGHT.get(e, 0) for e in b.action_set) >= threshold
        for b in findings
    )
