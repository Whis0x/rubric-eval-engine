from rubric_eval.calibration import compute_cohens_kappa, compute_iaa_report


def test_perfect_agreement_kappa() -> None:
    a = [True, False, True, True, False]
    b = [True, False, True, True, False]
    assert compute_cohens_kappa(a, b) == 1.0


def test_iaa_report_flags_ambiguous_criterion() -> None:
    annotations = {
        "criterion_clear": [(True, True), (False, False), (True, True), (True, True)],
        "criterion_ambiguous": [(True, False), (False, True), (True, True), (False, False)],
    }
    report = compute_iaa_report(annotations, min_agreement_threshold=0.85)
    assert report.flagged_criteria == ["criterion_ambiguous"]
    assert report.per_criterion_agreement["criterion_clear"] == 1.0
    assert report.per_criterion_agreement["criterion_ambiguous"] == 0.5
