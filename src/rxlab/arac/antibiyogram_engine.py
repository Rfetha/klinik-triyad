"""Antibiyogram kontrolü: kültürdeki etken × reçetedeki antibiyotik → EUCAST yorumu ve bulgu (§3.5, K40)."""

from typing import Literal, NamedTuple

from rxlab.arac.cozum import Cozum
from rxlab.arac.taban import KuralTabani
from rxlab.arac.tarama import eylem_kumesi
from rxlab.metin import normalize_ad
from rxlab.sozlesme.arac_cikti import Bulgu, EucastYorumu
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from rxlab.sozlesme.eucast import MicSinir
from rxlab.sozlesme.eucast_ad_esleme import AdEsleme
from rxlab.sozlesme.okuma import KulturSonucu, Okuma

Kategori = Literal["S", "I", "R"]

# Why: MIC sınıflaması EUCAST sayfa adı ister; beklenen_direnc_elle.json'daki 10 etken için
# sayfalar xlsx'ten alındı. Listede olmayan etkenin MIC'i çevrilmez (test edilmemiş sayılır).
_SAYFA = {
    "Escherichia coli": "Enterobacterales",
    "Klebsiella pneumoniae": "Enterobacterales",
    "Proteus mirabilis": "Enterobacterales",
    "Enterococcus faecalis": "Enterococcus",
    "Pseudomonas aeruginosa": "Pseudomonas",
    "Staphylococcus aureus": "Staphylococcus",
    "Streptococcus pyogenes": "Streptococcus A,B,C,G",
    "Streptococcus pneumoniae": "S.pneumoniae",
    "Haemophilus influenzae": "H.influenzae",
    "Moraxella catarrhalis": "M.catarrhalis",
}
# "e coli" ve "escherichia coli" aynı etken
_KANONIK = {
    normalize_ad(yazim): etken
    for etken in _SAYFA
    for yazim in (etken, f"{etken[0]}. {etken.split()[1]}")
}
_KAYNAK = (
    "kural/eucast.json, kural/eucast_ad_esleme.json, kural/spektrum_tablosu.json (K40)"
)
_KAYNAK_ERP = "kural/beklenen_direnc_elle.json (EUCAST ERP v1.2, K40)"


class _Olcum(NamedTuple):
    kategori: Kategori
    kaynak: Literal["kultur", "mic"]
    mic: float | None
    sinir: MicSinir | None


def _adlar(e: AdEsleme) -> frozenset[str]:
    adlar = {normalize_ad(e.eucast_ad)}
    if e.durum == "tek_etken":
        adlar |= {normalize_ad(x) for x in e.ilaclardb_etkenler}
    return frozenset(adlar)


def _sinir_kategori(
    taban: KuralTabani, etken: str, esleme: AdEsleme, mic: float
) -> tuple[Kategori, MicSinir | None] | None:
    """Tek bir kategoriye varan sınır satırlarından; belirsizse (satır yok ya da farklı sonuç) None.

    shortcut: türe özgü satır kapsamın son ", " sonrasından okunur; parantez içi virgül
    (N.meningitidis gibi) yanlış dışlar, bu etkenler _SAYFA'da yok; eklenirken gözden geçir.
    """
    kisa = f"{etken[0]}. {etken.split()[1]}"
    adaylar = [
        s for s in taban.eucast.siniri
        if s.sayfa == _SAYFA.get(etken) and s.antibiyotik == esleme.eucast_ad
        and s.durum == "sayisal"
        and ("," not in s.kapsam or kisa in s.kapsam.rpartition(",")[2])
    ]  # fmt: skip
    kategoriler = {s.sinif(mic) for s in adaylar}
    if len(kategoriler) != 1:
        return None
    return kategoriler.pop(), adaylar[0] if len(adaylar) == 1 else None


def _olcum(
    taban: KuralTabani, kultur: KulturSonucu, etken: str, esleme: AdEsleme
) -> _Olcum | None:
    """Kültürde yazılı kategori, yoksa MIC'in EUCAST çevirisi; ikisi de yoksa None (test edilmedi)."""
    for a in kultur.antibiyogram:
        if normalize_ad(a.antibiyotik) not in _adlar(esleme):
            continue
        if a.sonuc is not None:
            return _Olcum(a.sonuc, "kultur", a.mic, None)
        if a.mic is not None and (c := _sinir_kategori(taban, etken, esleme, a.mic)):
            return _Olcum(c[0], "mic", a.mic, c[1])
    return None


