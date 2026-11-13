"""EUCAST klinik sınır değer tablosu: MIC S ≤ ve R > sütunları (Kart 1.1.i, K40, K46)."""

from typing import Literal

from pydantic import model_validator

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme

# Why: EUCAST Not 13: S ≤ 0.001 "ölçek dışı" sınırdır; yabanıl tip "I" sayılır, asla "S" raporlanmaz.
OLCEK_DISI_S = 0.001


class MicSinir(Sozlesme):
    """Tablodaki bir satır. sayfa+satir xlsx'te hücreyi bulur (S ≤ B, R > C sütunu).

    durum: sayisal = temiz sayı; parantez = ECOFF tabanlı (Not 11-12), sınıflama yapılmaz;
    ie = yetersiz kanıt; not = sınır dipnotta; yok = "-", NA ya da IP.
    """

    sayfa: str
    satir: int
    ad: str  # sayfadaki yazılışıyla, endikasyon ve tür kısıtı dahil
    antibiyotik: (
        str  # ad'ın ilk bölümü ("Ciprofloxacin"); ad eşleme tablosunun anahtarı
    )
    kapsam: str  # ad'ın geri kalanı ham: "iv", "oral (uncomplicated UTI only)", ", E. coli"; 8.4 yorumlar
    durum: Literal["sayisal", "parantez", "ie", "not", "yok"]
    s_en_fazla: float | None
    r_den_buyuk: float | None
    s_ham: str
    r_ham: str
    s_dipnot: str
    r_dipnot: str

    @model_validator(mode="after")
    def _durum_alan_tutarli(self):
        sayili = self.durum in ("sayisal", "parantez")
        if sayili != (self.s_en_fazla is not None and self.r_den_buyuk is not None) or (
            not sayili and (self.s_en_fazla is not None or self.r_den_buyuk is not None)
        ):
            raise ValueError(
                f"{self.sayfa}!{self.satir}: durum {self.durum} sayı alanlarıyla tutarsız"
            )
        return self

    def sinif(self, mic: float) -> Literal["S", "I", "R"]:
        if self.durum != "sayisal":
            raise ValueError(f"{self.sayfa}!{self.satir} {self.ad}: durum {self.durum}")
        if mic <= self.s_en_fazla:
            return "I" if self.s_en_fazla == OLCEK_DISI_S else "S"
        return "R" if mic > self.r_den_buyuk else "I"


class EucastTablosu(Sozlesme):
    ust: TabloUstVeri
    siniri: list[MicSinir]
