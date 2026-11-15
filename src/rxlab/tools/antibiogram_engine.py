"""Antibiyogram kontrolü: kültürdeki etken × reçetedeki antibiyotik → EUCAST yorumu ve bulgu (§3.5, K40)."""

from typing import Literal, NamedTuple

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.eucast import MicBreakpoint
from rxlab.contracts.eucast_name_mapping import NameMapping
from rxlab.contracts.reading import CultureResult, Reading
from rxlab.contracts.tool_output import EucastInterpretation, Finding
from rxlab.text import normalize_ad
from rxlab.tools.resolution import Cozum
from rxlab.tools.rule_base import KuralTabani
from rxlab.tools.sweep import eylem_kumesi

Kategori = Literal["S", "I", "R"]

# Why: MIC sınıflaması EUCAST sayfa adı ister; expected_resistance_manual.json'daki 10 etken için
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
    "rules/eucast.json, rules/eucast_name_mapping.json, rules/spectrum_table.json (K40)"
)
_ANTIBIYOTIK_ATC = ("J01", "J04AB")
_KAYNAK_ERP = "rules/expected_resistance_manual.json (EUCAST ERP v1.2, K40)"


class _Olcum(NamedTuple):
    """kategori None: MIC var ama EUCAST satırı tek kategoriye varmıyor (kaynak test_edilmedi)."""

    kategori: Kategori | None
    kaynak: Literal["kultur", "mic", "test_edilmedi"]
    mic: float | None
    sinir: MicBreakpoint | None


_AGIRLIK = {"S": 0, "I": 1, "R": 2}


def _adlar(e: NameMapping) -> frozenset[str]:
    adlar = {normalize_ad(e.eucast_ad)}
    if e.durum == "tek_etken":
        adlar |= {normalize_ad(x) for x in e.ilaclardb_etkenler}
    return frozenset(adlar)


def _sinir_kategori(
    taban: KuralTabani, etken: str, esleme: NameMapping, mic: float
) -> tuple[Kategori, MicBreakpoint | None] | None:
    """Tek bir kategoriye varan sınır satırlarından; belirsizse None.

    Belirsiz: ilgili satır yok, satırlardan biri sayısal değil (parantez/IE/not) ya da
    sayısal satırlar farklı kategori veriyor (endikasyon belli değil).

    shortcut: türe özgü satır kapsamın son ", " sonrasından okunur; parantez içi virgül
    (N.meningitidis gibi) yanlış dışlar, bu etkenler _SAYFA'da yok; eklenirken gözden geçir.
    """
    kisa = f"{etken[0]}. {etken.split()[1]}"
    adaylar = [
        s for s in taban.eucast.siniri
        if s.sayfa == _SAYFA.get(etken) and s.antibiyotik == esleme.eucast_ad
        and ("," not in s.kapsam or kisa in s.kapsam.rpartition(",")[2])
    ]  # fmt: skip
    if not adaylar or any(s.durum != "sayisal" for s in adaylar):
        return None
    kategoriler = {s.interpret(mic) for s in adaylar}
    if len(kategoriler) != 1:
        return None
    return kategoriler.pop(), adaylar[0] if len(adaylar) == 1 else None


def _olcum(
    taban: KuralTabani, kultur: CultureResult, etken: str, esleme: NameMapping
) -> _Olcum | None:
    """Aynı ilaç için birden çok satırda en ağır kategori (R > I > S); belirsiz MIC satırı kesin S/I'yi gölgeler. Kültürde yazılı kategori,
    yoksa MIC'in EUCAST çevirisi; MIC çevrilemezse kategori None; satır yoksa None (test edilmedi)."""
    olcumler = []
    for a in kultur.antibiyogram:
        if normalize_ad(a.antibiyotik) not in _adlar(esleme):
            continue
        if a.sonuc is not None:
            olcumler.append(_Olcum(a.sonuc, "kultur", a.mic, None))
        elif a.mic is not None:
            c = _sinir_kategori(taban, etken, esleme, a.mic)
            olcumler.append(
                _Olcum(c[0], "mic", a.mic, c[1])
                if c
                else _Olcum(None, "test_edilmedi", a.mic, None)
            )
    kesin = [o for o in olcumler if o.kategori]
    en_kotu = max(kesin, key=lambda o: _AGIRLIK[o.kategori], default=None)
    # Why: belirsiz satır en kötü ihtimalde R'dir; kesin en kötü R ise sonuç değişmez, S/I ise
    # belirsiz satır onu gölgeleyebilir, kategori çıkarılmaz.
    if en_kotu is not None and en_kotu.kategori == "R":
        return en_kotu
    belirsiz = [o for o in olcumler if o.kategori is None]
    return belirsiz[0] if belirsiz else en_kotu


def _daha_dar_duyarli(
    taban: KuralTabani, kultur: CultureResult, etken: str, ad: str
) -> list[str]:
    adaylar = taban.spektrum.narrower(etken, ad)
    eslemeler = {
        d: next((e for e in taban.eucast_ad_esleme.esleme if d in _adlar(e)), None)
        for d in adaylar
    }
    return [
        d for d, e in eslemeler.items()
        if e is not None and (o := _olcum(taban, kultur, etken, e)) and o.kategori == "S"
    ]  # fmt: skip


