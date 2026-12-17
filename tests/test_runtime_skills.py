import tempfile, unittest
from agent.runtime.skills import Skill, SkillRegistry

class SkillRegistryTests(unittest.TestCase):
    def test_register_and_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SkillRegistry(tmp)
            skill = Skill("python-project", "Build a Python project", "1.0.0",
                          ("create python app",), ("write files", "run tests"),
                          ("tests pass",), ("workspace_write",), "WORKSPACE_WRITE")
            registry.register(skill)
            loaded = registry.get("python-project")
            self.assertEqual(loaded.steps, skill.steps)
            self.assertEqual(registry.list(), ["python-project"])

    def test_invalid_name_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SkillRegistry(tmp)
            skill = Skill("../escape", "x", "1", ("x",), ("x",), ("x",))
            with self.assertRaises(ValueError):
                registry.register(skill)

if __name__ == "__main__":
    unittest.main()
