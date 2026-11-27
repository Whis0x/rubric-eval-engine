from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

from .models import Criterion, Rubric
from .validator import evaluate_response


def load_rubric(path: Path) -> Rubric:
    raw: Dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    criteria = [
        Criterion(
            criterion_id=item["criterion_id"],
            description=item["description"],
            rule_type=item["rule_type"],
            expected=item["expected"],
            weight=float(item.get("weight", 1.0)),
            tolerance=float(item.get("tolerance", 0.0)),
            case_sensitive=bool(item.get("case_sensitive", False)),
        )
        for item in raw["criteria"]
    ]
    return Rubric(
        rubric_id=raw["rubric_id"],
        title=raw["title"],
        criteria=criteria,
        pass_threshold=float(raw.get("pass_threshold", 1.0)),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate LLM submissions against a structured pass/fail rubric."
    )
    parser.add_argument("--rubric", type=Path, required=True, help="Path to rubric JSON")
    parser.add_argument(
        "--submissions", type=Path, required=True, help="Path to submissions JSON"
    )
    args = parser.parse_args()

    rubric = load_rubric(args.rubric)
    submissions: List[Dict[str, str]] = json.loads(
        args.submissions.read_text(encoding="utf-8")
    )

    results = [
        evaluate_response(
            submission_id=item["submission_id"],
            response_text=item["response_text"],
            rubric=rubric,
        ).to_dict()
        for item in submissions
    ]
    passed_count = sum(1 for r in results if r["passed"])
    summary = {
        "rubric_id": rubric.rubric_id,
        "total_submissions": len(results),
        "passed_count": passed_count,
        "pass_rate": round(passed_count / len(results), 4) if results else 0.0,
        "results": results,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
