"""Aracın kural tabanı: açıkça geçirilen, değiştirilemez; global durum yok (anti-pattern §10)."""

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from pydantic import ValidationError

from rxlab.metin import normalize_ad
from rxlab.sozlesme.beklenen_direnc import BeklenenDirencTablosu
from rxlab.sozlesme.ek4d import Ek4dTablosu
from rxlab.sozlesme.ek4d_atc import Ek4dAtcTablosu
from rxlab.sozlesme.ek4e import Ek4eTablosu
from rxlab.sozlesme.eucast import EucastTablosu
from rxlab.sozlesme.eucast_ad_esleme import AdEslemeTablosu
from rxlab.sozlesme.ilac_duzeltme import IlacDuzeltme, IlacDuzeltmeTablosu
from rxlab.sozlesme.ilac_kimlik import IlacKimlikTablosu
from rxlab.sozlesme.ilac_tutarlilik import IlacTutarlilikTablosu
from rxlab.sozlesme.kub import KubKurali, KubTablosu
from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.okuma import Okuma
from rxlab.sozlesme.ozarda import OzardaTablosu
from rxlab.sozlesme.sinif_etken import SinifEtkenTablosu
from rxlab.sozlesme.spektrum import SpektrumTablosu

_BOS_DUZELTME = IlacDuzeltmeTablosu(
    ust=TabloUstVeri(
        tablo="ilac_duzeltme_elle",
        kaynak="dosya yok: onaylı düzeltme yok",
        kural_surum_tarihi=date.min,
        gecerlilik_son=None,
    ),
    onay_tarihi=date.min,
    duzeltmeler=[],
)


@dataclass(frozen=True)
class KuralTabani:
    ilac_kimlik: IlacKimlikTablosu
    ek4d: Ek4dTablosu
    ek4d_atc: Ek4dAtcTablosu
    ek4e: Ek4eTablosu
    ozarda: OzardaTablosu
    kub: KubTablosu
    sinif_etken: SinifEtkenTablosu
    ilac_duzeltme: IlacDuzeltmeTablosu
    ilac_tutarlilik: IlacTutarlilikTablosu | None  # None = denetim dosyası yok
    eucast: EucastTablosu
    eucast_ad_esleme: AdEslemeTablosu
    spektrum: SpektrumTablosu
    beklenen_direnc: BeklenenDirencTablosu
    _kub_indeks: dict[str, KubKurali] = field(init=False, repr=False, compare=False)
    _duzeltme_indeks: dict[int, IlacDuzeltme] = field(
        init=False, repr=False, compare=False
    )
    _tutarsiz_barkodlar: frozenset[int] = field(init=False, repr=False, compare=False)
    _denetim_disi_barkodlar: frozenset[int] = field(
        init=False, repr=False, compare=False
    )

    def __post_init__(self):
        # KubTablosu yinelenen etkeni zaten reddeder (K8); indeks güvenle kurulur
        indeks = {normalize_ad(k.etken): k for k in self.kub.kurallar}
        object.__setattr__(self, "_kub_indeks", indeks)
        object.__setattr__(
            self,
            "_duzeltme_indeks",
            {d.barkod: d for d in self.ilac_duzeltme.duzeltmeler},
        )
        tutarsiz = self.ilac_tutarlilik.tutarsiz if self.ilac_tutarlilik else []
        object.__setattr__(
            self, "_tutarsiz_barkodlar", frozenset(u.barkod for u in tutarsiz)
        )
        denetim_disi = self.ilac_tutarlilik.denetim_disi if self.ilac_tutarlilik else []
        object.__setattr__(
            self, "_denetim_disi_barkodlar", frozenset(u.barkod for u in denetim_disi)
        )

    @classmethod
    def yukle(
        cls, kural_dizini: Path, kub_dosyasi: Path, sinif_etken_dosyasi: Path
    ) -> "KuralTabani":
        """ilac_etken_duzeltme_onayli.json ve ilac_tutarlilik_denetim.json kural_dizini'nde yoksa boş sayılır."""

        def oku(model, dosya: Path):
            try:
                return model.model_validate_json(dosya.read_bytes())
            except ValidationError as hata:
                raise ValueError(f"{dosya}: {hata}") from hata

        def istege_bagli(model, dosya: Path, yoksa):
            return oku(model, dosya) if dosya.exists() else yoksa

        return cls(
            ilac_kimlik=oku(IlacKimlikTablosu, kural_dizini / "archive" / "ilac_ilaclardb_ham.json"),
            ek4d=oku(Ek4dTablosu, kural_dizini / "ek4d.json"),
            ek4d_atc=oku(Ek4dAtcTablosu, kural_dizini / "ek4d_atc.json"),
            ek4e=oku(Ek4eTablosu, kural_dizini / "ek4e.json"),
            ozarda=oku(OzardaTablosu, kural_dizini / "ozarda.json"),
            kub=oku(KubTablosu, kub_dosyasi),
            sinif_etken=oku(SinifEtkenTablosu, sinif_etken_dosyasi),
            ilac_duzeltme=istege_bagli(
                IlacDuzeltmeTablosu,
                kural_dizini / "archive" / "ilac_etken_duzeltme_onayli.json",
                _BOS_DUZELTME,
            ),
            ilac_tutarlilik=istege_bagli(
                IlacTutarlilikTablosu, kural_dizini / "archive" / "ilac_tutarlilik_denetim.json", None
            ),
            eucast=oku(EucastTablosu, kural_dizini / "eucast.json"),
            eucast_ad_esleme=oku(
                AdEslemeTablosu, kural_dizini / "eucast_ad_esleme.json"
            ),
            spektrum=oku(SpektrumTablosu, kural_dizini / "spektrum_tablosu.json"),
            beklenen_direnc=oku(
                BeklenenDirencTablosu, kural_dizini / "beklenen_direnc_elle.json"
            ),
        )

    def ust_veriler(self) -> list[TabloUstVeri]:
        return [
            t.ust
            for t in (
                self.ilac_kimlik, self.ek4d, self.ek4d_atc, self.ek4e, self.ozarda, self.kub,
            )
        ]  # fmt: skip

    def okuma_ust_veriler(self, okuma: Okuma) -> list[TabloUstVeri]:
        """Okumanın dayandığı tablolar: antibiyogram tabloları yalnız kültür varsa sayılır (K52, K40)."""
        if not okuma.kultur:
            return self.ust_veriler()
        antibiyogram = (
            self.eucast, self.eucast_ad_esleme, self.spektrum, self.beklenen_direnc,
        )  # fmt: skip
        return [*self.ust_veriler(), *(t.ust for t in antibiyogram)]

    def kub_kurali(self, etken: str) -> KubKurali | None:
        """etken, normalize_ad edilmiş ad (Cozum.etkenler öğesi)."""
        return self._kub_indeks.get(etken)

    def kub_etkenleri(self) -> frozenset[str]:
        return frozenset(self._kub_indeks)

    def duzeltme(self, barkod: int) -> IlacDuzeltme | None:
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
