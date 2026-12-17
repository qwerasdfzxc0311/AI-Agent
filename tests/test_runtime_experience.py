import tempfile
import unittest

from agent.runtime.experience import ExperienceStore


class ExperienceTests(unittest.TestCase):
    def test_lessons_need_human_approval_before_retrieval(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ExperienceStore(tmp + "/experience.sqlite3")
            lesson_id = store.propose_lesson("Always add regression tests", ["test report #12"])
            self.assertEqual(store.search_approved("regression tests"), [])
            store.review_lesson(lesson_id, approved=True, reviewer="owner")
            self.assertEqual(store.search_approved("regression tests"), ["Always add regression tests"])

    def test_rejects_secret_like_lessons(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ExperienceStore(tmp + "/experience.sqlite3")
            with self.assertRaises(ValueError):
                store.propose_lesson("api_key=verysecret", ["report"])

    def test_task_experience(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ExperienceStore(tmp + "/experience.sqlite3")
            row = store.record_task("task-1", "COMPLETE", "Build a demo", "Tests passed")
            self.assertGreater(row, 0)


if __name__ == "__main__":
    unittest.main()
