"""Kart 1.7.d (K14, K121, K122): KÜB taslak çıkarımı için görev paketi ve denetim.

Taslağı alt ajanlar yazar (kılavuz: parsers/prompts/kub_extract.md); bu modül yalnız paketleri
üretir ve taslakları denetler. Uydurulan alan = alıntısı KÜB metninde bulunmayan dolu alan (K24).

Kullanım: python -m rxlab.parsers.kub_extract packets | validate | cost
"""

import json
import sys
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ValidationError

from rxlab.contracts.kub import KubRule
from rxlab.parsers.kub_evidence_check import check_evidence

ROOT = Path(__file__).resolve().parents[3]
SELECTION = ROOT / "data" / "gold" / "selection.json"
DRAFT_DIR = ROOT / "rules" / "kub" / "taslak"
COST_PATH = ROOT / "reports" / "kub-extract-cost.json"
_SELECTION_KEYS = ("p18_documents", "random_documents")


class ProblemKind(StrEnum):
    MISSING_DRAFT = "MISSING_DRAFT"
    SCHEMA_INVALID = "SCHEMA_INVALID"
    WRONG_INGREDIENT = "WRONG_INGREDIENT"
    MISSING_SOURCE = "MISSING_SOURCE"
    UNKNOWN_FIELD = "UNKNOWN_FIELD"
    QUOTE_NOT_FOUND = "QUOTE_NOT_FOUND"
    QUOTE_WRONG_PAGE = "QUOTE_WRONG_PAGE"
    NOTES_INVALID = "NOTES_INVALID"
    COST_INVALID = "COST_INVALID"


@dataclass(frozen=True)
class Problem:
    kind: ProblemKind
    field: str = ""


@dataclass(frozen=True)
class Packet:
    document_id: str
    active_ingredient: str
    text_path: Path
    output_path: Path
    notes_path: Path


class Note(BaseModel):
    field: str
    rule_no: int
    note: str


def packets(selection: dict) -> list[Packet]:
    return [
        Packet(
            d["document_id"],
            d["active_ingredient"],
            ROOT / d["text_path"],
            DRAFT_DIR / f"{d['document_id']}.json",
            DRAFT_DIR / f"{d['document_id']}.notes.json",
        )
        for key in _SELECTION_KEYS
        for d in selection[key]
    ]


def validate_notes(path: Path) -> list[Problem]:
    try:
        for item in json.loads(path.read_text(encoding="utf-8")):
            Note.model_validate(item)
    except (
        OSError,
        ValueError,
        TypeError,
    ) as e:  # ValidationError, ValueError alt sınıfıdır
        return [Problem(ProblemKind.NOTES_INVALID, str(e).splitlines()[0])]
    return []


def validate_draft(path: Path, text_path: Path, ingredient: str) -> list[Problem]:
    """Şema + K122 kanıt denetimi + etken eşleşmesi; boş liste = geçti."""
    if not path.exists():
        return [Problem(ProblemKind.MISSING_DRAFT)]
    try:
        rule = KubRule.model_validate_json(path.read_text(encoding="utf-8"))
    except ValidationError as e:
        return [Problem(ProblemKind.SCHEMA_INVALID, str(e).splitlines()[0])]
    except ValueError as e:
        return [Problem(ProblemKind.SCHEMA_INVALID, str(e))]
    problems = [
        Problem(ProblemKind(e.kind.value), e.field)
        for e in check_evidence(rule, text_path.read_text(encoding="utf-8"))
    ]
    if rule.active_ingredient != ingredient:
        problems.append(Problem(ProblemKind.WRONG_INGREDIENT, rule.active_ingredient))
    return problems


@dataclass(frozen=True)
class Summary:
    total: int
    schema_ok: int
    missing_drafts: int
    bad_quote_fields: int  # alıntısı eksik ya da yanlış sayfada/yok
    fabricated: int  # alıntısı metinde bulunmayan dolu alan (K24 kabulü: 0)
    lines: tuple[str, ...]


