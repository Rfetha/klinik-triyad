"""Araç katmanının tek giriş noktası: okuma → araç çıktısı (K26: karar yok)."""

from rxlab.arac import kural_engine as ke
from rxlab.arac.antibiyogram_engine import antibiyogram_bulgulari
from rxlab.arac.degismezlik import bobrek_araliklari, bobrek_olcusu
from rxlab.arac.kapsam import kapsam_bulgulari
from rxlab.arac.kimlik import KimlikCozucu
from rxlab.arac.skor_engine import skor_bulgulari
from rxlab.arac.taban import KuralTabani
from rxlab.sozlesme.arac_cikti import AracCiktisi
from rxlab.sozlesme.okuma import Okuma


def calistir(okuma: Okuma, taban: KuralTabani) -> AracCiktisi:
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
    return AracCiktisi(
        ilaclar=[c.kimlik for c in cozumler],
        bobrek=bobrek_olcusu(aralik),
        lab_isaretleri=ke.lab_isaretleri(taban, okuma),
        skorlar=skorlar,
        bulgular=bulgular,
        celiskiler=ke.etkilesim_celiskileri(taban, cozumler),
        eucast_yorumlari=eucast_yorumlari,
        kural_surumleri=taban.okuma_ust_veriler(okuma),
    )
