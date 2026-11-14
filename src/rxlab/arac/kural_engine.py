"""Kural motoru: KÜB bantları, lab, mükerrer, etkileşim, gebelik, alerji, EK-4/D, EK-4/E.

Her işlev bulgu listesi döner; karar vermez (K26). Eksik alan taraması `arac.tarama` ile.
Bölümler: ortak, böbrek (3.5), lab (3.5); T1 ve T3 bölümleri (3.6) dosyanın sonuna eklenir.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import inf, nextafter

from rxlab.arac.cozum import Cozum
from rxlab.arac.degismezlik import BobrekAraliklari
from rxlab.arac.taban import KuralTabani
from rxlab.arac.tarama import eylem_kumesi
from rxlab.metin import normalize_ad, normalize_birim
from rxlab.sozlesme.arac_cikti import Bulgu, LabIsareti
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru, Olcu
from rxlab.sozlesme.kub import Bant
from rxlab.sozlesme.okuma import Okuma
from rxlab.sozlesme.ozarda import OzardaTesti

Uc = tuple[float, float]

# --- ortak ---------------------------------------------------------------------------


def _bulgu(kontrol, ilaclar, kural, kaynak, eylemler, eksik=(), deger=None) -> Bulgu:
    return Bulgu(
        kontrol=kontrol, ilaclar=list(ilaclar), kural=kural, kaynak=kaynak,
        eylem_kumesi=list(eylemler), eksik_alanlar=list(eksik), deger=deger,
    )  # fmt: skip


def _nokta_eylemi(
    bantlar: Sequence[Bant], normal_maks: float | None, x: float, doz: float
) -> Eylem:
    """x ölçü değerindeki eylem. Bant [alt, ust); bantların dışı UYGUN, normal_maks aşımı DOZ_SINIRI (D8, K59-10)."""
    eslesen = [
        b for b in bantlar
        if (b.alt is None or x >= b.alt) and (b.ust is None or x < b.ust)
    ]  # fmt: skip
    if not eslesen:
        asim = normal_maks is not None and doz > normal_maks
        return Eylem.DOZ_SINIRI if asim else Eylem.UYGUN
    # Why: örtüşen bantta en ağır eylem alınır (Eylem sırası ağırdan hafife)
    return min(
        (
            Eylem.UYGUN
            if b.eylem is Eylem.DOZ_SINIRI and doz <= b.maks_mg_gun
            else b.eylem
            for b in eslesen
        ),
        key=list(Eylem).index,
    )


def _kume(
    bantlar: Sequence[Bant],
    normal_maks: float | None,
    noktalar: Sequence[float],
    doz: Uc,
    eksik_adlari: Mapping[str, Sequence[str]],
) -> tuple[list[Eylem], list[str]]:
    """Ölçü noktaları × günlük doz uçlarının eylem kümesi (tarama.eylem_kumesi) ve eksik Okuma alanları.

    eksik_adlari: "olcu" ve "doz" eksenlerinin belirsizse hangi Okuma alanlarına karşılık geldiği.
    Doz ekseni yalnız doza duyarlı kuralda (DOZ_SINIRI bandı ya da normal_maks) taranır.
    """
    doz_duyarli = normal_maks is not None or any(
        b.eylem is Eylem.DOZ_SINIRI for b in bantlar
    )
    dozlar = sorted(set(doz)) if doz_duyarli else [doz[0]]
    sirali, belirsiz = eylem_kumesi(
        {"olcu": list(noktalar), "doz": dozlar},
        lambda olcu, doz: _nokta_eylemi(bantlar, normal_maks, olcu, doz),
    )
    return sirali, list(dict.fromkeys(n for a in belirsiz for n in eksik_adlari[a]))


# --- böbrek (3.5) --------------------------------------------------------------------

_BOBREK_ILGILI_EKSIK = {
    Olcu.GFR: ("yas", "cinsiyet", "kreatinin"),
    Olcu.CRCL: ("yas", "cinsiyet", "kilo_kg", "kreatinin"),
    Olcu.SCR: ("kreatinin",),
}


def _araliktaki_noktalar(lo: float, hi: float, bantlar: Sequence[Bant]) -> set[float]:
    """[lo, hi] içindeki her bant ve boşluk bölgesinden en az bir nokta: uçlar, bant sınırları ve hemen altları."""
    noktalar = {lo, hi}
    for b in bantlar:
        for s in (b.alt, b.ust):
            if s is not None and lo <= s <= hi:
                noktalar.add(s)
                if s > lo:
                    noktalar.add(nextafter(s, -inf))
    return noktalar


def bobrek_bulgulari(
    taban: KuralTabani, cozumler: Sequence[Cozum], bobrek: BobrekAraliklari
) -> list[Bulgu]:
    """Etken başına en çok bir BOBREK bulgusu: KÜB kuralı yoksa KURAL_EKSIK (K7); kimliği çözülemeyen ilaç bulgu üretmez."""
    bulgular = []
    for c in cozumler:
        for etken in c.etkenler:
            kural = taban.kub_kurali(etken)
            if kural is None:
                bulgular.append(_bulgu(
                    KontrolTuru.BOBREK, [etken], "KÜB kuralı yok (K7)",
                    "KÜB kural tabanı", [Eylem.KURAL_EKSIK],
                ))  # fmt: skip
                continue
            if not kural.bantlar and kural.normal_maks_mg_gun is None:
                continue
            if kural.bantlar:
                araliklar = {
                    Olcu.GFR: bobrek.egfr,
                    Olcu.CRCL: bobrek.crcl,
                    Olcu.SCR: (bobrek.kreatinin_mg_dl or (0.0, inf),),
                }[kural.olcu]  # fmt: skip
                ilgili = _BOBREK_ILGILI_EKSIK[kural.olcu]
            else:  # yalnız normal_maks_mg_gun: ölçüden bağımsız
                araliklar, ilgili = ((0.0, inf),), ()
            noktalar = {
                n for lo, hi in araliklar for n in _araliktaki_noktalar(lo, hi, kural.bantlar)
            }  # fmt: skip
            sirali, eksik = _kume(
                kural.bantlar, kural.normal_maks_mg_gun, sorted(noktalar), (c.doz_alt, c.doz_ust),
                {"olcu": [e for e in bobrek.eksik if e in ilgili], "doz": c.doz_eksik},
            )  # fmt: skip
            ad = kural.olcu.value if kural.bantlar else "normal_maks_mg_gun"
            bulgular.append(_bulgu(
                KontrolTuru.BOBREK, [etken], f"KÜB böbrek kademesi ({ad})", kural.kaynak, sirali, eksik,
                deger=f"{ad} {min(a for a, _ in araliklar):g}-{max(u for _, u in araliklar):g}",
            ))  # fmt: skip
    return bulgular


# --- lab (3.5) -----------------------------------------------------------------------

# Why: P13 not yazımları → Özarda kodu; tablo tezde yok (Ö10). Kodla doğrudan eşleşen ad da kabul.
_TEST_KOD = {
    "k": "K", "potasyum": "K", "na": "Na", "sodyum": "Na", "alt": "ALT", "sgpt": "ALT",
    "ast": "AST", "sgot": "AST", "kre": "CRE", "kreatinin": "CRE",
}  # fmt: skip
_TEK_DEGERLIKLI = frozenset({"K", "Na", "Cl"})  # mEq/L = mmol/L yalnız bunlarda
_UMOL_CARPAN = 88.4  # mg/dL → µmol/L (tez §3.2)


@dataclass(frozen=True)
class _LabOlcumu:
    test: str  # notta yazıldığı gibi
    kod: str  # Özarda kodu
    deger: float | None  # Özarda biriminde; None = birim çevrilemedi
    birim: str  # Özarda birimi (normalize)
    satirlar: tuple[
        Uc, ...
    ]  # geçerli referans aralıkları: cinsiyet adayı başına (alt, ust)


def _ozarda_testi(taban: KuralTabani, ad: str) -> OzardaTesti | None:
    kodlar = {t.kod: t for t in taban.ozarda.testler}
    normal = normalize_ad(ad)
    ilk = normal.split()[0] if normal else ""
    kod = _TEST_KOD.get(ilk) or next(
        (k for k in kodlar if normalize_ad(k) == normal), None
    )
    return kodlar.get(kod)


def _cevir(deger: float, birim: str | None, test: OzardaTesti) -> float | None:
    hedef = normalize_birim(test.birim).casefold()
    if birim is None or normalize_birim(birim).casefold() == hedef:
        return deger
    kaynak = normalize_birim(birim).casefold()
    if kaynak == "meq/l" and hedef == "mmol/l" and test.kod in _TEK_DEGERLIKLI:
        return deger
    if kaynak == "mg/dl" and hedef == "µmol/l".casefold() and test.kod == "CRE":
        return deger * _UMOL_CARPAN
    return None


def _satirlar(test: OzardaTesti, cinsiyet: str | None) -> tuple[Uc, ...]:
    """Yaş kırılımsız (Table 6) satırlar; yaş kırılımı (Table 5) Faz 3'te yok."""
    yassiz = [a for a in test.araliklar if a.yas is None]
    ortak = [a for a in yassiz if a.cinsiyet == "E+K"]
    kendi = [a for a in yassiz if a.cinsiyet == cinsiyet]
    secilen = kendi or ortak or ([] if cinsiyet else yassiz)
    return tuple((a.alt, a.ust) for a in secilen)


