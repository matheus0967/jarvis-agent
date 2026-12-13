import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jarvis_agent import JarvisAgent
from jarvis_agent.tools import CalculatorTool


class CalculatorTest(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(CalculatorTool().run("15 * (3 + 2)"), "15 * (3 + 2) = 75")

    def test_rejects_code(self):
        self.assertIn("could not calculate", CalculatorTool().run("__import__('os')"))


class AgentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.agent = JarvisAgent(data_dir=Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_tasks_flow(self):
        self.assertIn("Added task 1", self.agent.respond("add task study Python"))
        self.assertIn("study Python", self.agent.respond("list tasks"))
        self.assertIn("Done: study Python", self.agent.respond("complete task 1"))

    def test_memory_flow(self):
        self.agent.respond("remember that my exam is on Friday")
        self.assertIn("exam is on Friday", self.agent.respond("what did I note about exam?"))

    def test_calculate_question(self):
        self.assertEqual(self.agent.respond("what is 6 * 7?"), "6 * 7 = 42")

    def test_plan(self):
        self.assertIn("Plan for: learn machine learning", self.agent.respond("plan: learn machine learning"))

    def test_help(self):
        self.assertIn("calculate", self.agent.respond("help"))


if __name__ == "__main__":
    unittest.main()
