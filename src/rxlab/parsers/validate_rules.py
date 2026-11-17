"""rules/*.json dosyalarını schemas/ altındaki şemalarla doğrular (pano 1.1.l).

Kullanım: uv run python -m rxlab.parsers.validate_rules [rule_dir]
Eşleme: rules/<ad>.json -> şema <ad> (SCHEMAS anahtarı). Hata varsa çıkış kodu 1.
"""

import json
import sys
from pathlib import Path

from rxlab.contracts.generate_schemas import SCHEMAS
from rxlab.contracts.validate import errors
from rxlab.text import normalize_class_key

RULES_DIR = Path(__file__).resolve().parents[3] / "rules"

# Why: elle hazırlanmış girdi tabloları; ayrıştırıcı çıktısı değil, şeması yok.
# ek4e_manual.json'un şekli ek4e şemasından farklıdır (kurallar/yapilandirildi sarmalı).
# drug_kub_mismatch_approved.json pydantic modeliyle (KubMismatchManualTable) yüklenirken doğrulanır.
# Açıkça raporlanır (ATLA), sessizce geçilmez.
SCHEMALESS_ENTRIES = frozenset(
    {"atc_ingredient_manual", "ek4e_manual", "drug_kub_mismatch_approved"}
)


# Why: onaylı sınıf tablosunun dosya adı (rules/drug_class_ingredient.json) şema adından ("..._ingredients") farklıdır.
CLASS_TABLE_STEMS = frozenset({"drug_class_ingredient", "drug_class_ingredients"})


def class_table_errors(document: dict) -> list[str]:
    """K138: anahtar ve takma adlar normalize_class_key biçiminde; takma ad hiçbir anahtar ya da başka takma adla çakışmaz."""
    classes = document["drug_classes"]
    issues = [
        f"{kind} normal biçimde değil: {name!r}"
        for key, drug_class in classes.items()
        for kind, name in [
            ("anahtar", key),
            *(("takma ad", a) for a in drug_class.get("aliases", [])),
        ]
        if normalize_class_key(name) != name
    ]
    owner: dict[str, str] = dict.fromkeys(classes, "anahtar")
    for key, drug_class in classes.items():
        for alias in drug_class.get("aliases", []):
            if alias in owner:
                issues.append(
                    f"takma ad çakışıyor: {alias!r} ({key!r}); zaten {owner[alias]!r}"
                )
            owner.setdefault(alias, key)
    return issues


def file_errors(file: Path) -> list[str]:
    if file.stem not in SCHEMAS and file.stem not in CLASS_TABLE_STEMS:
        return ["şeması olmayan kural dosyası"]
    try:
        document = json.loads(file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        return [f"okunamadı: {error}"]
    if file.stem in CLASS_TABLE_STEMS:
        issues = errors("drug_class_ingredients", document)
        return issues or class_table_errors(document)
    return errors(file.stem, document)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    directory = Path(args[0]) if args else RULES_DIR
    files = (
        sorted(
            [
                *directory.glob("*.json"),
                *directory.glob("archive/*.json"),
                *directory.glob(
                    "kub/kub.json"
                ),  # onaylı taban; taslak/ön-dolum taranmaz
            ]
        )
        if directory.is_dir()
        else []
    )
    if not files:
        print(
            f"HATA {directory}: dizin yok ya da içinde *.json yok, doğrulanacak bir şey yok"
        )
        return 1
    ok = skip = bad = 0
    for file in files:
        if file.stem in SCHEMALESS_ENTRIES and file.stem in SCHEMAS:
            bad += 1
            print(f"HATA {file.name}\n  istisna eskidi: şeması artık var")
        elif file.stem in SCHEMALESS_ENTRIES:
            print(f"ATLA {file.name}: elle girdi, şeması yok")
            skip += 1
            continue
        issues = file_errors(file)
        if issues:
            bad += 1
            print(f"HATA {file.name}")
            for issue in issues:
                print(f"  {issue}")
        else:
            ok += 1
            print(f"OK   {file.name}")
    print(f"Özet: {ok} OK, {bad} HATA, {skip} ATLA")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
