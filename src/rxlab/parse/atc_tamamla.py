"""ATC'si 7 karakter olmayan ürünler için WHO dizininden tamamlama önerisi (K64).

Öneri yalnız taslağa girer; kullanıcı onayı olmadan düzeltme tablosuna yazılmaz. Tek etkenli ürünün
etken adı (yakın yazım kanıt değil) eksik ATC önekiyle başlayan tek maddeli WHO adlarıyla karşılaştırılır.
WHO'da 5. düzeyi olmayan 4./5. düzey kodlar (A02AH, B03AC...) eksik değildir: `who_grup_kodu_gecerli`.
"""

import re

from rxlab.parse.ilac_tutarlilik import (
    ILAC_OLMAYAN_ATC_ONEKI,
    _tek_madde,
    siniflandir,
)
from rxlab.sozlesme.ilac_tutarlilik import AtcOnerisi

# V06 genel besinler: etken adı olsa da ilaç değil (V07, V04CL: ortak sabit)
_ILAC_DEGIL = ("V06", *ILAC_OLMAYAN_ATC_ONEKI)


def _durum(
    u: dict, adlar: dict[str, str], grup_adlari: dict[str, str]
) -> tuple[str, dict[str, str]]:
    if u["atc"].startswith(_ILAC_DEGIL):
        return "ilac_degil", {}
    if u["atc"] in grup_adlari:
        return "who_grup_kodu_gecerli", {}
    if not u["etkenler"]:
        return "etken_yok", {}
    if len(u["etkenler"]) > 1 or re.search(r"[/+;,]| ve ", u["etkenler"][0]):
        return "cok_etkenli", {}
    kodlar = {
        kod: ad
        for kod, ad in adlar.items()
        if kod.startswith(u["atc"])
        and _tek_madde(ad)
        and siniflandir(u["etkenler"], ad)[0] == "tutarli"
    }
    return (
        "tek_kod" if len(kodlar) == 1 else "cok_kod" if kodlar else "eslesen_kod_yok"
    ), kodlar


def atc_tamamla(
    kimlik: dict, adlar: dict[str, str], grup_adlari: dict[str, str] | None = None
) -> list[AtcOnerisi]:
    """`grup_adlari`: WHO'da 4./5. düzeyde sonlanan geçerli kod → grup adı (tamamlanması gerekmez)."""
    grup_adlari = grup_adlari or {}
    sonuc = []
    for u in kimlik["urunler"]:
        if len(u["atc"]) == 7:
            continue
        durum, kodlar = _durum(u, adlar, grup_adlari)
        sonuc.append(
            AtcOnerisi(
                barkod=u["barkod"],
                ad=u["ad"],
                atc=u["atc"],
                etkenler=u["etkenler"],
                durum=durum,
                kodlar=kodlar,
                grup_adi=grup_adlari.get(u["atc"], ""),
            )
        )
    return sonuc
