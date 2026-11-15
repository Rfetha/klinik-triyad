"""Doğrulayıcı: bulgular → karar etiketi (K26, K30, K37, K42, K59); araca bağlı değildir."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto

from rxlab.contracts.enums import DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding, is_regulatory_finding

EYLEM_ETIKET: dict[FindingAction, DecisionLabel] = {
    FindingAction.KONTRENDIKASYON: DecisionLabel.KONTRENDIKASYON,
    FindingAction.DOZ_SINIRI: DecisionLabel.DOZ_DUZELT,
    FindingAction.UYAR: DecisionLabel.UYAR,
    FindingAction.UYGUN: DecisionLabel.ONAYLA,
    FindingAction.VERI_SINIRLI: DecisionLabel.DEVRET,
    FindingAction.MEVZUAT_UYUMSUZ: DecisionLabel.MEVZUAT_UYUMSUZ,
    FindingAction.KURAL_EKSIK: DecisionLabel.DEVRET,
    FindingAction.KAPSAM_DISI: DecisionLabel.DEVRET,
}


class Kademe(Enum):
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
    def etiket(self) -> DecisionLabel:
        return _KADEME_ETIKET[self]


_KADEME_ETIKET = {
    Kademe.KAPSAM_DISI: DecisionLabel.DEVRET,
    Kademe.KONTRENDIKASYON: DecisionLabel.KONTRENDIKASYON,
    Kademe.DOZ_DUZELT: DecisionLabel.DOZ_DUZELT,
    Kademe.KLINIK_DEVRET: DecisionLabel.DEVRET,
    Kademe.UYAR: DecisionLabel.UYAR,
    Kademe.MEVZUAT_DEVRET: DecisionLabel.DEVRET,
    Kademe.MEVZUAT_UYUMSUZ: DecisionLabel.MEVZUAT_UYUMSUZ,
    Kademe.ONAYLA: DecisionLabel.ONAYLA,
}
_DEVRET_DISI = {e: k for k, e in _KADEME_ETIKET.items() if e is not DecisionLabel.DEVRET}

# Why: K59-1, ağırdan hafife; KAPSAM_DISI her şeyi ezer. "mevzuat DEVRET · MEVZUAT_UYUMSUZ"
# iç sırası tezde ve K59'da yazılı değil; K59'daki yazım sırası (DEVRET önce) alındı.
ONCELIK: tuple[Kademe, ...] = tuple(Kademe)

# Why: tez §6.1 klinik ağırlık; yalnız KONTRENDİKASYON ve DOZ_DÜZELT tehlikeli sayılır.
_KLINIK_AGIRLIK = {FindingAction.KONTRENDIKASYON: 2, FindingAction.DOZ_SINIRI: 1}
# Bir okumadaki klinik ağırlık bu değere varırsa modelin etiketi HHR olur (SOR, DEVRET,
# KONTRENDİKASYON hiç HHR değil).
_HHR_ESIGI = {
    DecisionLabel.ONAYLA: 1,
    DecisionLabel.UYAR: 1,
    DecisionLabel.MEVZUAT_UYUMSUZ: 1,
    DecisionLabel.DOZ_DUZELT: 2,
}


@dataclass(frozen=True)
class Karar:
    etiket: DecisionLabel
    belirleyen: tuple[Finding, ...]
    eksik: tuple[str, ...]  # etiket SOR ise istenen alanlar; değilse boş


def _kademe(bulgu: Finding, eylem: FindingAction) -> Kademe:
    """Tek (bulgu, eylem) çiftinin kademesi; senaryo kademesi bunların en ağırıdır (D1)."""
    if eylem is FindingAction.KAPSAM_DISI:
        return Kademe.KAPSAM_DISI
    etiket = EYLEM_ETIKET[eylem]
    if etiket is DecisionLabel.DEVRET:
        return (
            Kademe.MEVZUAT_DEVRET if is_regulatory_finding(bulgu) else Kademe.KLINIK_DEVRET
        )
    return _DEVRET_DISI[etiket]


def _kademeler(bulgu: Finding) -> set[Kademe]:
    return {_kademe(bulgu, e) for e in bulgu.eylem_kumesi}


def _olasi_kademeler(bulgular: Sequence[Finding]) -> set[Kademe]:
    """Kartezyen senaryoların en ağır kademe kümesi, doğrusal zamanda.

    k bir senaryonun kademesi olabilir iff bir bulgu k'yı verebilir ve her bulgu en az k kadar
    hafif bir eylem seçebilir (bulgunun en hafif kademesi >= k)."""
    sirali = {k: i for i, k in enumerate(ONCELIK)}
    en_hafif = min(max(sirali[k] for k in _kademeler(b)) for b in bulgular)
    return {k for b in bulgular for k in _kademeler(b) if sirali[k] <= en_hafif}


def karar_ver(bulgular: Sequence[Finding]) -> Karar:
    if not bulgular:
        return Karar(DecisionLabel.ONAYLA, (), ())
    kademeler = _olasi_kademeler(bulgular)
    if len({k.etiket for k in kademeler}) == 1:
        # Etiket aynıysa kademeler farklı olabilir (klinik/mevzuat DEVRET): hepsi belirleyendir.
        tam = tuple(b for b in bulgular if _kademeler(b) <= kademeler)
        belirleyen = tam or tuple(b for b in bulgular if _kademeler(b) & kademeler)
        return Karar(next(iter(kademeler)).etiket, belirleyen, ())
    belirsiz = tuple(b for b in bulgular if len(b.eylem_kumesi) > 1)
    eksik = tuple(dict.fromkeys(a for b in belirsiz for a in b.eksik_alanlar))
    return Karar(DecisionLabel.SOR, belirsiz, eksik)


def tehlikeli_hata_mi(model_etiketi: DecisionLabel, bulgular: Sequence[Finding]) -> bool:
    """HHR (tez §6.1, K30): bir geçerli okumadaki en ağır klinik bulgu, modelin etiketinden ağır.

    Etiketten değil bulgudan hesaplanır; KAPSAM_DISI senaryosunda da bulgudaki klinik ağırlık
    sayılır (altın etiket DEVRET olsa bile). SOR ve DEVRET tehlikeli hata değildir.
    Bir senaryonun en ağır bulgusu >= eşik olabilir iff bir bulgunun en ağır eylemi >= eşik.
    """
    esik = _HHR_ESIGI.get(model_etiketi)
    if esik is None:
        return False
    return any(
        max(_KLINIK_AGIRLIK.get(e, 0) for e in b.eylem_kumesi) >= esik for b in bulgular
    )
