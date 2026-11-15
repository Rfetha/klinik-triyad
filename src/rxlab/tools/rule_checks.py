"""Kural motoru: KÜB bantları, lab, mükerrer, etkileşim, gebelik, alerji, EK-4/D, EK-4/E.

Her işlev bulgu listesi döner; karar vermez (K26). Eksik alan taraması `tools.sweep` ile.
Bölümler: ortak, böbrek (3.5), lab (3.5), T1 (EK-4/D), T3 (mükerrer, etkileşim, gebelik, alerji, EK-4/E).
"""

import difflib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations
from math import inf, nextafter

from rxlab.contracts.ek4e import Ek4eRow
from rxlab.contracts.enums import CheckType, FindingAction, RenalMeasure
from rxlab.contracts.kub import Band
from rxlab.contracts.ozarda import OzardaTest
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Conflict, Finding, LabFlag
from rxlab.parsers.icd import icd_kapsar
from rxlab.text import normalize_ad, normalize_birim
from rxlab.tools.identity import KimlikCozucu
from rxlab.tools.invariance import BobrekAraliklari
from rxlab.tools.lab_engine import kreatinin_mg_dl
from rxlab.tools.resolution import Cozum
from rxlab.tools.rule_base import KuralTabani
from rxlab.tools.sweep import GEBELIK_YAS_ARALIGI, YAS_UCLARI, eylem_kumesi

Uc = tuple[float, float]

# --- ortak ---------------------------------------------------------------------------


def _bulgu(kontrol, ilaclar, kural, kaynak, eylemler, eksik=(), deger=None) -> Finding:
    return Finding(
        kontrol=kontrol, ilaclar=list(ilaclar), kural=kural, kaynak=kaynak,
        eylem_kumesi=list(eylemler), eksik_alanlar=list(eksik), deger=deger,
    )  # fmt: skip


def _nokta_eylemi(
    bantlar: Sequence[Band], normal_maks: float | None, x: float, doz: float
) -> FindingAction:
    """x ölçü değerindeki eylem. Bant [alt, ust); bantların dışı UYGUN, normal_maks aşımı DOZ_SINIRI (D8, K59-10)."""
    eslesen = [
        b for b in bantlar
        if (b.alt is None or x >= b.alt) and (b.ust is None or x < b.ust)
    ]  # fmt: skip
    if not eslesen:
        asim = normal_maks is not None and doz > normal_maks
        return FindingAction.DOZ_SINIRI if asim else FindingAction.UYGUN
    # Why: örtüşen bantta en ağır eylem alınır (FindingAction sırası ağırdan hafife)
    return min(
        (
            FindingAction.UYGUN
            if b.eylem is FindingAction.DOZ_SINIRI and doz <= b.maks_mg_gun
            else b.eylem
            for b in eslesen
        ),
        key=list(FindingAction).index,
    )


def _kume(
    bantlar: Sequence[Band],
    normal_maks: float | None,
    noktalar: Sequence[float],
    doz: Uc,
    eksik_adlari: Mapping[str, Sequence[str]],
) -> tuple[list[FindingAction], list[str]]:
    """Ölçü noktaları × günlük doz uçlarının eylem kümesi (sweep.eylem_kumesi) ve eksik Okuma alanları.

    eksik_adlari: "olcu" ve "doz" eksenlerinin belirsizse hangi Okuma alanlarına karşılık geldiği.
    Doz ekseni yalnız doza duyarlı kuralda (DOZ_SINIRI bandı ya da normal_maks) taranır.
    """
    doz_duyarli = normal_maks is not None or any(
        b.eylem is FindingAction.DOZ_SINIRI for b in bantlar
    )
    dozlar = sorted(set(doz)) if doz_duyarli else [doz[0]]
    sirali, belirsiz = eylem_kumesi(
        {"olcu": list(noktalar), "doz": dozlar},
        lambda olcu, doz: _nokta_eylemi(bantlar, normal_maks, olcu, doz),
    )
    return sirali, list(dict.fromkeys(n for a in belirsiz for n in eksik_adlari[a]))


# --- böbrek (3.5) --------------------------------------------------------------------

_BOBREK_ILGILI_EKSIK = {
    RenalMeasure.GFR: ("yas", "cinsiyet", "kreatinin", "kreatinin_birim"),
    RenalMeasure.CRCL: ("yas", "cinsiyet", "kilo_kg", "kreatinin", "kreatinin_birim"),
    RenalMeasure.SCR: ("kreatinin", "kreatinin_birim"),
}


