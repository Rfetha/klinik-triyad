"""Kart 1.6.a (K112, K115, K116): insan altın tablosu için 25 belge seçimi ve boş şablon.

Kullanım: `uv run python -m rxlab.parsers.gold_selection` -> data/gold/selection.json ve
data/gold/human_gold_25.template.json. Hiçbir KÜB değeri doldurulmaz (R9, K24): yalnız etken adı yazılır.
Doğrulama: `python -m rxlab.parsers.gold_selection validate <dosya>`.
"""

import json
import random
import sys
from pathlib import Path

from rxlab.contracts.kub import KubRule
from rxlab.contracts.table_meta import TableMeta

ROOT = Path(__file__).resolve().parents[3]
SEED = 20261116
RANDOM_SIZE = 20
OKUMA = ROOT / "pilots" / "ikinci_okuyucu" / "okuma.json"
UYUM = ROOT / "pilots" / "ikinci_okuyucu" / "uyum.json"
TXT_DIRS = (ROOT / "pilots" / "kub" / "txt", ROOT / "pilots" / "kub_genis" / "txt")
OUT_DIR = ROOT / "data" / "gold"
SELECTION_PATH = OUT_DIR / "selection.json"
TEMPLATE_PATH = OUT_DIR / "human_gold_25.template.json"

# Adlar tez §3.2 satır 521'den (P18'de iki okumanın ayrıştığı 5 belge).
P18_INGREDIENTS = (
    "emicizumab",
    "risdiplam",
    "etanersept",
    "pembrolizumab",
    "tamsulosin",
)
METHOD = (
    "P18'de iki okumanın ayrıştığı 5 belge tez §3.2 satır 521'deki adlardan alınır "
    "(uyum.json yalnız sayı doğrulamasıdır: 4 tür farkı, 1 alan farkı); P18'in okuduğu 52 "
    f"metinli KÜB'ün kalan 47'sinden sorted(kalan) üzerinde random.Random({SEED}).sample ile "
    f"{RANDOM_SIZE} belge seçilir; kalan 27 geliştirme kümesidir."
)


def _entry(document_id: str) -> dict:
    paths = [
        d / f"{document_id}.txt"
        for d in TXT_DIRS
        if (d / f"{document_id}.txt").exists()
    ]
    if len(paths) != 1:
        raise ValueError(
            f"{document_id}: tam bir metin dosyası beklenir, bulunan {paths}"
        )
    return {
        "document_id": document_id,
        "active_ingredient": document_id.split("_")[0],
        "text_path": paths[0].relative_to(ROOT).as_posix(),
    }


def p18_document_ids(all_ids: list[str]) -> list[str]:
    ids = []
    for ingredient in P18_INGREDIENTS:
        matches = [i for i in all_ids if i.split("_")[0] == ingredient]
        if len(matches) != 1:
            raise ValueError(
                f"{ingredient}: okuma.json'da tam bir eşleşme beklenir, {matches}"
            )
        ids.append(matches[0])
    return ids


def build_selection() -> dict:
    all_ids = list(json.loads(OKUMA.read_text(encoding="utf-8")))
    p18 = p18_document_ids(all_ids)
    rest = sorted(set(all_ids) - set(p18))
    random_ids = random.Random(SEED).sample(rest, RANDOM_SIZE)
    development = sorted(set(rest) - set(random_ids))
    return {
        "seed": SEED,
        "method": METHOD,
        "p18_documents": [_entry(i) for i in p18],
        "random_documents": [_entry(i) for i in random_ids],
        "development_documents": [_entry(i) for i in development],
    }


def build_template(selection: dict) -> dict:
    """Belge bazlı iskelet (K116): kimlik -> boş KubRule; etken adı dışındaki her değer boş."""
    documents = selection["p18_documents"] + selection["random_documents"]
    return {
        "meta": {
            "table": "KÜB",
            "source": "",
            "rule_version_date": None,
            "valid_until": None,
        },
        "documents": {
            d["document_id"]: {
                "active_ingredient": d["active_ingredient"],
                "kub_date": None,
                "measure": None,
                "bands": [],
                "normal_max_mg_per_day": None,
                "indication": None,
                "condition": None,
                "lab": [],
                "pregnancy": None,
                "hypersensitivity": [],
                "interactions": [],
                "source": "",
                "conflicts": [],
                "field_sources": {},
            }
            for d in documents
        },
    }


def validate_filled(filled: dict, selection: dict) -> None:
    """Doldurulmuş dosyayı doğrular; ilk hatada belge kimliğiyle ValueError."""
    expected = {
        d["document_id"]
        for d in selection["p18_documents"] + selection["random_documents"]
    }
    if set(filled["documents"]) != expected:
        raise ValueError(
            f"anahtar kümesi seçimle eşleşmiyor: eksik {sorted(expected - set(filled['documents']))}, "
            f"fazla {sorted(set(filled['documents']) - expected)}"
        )
    TableMeta.model_validate(filled["meta"])
    for document_id, rule in filled["documents"].items():
        try:
            KubRule.model_validate(rule)
        except ValueError as error:
            raise ValueError(f"{document_id}: {error}") from error


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["validate"]:
        validate_filled(
            json.loads(Path(argv[1]).read_text(encoding="utf-8")),
            json.loads(SELECTION_PATH.read_text(encoding="utf-8")),
        )
        return 0
    selection = build_selection()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path, document in (
        (SELECTION_PATH, selection),
        (TEMPLATE_PATH, build_template(selection)),
    ):
        path.write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
