"""Kimlik çözümü: okunan ilaç adı → etken(ler) + ATC + günlük doz aralığı (SOZLUK: kimlik çözümü, D5, K60)."""

import re
from math import inf

from rxlab.contracts.drug_identity_raw import Product
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import DrugReading
from rxlab.contracts.tool_output import Finding
from rxlab.text import normalize_ad
from rxlab.tools.resolution import Cozum
from rxlab.tools.rule_base import KuralTabani

_BILESEN_AYIRAC = re.compile(r"\s+ve\s+|\+|/", re.IGNORECASE)
_KAYNAK = "rules/archive/drug_ilaclardb_raw.json (ilaclardb)"


class KimlikCozucu:
    def __init__(self, taban: KuralTabani):
        self._taban = taban
        self._urunler = taban.ilac_kimlik.urunler
        self._bilinen = taban.kub_etkenleri()

    def _kok(self, ham_etken: str) -> str:
        """'metformin hcl' → 'metformin': en uzun sözcük öneki bilinen KÜB etkeniyse o."""
        sozcukler = normalize_ad(ham_etken).split()
        for i in range(len(sozcukler), 0, -1):
            if (aday := " ".join(sozcukler[:i])) in self._bilinen:
                return aday
        return " ".join(sozcukler)

    def _kokler(self, ham_etken: str) -> tuple[str, ...]:
        """Kombinasyon adını 've', '+', '/' sınırında bileşenlere böler; her bileşen ayrı kök (K75).

        Bölme normalize_ad'dan önce yapılır: normalize noktalamayı atar.
        """
        return tuple(self._kok(b) for b in _BILESEN_AYIRAC.split(ham_etken) if b.strip())

    def _atc_etkenler(self, urun: Product) -> tuple[str, tuple[str, ...]]:
        """Onaylı düzeltme varsa düzeltilmiş (atc, etken kökleri) (K60)."""
        if (d := self._taban.duzeltme(urun.barkod)) is not None:
            return d.atc, tuple(k for e in d.etkenler for k in self._kokler(e))
        return urun.atc, tuple(k for e in urun.etkenler for k in self._kokler(e))

    def _ek_atc(self, urun: Product) -> tuple[str, ...]:
        """Onaylı düzeltmenin ek ATC kodları (K74); düzeltme yoksa boş."""
        d = self._taban.duzeltme(urun.barkod)
        return () if d is None else tuple(d.ek_atc)

    def _adaylar(self, ad: str) -> list[Product]:
        tam = [u for u in self._urunler if u.ad_normal == ad]
        if tam:
            return tam
        onek = [u for u in self._urunler if u.ad_normal.startswith(ad + " ")]
        if onek:
            return onek
        # Etken adı: düzeltilmiş etkene bakılır (K60); ham etiket tutarsız ürünlerde yanlış olabilir.
        return [
            u for u in self._urunler
            if len(etkenler := self._atc_etkenler(u)[1]) == 1 and etkenler[0] == ad
        ]  # fmt: skip

    def atc_kumesi(self, etken: str) -> frozenset[str]:
        """Etkeni ("etken tuz" kökü dahil) tek etken taşıyan geçerli ürünlerin ATC kodları; ad bilinmiyorsa boş."""
        kumeler = (
            ((atc, *self._ek_atc(u)), kokler)
            for u in self._urunler
            if not self._taban.onaysiz_tutarsiz_mi(u.barkod)
            and not self._taban.denetim_disi_mi(u.barkod)
            for atc, kokler in [self._atc_etkenler(u)]
        )  # fmt: skip
        return frozenset(
            kod for kodlar, kokler in kumeler for kod in kodlar
            if len(kokler) == 1 and (kokler[0] == etken or kokler[0].startswith(etken + " "))
        )  # fmt: skip

    def coz(self, ilac: DrugReading) -> Cozum:
        ad = normalize_ad(ilac.ad)
        bulunan = self._adaylar(ad) if ad else []
        # K60/K64 vetosu ürün düzeyinde: onaysız tutarsız ya da denetim dışı ürün kanıt sayılmaz,
        # tutarlı komşular çözer.
        adaylar = [
            u for u in bulunan
            if not self._taban.onaysiz_tutarsiz_mi(u.barkod)
            and not self._taban.denetim_disi_mi(u.barkod)
        ]  # fmt: skip
        doz_alt, doz_ust, doz_eksik = _gunluk_doz(ilac, adaylar)

        def cozum(neden, etkenler=(), atc=None) -> Cozum:
            bulgular = () if neden is None else (_kimlik_bulgusu(ilac.ad, neden),)
            return Cozum(ilac.ad, etkenler, atc, doz_alt, doz_ust, doz_eksik, bulgular)

        if not bulunan:
            return cozum("ilaç adı kimlik tablosunda yok (bulanık eşleme yapılmaz)")
        if not adaylar:
            if any(self._taban.onaysiz_tutarsiz_mi(u.barkod) for u in bulunan):
                return cozum("K60 onay bekleyen tutarsızlık: etken ↔ ATC düzeltilmedi")
            return cozum(
                "K64 denetim dışı ürün: ATC doğrulanamadı, düzeltme onaylanmadı"
            )
        # K69: denetlenen (K64 dışı) ürünlerin yarısından fazlası onaysız tutarsızsa tutarlı azınlık yanlış olabilir.
        # Audit dışı ürünler sayıma girmez: ATC'leri doğrulanamamıştır, tutarsızlık kanıtı da tutarlılık kanıtı da değildir.
        denetlenen = [u for u in bulunan if not self._taban.denetim_disi_mi(u.barkod)]
        if 2 * (len(denetlenen) - len(adaylar)) > len(denetlenen):
            return cozum(
                "K69 çoğunluk tutarsız: aynı adlı ürünlerin yarısından fazlası etken ↔ ATC tutarsız"
            )
        cifter = {self._atc_etkenler(u) for u in adaylar}
        if len(cifter) > 1:
            return cozum(f"ilaç adı belirsiz: ATC {sorted({a for a, _ in cifter})}")
        ((atc, kokler),) = cifter
        if not kokler:
            return cozum("etken yok (ilaclardb etken alanı boş, K55); ATC var", atc=atc)
        return cozum(None, kokler, atc)


def _kimlik_bulgusu(ad: str, neden: str) -> Finding:
    return Finding(
        kontrol=CheckType.KIMLIK, ilaclar=[ad], kural=neden, kaynak=_KAYNAK,
        eylem_kumesi=[FindingAction.KURAL_EKSIK], eksik_alanlar=[],
    )  # fmt: skip


def _gunluk_doz(
    ilac: DrugReading, adaylar: list[Product]
) -> tuple[float, float, tuple[str, ...]]:
    """(alt, ust, eksik alanlar). kez yoksa üst sınır sonsuz: doz × 1 alt sınırdır."""
    eksik: list[str] = []
    if ilac.doz_mg is not None:
        dozlar = [ilac.doz_mg]
    else:
        dozlar = [u.guc_mg for u in adaylar if u.guc_mg is not None]
        eksik.append("doz_mg")
    if not dozlar:
        return 0.0, inf, tuple(eksik)
    if ilac.kez_gun is None:
        return min(dozlar), inf, (*eksik, "kez_gun")
    return min(dozlar) * ilac.kez_gun, max(dozlar) * ilac.kez_gun, tuple(eksik)
