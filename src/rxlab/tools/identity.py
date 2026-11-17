"""Kimlik çözümü: okunan ilaç adı → etken(ler) + ATC + günlük doz aralığı (SOZLUK: kimlik çözümü, D5, K60)."""

import re
from math import inf

from rxlab.contracts.drug_identity_raw import Product
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import DrugReading
from rxlab.contracts.tool_output import Finding
from rxlab.text import normalize_name
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase

# K165: "ve", "+", "/", bir yanı boşluklu tire (bitişik tire tuz/ön ek biçimidir, bölünmez), satır sonu/_x000D_ kalıntısı.
# shortcut: tuz sonrası boşlukla ayrılmış bileşen yalnız "hidroklorür <sözcük>" için tanınır (hidrat/mikropellet hariç); yeni biçim çıkarsa genişlet.
_COMPONENT_SEPARATOR = re.compile(
    r"\s+ve\s+|\+|/|\s+-\s*|-\s+|_x000D_|[\r\n]+|(?<=hidroklorür)\s+(?!\S*hidrat|mikropellet)",
    re.IGNORECASE,
)
# K163: aynı etken adı hem sistemik hem topikal ATC'ye düşerse topikaller elenir (göz/kulak, deri, topikal kas-iskelet).
_TOPICAL_ATC_PREFIXES = ("S", "D", "M02")
_SYSTEMIC_ANTIFUNGAL_PREFIX = "D01B"  # K165: D önekli ama sistemik, topikal sayılmaz
_SOURCE = "rules/archive/drug_ilaclardb_raw.json (ilaclardb)"


