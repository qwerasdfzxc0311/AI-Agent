import hashlib, json, tempfile, unittest
from pathlib import Path
from agent.runtime.artifacts import ArtifactRegistry

class ArtifactTests(unittest.TestCase):
    def test_inspect_hash_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.apk").write_bytes(b"apk-demo")
            registry = ArtifactRegistry(root)
            item = registry.inspect("app.apk")
            self.assertEqual(item["sha256"], hashlib.sha256(b"apk-demo").hexdigest())
            manifest = registry.write_manifest(["app.apk"])
            saved = json.loads((root / "artifacts/manifest.json").read_text())
            self.assertEqual(saved, manifest)

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                ArtifactRegistry(tmp).inspect("../secret")

if __name__ == "__main__":
    unittest.main()