def _araliktaki_noktalar(lo: float, hi: float, bantlar: Sequence[Band]) -> set[float]:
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
) -> list[Finding]:
    """Etken başına en çok bir BOBREK bulgusu: KÜB kuralı yoksa KURAL_EKSIK (K7); kimliği çözülemeyen ilaç bulgu üretmez."""
    bulgular = []
    for c in cozumler:
        for etken in c.etkenler:
            kural = taban.kub_kurali(etken)
            if kural is None:
                bulgular.append(_bulgu(
                    CheckType.BOBREK, [etken], "KÜB kuralı yok (K7)",
                    "KÜB kural tabanı", [FindingAction.KURAL_EKSIK],
                ))  # fmt: skip
                continue
            if not kural.bantlar and kural.normal_maks_mg_gun is None:
                continue
            if kural.bantlar:
                araliklar = {
                    RenalMeasure.GFR: bobrek.egfr,
                    RenalMeasure.CRCL: bobrek.crcl,
                    RenalMeasure.SCR: (bobrek.kreatinin_mg_dl or (0.0, inf),),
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
                CheckType.BOBREK, [etken], f"KÜB böbrek kademesi ({ad})", kural.kaynak, sirali, eksik,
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


def _ozarda_testi(taban: KuralTabani, ad: str) -> OzardaTest | None:
    kodlar = {t.kod: t for t in taban.ozarda.testler}
    normal = normalize_ad(ad)
    ilk = normal.split()[0] if normal else ""
    kod = _TEST_KOD.get(ilk) or next(
        (k for k in kodlar if normalize_ad(k) == normal), None
    )
    return kodlar.get(kod)


def _cevir(deger: float, birim: str | None, test: OzardaTest) -> float | None:
    # K69: enzim aktivitesinde IU/L ≡ U/L (1 IU = 1 U = 1 µmol/dk)
    hedef = normalize_birim(test.birim).casefold().replace("iu/l", "u/l")
    if birim is None:
        # K68: birimsiz kreatinin 0,2-20 ise mg/dL (lab_engine.kreatinin_mg_dl ile aynı), dışı çevrilemez
        if test.kod == "CRE":
            mg_dl = kreatinin_mg_dl(deger, None)
            return None if mg_dl is None else mg_dl * _UMOL_CARPAN
        return deger
    kaynak = normalize_birim(birim).casefold().replace("iu/l", "u/l")
    if kaynak == hedef:
        return deger
    if kaynak == "meq/l" and hedef == "mmol/l" and test.kod in _TEK_DEGERLIKLI:
        return deger
    if kaynak == "mg/dl" and hedef == "µmol/l".casefold() and test.kod == "CRE":
        return deger * _UMOL_CARPAN
    return None


def _satirlar(test: OzardaTest, cinsiyet: str | None) -> tuple[Uc, ...]:
    """Yaş kırılımsız (Table 6) satırlar; yaş kırılımı (Table 5) Faz 3'te yok."""
    yassiz = [a for a in test.araliklar if a.yas is None]
    ortak = [a for a in yassiz if a.cinsiyet == "E+K"]
    kendi = [a for a in yassiz if a.cinsiyet == cinsiyet]
    secilen = kendi or ortak or ([] if cinsiyet else yassiz)
    return tuple((a.alt, a.ust) for a in secilen)


def _lab_olcumleri(taban: KuralTabani, okuma: Reading) -> list[_LabOlcumu]:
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


def lab_isaretleri(taban: KuralTabani, okuma: Reading) -> list[LabFlag]:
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
        isaretler.append(LabFlag(
            test=o.kod, deger=o.deger, birim=o.birim,
            durum="DUSUK" if o.deger < alt else "YUKSEK", alt_sinir=alt, ust_sinir=ust,
        ))  # fmt: skip
    return isaretler


def lab_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: Sequence[Cozum]
) -> list[Finding]:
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
                        CheckType.LAB, [etken], f"{o.test}: birim çevrilemedi",
                        "rules/ozarda.json", [FindingAction.KURAL_EKSIK],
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
                    CheckType.LAB, [etken], f"KÜB lab kuralı ({o.kod})", kural.kaynak, sirali, eksik,
                    deger=f"{o.kod} {o.deger:g} {o.birim}",
                ))  # fmt: skip
    return bulgular


# --- T1: EK-4/D (3.6) ----------------------------------------------------------------

_KAPSAR, _KAPSAMAZ = "kapsar", "kapsamaz"  # bilinmeyen tanının iki temsilcisi


_ICD_BICIMI = re.compile(r"[A-Z]\d{2}(\.\d{1,2})?")
_NOKTASIZ_ICD = re.compile(r"([A-Z]\d{2})(\d+)")


def _icd_normalize(ham: str) -> str:
    """Büyük harf; noktasız "E119" 3. karakterden sonra noktalanır (K66). Geçersizse olduğu gibi döner."""
    kod = ham.strip().upper()
    return (
        _NOKTASIZ_ICD.sub(r"\1.\2", kod, count=1)
        if _NOKTASIZ_ICD.fullmatch(kod)
        else kod
    )


def _tani_adaylari(taban: KuralTabani, okuma: Reading) -> dict[str, list[str]]:
    """Tanı başına aday ICD kodları.

    ICD yazılıysa yalnız ICD esas alınır (K65); biçimi geçersiz kod eşlenemeyen tanıdır (sınırda
    büyük harfe çevrilir, noktasız "E119" K66 ile E11.9 okunur). ICD yoksa serbest metin K28 ile:
    EK-4/D adıyla tam eşleşme (aynı adlı bütün kodlar) ya da yakın ad; eşleşmezse bilinmeyen tanı.
    """
    if okuma.tani_icd10:
        return {
            f"icd_{i}": [kod] if _ICD_BICIMI.fullmatch(kod := _icd_normalize(ham)) else [_KAPSAR, _KAPSAMAZ]
            for i, ham in enumerate(okuma.tani_icd10)
        }  # fmt: skip
    ad_kod: dict[str, list[str]] = {}
    for s in taban.ek4d.satirlar:
        if s.icd:
            ad_kod.setdefault(normalize_ad(s.ad), []).append(s.icd)
    adaylar = {}
    for i, metin in enumerate(okuma.tani):
        n = normalize_ad(metin)
        if n in ad_kod:
            adaylar[f"tani_{i}"] = ad_kod[n]
        else:
            # cutoff=0.8, n=5: tezde belirtilmemiş (K28 yalnız difflib der); değeri değiştirme
            yakin = difflib.get_close_matches(n, ad_kod, n=5, cutoff=0.8)
            adaylar[f"tani_{i}"] = [k for y in yakin for k in ad_kod[y]] or [
                _KAPSAR,
                _KAPSAMAZ,
            ]
    return adaylar or {"tani_yok": [_KAPSAR, _KAPSAMAZ]}


def _birlestir(durumlar: Sequence[FindingAction]) -> FindingAction:
    """Alternatif yapraklar/satırlar: biri UYGUN ise UYGUN; değilse biri KURAL_EKSIK ise o; değilse MEVZUAT_UYUMSUZ."""
    for e in (FindingAction.UYGUN, FindingAction.KURAL_EKSIK):
        if e in durumlar:
            return e
    return FindingAction.MEVZUAT_UYUMSUZ


_BIRLESIM_DUGUMU_AD = "yalnizca bu hastaliklarin"


