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

    creatinine_mg_dl: Endpoints | None
    egfr: tuple[Endpoints, ...]
    crcl: tuple[Endpoints, ...]
    missing: tuple[str, ...]


def _endpoints(values) -> Endpoints:
    values = list(values)
    return (min(values), max(values))


def renal_ranges(reading: Reading) -> RenalRanges:
    """Hesaplanan ölçü yazılı eGFR'ye üstündür (K9). Formüller yaş ve kiloda monoton: uçlar yeter (§3.3)."""
    scr = (
        creatinine_mg_dl(reading.creatinine, reading.creatinine_unit)
        if reading.creatinine is not None
        else None
    )
    # Why: K68: birimi belirsiz kreatinin böbrek ölçüsünü bilinmiyor kılar. "kreatinin" da eksik
    # sayılır: kural_engine yalnız bu adı ölçü ekseninin eksiği olarak tanır.
    missing_measure = (
        ("creatinine", "creatinine_unit")
        if reading.creatinine is not None
        else ("creatinine",)
    )
    if scr is not None:
        ages = (reading.age,) if reading.age is not None else AGE_ENDPOINTS
        sexes = (reading.sex,) if reading.sex else ("K", "E")
        weights = (
            (reading.weight_kg,) if reading.weight_kg is not None else WEIGHT_ENDPOINTS
        )
        egfr = tuple(_endpoints(ckd_epi_2021(scr, y, c) for y in ages) for c in sexes)
        crcl = tuple(
            _endpoints(cockcroft_gault(scr, y, k, c) for y in ages for k in weights)
            for c in sexes
        )
        missing = tuple(
            name
            for name, known in (
                ("age", reading.age),
                ("sex", reading.sex),
                ("weight_kg", reading.weight_kg),
            )
            if known is None
        )
        return RenalRanges((scr, scr), egfr, crcl, missing)
    if reading.egfr_stated is not None:
        written = (reading.egfr_stated, reading.egfr_stated)
        return RenalRanges(None, (written,), (MEASURE_RANGE,), missing_measure)
    if reading.renal_normal_stated:
        return RenalRanges(
            None, ((60.0, 120.0),), (MEASURE_RANGE,), missing_measure
        )  # K21, K63
    return RenalRanges(None, (MEASURE_RANGE,), (MEASURE_RANGE,), missing_measure)


def _union(ranges: tuple[Endpoints, ...]) -> Range:
    return Range(lower=min(a for a, _ in ranges), upper=max(u for _, u in ranges))


def renal_measurement(a: RenalRanges) -> RenalMeasurement:
    """Çıktı gösterimi: cinsiyet aralıklarının birleşimi (boşluk dahil); karar kümesi bunu kullanmaz."""
    return RenalMeasurement(
        creatinine_mg_dl=Range(lower=a.creatinine_mg_dl[0], upper=a.creatinine_mg_dl[1])
        if a.creatinine_mg_dl
        else None,
        egfr=_union(a.egfr),
        crcl=_union(a.crcl),
    )
