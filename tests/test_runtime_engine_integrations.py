import json
import tempfile
import unittest
from pathlib import Path

from agent.runtime.engine import AgentEngine
from agent.runtime.gateway import ToolGateway, ToolSpec
from agent.runtime.policy import Risk, ToolPolicy
from agent.runtime.raw_data import RawDataInspector
from agent.runtime.policy import PolicyEngine, Risk, WorkspaceGuard
from agent.runtime.web_intel import UnsafeTarget, validate_public_url


class FakeModel:
    def __init__(self):
        self.calls = 0

    def complete(self, messages):
        self.calls += 1
        if self.calls == 1:
            return json.dumps({
                "goal": "Create a note",
                "acceptance_criteria": ["file written"],
                "steps": [{
                    "step_id": "write", "title": "Write note",
                    "description": "Write a small text file",
                    "acceptance": ["file written"], "tool_hints": ["workspace.write"],
                    "risk": "WORKSPACE_WRITE"
                }]
            })
        return json.dumps({
            "tool": "workspace.write",
            "arguments": {"path": "result.txt", "content": "completed"},
            "criteria": ["file written"]
        })


class FakeRetryModel:
    def __init__(self):
        self.calls = 0
    def complete(self, messages):
        self.calls += 1
        if self.calls == 1:
            return json.dumps({
                "goal": "Create a note", "acceptance_criteria": ["file written"],
                "steps": [{"step_id": "write", "title": "Write note",
                           "description": "Write a small text file",
                           "acceptance": ["file written"], "tool_hints": ["workspace.write"],
                           "risk": "WORKSPACE_WRITE"}]
            })
        if self.calls == 2:
            return json.dumps({"tool": "not.registered", "arguments": {},
                               "criteria": ["file written"]})
        return json.dumps({"tool": "workspace.write",
                           "arguments": {"path": "retry.txt", "content": "recovered"},
                           "criteria": ["file written"]})


class FakeObservationModel:
    def __init__(self):
        self.calls = 0
    def complete(self, messages):
        self.calls += 1
        if self.calls == 1:
            return json.dumps({
                "goal": "Use research output",
                "acceptance_criteria": ["research completed", "note saved"],
                "steps": [
                    {"step_id": "research", "title": "Research", "description": "Get a result",
                     "acceptance": ["research completed"], "tool_hints": ["test.first"]},
                    {"step_id": "save", "title": "Save", "description": "Save the prior result",
                     "depends_on": ["research"], "acceptance": ["note saved"],
                     "tool_hints": ["workspace.write"]}
                ]
            })
        if self.calls == 2:
            return json.dumps({"tool": "test.first", "arguments": {},
                               "criteria": ["research completed"]})
        prior = json.loads(messages[1]["content"])["previous_tool_observations"]
        assert "observed data" in prior[0]["output_or_error"]
        return json.dumps({"tool": "workspace.write",
                           "arguments": {"path": "from-research.txt", "content": prior[0]["output_or_error"]},
                           "criteria": ["note saved"]})



class FakeNetworkPlanModel:
    def complete(self, messages):
        return json.dumps({
            "goal": "Research a public webpage",
            "acceptance_criteria": ["research done"],
            "steps": [{
                "step_id": "research", "title": "Research",
                "description": "Read a public web page",
                "acceptance": ["research done"],
                "tool_hints": ["web.read_page"],
                "risk": "WORKSPACE_READ"
            }]
        })



class FakeUnhintedNetworkActionModel:
    def __init__(self):
        self.calls = 0
    def complete(self, messages):
        self.calls += 1
        if self.calls == 1:
            return json.dumps({
                "goal": "Research a page", "acceptance_criteria": ["research done"],
                "steps": [{"step_id": "step", "title": "Research", "description": "Research",
                           "acceptance": ["research done"], "tool_hints": [],
                           "risk": "WORKSPACE_READ"}]
            })
        return json.dumps({"tool": "web.read_page", "arguments": {"url": "https://example.com"},
                           "criteria": ["research done"]})


class RuntimeIntegrationTests(unittest.TestCase):
    def test_actual_risky_action_pauses_even_when_planner_omits_tool_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = AgentEngine(tmp, ToolGateway.owner_profile(tmp), model=FakeUnhintedNetworkActionModel())
            result = engine.run("Research a public page")
            self.assertEqual(result["state"], "PAUSED")
            self.assertIn("Plan approval required", result["error"])

    def test_risky_tool_hint_pauses_when_no_plan_approval_callback_is_supplied(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = AgentEngine(tmp, ToolGateway.owner_profile(tmp), model=FakeNetworkPlanModel())
            result = engine.run("Research a public webpage")
            self.assertEqual(result["state"], "PAUSED")
            self.assertIn("Authorization denied", result["error"])

    def test_engine_plans_executes_and_evaluates_through_gateway(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            engine = AgentEngine(tmp, gateway, model=FakeModel())
            result = engine.run("Create result.txt containing completed")
            self.assertEqual(result["state"], "COMPLETE")
            self.assertEqual((Path(tmp) / "result.txt").read_text(), "completed")

    def test_engine_repairs_one_safe_tool_selection_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = AgentEngine(tmp, ToolGateway.owner_profile(tmp), model=FakeRetryModel())
            result = engine.run("Create retry.txt containing recovered")
            self.assertEqual(result["state"], "COMPLETE")
            self.assertEqual((Path(tmp) / "retry.txt").read_text(), "recovered")

    def test_previous_tool_output_is_available_to_later_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway.owner_profile(tmp)
            gateway.register(ToolSpec("test.first", "Return deterministic research data", {},
                                      lambda: "observed data",
                                      ToolPolicy("test.first", Risk.WORKSPACE_READ)))
            engine = AgentEngine(tmp, gateway, model=FakeObservationModel())
            result = engine.run("Research then save the result")
            self.assertEqual(result["state"], "COMPLETE")
            self.assertEqual((Path(tmp) / "from-research.txt").read_text(), "observed data")

    def test_raw_json_inspection(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sample.json").write_text('{"ok": true, "items": [1, 2]}')
            report = RawDataInspector(WorkspaceGuard(tmp)).inspect("sample.json")
            self.assertEqual(report["format"], "json")
            self.assertEqual(report["size_bytes"] > 0, True)

    def test_raw_xml_rejects_entity_declarations(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "bad.xml").write_text('<!DOCTYPE x [<!ENTITY y "z">]><x>&y;</x>')
            with self.assertRaises(ValueError):
                RawDataInspector(WorkspaceGuard(tmp)).inspect("bad.xml")

    def test_private_network_targets_are_rejected(self):
        with self.assertRaises(UnsafeTarget):
            validate_public_url("http://127.0.0.1/admin")

    def test_network_tool_denied_without_network_grant(self):
        with tempfile.TemporaryDirectory() as tmp:
            gateway = ToolGateway(tmp, policy=PolicyEngine(granted_risk=Risk.HIGH_IMPACT))
            result = gateway.execute("web.read_page", {"url": "https://example.com"})
            self.assertFalse(result.ok)
            self.assertIn("network", (result.error or "").lower())


if __name__ == "__main__":
    unittest.main()
