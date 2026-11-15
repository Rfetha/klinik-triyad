"""Birleşik ilaç kimlik veri seti: ürün başına bir satır (K89).

Kaynaklar rules/archive/ altında ayrı kalır; bu tablo onlardan üretilir (parsers/drug_identity.py).
"""

from datetime import date
from typing import Literal

from pydantic import model_validator

from rxlab.contracts.base import Sozlesme
from rxlab.contracts.drug_consistency import (
    Denetim,
    KubFarkliSinif,
    KubKaniti,
    Sinif,
)
from rxlab.contracts.drug_identity_raw import Urun
from rxlab.contracts.table_meta import TabloUstVeri


class OnayliDuzeltme(Sozlesme):
    """Kullanıcı onaylı etken ve ATC düzeltmesi (K60); alanlar DÜZELTİLMİŞ değerlerdir."""

    ad: str  # düzeltme tablosundaki ürün adı; ilaclardb adından boşluk farkı olabilir
    etkenler: list[str]
    atc: str
    ek_atc: list[str]
    grup_kodu: bool
    gerekce: str
    karar: str | None  # gerekçedeki ilk K numarası; yoksa None


class KubFarkliOnayi(Sozlesme):
    """Etken kümesi KÜB'den farklı çıkan ürünün elle sınıfı (K71); alıntı KÜB'ün etkin madde satırıdır."""

    sinif: KubFarkliSinif
    gerekce: str
    kub_etkin_madde_satiri: str
    karar: str | None  # gerekçedeki son K numarası ("K.. emsali" sayılmaz); yoksa None


class BirlesikUrun(Sozlesme):
    barkod: int
    ad: str
    ad_normal: str
    guc_mg: float | None
    ham_etkenler: list[str]  # ilaclardb; boş = etken bilinmiyor
    etken_kaynagi: Literal["ilaclardb", "elle_atc", "yok"]
    ham_atc: str  # ilaclardb
    onayli: OnayliDuzeltme | None
    atc: str  # geçerli ATC: onaylı düzeltme varsa onun ATC'si, yoksa ham
    sinif: Sinif  # ham denetimin hükmü (sayımların kaynağı)
    neden: str
    ham_denetim: Denetim
    duzeltilmis_denetim: Denetim | None  # yalnız onaylı düzeltmesi olan üründe
    kub: KubKaniti | None  # ürünün KÜB etkin madde kanıtı; hesaplanmadıysa None
    kub_farkli: KubFarkliOnayi | None

    @model_validator(mode="after")
    def _sinif_ham_denetimle_ayni(self) -> "BirlesikUrun":
        if (self.sinif, self.neden) != (self.ham_denetim.sinif, self.ham_denetim.neden):
            raise ValueError("sinif/neden ham_denetim ile aynı olmalı")
        if (self.onayli is None) != (self.duzeltilmis_denetim is None):
            raise ValueError("duzeltilmis_denetim yalnız onaylı düzeltmeyle birlikte")
        if self.atc != (self.onayli.atc if self.onayli else self.ham_atc):
            raise ValueError("atc onaylıysa onayli.atc, değilse ham_atc olmalı")
        return self

    def ham_urun(self) -> Urun:
        return Urun(
            ad=self.ad, ad_normal=self.ad_normal, etkenler=self.ham_etkenler,
            etken_kaynagi=self.etken_kaynagi, atc=self.ham_atc, barkod=self.barkod,
            guc_mg=self.guc_mg,
        )  # fmt: skip


class BirlesikTablo(Sozlesme):
    ust: TabloUstVeri  # kural_surum_tarihi ilaclardb sürümüdür
    kaynak_surumleri: dict[str, date]  # kaynak dosya adı → kural_surum_tarihi
    onay_tarihi: date  # onaylı düzeltme tablosunun onay tarihi
    urunler: list[BirlesikUrun]

    @model_validator(mode="after")
    def _urunler_dolu_ve_barkod_benzersiz(self) -> "BirlesikTablo":
        if not self.urunler:
            raise ValueError("urunler boş olamaz")
        barkodlar = [u.barkod for u in self.urunler]
        if len(set(barkodlar)) != len(barkodlar):
            raise ValueError("urunler içinde yinelenen barkod")
        return self
