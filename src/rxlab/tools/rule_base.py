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
from rxlab.text import normalize_name


@dataclass(frozen=True)
class RuleBase:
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
    _kub_index: dict[str, KubRule] = field(init=False, repr=False, compare=False)
    _correction_index: dict[int, DrugCorrection] = field(
        init=False, repr=False, compare=False
    )
    _inconsistent_barcodes: frozenset[int] = field(
        init=False, repr=False, compare=False
    )
    _out_of_audit_barcodes: frozenset[int] = field(
        init=False, repr=False, compare=False
    )

    def __post_init__(self):
        # KubTable yinelenen etkeni zaten reddeder (K8); indeks güvenle kurulur
        index = {normalize_name(k.etken): k for k in self.kub.kurallar}
        object.__setattr__(self, "_kub_index", index)
        object.__setattr__(
            self,
            "ilac_kimlik",
            DrugIdentityRawTable(
                ust=self.ilac.ust, urunler=[u.raw_product() for u in self.ilac.urunler]
            ),
        )
        correction = {
            u.barkod: DrugCorrection(
                barkod=u.barkod, ad=u.onayli.ad, atc=u.onayli.atc, ek_atc=u.onayli.ek_atc,
                grup_kodu=u.onayli.grup_kodu, etkenler=u.onayli.etkenler,
                gerekce=u.onayli.gerekce,
            )
            for u in self.ilac.urunler
            if u.onayli
        }  # fmt: skip
        object.__setattr__(self, "_correction_index", correction)
        # Why: onaylı düzeltmesi olan ürün kimlik çözümünden çıkarılmaz (K60, K64)
        for name, drug_class in (
            ("_inconsistent_barcodes", "tutarsiz"),
            ("_out_of_audit_barcodes", "denetim_disi"),
        ):
            object.__setattr__(
                self, name,
                frozenset(u.barkod for u in self.ilac.urunler if u.sinif == drug_class),
            )  # fmt: skip

    @classmethod
    def load(
        cls,
        rule_dir: Path,
        kub_file: Path,
        drug_class_ingredient_file: Path,
        drug_file: Path,
    ) -> "RuleBase":
        """İlaç kimliği, onaylı düzeltmeler ve tutarlılık sınıfı yalnız birleşik dosyadan gelir (K89)."""

        def read(model, dosya: Path):
            try:
                return model.model_validate_json(dosya.read_bytes())
            except ValidationError as hata:
                raise ValueError(f"{dosya}: {hata}") from hata

        return cls(
            ilac=read(DrugIdentityTable, drug_file),
            ek4d=read(Ek4dTable, rule_dir / "ek4d.json"),
            ek4d_atc=read(Ek4dAtcTable, rule_dir / "ek4d_atc.json"),
            ek4e=read(Ek4eTable, rule_dir / "ek4e.json"),
            ozarda=read(OzardaTable, rule_dir / "ozarda.json"),
            kub=read(KubTable, kub_file),
            sinif_etken=read(DrugClassIngredientTable, drug_class_ingredient_file),
            eucast=read(EucastTable, rule_dir / "eucast.json"),
            eucast_ad_esleme=read(
                NameMappingTable, rule_dir / "eucast_name_mapping.json"
            ),
            spektrum=read(SpectrumTable, rule_dir / "spectrum_table.json"),
            beklenen_direnc=read(
                ExpectedResistanceTable, rule_dir / "expected_resistance_manual.json"
            ),
        )

    def table_metas(self) -> list[TableMeta]:
        return [
            t.ust
            for t in (
                self.ilac_kimlik, self.ek4d, self.ek4d_atc, self.ek4e, self.ozarda, self.kub,
            )
        ]  # fmt: skip

    def reading_table_metas(self, reading: Reading) -> list[TableMeta]:
        """Okumanın dayandığı tablolar: antibiyogram tabloları yalnız kültür varsa sayılır (K52, K40)."""
        if not reading.kultur:
            return self.table_metas()
        antibiogram = (
            self.eucast, self.eucast_ad_esleme, self.spektrum, self.beklenen_direnc,
        )  # fmt: skip
        return [*self.table_metas(), *(t.ust for t in antibiogram)]

    def kub_rule(self, ingredient: str) -> KubRule | None:
        """etken, normalize_name edilmiş ad (Resolution.etkenler öğesi)."""
        return self._kub_index.get(ingredient)

    def kub_ingredients(self) -> frozenset[str]:
        return frozenset(self._kub_index)

    def correction(self, barcode: int) -> DrugCorrection | None:
        """Onaylı elle düzeltme (K60); atc ve etkenler düzeltilmiş değerlerdir."""
        return self._correction_index.get(barcode)

    def is_unapproved_inconsistent(self, barcode: int) -> bool:
        """Etken ↔ ATC tutarsız ve onaylı düzeltmesi yok: kimlik çözülmüş sayılmaz (K60)."""
        return (
            barcode in self._inconsistent_barcodes
            and barcode not in self._correction_index
        )

    def is_out_of_audit(self, barcode: int) -> bool:
        """WHO adı grup adı, ATC doğrulanamıyor ve onaylı düzeltmesi yok: kimlik çözülmüş sayılmaz (K64)."""
        return (
            barcode in self._out_of_audit_barcodes
            and barcode not in self._correction_index
        )
