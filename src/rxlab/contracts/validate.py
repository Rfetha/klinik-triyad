"""JSON belgelerini schemas/ altındaki şema dosyalarıyla doğrular (jsonschema, Draft 2020-12).

Kullanım: uv run python -m rxlab.contracts.validate <şema adı> <dosya>...
Şema adı: schemas/ altındaki <ad>.schema.json dosyasının adı (reading, kub, table_meta, tool_output ...). Hata varsa çıkış kodu 1.
"""

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from rxlab.contracts.generate_schemas import SCHEMA_DIR


def errors(schema_name: str, document: Any) -> list[str]:
    schema = json.loads(
        (SCHEMA_DIR / f"{schema_name}.schema.json").read_text(encoding="utf-8")
    )
    validator = Draft202012Validator(schema)
    return [
        f"{'/'.join(map(str, h.absolute_path)) or '(kök)'}: {h.message}"
        for h in validator.iter_errors(document)
    ]


def main(argv: list[str] | None = None) -> int:
    schema_name, *files = argv if argv is not None else sys.argv[1:]
    bad_count = 0
    for file in files:
        document = json.loads(Path(file).read_text(encoding="utf-8"))
        for error in errors(schema_name, document):
            print(f"{file}: {error}")
            bad_count += 1
    return 1 if bad_count else 0


if __name__ == "__main__":
    sys.exit(main())
