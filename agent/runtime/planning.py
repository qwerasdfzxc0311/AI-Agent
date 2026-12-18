"""Validated task plans and deterministic dependency scheduling."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class PlanStep:
    step_id: str
    title: str
    description: str
    depends_on: tuple[str, ...] = ()
    acceptance: tuple[str, ...] = ()
    tool_hints: tuple[str, ...] = ()
    risk: str = "WORKSPACE_READ"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        for key in ("depends_on", "acceptance", "tool_hints"):
            data[key] = list(data[key])
        return data


@dataclass
class TaskPlan:
    goal: str
    acceptance_criteria: list[str]
    steps: list[PlanStep] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)

    def validate(self) -> None:
        if not self.goal.strip():
            raise ValueError("Plan goal is required")
        if not self.acceptance_criteria:
            raise ValueError("At least one top-level acceptance criterion is required")
        if not self.steps:
            raise ValueError("At least one executable step is required")
        ids = [step.step_id for step in self.steps]
        if len(ids) != len(set(ids)):
            raise ValueError("Step IDs must be unique")
        known = set(ids)
        for step in self.steps:
            if not step.step_id.strip() or not step.title.strip():
                raise ValueError("Every step needs an ID and title")
            missing = set(step.depends_on) - known
            if missing:
                raise ValueError(f"{step.step_id} has unknown dependencies: {sorted(missing)}")
            if step.step_id in step.depends_on:
                raise ValueError(f"{step.step_id} cannot depend on itself")
        self.topological_order()  # raises on cycles
        covered = {criterion for step in self.steps for criterion in step.acceptance}
        uncovered = set(self.acceptance_criteria) - covered
        if uncovered:
            raise ValueError("No plan step claims these acceptance criteria: " + repr(sorted(uncovered)))

    def topological_order(self) -> list[str]:
        by_id = {step.step_id: step for step in self.steps}
        pending = {step.step_id: set(step.depends_on) for step in self.steps}
        result: list[str] = []
        while pending:
            ready = sorted(key for key, deps in pending.items() if not deps)
            if not ready:
                raise ValueError("Plan contains a dependency cycle")
            for key in ready:
                result.append(key)
                pending.pop(key)
                for deps in pending.values():
                    deps.discard(key)
        return result

    def ready_steps(self, completed: set[str]) -> list[PlanStep]:
        self.validate()
        return [
            step for step in self.steps
            if step.step_id not in completed and set(step.depends_on) <= completed
        ]

    def to_dict(self) -> dict[str, Any]:
        return {
            "goal": self.goal,
            "acceptance_criteria": self.acceptance_criteria,
            "steps": [step.to_dict() for step in self.steps],
            "assumptions": self.assumptions,
            "open_questions": self.open_questions,
            "execution_order": self.topological_order(),
        }
