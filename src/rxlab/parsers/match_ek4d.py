"""EK-4/D ilaç yapraklarını ilaclardb ATC'sine bağlar (Kart 1.1.e, 1.1.f).

Kullanım: uv run python -m rxlab.parsers.match_ek4d
Sıra: elle taslak satırı (doluysa, kullanıcı kararı) → tam (ad, etken sözcükleriyle başlar)
→ onek6 (6 harf önekini yalnız tek etken taşıyorsa). Başka bir şey otomatik bağlanmaz.
"""

import json
from collections import defaultdict
from pathlib import Path

from rxlab.contracts.drug_identity_raw import IlacKimlikTablosu
from rxlab.contracts.ek4d import Dugum, Ek4dTablosu
from rxlab.contracts.ek4d_atc import (
    AtcBagi,
    Ek4dAtcTablosu,
    Ek4dEslesmeyenTablosu,
    Eslesmeyen,
    SinifEslemeTaslagi,
)
from rxlab.text import normalize_ad

KOK = Path(__file__).resolve().parents[3]
ONEK_UZUNLUGU = 6
EN_KISA_ANAHTAR = (
    5  # Why: 5 harften kısa ad (ör. "dapson") önekle rastgele etkenlere uyar
)
_KAYNAK = (
    "SUT EK-4/D (rules/ek4d.json) + ilaclardb (rules/archive/drug_ilaclardb_raw.json); "
    "sürüm tarihi EK-4/D'ninkidir"
)


def _anahtar(ad: str) -> str:
    return "".join(normalize_ad(ad).split())


def etken_indeksi(ilac: IlacKimlikTablosu) -> dict[str, set[str]]:
    """Normalleşmiş etken adı (sözcükler boşlukla) → o etkeni taşıyan ürünlerin ATC kodları."""
    indeks: dict[str, set[str]] = defaultdict(set)
    for urun in ilac.urunler:
        for etken in urun.etkenler:
            indeks[normalize_ad(etken)].add(urun.atc)
    return indeks


def etken_esle(
    ad: str, indeks: dict[str, set[str]]
) -> tuple[str, list[str], list[str]] | str:
    """(yontem, atc, aday etkenler) ya da eşleşmeme nedeni (metin)."""
    sozcukler = normalize_ad(ad).split()
    # Why: tuz/biçim eki ("hcl", "sodyum") addan sonra gelebilir; baştan sözcük sözcük karşılaştırılır
    tam = sorted(
        e for e in indeks if e.split()[: len(sozcukler)] == sozcukler and sozcukler
    )
    if tam:
        return "tam", _atc(tam, indeks), tam
    anahtar = _anahtar(ad)
    if len(anahtar) < EN_KISA_ANAHTAR:
        return "etken adı çok kısa"
    onek = anahtar[:ONEK_UZUNLUGU]
    adaylar = sorted(e for e in indeks if "".join(e.split()).startswith(onek))
    if not adaylar:
        return "ilaclardb'de etken yok"
    if len({"".join(e.split()) for e in adaylar}) > 1:
        return "çoklu aday: " + ", ".join(adaylar)
    return "onek6", _atc(adaylar, indeks), adaylar


def _atc(etkenler: list[str], indeks: dict[str, set[str]]) -> list[str]:
    return sorted(set().union(*(indeks[e] for e in etkenler)))


def _kendi_hastaligi(d: Dugum) -> bool:
    return bool(d.icd) and d.hastalik == d.no


def ilac_yapraklari(ek4d: Ek4dTablosu) -> list[Dugum]:
    """Kesin ilaç yaprakları: ICD'siz ya da kendi ICD'si olup hastalığı bir ata olan (4.3.3 AF, K66).

    Kendi hastalığı olan ICD'li yapraklar (hastalik == no) ayrıdır: çoğu hastalık satırıdır
    (8.1.1 Aplastik anemi), bazısı ilaçtır (9.2.28 Ustekinumab); `esle` yalnız eşleşenleri bağlar.
    """
    return [d for d in ek4d.dugumler if d.yaprak and not _kendi_hastaligi(d)]


def esle(
    ek4d: Ek4dTablosu, ilac: IlacKimlikTablosu, taslak: SinifEslemeTaslagi
) -> tuple[Ek4dAtcTablosu, Ek4dEslesmeyenTablosu]:
    etkenler = etken_indeksi(ilac)
    baglar: list[AtcBagi] = []
    eslesmeyenler: list[Eslesmeyen] = []
    kesin = {d.no for d in ilac_yapraklari(ek4d)}
    for yaprak in (d for d in ek4d.dugumler if d.yaprak):
        satir = taslak.satirlar.get(yaprak.no)
        if (
            satir and satir.atc_onekleri
        ):  # Why: elle karar otomatik eşleşmeden önce gelir
            yontem, atc = "elle", sorted(satir.atc_onekleri)
        else:
            sonuc = etken_esle(yaprak.ad, etkenler)
            if isinstance(sonuc, str):
                if yaprak.no not in kesin:  # hastalık satırı olabilir: listelenmez
                    continue
                neden = satir.gerekce if satir else f"taslak satırı yok ({sonuc})"
                eslesmeyenler.append(
                    Eslesmeyen(no=yaprak.no, ad=yaprak.ad, neden=neden)
                )
                continue
            yontem, atc, _ = sonuc
            if yontem == "onek6" and yaprak.no not in kesin:
                continue  # Why: hastalık adı önekle ilaca uyar (Paroksismal → paroksetin)
        baglar.append(AtcBagi(no=yaprak.no, ad=yaprak.ad, atc=atc, yontem=yontem))
    ust = ek4d.ust.model_copy(update={"kaynak": _KAYNAK})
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
    kural = KOK / "rules"
    atc, eslesmeyen = esle(
        Ek4dTablosu.model_validate_json((kural / "ek4d.json").read_text("utf-8")),
        IlacKimlikTablosu.model_validate_json(
            (kural / "archive" / "drug_ilaclardb_raw.json").read_text("utf-8")
        ),
        SinifEslemeTaslagi.model_validate_json(
            (kural / "drug_class_mapping_ek4d.json").read_text("utf-8")
        ),
    )
    _yaz(kural / "ek4d_atc.json", atc)
    _yaz(kural / "ek4d_unmatched.json", eslesmeyen)


if __name__ == "__main__":
    main()