def _lab_olcumleri(taban: KuralTabani, okuma: Okuma) -> list[_LabOlcumu]:
    olcumler = []
    for s in okuma.lab:
        test = _ozarda_testi(taban, s.test)
        if test is None:
            continue
        satirlar = _satirlar(test, okuma.cinsiyet)
        if satirlar:
            olcumler.append(_LabOlcumu(
                s.test, test.kod, _cevir(s.deger, s.birim, test),
                normalize_birim(test.birim), satirlar,
            ))  # fmt: skip
    return olcumler


def lab_isaretleri(taban: KuralTabani, okuma: Okuma) -> list[LabIsareti]:
    """Özarda referans aralığı dışındaki değerler (K39).

    Cinsiyet bilinmiyorsa değer hiçbir adayın aralığında değilse işaretlenir; iki cinsiyet
    aralığı ayrıksa aradaki boşluk da işarettir (en yakın aralığa göre DUSUK/YUKSEK).
    """
    isaretler = []
    for o in _lab_olcumleri(taban, okuma):
        if o.deger is None or any(a <= o.deger <= u for a, u in o.satirlar):
            continue
        alt, ust = min(
            o.satirlar, key=lambda r: min(abs(o.deger - r[0]), abs(o.deger - r[1]))
        )
        isaretler.append(LabIsareti(
            test=o.kod, deger=o.deger, birim=o.birim,
            durum="DUSUK" if o.deger < alt else "YUKSEK", alt_sinir=alt, ust_sinir=ust,
        ))  # fmt: skip
    return isaretler


