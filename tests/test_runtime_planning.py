import unittest
from agent.runtime.planning import PlanStep, TaskPlan


class PlanningTests(unittest.TestCase):
    def test_dependency_order(self):
        plan = TaskPlan(
            goal="Create and test a small app",
            acceptance_criteria=["tests pass"],
            steps=[
                PlanStep("test", "Test", "Run tests", ("build",), acceptance=("tests pass",)),
                PlanStep("build", "Build", "Create source"),
            ],
        )
        plan.validate()
        self.assertEqual(plan.topological_order(), ["build", "test"])
        self.assertEqual([s.step_id for s in plan.ready_steps(set())], ["build"])

    def test_unassigned_acceptance_criterion_is_rejected(self):
        plan = TaskPlan("x", ["must be checked"], [PlanStep("a", "A", "a")])
        with self.assertRaisesRegex(ValueError, "No plan step claims"):
            plan.validate()

    def test_unknown_dependency(self):
        plan = TaskPlan("x", ["done"], [PlanStep("a", "A", "a", ("missing",))])
        with self.assertRaises(ValueError):
            plan.validate()

    def test_cycle(self):
        plan = TaskPlan("x", ["done"], [
            PlanStep("a", "A", "a", ("b",)),
            PlanStep("b", "B", "b", ("a",)),
        ])
        with self.assertRaises(ValueError):
            plan.validate()


if __name__ == "__main__":
    unittest.main()
