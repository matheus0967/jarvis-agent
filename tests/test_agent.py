import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jarvis_agent import JarvisAgent
from jarvis_agent.tools import CalculatorTool, NotesTool, TodoTool


class CalculatorTest(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(CalculatorTool().run("15 * (3 + 2)"), "15 * (3 + 2) = 75")

    def test_rejects_code(self):
        self.assertIn("could not calculate", CalculatorTool().run("__import__('os')"))

    def test_overflow_does_not_crash(self):
        # 1e308 * 10 is inf; int(inf) used to raise OverflowError.
        self.assertIn("could not calculate", CalculatorTool().run("1e308 * 10"))
        self.assertIn("could not calculate", CalculatorTool().run("10 ** 400"))

    def test_complex_result_does_not_crash(self):
        # (-1) ** 0.5 is complex; math.isfinite(complex) raised TypeError.
        self.assertIn("could not calculate", CalculatorTool().run("(-1) ** 0.5"))
        self.assertIn("could not calculate", CalculatorTool().run("(-8) ** (1/3)"))

    def test_division_by_zero(self):
        self.assertIn("could not calculate", CalculatorTool().run("1 / 0"))


class TodoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.todo = TodoTool(storage_path=Path(self.tmp.name) / "todos.json")
        self.todo.add("first")
        self.todo.add("second")

    def tearDown(self):
        self.tmp.cleanup()

    def test_complete_zero_does_not_complete_last_task(self):
        # Regression: "complete task 0" became index -1 and completed
        # the last task instead of reporting an invalid number.
        self.assertIn("task number", self.todo.complete("0"))
        self.assertNotIn("[x]", self.todo.list())

    def test_complete_out_of_range(self):
        self.assertIn("task number", self.todo.complete("3"))
        self.assertIn("task number", self.todo.complete("-1"))
        self.assertNotIn("[x]", self.todo.list())


class CorruptStorageTest(unittest.TestCase):
    """Valid JSON with the wrong shape must not crash the tools."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_todo_wrong_shape_json(self):
        for content in ('{"a": 1}', '"hello"', '["x"]', "[{}]", "42"):
            path = self.dir / "todos.json"
            path.write_text(content, encoding="utf-8")
            todo = TodoTool(storage_path=path)
            self.assertIn("empty", todo.list(), content)
            self.assertIn("Added task 1", todo.add("new"), content)
            self.assertIn("Done: new", todo.complete("1"), content)

    def test_todo_keeps_well_formed_tasks(self):
        path = self.dir / "todos.json"
        path.write_text('[{"title": "keep", "done": true}, {"bad": 1}, "x"]',
                        encoding="utf-8")
        self.assertEqual(TodoTool(storage_path=path).list(), "1. [x] keep")

    def test_notes_wrong_shape_json(self):
        for content in ('{"a": 1}', '"hello"', "[{}]", "42"):
            path = self.dir / "notes.json"
            path.write_text(content, encoding="utf-8")
            notes = NotesTool(storage_path=path)
            self.assertIn("no notes", notes.search("x"), content)
            self.assertIn("Saved", notes.remember("hi"), content)
            self.assertIn("hi", notes.search("hi"), content)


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
