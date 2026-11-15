"""Kapsam kontrolleri: çocuk hasta (K49) ve geçerlilik dışı tablo (K52)."""

from rxlab.arac.taban import KuralTabani
from rxlab.arac.tarama import YAS_UCLARI
from rxlab.sozlesme.arac_cikti import Bulgu
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from rxlab.sozlesme.okuma import Okuma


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
