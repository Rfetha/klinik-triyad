from pathlib import Path

from rxlab.sozlesme.ilac_tutarlilik import KubFarkliElleTablosu

YOL = Path(__file__).resolve().parents[2] / "kural" / "ilac_kub_farkli_elle.json"
ONAY_K77 = "kullanıcı onayı 2026-11-15"
# (c) sayılıp etken düzeltmesine alınan 3 ürün: BEPANTHEN PLUS, CONTRACTUBEX, PROCTO-GLYVENOL
K77_DISI = (8699546355174, 8699708340475, 8699559330014)


def test_ilac_kub_farkli_elle_kural_dosyasi_modelle_yuklenir_ve_onaylidir():
    tablo = KubFarkliElleTablosu.model_validate_json(YOL.read_text(encoding="utf-8"))
    barkodlar = [k.barkod for k in tablo.kararlar]
    assert tablo.onay == "onaylandi"
    assert "K73" in tablo.ust.kaynak and "K75" in tablo.ust.kaynak
    assert "bekliyor" not in tablo.ust.kaynak
    assert len(barkodlar) == len(set(barkodlar)) == 172 + 452
    assert "K77" in tablo.ust.kaynak
    k77 = [k for k in tablo.kararlar if ONAY_K77 in k.gerekce]
    assert len(k77) == 452
    assert all(k.sinif != "gercek_etken_hatasi" for k in k77)
    assert not set(K77_DISI) & set(barkodlar)
    assert all(
        k.kub_etkin_madde_satiri
        for k in tablo.kararlar
        if k.sinif == "gercek_etken_hatasi"
    )
