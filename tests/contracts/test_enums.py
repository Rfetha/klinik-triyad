from rxlab.contracts.enums import DecisionLabel, FindingAction


def test_karar_etiketi_tezdeki_yedi_degeri_sirasiyla_tasir():
    assert [e.value for e in DecisionLabel] == [
        "ONAYLA",
        "UYAR",
        "DOZ_DÜZELT",
        "KONTRENDİKASYON",
        "MEVZUAT_UYUMSUZ",
        "SOR",
        "DEVRET",
    ]


def test_eylem_degerleri_ascii_ve_kub_semasiyla_uyumlu():
    assert all(e.value.isascii() for e in FindingAction)
    assert {"KONTRENDIKASYON", "DOZ_SINIRI", "UYAR"} <= {e.value for e in FindingAction}
