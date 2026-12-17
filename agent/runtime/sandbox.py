"""Docker sandbox adapter. Fails closed when Docker is unavailable."""
from __future__ import annotations
import subprocess
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence
from .policy import WorkspaceGuard

@dataclass(frozen=True)
class SandboxResult:
    exit_code: int
    stdout: str
    stderr: str
    command: tuple[str, ...]

class SandboxUnavailable(RuntimeError):
    pass

class SandboxRunner:
    def __init__(self, workspace: str | Path, image: str = "universal-agent-sandbox:py311",
                 memory: str | None = None, cpus: str | None = None, pids_limit: int | None = None):
        self.guard = WorkspaceGuard(workspace)
        self.image = image
        self.memory = memory or os.getenv("AGENT_SANDBOX_MEMORY", "4g")
        self.cpus = cpus or os.getenv("AGENT_SANDBOX_CPUS", "4")
        self.pids_limit = int(pids_limit if pids_limit is not None else os.getenv("AGENT_SANDBOX_PIDS", "256"))

    def run(self, command: Sequence[str], *, timeout: int = 120, network: bool = False) -> SandboxResult:
        if not command or not all(isinstance(x, str) for x in command):
            raise ValueError("Command must be a non-empty sequence of strings")
        if timeout <= 0 or timeout > 1800:
            raise ValueError("Timeout must be between 1 and 1800 seconds")
        if network:
            raise PermissionError("Network-enabled sandbox requires a separately approved adapter")
        if not self._docker_available():
            raise SandboxUnavailable("Docker unavailable; refusing host execution")
        uid = str(os.getuid()) if hasattr(os, "getuid") else "10001"
        gid = str(os.getgid()) if hasattr(os, "getgid") else "10001"
        args = [
            "docker", "run", "--rm", "--init", "--network=none", "--read-only",
            "--user", uid + ":" + gid,
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit", str(self.pids_limit),
            "--memory", self.memory, "--cpus", self.cpus,
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=256m",
            "-v", f"{self.guard.root}:/workspace:rw", "-w", "/workspace",
            self.image, *command,
        ]
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return SandboxResult(result.returncode, (result.stdout or "")[:20000],
                             (result.stderr or "")[:20000], tuple(command))

    @staticmethod
    def _docker_available() -> bool:
        try:
            result = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"],
                                    capture_output=True, text=True, timeout=5, check=False)
            return result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False
