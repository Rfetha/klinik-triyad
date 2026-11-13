"""kural/*.json dosyalarını sema/ altındaki şemalarla doğrular (pano 1.1.l).

Kullanım: uv run python -m rxlab.parse.validate_kural [kural_dizini]
Eşleme: kural/<ad>.json -> şema <ad> (SEMALAR anahtarı). Hata varsa çıkış kodu 1.
"""

import json
import sys
from pathlib import Path

from rxlab.sozlesme.dogrula import hatalar
from rxlab.sozlesme.sema_uret import SEMALAR

KURAL_DIZINI = Path(__file__).resolve().parents[3] / "kural"

# Why: elle hazırlanmış girdi tabloları; ayrıştırıcı çıktısı değil, şeması yok.
# Açıkça raporlanır (ATLA), sessizce geçilmez.
SEMASIZ_GIRDILER = frozenset({"atc_etken_elle", "ek4e_elle"})


def dosya_hatalari(dosya: Path) -> list[str]:
    if dosya.stem not in SEMALAR:
        return ["şeması olmayan kural dosyası"]
    belge = json.loads(dosya.read_text(encoding="utf-8"))
    return hatalar(dosya.stem, belge)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    dizin = Path(args[0]) if args else KURAL_DIZINI
    ok = atla = kotu = 0
    for dosya in sorted(dizin.glob("*.json")):
        if dosya.stem in SEMASIZ_GIRDILER:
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
