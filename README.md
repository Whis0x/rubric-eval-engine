# Rubric Eval Engine

A lightweight, deterministic Python toolkit for auditing LLM responses against structured pass/fail grading rubrics and measuring Inter-Annotator Agreement (IAA) across human and model evaluators.

## Key Capabilities

- **Deterministic Rubric Validation (`rubric_eval.validator`):** Evaluates candidate model outputs against weighted pass/fail criteria including `exact_match`, `numeric_tolerance`, `regex_match`, `json_schema_keys`, `must_contain_all`, and `forbidden_phrases` (anti-hedging checks).
- **Inter-Annotator Agreement Calibration (`rubric_eval.calibration`):** Computes raw agreement percentage, pairwise Cohen's kappa, and per-criterion disagreement rates to flag ambiguous rubric rules before large-scale RLHF/SFT annotation runs.
- **Zero External Runtime Dependencies:** Built exclusively on the Python 3.10+ standard library for portability in sandboxed evaluation pipelines.
- **CLI Audit Runner (`rubric_eval.cli`):** Batch-evaluates JSONL/JSON submission sets and emits machine-readable JSON audit reports.

## Project Structure

```text
rubric-eval-engine/
├── .github/workflows/ci.yml
├── examples/
│   ├── sample_rubric.json
│   └── sample_submissions.json
├── src/rubric_eval/
│   ├── __init__.py
│   ├── calibration.py
│   ├── cli.py
│   ├── models.py
│   └── validator.py
├── tests/
│   ├── test_calibration.py
│   └── test_validator.py
└── pyproject.toml
```

## Quickstart

```bash
# 1. Install in editable mode (optional, or run via PYTHONPATH=src)
pip install -e ".[dev]"

# 2. Run the unit test suite
pytest -v

# 3. Evaluate sample model responses against a rubric
PYTHONPATH=src python3 -m rubric_eval.cli \
  --rubric examples/sample_rubric.json \
  --submissions examples/sample_submissions.json
```

## Programmatic Usage

```python
from rubric_eval.models import Criterion, Rubric
from rubric_eval.validator import evaluate_response

rubric = Rubric(
    rubric_id="cs-consensus-01",
    title="Distributed Consensus Safety Check",
    pass_threshold=0.8,
    criteria=[
        Criterion(
            criterion_id="mentions_flp",
            description="Identifies FLP impossibility in asynchronous networks",
            rule_type="must_contain_all",
            expected=["FLP", "asynchronous"],
            weight=2.0,
        ),
        Criterion(
            criterion_id="no_hedging",
            description="Avoids non-committal hedging phrases",
            rule_type="forbidden_phrases",
            expected=["as an ai", "it depends on your perspective"],
            weight=1.0,
        ),
    ],
)

result = evaluate_response(
    submission_id="resp-001",
    response_text="Under the FLP impossibility result, deterministic consensus cannot guarantee liveness in a purely asynchronous network.",
    rubric=rubric,
)
print(result.passed, result.weighted_score)
```

## License

MIT
