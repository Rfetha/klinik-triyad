"""K14 alan bazında doğruluk (K116 belge bazlı, K135 beş grup).

DOĞRULUK TANIMI (9.7; K151 ile onaylandı). Karşılaştırma birimi bir "alan"dır; doğruluk =
eşleşen alan / karşılaştırılan alan, grup içinde belgeler arasında havuzlanır (mikro ortalama).
- Skaler alanlar belge başına tam 1 birimdir, değerler birebir eşit olmalıdır: böbrek =
  measure + normal_max_mg_per_day (2 birim); gebelik = pregnancy (1 birim).
  Altın null + taslak null eşleşmedir ve paydaya girer; null ile değer, ya da farklı değer uyumsuzdur.
- Liste alanları (bantlar, lab, aşırı duyarlılık, etkileşim) sırasız çoklu kümedir; her öğe 1 birimdir.
  Böbrek bandı = (lower, upper, action, max_mg_per_day) birebir; [a, b+1) yarı açık anlamı K133'te
  değerlere yazılmıştır, bu yüzden [30,46) ile [30,45) uyumsuzdur. Lab = bant alanları + measure
  + uln_multiple. Etkileşim = (partner, action); `source` serbest metindir, karşılaştırılmaz.
  Aşırı duyarlılık = küçük harfe çevrilmiş, kenar boşluğu atılmış metin.
- Payda = |altın öğeler| + |taslak fazlası|: eşleşmeyen altın öğe (taslakta eksik) 1, taslakta
  fazla öğe 1 uyumsuz sayılır. Altın ve taslak liste boşsa 0 birim: hiçbir şey sayılmaz.
- Payda 0 olan grubun doğruluğu tanımsızdır (None); eşik görünümüne girmez.
- Gruplar dışında kalan alanlar (kub_date, indication, condition, source, conflicts,
  field_sources) ölçülmez.
"""

import argparse
import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from rxlab.contracts.kub import KubRule


class Group(StrEnum):
    RENAL = "renal"
    LAB = "lab"
    PREGNANCY = "pregnancy"
    HYPERSENSITIVITY = "hypersensitivity"
    INTERACTION = "interaction"


@dataclass(frozen=True)
class Tally:
    matched: int
    compared: int

    @property
    def accuracy(self) -> float | None:
        return self.matched / self.compared if self.compared else None


@dataclass(frozen=True)
class Report:
    documents: Mapping[str, Mapping[Group, Tally]]

    def totals(self) -> dict[Group, Tally]:
        return {
            g: Tally(
                sum(d[g].matched for d in self.documents.values()),
                sum(d[g].compared for d in self.documents.values()),
            )
            for g in Group
        }

    def below_threshold(self, threshold: float) -> tuple[Group, ...]:
        totals = self.totals()
        return tuple(
            g
            for g in Group
            if totals[g].accuracy is not None and totals[g].accuracy < threshold
        )


def _band_key(b) -> tuple:
    return (b.lower, b.upper, b.action, b.max_mg_per_day)


def _scalars(rule: KubRule) -> dict[Group, list]:
    return {
        Group.RENAL: [rule.measure, rule.normal_max_mg_per_day],
        Group.PREGNANCY: [rule.pregnancy],
    }


def _items(rule: KubRule) -> dict[Group, Counter]:
    return {
        Group.RENAL: Counter(_band_key(b) for b in rule.bands),
        Group.LAB: Counter(
            _band_key(b) + (b.measure, b.uln_multiple) for b in rule.lab
        ),
        Group.HYPERSENSITIVITY: Counter(
            h.strip().lower() for h in rule.hypersensitivity
        ),
        Group.INTERACTION: Counter((i.partner, i.action) for i in rule.interactions),
    }


def _compare(draft: KubRule, gold: KubRule) -> dict[Group, Tally]:
    matched = dict.fromkeys(Group, 0)
    compared = dict.fromkeys(Group, 0)
    d_sc, g_sc = _scalars(draft), _scalars(gold)
    for g in g_sc:
        compared[g] += len(g_sc[g])
        matched[g] += sum(a == b for a, b in zip(d_sc[g], g_sc[g]))
    d_it, g_it = _items(draft), _items(gold)
    for g in g_it:
        common = sum((d_it[g] & g_it[g]).values())
        compared[g] += sum(g_it[g].values()) + sum(d_it[g].values()) - common
        matched[g] += common
    return {g: Tally(matched[g], compared[g]) for g in Group}


def field_accuracy(draft: Mapping[str, KubRule], gold: Mapping[str, KubRule]) -> Report:
    """Belge kimliği -> KubRule eşlemelerini karşılaştırır; anahtar kümeleri eşit olmalıdır (K116)."""
    if set(draft) != set(gold):
        raise ValueError(
            f"belge kümeleri farklı: taslakta eksik {sorted(set(gold) - set(draft))}, "
            f"taslakta fazla {sorted(set(draft) - set(gold))}"
        )
    return Report({d: _compare(draft[d], gold[d]) for d in sorted(gold)})


def render_markdown(report: Report, threshold: float) -> str:
    """Grup bazlı tablo + belge bazlı kırılım; eşiğin altındaki grup DÜŞÜK işaretlenir (K135)."""
    low = set(report.below_threshold(threshold))
    lines = [
        f"Eşik: %{threshold * 100:.0f} (grup bazında, K135)",
        "",
        "| Grup | Eşleşen | Karşılaştırılan | Doğruluk | Durum |",
        "|---|---|---|---|---|",
    ]
    for g, t in report.totals().items():
        acc = "tanımsız" if t.accuracy is None else f"%{t.accuracy * 100:.1f}"
        lines.append(
            f"| {g.value} | {t.matched} | {t.compared} | {acc} | {'DÜŞÜK' if g in low else ''} |"
        )
    lines += ["", "| Belge | " + " | ".join(g.value for g in Group) + " |"]
    lines.append("|---|" + "---|" * len(Group))
    for doc, tallies in report.documents.items():
        cells = " | ".join(f"{tallies[g].matched}/{tallies[g].compared}" for g in Group)
        lines.append(f"| {doc} | {cells} |")
    return "\n".join(lines) + "\n"


def load_gold(path: Path) -> dict[str, KubRule]:
    raw = json.loads(path.read_text(encoding="utf-8"))["documents"]
    return {k: KubRule.model_validate(v) for k, v in raw.items()}


def load_drafts(directory: Path) -> dict[str, KubRule]:
    """Belge kimliği = dosya adı gövdesi (kub_extract `_packets.json` output_path ile aynı)."""
    return {
        p.stem: KubRule.model_validate_json(p.read_text(encoding="utf-8"))
        for p in sorted(directory.glob("*.json"))
        if p.name != "_packets.json" and not p.name.endswith(".notes.json")
    }


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="K14 alan doğruluğu raporu")
    ap.add_argument("--gold", type=Path, required=True)
    ap.add_argument("--drafts", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--threshold", type=float, default=0.85)
    a = ap.parse_args(argv)
    report = field_accuracy(load_drafts(a.drafts), load_gold(a.gold))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(render_markdown(report, a.threshold), encoding="utf-8")


if __name__ == "__main__":
    main()
