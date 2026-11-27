from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from .models import CalibrationReport


def compute_cohens_kappa(rater_a: Sequence[bool], rater_b: Sequence[bool]) -> float:
    if len(rater_a) != len(rater_b):
        raise ValueError("Rater sequences must have equal length")
    n = len(rater_a)
    if n == 0:
        raise ValueError("Cannot compute Cohen's kappa on empty sequences")

    tp = sum(1 for a, b in zip(rater_a, rater_b) if a and b)
    tn = sum(1 for a, b in zip(rater_a, rater_b) if not a and not b)
    fp = sum(1 for a, b in zip(rater_a, rater_b) if not a and b)
    fn = sum(1 for a, b in zip(rater_a, rater_b) if a and not b)

    p_o = (tp + tn) / n
    p_yes = ((tp + fn) / n) * ((tp + fp) / n)
    p_no = ((fp + tn) / n) * ((fn + tn) / n)
    p_e = p_yes + p_no

    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if abs(p_o - 1.0) < 1e-12 else 0.0
    return (p_o - p_e) / (1.0 - p_e)


def compute_iaa_report(
    annotations_by_criterion: Dict[str, List[Tuple[bool, bool]]],
    min_agreement_threshold: float = 0.85,
) -> CalibrationReport:
    if not annotations_by_criterion:
        raise ValueError("annotations_by_criterion cannot be empty")

    all_a: List[bool] = []
    all_b: List[bool] = []
    per_criterion: Dict[str, float] = {}
    flagged: List[str] = []

    for criterion_id, pairs in annotations_by_criterion.items():
        if not pairs:
            raise ValueError(f"Criterion '{criterion_id}' has no annotation pairs")
        matches = sum(1 for a, b in pairs if a == b)
        agreement = matches / len(pairs)
        per_criterion[criterion_id] = round(agreement, 4)
        if agreement < min_agreement_threshold:
            flagged.append(criterion_id)
        for a, b in pairs:
            all_a.append(a)
            all_b.append(b)

    raw_agreement = sum(1 for a, b in zip(all_a, all_b) if a == b) / len(all_a)
    kappa = compute_cohens_kappa(all_a, all_b)
    note = (
        f"Revise ambiguous criteria: {', '.join(flagged)}"
        if flagged
        else "All criteria meet target IAA threshold"
    )
    return CalibrationReport(
        sample_count=len(all_a),
        raw_agreement=round(raw_agreement, 4),
        cohens_kappa=round(kappa, 4),
        flagged_criteria=flagged,
        per_criterion_agreement=per_criterion,
        notes=note,
    )
