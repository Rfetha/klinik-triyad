"""ilaclardb etken ↔ ATC tutarlılık denetimi çıktısı (K60)."""

from typing import Literal

from pydantic import Field, model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

# kub_ingredient: etken KÜB ile doğrulandı, ATC doğrulanmadı (K71); araç etkeni kullanır, ATC'si onay oturumunda sorulur
ConsistencyClass = Literal[
    "consistent",
    "inconsistent",
    "uncertain",
    "out_of_audit",
    "not_audited",
    "kub_ingredient",
]


KubStatus = Literal["equal", "different", "out_of_evidence", "not_found", "unreachable"]


class KubEvidence(Contract):
    """Ürünün KENDİ KÜB'ünün "Etkin madde" kümesi (K64); yalnız `equal` tutarlılık kanıtıdır."""

    status: KubStatus
    step: str = ""  # TİTCK ürün adı eşlemesinin adımı (exact | prefix | brand_form)
    file: str = ""  # kullanılan KÜB txt dosyası; birden çok belgede ilki
    set: list[str] = Field(default_factory=list)  # KÜB'ten çıkan etkin madde adları
    reason: str = ""
    sibling: bool = False  # brand_form adımında ürünün gücü ya da formu eşleşen kayıtla tutmuyor: kardeş KÜB (K71)


class Audit(Contract):
    """Bir etken + ATC çiftinin denetim hükmü ve dayanağı."""

    consistency_class: ConsistencyClass
    reason: str
    evidence: str  # who | titck | kub | yok
    who_name: str  # ATC kodunun WHO adı; yoksa boş
    titck_ingredient: list[str] = Field(default_factory=list)
    titck_step: str = ""


class ProductAudit(Contract):
    """Ürün başına denetim: `raw` ilaclardb etkeni + ATC'si (sayımların kaynağı); `corrected`
    yalnız onaylı düzeltmesi olan üründe, düzeltilmiş etken + ATC için (KÜB adımı uygulanmaz)."""

    barcode: int
    raw: Audit
    corrected: Audit | None = None


class ProductResult(Contract):
    barcode: int
    name: str
    atc: str
    ingredients: list[str]
    who_name: str  # ATC kodunun WHO adı
    reason: str  # no_match | partial_match | near_match | ...
    titck_step: str = (
        ""  # exact | prefix | brand_form | brand_second | brand; eşleşme yoksa boş
    )
    evidence: str = "who"  # kararı veren kaynak: "who" | "titck" | "none"
    titck_ingredient: list[str] = Field(
        default_factory=list
    )  # TİTCK etkin maddeleri; eşleşme yoksa boş
    kub: KubEvidence | None = None  # KÜB kanıtı hesaplandıysa (sources/kub varken)


class KubResult(Contract):
    """Sınıfı KÜB ile değişen ya da listede yer almayan (tutarlı/not_audited) ürünün KÜB kanıtı."""

    barcode: int
    name: str
    previous_class: ConsistencyClass
    kub: KubEvidence


AtcStatus = Literal[
    "single_code",
    "multiple_codes",
    "no_matching_code",
    "multi_ingredient",
    "no_ingredient",
    "not_a_drug",
    "who_group_code_valid",  # ATC WHO'da 4./5. düzeyde sonlanan geçerli koddur; tamamlanması gerekmez
]


class AtcSuggestion(Contract):
    """ATC'si 7 karakter olmayan ürün için önerilen tamamlama (K64); onaysız, düzeltme tablosuna yazılmaz."""

    barcode: int
    name: str
    atc: str  # ilaclardb'deki eksik ATC (4 ya da 5 karakter)
    ingredients: list[str]
    status: AtcStatus
    codes: dict[str, str] = Field(
        default_factory=dict
    )  # önekle başlayan ve etken adına uyan WHO kodu → WHO adı
    group_name: str = ""  # who_group_code_valid ise kodun WHO grup adı


class DrugConsistencyTable(Contract):
    meta: TableMeta
    counts: dict[ConsistencyClass, int]
    unaudited_reasons: dict[
        str, int
    ]  # no_ingredient | atc_not_7_chars | who_name_missing
    inconsistent: list[ProductResult]
    uncertain: list[ProductResult]
    consistent_evidence: dict[str, int] = Field(
        default_factory=dict
    )  # who | titck:<adim> → kayıt
    out_of_audit: list[ProductResult] = Field(
        default_factory=list
    )  # WHO adı grup adı, TİTCK da karar veremedi
    atc_suggestions: list[AtcSuggestion] = Field(
        default_factory=list
    )  # atc_not_7_chars ve etkensiz ürünler için tamamlama önerisi
    relies_on_shortcut: dict[str, list[int]] = Field(
        default_factory=dict
    )  # yöntem kısayolu (WHO eşanlamı değil, K67) → tutarlı sayılan ürün barkodları
    kub_evidence_available: Literal["present", "none"] = (
        "none"  # "none": sources/kub bulunamadı, adım atlandı
    )
    kub_results: list[KubResult] = Field(
        default_factory=list
    )  # sınıfı KÜB ile tutarlı olan + not_audited ürünler; inconsistent/uncertain/out_of_audit listelerinde kub alanı
    kub_measurement: dict[str, dict[str, int]] = Field(
        default_factory=dict
    )  # önceki sınıf → KÜB durumu → ürün sayısı (kapsam)
    products: list[ProductAudit] = Field(
        default_factory=list
    )  # ürün başına son sınıf (K89); counts bunun özetidir


KubMismatchClass = Literal["real_ingredient_error", "parser_error", "normalization"]


class KubMismatchDecision(Contract):
    """ "Tutarlı ama KÜB farklı" ürünün KÜB Bölüm 2'ye karşı elle sınıfı (K71)."""

    barcode: int
    name: str
    mismatch_class: KubMismatchClass  # real_ingredient_error | parser_error | normalization (tuz/eş ad, etken doğru)
    rationale: str
    kub_active_ingredient_line: str = (
        ""  # KÜB'den alıntı; real_ingredient_error için zorunlu
    )

    @model_validator(mode="after")
    def _quote_required(self) -> "KubMismatchDecision":
        if (
            self.mismatch_class == "real_ingredient_error"
            and not self.kub_active_ingredient_line
        ):
            raise ValueError(
                "real_ingredient_error için KÜB etkin madde alıntısı gerekir"
            )
        return self


class KubMismatchManualTable(Contract):
    """rules/archive/drug_kub_mismatch_approved.json; kullanıcı 2.8 onayına kadar `approval` pending kalır."""

    meta: TableMeta
    approval: Literal["pending", "approved"] = "pending"
    decisions: list[KubMismatchDecision]
