"""Workspace artifact inventory with SHA-256 integrity metadata."""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from .policy import WorkspaceGuard

class ArtifactRegistry:
    def __init__(self, workspace: str | Path):
        self.guard = WorkspaceGuard(workspace)

    def inspect(self, relative_path: str) -> dict:
        path = self.guard.resolve(relative_path, must_exist=True)
        if not path.is_file():
            raise ValueError("Artifact must be a regular file")
        digest, size = hashlib.sha256(), 0
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
                size += len(chunk)
        return {
            "path": str(path.relative_to(self.guard.root)), "name": path.name,
            "size_bytes": size, "sha256": digest.hexdigest(),
            "media_type_hint": self._media_hint(path.suffix.lower()),
            "inspected_at": datetime.now(timezone.utc).isoformat(),
        }

    def write_manifest(self, relative_paths: list[str], manifest_path: str = "artifacts/manifest.json") -> dict:
        records = [self.inspect(item) for item in relative_paths]
        destination = self.guard.resolve(manifest_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema_version": 1, "artifacts": records}
        destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return payload

    @staticmethod
    def _media_hint(suffix: str) -> str:
        return {".apk": "application/vnd.android.package-archive", ".aab": "application/octet-stream",
                ".pdf": "application/pdf", ".zip": "application/zip", ".json": "application/json",
                ".py": "text/x-python", ".md": "text/markdown"}.get(suffix, "application/octet-stream")
