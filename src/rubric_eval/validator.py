from __future__ import annotations

import json
import re
from typing import Any, Iterable, List

from .models import Criterion, CriterionOutcome, EvaluationResult, Rubric


def _normalize(text: str, case_sensitive: bool) -> str:
    stripped = text.strip()
    return stripped if case_sensitive else stripped.lower()


def _extract_last_number(text: str) -> float:
    matches = re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", text)
    if not matches:
        raise ValueError("No numeric value found in response")
    return float(matches[-1])


def _check_criterion(response_text: str, criterion: Criterion) -> CriterionOutcome:
    rule = criterion.rule_type

    if rule == "exact_match":
        actual = _normalize(response_text, criterion.case_sensitive)
        target = _normalize(str(criterion.expected), criterion.case_sensitive)
        ok = actual == target
        reason = "Exact match satisfied" if ok else f"Expected '{target}', got '{actual}'"
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    if rule == "numeric_tolerance":
        try:
            actual_val = _extract_last_number(response_text)
            target_val = float(criterion.expected)
            diff = abs(actual_val - target_val)
            ok = diff <= criterion.tolerance
            reason = (
                f"Numeric value {actual_val} within tolerance {criterion.tolerance} of {target_val}"
                if ok
                else f"Numeric value {actual_val} differs from {target_val} by {diff:.6g} (> {criterion.tolerance})"
            )
        except ValueError as exc:
            ok = False
            reason = str(exc)
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    if rule == "regex_match":
        flags = 0 if criterion.case_sensitive else re.IGNORECASE
        ok = re.search(str(criterion.expected), response_text, flags=flags) is not None
        reason = (
            f"Matched pattern '{criterion.expected}'"
            if ok
            else f"Response did not match pattern '{criterion.expected}'"
        )
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    if rule == "json_schema_keys":
        required_keys: Iterable[str] = criterion.expected
        try:
            parsed: Any = json.loads(response_text)
            if not isinstance(parsed, dict):
                return CriterionOutcome(
                    criterion.criterion_id, False, criterion.weight, "JSON root is not an object"
                )
            missing = [k for k in required_keys if k not in parsed]
            ok = len(missing) == 0
            reason = (
                "All required JSON keys present"
                if ok
                else f"Missing required JSON keys: {', '.join(missing)}"
            )
        except json.JSONDecodeError as exc:
            ok = False
            reason = f"Invalid JSON payload: {exc.msg}"
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    if rule == "must_contain_all":
        haystack = _normalize(response_text, criterion.case_sensitive)
        tokens: List[str] = [str(t) for t in criterion.expected]
        missing = [
            t for t in tokens if _normalize(t, criterion.case_sensitive) not in haystack
        ]
        ok = len(missing) == 0
        reason = (
            "All required concepts present"
            if ok
            else f"Missing required concepts: {', '.join(missing)}"
        )
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    if rule == "forbidden_phrases":
        haystack = _normalize(response_text, criterion.case_sensitive)
        phrases: List[str] = [str(p) for p in criterion.expected]
        found = [
            p for p in phrases if _normalize(p, criterion.case_sensitive) in haystack
        ]
        ok = len(found) == 0
        reason = (
            "No forbidden phrases detected"
            if ok
            else f"Detected forbidden phrases: {', '.join(found)}"
        )
        return CriterionOutcome(criterion.criterion_id, ok, criterion.weight, reason)

    raise ValueError(f"Unhandled rule_type: {rule}")


def evaluate_response(
    submission_id: str, response_text: str, rubric: Rubric
) -> EvaluationResult:
    outcomes = [_check_criterion(response_text, c) for c in rubric.criteria]
    total_weight = sum(c.weight for c in rubric.criteria)
    earned_weight = sum(o.weight for o in outcomes if o.passed)
    weighted_score = earned_weight / total_weight if total_weight > 0 else 0.0
    passed = weighted_score >= rubric.pass_threshold
    return EvaluationResult(
        submission_id=submission_id,
        rubric_id=rubric.rubric_id,
        passed=passed,
        weighted_score=weighted_score,
        earned_weight=earned_weight,
        total_weight=total_weight,
        outcomes=outcomes,
    )
