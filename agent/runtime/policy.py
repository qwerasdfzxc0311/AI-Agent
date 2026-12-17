"""Deterministic policy primitives. These checks supplement, never replace, OS sandboxing."""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from typing import Iterable


class Risk(IntEnum):
    READ_ONLY = 0
    WORKSPACE_READ = 1
    WORKSPACE_WRITE = 2
    NETWORK_OR_GIT = 3
    HIGH_IMPACT = 4


@dataclass(frozen=True)
class ToolPolicy:
    name: str
    risk: Risk
    requires_approval: bool = False
    network: bool = False
    timeout_seconds: int = 30
    max_output_chars: int = 8000


class PolicyDenied(PermissionError):
    """Raised when a requested operation exceeds the granted policy."""


class WorkspaceGuard:
    """Constrain filesystem operations to one resolved workspace directory."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve(self, relative_path: str | Path, *, must_exist: bool = False) -> Path:
        candidate = Path(relative_path)
        if candidate.is_absolute():
            raise PolicyDenied("Absolute paths are not allowed")
        # Resolve non-strictly first so traversal is rejected even when the
        # outside target does not exist. Existing symlinks are still resolved.
        resolved = (self.root / candidate).resolve(strict=False)
        try:
            resolved.relative_to(self.root)
        except ValueError as exc:
            raise PolicyDenied("Path escapes the task workspace") from exc
        if must_exist and not resolved.exists():
            raise FileNotFoundError(str(resolved))
        return resolved


class PolicyEngine:
    """Evaluate declared tool policy against grants and explicit approvals."""

    def __init__(self, granted_risk: Risk = Risk.WORKSPACE_READ,
                 approved_tools: Iterable[str] = (), network_enabled: bool = False):
        self.granted_risk = Risk(granted_risk)
        self.approved_tools = frozenset(approved_tools)
        self.network_enabled = network_enabled

    def authorize(self, policy: ToolPolicy) -> None:
        if policy.risk > self.granted_risk:
            raise PolicyDenied(f"Risk level {policy.risk.name} is not granted")
        if policy.requires_approval and policy.name not in self.approved_tools:
            raise PolicyDenied(f"Explicit approval required for tool: {policy.name}")
        if policy.network and not self.network_enabled:
            raise PolicyDenied("Network access is disabled by policy")
