"""Not başına daraltılmış okuma şeması (K127): `tani_icd10` yalnız notta yazılı kodlardan seçilir."""

import copy
import re

from rxlab.contracts.model_boundary import READING_KEYS
from rxlab.contracts.reading import MAX_DIAGNOSES, Reading

# Harf + 2 rakam + isteğe bağlı ".1-2 rakam"; sözcük içi (B12, ab12) ve noktasız alt kod (E119)
# eşleşmez. Kod nottaki yazımıyla alınır (büyük harf, noktalı): normalleştirme yok, araç K66 ile yapar.
_ICD10 = re.compile(r"(?<![A-Za-z0-9])[A-Z]\d{2}(?:\.\d{1,2})?(?![A-Za-z0-9])")


def note_icd10_codes(note: str) -> list[str]:
    """Notta yazılı ICD-10 kodları, ilk görülme sırasıyla, tekrarsız."""
    return list(dict.fromkeys(_ICD10.findall(note)))


def reading_schema(note: str) -> dict:
    """Okuma şeması; `tani_icd10` öğeleri notun kodlarıyla sınırlı, kod yoksa liste boş.

    Üst sınır min(MAX_DIAGNOSES, kod sayısı): K125 sınırı kalır, daraltılmış sınır döngüyü keser."""
    schema = copy.deepcopy(Reading.model_json_schema())
    node = schema["properties"][READING_KEYS["diagnosis_icd10"]]
    codes = note_icd10_codes(note)
    node["maxItems"] = min(MAX_DIAGNOSES, len(codes))
    if codes:
        node["items"] = {"type": "string", "enum": codes}
    return schema
