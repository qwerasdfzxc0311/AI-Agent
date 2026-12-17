import unittest
from agent.runtime.evaluation import AcceptanceEvaluator, Evidence


class EvaluationTests(unittest.TestCase):
    def test_requires_evidence_for_every_criterion(self):
        result = AcceptanceEvaluator().evaluate(
            ["unit tests pass", "APK built"],
            [Evidence("unit tests pass", "test", "pytest exit 0", True)],
        )
        self.assertFalse(result.passed)
        self.assertEqual(result.missing, ["APK built"])
        self.assertEqual(result.score, 0.5)

    def test_failing_evidence_blocks_completion(self):
        result = AcceptanceEvaluator().evaluate(
            ["build succeeds"],
            [Evidence("build succeeds", "build", "Gradle failed", False)],
        )
        self.assertFalse(result.passed)
        self.assertEqual(result.failed, ["build succeeds"])


if __name__ == "__main__":
    unittest.main()
