"""ilaclardb ilac.json → rules/archive/drug_ilaclardb_raw.json (Kart 1.1.d).

Kullanım: uv run python -m rxlab.parsers.parse_ilaclardb
"""

import json
import re
from datetime import date
from pathlib import Path

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable, Product
from rxlab.contracts.table_meta import TableMeta
from rxlab.text import normalize_ad

KOK = Path(__file__).resolve().parents[3]
KAYNAK_DIZINI = KOK / "sources" / "ilaclardb"
# Why: virgül yalnız ardından harf geliyorsa ayırır; "6B, 7F" ve "2,4-D" bölünmez
_AYIRAC = re.compile(r"\+|,(?=\s*[^\W\d_])")
_GUC = re.compile(r"(\d+(?:[.,]\d+)?)\s*MG\b")


def _etkenler(ham: str | None) -> list[str]:
    if not ham or "bulunamadı" in ham:
        return []
    return [e.strip() for e in _AYIRAC.split(ham) if e.strip()]


def guc_mg(ad: str) -> float | None:
    eslesme = _GUC.search(ad.upper())
    return float(eslesme.group(1).replace(",", ".")) if eslesme else None


def _commit_tarihi(kaynak_txt: Path) -> date:
    for satir in kaynak_txt.read_text(encoding="utf-8").splitlines():
        anahtar, _, deger = satir.partition(": ")
        if anahtar == "commit_tarihi":
            return date.fromisoformat(deger)
    raise ValueError(f"{kaynak_txt}: commit_tarihi yok")


def oku(ilac_json: Path, atc_elle: Path) -> DrugIdentityRawTable:
    ham = json.loads(ilac_json.read_text(encoding="utf-8"))
    elle = json.loads(atc_elle.read_text(encoding="utf-8"))
    urunler = []
    for kayit in ham:
        bilgi = kayit["İlaç Bilgisi"]
        etkenler, kaynagi = _etkenler(bilgi["Active_Ingredient"]), "ilaclardb"
        if not etkenler:
            etkenler = elle.get(bilgi["ATC Kodu"], {}).get("etkenler", [])
            kaynagi = "elle_atc" if etkenler else "yok"
        urunler.append(
            Product(
                ad=bilgi["İlaç Adı"],
                ad_normal=normalize_ad(bilgi["İlaç Adı"]),
                etkenler=etkenler,
                etken_kaynagi=kaynagi,
                atc=bilgi["ATC Kodu"],
                barkod=bilgi["Barkod"],
                guc_mg=guc_mg(bilgi["İlaç Adı"]),
            )
        )
    ust = TableMeta(
        tablo="ilac_kimlik",
        kaynak="TABİP ilaclardb (CC0), sources/ilaclardb/KAYNAK.txt",
        kural_surum_tarihi=_commit_tarihi(ilac_json.with_name("KAYNAK.txt")),
        gecerlilik_son=None,
    )
    return DrugIdentityRawTable(ust=ust, urunler=urunler)


def main() -> None:
    tablo = oku(KAYNAK_DIZINI / "ilac.json", KOK / "rules" / "atc_ingredient_manual.json")
    (KOK / "rules" / "archive" / "drug_ilaclardb_raw.json").write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
