import tempfile
import unittest
from pathlib import Path

from agent.runtime.gateway import ToolGateway, ToolSpec
from agent.runtime.policy import PolicyDenied, PolicyEngine, Risk, ToolPolicy
from agent.runtime.intent import InvalidModelPlan, parse_plan_json


class GatewayTests(unittest.TestCase):
    def test_workspace_write_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway(tmp, policy=PolicyEngine(granted_risk=Risk.WORKSPACE_WRITE))
            written = gateway.execute("workspace.write", {"path": "notes/a.txt", "content": "hello"})
            self.assertTrue(written.ok)
            read = gateway.execute("workspace.read", {"path": "notes/a.txt"})
            self.assertEqual(read.output, "hello")

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway(tmp, policy=PolicyEngine(granted_risk=Risk.WORKSPACE_WRITE))
            result = gateway.execute("workspace.write", {"path": "../outside", "content": "x"})
            self.assertFalse(result.ok)

    def test_unknown_tool_and_unknown_argument(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway(tmp)
            self.assertFalse(gateway.execute("host.shell", {}).ok)
            self.assertFalse(gateway.execute("workspace.read", {"path": "x", "extra": 1}).ok)

    def test_high_impact_tool_accepts_one_time_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            gateway.register(ToolSpec("publish", "publish", {}, lambda: "ok",
                ToolPolicy("publish", Risk.HIGH_IMPACT, requires_approval=True)))
            denied = gateway.execute("publish", {})
            self.assertFalse(denied.ok)
            approved = gateway.execute("publish", {}, approve=lambda spec, args: True)
            self.assertTrue(approved.ok)

    def test_workspace_search_and_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            gateway.execute("workspace.write", {"path": "src/a.txt", "content": "find this phrase"})
            found = gateway.execute("workspace.search", {"path": ".", "query": "phrase"})
            self.assertTrue(found.ok)
            copied = gateway.execute("workspace.copy", {"source": "src/a.txt", "destination": "copy/a.txt"})
            self.assertTrue(copied.ok)
            self.assertEqual((Path(tmp) / "copy/a.txt").read_text(), "find this phrase")

    def test_delete_requires_owner_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            gateway.execute("workspace.write", {"path": "remove.txt", "content": "x"})
            denied = gateway.execute("workspace.delete", {"path": "remove.txt"})
            self.assertFalse(denied.ok)
            approved = gateway.execute("workspace.delete", {"path": "remove.txt"},
                                       approve=lambda spec, args: True)
            self.assertTrue(approved.ok)

    def test_sandbox_command_blocks_shell_and_git_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            shell = gateway.execute("sandbox.command", {"argv": ["bash", "-c", "echo x"], "timeout": 5})
            commit = gateway.execute("sandbox.command", {"argv": ["git", "commit", "-m", "x"], "timeout": 5})
            self.assertFalse(shell.ok)
            self.assertFalse(commit.ok)

    def test_custom_tool_requires_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway(tmp)
            gateway.register(ToolSpec("publish", "publish", {}, lambda: "ok",
                ToolPolicy("publish", Risk.HIGH_IMPACT, requires_approval=True)))
            self.assertFalse(gateway.execute("publish", {}).ok)


class IntentTests(unittest.TestCase):
    def test_valid_plan(self):
        raw = '{"goal":"g","acceptance_criteria":["done"],"steps":[{"step_id":"s1","title":"Do","description":"Do it","acceptance":["done"]}]}'
        self.assertEqual(parse_plan_json(raw).goal, "g")

    def test_empty_steps_rejected(self):
        raw = '{"goal":"g","acceptance_criteria":["done"],"steps":[]}'
        with self.assertRaises(InvalidModelPlan):
            parse_plan_json(raw)


if __name__ == "__main__":
    unittest.main()