def _eylem(kategori: Kategori, narrower: list[str]) -> FindingAction:
    if kategori == "R":
        return FindingAction.KONTRENDIKASYON
    if kategori == "I":
        return FindingAction.DOZ_SINIRI
    return FindingAction.UYAR if narrower else FindingAction.UYGUN


def _beklenen_direnc_mi(taban: KuralTabani, etken: str, atc: str) -> bool:
    return any(
        atc.startswith(kod)
        for e in taban.beklenen_direnc.etkenler if e.etken == etken
        for ajan in e.ajanlar for kod in ajan.atc
    )  # fmt: skip


def _bulgu(c: Cozum, etken: str, kural: str, kaynak: str, eylemler, eksik) -> Finding:
    return Finding(
        kontrol=CheckType.ANTIBIYOGRAM, ilaclar=[c.okunan_ad], kural=f"{etken}: {c.ad} {kural}",
        kaynak=kaynak, eylem_kumesi=eylemler, eksik_alanlar=eksik,
    )  # fmt: skip


def _yorum(
    etken: str, c: Cozum, kategori, kaynak, dar: list[str], olcum: _Olcum | None = None
) -> EucastInterpretation:
    sinir = olcum.sinir if olcum else None
    return EucastInterpretation(
        etken=etken, antibiyotik=c.ad, kategori=kategori, kaynak=kaynak, daha_dar_duyarli=dar,
        mic=olcum.mic if olcum else None,
        s_en_fazla=sinir.s_en_fazla if sinir else None,
        r_den_buyuk=sinir.r_den_buyuk if sinir else None,
    )  # fmt: skip


def _kural_eksik(c: Cozum, etken: str, neden: str) -> Finding:
    return _bulgu(c, etken, neden, _KAYNAK, [FindingAction.KURAL_EKSIK], [])


def _ilac(
    taban: KuralTabani, kultur: CultureResult, etken: str, c: Cozum
) -> tuple[EucastInterpretation | None, list[Finding]]:
    if c.atc is None or not c.atc.startswith(_ANTIBIYOTIK_ATC):
        return None, []
    ek = []
    if etken not in _SAYFA:
        # Why: K58 liste dışı etken: doğal direnç ve de-eskalasyon denetlenemedi, sessiz geçilmez
        ek.append(_kural_eksik(c, etken, "etken EUCAST tablolarında tanımlı değil"))
    if _beklenen_direnc_mi(taban, etken, c.atc):
        bulgu = _bulgu(
            c,
            etken,
            "beklenen doğal direnç (R)",
            _KAYNAK_ERP,
            [FindingAction.KONTRENDIKASYON],
            [],
        )
        return _yorum(etken, c, "R", "beklenen_direnc", []), [bulgu, *ek]
    esleme = next((e for e in taban.eucast_ad_esleme.esleme if e.atc == c.atc), None)
    if esleme is None:
        return None, [
            *ek,
            _kural_eksik(c, etken, "antibiyotik EUCAST ad eşlemesinde yok"),
        ]
    dar = _daha_dar_duyarli(taban, kultur, etken, c.ad)
    olcum = _olcum(taban, kultur, etken, esleme)
    if olcum is None or olcum.kategori is None:
        # Why: test edilmemiş ya da MIC çevrilemedi; S, I ve R denenir (değişmezlik b)
        eksik = "kultur" if olcum is None else "endikasyon"
        kume, belirsiz = eylem_kumesi(
            {"kategori": ("S", "I", "R")}, lambda kategori: _eylem(kategori, dar)
        )
        neden = (
            "kültürde test edilmedi"
            if olcum is None
            else f"MIC {olcum.mic} EUCAST'te tek kategoriye çevrilemedi"
        )
        bulgu = _bulgu(c, etken, neden, _KAYNAK, kume, [eksik] if belirsiz else [])
        return _yorum(etken, c, None, "test_edilmedi", dar, olcum), [bulgu, *ek]
    yorum = _yorum(etken, c, olcum.kategori, olcum.kaynak, dar, olcum)
    eylem = _eylem(olcum.kategori, dar)
    if eylem is FindingAction.UYGUN:
        return yorum, ek
    return yorum, [
        _bulgu(c, etken, f"{olcum.kategori} ({olcum.kaynak})", _KAYNAK, [eylem], []),
        *ek,
    ]


def antibiyogram_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: list[Cozum]
) -> tuple[list[EucastInterpretation], list[Finding]]:
    """Kültürdeki her etken × reçetedeki her antibiyotik (ATC J01, J04AB). Kültür yoksa boş.

    Etkenin beklenen doğal direnci, kültürde yazılandan önce gelir (R sayılır). Kural bulunamayan
    durumlar KURAL_EKSIK bulgusudur, sessiz atlanmaz.
    """
    sonuclar = [
        _ilac(taban, kultur, etken, c)
        for kultur in okuma.kultur or []
        for etken in [_KANONIK.get(normalize_ad(kultur.etken), kultur.etken.strip())]
        for c in cozumler
    ]
    return (
        [y for y, _ in sonuclar if y is not None],
        [b for _, bs in sonuclar for b in bs],
    )
