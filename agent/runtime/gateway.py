"""Policy-gated tool gateway. Model output is data, never executable code."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping

from .policy import PolicyEngine, Risk, ToolPolicy, WorkspaceGuard
from .sandbox import SandboxRunner
from .android_builder import AndroidBuildRunner
from .raw_data import RawDataInspector
from .ioc import IOCExtractor
from .experience import ExperienceStore
from .web_intel import fetch_public_page, inspect_domain, search_public_web
from .browser import BrowserRunner


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: Mapping[str, type]
    handler: Callable[..., Any]
    policy: ToolPolicy
    required: tuple[str, ...] = ()


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    tool: str
    output: str
    error: str | None = None


class ToolGateway:
    """Single allow-listed entry point for tools and workspace operations."""

    def __init__(self, workspace: str | Path, policy: PolicyEngine | None = None,
                 sandbox: SandboxRunner | None = None, audit: Callable[[dict], None] | None = None,
                 max_output_chars: int = 12000,
                 approval_callback: Callable[[ToolSpec, Mapping[str, Any]], bool] | None = None):
        self.guard = WorkspaceGuard(workspace)
        self.policy = policy or PolicyEngine(granted_risk=Risk.WORKSPACE_READ)
        self.sandbox = sandbox or SandboxRunner(self.guard.root, image="universal-agent-sandbox:py311")
        self.android_builder = AndroidBuildRunner(self.guard.root)
        self.browser = BrowserRunner(self.guard.root)
        self.audit = audit or (lambda event: None)
        self.max_output_chars = max(256, int(max_output_chars))
        self.approval_callback = approval_callback
        self._tools: dict[str, ToolSpec] = {}
        self._register_builtins()

    @classmethod
    def owner_profile(cls, workspace: str | Path, *, approved_tools: tuple[str, ...] = (),
                      audit: Callable[[dict], None] | None = None) -> "ToolGateway":
        """Owner profile removes subscription-style limits, not safety boundaries."""
        policy = PolicyEngine(granted_risk=Risk.HIGH_IMPACT,
                              approved_tools=approved_tools, network_enabled=True)
        return cls(workspace, policy=policy, audit=audit)

    def register(self, spec: ToolSpec) -> None:
        if not spec.name or spec.name in self._tools:
            raise ValueError("Tool name must be non-empty and unique")
        if not callable(spec.handler):
            raise TypeError("Tool handler must be callable")
        self._tools[spec.name] = spec

    def describe(self) -> list[dict[str, Any]]:
        return [{"name": s.name, "description": s.description,
                 "parameters": {k: v.__name__ for k, v in s.parameters.items()},
                 "required": list(s.required), "risk": s.policy.risk.name,
                 "requires_approval": s.policy.requires_approval,
                 "network": s.policy.network}
                for s in self._tools.values()]

    def execute(self, name: str, arguments: Mapping[str, Any],
                approve: Callable[[ToolSpec, Mapping[str, Any]], bool] | None = None) -> ToolResult:
        spec = self._tools.get(name)
        if spec is None:
            return ToolResult(False, name, "", "Unknown tool")
        try:
            if not isinstance(arguments, Mapping):
                raise ValueError("Arguments must be a JSON object")
            unknown = set(arguments) - set(spec.parameters)
            missing = set(spec.required) - set(arguments)
            if unknown or missing:
                raise ValueError("Invalid arguments; unknown=" + repr(sorted(unknown)) +
                                 ", missing=" + repr(sorted(missing)))
            clean = {}
            for key, value in arguments.items():
                expected = spec.parameters[key]
                if expected is int and isinstance(value, bool):
                    raise ValueError(key + " must be int")
                if not isinstance(value, expected):
                    raise ValueError(key + " must be " + expected.__name__)
                clean[key] = value
            needs_approval = spec.policy.requires_approval or spec.policy.risk >= Risk.HIGH_IMPACT
            if needs_approval and spec.policy.name not in self.policy.approved_tools:
                approval = approve or self.approval_callback
                if approval is None or not approval(spec, clean):
                    raise PermissionError("Per-action owner approval required")
                # Approval bypasses only the approval flag; risk and network grants remain enforced.
                checked_policy = ToolPolicy(
                    name=spec.policy.name, risk=spec.policy.risk,
                    requires_approval=False, network=spec.policy.network,
                    timeout_seconds=spec.policy.timeout_seconds,
                    max_output_chars=spec.policy.max_output_chars,
                )
                self.policy.authorize(checked_policy)
            else:
                self.policy.authorize(spec.policy)
            output = spec.handler(**clean)
            rendered = output if isinstance(output, str) else json.dumps(
                output, ensure_ascii=False, default=str)
            rendered = rendered[:self.max_output_chars]
            self.audit({"event": "TOOL_EXECUTED", "tool": name, "ok": True,
                        "risk": spec.policy.risk.name, "output_chars": len(rendered)})
            return ToolResult(True, name, rendered)
        except Exception as exc:
            self.audit({"event": "TOOL_DENIED_OR_FAILED", "tool": name,
                        "error_type": type(exc).__name__})
            return ToolResult(False, name, "", type(exc).__name__ + ": " + str(exc)[:500])

    def _register_builtins(self) -> None:
        read = ToolPolicy("workspace.read", Risk.WORKSPACE_READ)
        write = ToolPolicy("workspace.write", Risk.WORKSPACE_WRITE)
        sandbox = ToolPolicy("sandbox.python", Risk.WORKSPACE_WRITE)

        self.register(ToolSpec("workspace.read", "Read a UTF-8 text file in the workspace.",
            {"path": str}, self._read, read, ("path",)))
        self.register(ToolSpec("workspace.write", "Create or replace a UTF-8 text file in the workspace.",
            {"path": str, "content": str}, self._write, write, ("path", "content")))
        self.register(ToolSpec("workspace.list", "List entries in a workspace directory.",
            {"path": str}, self._list, read, ("path",)))
        self.register(ToolSpec("sandbox.python", "Run Python in the isolated Docker sandbox.",
            {"code": str, "timeout": int}, self._python, sandbox, ("code", "timeout")))
        self.register(ToolSpec("sandbox.command", "Run an argv command in the network-disabled Docker sandbox.",
            {"argv": list, "timeout": int}, self._command, sandbox, ("argv", "timeout")))
        android_offline = ToolPolicy("android.build.offline", Risk.WORKSPACE_WRITE,
                                     timeout_seconds=1800, max_output_chars=8000)
        android_network = ToolPolicy("android.build.network", Risk.HIGH_IMPACT,
                                     requires_approval=True, network=True,
                                     timeout_seconds=1800, max_output_chars=8000)
        self.register(ToolSpec("android.create_project",
            "Create a new Android project from the minimal Kotlin/Gradle blueprint.",
            {"project_path": str}, self.android_builder.create_project,
            write, ("project_path",)))
        self.register(ToolSpec("android.build_debug_offline",
            "Build a debug APK in the isolated Android container without network access.",
            {"project_path": str, "timeout": int},
            lambda project_path, timeout: self.android_builder.build_debug(
                project_path, network=False, timeout=timeout),
            android_offline, ("project_path", "timeout")))
        self.register(ToolSpec("android.build_debug_network",
            "Build a debug APK with temporary container network access; requires per-action approval.",
            {"project_path": str, "timeout": int},
            lambda project_path, timeout: self.android_builder.build_debug(
                project_path, network=True, timeout=timeout),
            android_network, ("project_path", "timeout")))
        network = ToolPolicy("web.public_read", Risk.NETWORK_OR_GIT, network=True,
                             timeout_seconds=15, max_output_chars=20000)
        inspector = RawDataInspector(self.guard)
        ioc = IOCExtractor()
        experience = ExperienceStore(self.guard.root / ".agent" / "experience.sqlite3")
        self.register(ToolSpec("browser.open", "Open and inspect a public website in isolated headless Chromium; read-only, no form submission.",
            {"url": str, "timeout": int}, self.browser.open, network, ("url",)))
        self.register(ToolSpec("web.search", "Search public web indexes for research leads.",
            {"query": str, "max_results": int}, search_public_web, network, ("query",)))
        self.register(ToolSpec("web.domain_inspect", "Inspect public DNS and TLS metadata.",
            {"domain": str}, inspect_domain, network, ("domain",)))
        self.register(ToolSpec("web.read_page", "Read public HTML or text pages without submitting forms.",
            {"url": str}, fetch_public_page, network, ("url",)))
        self.register(ToolSpec("data.inspect", "Validate and summarize JSON, CSV, XML or text files.",
            {"path": str}, inspector.inspect, read, ("path",)))
        self.register(ToolSpec("security.extract_ioc", "Extract public indicators from supplied threat text.",
            {"text": str}, ioc.extract, read, ("text",)))
        self.register(ToolSpec("experience.propose_lesson",
            "Save a candidate lesson; it is not used until owner approval.",
            {"lesson": str, "evidence_refs": list},
            experience.propose_lesson,
            write, ("lesson", "evidence_refs")))

    def _read(self, path: str) -> str:
        target = self.guard.resolve(path, must_exist=True)
        if not target.is_file() or target.stat().st_size > 2_000_000:
            raise ValueError("Expected a file no larger than 2 MB")
        return target.read_text(encoding="utf-8")[:self.max_output_chars]

    def _write(self, path: str, content: str) -> str:
        target = self.guard.resolve(path)
        if len(content.encode("utf-8")) > 2_000_000:
            raise ValueError("File content exceeds 2 MB")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return "Written: " + str(target.relative_to(self.guard.root))

    def _list(self, path: str) -> list[dict[str, str]]:
        target = self.guard.resolve(path, must_exist=True)
        if not target.is_dir():
            raise ValueError("Path is not a directory")
        return [{"name": p.name, "kind": "directory" if p.is_dir() else "file"}
                for p in sorted(target.iterdir(), key=lambda p: p.name)[:500]]

    def _command(self, argv: list, timeout: int) -> str:
        if not argv or len(argv) > 100 or not all(
                isinstance(item, str) and len(item) <= 4000 for item in argv):
            raise ValueError("argv must be a bounded non-empty string array")
        if timeout < 1 or timeout > 1800:
            raise ValueError("Command timeout must be 1..1800 seconds")
        executable = Path(argv[0]).name.lower()
        if executable in {"sh", "bash", "zsh", "cmd", "powershell", "pwsh"}:
            raise PermissionError("Shell interpreters are not exposed through this command tool")
        blocked = {"curl", "wget", "nc", "ncat", "netcat", "ssh", "scp",
                   "sudo", "su", "docker", "podman", "systemctl", "shutdown",
                   "reboot", "mkfs", "dd", "mount", "umount"}
        if executable in blocked:
            raise PermissionError("Command is outside the approved sandbox command set")
        if executable == "git" and len(argv) > 1 and argv[1] in {
                "commit", "push", "reset", "clean", "rebase", "merge", "tag", "config"}:
            raise PermissionError("Git mutation requires a separate approved adapter")
        if executable in {"pip", "pip3"} or (
                executable in {"npm", "yarn", "pnpm"} and
                len(argv) > 1 and argv[1] in {"install", "add", "update"}):
            raise PermissionError("Package installation requires a separately approved adapter")
        result = self.sandbox.run(argv, timeout=timeout)
        return json.dumps({"exit_code": result.exit_code, "stdout": result.stdout,
                           "stderr": result.stderr}, ensure_ascii=False)

    def _python(self, code: str, timeout: int) -> str:
        if timeout < 1 or timeout > 600:
            raise ValueError("Timeout must be 1..600 seconds")
        # Code is sent to Docker as stdin; never executed on the host.
        result = self.sandbox.run(["-c", code], timeout=timeout)
        return json.dumps({"exit_code": result.exit_code, "stdout": result.stdout,
                           "stderr": result.stderr}, ensure_ascii=False)
