"""CLI entry point for the next-generation runtime (separate from legacy main.py)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent.runtime.engine import AgentEngine
from agent.runtime.gateway import ToolGateway


def main() -> int:
    parser = argparse.ArgumentParser(description="Universal AI Agent runtime")
    parser.add_argument("--workspace", default="./agent_workspace")
    args = parser.parse_args()
    workspace = Path(args.workspace).expanduser().resolve()
    workspace.mkdir(parents=True, exist_ok=True)

    def approve_plan(plan):
        risky = any(step.risk in {"NETWORK_OR_GIT", "HIGH_IMPACT"} for step in plan.steps)
        if not risky:
            return True
        print("\nPLAN REVIEW — tashqi tarmoq yoki yuqori ta’sirli qadam bor")
        print(json.dumps(plan.to_dict(), ensure_ascii=False, indent=2)[:6000])
        return input("Ushbu rejani davom ettirishga ruxsat berasizmi? [y/N]: ").strip().lower() == "y"

    def approve_action(spec, parameters):
        print("\nHIGH-IMPACT ACTION")
        print("Tool:", spec.name)
        print("Arguments:", json.dumps(parameters, ensure_ascii=False)[:1500])
        return input("Approve this single action? [y/N]: ").strip().lower() == "y"

    gateway = ToolGateway.owner_profile(
        workspace,
        audit=lambda event: print("[audit]", json.dumps(event, ensure_ascii=False)),
    )
    engine = AgentEngine(workspace, gateway)
    experience = engine.experience

    print("Universal AI Agent runtime")
    print("Workspace:", workspace)
    print("Owner profile: no subscription quota; per-action approval remains enabled.")
    print("Commands: /tools, /lessons, /approve-lesson ID, exit")
    while True:
        try:
            request = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not request:
            continue
        if request.lower() in {"exit", "quit"}:
            break
        if request == "/tools":
            print(json.dumps(gateway.describe(), ensure_ascii=False, indent=2))
            continue
        if request == "/lessons":
            print(json.dumps(experience.candidates(), ensure_ascii=False, indent=2))
            continue
        if request.startswith("/approve-lesson "):
            try:
                lesson_id = int(request.split(maxsplit=1)[1])
                experience.review_lesson(lesson_id, approved=True, reviewer="owner")
                print("Lesson approved.")
            except Exception as exc:
                print("Review error:", type(exc).__name__, str(exc))
            continue
        try:
            result = engine.run(request, approve_plan=approve_plan, approve_action=approve_action)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as exc:
            print("Runtime error:", type(exc).__name__, str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
