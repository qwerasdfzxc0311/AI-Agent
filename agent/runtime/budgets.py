"""Deterministic per-task limits for steps, time and output."""
from __future__ import annotations

from dataclasses import dataclass
import os
from time import monotonic


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class TaskBudget:
    max_steps: int = 40
    max_wall_seconds: float = 900.0
    max_output_chars: int = 50000
    max_retries: int = 3
    steps_used: int = 0
    output_chars_used: int = 0
    retries_used: int = 0
    started_at: float = 0.0

    @classmethod
    def from_env(cls) -> "TaskBudget":
        """Owner-configurable per-task safety budget; not a subscription quota."""
        return cls(
            max_steps=int(os.getenv("AGENT_MAX_STEPS", "120")),
            max_wall_seconds=float(os.getenv("AGENT_MAX_WALL_SECONDS", "7200")),
            max_output_chars=int(os.getenv("AGENT_MAX_OUTPUT_CHARS", "500000")),
            max_retries=int(os.getenv("AGENT_MAX_RETRIES", "8")),
        )

    def __post_init__(self):
        if min(self.max_steps, self.max_wall_seconds, self.max_output_chars, self.max_retries) <= 0:
            raise ValueError("All task budget limits must be positive")
        if self.started_at == 0.0:
            self.started_at = monotonic()

    def check_time(self) -> None:
        if monotonic() - self.started_at > self.max_wall_seconds:
            raise BudgetExceeded("Task wall-clock budget exceeded")

    def consume_step(self) -> None:
        self.check_time()
        if self.steps_used >= self.max_steps:
            raise BudgetExceeded("Task step budget exceeded")
        self.steps_used += 1

    def consume_output(self, text: str) -> None:
        self.check_time()
        amount = len(text)
        if self.output_chars_used + amount > self.max_output_chars:
            raise BudgetExceeded("Task output budget exceeded")
        self.output_chars_used += amount

    def consume_retry(self) -> None:
        self.check_time()
        if self.retries_used >= self.max_retries:
            raise BudgetExceeded("Task retry budget exceeded")
        self.retries_used += 1
