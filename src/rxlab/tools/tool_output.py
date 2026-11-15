"""Araç katmanının tek giriş noktası: okuma → araç çıktısı (K26: karar yok)."""

from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import ToolOutput
from rxlab.tools import rule_checks as ke
from rxlab.tools.antibiogram_engine import antibiyogram_bulgulari
from rxlab.tools.identity import KimlikCozucu
from rxlab.tools.invariance import bobrek_araliklari, bobrek_olcusu
from rxlab.tools.rule_base import KuralTabani
from rxlab.tools.scope import kapsam_bulgulari
from rxlab.tools.score_engine import skor_bulgulari


def calistir(okuma: Reading, taban: KuralTabani) -> ToolOutput:
    """Saf ve deterministik. Sıra: KAPSAM, KIMLIK, BOBREK, LAB, MUKERRER, ETKILESIM, GEBELIK,
    ALERJI, ANTIBIYOGRAM, EK4D, EK4E, SKOR."""
    cozucu = KimlikCozucu(taban)
    cozumler = [cozucu.coz(i) for i in okuma.ilaclar]
    aralik = bobrek_araliklari(okuma)
    skorlar, skor_b = skor_bulgulari(okuma, cozumler)
    eucast_yorumlari, antibiyogram_b = antibiyogram_bulgulari(taban, okuma, cozumler)
    bulgular = [
        *kapsam_bulgulari(okuma, taban),
        *(b for c in cozumler for b in c.bulgular),
        *ke.bobrek_bulgulari(taban, cozumler, aralik),
        *ke.lab_bulgulari(taban, okuma, cozumler),
        *ke.mukerrer_bulgulari(cozumler),
        *ke.etkilesim_bulgulari(taban, cozumler),
        *ke.gebelik_bulgulari(taban, okuma, cozumler),
        *ke.alerji_bulgulari(taban, okuma, cozumler),
        *antibiyogram_b,
        *ke.ek4d_bulgulari(taban, okuma, cozumler),
        *ke.ek4e_bulgulari(taban, okuma, cozumler),
        *skor_b,
    ]
    return ToolOutput(
        ilaclar=[c.kimlik for c in cozumler],
        bobrek=bobrek_olcusu(aralik),
        lab_isaretleri=ke.lab_isaretleri(taban, okuma),
        skorlar=skorlar,
        bulgular=bulgular,
        celiskiler=ke.etkilesim_celiskileri(taban, cozumler),
        eucast_yorumlari=eucast_yorumlari,
        kural_surumleri=taban.okuma_ust_veriler(okuma),
    )
