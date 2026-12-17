import tempfile
import unittest
from pathlib import Path

from agent.runtime.state import InvalidTransition, TaskStore


class TaskStoreTests(unittest.TestCase):
    def test_create_transition_and_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "state.sqlite3"
            store = TaskStore(db_path)
            task_id = store.create("Build a calculator", {"source": "user"})
            store.transition(task_id, "UNDERSTAND")
            store.transition(task_id, "PLAN", {"steps": ["design", "test"]})

            reopened = TaskStore(db_path)
            task = reopened.get(task_id)
            self.assertEqual(task["state"], "PLAN")
            self.assertEqual(task["payload"]["steps"], ["design", "test"])
            self.assertEqual(len(reopened.events(task_id)), 3)

    def test_rejects_invalid_transition(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = TaskStore(Path(tmp) / "state.sqlite3")
            task_id = store.create("Do work")
            with self.assertRaises(InvalidTransition):
                store.transition(task_id, "COMPLETE")

    def test_rejects_unknown_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = TaskStore(Path(tmp) / "state.sqlite3")
            task_id = store.create("Do work")
            with self.assertRaises(ValueError):
                store.transition(task_id, "MAGIC")


if __name__ == "__main__":
    unittest.main()