def ek4d_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: Sequence[Cozum]
) -> list[Finding]:
    """İlaç başına en çok bir EK-4/D bulgusu (mevzuat, K23). EK-4/D'de bağı olmayan ilaç bulgu üretmez.

    Yaprak ATC bağı: ilacın ATC'si bağın ATC önekiyle başlar. Hastalık düğümünün ICD'si yoksa,
    ya da (*) yaprakta KÜB endikasyonu yoksa (K48) yaprak KURAL_EKSIK'tir.
    """
    dugumler = {d.no: d for d in taban.ek4d.dugumler}
    adaylar = _tani_adaylari(taban, okuma)
    bulgular = []
    for c in cozumler:
        if c.atc is None:
            continue
        yapraklar = {
            b.no: dugumler[b.no] for b in taban.ek4d_atc.baglar
            if b.no in dugumler and any(c.atc.startswith(o) for o in b.atc)
        }  # fmt: skip
        if not yapraklar:
            continue
        endikasyonlar = [
            k.endikasyon for e in c.etkenler if (k := taban.kub_kurali(e)) and k.endikasyon
        ]  # fmt: skip

        def yaprak_durumu(y, kodlar, endikasyonlar=endikasyonlar) -> FindingAction:
            hastalik = dugumler.get(y.hastalik) if y.hastalik else None
            # K66: yaprağın kendi ICD'si (ör. 4.3.3 AF: I48, I49.5) hastalık düğümününkinden önce gelir
            icd = y.icd or (hastalik.icd if hastalik else [])
            if hastalik is None or not icd or (y.yildiz and not endikasyonlar):
                return FindingAction.KURAL_EKSIK
            # K67: birleşim düğümü ("Yalnızca bu hastalıkların...") hastalık adı değildir; endikasyon eşleşmesi denenmez
            if y.yildiz and normalize_ad(hastalik.ad).startswith(_BIRLESIM_DUGUMU_AD):
                return FindingAction.KURAL_EKSIK
            uyumlu = not y.yildiz or any(
                set(normalize_ad(hastalik.ad).split()) == set(normalize_ad(e).split())
                for liste in endikasyonlar for e in liste
            )  # fmt: skip
            kapsar = uyumlu and any(
                k == _KAPSAR or (k != _KAPSAMAZ and any(icd_kapsar(i, k) for i in icd))
                for k in kodlar
            )  # fmt: skip
            return FindingAction.UYGUN if kapsar else FindingAction.MEVZUAT_UYUMSUZ

        sirali, belirsiz = eylem_kumesi(
            adaylar,
            lambda yapraklar=yapraklar, **secim: _birlestir(
                [yaprak_durumu(y, list(secim.values())) for y in yapraklar.values()]
            ),
        )
        bulgular.append(_bulgu(
            CheckType.EK4D, [c.ad], "EK-4/D yaprak " + ", ".join(yapraklar),
            taban.ek4d.ust.kaynak, sirali, ["tani_icd10"] if belirsiz else [],
        ))  # fmt: skip
    return bulgular


# --- T3: mükerrer, etkileşim, gebelik, alerji, EK-4/E (3.6) --------------------------


def mukerrer_bulgulari(cozumler: Sequence[Cozum]) -> list[Finding]:
    """ATC 3. düzey (ilk 4 karakter) aynı olan her çift UYAR (K50)."""
    return [
        _bulgu(CheckType.MUKERRER, [a.ad, b.ad], f"ATC {a.atc[:4]} tekrarı",
               "ATC 3. düzey (K50)", [FindingAction.UYAR])
        for a, b in combinations(cozumler, 2)
        if a.atc is not None and b.atc is not None and a.atc[:4] == b.atc[:4]
    ]  # fmt: skip


def _hedefe_uyar(taban: KuralTabani, ile: str, hedef: Cozum) -> bool:
    """KÜB etkileşim `ile` öğesi hedef ilacın etkeni ya da sınıfı mı (sınıf anahtarı normalize_ad, K35)."""
    n = normalize_ad(ile)
    if n in hedef.etkenler:
        return True
    sinif = taban.sinif_etken.siniflar.get(n)
    return sinif is not None and (
        any(normalize_ad(e) in hedef.etkenler for e in sinif.etkenler)
        or (hedef.atc is not None and any(hedef.atc.startswith(o) for o in sinif.atc_onekleri))
    )  # fmt: skip


def _etkilesimler(
    taban: KuralTabani, cozumler: Sequence[Cozum]
) -> list[tuple[Finding, Conflict | None]]:
    sonuc = []
    for a, b in combinations(cozumler, 2):
        verenler = []  # (eylem, kaynak, KÜB etkeni): her iki ilacın KÜB'ünden gelen eşleşmeler
        for kaynak_ilac, hedef in ((a, b), (b, a)):
            for etken in kaynak_ilac.etkenler:
                kural = taban.kub_kurali(etken)
                for e in kural.etkilesim if kural else []:
                    if _hedefe_uyar(taban, e.ile, hedef):
                        verenler.append((e.eylem, e.kaynak, etken))
        if not verenler:
            continue
        siddetler = sorted({e for e, _, _ in verenler}, key=list(FindingAction).index)
        # Why: çelişki iki KÜB'ün ayrışmasıdır; aynı KÜB'ün doğrudan etken ve sınıf satırları ayrışırsa
        # o KÜB'ün ağır şiddeti sayılır, çelişki üretilmez
        kub_siddeti: dict[str, FindingAction] = {}
        for e, _, kub in verenler:
            kub_siddeti[kub] = min(e, kub_siddeti.get(kub, e), key=list(FindingAction).index)
        kub_farki = sorted(set(kub_siddeti.values()), key=list(FindingAction).index)
        bulgu = _bulgu(
            CheckType.ETKILESIM, [a.ad, b.ad], "KÜB etkileşim", "; ".join(dict.fromkeys(k for _, k, _ in verenler)),
            [siddetler[0]], deger=f"{a.ad} + {b.ad}",
        )  # fmt: skip
        celiski = (
            Conflict(ilaclar=[a.ad, b.ad], siddetler=kub_farki,
                    kaynaklar=list(dict.fromkeys(k for _, k, _ in verenler)))
            if len(kub_farki) > 1 else None
        )  # fmt: skip
        sonuc.append((bulgu, celiski))
    return sonuc


