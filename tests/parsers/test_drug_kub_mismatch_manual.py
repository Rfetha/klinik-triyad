from pathlib import Path

from rxlab.contracts.drug_consistency import KubMismatchManualTable

YOL = Path(__file__).resolve().parents[2] / "rules" / "archive" / "drug_kub_mismatch_approved.json"
ONAY_K77 = "kullanıcı onayı 2026-11-15"
ONAY_K81 = "kullanıcı onayı 2026-11-15 (K81)"
# K81: sınıflanmamış 12 üründen 11'i; AYRA 8 (KÜB başka ürüne ait) K84'te yazıldı
K81 = {
    8699642351155, 8683498449029,  # OROFEN %5 KREM
    8699715771927,  # KOPAQ
    8699540090972, 8699540020931,  # PIRFECT 200, 600
    8680712750053, 8699587751799, 8699587751744, 8699587751676,  # SERUM FIZYOLOJIK
    8699541153720,  # SUNO
    8699516092863,  # TARBETAX
}  # fmt: skip
AYRA_8 = 8699536011424
ONAY_K84 = "kullanıcı onayı 2026-11-15 (K84)"
ONAY_K91 = "K91 (kullanıcı onayı, 2026-11-15)"
K91_ORNEK = {  # 25 kayıt: 20 ayristirici_hatasi, 5 normallestirme
    8698856350091: "ayristirici_hatasi",  # ALDARA imikimod
    8699783790110: "ayristirici_hatasi",  # DYSPORT
    8699587161086: "normallestirme",  # GYNO FERRO SANOL
    8699525151469: "normallestirme",  # MONODOKS
}
# (c) sayılıp etken düzeltmesine alınan 3 ürün: BEPANTHEN PLUS, CONTRACTUBEX, PROCTO-GLYVENOL
K77_DISI = (8699546355174, 8699708340475, 8699559330014)


def test_ilac_kub_farkli_elle_kural_dosyasi_modelle_yuklenir_ve_onaylidir():
    tablo = KubMismatchManualTable.model_validate_json(YOL.read_text(encoding="utf-8"))
    barkodlar = [k.barkod for k in tablo.kararlar]
    assert tablo.onay == "onaylandi"
    assert "K73" in tablo.ust.kaynak and "K75" in tablo.ust.kaynak
    assert "bekliyor" not in tablo.ust.kaynak
    assert len(barkodlar) == len(set(barkodlar)) == 172 + 452 + len(K81) + 1 + 25
    assert "K77" in tablo.ust.kaynak
    k77 = [
        k
        for k in tablo.kararlar
        if ONAY_K77 in k.gerekce
        and ONAY_K81 not in k.gerekce
        and ONAY_K84 not in k.gerekce
    ]
    assert len(k77) == 452
    assert all(k.sinif != "gercek_etken_hatasi" for k in k77)
    assert not set(K77_DISI) & set(barkodlar)
    assert all(
        k.kub_etkin_madde_satiri
        for k in tablo.kararlar
        if k.sinif == "gercek_etken_hatasi"
    )


def test_ilac_kub_farkli_elle_k84_ayra_8_onay_izli_gercek_hata_degil():
    tablo = KubMismatchManualTable.model_validate_json(YOL.read_text(encoding="utf-8"))
    ayra = [k for k in tablo.kararlar if k.barkod == AYRA_8]
    assert len(ayra) == 1
    assert ayra[0].sinif == "ayristirici_hatasi"
    assert ONAY_K84 in ayra[0].gerekce and "AYRA PLUS" in ayra[0].gerekce
    assert "K84" in tablo.ust.kaynak


def test_ilac_kub_farkli_elle_k81_11_kayit_onay_izli():
    tablo = KubMismatchManualTable.model_validate_json(YOL.read_text(encoding="utf-8"))
    k81 = {k.barkod: k for k in tablo.kararlar if ONAY_K81 in k.gerekce}
    assert k81.keys() == K81 and len(K81) == 11
    assert "K81" in tablo.ust.kaynak
    assert all(k.sinif != "gercek_etken_hatasi" for k in k81.values())
    assert k81[8699516092863].sinif == "normallestirme"
    # PIRFECT 600: KÜB kodlaması bozuk, alıntı yok; dayanak TİTCK
    assert not k81[8699540020931].kub_etkin_madde_satiri
    assert "TİTCK" in k81[8699540020931].gerekce


def test_ilac_kub_farkli_elle_k91_25_kayit_onay_izli_siniflari_dogru():
    tablo = KubMismatchManualTable.model_validate_json(YOL.read_text(encoding="utf-8"))
    k91 = {k.barkod: k for k in tablo.kararlar if ONAY_K91 in k.gerekce}
    assert len(k91) == 25 and "K91" in tablo.ust.kaynak
    assert {b: k91[b].sinif for b in K91_ORNEK} == K91_ORNEK
    assert sum(k.sinif == "normallestirme" for k in k91.values()) == 5
    assert all(k.sinif != "gercek_etken_hatasi" for k in k91.values())
    assert all(k.kub_etkin_madde_satiri for k in k91.values())
    # botulinum (BOCOUTURE, NABOTA) düzeltme tablosunda
    assert not {8684172950008, 8680869372016} & k91.keys()
