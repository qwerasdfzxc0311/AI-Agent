import unittest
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

    def test_retry_limit(self):
        budget = TaskBudget(max_retries=1)
        budget.consume_retry()
        with self.assertRaises(BudgetExceeded):
            budget.consume_retry()


if __name__ == "__main__":
    unittest.main()