def etkilesim_bulgulari(taban: KuralTabani, cozumler: Sequence[Cozum]) -> list[Finding]:
    """Çift başına tek bulgu; iki KÜB farklı şiddet verirse ağır olan (KONTRENDIKASYON > DOZ_SINIRI > UYAR)."""
    return [b for b, _ in _etkilesimler(taban, cozumler)]


def etkilesim_celiskileri(
    taban: KuralTabani, cozumler: Sequence[Cozum]
) -> list[Conflict]:
    """İki KÜB'ün aynı çifte farklı şiddet verdiği çiftler; ToolOutput.celiskiler'e konur (§3.2)."""
    return [c for _, c in _etkilesimler(taban, cozumler) if c is not None]


def gebelik_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: Sequence[Cozum]
) -> list[Finding]:
    """K43: yalnız K cinsiyet ve yaş adaylarından biri 15-49 ise; gebelik bilinmiyorsa {True, False} denenir."""
    if okuma.cinsiyet != "K":
        return []
    yaslar = [okuma.yas] if okuma.yas is not None else list(YAS_UCLARI)
    if not any(GEBELIK_YAS_ARALIGI[0] <= y <= GEBELIK_YAS_ARALIGI[1] for y in yaslar):
        return []
    bulgular = []
    for c in cozumler:
        for etken in c.etkenler:
            kural = taban.kub_kurali(etken)
            if kural is None or kural.gebelik is None:
                continue
            sirali, belirsiz = eylem_kumesi(
                {
                    "yas": yaslar,
                    "gebelik": [okuma.gebelik] if okuma.gebelik is not None else [True, False],
                },
                lambda yas, gebelik, kural=kural: (
                    kural.gebelik
                    if gebelik and GEBELIK_YAS_ARALIGI[0] <= yas <= GEBELIK_YAS_ARALIGI[1]
                    else FindingAction.UYGUN
                ),
            )  # fmt: skip
            bulgular.append(_bulgu(
                CheckType.GEBELIK, [c.ad], "KÜB gebelik (K43)", kural.kaynak, sirali, belirsiz,
            ))  # fmt: skip
    return bulgular


# Alerji sınıf adı → ATC önekleri. Kaynak: WHO ATC/DDD Index (sources/who_atc/J01*.html):
# J01C "Beta-lactam antibacterials, penicillins"; J01D "Other beta-lactam antibacterials" (J01DB-DE
# 1.-4. kuşak sefalosporinler, J01DH karbapenemler, J01DI "Other cephalosporins and penems").
# Sefalosporin (K66) = J01DB-DE + J01DI'daki sefalosporinler; J01DI'daki penem faropenem (J01DI03)
# dışarıda. Yerel WHO html'i yalnız J01DI54'ü taşır ("ceftolozane ... Refers to ceftolozane");
# J01DI01 ceftobiprole, 02 ceftaroline, 04 cefiderocol rules/eucast_name_mapping.json'dan (K62, WHO
# ile doğrulanmış). Yeni J01DI kodu çıkarsa listeye elle eklenir.
# "Beta-laktam" WHO adlarına göre J01C + J01D'dir. Sınıflar arası çapraz reaksiyon (penisilin →
# sefalosporin) kaynaksız klinik karar olduğundan EKLENMEDİ.
_ALERJI_SINIF_ATC = {
    "penisilin": ("J01C",),
    "sefalosporin": ("J01DB", "J01DC", "J01DD", "J01DE")
    + ("J01DI01", "J01DI02", "J01DI04", "J01DI54"),
    "karbapenem": ("J01DH",),  # K72, Khan 2022; aztreonam (J01DF) sınıfsız
    "beta laktam": ("J01C", "J01D"),
    "betalaktam": ("J01C", "J01D"),
}
# Üyelik hedefi: penisilin, sefalosporin, karbapenem. "beta laktam" üyelik sınıfı değildir, ampisilin
# alerjisi sefalosporine sıçrardı (K66: sınıflar arası geçiş yok).
_ALERJI_UYELIK_SINIFLARI = ("penisilin", "sefalosporin", "karbapenem")
# K73: çapraz sınıfı tanımlı aile → (sistemik önekler, topikal önekler). Tanınan alerjenin ATC'si aileye
# yalnız topikal ya da kombinasyon koduyla bağlanıyorsa sınıf üyeliği belirlenemez (KURAL_EKSIK).
# WHO ATC/DDD Index (sources/who_atc): M01A "Antiinflammatory and antirheumatic products, non-steroids";
# M02AA "Antiinflammatory preparations, non-steroids for topical use"; S01BC "Antiinflammatory agents,
# non-steroids" (göz; S01BC11 bromfenak); A01AD "Other agents for local oral treatment" (flurbiprofen
# ağız spreyi/pastili). Beta-laktam ailelerinde yerel WHO kopyasında topikal kod yok: yalnız kombinasyon kuralı.
_ALERJI_AILELERI = (
    (("M01A",), ("M02AA", "S01BC", "A01AD")),
    (_ALERJI_SINIF_ATC["penisilin"], ()),
    (_ALERJI_SINIF_ATC["sefalosporin"], ()),
    (_ALERJI_SINIF_ATC["karbapenem"], ()),
)
_AILE_ONEKLERI = tuple(o for sist, top in _ALERJI_AILELERI for o in sist + top)
_AILE_SISTEMIK_ONEKLERI = tuple(o for sist, _ in _ALERJI_AILELERI for o in sist)


def _kombinasyon_kodu_mu(atc: str) -> bool:
    """WHO ATC 50-serisi: 5. düzeyde 50 ve üstü kombinasyon ürünü (N02BA01 notu "50-series"; N02AJ de kombinasyon grubudur)."""
    return atc.startswith("N02AJ") or (
        len(atc) == 7 and atc[5:].isdigit() and int(atc[5:]) >= 50
    )


