from rubric_eval.models import Criterion, Rubric
from rubric_eval.validator import evaluate_response


def test_numeric_tolerance_and_forbidden_phrases() -> None:
    rubric = Rubric(
        rubric_id="quant-01",
        title="Quantitative Calculation & Grounding",
        pass_threshold=1.0,
        criteria=[
            Criterion(
                criterion_id="final_value",
                description="Final computed latency within 0.05 ms",
                rule_type="numeric_tolerance",
                expected=12.40,
                tolerance=0.05,
                weight=2.0,
            ),
            Criterion(
                criterion_id="no_hedging",
                description="No hedging language",
                rule_type="forbidden_phrases",
                expected=["as an ai", "approximately maybe"],
                weight=1.0,
            ),
        ],
    )

    good = evaluate_response("sub-1", "After queue draining, p99 latency is 12.43 ms.", rubric)
    assert good.passed is True
    assert good.weighted_score == 1.0

    bad = evaluate_response("sub-2", "As an AI, p99 latency is 13.50 ms.", rubric)
    assert bad.passed is False
    assert bad.weighted_score == 0.0


def test_json_schema_keys_validation() -> None:
    rubric = Rubric(
        rubric_id="tool-call-01",
        title="Structured Tool Call Output",
        pass_threshold=1.0,
        criteria=[
            Criterion(
                criterion_id="required_fields",
                description="Validates tool call payload keys",
                rule_type="json_schema_keys",
                expected=["tool", "arguments", "idempotency_key"],
            )
        ],
    )

    valid = evaluate_response(
        "json-ok",
        '{"tool": "verify_invariant", "arguments": {"nodes": 3}, "idempotency_key": "abc-123"}',
        rubric,
    )
    assert valid.passed is True

    missing_key = evaluate_response(
        "json-bad",
        '{"tool": "verify_invariant", "arguments": {"nodes": 3}}',
        rubric,
    )
    assert missing_key.passed is False
    assert "idempotency_key" in missing_key.outcomes[0].reason
