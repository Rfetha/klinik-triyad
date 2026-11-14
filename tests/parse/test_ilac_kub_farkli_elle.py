from pathlib import Path

from rxlab.sozlesme.ilac_tutarlilik import KubFarkliElleTablosu

YOL = Path(__file__).resolve().parents[2] / "kural" / "ilac_kub_farkli_elle.json"


def test_ilac_kub_farkli_elle_kural_dosyasi_modelle_yuklenir_ve_onaylidir():
    tablo = KubFarkliElleTablosu.model_validate_json(YOL.read_text(encoding="utf-8"))
    barkodlar = [k.barkod for k in tablo.kararlar]
    assert tablo.onay == "onaylandi"
    assert "K73" in tablo.ust.kaynak and "K75" in tablo.ust.kaynak
    assert "bekliyor" not in tablo.ust.kaynak
    assert len(barkodlar) == len(set(barkodlar))
    assert all(
        k.kub_etkin_madde_satiri
        for k in tablo.kararlar
        if k.sinif == "gercek_etken_hatasi"
    )
