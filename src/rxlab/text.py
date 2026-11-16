"""Ad eşleme için ortak sadeleştirme (ilaç adı, etken, tanı adı)."""

import re

_DROPPED = frozenset(
    {
        "mg", "mcg", "ml", "g", "iu", "film", "tablet", "tb", "ftb", "kap", "kapsul",
        "surup", "supozituar", "ampul", "flakon", "krem", "jel", "damla", "draje",
    }
)  # fmt: skip


_FOLD = str.maketrans("ıçğöşü", "icgosu")


def _lowercase(text: str) -> str:
    # Why: str.lower() İ → "i̇" (birleşik nokta) üretir, I → "i" yapar; Türkçe kuralı elle uygulanır
    return text.replace("İ", "i").replace("I", "ı").lower()


def normalize_name(text: str) -> str:
    words = re.findall(r"[^\W\d_]+", _lowercase(text).translate(_FOLD))
    # Why: veri büyük harfli ASCII ("GLIFOR" → "glıfor"), etken adları yazım farkı taşır
    # ("Digoxin"/"Digoksin", "klorur"/"klorür"); eşleşme için Türkçe harfler ASCII'ye katlanır
    return " ".join(s for s in words if s not in _DROPPED)


def normalize_class_key(text: str) -> str:
    """Sınıf anahtarı: normalize_name gibi katlanır ama rakam korunur, sözcük atılmaz (K138: CYP3A4 ≠ CYP1A2, H1 ≠ H2)."""
    return " ".join(re.findall(r"[^\W_]+", _lowercase(text).translate(_FOLD)))


def normalize_unit(unit: str) -> str:
    # Why: Özarda PDF'i Yunanca mu (U+03BC), Reading sözleşmesi mikro işareti (U+00B5) kullanır
    return unit.replace("μ", "µ")


_DOTLESS_ICD = re.compile(r"([A-Z]\d{2})(\d+)")


def normalize_icd10(raw: str) -> str:
    """Büyük harf; noktasız "E119" 3. karakterden sonra noktalanır (K66). Geçersizse olduğu gibi döner."""
    code = raw.strip().upper()
    return (
        _DOTLESS_ICD.sub(r"\1.\2", code, count=1)
        if _DOTLESS_ICD.fullmatch(code)
        else code
    )
