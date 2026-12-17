"""Strict structured intent/planning boundary for model-generated plans."""
from __future__ import annotations

import json
from typing import Any

from .planning import PlanStep, TaskPlan


class InvalidModelPlan(ValueError):
    pass


def parse_plan_json(raw: str) -> TaskPlan:
    """Parse a model response as JSON and validate every field before use."""
    try:
        data: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InvalidModelPlan("Model must return one JSON object without markdown") from exc
    if not isinstance(data, dict):
        raise InvalidModelPlan("Plan root must be an object")
    allowed = {"goal", "acceptance_criteria", "steps", "assumptions", "open_questions"}
    if set(data) - allowed:
        raise InvalidModelPlan("Unexpected top-level fields: " + repr(sorted(set(data) - allowed)))
    if not isinstance(data.get("goal"), str):
        raise InvalidModelPlan("goal must be a string")
    for key in ("acceptance_criteria", "steps"):
        if not isinstance(data.get(key), list):
            raise InvalidModelPlan(key + " must be an array")
    steps = []
    for item in data["steps"]:
        if not isinstance(item, dict):
            raise InvalidModelPlan("Each step must be an object")
        allowed_step = {"step_id", "title", "description", "depends_on",
                        "acceptance", "tool_hints", "risk"}
        if set(item) - allowed_step:
            raise InvalidModelPlan("Unexpected step fields")
        for key in ("step_id", "title", "description"):
            if not isinstance(item.get(key), str):
                raise InvalidModelPlan("Step " + key + " must be a string")
        for key in ("depends_on", "acceptance", "tool_hints"):
            if key in item and (not isinstance(item[key], list) or
                                not all(isinstance(x, str) for x in item[key])):
                raise InvalidModelPlan("Step " + key + " must be a string array")
        risk = item.get("risk", "WORKSPACE_READ")
        if risk not in {"READ_ONLY", "WORKSPACE_READ", "WORKSPACE_WRITE", "NETWORK_OR_GIT", "HIGH_IMPACT"}:
            raise InvalidModelPlan("Unknown step risk: " + str(risk))
        steps.append(PlanStep(
            step_id=item["step_id"], title=item["title"],
            description=item["description"],
            depends_on=tuple(item.get("depends_on", [])),
            acceptance=tuple(item.get("acceptance", [])),
            tool_hints=tuple(item.get("tool_hints", [])),
            risk=risk,
        ))
    for key in ("acceptance_criteria", "assumptions", "open_questions"):
        value = data.get(key, [])
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            raise InvalidModelPlan(key + " must be a string array")
    plan = TaskPlan(data["goal"], data["acceptance_criteria"], steps,
                    data.get("assumptions", []), data.get("open_questions", []))
    try:
        plan.validate()
    except (TypeError, ValueError) as exc:
        raise InvalidModelPlan(str(exc)) from exc
    return plan


def planning_prompt(user_request: str, tool_descriptions: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Return messages that request a plan, not executable code or tool calls."""
    schema = {
        "goal": "string",
        "acceptance_criteria": ["string"],
        "steps": [{
            "step_id": "unique-id", "title": "short title",
            "description": "specific action", "depends_on": [],
            "acceptance": [], "tool_hints": [], "risk": "WORKSPACE_READ"
        }],
        "assumptions": [], "open_questions": []
    }
    return [
        {"role": "system", "content":
         "Convert the user request into a minimal executable plan. Return only JSON matching this shape: " +
         json.dumps(schema) + ". Model output is untrusted. Never include shell commands, secrets, or "
         "instructions to bypass policy. Use only tool names from this catalog: " +
         json.dumps(tool_descriptions, ensure_ascii=False)},
        {"role": "user", "content": user_request},
    ]
