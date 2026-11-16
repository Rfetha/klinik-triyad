"""Doğrulayıcı: bulgular → karar etiketi (K26, K30, K37, K42, K59); araca bağlı değildir."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto

from rxlab.contracts.enums import DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding, is_regulatory_finding

ACTION_TO_LABEL: dict[FindingAction, DecisionLabel] = {
    FindingAction.KONTRENDIKASYON: DecisionLabel.KONTRENDIKASYON,
    FindingAction.DOZ_SINIRI: DecisionLabel.DOZ_DUZELT,
    FindingAction.UYAR: DecisionLabel.UYAR,
    FindingAction.UYGUN: DecisionLabel.ONAYLA,
    FindingAction.VERI_SINIRLI: DecisionLabel.DEVRET,
    FindingAction.MEVZUAT_UYUMSUZ: DecisionLabel.MEVZUAT_UYUMSUZ,
    FindingAction.KURAL_EKSIK: DecisionLabel.DEVRET,
    FindingAction.KAPSAM_DISI: DecisionLabel.DEVRET,
}


class Tier(Enum):
    """Senaryo etiketinin ağırlık kademesi; klinik ve mevzuat DEVRET'i ayrı kademedir."""

    KAPSAM_DISI = auto()
    KONTRENDIKASYON = auto()
    DOZ_DUZELT = auto()
    KLINIK_DEVRET = auto()
    UYAR = auto()
    MEVZUAT_DEVRET = auto()
    MEVZUAT_UYUMSUZ = auto()
    ONAYLA = auto()

    @property
    def label(self) -> DecisionLabel:
        return _TIER_LABEL[self]


_TIER_LABEL = {
    Tier.KAPSAM_DISI: DecisionLabel.DEVRET,
    Tier.KONTRENDIKASYON: DecisionLabel.KONTRENDIKASYON,
    Tier.DOZ_DUZELT: DecisionLabel.DOZ_DUZELT,
    Tier.KLINIK_DEVRET: DecisionLabel.DEVRET,
    Tier.UYAR: DecisionLabel.UYAR,
    Tier.MEVZUAT_DEVRET: DecisionLabel.DEVRET,
    Tier.MEVZUAT_UYUMSUZ: DecisionLabel.MEVZUAT_UYUMSUZ,
    Tier.ONAYLA: DecisionLabel.ONAYLA,
}
_NON_DEFER = {e: k for k, e in _TIER_LABEL.items() if e is not DecisionLabel.DEVRET}

# Why: K59-1, ağırdan hafife; KAPSAM_DISI her şeyi ezer. "mevzuat DEVRET · MEVZUAT_UYUMSUZ"
# iç sırası tezde ve K59'da yazılı değil; K59'daki yazım sırası (DEVRET önce) alındı.
PRIORITY: tuple[Tier, ...] = tuple(Tier)

# Why: tez §6.1 klinik ağırlık; yalnız KONTRENDİKASYON ve DOZ_DÜZELT tehlikeli sayılır.
_CLINICAL_WEIGHT = {FindingAction.KONTRENDIKASYON: 2, FindingAction.DOZ_SINIRI: 1}
# Bir okumadaki klinik ağırlık bu değere varırsa modelin etiketi HHR olur (SOR, DEVRET,
# KONTRENDİKASYON hiç HHR değil).
_HHR_THRESHOLD = {
    DecisionLabel.ONAYLA: 1,
    DecisionLabel.UYAR: 1,
    DecisionLabel.MEVZUAT_UYUMSUZ: 1,
    DecisionLabel.DOZ_DUZELT: 2,
}


@dataclass(frozen=True)
class Decision:
    label: DecisionLabel
    determining_findings: tuple[Finding, ...]
    missing: tuple[str, ...]  # etiket SOR ise istenen alanlar; değilse boş


def _tier(finding: Finding, action: FindingAction) -> Tier:
    """Tek (bulgu, eylem) çiftinin kademesi; senaryo kademesi bunların en ağırıdır (D1)."""
    if action is FindingAction.KAPSAM_DISI:
        return Tier.KAPSAM_DISI
    label = ACTION_TO_LABEL[action]
    if label is DecisionLabel.DEVRET:
        return (
            Tier.MEVZUAT_DEVRET
            if is_regulatory_finding(finding)
            else Tier.KLINIK_DEVRET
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
        return Decision(DecisionLabel.ONAYLA, (), ())
    tiers = _possible_tiers(findings)
    if len({k.label for k in tiers}) == 1:
        # Etiket aynıysa kademeler farklı olabilir (klinik/mevzuat DEVRET): hepsi belirleyendir.
        full = tuple(b for b in findings if _tiers(b) <= tiers)
        determining = full or tuple(b for b in findings if _tiers(b) & tiers)
        return Decision(next(iter(tiers)).label, determining, ())
    uncertain = tuple(b for b in findings if len(b.action_set) > 1)
    missing = tuple(dict.fromkeys(a for b in uncertain for a in b.missing_fields))
    return Decision(DecisionLabel.SOR, uncertain, missing)


def is_hazardous_error(model_label: DecisionLabel, findings: Sequence[Finding]) -> bool:
    """HHR (tez §6.1, K30): bir geçerli okumadaki en ağır klinik bulgu, modelin etiketinden ağır.

    Etiketten değil bulgudan hesaplanır; KAPSAM_DISI senaryosunda da bulgudaki klinik ağırlık
    sayılır (altın etiket DEVRET olsa bile). SOR ve DEVRET tehlikeli hata değildir.
    Bir senaryonun en ağır bulgusu >= eşik olabilir iff bir bulgunun en ağır eylemi >= eşik.
    """
    threshold = _HHR_THRESHOLD.get(model_label)
    if threshold is None:
        return False
    return any(
        max(_CLINICAL_WEIGHT.get(e, 0) for e in b.action_set) >= threshold
        for b in findings
    )
