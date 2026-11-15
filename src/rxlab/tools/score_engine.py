"""Risk skorları (K51, K56, K57): CHA₂DS₂-VA ve HAS-BLED. Kaynak: rules/score_guideline.md."""

from collections.abc import Sequence
from itertools import product

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Finding, Range, ScoreResult
from rxlab.parsers.icd import icd_kapsar
from rxlab.text import normalize_ad
from rxlab.tools.lab_engine import UMOL_BOLEN, kreatinin_mg_dl
from rxlab.tools.resolution import Cozum
from rxlab.tools.sweep import YAS_UCLARI, eylem_kumesi

# Bileşen → ICD-10 kural kodları ve normalize_ad edilmiş tanı yazımları: kılavuzda yoktur,
# planın seçimidir (Ö6). normalize_ad rakamı atar ("Tip 2 DM" → "tip dm").
_ICD = {
    "af": ["I48"], "ky": ["I50"], "ht": ["I10-I15"], "dm": ["E10-E14"],
    "inme": ["I63", "I64", "G45", "I74"],  # CHA2DS2-VA S: inme/TIA/arteriyel tromboembolizm
    "inme_hs": ["I60-I62", "I63", "I64"],  # HAS-BLED S: "ischaemic or haemorrhagic stroke" (ehaa612 Table 10, s.404)
    "damar": ["I20-I25", "I70-I73"],
    "kanama": ["D50-D64", "D69.6", "K92", "I60-I62"],  # B: anaemia, thrombocytopenia (D69.6), kanama; dipnot a: hemorajik inme B de alır (Table 10 ile aynı sayfa, s.404)
    "siroz": ["K70.3", "K74.3", "K74.4", "K74.5", "K74.6"],  # A karaciğer: "cirrhosis"
    "bobrek_ileri": ["Z49.1", "Z49.2", "Z99.2", "Z94.0", "N18.6"],  # N18.6: ICD-10-CM son dönem böbrek hastalığı; WHO ICD-10'da yok, K68; A böbrek: "dialysis" (Z49.1, Z49.2, Z99.2; Z49.0 diyaliz öncesi hazırlık değil), "transplant" = böbrek nakli (Z94.0; Z94.1 kalp nakli değil)
}  # fmt: skip
_AD = {
    "af": {"af", "atriyal fibrilasyon", "atrial fibrilasyon"},
    "ky": {"ky", "kalp yetmezligi"}, "ht": {"ht", "hipertansiyon"},
    "dm": {"dm", "diabetes mellitus", "diyabet", "tip dm"},
    "inme": {"inme", "tia", "sve"},
    "inme_hs": {"inme", "sve", "hemorajik inme"},
    "damar": {"kah", "koroner arter hastaligi", "periferik arter hastaligi"},
    "kanama": {"kanama", "anemi", "trombositopeni", "hemorajik inme"}, "siroz": {"siroz"},
    "bobrek_ileri": {"diyaliz", "bobrek nakli"},
}  # fmt: skip
_ANTIKOAGULAN = (
    "B01AA",
    "B01AE",
    "B01AF",
)  # WHO ATC: VKA, direkt trombin ve Xa inhibitörleri
_VKA = "B01AA"
_NSAI_ANTIPLATELET = ("M01A", "B01AC")
_KRE_ESIK_MG_DL = 200 / UMOL_BOLEN  # Table 10: >200 µmol/L = 2,262 mg/dL

_CHA_KURAL = {
    2: "CHA2DS2-VA >= 2: OAK önerilir (I/C, s.3342)",
    1: "CHA2DS2-VA 1: IIa/C: OAK düşünülmelidir (s.3342)",
}
_KAYNAK_CHA = "ESC 2024 Table 10 / Rec. Table 6, s.3342 (rules/score_guideline.md §1)"
_KAYNAK_HAS = "ESC 2020 s.409 IIa/B (rules/score_guideline.md §2.2); K56"


def _var(okuma: Reading, bilesen: str) -> bool:
    # ValueError (biçimi bozuk ICD) bilerek yakalanmaz: Reading biçimi Kart 1.3'te doğrulanır.
    return any(
        icd_kapsar(k, kod) for kod in okuma.tani_icd10 for k in _ICD[bilesen]
    ) or any(normalize_ad(t) in _AD[bilesen] for t in okuma.tani)


def _atc_var(cozumler: Sequence[Cozum], onekler: tuple[str, ...]) -> bool:
    return any(c.atc is not None and c.atc.startswith(onekler) for c in cozumler)


def _yas_adaylari(okuma: Reading) -> list[float]:
    return [okuma.yas] if okuma.yas is not None else list(YAS_UCLARI)


def _cha2ds2_va_puani(okuma: Reading, yas: float) -> int:
    puan = sum(
        p * _var(okuma, b)
        for b, p in (("ky", 1), ("ht", 1), ("dm", 1), ("inme", 2), ("damar", 1))
    )
    return puan + (
        2 if yas >= 75 else 1 if yas >= 65 else 0
    )  # yaş basamaklarından yalnız biri


