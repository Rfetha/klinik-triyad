"""Not başına daraltılmış okuma şeması (K127): `tani_icd10` yalnız notta yazılı kodlardan seçilir."""

import copy
import re

from rxlab.contracts.model_boundary import READING_KEYS
from rxlab.contracts.reading import MAX_DIAGNOSES, Reading
from rxlab.text import normalize_icd10

# Notta yazılı ICD-10 benzeri belirteç: harf + 2 rakam + isteğe bağlı alt kod (".9", ",9", "9", ".649",
# "3x"); sözcük içi (ab12) eşleşmez. Belirteç araçla AYNI normalleştirmeyle (büyük harf, noktasız
# alt kod noktalanır; K66) alınır, geçersizse (E11,9, E11.649, N18.3X) olduğu gibi kalır: üst koda
# kesilmez, aracın K66 yolu bilinmeyen sayar. En çok 12 karakter (Icd10Code sınırı).
_ICD10_TOKEN = re.compile(
    r"(?<![A-Za-z0-9])[A-Za-z]\d{2}(?:[.,]?\d[0-9A-Za-z]{0,7})?(?![A-Za-z0-9])"
)


def note_icd10_codes(note: str) -> list[str]:
    """Notta yazılı ICD-10 benzeri belirteçler, normalleştirilmiş, ilk görülme sırasıyla, tekrarsız."""
    return list(dict.fromkeys(normalize_icd10(t) for t in _ICD10_TOKEN.findall(note)))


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
