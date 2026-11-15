"""Kapsam kontrolleri: çocuk hasta (K49) ve geçerlilik dışı tablo (K52)."""

from rxlab.contracts.enums import Eylem, KontrolTuru
from rxlab.contracts.reading import Okuma
from rxlab.contracts.tool_output import Bulgu
from rxlab.tools.rule_base import KuralTabani
from rxlab.tools.sweep import YAS_UCLARI


def _bulgu(kural: str, kaynak: str, eylemler: list[Eylem], eksik: list[str]) -> Bulgu:
    return Bulgu(kontrol=KontrolTuru.KAPSAM, ilaclar=[], kural=kural, kaynak=kaynak,
                 eylem_kumesi=eylemler, eksik_alanlar=eksik)  # fmt: skip


def kapsam_bulgulari(okuma: Okuma, taban: KuralTabani) -> list[Bulgu]:
    """Yalnız geçerlilik SONU denetlenir: reçete kural_surum_tarihi'nden önce olsa da bulgu yok."""
    bulgular = []
    if okuma.yas is not None and okuma.yas < YAS_UCLARI[0]:
        bulgular.append(_bulgu(
            "yaş < 18: çocuk hasta kapsam dışı (CKD-EPI 2021 erişkin içindir)",
            "K49", [Eylem.KAPSAM_DISI], [],
        ))  # fmt: skip
    biten = [u for u in taban.okuma_ust_veriler(okuma) if u.gecerlilik_son is not None]
    if okuma.recete_tarihi is None and biten:
        bulgular.append(_bulgu(
            f"reçete tarihi yok; geçerlilik aralığı biten tablo: {[u.tablo for u in biten]}",
            "K52", [Eylem.UYGUN, Eylem.KAPSAM_DISI], ["recete_tarihi"],
        ))  # fmt: skip
    elif okuma.recete_tarihi is not None:
        bulgular += [
            _bulgu(f"{u.tablo}: reçete {okuma.recete_tarihi} > geçerlilik sonu {u.gecerlilik_son}",
                   "K52", [Eylem.KAPSAM_DISI], [])
            for u in biten if not u.gecerli_mi(okuma.recete_tarihi)
        ]  # fmt: skip
    return bulgular
