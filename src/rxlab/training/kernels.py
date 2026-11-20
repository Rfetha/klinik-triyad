"""Qwen3.5 Gated DeltaNet fonksiyonlarının hangi uygulamaya çözüldüğü (fla | torch referansı).

transformers dekoratörü (hub_kernels.py:1000-1018) `fla`yı modül import anında dener; seçimi o anda yapar.
"""

import sys

GDN_FUNCTIONS = ("torch_chunk_gated_delta_rule", "torch_recurrent_gated_delta_rule")


def resolved_implementation(decorated):
    # Why: hub_kernels.py:1018-1033 seçilen uygulamayı `wrapped` kapanışında `implementation`
    # adıyla tutar (fla bulunamazsa `torch_function`'a düşer, satır 1002-1004). Ek sarmalayıcı
    # olursa `__wrapped__` zinciri (functools.wraps, satır 1028) izlenir.
    fn = decorated
    while fn is not None:
        if "implementation" in fn.__code__.co_freevars:
            return fn.__closure__[
                fn.__code__.co_freevars.index("implementation")
            ].cell_contents
        fn = getattr(fn, "__wrapped__", None)
    raise AssertionError("kapanışta `implementation` bulunamadı")


def block_fla() -> None:
    """fla import'unu başarısız kılar; transformers'ın Qwen3.5 modülü import edilmeden ÖNCE çağrılmalı.

    Süreç genelinde kalıcıdır (yalnız CLI girişinde çağır)."""
    sys.modules["fla"] = None


def gdn_path() -> str:
    """ "torch_reference" ya da "fla"; Qwen3.5 modülü bu çağrıyla import edilir."""
    from transformers.models.qwen3_5 import modeling_qwen3_5 as m

    paths = set()
    for name in GDN_FUNCTIONS:
        decorated = getattr(m, name)
        impl = resolved_implementation(decorated)
        paths.add(
            "torch_reference"
            if impl is decorated.__wrapped__
            else "fla"
            if impl.__module__.startswith("fla.")
            else impl.__module__
        )
    if len(paths) != 1:
        raise RuntimeError(f"GDN fonksiyonları farklı yollara çözüldü: {paths}")
    return paths.pop()


def require_reference_gdn() -> str:
    """K191: GDN referans PyTorch yoluna çözülmediyse RuntimeError."""
    path = gdn_path()
    if path != "torch_reference":
        raise RuntimeError(
            f"GDN yolu {path!r}, 'torch_reference' bekleniyordu (K191): transformers Qwen3.5 modülü "
            "block_fla() çağrılmadan önce import edilmiş olabilir"
        )
    return path
