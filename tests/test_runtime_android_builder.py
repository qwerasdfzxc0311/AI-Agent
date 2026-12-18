import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

from agent.runtime.android_builder import AndroidBuildRunner


class AndroidBuilderTests(unittest.TestCase):
    def test_build_runs_in_network_disabled_container_and_hashes_apk(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp, "mobile")
            wrapper = project / "gradlew"
            wrapper.parent.mkdir()
            wrapper.write_text("#!/bin/sh\n")
            apk = project / "app/build/outputs/apk/debug/app-debug.apk"

            invoked = []
            def fake_run(args, **kwargs):
                invoked.append(args)
                if args[:3] == ["docker", "image", "inspect"]:
                    return subprocess.CompletedProcess(args, 0, "", "")
                apk.parent.mkdir(parents=True, exist_ok=True)
                apk.write_bytes(b"apk-demo")
                return subprocess.CompletedProcess(args, 0, "BUILD SUCCESSFUL", "")

            with patch("agent.runtime.android_builder.subprocess.run", side_effect=fake_run):
                result = AndroidBuildRunner(tmp).build_debug("mobile", network=False)
            self.assertTrue(result["ok"])
            run_args = invoked[-1]
            self.assertIn("--network=none", run_args)
            self.assertNotIn("--read-only", run_args)
            self.assertIn("HOME=/tmp/home", run_args)
            self.assertEqual(run_args[-3:], ["gradle", "--no-daemon", "assembleDebug"])
            self.assertFalse(result["network_enabled"])
            self.assertEqual(result["artifacts"][0]["size_bytes"], 8)

    def test_creates_android_project_blueprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = AndroidBuildRunner(tmp).create_project("sample-app")
            self.assertTrue(result["ok"])
            self.assertTrue(Path(tmp, "sample-app", "app", "build.gradle").is_file())
            self.assertTrue(Path(tmp, "sample-app", "gradlew").is_file())

    def test_rejects_project_outside_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                AndroidBuildRunner(tmp).build_debug("../outside")


if __name__ == "__main__":
    unittest.main()
