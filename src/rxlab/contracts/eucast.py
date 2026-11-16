"""EUCAST klinik sınır değer tablosu: MIC S ≤ ve R > sütunları (Kart 1.1.i, K40, K46)."""

from typing import Literal

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

# Why: EUCAST Not 13: S ≤ 0.001 "ölçek dışı" sınırdır; yabanıl tip "I" sayılır, asla "S" raporlanmaz.
OFF_SCALE_S = 0.001


class MicBreakpoint(Contract):
    """Tablodaki bir satır. page+row xlsx'te hücreyi bulur (S ≤ B, R > C sütunu).

    status: numeric = temiz sayı; parenthesis = ECOFF tabanlı (Not 11-12), sınıflama yapılmaz;
    ie = yetersiz kanıt; note = sınır dipnotta; none = "-", NA ya da IP.
    """

    page: str
    row: int
    name: str  # sayfadaki yazılışıyla, endikasyon ve tür kısıtı dahil
    antibiotic: str  # ad'ın ilk bölümü ("Ciprofloxacin"); ad eşleme tablosunun anahtarı
    scope: str  # ad'ın geri kalanı ham: "iv", "oral (uncomplicated UTI only)", ", E. coli"; 8.4 yorumlar
    status: Literal["numeric", "parenthesis", "ie", "note", "none"]
    s_max: float | None
    r_above: float | None
    s_raw: str
    r_raw: str
    s_footnote: str
    r_footnote: str

    @model_validator(mode="after")
    def _status_field_consistent(self):
        is_numeric = self.status in ("numeric", "parenthesis")
        if (self.s_max is not None, self.r_above is not None) != (
            is_numeric,
            is_numeric,
        ):
            raise ValueError(
                f"{self.page}!{self.row}: status {self.status} sayı alanlarıyla tutarsız"
            )
        return self

    def interpret(self, mic: float) -> Literal["S", "I", "R"]:
        if self.status != "numeric":
            raise ValueError(
                f"{self.page}!{self.row} {self.name}: status {self.status}"
            )
        if mic <= self.s_max:
            return "I" if self.s_max == OFF_SCALE_S else "S"
        return "R" if mic > self.r_above else "I"


class EucastTable(Contract):
    meta: TableMeta
    breakpoints: list[MicBreakpoint]
