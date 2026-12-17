import tempfile
import unittest
from pathlib import Path

from agent.runtime.policy import (
    PolicyDenied, PolicyEngine, Risk, ToolPolicy, WorkspaceGuard,
)


class WorkspaceGuardTests(unittest.TestCase):
    def test_resolves_path_inside_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            guard = WorkspaceGuard(tmp)
            self.assertEqual(guard.resolve("src/main.py"), Path(tmp).resolve() / "src/main.py")

    def test_rejects_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            guard = WorkspaceGuard(tmp)
            with self.assertRaises(PolicyDenied):
                guard.resolve("/etc/passwd")

    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            guard = WorkspaceGuard(tmp)
            with self.assertRaises(PolicyDenied):
                guard.resolve("../outside.txt")


class PolicyEngineTests(unittest.TestCase):
    def test_denies_ungranted_risk(self):
        engine = PolicyEngine(granted_risk=Risk.WORKSPACE_READ)
        with self.assertRaises(PolicyDenied):
            engine.authorize(ToolPolicy("shell", Risk.NETWORK_OR_GIT))

    def test_requires_explicit_approval(self):
        engine = PolicyEngine(granted_risk=Risk.HIGH_IMPACT)
        with self.assertRaises(PolicyDenied):
            engine.authorize(ToolPolicy("publish", Risk.HIGH_IMPACT, requires_approval=True))

    def test_network_disabled_by_default(self):
        engine = PolicyEngine(granted_risk=Risk.NETWORK_OR_GIT)
        with self.assertRaises(PolicyDenied):
            engine.authorize(ToolPolicy("web", Risk.NETWORK_OR_GIT, network=True))


if __name__ == "__main__":
    unittest.main()