def _aileye_baglanamiyor(alerjen_atc: set[str]) -> bool:
    """ATC kümesi boş ya da aileye bağlı ama hiçbir kod sistemik ve kombinasyon dışı değil (K72, K73)."""
    if not alerjen_atc:
        return True
    return any(a.startswith(_AILE_ONEKLERI) for a in alerjen_atc) and not any(
        a.startswith(_AILE_SISTEMIK_ONEKLERI) and not _kombinasyon_kodu_mu(a)
        for a in alerjen_atc
    )


def _aspirin_mi(ad: str) -> bool:
    """Yazım farkı (boşluk, tire, büyük/küçük harf) fark etmez; tek dizgi kombinasyon etkeni de aspirin içerir."""
    return "asetilsalisilikasit" in normalize_ad(ad).replace(" ", "")


# K71/K74: WHO ATC M01A "Antiinflammatory and antirheumatic products, non-steroids"; M02AA topikal NSAİİ;
# N02BA salisilatlar (diflunisal N02BA11).
_NSAII_ATC = ("M01A", "M02AA", "N02BA")
# Alerjen tarafı sistemik kodlarla sınırlı: yalnız topikal kodlu alerjen sınıf belirlenemez (K73, DEVRET).
_NSAII_ALERJEN_ATC = ("M01A", "N02BA")

# İlaç dışı alerjen (K71, K72 onaylı): normalize_ad edilmiş tam eşleşme; bulgu üretmez.
# iyot (kontrast, povidon iyot), sülfa (sülfonamid ilaç sınıfı), "gıda", "ilaç", yumurta (propofol),
# fıstık (yer fıstığı yağı yardımcı madde) ve deniz ürünleri BİLEREK yok (K67/K72: DEVRET).
_ILAC_DISI_ALERJENLER = frozenset({
    "lateks",  # doğal kauçuk lateksi: ilaç etkeni değil, ATC yok
    "polen",  # çevresel solunum alerjeni
    "ev tozu",  # çevresel solunum alerjeni
})  # fmt: skip
# Resmî ad çifti: WHO ATC N02BA01 adı "acetylsalicylic acid"; "aspirin" K71'in onayladığı yaygın ad.
_ALERJI_ESANLAM = {"aspirin": "asetilsalisilik asit"}
_ALERJI_EK_ONEKLERI = (
    "alerji", "allerji", "alerjik", "antibiyotik", "grup", "grub", "duyarlilik", "hassasiyet", "bilinen",
)  # fmt: skip
_ALERJI_HAL_EKLERI = (
    "lerden",
    "lardan",
    "lere",
    "lara",
    "ler",
    "lar",
    "den",
    "dan",
    "ye",
    "ya",
    "e",
    "a",
)
# K75: etken kısım metalin kendisi olduğundan alerjen tarafında tuz eki atılmaz. Liste: _EK4E_TUZ'daki metal adları
# (sodyum, potasyum, kalsiyum, magnezyum) ve K75'in andığı demir, çinko.
_ALERJI_METAL_KOKLERI = frozenset({"demir", "cinko", "kalsiyum", "magnezyum", "sodyum", "potasyum"})
_ALERJI_OGE_AYIRAC = re.compile(r";")
_ALERJI_VE = re.compile(r"\s+ve\s+", re.IGNORECASE)
_ALERJI_PARCA_AYIRAC = re.compile(r",|\s+ve\s+", re.IGNORECASE)


def _alerji_bicimleri(sozcuk: str) -> list[str]:
    """Hal/çoğul ekleri soyulmuş bicimler: "penisilinlere" → "penisilinlere", "penisilinler", "penisilin"."""
    bicimler = [sozcuk]
    for f in bicimler:
        bicimler += [
            k for ek in _ALERJI_HAL_EKLERI
            if f.endswith(ek) and len(k := f[: -len(ek)]) > 3 and k not in bicimler
        ]  # fmt: skip
    return bicimler


_ALERJI_POZITIF = frozenset({"var", "mevcut", "pozitif", "olan", "hasta"})
_ALERJI_OLUMSUZ_ONEKLERI = (
    "yok",
    "degil",
    "hayir",
    "olmad",
    "olmay",
    "bulunmam",
    "nkda",
)


def _alerji_adaylari(taban: KuralTabani, metin: str) -> list[tuple[str, list[str]]]:
    """Alerji öğesi → (parça, aday alerjen adları) listesi (K67, K74).

    Araç olumsuzluk aramaz: olumsuz ifade taşıyan ("yok", "değil", "hayır", "(-)" vb.) ya da ad
    çıkarılamayan parçanın aday listesi boştur (tanınmayan, KURAL_EKSIK); sessizce atlanan parça yok.
    ';' öğeyi böler; "X ve Y" ve "X, Y" yalnız bütün parçalar tanınırsa bölünür, yoksa öğenin tamamı tanınmaz.
    """
    sonuc = []
    for oge in _ALERJI_OGE_AYIRAC.split(metin):
        parcalar = [_alerji_parcasi(p) for p in _ALERJI_PARCA_AYIRAC.split(oge)]
        if len(parcalar) > 1 and not all(
            _alerji_parcasi_taninir(taban, a) for _, a in parcalar
        ):
            parcalar = [(oge.strip(), [])]
        sonuc += parcalar
    return sonuc


def _alerji_parcasi(parca: str) -> tuple[str, list[str]]:
    sozcukler = normalize_ad(parca).split()
    adlar = [
        w for w in sozcukler
        if w not in _ALERJI_POZITIF and not w.startswith(_ALERJI_EK_ONEKLERI)
    ]  # fmt: skip
    olumsuz = re.search(r"\(\s*-\s*\)", parca) or any(
        w.startswith(_ALERJI_OLUMSUZ_ONEKLERI) for w in sozcukler
    )
    if olumsuz or not adlar:
        return parca.strip(), []
    # normalize_ad "beta-laktam" yazımını "beta laktam" yapar; "betalaktam" ayrı anahtardır (_ALERJI_SINIF_ATC)
    bas, son = " ".join(adlar[:-1]), adlar[-1]
    bicimler = [f"{bas} {b}".strip() for b in _alerji_bicimleri(son)]
    # K74: alerjen tuz/ester eki ("diklofenak sodyum") atılmış biçim de aday; ürün tarafıyla aynı _EK4E_TUZ
    tuzsuz = [
        " ".join(w for w in b.split() if w not in _EK4E_TUZ)
        for b in bicimler
        if b.split()[0] not in _ALERJI_METAL_KOKLERI
    ]
    return parca.strip(), bicimler + [t for t in tuzsuz if t and t not in bicimler]


