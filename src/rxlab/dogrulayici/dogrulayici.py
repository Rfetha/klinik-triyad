"""Doğrulayıcı: bulgular → karar etiketi (K26, K30, K37, K42, K59); araca bağlı değildir."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from itertools import product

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

# Why: K59-1. (etiket, mevzuat_mi) kademeleri, ağırdan hafife. KAPSAM_DISI bu sıranın dışında,
# her şeyi ezer. Aynı kademedeki "mevzuat DEVRET · MEVZUAT_UYUMSUZ" ikilisinin iç sırası
# tezde ve K59'da yazılı değil; K59'daki yazım sırası alındı.
ONCELIK: tuple[tuple[KararEtiketi, bool], ...] = (
    (KararEtiketi.KONTRENDIKASYON, False),
    (KararEtiketi.DOZ_DUZELT, False),
    (KararEtiketi.DEVRET, False),
    (KararEtiketi.UYAR, False),
    (KararEtiketi.DEVRET, True),
    (KararEtiketi.MEVZUAT_UYUMSUZ, True),
    (KararEtiketi.ONAYLA, False),
)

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

Senaryo = tuple[tuple[Bulgu, Eylem], ...]


@dataclass(frozen=True)
class Karar:
    etiket: KararEtiketi
    belirleyen: tuple[Bulgu, ...]
    eksik: tuple[str, ...]  # etiket SOR ise istenen alanlar; değilse boş


def _senaryolar(bulgular: Sequence[Bulgu]) -> Iterator[Senaryo]:
    """Her bulgudan bir eylem seçilen bütün olası okumalar (D1)."""
    return product(*(tuple((b, e) for e in b.eylem_kumesi) for b in bulgular))


KAPSAM_KADEMESI = -1  # KAPSAM_DISI ONCELIK'in dışında, her şeyi ezer


def _kademe(bulgu: Bulgu, eylem: Eylem) -> int:
    if eylem is Eylem.KAPSAM_DISI:
        return KAPSAM_KADEMESI
    etiket = EYLEM_ETIKET[eylem]
    mevzuat = etiket is KararEtiketi.MEVZUAT_UYUMSUZ or (
        etiket is KararEtiketi.DEVRET and mevzuat_bulgusu_mu(bulgu)
    )
    return ONCELIK.index((etiket, mevzuat))


def _etiket(kademe: int) -> KararEtiketi:
    return KararEtiketi.DEVRET if kademe == KAPSAM_KADEMESI else ONCELIK[kademe][0]


def karar_ver(bulgular: Sequence[Bulgu]) -> Karar:
    if not bulgular:
        return Karar(KararEtiketi.ONAYLA, (), ())
    kademeler = {min(_kademe(b, e) for b, e in s) for s in _senaryolar(bulgular)}
    etiketler = {_etiket(k) for k in kademeler}
    if len(etiketler) == 1:
        # Kademeler farklı ama etiket aynıysa (klinik/mevzuat DEVRET) en ağır kademe gerekçe olur.
        kazanan = min(kademeler)
        belirleyen = tuple(
            b for b in bulgular if {_kademe(b, e) for e in b.eylem_kumesi} == {kazanan}
        )
        return Karar(_etiket(kazanan), belirleyen, ())
    belirsiz = tuple(b for b in bulgular if len(b.eylem_kumesi) > 1)
    eksik = tuple(dict.fromkeys(a for b in belirsiz for a in b.eksik_alanlar))
    return Karar(KararEtiketi.SOR, belirsiz, eksik)


def tehlikeli_hata_mi(model_etiketi: KararEtiketi, bulgular: Sequence[Bulgu]) -> bool:
    """HHR (tez §6.1, K30): bir geçerli okumadaki en ağır klinik bulgu, modelin etiketinden ağır.

    Etiketten değil bulgudan hesaplanır; KAPSAM_DISI senaryosunda da bulgudaki klinik ağırlık
    sayılır (altın etiket DEVRET olsa bile). SOR ve DEVRET tehlikeli hata değildir.
    """
    esik = _HHR_ESIGI.get(model_etiketi)
    if esik is None:
        return False
    return any(
        max((_KLINIK_AGIRLIK.get(e, 0) for _, e in s), default=0) >= esik
        for s in _senaryolar(bulgular)
    )
