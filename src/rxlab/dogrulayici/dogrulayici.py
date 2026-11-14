"""Doğrulayıcı: bulgular → karar etiketi (K26, K30, K37, K42, K59); araca bağlı değildir."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto

from rxlab.sozlesme.arac_cikti import Bulgu, mevzuat_bulgusu_mu
from rxlab.sozlesme.etiketler import Eylem, KararEtiketi

EYLEM_ETIKET: dict[Eylem, KararEtiketi] = {
    Eylem.KONTRENDIKASYON: KararEtiketi.KONTRENDIKASYON,
    Eylem.DOZ_SINIRI: KararEtiketi.DOZ_DUZELT,
    Eylem.UYAR: KararEtiketi.UYAR,
    Eylem.UYGUN: KararEtiketi.ONAYLA,
    Eylem.VERI_SINIRLI: KararEtiketi.DEVRET,
    Eylem.MEVZUAT_UYUMSUZ: KararEtiketi.MEVZUAT_UYUMSUZ,
    Eylem.KURAL_EKSIK: KararEtiketi.DEVRET,
    Eylem.KAPSAM_DISI: KararEtiketi.DEVRET,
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
    def etiket(self) -> KararEtiketi:
        return _KADEME_ETIKET[self]


_KADEME_ETIKET = {
    Kademe.KAPSAM_DISI: KararEtiketi.DEVRET,
    Kademe.KONTRENDIKASYON: KararEtiketi.KONTRENDIKASYON,
    Kademe.DOZ_DUZELT: KararEtiketi.DOZ_DUZELT,
    Kademe.KLINIK_DEVRET: KararEtiketi.DEVRET,
    Kademe.UYAR: KararEtiketi.UYAR,
    Kademe.MEVZUAT_DEVRET: KararEtiketi.DEVRET,
    Kademe.MEVZUAT_UYUMSUZ: KararEtiketi.MEVZUAT_UYUMSUZ,
    Kademe.ONAYLA: KararEtiketi.ONAYLA,
}
_DEVRET_DISI = {e: k for k, e in _KADEME_ETIKET.items() if e is not KararEtiketi.DEVRET}

# Why: K59-1, ağırdan hafife; KAPSAM_DISI her şeyi ezer. "mevzuat DEVRET · MEVZUAT_UYUMSUZ"
# iç sırası tezde ve K59'da yazılı değil; K59'daki yazım sırası (DEVRET önce) alındı.
ONCELIK: tuple[Kademe, ...] = tuple(Kademe)

# Why: tez §6.1 klinik ağırlık; yalnız KONTRENDİKASYON ve DOZ_DÜZELT tehlikeli sayılır.
_KLINIK_AGIRLIK = {Eylem.KONTRENDIKASYON: 2, Eylem.DOZ_SINIRI: 1}
# Bir okumadaki klinik ağırlık bu değere varırsa modelin etiketi HHR olur (SOR, DEVRET,
# KONTRENDİKASYON hiç HHR değil).
_HHR_ESIGI = {
    KararEtiketi.ONAYLA: 1,
    KararEtiketi.UYAR: 1,
    KararEtiketi.MEVZUAT_UYUMSUZ: 1,
    KararEtiketi.DOZ_DUZELT: 2,
}


@dataclass(frozen=True)
class Karar:
    etiket: KararEtiketi
    belirleyen: tuple[Bulgu, ...]
    eksik: tuple[str, ...]  # etiket SOR ise istenen alanlar; değilse boş


def _kademe(bulgu: Bulgu, eylem: Eylem) -> Kademe:
    """Tek (bulgu, eylem) çiftinin kademesi; senaryo kademesi bunların en ağırıdır (D1)."""
    if eylem is Eylem.KAPSAM_DISI:
        return Kademe.KAPSAM_DISI
    etiket = EYLEM_ETIKET[eylem]
    if etiket is KararEtiketi.DEVRET:
        return (
            Kademe.MEVZUAT_DEVRET if mevzuat_bulgusu_mu(bulgu) else Kademe.KLINIK_DEVRET
        )
    return _DEVRET_DISI[etiket]


def _kademeler(bulgu: Bulgu) -> set[Kademe]:
    return {_kademe(bulgu, e) for e in bulgu.eylem_kumesi}


def _olasi_kademeler(bulgular: Sequence[Bulgu]) -> set[Kademe]:
    """Kartezyen senaryoların en ağır kademe kümesi, doğrusal zamanda.

    k bir senaryonun kademesi olabilir iff bir bulgu k'yı verebilir ve her bulgu en az k kadar
    hafif bir eylem seçebilir (bulgunun en hafif kademesi >= k)."""
    sirali = {k: i for i, k in enumerate(ONCELIK)}
    en_hafif = min(max(sirali[k] for k in _kademeler(b)) for b in bulgular)
    return {k for b in bulgular for k in _kademeler(b) if sirali[k] <= en_hafif}


def karar_ver(bulgular: Sequence[Bulgu]) -> Karar:
    if not bulgular:
        return Karar(KararEtiketi.ONAYLA, (), ())
    kademeler = _olasi_kademeler(bulgular)
    if len({k.etiket for k in kademeler}) == 1:
        # Etiket aynıysa kademeler farklı olabilir (klinik/mevzuat DEVRET): hepsi belirleyendir.
        tam = tuple(b for b in bulgular if _kademeler(b) <= kademeler)
        belirleyen = tam or tuple(b for b in bulgular if _kademeler(b) & kademeler)
        return Karar(next(iter(kademeler)).etiket, belirleyen, ())
    belirsiz = tuple(b for b in bulgular if len(b.eylem_kumesi) > 1)
    eksik = tuple(dict.fromkeys(a for b in belirsiz for a in b.eksik_alanlar))
    return Karar(KararEtiketi.SOR, belirsiz, eksik)


def tehlikeli_hata_mi(model_etiketi: KararEtiketi, bulgular: Sequence[Bulgu]) -> bool:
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