_SCHEMA_STAGE = {ProblemKind.MISSING_DRAFT, ProblemKind.SCHEMA_INVALID}
_QUOTE_KINDS = {
    ProblemKind.MISSING_SOURCE,
    ProblemKind.UNKNOWN_FIELD,
    ProblemKind.QUOTE_NOT_FOUND,
    ProblemKind.QUOTE_WRONG_PAGE,
}


def summarize(pks: list[Packet]) -> Summary:
    lines, schema_ok, missing, bad, fab = [], 0, 0, 0, 0
    for p in pks:
        problems = validate_draft(p.output_path, p.text_path, p.active_ingredient)
        if p.notes_path.exists():
            problems += validate_notes(p.notes_path)
        kinds = {q.kind for q in problems}
        schema_ok += not (kinds & _SCHEMA_STAGE)
        missing += ProblemKind.MISSING_DRAFT in kinds
        bad += sum(q.kind in _QUOTE_KINDS for q in problems)
        fab += sum(q.kind == ProblemKind.QUOTE_NOT_FOUND for q in problems)
        lines += [f"{p.document_id} {q.kind} {q.field}".rstrip() for q in problems]
    return Summary(len(pks), schema_ok, missing, bad, fab, tuple(lines))


def validate_cost(data: dict, document_ids: set[str]) -> list[Problem]:
    problems = []
    for i, r in enumerate(data.get("records", [])):
        where = f"records[{i}]"
        if r.get("document_id") not in document_ids:
            problems.append(Problem(ProblemKind.COST_INVALID, f"{where}.document_id"))
        if not r.get("agent"):
            problems.append(Problem(ProblemKind.COST_INVALID, f"{where}.agent"))
        d = r.get("duration_s")
        if not isinstance(d, int | float) or d <= 0:
            problems.append(Problem(ProblemKind.COST_INVALID, f"{where}.duration_s"))
        t = r.get("tokens")  # isteğe bağlı: oturum token sayısını vermiyorsa yazılmaz
        if t is not None and (not isinstance(t, int) or t < 0):
            problems.append(Problem(ProblemKind.COST_INVALID, f"{where}.tokens"))
    return problems


def _load_packets() -> list[Packet]:
    return packets(json.loads(SELECTION.read_text(encoding="utf-8")))


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cmd = args[0] if args else ""
    if cmd == "packets":
        pks = _load_packets()
        DRAFT_DIR.mkdir(parents=True, exist_ok=True)
        out = [
            {
                "document_id": p.document_id,
                "active_ingredient": p.active_ingredient,
                "text_path": p.text_path.relative_to(ROOT).as_posix(),
                "output_path": p.output_path.relative_to(ROOT).as_posix(),
                "notes_path": p.notes_path.relative_to(ROOT).as_posix(),
            }
            for p in pks
        ]
        (DRAFT_DIR / "_packets.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"{len(out)} paket yazıldı")
        return 0
    if cmd == "validate":
        s = summarize(_load_packets())
        print(*s.lines, sep="\n") if s.lines else None
        print(
            f"şemadan geçen {s.schema_ok}/{s.total}; eksik taslak {s.missing_drafts}; "
            f"alıntısı eksik/yanlış alan {s.bad_quote_fields}; uydurulan alan {s.fabricated}"
        )
        return 1 if s.lines else 0
    if cmd == "cost":
        try:
            data = json.loads(COST_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"{COST_PATH}: {e}", file=sys.stderr)
            return 2
        problems = validate_cost(data, {p.document_id for p in _load_packets()})
        for q in problems:
            print(f"{q.kind} {q.field}")
        recs = data.get("records", [])
        print(
            f"{len(recs)} kayıt; toplam süre {sum(r.get('duration_s', 0) for r in recs):.0f} s; "
            f"token {sum(r.get('tokens') or 0 for r in recs)}"
        )
        return 1 if problems else 0
    print(
        "Kullanım: python -m rxlab.parsers.kub_extract packets|validate|cost",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
