"""Her kural tablosunun ortak üst verisi (Kart 1.5, K31, K52)."""

from datetime import date

from rxlab.contracts.base import Contract


class TableMeta(Contract):
    """rule_version_date geçerliliğin başlangıcıdır; güncel tabloda valid_until None (K52)."""

    table: str
    source: str
    rule_version_date: date
    valid_until: date | None

    def is_valid_on(self, prescription_date: date) -> bool:
        return self.valid_until is None or prescription_date <= self.valid_until
