import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from sandbox_evaluator import SandboxEvaluator

class TestSandboxEvaluator(unittest.TestCase):
    def setUp(self):
        self.evaluator = SandboxEvaluator()

    def test_evaluate_workload_code_execution(self):
        result = self.evaluator.evaluate_workload("Run python code and execute shell command")
        self.assertIn("recommended_sandbox", result)
        self.assertIn("firecracker", result)
        self.assertIn("gvisor", result)

    def test_evaluate_workload_standard(self):
        result = self.evaluator.evaluate_workload("Summarize document and search web")
        self.assertIn("recommended_sandbox", result)
        self.assertEqual(result["recommended_sandbox"], "gVisor")

    def test_simulate_execution(self):
        steps = [
            "Agent initialized session",
            "Agent read input file safely",
            "Agent completed task successfully"
        ]
        simulation = self.evaluator.simulate_execution(steps)
        self.assertIn("trace_summary", simulation)
        self.assertEqual(simulation["step_count"], 3)
        self.assertGreater(simulation["firecracker_overhead"], 0)
        self.assertGreater(simulation["gvisor_overhead"], 0)

if __name__ == "__main__":
    unittest.main()
