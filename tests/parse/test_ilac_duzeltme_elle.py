import json
from datetime import date
from pathlib import Path

from rxlab.parse.ilac_tutarlilik import siniflandir
from rxlab.sozlesme.ilac_duzeltme import IlacDuzeltmeTablosu
from rxlab.sozlesme.ilac_tutarlilik import KubFarkliElleTablosu

KURAL = Path(__file__).resolve().parents[2] / "kural"
ONAY = "kullanıcı onayı 2026-11-14 (K73)"
NOROGRIZOVIM = 8699525757685
ESTER_ON_ILAC = {  # K73: (b) → (a), ester/ön-ilaç adı yanlış
    8699874080359, 8699844772536, 8699828090908, 8699828090915, 8699606866688,
    8683280337084, 8680400771155, 8699828750345, 8699693150059, 8699693150127,
}  # fmt: skip
# siniflandir (WHO adı) etken kümesini tutarlı bulmaz: yazılmadı, onaysız tutarsız kalır
YAZILAMAYAN = {
    8699606866688,  # FOSEMAZON: WHO aprepitant, KÜB fosaprepitant dimeglumin
    8699828090908, 8699828090915,  # MOFECEPT: WHO mycophenolic acid, KÜB mikofenolat mofetil
    8699680030173, 8699680030197,  # DOPADEX SR: WHO "decarboxylase inhibitor" üyesi tablosunda karbidopa yok
}  # fmt: skip


def _duzeltme() -> IlacDuzeltmeTablosu:
    return IlacDuzeltmeTablosu.model_validate_json(
        (KURAL / "ilac_duzeltme_elle.json").read_text(encoding="utf-8")
    )


def _gercek_etken_hatalari():
    elle = KubFarkliElleTablosu.model_validate_json(
        (KURAL / "ilac_kub_farkli_elle.json").read_text(encoding="utf-8")
    )
    return [k for k in elle.kararlar if k.sinif == "gercek_etken_hatasi"]


def test_ilac_duzeltme_elle_onay_tarihi_ve_barkod_tekil():
    t = _duzeltme()
    barkodlar = [d.barkod for d in t.duzeltmeler]
    assert t.onay_tarihi == date(2026, 11, 14)
    assert len(barkodlar) == len(set(barkodlar))


def test_ilac_duzeltme_elle_her_kayit_k73_onayi_tasir_norogrizovim_yok():
    t = _duzeltme()
    assert all(ONAY in d.gerekce for d in t.duzeltmeler)
    assert NOROGRIZOVIM not in {d.barkod for d in t.duzeltmeler}


def test_ilac_kub_farkli_elle_ester_on_ilac_on_urun_gercek_etken_hatasi():
    elle = KubFarkliElleTablosu.model_validate_json(
        (KURAL / "ilac_kub_farkli_elle.json").read_text(encoding="utf-8")
    )
    secilen = [k for k in elle.kararlar if k.barkod in ESTER_ON_ILAC]
    assert len(secilen) == 10
    assert all(k.sinif == "gercek_etken_hatasi" for k in secilen)
    assert all("K73: ester/ön-ilaç adı yanlış" in k.gerekce for k in secilen)
    assert len(_gercek_etken_hatalari()) == 55


def test_ilac_duzeltme_elle_gercek_etken_hatalari_kub_alintili_ve_who_ile_tutarli():
    who = json.loads((KURAL / "atc_who.json").read_text(encoding="utf-8"))["adlar"]
    duzeltme = {d.barkod: d for d in _duzeltme().duzeltmeler}
    assert not YAZILAMAYAN & duzeltme.keys()
    for k in _gercek_etken_hatalari():
        if k.barkod in YAZILAMAYAN:
            continue
        d = duzeltme[k.barkod]
        assert ".txt" in d.gerekce and k.kub_etkin_madde_satiri in d.gerekce
        assert siniflandir(d.etkenler, who[d.atc])[0] == "tutarli", d.ad
