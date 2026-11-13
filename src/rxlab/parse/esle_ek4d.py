"""EK-4/D ilaç yapraklarını ilaclardb ATC'sine bağlar (Kart 1.1.e, 1.1.f).

Kullanım: uv run python -m rxlab.parse.esle_ek4d
Etken yaprağı: etken adı tam, olmazsa ilk 6 harf. Sınıf yaprağı: elle taslak, olmazsa
ilaclardb kategori adı eşleşmesi.
"""

import json
from collections import defaultdict
from pathlib import Path

from rxlab.metin import normalize_ad
from rxlab.sozlesme.ek4d import Dugum, Ek4dTablosu
from rxlab.sozlesme.ek4d_atc import (
    AtcBagi,
    Ek4dAtcTablosu,
    Ek4dEslesmeyenTablosu,
    Eslesmeyen,
    SinifEslemeTaslagi,
)
from rxlab.sozlesme.ilac_kimlik import IlacKimlikTablosu

KOK = Path(__file__).resolve().parents[3]
ONEK_UZUNLUGU = 6
EN_KISA_ANAHTAR = 5  # Why: 5 harften kısa önek (ör. "dapson") rastgele etkenlere uyar
_KAYNAK = "SUT EK-4/D (kural/ek4d.json) + ilaclardb (kural/ilac_kimlik.json)"


def _anahtar(ad: str) -> str:
    return "".join(normalize_ad(ad).split())


def etken_indeksi(ilac: IlacKimlikTablosu) -> dict[str, set[str]]:
    """Normalleşmiş etken adı → o etkeni taşıyan ürünlerin ATC kodları."""
    indeks: dict[str, set[str]] = defaultdict(set)
    for urun in ilac.urunler:
        for etken in urun.etkenler:
            indeks[_anahtar(etken)].add(urun.atc)
    return indeks


def kategori_indeksi(ham_ilaclar: list[dict]) -> dict[str, set[str]]:
    """Normalleşmiş kategori adı (5 düzeyin hepsi) → ürünlerin 4 karakterli ATC önekleri."""
    indeks: dict[str, set[str]] = defaultdict(set)
    for kayit in ham_ilaclar:
        atc = kayit["İlaç Bilgisi"]["ATC Kodu"][:4]
        for i in range(1, 6):
            ad = kayit["Kategori Bilgisi"].get(f"Category_{i}")
            if ad and ad != "Yok":
                indeks[_anahtar(ad)].add(atc)
    return indeks


def etken_esle(
    ad: str, indeks: dict[str, set[str]]
) -> tuple[str, list[str], list[str]] | None:
    """(yontem, atc, aday etken anahtarları); eşleşme yoksa None."""
    anahtar = _anahtar(ad)
    if anahtar in indeks:
        return "tam", sorted(indeks[anahtar]), [anahtar]
    if len(anahtar) < EN_KISA_ANAHTAR:
        return None
    onek = anahtar[:ONEK_UZUNLUGU]
    adaylar = sorted(e for e in indeks if e.startswith(onek))
    if not adaylar:
        return None
    return "onek6", sorted(set().union(*(indeks[e] for e in adaylar))), adaylar


def ilac_yapraklari(ek4d: Ek4dTablosu) -> list[Dugum]:
    return [d for d in ek4d.dugumler if d.yaprak and not d.icd]


def esle(
    ek4d: Ek4dTablosu,
    ilac: IlacKimlikTablosu,
    kategoriler: dict[str, set[str]],
    taslak: SinifEslemeTaslagi,
) -> tuple[Ek4dAtcTablosu, Ek4dEslesmeyenTablosu]:
    etkenler = etken_indeksi(ilac)
    baglar: list[AtcBagi] = []
    eslesmeyenler: list[Eslesmeyen] = []
    for yaprak in ilac_yapraklari(ek4d):
        if yaprak.sinif:
            satir = taslak.satirlar.get(yaprak.no)
            if (
                satir and satir.atc_onekleri
            ):  # Why: elle karar sezgisel kategori eşlemesinden önce gelir
                sonuc = ("sinif_elle", sorted(satir.atc_onekleri))
            elif _anahtar(yaprak.ad) in kategoriler:
                sonuc = ("sinif_otomatik", sorted(kategoriler[_anahtar(yaprak.ad)]))
            else:
                sonuc = None
            neden = "sinif_eslemesi_yok"
        else:
            bulunan = etken_esle(yaprak.ad, etkenler)
            sonuc = bulunan[:2] if bulunan else None
            neden = "etken_bulunamadi"
        if sonuc:
            baglar.append(
                AtcBagi(no=yaprak.no, ad=yaprak.ad, atc=sonuc[1], yontem=sonuc[0])
            )
        else:
            eslesmeyenler.append(Eslesmeyen(no=yaprak.no, ad=yaprak.ad, neden=neden))
    kaynak = f"{_KAYNAK}; sürüm tarihi EK-4/D'ninkidir"
    ust = ek4d.ust.model_copy(update={"kaynak": kaynak})
    return (
        Ek4dAtcTablosu(ust=ust.model_copy(update={"tablo": "ek4d_atc"}), baglar=baglar),
        Ek4dEslesmeyenTablosu(
            ust=ust.model_copy(update={"tablo": "ek4d_eslesmeyen"}),
            eslesmeyenler=eslesmeyenler,
        ),
    )


def _yaz(yol: Path, model) -> None:
    yol.write_text(
        json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    kural = KOK / "kural"
    atc, eslesmeyen = esle(
        Ek4dTablosu.model_validate_json((kural / "ek4d.json").read_text("utf-8")),
        IlacKimlikTablosu.model_validate_json(
            (kural / "ilac_kimlik.json").read_text("utf-8")
        ),
        kategori_indeksi(
            json.loads((KOK / "kaynak/ilaclardb/ilac.json").read_text("utf-8"))
        ),
        SinifEslemeTaslagi.model_validate_json(
            (kural / "sinif_esleme_ek4d.json").read_text("utf-8")
        ),
    )
    _yaz(kural / "ek4d_atc.json", atc)
    _yaz(kural / "ek4d_eslesmeyen.json", eslesmeyen)


if __name__ == "__main__":
    main()
