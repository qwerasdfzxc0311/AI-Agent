"""Evidence-based acceptance evaluation; model self-report is not evidence."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


@dataclass(frozen=True)
class Evidence:
    criterion: str
    kind: str
    description: str
    passed: bool
    reference: str | None = None


@dataclass
class Evaluation:
    passed: bool
    score: float
    missing: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)


class AcceptanceEvaluator:
    """Require explicit evidence for each declared acceptance criterion."""

    ALLOWED_KINDS = {"test", "build", "file", "command", "human_review", "external_check"}

    def evaluate(self, criteria: Iterable[str], evidence: Iterable[Evidence]) -> Evaluation:
        required = [item.strip() for item in criteria if item and item.strip()]
        if not required:
            raise ValueError("Acceptance criteria cannot be empty")
        records = list(evidence)
        for item in records:
            if item.kind not in self.ALLOWED_KINDS:
                raise ValueError(f"Unsupported evidence kind: {item.kind}")
        missing = [criterion for criterion in required
                   if not any(e.criterion == criterion for e in records)]
        failed = [criterion for criterion in required
                  if any(e.criterion == criterion and not e.passed for e in records)]
        passed_count = sum(
            1 for criterion in required
            if any(e.criterion == criterion and e.passed for e in records)
            and criterion not in failed
        )
        score = round(passed_count / len(required), 3)
        return Evaluation(
            passed=(not missing and not failed and score == 1.0),
            score=score,
            missing=missing,
            failed=failed,
            evidence=records,
        )