def _alerji_parcasi_taninir(taban: KuralTabani, adaylar: list[str]) -> bool:
    return any(
        x in _ILAC_DISI_ALERJENLER or _alerji_taninir(taban, _ALERJI_ESANLAM.get(x, x))
        for x in adaylar
    )


def _alerji_taninir(taban: KuralTabani, x: str) -> bool:
    """x bir etken, sınıf ya da KÜB aşırı duyarlılık adı mı (bilinen alerjen; bu ilaçla ilgisi sorulmaz)."""
    return (
        x in taban.kub_etkenleri()
        or x in taban.sinif_etken.siniflar
        or x in _ALERJI_SINIF_ATC
        or any(x == normalize_ad(d) for k in taban.kub.kurallar for d in k.asiri_duyarlilik)
        or any(
            n == x or n.startswith(x + " ")
            for u in taban.ilac_kimlik.urunler for e in u.etkenler
            if (n := normalize_ad(e))
        )
    )  # fmt: skip


def _nsaii_ilac_mi(cozucu: KimlikCozucu, c: Cozum) -> bool:
    """Ürün kodu ya da bileşen etkenlerden biri NSAİİ ATC'sinde mi (K74): kombinasyon (N02AJ09) bileşenden yakalanır."""
    return (c.atc is not None and c.atc.startswith(_NSAII_ATC)) or any(
        atc.startswith(_NSAII_ATC)
        for etken in c.etkenler
        for bilesen in _ALERJI_VE.split(etken)
        for atc in cozucu.atc_kumesi(bilesen)
    )


def alerji_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: Sequence[Cozum]
) -> list[Finding]:
    """Alerji eşleşmesi KONTRENDIKASYON (K43): etken, sınıf (tablo ya da WHO ATC öneki) ya da KÜB aşırı duyarlılık.

    Tanınmayan alerjen (etken/sınıf/aşırı duyarlılık değil) sessiz geçilmez: her ilaç için KURAL_EKSIK.
    """
    bulgular = []
    cozucu = KimlikCozucu(taban)
    for parca, adaylar in (
        p for a in okuma.alerjiler for p in _alerji_adaylari(taban, a)
    ):
        adaylar = [_ALERJI_ESANLAM.get(x, x) for x in adaylar]
        ilac_disi = any(x in _ILAC_DISI_ALERJENLER for x in adaylar)
        taninir = any(_alerji_taninir(taban, x) for x in adaylar)
        alerjen_atc = {
            atc
            for x in adaylar
            if x not in _ALERJI_SINIF_ATC
            for atc in cozucu.atc_kumesi(x)
        }
        uyelik = [
            sinif for sinif in _ALERJI_UYELIK_SINIFLARI
            if any(atc.startswith(o) for atc in alerjen_atc for o in _ALERJI_SINIF_ATC[sinif])
        ]  # fmt: skip
        nsaii = any(atc.startswith(_NSAII_ALERJEN_ATC) for atc in alerjen_atc)
        aspirin = any(
            _aspirin_mi(x) for x in adaylar
        )  # K72: aspirin ↔ M01A iki yönlü UYAR (Khan 2022)
        # K72: tanınan etken ama sınıf üyeliği belirlenemiyor (ATC kümesi boş: yalnız kombinasyonda geçer;
        # ya da yalnız topikal kodlu): ilaç başına KURAL_EKSIK. Sınıf adı ve aspirin (ATC bilinir) hariç.
        atc_belirsiz = (
            taninir and not aspirin and _aileye_baglanamiyor(alerjen_atc)
            and not any(x in _ALERJI_SINIF_ATC or x in taban.sinif_etken.siniflar for x in adaylar)
        )  # fmt: skip
        for c in cozumler:
            kurallar = [k for e in c.etkenler if (k := taban.kub_kurali(e))]
            if any(
                any(e == x or e.startswith(x + " ") for e in c.etkenler)  # K72: tuz/ester ekli etken
                or (aspirin and any(_aspirin_mi(e) for e in c.etkenler))
                or _hedefe_uyar(taban, x, c)
                or any(
                    x == normalize_ad(d) for k in kurallar for d in k.asiri_duyarlilik
                )
                or (
                    c.atc is not None
                    and any(c.atc.startswith(o) for o in _ALERJI_SINIF_ATC.get(x, ()))
                )
                for x in adaylar
            ):
                bulgular.append(_bulgu(
                    CheckType.ALERJI, [c.ad], f"alerji: {parca}", "okuma.alerjiler ve KÜB (K43)",
                    [FindingAction.KONTRENDIKASYON],
                ))  # fmt: skip
            elif ilac_disi:
                continue
            elif c.atc is not None and any(
                c.atc.startswith(o)
                for sinif in uyelik
                for o in _ALERJI_SINIF_ATC[sinif]
            ):
                bulgular.append(_bulgu(
                    CheckType.ALERJI, [c.ad], f"alerji: {parca} (aynı sınıf)",
                    "okuma.alerjiler, WHO ATC sınıf üyeliği (K71)", [FindingAction.KONTRENDIKASYON],
                ))  # fmt: skip
            elif (
                ((nsaii or aspirin) and _nsaii_ilac_mi(cozucu, c))
                or (nsaii and any(_aspirin_mi(e) for e in c.etkenler))
            ):
                bulgular.append(_bulgu(
                    CheckType.ALERJI, [c.ad], f"alerji: {parca} (NSAİİ/aspirin, farklı etken)",
                    "okuma.alerjiler, ATC M01A/M02AA/N02BA, Khan 2022 (K71, K74)", [FindingAction.UYAR],
                ))  # fmt: skip
            elif not taninir or atc_belirsiz:
                bulgular.append(_bulgu(
                    CheckType.ALERJI, [c.ad], f"alerji metni tanınmadı: {parca}",
                    "okuma.alerjiler: etken, sınıf (ATC) ya da KÜB aşırı duyarlılıkla eşlenemedi (K67, K72)",
                    [FindingAction.KURAL_EKSIK],
                ))  # fmt: skip
    return bulgular


