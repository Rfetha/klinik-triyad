"""ilaclardb etken ↔ ATC tutarlılık denetimi çıktısı (K60)."""

from typing import Literal

from pydantic import Field, model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

# kub_etken: etken KÜB ile doğrulandı, ATC doğrulanmadı (K71); araç etkeni kullanır, ATC'si onay oturumunda sorulur
ConsistencyClass = Literal[
    "tutarli", "tutarsiz", "belirsiz", "denetim_disi", "denetlenmedi", "kub_etken"
]


KubStatus = Literal["esit", "farkli", "kanit_disi", "bulunamadi", "ulasilamadi"]


class KubEvidence(Contract):
    """Ürünün KENDİ KÜB'ünün "Etkin madde" kümesi (K64); yalnız `esit` tutarlılık kanıtıdır."""

    status: KubStatus
    step: str = ""  # TİTCK ürün adı eşlemesinin adımı (tam | onek | marka_form)
    file: str = ""  # kullanılan KÜB txt dosyası; birden çok belgede ilki
    set: list[str] = Field(default_factory=list)  # KÜB'ten çıkan etkin madde adları
    reason: str = ""
    sibling: bool = False  # marka_form adımında ürünün gücü ya da formu eşleşen kayıtla tutmuyor: kardeş KÜB (K71)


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
    reason: str  # hic_eslesme | kismi_eslesme | yakin_eslesme | ...
    titck_step: str = (
        ""  # tam | onek | marka_form | marka_ikinci | marka; eşleşme yoksa boş
    )
    evidence: str = "who"  # kararı veren kaynak: "who" | "titck" | "yok"
    titck_ingredient: list[str] = Field(
        default_factory=list
    )  # TİTCK etkin maddeleri; eşleşme yoksa boş
    kub: KubEvidence | None = None  # KÜB kanıtı hesaplandıysa (sources/kub varken)


class KubResult(Contract):
    """Sınıfı KÜB ile değişen ya da listede yer almayan (tutarlı/denetlenmedi) ürünün KÜB kanıtı."""

    barcode: int
    name: str
    previous_class: ConsistencyClass
    kub: KubEvidence


AtcStatus = Literal[
    "tek_kod",
    "cok_kod",
    "eslesen_kod_yok",
    "cok_etkenli",
    "etken_yok",
    "ilac_degil",
    "who_grup_kodu_gecerli",  # ATC WHO'da 4./5. düzeyde sonlanan geçerli koddur; tamamlanması gerekmez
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
    group_name: str = ""  # who_grup_kodu_gecerli ise kodun WHO grup adı


class DrugConsistencyTable(Contract):
    meta: TableMeta
    counts: dict[ConsistencyClass, int]
    unaudited_reasons: dict[str, int]  # etken_yok | atc_7_karakter_degil | who_adi_yok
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
    )  # atc_7_karakter_degil ve etkensiz ürünler için tamamlama önerisi
    relies_on_shortcut: dict[str, list[int]] = Field(
        default_factory=dict
    )  # yöntem kısayolu (WHO eşanlamı değil, K67) → tutarlı sayılan ürün barkodları
    kub_evidence_available: Literal["var", "yok"] = (
        "yok"  # "yok": sources/kub bulunamadı, adım atlandı
    )
    kub_results: list[KubResult] = Field(
        default_factory=list
    )  # sınıfı KÜB ile tutarlı olan + denetlenmedi ürünler; tutarsız/belirsiz/denetim_disi listelerinde kub alanı
    kub_measurement: dict[str, dict[str, int]] = Field(
        default_factory=dict
    )  # önceki sınıf → KÜB durumu → ürün sayısı (kapsam)
    products: list[ProductAudit] = Field(
        default_factory=list
    )  # ürün başına son sınıf (K89); counts bunun özetidir


KubMismatchClass = Literal[
    "gercek_etken_hatasi", "ayristirici_hatasi", "normallestirme"
]


class KubMismatchDecision(Contract):
    """ "Tutarlı ama KÜB farklı" ürünün KÜB Bölüm 2'ye karşı elle sınıfı (K71)."""

    barcode: int
    name: str
    mismatch_class: KubMismatchClass  # gercek_etken_hatasi | ayristirici_hatasi | normallestirme (tuz/eş ad, etken doğru)
    rationale: str
    kub_active_ingredient_line: str = (
        ""  # KÜB'den alıntı; gercek_etken_hatasi için zorunlu
    )

    @model_validator(mode="after")
    def _quote_required(self) -> "KubMismatchDecision":
        if (
            self.mismatch_class == "gercek_etken_hatasi"
            and not self.kub_active_ingredient_line
        ):
            raise ValueError(
                "gercek_etken_hatasi için KÜB etkin madde alıntısı gerekir"
            )
        return self


class KubMismatchManualTable(Contract):
    """rules/archive/drug_kub_mismatch_approved.json; kullanıcı 2.8 onayına kadar `onay` bekliyor kalır."""

    meta: TableMeta
    approval: Literal["bekliyor", "onaylandi"] = "bekliyor"
    decisions: list[KubMismatchDecision]
