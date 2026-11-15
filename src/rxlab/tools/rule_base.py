"""Aracın kural tabanı: açıkça geçirilen, değiştirilemez; global durum yok (anti-pattern §10)."""

from dataclasses import dataclass, field
from pathlib import Path

from pydantic import ValidationError

from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.drug_correction import DrugCorrection
from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.ek4d import Ek4dTable
from rxlab.contracts.ek4d_atc import Ek4dAtcTable
from rxlab.contracts.ek4e import Ek4eTable
from rxlab.contracts.eucast import EucastTable
from rxlab.contracts.eucast_name_mapping import NameMappingTable
from rxlab.contracts.expected_resistance import ExpectedResistanceTable
from rxlab.contracts.kub import KubRule, KubTable
from rxlab.contracts.ozarda import OzardaTable
from rxlab.contracts.reading import Reading
from rxlab.contracts.spectrum import SpectrumTable
from rxlab.contracts.table_meta import TableMeta
from rxlab.text import normalize_ad


@dataclass(frozen=True)
class KuralTabani:
    ilac: DrugIdentityTable
    ek4d: Ek4dTable
    ek4d_atc: Ek4dAtcTable
    ek4e: Ek4eTable
    ozarda: OzardaTable
    kub: KubTable
    sinif_etken: DrugClassIngredientTable
    eucast: EucastTable
    eucast_ad_esleme: NameMappingTable
    spektrum: SpectrumTable
    beklenen_direnc: ExpectedResistanceTable
    ilac_kimlik: DrugIdentityRawTable = field(init=False, repr=False, compare=False)
    _kub_indeks: dict[str, KubRule] = field(init=False, repr=False, compare=False)
    _duzeltme_indeks: dict[int, DrugCorrection] = field(
        init=False, repr=False, compare=False
    )
    _tutarsiz_barkodlar: frozenset[int] = field(init=False, repr=False, compare=False)
    _denetim_disi_barkodlar: frozenset[int] = field(
        init=False, repr=False, compare=False
    )

    def __post_init__(self):
        # KubTable yinelenen etkeni zaten reddeder (K8); indeks güvenle kurulur
        indeks = {normalize_ad(k.etken): k for k in self.kub.kurallar}
        object.__setattr__(self, "_kub_indeks", indeks)
        object.__setattr__(
            self,
            "ilac_kimlik",
            DrugIdentityRawTable(
                ust=self.ilac.ust, urunler=[u.raw_product() for u in self.ilac.urunler]
            ),
        )
        duzeltme = {
            u.barkod: DrugCorrection(
                barkod=u.barkod, ad=u.onayli.ad, atc=u.onayli.atc, ek_atc=u.onayli.ek_atc,
                grup_kodu=u.onayli.grup_kodu, etkenler=u.onayli.etkenler,
                gerekce=u.onayli.gerekce,
            )
            for u in self.ilac.urunler
            if u.onayli
        }  # fmt: skip
        object.__setattr__(self, "_duzeltme_indeks", duzeltme)
        # Why: onaylı düzeltmesi olan ürün kimlik çözümünden çıkarılmaz (K60, K64)
        for ad, sinif in (
            ("_tutarsiz_barkodlar", "tutarsiz"),
            ("_denetim_disi_barkodlar", "denetim_disi"),
        ):
            object.__setattr__(
                self, ad,
                frozenset(u.barkod for u in self.ilac.urunler if u.sinif == sinif),
            )  # fmt: skip

    @classmethod
    def yukle(
        cls,
        kural_dizini: Path,
        kub_dosyasi: Path,
        sinif_etken_dosyasi: Path,
        ilac_dosyasi: Path,
    ) -> "KuralTabani":
        """İlaç kimliği, onaylı düzeltmeler ve tutarlılık sınıfı yalnız birleşik dosyadan gelir (K89)."""

        def oku(model, dosya: Path):
            try:
                return model.model_validate_json(dosya.read_bytes())
            except ValidationError as hata:
                raise ValueError(f"{dosya}: {hata}") from hata

        return cls(
            ilac=oku(DrugIdentityTable, ilac_dosyasi),
            ek4d=oku(Ek4dTable, kural_dizini / "ek4d.json"),
            ek4d_atc=oku(Ek4dAtcTable, kural_dizini / "ek4d_atc.json"),
            ek4e=oku(Ek4eTable, kural_dizini / "ek4e.json"),
            ozarda=oku(OzardaTable, kural_dizini / "ozarda.json"),
            kub=oku(KubTable, kub_dosyasi),
            sinif_etken=oku(DrugClassIngredientTable, sinif_etken_dosyasi),
            eucast=oku(EucastTable, kural_dizini / "eucast.json"),
            eucast_ad_esleme=oku(
                NameMappingTable, kural_dizini / "eucast_name_mapping.json"
            ),
            spektrum=oku(SpectrumTable, kural_dizini / "spectrum_table.json"),
            beklenen_direnc=oku(
                ExpectedResistanceTable, kural_dizini / "expected_resistance_manual.json"
            ),
        )

    def ust_veriler(self) -> list[TableMeta]:
        return [
            t.ust
            for t in (
                self.ilac_kimlik, self.ek4d, self.ek4d_atc, self.ek4e, self.ozarda, self.kub,
            )
        ]  # fmt: skip

    def okuma_ust_veriler(self, okuma: Reading) -> list[TableMeta]:
        """Okumanın dayandığı tablolar: antibiyogram tabloları yalnız kültür varsa sayılır (K52, K40)."""
        if not okuma.kultur:
            return self.ust_veriler()
        antibiyogram = (
            self.eucast, self.eucast_ad_esleme, self.spektrum, self.beklenen_direnc,
        )  # fmt: skip
        return [*self.ust_veriler(), *(t.ust for t in antibiyogram)]

    def kub_kurali(self, etken: str) -> KubRule | None:
        """etken, normalize_ad edilmiş ad (Cozum.etkenler öğesi)."""
        return self._kub_indeks.get(etken)

    def kub_etkenleri(self) -> frozenset[str]:
        return frozenset(self._kub_indeks)

    def duzeltme(self, barkod: int) -> DrugCorrection | None:
        """Onaylı elle düzeltme (K60); atc ve etkenler düzeltilmiş değerlerdir."""
        return self._duzeltme_indeks.get(barkod)

    def onaysiz_tutarsiz_mi(self, barkod: int) -> bool:
        """Etken ↔ ATC tutarsız ve onaylı düzeltmesi yok: kimlik çözülmüş sayılmaz (K60)."""
        return (
            barkod in self._tutarsiz_barkodlar and barkod not in self._duzeltme_indeks
        )

    def denetim_disi_mi(self, barkod: int) -> bool:
        """WHO adı grup adı, ATC doğrulanamıyor ve onaylı düzeltmesi yok: kimlik çözülmüş sayılmaz (K64)."""
        return (
            barkod in self._denetim_disi_barkodlar
            and barkod not in self._duzeltme_indeks
        )
