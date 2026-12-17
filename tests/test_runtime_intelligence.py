import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent.runtime.policy import UnsafeTarget if False else WorkspaceGuard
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

    def test_path_escape_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            guard = WorkspaceGuard(folder)
            with self.assertRaises(PermissionError):
                RawDataInspector(guard).inspect("../outside.json")


if __name__ == "__main__":
    unittest.main()
