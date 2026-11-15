"""Değişmezlik (b) için böbrek ölçüsü aralıkları (tez §3.3, K9, K21, K49)."""

from dataclasses import dataclass

from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Range, RenalMeasurement
from rxlab.tools.lab_engine import ckd_epi_2021, cockcroft_gault, creatinine_mg_dl
from rxlab.tools.sweep import AGE_ENDPOINTS, MEASURE_RANGE, WEIGHT_ENDPOINTS

Endpoints = tuple[float, float]


@dataclass(frozen=True)
class RenalRanges:
    """egfr ve crcl: cinsiyet adayı başına bir aralık (K ve E kopuk olabilir). eksik: Okuma alan adları."""

    kreatinin_mg_dl: Endpoints | None
    egfr: tuple[Endpoints, ...]
    crcl: tuple[Endpoints, ...]
    eksik: tuple[str, ...]


def _endpoints(values) -> Endpoints:
    values = list(values)
    return (min(values), max(values))


def renal_ranges(reading: Reading) -> RenalRanges:
    """Hesaplanan ölçü yazılı eGFR'ye üstündür (K9). Formüller yaş ve kiloda monoton: uçlar yeter (§3.3)."""
    scr = (
        creatinine_mg_dl(reading.kreatinin, reading.kreatinin_birim)
        if reading.kreatinin is not None
        else None
    )
    # Why: K68: birimi belirsiz kreatinin böbrek ölçüsünü bilinmiyor kılar. "kreatinin" da eksik
    # sayılır: kural_engine yalnız bu adı ölçü ekseninin eksiği olarak tanır.
    missing_measure = (
        ("kreatinin", "kreatinin_birim")
        if reading.kreatinin is not None
        else ("kreatinin",)
    )
    if scr is not None:
        ages = (reading.yas,) if reading.yas is not None else AGE_ENDPOINTS
        sexes = (reading.cinsiyet,) if reading.cinsiyet else ("K", "E")
        weights = (
            (reading.kilo_kg,) if reading.kilo_kg is not None else WEIGHT_ENDPOINTS
        )
        egfr = tuple(_endpoints(ckd_epi_2021(scr, y, c) for y in ages) for c in sexes)
        crcl = tuple(
            _endpoints(cockcroft_gault(scr, y, k, c) for y in ages for k in weights)
            for c in sexes
        )
        missing = tuple(
            name
            for name, known in (
                ("yas", reading.yas),
                ("cinsiyet", reading.cinsiyet),
                ("kilo_kg", reading.kilo_kg),
            )
            if known is None
        )
        return RenalRanges((scr, scr), egfr, crcl, missing)
    if reading.egfr_yazili is not None:
        written = (reading.egfr_yazili, reading.egfr_yazili)
        return RenalRanges(None, (written,), (MEASURE_RANGE,), missing_measure)
    if reading.bobrek_normal_yazili:
        return RenalRanges(
            None, ((60.0, 120.0),), (MEASURE_RANGE,), missing_measure
        )  # K21, K63
    return RenalRanges(None, (MEASURE_RANGE,), (MEASURE_RANGE,), missing_measure)


def _union(ranges: tuple[Endpoints, ...]) -> Range:
    return Range(alt=min(a for a, _ in ranges), ust=max(u for _, u in ranges))


def renal_measurement(a: RenalRanges) -> RenalMeasurement:
    """Çıktı gösterimi: cinsiyet aralıklarının birleşimi (boşluk dahil); karar kümesi bunu kullanmaz."""
    return RenalMeasurement(
        kreatinin_mg_dl=Range(alt=a.kreatinin_mg_dl[0], ust=a.kreatinin_mg_dl[1])
        if a.kreatinin_mg_dl
        else None,
        egfr=_union(a.egfr),
        crcl=_union(a.crcl),
    )
