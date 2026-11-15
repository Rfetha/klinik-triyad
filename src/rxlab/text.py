"""Ad eşleme için ortak sadeleştirme (ilaç adı, etken, tanı adı)."""

import re

_ATILAN = frozenset(
    {
        "mg", "mcg", "ml", "g", "iu", "film", "tablet", "tb", "ftb", "kap", "kapsul",
        "surup", "supozituar", "ampul", "flakon", "krem", "jel", "damla", "draje",
    }
)  # fmt: skip


_KATLA = str.maketrans("ıçğöşü", "icgosu")


def _kucult(metin: str) -> str:
    # Why: str.lower() İ → "i̇" (birleşik nokta) üretir, I → "i" yapar; Türkçe kuralı elle uygulanır
    return metin.replace("İ", "i").replace("I", "ı").lower()


def normalize_ad(metin: str) -> str:
    sozcukler = re.findall(r"[^\W\d_]+", _kucult(metin).translate(_KATLA))
    # Why: veri büyük harfli ASCII ("GLIFOR" → "glıfor"), etken adları yazım farkı taşır
    # ("Digoxin"/"Digoksin", "klorur"/"klorür"); eşleşme için Türkçe harfler ASCII'ye katlanır
    return " ".join(s for s in sozcukler if s not in _ATILAN)


def normalize_birim(birim: str) -> str:
    # Why: Özarda PDF'i Yunanca mu (U+03BC), Reading sözleşmesi mikro işareti (U+00B5) kullanır
    return birim.replace("μ", "µ")