class IdentityResolver:
    def __init__(self, rule_base: RuleBase):
        self._rule_base = rule_base
        self._products = rule_base.drug_identity_raw.products
        self._known = rule_base.kub_ingredients()

    def _root(self, raw_ingredient: str) -> str:
        """'metformin hcl' → 'metformin': en uzun sözcük öneki bilinen KÜB etkeniyse o."""
        words = normalize_name(raw_ingredient).split()
        for i in range(len(words), 0, -1):
            if (candidate := " ".join(words[:i])) in self._known:
                return candidate
        return " ".join(words)

    def _roots(self, raw_ingredient: str) -> tuple[str, ...]:
        """Kombinasyon adını 've', '+', '/' sınırında bileşenlere böler; her bileşen ayrı kök (K75).

        Bölme normalize_name'dan önce yapılır: normalize noktalamayı atar.
        """
        return tuple(
            self._root(b)
            for b in _COMPONENT_SEPARATOR.split(raw_ingredient)
            if b.strip()
        )

    def _atc_ingredients(self, product: Product) -> tuple[str, tuple[str, ...]]:
        """Onaylı düzeltme varsa düzeltilmiş (atc, etken kökleri) (K60)."""
        if (d := self._rule_base.correction(product.barcode)) is not None:
            return d.atc, tuple(k for e in d.ingredients for k in self._roots(e))
        return product.atc, tuple(
            k for e in product.ingredients for k in self._roots(e)
        )

    def _ek_atc(self, product: Product) -> tuple[str, ...]:
        """Onaylı düzeltmenin ek ATC kodları (K74); düzeltme yoksa boş."""
        d = self._rule_base.correction(product.barcode)
        return () if d is None else tuple(d.extra_atc)

    def _candidates(self, name: str) -> list[Product]:
        full_match = [u for u in self._products if u.name_normalized == name]
        if full_match:
            return full_match
        prefix = [u for u in self._products if u.name_normalized.startswith(name + " ")]
        if prefix:
            return prefix
        # Etken adı: düzeltilmiş etkene bakılır (K60); ham etiket tutarsız ürünlerde yanlış olabilir.
        by_ingredient = [
            u for u in self._products
            if len(ingredients := self._atc_ingredients(u)[1]) == 1 and ingredients[0] == name
        ]  # fmt: skip
        # Why: hepsi topikalse eleme yapılmaz; sessiz geçiş yok (K67/K72).
        systemic = [
            u for u in by_ingredient
            if not (atc := self._atc_ingredients(u)[0]).startswith(_TOPICAL_ATC_PREFIXES)
            or atc.startswith(_SYSTEMIC_ANTIFUNGAL_PREFIX)
        ]  # fmt: skip
        return systemic or by_ingredient

    def atc_set(self, ingredient: str) -> frozenset[str]:
        """Etkeni ("etken tuz" kökü dahil) tek etken taşıyan geçerli ürünlerin ATC kodları; ad bilinmiyorsa boş."""
        sets = (
            ((atc, *self._ek_atc(u)), roots)
            for u in self._products
            if not self._rule_base.is_unapproved_inconsistent(u.barcode)
            and not self._rule_base.is_out_of_audit(u.barcode)
            for atc, roots in [self._atc_ingredients(u)]
        )  # fmt: skip
        return frozenset(
            code for codes, roots in sets for code in codes
            if len(roots) == 1 and (roots[0] == ingredient or roots[0].startswith(ingredient + " "))
        )  # fmt: skip

    def resolve(self, drug: DrugReading) -> Resolution:
        name = normalize_name(drug.name)
        found = self._candidates(name) if name else []
        # K60/K64 vetosu ürün düzeyinde: onaysız tutarsız ya da denetim dışı ürün kanıt sayılmaz,
        # tutarlı komşular çözer.
        candidates = [
            u for u in found
            if not self._rule_base.is_unapproved_inconsistent(u.barcode)
            and not self._rule_base.is_out_of_audit(u.barcode)
        ]  # fmt: skip
        dose_lower, dose_upper, dose_missing = _daily_dose(drug, candidates)

        def resolution(reason, ingredients=(), atc=None) -> Resolution:
            findings = () if reason is None else (_identity_finding(drug.name, reason),)
            return Resolution(
                drug.name,
                ingredients,
                atc,
                dose_lower,
                dose_upper,
                dose_missing,
                findings,
            )

        if not found:
            return resolution(
                "ilaç adı kimlik tablosunda yok (bulanık eşleme yapılmaz)"
            )
        if not candidates:
            if any(
                self._rule_base.is_unapproved_inconsistent(u.barcode) for u in found
            ):
                return resolution(
                    "K60 onay bekleyen tutarsızlık: etken ↔ ATC düzeltilmedi"
                )
            return resolution(
                "K64 denetim dışı ürün: ATC doğrulanamadı, düzeltme onaylanmadı"
            )
        # K69: denetlenen (K64 dışı) ürünlerin yarısından fazlası onaysız tutarsızsa tutarlı azınlık yanlış olabilir.
        # Audit dışı ürünler sayıma girmez: ATC'leri doğrulanamamıştır, tutarsızlık kanıtı da tutarlılık kanıtı da değildir.
        audited = [u for u in found if not self._rule_base.is_out_of_audit(u.barcode)]
        if 2 * (len(audited) - len(candidates)) > len(audited):
            return resolution(
                "K69 çoğunluk tutarsız: aynı adlı ürünlerin yarısından fazlası etken ↔ ATC tutarsız"
            )
        pairs = {self._atc_ingredients(u) for u in candidates}
        if len(pairs) > 1:
            return resolution(f"ilaç adı belirsiz: ATC {sorted({a for a, _ in pairs})}")
        ((atc, roots),) = pairs
        if not roots:
            return resolution(
                "etken yok (ilaclardb etken alanı boş, K55); ATC var", atc=atc
            )
        return resolution(None, roots, atc)


def _identity_finding(name: str, reason: str) -> Finding:
    return Finding(
        check=CheckType.IDENTITY, drugs=[name], rule=reason, source=_SOURCE,
        action_set=[FindingAction.RULE_MISSING], missing_fields=[],
    )  # fmt: skip


def _daily_dose(
    drug: DrugReading, candidates: list[Product]
) -> tuple[float, float, tuple[str, ...]]:
    """(alt, ust, eksik alanlar). kez yoksa üst sınır sonsuz: doz × 1 alt sınırdır."""
    missing: list[str] = []
    if drug.dose_mg is not None:
        doses = [drug.dose_mg]
    else:
        doses = [u.strength_mg for u in candidates if u.strength_mg is not None]
        missing.append("dose_mg")
    if not doses:
        return 0.0, inf, tuple(missing)
    if drug.times_per_day is None:
        return min(doses), inf, (*missing, "times_per_day")
    return (
        min(doses) * drug.times_per_day,
        max(doses) * drug.times_per_day,
        tuple(missing),
    )
