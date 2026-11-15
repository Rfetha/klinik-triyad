"""Sözleşmedeki kapalı değer kümeleri (SOZLUK.md: eylem, karar etiketi)."""

from enum import StrEnum


class FindingAction(StrEnum):
    """Kuralın söylediği ya da aracın bir kontrolde vardığı sonuç (ASCII, §3.2 KÜB şeması)."""

    KONTRENDIKASYON = "KONTRENDIKASYON"
    DOZ_SINIRI = "DOZ_SINIRI"
    UYAR = "UYAR"
    UYGUN = "UYGUN"
    VERI_SINIRLI = "VERI_SINIRLI"
    MEVZUAT_UYUMSUZ = "MEVZUAT_UYUMSUZ"
    KURAL_EKSIK = "KURAL_EKSIK"
    KAPSAM_DISI = "KAPSAM_DISI"


class DecisionLabel(StrEnum):
    """Kararın [AKSIYON] satırındaki yedi değer (§3.5); değerler Türkçe karakterli."""

    ONAYLA = "ONAYLA"
    UYAR = "UYAR"
    DOZ_DUZELT = "DOZ_DÜZELT"
    KONTRENDIKASYON = "KONTRENDİKASYON"
    MEVZUAT_UYUMSUZ = "MEVZUAT_UYUMSUZ"
    SOR = "SOR"
    DEVRET = "DEVRET"


class CheckType(StrEnum):
    KIMLIK = "KIMLIK"
    BOBREK = "BOBREK"
    LAB = "LAB"
    ETKILESIM = "ETKILESIM"
    MUKERRER = "MUKERRER"
    GEBELIK = "GEBELIK"
    ALERJI = "ALERJI"
    EK4D = "EK4D"
    EK4E = "EK4E"
    SKOR = "SKOR"
    ANTIBIYOGRAM = "ANTIBIYOGRAM"
    KAPSAM = "KAPSAM"


class RenalMeasure(StrEnum):
    """KÜB'ün böbrek kademesinde istediği ölçü (K9)."""

    GFR = "GFR"
    CRCL = "CrCl"
    SCR = "SCr"
