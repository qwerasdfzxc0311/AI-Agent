import unittest
from unittest.mock import patch
from agent.runtime.budgets import BudgetExceeded, TaskBudget


class BudgetTests(unittest.TestCase):
    def test_step_limit(self):
        budget = TaskBudget(max_steps=1)
        budget.consume_step()
        with self.assertRaises(BudgetExceeded):
            budget.consume_step()

    def test_output_limit(self):
        budget = TaskBudget(max_output_chars=3)
        budget.consume_output("abc")
        with self.assertRaises(BudgetExceeded):
            budget.consume_output("d")

    def test_owner_budget_can_be_configured_from_environment(self):
        with patch.dict("os.environ", {"AGENT_MAX_STEPS": "300", "AGENT_MAX_WALL_SECONDS": "10000", "AGENT_MAX_OUTPUT_CHARS": "800000", "AGENT_MAX_RETRIES": "12"}):
            budget = TaskBudget.from_env()
        self.assertEqual(budget.max_steps, 300)
        self.assertEqual(budget.max_wall_seconds, 10000)
        self.assertEqual(budget.max_output_chars, 800000)
        self.assertEqual(budget.max_retries, 12)

    def test_retry_limit(self):
        budget = TaskBudget(max_retries=1)
        budget.consume_retry()
        with self.assertRaises(BudgetExceeded):
            budget.consume_retry()


if __name__ == "__main__":
    unittest.main()
