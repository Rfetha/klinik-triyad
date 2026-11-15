from rxlab.parsers.kub_sampling import MANUAL_CLASS, wilson


def test_wilson_five_percent_gives_interval_in_report():
    lower, upper = wilson(5, 100)
    assert (round(lower, 4), round(upper, 4)) == (0.0215, 0.1118)


def test_manual_class_covers_eighteen_kub_different_products():
    assert len(MANUAL_CLASS) == 18
