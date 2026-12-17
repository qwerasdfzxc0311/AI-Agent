"""Declarative, reviewable skills. Skill files are data, never executable plugins."""
from __future__ import annotations
import json, re
from dataclasses import dataclass
from pathlib import Path
from .policy import WorkspaceGuard

_SLUG = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")

@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    version: str
    triggers: tuple[str, ...]
    steps: tuple[str, ...]
    acceptance: tuple[str, ...]
    required_tools: tuple[str, ...] = ()
    risk: str = "WORKSPACE_READ"

    def validate(self):
        if not _SLUG.fullmatch(self.name):
            raise ValueError("Skill name must be a lowercase slug")
        if not self.description.strip() or not self.version.strip():
            raise ValueError("Skill description and version are required")
        if not self.triggers or not self.steps or not self.acceptance:
            raise ValueError("Skill needs triggers, steps and acceptance criteria")
        if self.risk not in {"READ_ONLY", "WORKSPACE_READ", "WORKSPACE_WRITE", "NETWORK_OR_GIT", "HIGH_IMPACT"}:
            raise ValueError("Unknown skill risk")

    def to_dict(self):
        return {
            "name": self.name, "description": self.description, "version": self.version,
            "triggers": list(self.triggers), "steps": list(self.steps),
            "acceptance": list(self.acceptance), "required_tools": list(self.required_tools),
            "risk": self.risk,
        }

class SkillRegistry:
    def __init__(self, workspace: str | Path):
        self.guard = WorkspaceGuard(workspace)
        self.root = self.guard.resolve("skills")
        self.root.mkdir(parents=True, exist_ok=True)

    def register(self, skill: Skill) -> Path:
        skill.validate()
        destination = self.guard.resolve(Path("skills") / f"{skill.name}.json")
        if destination.exists():
            raise FileExistsError(f"Skill already exists: {skill.name}")
        destination.write_text(json.dumps(skill.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return destination

    def get(self, name: str) -> Skill:
        if not _SLUG.fullmatch(name):
            raise ValueError("Invalid skill name")
        path = self.guard.resolve(Path("skills") / f"{name}.json", must_exist=True)
        data = json.loads(path.read_text(encoding="utf-8"))
        skill = Skill(
            name=data["name"], description=data["description"], version=data["version"],
            triggers=tuple(data["triggers"]), steps=tuple(data["steps"]),
            acceptance=tuple(data["acceptance"]), required_tools=tuple(data.get("required_tools", [])),
            risk=data.get("risk", "WORKSPACE_READ"),
        )
        skill.validate()
        return skill

    def list(self) -> list[str]:
        return sorted(path.stem for path in self.root.glob("*.json") if path.is_file())
