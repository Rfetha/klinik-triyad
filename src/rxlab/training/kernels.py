"""Qwen3.5 Gated DeltaNet fonksiyonlarının hangi uygulamaya çözüldüğü (fla | torch referansı).

transformers dekoratörü (hub_kernels.py:1000-1018) `fla`yı modül import anında dener; seçimi o anda yapar.
"""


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
