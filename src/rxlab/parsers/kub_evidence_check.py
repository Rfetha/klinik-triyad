"""KÜB kuralındaki her dolu alanın alıntısını KÜB metninde denetler (K122).

Kullanım: python -m rxlab.parsers.kub_evidence_check <kural.json> <kub_metni.txt>
"""

import re
import sys
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from rxlab.contracts.kub import EVIDENCE_EXEMPT_FIELDS, KubRule

_PAGE_MARK = re.compile(r"<<<SAYFA (\d+)>>>")


class EvidenceErrorKind(StrEnum):
    MISSING_SOURCE = "MISSING_SOURCE"
    UNKNOWN_FIELD = "UNKNOWN_FIELD"
    QUOTE_NOT_FOUND = "QUOTE_NOT_FOUND"
    QUOTE_WRONG_PAGE = "QUOTE_WRONG_PAGE"


@dataclass(frozen=True)
class EvidenceError:
    kind: EvidenceErrorKind
    field: str


def _squash(text: str) -> str:
    return " ".join(text.split())


def _pages(text: str) -> dict[int, str]:
    parts = _PAGE_MARK.split(text)  # [önsöz, n1, metin1, n2, metin2, ...]
    return {int(n): _squash(body) for n, body in zip(parts[1::2], parts[2::2])}


def _filled_paths(rule: KubRule) -> list[str]:
    """Kanıt isteyen alan yolları: None olmayan skaler ve her liste öğesi."""
    paths = []
    for name in type(rule).model_fields:
        if name in EVIDENCE_EXEMPT_FIELDS:
            continue
        value = getattr(rule, name)
        if isinstance(value, list) and name != "indication":
            paths += [f"{name}[{i}]" for i in range(len(value))]
        elif value is not None and value != []:
            paths.append(name)
    return paths


def _valid_paths(rule: KubRule) -> set[str]:
    scalars = {
        n
        for n in type(rule).model_fields
        if n not in EVIDENCE_EXEMPT_FIELDS
        and not (isinstance(getattr(rule, n), list) and n != "indication")
    }
    return scalars | set(_filled_paths(rule))


def check_evidence(rule: KubRule, text: str) -> list[EvidenceError]:
    """Boş liste = geçti. Alıntı denetimi uydurma yasağının otomatik kanıtıdır (K24).

    Muaf alanlar (EVIDENCE_EXEMPT_FIELDS) bilinmeyen anahtar sayılır: kanıt bağlanırsa UNKNOWN_FIELD.
    """
    errors = [
        EvidenceError(EvidenceErrorKind.MISSING_SOURCE, p)
        for p in _filled_paths(rule)
        if p not in rule.field_sources
    ]
    valid, whole, pages = _valid_paths(rule), _squash(text), _pages(text)
    for path, src in rule.field_sources.items():
        if path not in valid:
            errors.append(EvidenceError(EvidenceErrorKind.UNKNOWN_FIELD, path))
            continue
        quote = _squash(src.quote)
        if not quote or _PAGE_MARK.search(quote) or quote not in whole:
            errors.append(EvidenceError(EvidenceErrorKind.QUOTE_NOT_FOUND, path))
        elif src.page is not None and quote not in pages.get(src.page, ""):
            errors.append(EvidenceError(EvidenceErrorKind.QUOTE_WRONG_PAGE, path))
    return errors


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    usage = "Kullanım: python -m rxlab.parsers.kub_evidence_check <kural.json> <kub_metni.txt>"
    if len(args) != 2:
        print(usage, file=sys.stderr)
        return 2
    try:
        rule = KubRule.model_validate_json(Path(args[0]).read_text(encoding="utf-8"))
        text = Path(args[1]).read_text(encoding="utf-8")
    except (OSError, ValueError) as e:  # ValidationError, ValueError alt sınıfıdır
        print(f"{usage}\n{e}", file=sys.stderr)
        return 2
    errors = check_evidence(rule, text)
    for e in errors:
        print(f"{e.kind} {e.field}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
