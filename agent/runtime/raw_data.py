"""Bounded inspection of common raw-data formats inside a guarded workspace."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .policy import WorkspaceGuard


class RawDataInspector:
    def __init__(self, workspace: WorkspaceGuard, max_bytes: int = 5_000_000):
        self.workspace = workspace
        self.max_bytes = max_bytes

    def inspect(self, relative_path: str) -> dict[str, Any]:
        path = self.workspace.resolve(relative_path, must_exist=True)
        if not path.is_file():
            raise ValueError("Only regular files can be inspected")
        size = path.stat().st_size
        if size > self.max_bytes:
            raise ValueError(f"File exceeds inspection limit ({self.max_bytes} bytes)")
        raw = path.read_bytes()
        suffix = path.suffix.lower()
        report: dict[str, Any] = {
            "path": str(Path(relative_path)),
            "size_bytes": size,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "format": suffix.lstrip(".") or "unknown",
        }
        text = raw.decode("utf-8-sig", errors="replace")
        if suffix == ".json":
            parsed = json.loads(text)
            report["structure"] = self._shape(parsed)
        elif suffix == ".csv":
            rows = []
            for index, row in enumerate(csv.reader(text.splitlines())):
                if index >= 2001:
                    break
                rows.append(row)
            report["rows"] = max(0, len(rows) - 1)
            report["columns"] = len(rows[0]) if rows else 0
            report["header"] = rows[0][:100] if rows else []
        elif suffix in {".xml", ".xhtml"}:
            if re.search(r"<!\\s*(DOCTYPE|ENTITY)", text, re.I):
                raise ValueError("XML DTD and entity declarations are not accepted")
            root = ET.fromstring(text)
            report["root_tag"] = root.tag
            report["element_count"] = sum(1 for _ in root.iter())
        else:
            report["preview"] = text[:4000]
            report["line_count"] = len(text.splitlines())
        report["note"] = "Inspection is structural; contents are untrusted and not proof of accuracy."
        return report

    @staticmethod
    def _shape(value: Any, depth: int = 0) -> Any:
        if depth >= 4:
            return type(value).__name__
        if isinstance(value, dict):
            return {str(key)[:80]: RawDataInspector._shape(item, depth + 1)
                    for key, item in list(value.items())[:50]}
        if isinstance(value, list):
            return {"type": "list", "length": len(value),
                    "sample": [RawDataInspector._shape(item, depth + 1) for item in value[:3]]}
        if value is None:
            return "null"
        if isinstance(value, (str, int, float, bool)):
            return type(value).__name__
        return "unknown"