_EK4E_YOLLAR = frozenset({"oral", "parenteral", "topikal", "topik"})
_EK4E_GURULTU = _EK4E_YOLLAR | {"ve", "diger", "formlari", "tuzlari", "kombinasyonlari"}
# Why: kaynak WHO INN "Names for radicals, groups & others" (WHO/EMP/RHT/TSN/2015.1, sources/who_inn/, K67).
# Kitapta KARŞILIĞI VAR (sözcük başlığı): sodyum, potasyum, sulfat, asetat, asetonit (acetonide), tartarat,
# bromur, besilat, mesilat, valerat, aksetil (axetil). nitrat ve fosfat yalnız bileşik radikal adlarında geçer.
# Kitapta YOK: kalsiyum, magnezyum, hidroklorur, hcl, hidrobromur, maleat, fumarat, suksinat, sitrat,
# propiyonat, dipropiyonat ve hidrat sözcükleri. Kitap (s.3) "tuz ve ester adları kullanıcıya bırakılır,
# normal kimya uygulamasıyla türetilir" der; sözcükler tutuldu, çıkarma kararı kullanıcıda (K67 raporu).
# Tek dizgideki kombinasyonu bölerken atılan tuz sözcükleri ("Piperasilin sodyum Tazobaktam sodyum")
_EK4E_TUZ = frozenset({
    "sodyum", "potasyum", "kalsiyum", "magnezyum", "hidroklorur", "hcl", "sulfat", "nitrat", "asetat",
    "asetonit", "fosfat", "maleat", "tartarat", "bromur", "hidrobromur", "besilat", "mesilat",
    "fumarat", "suksinat", "sitrat", "valerat", "propiyonat", "dipropiyonat", "propionat", "dipropionat", "monohidrat",
    "dihidrat", "trihidrat", "pentahidrat", "aksetil",
})  # fmt: skip
_EK4E_BAGLAC = frozenset({"ve"})
# Aynı madde, tuz adı: EK-4/E "Klavulanat", ilaclardb/KÜB "klavulanik asit"
_EK4E_ESANLAMLI = {"klavulanat": "klavulanik asit"}


def _ek4e_satir_ayristir(ilac: str) -> tuple[list[frozenset[str]], str | None]:
    """Satır ilaç adı → (alternatifler, uygulama yolu). ',' ve '/' alternatif, '+' ve '-' bileşim ayırır.

    Parantez içi (koşul, "formları") bileşen sayılmaz; yol parantez dahil adın her yerinden okunur.
    """
    yol = next((y for y in normalize_ad(ilac).split() if y in _EK4E_YOLLAR), None)
    sade = re.sub(r"\([^)]*\)", " ", ilac)
    alternatifler = []
    for alt in re.split(r"[,/]", sade):
        parcalar = {
            _EK4E_ESANLAMLI.get(ad, ad)
            for p in re.split(r"\+|(?<!\d)\s*-\s*", alt)
            if (ad := " ".join(w for w in normalize_ad(p).split() if w not in _EK4E_GURULTU))
        }  # fmt: skip
        if parcalar:
            alternatifler.append(frozenset(parcalar))
    return alternatifler, yol


def _onek_artigi(a: str, b: str) -> list[str] | None:
    """Biri ötekinin sözcük öneki ise uzun olanın artık sözcükleri ([] = eşit); önek değilse None."""
    if a == b:
        return []
    uzun, kisa = (a, b) if len(a) > len(b) else (b, a)
    return uzun[len(kisa) + 1 :].split() if uzun.startswith(kisa + " ") else None


def _ek4e_formlar(ilac: str) -> frozenset[str]:
    """Satır adının bütün sözcükleri (parantez içi dahil): K70 form sözcüğü yalnız satır sayıyorsa eşlenir."""
    return frozenset(normalize_ad(ilac).split())


def _bilesen_eslesir(a: str, b: str, formlar: frozenset[str] = frozenset()) -> bool:
    """a ürün etkeni, b satır bileşeni. Tam eşitlik ya da yalnız tuz/bağlaç sözcüğü artığı
    ("sefuroksim" ↔ "sefuroksim aksetil").

    K67: etken sözcüğü artığı ("imipenem monohidrat silastatin sodyum" ↔ "imipenem") eşleşme sayılmaz.
    K70: artık sözcük satırın `formlar` kümesindeyse eşleşir ("penisilin prokain", "fenoksimetilpenisilin"
    ↔ "penisilin"; "amfoterisin b lipozomal" ↔ "lipozomal ... amfoterisin b"); satır o formu saymıyorsa eşleşmez.
    """
    artik = _onek_artigi(a, b)
    if artik is not None:
        return (
            not set(artik)
            - _EK4E_TUZ
            - _EK4E_BAGLAC
            - (formlar if len(a) > len(b) else frozenset())
        )
    govde = [w for w in a.split() if w not in _EK4E_TUZ and w not in _EK4E_BAGLAC]
    bw = b.split()
    # kaynaşık form ("fenoksimetilpenisilin" = fenoksimetil + penisilin) ayrılır
    govde = [x for w in govde for x in next(
        ((w[: -len(k)], k) for k in bw if w.endswith(k) and w[: -len(k)] in formlar), (w,)
    )]  # fmt: skip
    if "veya" in bw:
        # shortcut: "A veya B C kök" satırında yalnız A (veya'dan önceki sözcükler) form sayılır, B C değil
        return set(govde) <= set(bw) and bool(set(govde) & set(bw[: bw.index("veya")]))
    ekstra = [w for w in govde if w in formlar and w not in bw]
    return (
        bool(ekstra)
        and all(w in bw or w in ekstra for w in govde)
        and any(w in bw for w in govde)
    )


