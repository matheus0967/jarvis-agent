"""Small, safe tools that the agent can call.

Every tool is a plain Python class with a ``name``, a ``description`` and a
``run`` method. That shape is deliberate: it mirrors how real agent
frameworks expose tools to a language model, so swapping the rule-based
router in :mod:`jarvis_agent.agent` for an LLM later is a small change.
"""

from __future__ import annotations

import ast
import json
import math
import operator
from datetime import datetime
from pathlib import Path


class Tool:
    name = "tool"
    description = ""

    def run(self, argument: str) -> str:  # pragma: no cover - interface
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Calculator
# ---------------------------------------------------------------------------

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _evaluate(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        if isinstance(node.value, bool):  # bool is an int subclass; reject True/False
            raise ValueError("unsupported expression")
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError("unsupported expression")


class CalculatorTool(Tool):
    name = "calculator"
    description = "Evaluate an arithmetic expression, e.g. 'calculate 15 * (3 + 2)'."

    def run(self, argument: str) -> str:
        expression = argument.strip().replace("^", "**").replace(",", ".")
        if not expression:
            return "Give me an expression, for example: calculate 15 * (3 + 2)"
        try:
            result = _evaluate(ast.parse(expression, mode="eval"))
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
            return f"I could not calculate '{argument.strip()}'."
        # Reject non-real results too: (-1) ** 0.5 is complex, and
        # math.isfinite(complex) raises TypeError instead of answering.
        if isinstance(result, complex) or not math.isfinite(result):
            return f"I could not calculate '{argument.strip()}'."
        if result == int(result):
            result = int(result)
        return f"{expression} = {result}"


# ---------------------------------------------------------------------------
# To-do list
# ---------------------------------------------------------------------------

class TodoTool(Tool):
    name = "todo"
    description = "Add, list and complete tasks. Tasks are saved as JSON."

    def __init__(self, storage_path: Path | None = None) -> None:
        self.storage_path = storage_path or Path.home() / ".jarvis-agent" / "todos.json"

    def _load(self) -> list[dict]:
        if not self.storage_path.exists():
            return []
        try:
            data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
        # Valid JSON with the wrong shape (hand-edited file, older version)
        # used to crash list/add/complete; keep only well-formed tasks.
        if not isinstance(data, list):
            return []
        return [
            {"title": task["title"], "done": bool(task.get("done", False))}
            for task in data
            if isinstance(task, dict) and isinstance(task.get("title"), str)
        ]

    def _save(self, tasks: list[dict]) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def add(self, title: str) -> str:
        title = title.strip()
        if not title:
            return "What task should I add? Example: add task study Python"
        tasks = self._load()
        tasks.append({"title": title, "done": False})
        self._save(tasks)
        return f"Added task {len(tasks)}: {title}"

    def list(self) -> str:
        tasks = self._load()
        if not tasks:
            return "Your task list is empty. Add one with: add task study Python"
        lines = [
            f"{index}. [{'x' if task['done'] else ' '}] {task['title']}"
            for index, task in enumerate(tasks, start=1)
        ]
        return "\n".join(lines)

    def complete(self, argument: str) -> str:
        tasks = self._load()
        try:
            number = int(argument.strip())
        except ValueError:
            return "Tell me the task number, for example: complete task 1"
        # Validate the range explicitly: number 0 used to become index -1
        # and silently complete the LAST task instead of failing.
        if not 1 <= number <= len(tasks):
            return "Tell me the task number, for example: complete task 1"
        index = number - 1
        tasks[index]["done"] = True
        self._save(tasks)
        return f"Done: {tasks[index]['title']}"

    def run(self, argument: str) -> str:
        return self.list()


# ---------------------------------------------------------------------------
# Notes / memory
# ---------------------------------------------------------------------------

class NotesTool(Tool):
    name = "notes"
    description = "Save short notes and search them later."

    def __init__(self, storage_path: Path | None = None) -> None:
        self.storage_path = storage_path or Path.home() / ".jarvis-agent" / "notes.json"

    def _load(self) -> list[str]:
        if not self.storage_path.exists():
            return []
        try:
            data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
        if not isinstance(data, list):
            return []
        return [note for note in data if isinstance(note, str)]

    def _save(self, notes: list[str]) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def remember(self, note: str) -> str:
        note = note.strip()
        if not note:
            return "What should I remember? Example: remember that my exam is on Friday"
        notes = self._load()
        notes.append(note)
        self._save(notes)
        return f"Saved to memory: {note}"

    def search(self, query: str) -> str:
        query = query.strip().lower()
        notes = self._load()
        matches = [note for note in notes if query in note.lower()] if query else notes
        if not matches:
            return "I found no notes about that."
        return "\n".join(f"- {note}" for note in matches)

    def run(self, argument: str) -> str:
        return self.search(argument)


# ---------------------------------------------------------------------------
# Clock
# ---------------------------------------------------------------------------

class ClockTool(Tool):
    name = "clock"
    description = "Tell the current date and time."

    def run(self, argument: str = "") -> str:
        now = datetime.now()
        return now.strftime("It is %H:%M on %A, %d %B %Y.")
