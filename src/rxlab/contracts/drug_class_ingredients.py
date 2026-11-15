"""Sınıf → etken/ATC tablosu: sınıfla verilen etkileşimler ve alerji sınıfları (K35, K43)."""

from rxlab.contracts.base import Sozlesme
from rxlab.contracts.table_meta import TabloUstVeri


class Sinif(Sozlesme):
    """etkenler: sınıfın üyesi etken adları; atc_onekleri: ATC öneki taşıyan her ilaç üyedir."""

    etkenler: list[str]
    atc_onekleri: list[str]
    kaynak: str


class SinifEtkenTablosu(Sozlesme):
    ust: TabloUstVeri
    siniflar: dict[
        str, Sinif
    ]  # anahtar: sınıf adı, normalize_ad ile yazılmış ("penisilin")
