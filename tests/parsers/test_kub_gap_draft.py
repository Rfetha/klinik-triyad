from rxlab.parsers.kub_gap_draft import ingredient_quote, kub_title, title_matches

KUB = (
    "<<<SAYFA 1>>>\n1 / 26\nKISA ÜRÜN BİLGİSİ\n1. BEŞERİ TIBBİ ÜRÜNÜN ADI\n"
    "PROGRAFTM 5 mg sert jelatin kapsül\n\n2. KALİTATİF VE KANTİTATİF BİLEŞİM\n"
    "Etkin madde:\nTakrolimus\n5 mg\n\nYardımcı madde(ler):\nLaktoz\n"
)


def test_kub_title_reads_section_one():
    assert kub_title(KUB) == "PROGRAFTM 5 mg sert jelatin kapsül"


def test_title_matches_brand_with_tm_suffix():
    assert title_matches("PROGRAF 5 MG 50 KAPSUL", "PROGRAFTM 5 mg sert jelatin kapsül")


def test_title_matches_generic_dosage_name_rejected():
    assert not title_matches("%10 DEKSTROZ 500 ML", "PF 1/4 POLİDEKS dekstroz")


def test_title_matches_other_brand_rejected():
    assert not title_matches("PROGRAF 5 MG", "PROGRASTAN 5 mg")


def test_ingredient_quote_is_verbatim_with_page():
    quote, page = ingredient_quote(KUB)
    assert quote == "Takrolimus 5 mg"
    assert page == 1


def test_ingredient_quote_drops_plural_label_remnant():
    text = KUB.replace("Etkin madde:", "Etkin madde(ler):")
    assert ingredient_quote(text)[0] == "Takrolimus 5 mg"
