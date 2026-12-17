"""Single control plane coordinating plans, tools, evidence and task state."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
from .budgets import TaskBudget
from .evaluation import AcceptanceEvaluator, Evidence, Evaluation
from .planning import TaskPlan
from .state import TaskStore
from .policy import PolicyEngine, Risk

@dataclass
class SupervisorResult:
    task_id: str
    state: str
    evaluation: Evaluation | None
    completed_steps: list[str]
    error: str | None = None

class ExecutionPaused(RuntimeError):
    """A task needs owner input before its next action can run."""


class TaskSupervisor:
    """Coordinates injected, policy-aware adapters; it does not execute model text."""
    def __init__(self, store: TaskStore, policy: PolicyEngine | None = None,
                 evaluator: AcceptanceEvaluator | None = None):
        self.store = store
        self.policy = policy or PolicyEngine(granted_risk=Risk.WORKSPACE_READ)
        self.evaluator = evaluator or AcceptanceEvaluator()

    def run(self, plan: TaskPlan,
            executor: Callable[[object], list[Evidence]],
            reviewer: Callable[[Evaluation], bool] | None = None,
            budget: TaskBudget | None = None,
            authorize: Callable[[TaskPlan], bool] | None = None) -> SupervisorResult:
        plan.validate()
        task_id = self.store.create(plan.goal, {"plan": plan.to_dict()})
        budget = budget or TaskBudget()
        completed: list[str] = []
        evidence: list[Evidence] = []
        try:
            self.store.transition(task_id, "UNDERSTAND")
            self.store.transition(task_id, "PLAN", {"step_count": len(plan.steps)})
            self.store.transition(task_id, "AUTHORIZE")
            if authorize is not None and not authorize(plan):
                self.store.transition(task_id, "PAUSED", {"reason": "authorization_denied"})
                return SupervisorResult(task_id, "PAUSED", None, completed, "Authorization denied")
            self.store.transition(task_id, "EXECUTE")
            by_id = {step.step_id: step for step in plan.steps}
            while len(completed) < len(plan.steps):
                budget.consume_step()
                ready = plan.ready_steps(set(completed))
                if not ready:
                    raise RuntimeError("No executable step; plan is blocked")
                step = ready[0]
                step_evidence = executor(step)
                if not isinstance(step_evidence, list) or not all(isinstance(x, Evidence) for x in step_evidence):
                    raise TypeError("Executor must return a list of Evidence records")
                evidence.extend(step_evidence)
                completed.append(step.step_id)
                self.store.transition(task_id, "VERIFY", {
                    "last_step": step.step_id, "completed_steps": list(completed)
                })
                # Each step is checkpointed before the next step is made runnable.
                if len(completed) < len(plan.steps):
                    self.store.transition(task_id, "EXECUTE")
            evaluation = self.evaluator.evaluate(plan.acceptance_criteria, evidence)
            self.store.transition(task_id, "REVIEW", {
                "evaluation_score": evaluation.score,
                "missing": evaluation.missing,
                "failed": evaluation.failed,
            })
            reviewed = reviewer(evaluation) if reviewer else evaluation.passed
            if evaluation.passed and reviewed:
                self.store.transition(task_id, "COMPLETE", {"reviewed": True})
                return SupervisorResult(task_id, "COMPLETE", evaluation, completed)
            self.store.transition(task_id, "FAILED", {
                "reason": "acceptance_or_review_failed",
                "reviewed": bool(reviewed),
            })
            return SupervisorResult(task_id, "FAILED", evaluation, completed,
                                    "Acceptance criteria or independent review failed")
        except ExecutionPaused as exc:
            current = self.store.get(task_id)["state"]
            if current in {"EXECUTE", "VERIFY", "AUTHORIZE"}:
                self.store.transition(task_id, "PAUSED", {"reason": str(exc)[:500]})
            return SupervisorResult(task_id, "PAUSED", None, completed, str(exc))
        except Exception as exc:
            current = self.store.get(task_id)["state"]
            if current not in {"FAILED", "COMPLETE", "CANCELLED"}:
                try:
                    self.store.transition(task_id, "FAILED", {"error": str(exc)[:500]})
                except Exception:
                    pass
            return SupervisorResult(task_id, "FAILED", None, completed,
                                    type(exc).__name__ + ": " + str(exc))
