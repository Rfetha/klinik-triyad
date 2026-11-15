"""JSON belgelerini schemas/ altındaki şema dosyalarıyla doğrular (jsonschema, Draft 2020-12).

Kullanım: uv run python -m rxlab.contracts.validate <şema adı> <dosya>...
Şema adı: okuma, kub, kural_tablo, arac_cikti. Hata varsa çıkış kodu 1.
"""

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from rxlab.contracts.generate_schemas import SEMA_DIZINI


def hatalar(sema_adi: str, belge: Any) -> list[str]:
    sema = json.loads(
        (SEMA_DIZINI / f"{sema_adi}.schema.json").read_text(encoding="utf-8")
    )
    dogrulayici = Draft202012Validator(sema)
    return [
        f"{'/'.join(map(str, h.absolute_path)) or '(kök)'}: {h.message}"
        for h in dogrulayici.iter_errors(belge)
    ]


def main(argv: list[str] | None = None) -> int:
    sema_adi, *dosyalar = argv if argv is not None else sys.argv[1:]
    kotu = 0
    for dosya in dosyalar:
        belge = json.loads(Path(dosya).read_text(encoding="utf-8"))
        for hata in hatalar(sema_adi, belge):
            print(f"{dosya}: {hata}")
            kotu += 1
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
