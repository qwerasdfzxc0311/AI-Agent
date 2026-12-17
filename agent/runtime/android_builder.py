"""Android debug APK builder isolated in a dedicated Docker image."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .artifacts import ArtifactRegistry
from .policy import WorkspaceGuard


class AndroidBuildRunner:
    def __init__(self, workspace: str | Path,
                 image: str = "universal-agent-android-builder:latest"):
        self.guard = WorkspaceGuard(workspace)
        self.image = image

    def create_project(self, project_path: str) -> dict:
        destination = self.guard.resolve(project_path)
        if destination.exists():
            raise FileExistsError("Android project destination already exists")
        template = Path(__file__).resolve().parents[2] / "android" / "blueprints" / "minimal-app"
        if not template.is_dir():
            raise RuntimeError("Android project blueprint is missing from the repository")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(template, destination)
        return {"ok": True, "project_path": str(destination.relative_to(self.guard.root)),
                "build_tool": "Gradle 8.9", "compile_sdk": 35}

    def build_debug(self, project_path: str, *, network: bool = False,
                    timeout: int = 1800) -> dict:
        if timeout < 60 or timeout > 3600:
            raise ValueError("Android build timeout must be 60..3600 seconds")
        project = self.guard.resolve(project_path, must_exist=True)
        if not project.is_dir() or not (project / "gradlew").is_file():
            raise ValueError("Project directory must contain a Gradle wrapper (gradlew)")
        if (project / "gradlew").is_symlink():
            raise ValueError("Gradle wrapper symlinks are not accepted")
        if not self._docker_available():
            raise RuntimeError("Docker or Android builder image is unavailable")
        uid = str(os.getuid()) if hasattr(os, "getuid") else "10001"
        gid = str(os.getgid()) if hasattr(os, "getgid") else "10001"
        args = [
            "docker", "run", "--rm",
            "--network=bridge" if network else "--network=none",
            "--memory=" + os.getenv("AGENT_ANDROID_MEMORY", "4g"),
            "--cpus=" + os.getenv("AGENT_ANDROID_CPUS", "4"),
            "--pids-limit=" + os.getenv("AGENT_ANDROID_PIDS", "256"),
            "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=3g", "--tmpfs", "/home/builder:rw,nosuid,nodev,size=256m",
            "--user", uid + ":" + gid,
            "-e", "HOME=/tmp/home", "-e", "GRADLE_USER_HOME=/tmp/gradle",
            "--mount", f"type=bind,src={project},dst=/workspace",
            "-w", "/workspace", self.image,
            "bash", "./gradlew", "--no-daemon", "assembleDebug",
        ]
        completed = subprocess.run(args, capture_output=True, text=True,
                                   timeout=timeout, check=False)
        if completed.returncode != 0:
            return {"ok": False, "exit_code": completed.returncode,
                    "stdout_tail": (completed.stdout or "")[-4000:],
                    "stderr_tail": (completed.stderr or "")[-4000:],
                    "network_enabled": network}
        apks = sorted(project.glob("**/build/outputs/apk/debug/*.apk"))
        if not apks:
            return {"ok": False, "exit_code": 0,
                    "error": "Gradle succeeded but no debug APK was found",
                    "stdout_tail": (completed.stdout or "")[-4000:]}
        records = []
        registry = ArtifactRegistry(self.guard.root)
        for apk in apks[:20]:
            relative = str(apk.relative_to(self.guard.root))
            records.append(registry.inspect(relative))
        return {"ok": True, "exit_code": 0, "artifacts": records,
                "network_enabled": network,
                "stdout_tail": (completed.stdout or "")[-4000:]}

    def _docker_available(self) -> bool:
        try:
            image = subprocess.run(["docker", "image", "inspect", self.image],
                                   capture_output=True, text=True, timeout=10, check=False)
            return image.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False
