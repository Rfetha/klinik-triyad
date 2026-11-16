"""EK-4/D ilaç yapraklarını ilaclardb ATC'sine bağlar (Kart 1.1.e, 1.1.f).

Kullanım: uv run python -m rxlab.parsers.match_ek4d
Sıra: elle taslak satırı (manual; doluysa, kullanıcı kararı) → exact (ad, etken sözcükleriyle başlar)
→ prefix6 (6 harf önekini yalnız tek etken taşıyorsa). Başka bir şey otomatik bağlanmaz.
"""

import json
from collections import defaultdict
from pathlib import Path

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.ek4d import Ek4dTable, Node
from rxlab.contracts.ek4d_atc import (
    AtcLink,
    DrugClassMappingDraft,
    Ek4dAtcTable,
    Ek4dUnmatchedTable,
    Unmatched,
)
from rxlab.text import normalize_name

ROOT = Path(__file__).resolve().parents[3]
PREFIX_LENGTH = 6
SHORTEST_KEY = 5  # Why: 5 harften kısa ad (ör. "dapson") önekle rastgele etkenlere uyar
_SOURCE = (
    "SUT EK-4/D (rules/ek4d.json) + ilaclardb (rules/archive/drug_ilaclardb_raw.json); "
    "sürüm tarihi EK-4/D'ninkidir"
)


def _key(name: str) -> str:
    return "".join(normalize_name(name).split())


def ingredient_index(drug: DrugIdentityRawTable) -> dict[str, set[str]]:
    """Normalleşmiş etken adı (sözcükler boşlukla) → o etkeni taşıyan ürünlerin ATC kodları."""
    index: dict[str, set[str]] = defaultdict(set)
    for product in drug.products:
        for ingredient in product.ingredients:
            index[normalize_name(ingredient)].add(product.atc)
    return index


def match_ingredient(
    name: str, index: dict[str, set[str]]
) -> tuple[str, list[str], list[str]] | str:
    """(yontem, atc, aday etkenler) ya da eşleşmeme nedeni (metin)."""
    words = normalize_name(name).split()
    # Why: tuz/biçim eki ("hcl", "sodyum") addan sonra gelebilir; baştan sözcük sözcük karşılaştırılır
    full_match = sorted(e for e in index if e.split()[: len(words)] == words and words)
    if full_match:
        return "exact", _atc(full_match, index), full_match
    key = _key(name)
    if len(key) < SHORTEST_KEY:
        return "etken adı çok kısa"
    prefix = key[:PREFIX_LENGTH]
    candidates = sorted(e for e in index if "".join(e.split()).startswith(prefix))
    if not candidates:
        return "ilaclardb'de etken yok"
    if len({"".join(e.split()) for e in candidates}) > 1:
        return "çoklu aday: " + ", ".join(candidates)
    return "prefix6", _atc(candidates, index), candidates


def _atc(ingredients: list[str], index: dict[str, set[str]]) -> list[str]:
    return sorted(set().union(*(index[e] for e in ingredients)))


def _own_disease(d: Node) -> bool:
    return bool(d.icd) and d.disease == d.no


def drug_leaves(ek4d: Ek4dTable) -> list[Node]:
    """Kesin ilaç yaprakları: ICD'siz ya da kendi ICD'si olup hastalığı bir ata olan (4.3.3 AF, K66).

    Kendi hastalığı olan ICD'li yapraklar (hastalik == no) ayrıdır: çoğu hastalık satırıdır
    (8.1.1 Aplastik anemi), bazısı ilaçtır (9.2.28 Ustekinumab); `esle` yalnız eşleşenleri bağlar.
    """
    return [d for d in ek4d.nodes if d.leaf and not _own_disease(d)]


def match(
    ek4d: Ek4dTable, drug: DrugIdentityRawTable, draft: DrugClassMappingDraft
) -> tuple[Ek4dAtcTable, Ek4dUnmatchedTable]:
    ingredients = ingredient_index(drug)
    links: list[AtcLink] = []
    unmatched_items: list[Unmatched] = []
    exact = {d.no for d in drug_leaves(ek4d)}
    for leaf in (d for d in ek4d.nodes if d.leaf):
        row = draft.rows.get(leaf.no)
        if row and row.atc_prefixes:  # Why: elle karar otomatik eşleşmeden önce gelir
            method, atc = "manual", sorted(row.atc_prefixes)
        else:
            result = match_ingredient(leaf.name, ingredients)
            if isinstance(result, str):
                if leaf.no not in exact:  # hastalık satırı olabilir: listelenmez
                    continue
                reason = row.rationale if row else f"taslak satırı yok ({result})"
                unmatched_items.append(
                    Unmatched(no=leaf.no, name=leaf.name, reason=reason)
                )
                continue
            method, atc, _ = result
            if method == "prefix6" and leaf.no not in exact:
                continue  # Why: hastalık adı önekle ilaca uyar (Paroksismal → paroksetin)
        links.append(AtcLink(no=leaf.no, name=leaf.name, atc=atc, method=method))
    upper = ek4d.meta.model_copy(update={"source": _SOURCE})
    return (
        Ek4dAtcTable(meta=upper.model_copy(update={"table": "ek4d_atc"}), links=links),
        Ek4dUnmatchedTable(
            meta=upper.model_copy(update={"table": "ek4d_unmatched"}),
            unmatched=unmatched_items,
        ),
    )


def _write(path: Path, model) -> None:
    path.write_text(
        json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    rule = ROOT / "rules"
    atc, unmatched = match(
        Ek4dTable.model_validate_json((rule / "ek4d.json").read_text("utf-8")),
        DrugIdentityRawTable.model_validate_json(
            (rule / "archive" / "drug_ilaclardb_raw.json").read_text("utf-8")
        ),
        DrugClassMappingDraft.model_validate_json(
            (rule / "drug_class_mapping_ek4d.json").read_text("utf-8")
        ),
    )
    _write(rule / "ek4d_atc.json", atc)
    _write(rule / "ek4d_unmatched.json", unmatched)


if __name__ == "__main__":
    main()
