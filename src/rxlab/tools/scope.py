"""Kapsam kontrolleri: çocuk hasta (K49) ve geçerlilik dışı tablo (K52)."""

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import Reading
from rxlab.contracts.tool_output import Finding
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.sweep import AGE_ENDPOINTS


def _finding(
    rule: str, source: str, actions: list[FindingAction], missing: list[str]
) -> Finding:
    return Finding(kontrol=CheckType.KAPSAM, ilaclar=[], kural=rule, kaynak=source,
                 eylem_kumesi=actions, eksik_alanlar=missing)  # fmt: skip


def scope_findings(reading: Reading, rule_base: RuleBase) -> list[Finding]:
    """Yalnız geçerlilik SONU denetlenir: reçete kural_surum_tarihi'nden önce olsa da bulgu yok."""
    findings = []
    if reading.yas is not None and reading.yas < AGE_ENDPOINTS[0]:
        findings.append(_finding(
            "yaş < 18: çocuk hasta kapsam dışı (CKD-EPI 2021 erişkin içindir)",
            "K49", [FindingAction.KAPSAM_DISI], [],
        ))  # fmt: skip
    ending = [
        u
        for u in rule_base.reading_table_metas(reading)
        if u.gecerlilik_son is not None
    ]
    if reading.recete_tarihi is None and ending:
        findings.append(_finding(
            f"reçete tarihi yok; geçerlilik aralığı biten tablo: {[u.tablo for u in ending]}",
            "K52", [FindingAction.UYGUN, FindingAction.KAPSAM_DISI], ["recete_tarihi"],
        ))  # fmt: skip
    elif reading.recete_tarihi is not None:
        findings += [
            _finding(f"{u.tablo}: reçete {reading.recete_tarihi} > geçerlilik sonu {u.gecerlilik_son}",
                   "K52", [FindingAction.KAPSAM_DISI], [])
            for u in ending if not u.is_valid_on(reading.recete_tarihi)
        ]  # fmt: skip
    return findings
