import tempfile, unittest
from pathlib import Path
from agent.runtime.evaluation import Evidence
from agent.runtime.planning import PlanStep, TaskPlan
from agent.runtime.state import TaskStore
from agent.runtime.supervisor import ExecutionPaused, TaskSupervisor

class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = TaskStore(Path(self.tmp.name) / "tasks.sqlite3")
        self.plan = TaskPlan("Build a tiny project", ["unit tests pass"], [
            PlanStep("build", "Build", "Create source"),
            PlanStep("test", "Test", "Run tests", ("build",), acceptance=("unit tests pass",)),
        ])

    def tearDown(self):
        self.tmp.cleanup()

    def test_completes_only_with_evidence(self):
        def execute(step):
            if step.step_id == "test":
                return [Evidence("unit tests pass", "test", "test runner exit 0", True)]
            return []
        result = TaskSupervisor(self.store).run(self.plan, execute)
        self.assertEqual(result.state, "COMPLETE")
        self.assertEqual(self.store.get(result.task_id)["state"], "COMPLETE")

    def test_authorization_denial_pauses(self):
        result = TaskSupervisor(self.store).run(self.plan, lambda step: [],
                                                authorize=lambda plan: False)
        self.assertEqual(result.state, "PAUSED")

    def test_owner_approval_pause_is_not_recorded_as_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            supervisor = TaskSupervisor(TaskStore(Path(tmp) / "tasks.sqlite3"))
            plan = TaskPlan("Wait for owner", ["approved"], [PlanStep("s1", "Publish", "Publish", acceptance=("approved",))])
            result = supervisor.run(plan, lambda step: (_ for _ in ()).throw(
                ExecutionPaused("Owner approval required")))
            self.assertEqual(result.state, "PAUSED")
            self.assertEqual(result.error, "Owner approval required")

    def test_no_evidence_cannot_complete(self):
        result = TaskSupervisor(self.store).run(self.plan, lambda step: [])
        self.assertEqual(result.state, "FAILED")
        self.assertEqual(result.evaluation.missing, ["unit tests pass"])

if __name__ == "__main__":
    unittest.main()
