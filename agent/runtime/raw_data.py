"""Bounded inspection of common raw-data formats inside a guarded workspace."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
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
        if suffix in {".xlsx", ".xlsm", ".docx"}:
            self._validate_zip_container(path)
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
        elif suffix in {".xlsx", ".xlsm"}:
            from openpyxl import load_workbook
            workbook = load_workbook(path, read_only=True, data_only=True)
            sheets = []
            try:
                for sheet in workbook.worksheets[:30]:
                    rows = []
                    for index, row in enumerate(sheet.iter_rows(values_only=True)):
                        if index >= 2001:
                            break
                        rows.append([str(value)[:300] if value is not None else None for value in row[:100]])
                    sheets.append({"name": sheet.title, "sampled_rows": len(rows),
                                   "columns": max((len(row) for row in rows), default=0),
                                   "header": rows[0] if rows else []})
            finally:
                workbook.close()
            report["sheets"] = sheets
        elif suffix == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(str(path), strict=True)
            pages = []
            for index, page in enumerate(reader.pages[:30]):
                pages.append({"page": index + 1, "text": (page.extract_text() or "")[:3000]})
            report["page_count"] = len(reader.pages)
            report["pages_sample"] = pages
            report["note_pdf"] = "Text extraction only; scanned image pages require OCR."
        elif suffix == ".docx":
            from docx import Document
            document = Document(str(path))
            report["paragraphs"] = [p.text[:1000] for p in document.paragraphs[:500] if p.text.strip()]
            report["tables"] = [{
                "rows": len(table.rows),
                "columns": len(table.columns),
                "sample": [[cell.text[:300] for cell in row.cells[:20]] for row in table.rows[:20]]
            } for table in document.tables[:20]]
        elif suffix in {".xml", ".xhtml"}:
            if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.I):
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
    def _validate_zip_container(path: Path) -> None:
        try:
            with zipfile.ZipFile(path) as archive:
                items = archive.infolist()
                total = sum(item.file_size for item in items)
                if len(items) > 2000 or total > 50_000_000:
                    raise ValueError("Office archive exceeds expanded-size limits")
                for item in items:
                    if item.file_size > 10_000_000 or (
                        item.compress_size > 0 and item.file_size / item.compress_size > 100
                    ):
                        raise ValueError("Office archive compression ratio exceeds limits")
        except zipfile.BadZipFile as exc:
            raise ValueError("Invalid Office archive") from exc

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
