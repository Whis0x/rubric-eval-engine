from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


VALID_RULE_TYPES = {
    "exact_match",
    "numeric_tolerance",
    "regex_match",
    "json_schema_keys",
    "must_contain_all",
    "forbidden_phrases",
}


@dataclass(frozen=True)
class Criterion:
    criterion_id: str
    description: str
    rule_type: str
    expected: Any
    weight: float = 1.0
    tolerance: float = 0.0
    case_sensitive: bool = False

    def __post_init__(self) -> None:
        if self.rule_type not in VALID_RULE_TYPES:
            raise ValueError(f"Unsupported rule_type: {self.rule_type}")
        if self.weight <= 0:
            raise ValueError("Criterion weight must be positive")
        if self.tolerance < 0:
            raise ValueError("Tolerance cannot be negative")


@dataclass(frozen=True)
class Rubric:
    rubric_id: str
    title: str
    criteria: List[Criterion]
    pass_threshold: float = 1.0

    def __post_init__(self) -> None:
        if not self.criteria:
            raise ValueError("Rubric must contain at least one criterion")
        if not (0.0 < self.pass_threshold <= 1.0):
            raise ValueError("pass_threshold must be in (0.0, 1.0]")


@dataclass(frozen=True)
class CriterionOutcome:
    criterion_id: str
    passed: bool
    weight: float
    reason: str


@dataclass(frozen=True)
class EvaluationResult:
    submission_id: str
    rubric_id: str
    passed: bool
    weighted_score: float
    earned_weight: float
    total_weight: float
    outcomes: List[CriterionOutcome] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "submission_id": self.submission_id,
            "rubric_id": self.rubric_id,
            "passed": self.passed,
            "weighted_score": round(self.weighted_score, 4),
            "earned_weight": round(self.earned_weight, 4),
            "total_weight": round(self.total_weight, 4),
            "outcomes": [
                {
                    "criterion_id": o.criterion_id,
                    "passed": o.passed,
                    "weight": o.weight,
                    "reason": o.reason,
                }
                for o in self.outcomes
            ],
        }


@dataclass(frozen=True)
class CalibrationReport:
    sample_count: int
    raw_agreement: float
    cohens_kappa: float
    flagged_criteria: List[str]
    per_criterion_agreement: Dict[str, float]
    notes: Optional[str] = None