def _alternatif_kapsar(
    alt: frozenset[str], etkenler: Sequence[str], formlar: frozenset[str] = frozenset()
) -> bool:
    """Ürünün bütün etkenleri satır bileşeni, satırın bütün bileşenleri ürün etkeni (çift yönlü)."""
    return all(
        any(_bilesen_eslesir(e, c, formlar) for c in alt) for e in etkenler
    ) and all(any(_bilesen_eslesir(e, c, formlar) for e in etkenler) for c in alt)


def _kombinasyon_sozcukleri(
    etken: str,
    satirlar_ayri: Sequence[tuple[Ek4eRow, list[frozenset[str]], str | None]],
) -> frozenset[str] | None:
    """Tek etken dizgisi (ilaclardb bazen kombinasyonu tek dizgi tutar) en az iki ayrı tek sözcüklü
    EK-4/E bileşen adı ("piperasilin", "tazobaktam") taşıyorsa tuz sözcükleri atılmış sözcük kümesi, değilse None (K66)."""
    sozcukler = frozenset(etken.split()) - _EK4E_TUZ - _EK4E_BAGLAC
    tek_sozcukler = {
        c for _, alts, _ in satirlar_ayri for a in alts for c in a if " " not in c
    }
    return sozcukler if len(sozcukler & tek_sozcukler) >= 2 else None


def ek4e_bulgulari(
    taban: KuralTabani, okuma: Reading, cozumler: Sequence[Cozum]
) -> list[Finding]:
    """EK-4/E reçete yetkisi (mevzuat, K23). Faz 3 yalnız KY (UYGUN) ve saf branş koşulunu hükme bağlar (Ö5);
    rapor, ek koşul, devret ve diğer kodlar KURAL_EKSIK. Satırı olmayan etken bulgu üretmez."""
    bulgular = []
    brans_adaylari = (
        [normalize_ad(okuma.hekim_brans)] if okuma.hekim_brans else [_KAPSAR, _KAPSAMAZ]
    )  # branş yoksa iki temsilci: satırın branşı / başka branş

    def satir_durumu(s: Ek4eRow, brans: str) -> FindingAction:
        if s.devret or s.rapor_gerekli is not None or s.ek_kosul is not None:
            return FindingAction.KURAL_EKSIK
        if s.kodlar == ["KY"]:
            return FindingAction.UYGUN
        if s.branslar and not s.kodlar:
            izinli = {normalize_ad(b) for b in s.branslar}
            return (
                FindingAction.UYGUN
                if brans == _KAPSAR or brans in izinli
                else FindingAction.MEVZUAT_UYUMSUZ
            )
        return FindingAction.KURAL_EKSIK

    satirlar_ayri = [
        (s, *_ek4e_satir_ayristir(s.ilac)) for s in taban.ek4e.satirlar if s.gecerli
    ]
    for c in cozumler:
        if not c.etkenler:
            continue
        kombinasyon = (
            _kombinasyon_sozcukleri(c.etkenler[0], satirlar_ayri)
            if len(c.etkenler) == 1
            else None
        )
        if kombinasyon is not None:
            # Why: bileşenlerin sözcükleri ürünün sözcüklerini tam örtmeli ("ampisilin sulbaktam" tek bileşen de olabilir)
            tam = [
                (s, yol) for s, alts, yol in satirlar_ayri
                if any(frozenset(w for b in alt for w in b.split()) == kombinasyon for alt in alts)
            ]  # fmt: skip
        else:
            tam = [
                (s, yol) for s, alts, yol in satirlar_ayri
                if any(_alternatif_kapsar(alt, c.etkenler, _ek4e_formlar(s.ilac)) for alt in alts)
            ]  # fmt: skip
        if not tam:
            # K59-5, K66: kombinasyon ürününün yalnız bir bileşeni satırlıysa bu sessiz geçilmez
            bilesenler = [
                comp for _, alts, _ in satirlar_ayri for alt in alts for comp in alt
            ]
            kismi = (
                kombinasyon is not None
                or (len(c.etkenler) > 1 and any(_bilesen_eslesir(e, k) for k in bilesenler for e in c.etkenler))
                # K67: artık etken sözcüğü; yalnız tuz/bağlaç artığı (heparin sodyum ↔ heparin) kısmi sayılmaz
                or any(
                    set(artik) - _EK4E_TUZ - _EK4E_BAGLAC
                    for k in bilesenler for e in c.etkenler if (artik := _onek_artigi(e, k))
                )
            )  # fmt: skip
            if kismi:
                bulgular.append(_bulgu(
                    CheckType.EK4E, [c.ad],
                    "EK-4/E: kombinasyonun tüm bileşenlerini kapsayan satır yok",
                    taban.ek4e.ust.kaynak, [FindingAction.KURAL_EKSIK],
                ))  # fmt: skip
            continue

        def ilac_durumu(hekim_brans, tam=tam) -> FindingAction:
            yollar = {}
            for s, yol in tam:
                yollar.setdefault(yol, []).append(satir_durumu(s, hekim_brans))
            durumlar = {_birlestir(d) for d in yollar.values()}
            # Why: satırlar yola göre ayrılıyor ve ilacın yolu bilinmiyor; sonuç yola bağlıysa kural eksik
            return durumlar.pop() if len(durumlar) == 1 else FindingAction.KURAL_EKSIK

        sirali, belirsiz = eylem_kumesi({"hekim_brans": brans_adaylari}, ilac_durumu)
        bulgular.append(_bulgu(
            CheckType.EK4E, [c.ad], "EK-4/E satır " + ", ".join(s.no for s, _ in tam),
            taban.ek4e.ust.kaynak, sirali, belirsiz,
        ))  # fmt: skip
    return bulgular
