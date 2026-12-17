import unittest
from unittest.mock import patch
import subprocess
from agent.runtime.sandbox import SandboxRunner

class SandboxTests(unittest.TestCase):
    def test_container_uses_workspace_owner_identity_and_no_network(self):
        with patch.object(SandboxRunner, "_docker_available", return_value=True), \
             patch("agent.runtime.sandbox.subprocess.run",
                   return_value=subprocess.CompletedProcess([], 0, "ok", "")) as run:
            result = SandboxRunner("/tmp").run(["-c", "print('ok')"])
        args = run.call_args.args[0]
        self.assertIn("--network=none", args)
        self.assertIn("--user", args)
        self.assertEqual(result.exit_code, 0)

    def test_network_request_fails_closed(self):
        with self.assertRaises(PermissionError):
            SandboxRunner("/tmp").run(["-c", "pass"], network=True)

if __name__ == "__main__": unittest.main()
