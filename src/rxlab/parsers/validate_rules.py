"""rules/*.json dosyalarını schemas/ altındaki şemalarla doğrular (pano 1.1.l).

Kullanım: uv run python -m rxlab.parsers.validate_rules [kural_dizini]
Eşleme: rules/<ad>.json -> şema <ad> (SCHEMAS anahtarı). Hata varsa çıkış kodu 1.
"""

import json
import sys
from pathlib import Path

from rxlab.contracts.generate_schemas import SCHEMAS
from rxlab.contracts.validate import errors

KURAL_DIZINI = Path(__file__).resolve().parents[3] / "rules"

# Why: elle hazırlanmış girdi tabloları; ayrıştırıcı çıktısı değil, şeması yok.
# ek4e_manual.json'un şekli ek4e şemasından farklıdır (kurallar/yapilandirildi sarmalı).
# drug_kub_mismatch_approved.json pydantic modeliyle (KubMismatchManualTable) yüklenirken doğrulanır.
# Açıkça raporlanır (ATLA), sessizce geçilmez.
SEMASIZ_GIRDILER = frozenset({"atc_ingredient_manual", "ek4e_manual", "drug_kub_mismatch_approved"})


def dosya_hatalari(dosya: Path) -> list[str]:
    if dosya.stem not in SCHEMAS:
        return ["şeması olmayan kural dosyası"]
    try:
        belge = json.loads(dosya.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as hata:
        return [f"okunamadı: {hata}"]
    return errors(dosya.stem, belge)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    dizin = Path(args[0]) if args else KURAL_DIZINI
    dosyalar = sorted([*dizin.glob("*.json"), *dizin.glob("archive/*.json")]) if dizin.is_dir() else []
    if not dosyalar:
        print(
            f"HATA {dizin}: dizin yok ya da içinde *.json yok, doğrulanacak bir şey yok"
        )
        return 1
    ok = atla = kotu = 0
    for dosya in dosyalar:
        if dosya.stem in SEMASIZ_GIRDILER and dosya.stem in SCHEMAS:
            kotu += 1
            print(f"HATA {dosya.name}\n  istisna eskidi: şeması artık var")
        elif dosya.stem in SEMASIZ_GIRDILER:
            print(f"ATLA {dosya.name}: elle girdi, şeması yok")
            atla += 1
            continue
        sorunlar = dosya_hatalari(dosya)
        if sorunlar:
            kotu += 1
            print(f"HATA {dosya.name}")
            for sorun in sorunlar:
                print(f"  {sorun}")
        else:
            ok += 1
            print(f"OK   {dosya.name}")
    print(f"Özet: {ok} OK, {kotu} HATA, {atla} ATLA")
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
