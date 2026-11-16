"""K138: sınıf anahtarı rakamı korur, çekimli biçimler tablodaki takma adla kanonik anahtara iner."""

import json
from pathlib import Path

import pytest

from rxlab.contracts.enums import FindingAction
from rxlab.tools import rule_checks as ke
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
DRUG_FILE = ROOT / "data" / "drug_identity.json"
FIKSTUR = ROOT / "tests" / "fixtures" / "kub"
META = {
    "table": "sinif_etken",
    "source": "test",
    "rule_version_date": "2026-11-16",
    "valid_until": None,
}


def _class(ingredients, aliases=()):
    return {
        "ingredients": list(ingredients),
        "atc_prefixes": [],
        "source": "test",
        "aliases": list(aliases),
    }


def _rule_base(tmp_path: Path, partner: str, classes: dict) -> RuleBase:
    """Kolşisin KÜB'ünün tek etkileşimi `partner` (CONTRAINDICATED); sınıf tablosu `classes`."""
    kub = json.loads((FIKSTUR / "kub_fixture.json").read_text(encoding="utf-8"))
    (rule,) = [r for r in kub["rules"] if r["active_ingredient"] == "kolsisin"]
    rule["interactions"] = [
        {"partner": partner, "action": "CONTRAINDICATED", "source": "test"}
    ]
    (tmp_path / "kub.json").write_text(json.dumps(kub), encoding="utf-8")
    (tmp_path / "sinif.json").write_text(
        json.dumps({"meta": META, "drug_classes": classes}), encoding="utf-8"
    )
    return RuleBase.load(
        ROOT / "rules", tmp_path / "kub.json", tmp_path / "sinif.json", DRUG_FILE
    )


def _findings(rule_base, make_reading, other):
    reading = make_reading([("Kolsin", 0.5, 2), (other, 100, 2)])
    resolver = IdentityResolver(rule_base)
    return ke.interaction_findings(
        rule_base, [resolver.resolve(d) for d in reading.drugs]
    )


CLASSES = {
    "guclu cyp1a2 inhibitorleri": _class(["verapamil"]),
    "guclu cyp3a4 inhibitorleri": _class(["klaritromisin"]),
}


def test_interaction_cyp1a2_class_does_not_open_cyp3a4_member(tmp_path, make_reading):
    # agomelatin senaryosu: "güçlü CYP1A2 inhibitörleri" klaritromisini (3A4) açmamalı
    rule_base = _rule_base(tmp_path, "güçlü CYP1A2 inhibitörleri", CLASSES)
    findings = _findings(rule_base, make_reading, "Klacid")
    # Klacid'in kendi KÜB'ünden gelen WARN (kolşisin) kalır; sınıftan gelen CONTRAINDICATED gelmemeli
    assert all(FindingAction.CONTRAINDICATED not in f.action_set for f in findings)


def test_interaction_cyp1a2_class_opens_its_own_member(tmp_path, make_reading):
    rule_base = _rule_base(tmp_path, "güçlü CYP1A2 inhibitörleri", CLASSES)
    (finding,) = _findings(rule_base, make_reading, "Isoptin")
    assert finding.action_set == [FindingAction.CONTRAINDICATED]


def test_interaction_inflected_partner_resolves_through_alias(tmp_path, make_reading):
    classes = {
        **CLASSES,
        "guclu cyp1a2 inhibitorleri": _class(
            ["verapamil"], ["guclu cyp1a2 inhibitorlerinin"]
        ),
    }
    rule_base = _rule_base(tmp_path, "güçlü CYP1A2 inhibitörlerinin", classes)
    (finding,) = _findings(rule_base, make_reading, "Isoptin")
    assert finding.action_set == [FindingAction.CONTRAINDICATED]


def test_interaction_inflected_partner_without_alias_does_not_open_class(
    tmp_path, make_reading
):
    rule_base = _rule_base(tmp_path, "güçlü CYP1A2 inhibitörlerinin", CLASSES)
    assert _findings(rule_base, make_reading, "Isoptin") == []


@pytest.mark.parametrize(
    "allergy", ["Statinler", "NSAİİ", "Antibiyotikler", "Opioidler"]
)
def test_allergy_findings_ignore_interaction_class_table(
    tmp_path, make_reading, rule_base, allergy
):
    # Why: etkileşim sınıf tablosu alerjen tanımaya karışmaz (K138 ölçümü: RULE_MISSING bastırılırdı)
    with_class = _rule_base(
        tmp_path,
        "kolsisin",
        {
            **CLASSES,
            "statinler": _class([]),
            "nsaii": _class([]),
            "antibiyotikler": _class([]),
            "opioidler": _class([]),
        },
    )
    reading = make_reading([("Largopen", 1000, 2)], allergies=[allergy])

    def run(base):
        resolver = IdentityResolver(base)
        return ke.allergy_findings(
            base, reading, [resolver.resolve(d) for d in reading.drugs]
        )

    assert run(with_class) == run(rule_base)


def test_interaction_salted_identity_ingredient_matches_class_member(
    tmp_path, make_reading
):
    # R1: Faverin → "fluvoksamin maleat"; sınıf üyesi "fluvoksamin" (tuz eki eşleşmeyi bozmamalı)
    classes = {"guclu cyp1a2 inhibitorleri": _class(["fluvoksamin"])}
    rule_base = _rule_base(tmp_path, "güçlü CYP1A2 inhibitörleri", classes)
    (finding,) = _findings(rule_base, make_reading, "Faverin")
    assert finding.action_set == [FindingAction.CONTRAINDICATED]


def test_interaction_direct_partner_matches_salted_identity_ingredient(
    tmp_path, make_reading
):
    rule_base = _rule_base(tmp_path, "fluvoksamin", {})
    (finding,) = _findings(rule_base, make_reading, "Faverin")
    assert finding.action_set == [FindingAction.CONTRAINDICATED]


def test_matches_target_ingredient_word_residue_is_not_a_match_k67(rule_base):
    target = Resolution(
        "Tienam",
        ("imipenem monohidrat silastatin sodyum",),
        None,
        None,
        None,
        False,
        (),
    )
    assert not ke._matches_target(rule_base, "imipenem", target)
    assert ke._matches_target(
        rule_base, "imipenem monohidrat silastatin sodyum", target
    )


def test_matches_target_salt_tolerance_only_when_matcher_passed(rule_base):
    # K75: alerji yolu varsayılan eşitliği kullanır ("demir sülfat" ≠ "demir"); etkileşim yolu tuz artığını tolere eder
    target = Resolution("X", ("demir",), None, 0.0, 0.0, (), ())
    assert not ke._matches_target(rule_base, "demir sulfat", target)
    assert ke._matches_target(rule_base, "demir sulfat", target, ke._component_matches)
