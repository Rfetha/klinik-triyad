"""Değişmezlik (b) için böbrek ölçüsü aralıkları (tez §3.3, K9, K21, K49)."""

from dataclasses import dataclass

from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Range, RenalMeasurement
from rxlab.tools.lab_engine import ckd_epi_2021, cockcroft_gault, kreatinin_mg_dl
from rxlab.tools.sweep import KILO_UCLARI, OLCU_ARALIGI, YAS_UCLARI

Uc = tuple[float, float]


@dataclass(frozen=True)
class BobrekAraliklari:
    """egfr ve crcl: cinsiyet adayı başına bir aralık (K ve E kopuk olabilir). eksik: Okuma alan adları."""

    kreatinin_mg_dl: Uc | None
    egfr: tuple[Uc, ...]
    crcl: tuple[Uc, ...]
    eksik: tuple[str, ...]


def _uclar(degerler) -> Uc:
    degerler = list(degerler)
    return (min(degerler), max(degerler))


def bobrek_araliklari(okuma: Reading) -> BobrekAraliklari:
    """Hesaplanan ölçü yazılı eGFR'ye üstündür (K9). Formüller yaş ve kiloda monoton: uçlar yeter (§3.3)."""
    scr = (
        kreatinin_mg_dl(okuma.kreatinin, okuma.kreatinin_birim)
        if okuma.kreatinin is not None
        else None
    )
    # Why: K68: birimi belirsiz kreatinin böbrek ölçüsünü bilinmiyor kılar. "kreatinin" da eksik
    # sayılır: kural_engine yalnız bu adı ölçü ekseninin eksiği olarak tanır.
    eksik_olcu = (
        ("kreatinin", "kreatinin_birim")
        if okuma.kreatinin is not None
        else ("kreatinin",)
    )
    if scr is not None:
        yaslar = (okuma.yas,) if okuma.yas is not None else YAS_UCLARI
        cinsiyetler = (okuma.cinsiyet,) if okuma.cinsiyet else ("K", "E")
        kilolar = (okuma.kilo_kg,) if okuma.kilo_kg is not None else KILO_UCLARI
        egfr = tuple(
            _uclar(ckd_epi_2021(scr, y, c) for y in yaslar) for c in cinsiyetler
        )
        crcl = tuple(
            _uclar(cockcroft_gault(scr, y, k, c) for y in yaslar for k in kilolar)
            for c in cinsiyetler
        )
        eksik = tuple(
            ad
            for ad, bilinen in (
                ("yas", okuma.yas),
                ("cinsiyet", okuma.cinsiyet),
                ("kilo_kg", okuma.kilo_kg),
            )
            if bilinen is None
        )
        return BobrekAraliklari((scr, scr), egfr, crcl, eksik)
    if okuma.egfr_yazili is not None:
        yazili = (okuma.egfr_yazili, okuma.egfr_yazili)
        return BobrekAraliklari(None, (yazili,), (OLCU_ARALIGI,), eksik_olcu)
    if okuma.bobrek_normal_yazili:
        return BobrekAraliklari(
            None, ((60.0, 120.0),), (OLCU_ARALIGI,), eksik_olcu
        )  # K21, K63
    return BobrekAraliklari(None, (OLCU_ARALIGI,), (OLCU_ARALIGI,), eksik_olcu)


def _birlesim(araliklar: tuple[Uc, ...]) -> Range:
    return Range(alt=min(a for a, _ in araliklar), ust=max(u for _, u in araliklar))


def bobrek_olcusu(a: BobrekAraliklari) -> RenalMeasurement:
    """Çıktı gösterimi: cinsiyet aralıklarının birleşimi (boşluk dahil); karar kümesi bunu kullanmaz."""
    return RenalMeasurement(
        kreatinin_mg_dl=Range(alt=a.kreatinin_mg_dl[0], ust=a.kreatinin_mg_dl[1])
        if a.kreatinin_mg_dl
        else None,
        egfr=_birlesim(a.egfr),
        crcl=_birlesim(a.crcl),
    )