def lab_bulgulari(
    taban: KuralTabani, okuma: Okuma, cozumler: Sequence[Cozum]
) -> list[Bulgu]:
    """KÜB'de eşiği olmayan test bulgu üretmez (K39). Birimi çevrilemeyen değer, yalnız reçetedeki
    bir etkenin KÜB kuralı o testi kullanıyorsa LAB KURAL_EKSIK olur.

    Ö7/K59-7: spironolakton "K > ÜSN" yorumu fikstürdedir; bant [alt, ust) olduğundan K = ÜSN
    (oran tam 1,0) da kuralı uygular (KONTRENDIKASYON). KÜB "> 3 × ÜSN" yazan kuralda da tam
    3,0 × ÜSN uygulanır; sınır değeri yorumu kullanıcı onayına bağlıdır.
    """
    bulgular = []
    for o in _lab_olcumleri(taban, okuma):
        for c in cozumler:
            for etken in c.etkenler:
                kural = taban.kub_kurali(etken)
                bantlar = [k for k in kural.lab if k.olcu == o.kod] if kural else []
                if not bantlar:
                    continue
                if o.deger is None:
                    bulgular.append(_bulgu(
                        KontrolTuru.LAB, [etken], f"{o.test}: birim çevrilemedi",
                        "kural/ozarda.json", [Eylem.KURAL_EKSIK],
                    ))  # fmt: skip
                    continue
                # ÜSN cinsiyet adayına göre değişir; usn_kati olmayan kuralda değer olduğu gibi
                usnler = (
                    sorted({u for _, u in o.satirlar})
                    if any(b.usn_kati for b in bantlar)
                    else [1.0]
                )
                sirali, eksik = _kume(
                    bantlar, None, sorted({o.deger / u for u in usnler}), (c.doz_alt, c.doz_ust),
                    {"olcu": ["cinsiyet"], "doz": c.doz_eksik},
                )  # fmt: skip
                bulgular.append(_bulgu(
                    KontrolTuru.LAB, [etken], f"KÜB lab kuralı ({o.kod})", kural.kaynak, sirali, eksik,
                    deger=f"{o.kod} {o.deger:g} {o.birim}",
                ))  # fmt: skip
    return bulgular