def _daha_dar_duyarli(
    taban: KuralTabani, kultur: KulturSonucu, etken: str, ad: str
) -> list[str]:
    adaylar = taban.spektrum.daha_dar(etken, ad)
    eslemeler = {
        d: next((e for e in taban.eucast_ad_esleme.esleme if d in _adlar(e)), None)
        for d in adaylar
    }
    return [
        d for d, e in eslemeler.items()
        if e is not None and (o := _olcum(taban, kultur, etken, e)) and o.kategori == "S"
    ]  # fmt: skip


def _eylem(kategori: Kategori, daha_dar: list[str]) -> Eylem:
    if kategori == "R":
        return Eylem.KONTRENDIKASYON
    if kategori == "I":
        return Eylem.DOZ_SINIRI
    return Eylem.UYAR if daha_dar else Eylem.UYGUN


def _beklenen_direnc_mi(taban: KuralTabani, etken: str, atc: str) -> bool:
    return any(
        atc.startswith(kod)
        for e in taban.beklenen_direnc.etkenler if e.etken == etken
        for ajan in e.ajanlar for kod in ajan.atc
    )  # fmt: skip


def _bulgu(c: Cozum, etken: str, kural: str, kaynak: str, eylemler, eksik) -> Bulgu:
    return Bulgu(
        kontrol=KontrolTuru.ANTIBIYOGRAM, ilaclar=[c.okunan_ad], kural=f"{etken}: {c.ad} {kural}",
        kaynak=kaynak, eylem_kumesi=eylemler, eksik_alanlar=eksik,
    )  # fmt: skip


def _yorum(
    etken: str, c: Cozum, kategori, kaynak, dar: list[str], olcum: _Olcum | None = None
) -> EucastYorumu:
    sinir = olcum.sinir if olcum else None
    return EucastYorumu(
        etken=etken, antibiyotik=c.ad, kategori=kategori, kaynak=kaynak, daha_dar_duyarli=dar,
        mic=olcum.mic if olcum else None,
        s_en_fazla=sinir.s_en_fazla if sinir else None,
        r_den_buyuk=sinir.r_den_buyuk if sinir else None,
    )  # fmt: skip


def _ilac(
    taban: KuralTabani, kultur: KulturSonucu, etken: str, c: Cozum
) -> tuple[EucastYorumu, Bulgu | None] | None:
    if c.atc is None:
        return None
    if _beklenen_direnc_mi(taban, etken, c.atc):
        bulgu = _bulgu(
            c,
            etken,
            "beklenen doğal direnç (R)",
            _KAYNAK_ERP,
            [Eylem.KONTRENDIKASYON],
            [],
        )
        return _yorum(etken, c, "R", "beklenen_direnc", []), bulgu
    esleme = next((e for e in taban.eucast_ad_esleme.esleme if e.atc == c.atc), None)
    if esleme is None:
        return None
    dar = _daha_dar_duyarli(taban, kultur, etken, c.ad)
    olcum = _olcum(taban, kultur, etken, esleme)
    if olcum is None:
        # Why: test edilmemiş; S, I ve R denenir (değişmezlik b), karar kümesi belirsiz kalır
        kume, eksik = eylem_kumesi(
            {"kategori": ("S", "I", "R")}, lambda kategori: _eylem(kategori, dar)
        )
        bulgu = _bulgu(
            c,
            etken,
            "kültürde test edilmedi",
            _KAYNAK,
            kume,
            ["kultur"] if eksik else [],
        )
        return _yorum(etken, c, None, "test_edilmedi", dar), bulgu
    yorum = _yorum(etken, c, olcum.kategori, olcum.kaynak, dar, olcum)
    eylem = _eylem(olcum.kategori, dar)
    if eylem is Eylem.UYGUN:
        return yorum, None
    return yorum, _bulgu(
        c, etken, f"{olcum.kategori} ({olcum.kaynak})", _KAYNAK, [eylem], []
    )


def antibiyogram_bulgulari(
    taban: KuralTabani, okuma: Okuma, cozumler: list[Cozum]
) -> tuple[list[EucastYorumu], list[Bulgu]]:
    """Kültürdeki her etken × reçetedeki her antibiyotik. Kültür yoksa boş.

    Etkenin beklenen doğal direnci, kültürde yazılandan önce gelir (R sayılır).
    """
    sonuclar = [
        s
        for kultur in okuma.kultur or []
        for etken in [_KANONIK.get(normalize_ad(kultur.etken), kultur.etken.strip())]
        for c in cozumler
        if (s := _ilac(taban, kultur, etken, c)) is not None
    ]
    return [y for y, _ in sonuclar], [b for _, b in sonuclar if b is not None]
