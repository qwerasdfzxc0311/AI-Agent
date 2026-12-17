import json
import tempfile
import unittest
import zipfile
from openpyxl import Workbook
from docx import Document
from pypdf import PdfWriter
from pathlib import Path
from unittest.mock import patch

from agent.runtime.policy import WorkspaceGuard
from agent.runtime.raw_data import RawDataInspector
from agent.runtime.web_intel import UnsafeTarget, validate_public_url


class WebIntelTests(unittest.TestCase):
    def test_rejects_localhost(self):
        with self.assertRaises(UnsafeTarget):
            validate_public_url("http://127.0.0.1/admin")

    def test_rejects_unsupported_scheme(self):
        with self.assertRaises(UnsafeTarget):
            validate_public_url("file:///etc/passwd")

    def test_rejects_credentials(self):
        with self.assertRaises(UnsafeTarget):
            validate_public_url("https://user:pass@example.com/")


class RawDataTests(unittest.TestCase):
    def test_json_structure_and_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            guard = WorkspaceGuard(folder)
            Path(folder, "sample.json").write_text(json.dumps({"name": "x", "items": [1, 2]}))
            report = RawDataInspector(guard).inspect("sample.json")
            self.assertEqual(report["format"], "json")
            self.assertEqual(report["structure"]["name"], "str")
            self.assertEqual(report["structure"]["items"]["length"], 2)
            self.assertEqual(len(report["sha256"]), 64)

    def test_xlsx_structure(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sample.xlsx")
            book = Workbook()
            sheet = book.active
            sheet.append(["name", "score"])
            sheet.append(["alpha", 9])
            book.save(path)
            report = RawDataInspector(WorkspaceGuard(folder)).inspect("sample.xlsx")
            self.assertEqual(report["sheets"][0]["header"], ["name", "score"])

    def test_docx_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sample.docx")
            doc = Document()
            doc.add_paragraph("Project evidence")
            doc.save(path)
            report = RawDataInspector(WorkspaceGuard(folder)).inspect("sample.docx")
            self.assertIn("Project evidence", report["paragraphs"])

    def test_pdf_page_count(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sample.pdf")
            writer = PdfWriter()
            writer.add_blank_page(width=100, height=100)
            with path.open("wb") as stream:
                writer.write(stream)
            report = RawDataInspector(WorkspaceGuard(folder)).inspect("sample.pdf")
            self.assertEqual(report["page_count"], 1)

    def test_office_zip_bomb_ratio_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "bomb.docx")
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("word/document.xml", "A" * 2_000_000)
            with self.assertRaises(ValueError):
                RawDataInspector(WorkspaceGuard(folder)).inspect("bomb.docx")

    def test_path_escape_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            guard = WorkspaceGuard(folder)
            with self.assertRaises(PermissionError):
                RawDataInspector(guard).inspect("../outside.json")


if __name__ == "__main__":
    unittest.main()
