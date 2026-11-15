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


def normalize_unit(unit: str) -> str:
    # Why: Özarda PDF'i Yunanca mu (U+03BC), Reading sözleşmesi mikro işareti (U+00B5) kullanır
    return unit.replace("μ", "µ")