def _cha2ds2_va(okuma: Reading) -> tuple[ScoreResult, list[Finding]]:
    yaslar = _yas_adaylari(okuma)
    puanlar = [_cha2ds2_va_puani(okuma, y) for y in yaslar]
    skor = ScoreResult(ad="CHA2DS2-VA", deger=Range(alt=min(puanlar), ust=max(puanlar)))
    kume, eksik = eylem_kumesi(
        {"yas": yaslar},
        lambda yas: FindingAction.UYAR if _cha2ds2_va_puani(okuma, yas) else FindingAction.UYGUN,
    )
    if kume == [FindingAction.UYGUN]:  # K57: skor 0 → bulgu yok
        return skor, []
    kural = "; ".join(
        _CHA_KURAL[basamak]
        for basamak in (2, 1)
        if any(min(p, 2) == basamak for p in puanlar)
    )
    deger = f"CHA2DS2-VA {skor.deger.alt:g}" + (
        f"-{skor.deger.ust:g}" if skor.deger.alt != skor.deger.ust else ""
    )
    return skor, [_bulgu(kural, _KAYNAK_CHA, deger, kume, eksik)]


def _kreatinin_yuksek(okuma: Reading) -> bool | None:
    # Why: çeviri lab_engine ile tek yerde; None = birim belirsiz (K68), bileşen bilinmiyor
    if okuma.kreatinin is None:
        return False
    mg_dl = kreatinin_mg_dl(okuma.kreatinin, okuma.kreatinin_birim)
    return None if mg_dl is None else mg_dl > _KRE_ESIK_MG_DL


def _has_bled(
    okuma: Reading, cozumler: Sequence[Cozum]
) -> tuple[ScoreResult, list[Finding]]:
    # Table 10 (ESC 2020 s.404): yalnız Reading'dan türetilebilen kesin bileşenler
    kre_yuksek = _kreatinin_yuksek(okuma)
    bobrek_belirsiz = kre_yuksek is None and not _var(okuma, "bobrek_ileri")
    sabit = (
        (_var(okuma, "bobrek_ileri") or bool(kre_yuksek))
        + _var(okuma, "siroz")
        + _var(okuma, "inme_hs")
        + _var(okuma, "kanama")
        + _atc_var(cozumler, _NSAI_ANTIPLATELET)
    )
    vka = _atc_var(cozumler, (_VKA,))  # L yalnız VKA alanda (Table 10 dipnot b)
    adaylar = {
        "yas": _yas_adaylari(okuma),
        "kan_basinci_sbp": [0, 1]
        if _var(okuma, "ht")
        else [0],  # H yalnız HT tanısında
        "inr_ttr": [0, 1] if vka else [0],
        "alkol": [0, 1],
        "kreatinin_birim": [0, 1] if bobrek_belirsiz else [0],
    }

    def puan(yas, kan_basinci_sbp, inr_ttr, alkol, kreatinin_birim):
        return sabit + (yas > 65) + kan_basinci_sbp + inr_ttr + alkol + kreatinin_birim

    def degerlendir(**secim):
        return FindingAction.UYAR if puan(**secim) >= 3 else FindingAction.UYGUN  # ESC 2020 s.409 eşiği

    puanlar = [puan(*s) for s in product(*adaylar.values())]
    skor = ScoreResult(ad="HAS-BLED", deger=Range(alt=min(puanlar), ust=max(puanlar)))
    kume, eksik = eylem_kumesi(adaylar, degerlendir)
    if kume == [FindingAction.UYGUN]:
        return skor, []
    kural = (
        "HAS-BLED >= 3: yakın izlem ve değiştirilebilir risk faktörlerinin gözden geçirilmesi; "
        "OAK kesme önerisi yok (IIa/B)"
    )
    return skor, [
        _bulgu(
            kural,
            _KAYNAK_HAS,
            f"HAS-BLED {skor.deger.alt:g}-{skor.deger.ust:g}",
            kume,
            eksik,
        )
    ]


def _bulgu(
    kural: str, kaynak: str, deger: str, kume: list[FindingAction], eksik: list[str]
) -> Finding:
    return Finding(
        kontrol=CheckType.SKOR, ilaclar=[], kural=kural, kaynak=kaynak,
        eylem_kumesi=kume, eksik_alanlar=eksik, deger=deger,
    )  # fmt: skip


def skor_bulgulari(
    okuma: Reading, cozumler: Sequence[Cozum]
) -> tuple[list[ScoreResult], list[Finding]]:
    """AF yoksa ([], []). Antikoagülan varsa HAS-BLED, yoksa CHA2DS2-VA; saf işlev."""
    if not _var(okuma, "af"):
        return [], []
    skor, bulgular = (
        _has_bled(okuma, cozumler)
        if _atc_var(cozumler, _ANTIKOAGULAN)
        else _cha2ds2_va(okuma)
    )
    return [skor], bulgular
