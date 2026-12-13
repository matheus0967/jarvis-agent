"""The agent core: understand a message, choose a tool, answer.

Version 1 uses a transparent rule-based router so the project runs offline
with no API key. The router is the only part that needs to change to plug in
a language model: an LLM would read the same tool descriptions and decide
which tool to call.
"""

from __future__ import annotations

import re
from pathlib import Path

from .tools import CalculatorTool, ClockTool, NotesTool, TodoTool

HELP_TEXT = """I am Jarvis, your personal agent. Try one of these:

  calculate 15 * (3 + 2)        Use the calculator tool
  add task study Python         Save a task
  list tasks                    Show your tasks
  complete task 1               Mark a task as done
  remember that my exam is Friday
  what did I note about exam?   Search your memory
  what time is it?              Ask the clock tool
  plan: learn machine learning  Break a goal into steps
  help                          Show this message"""


class JarvisAgent:
    """A small tool-using agent with memory, tasks and a planner."""

    def __init__(self, data_dir: Path | None = None) -> None:
        base = data_dir or Path.home() / ".jarvis-agent"
        self.calculator = CalculatorTool()
        self.clock = ClockTool()
        self.todos = TodoTool(base / "todos.json")
        self.notes = NotesTool(base / "notes.json")
        self.tools = [self.calculator, self.todos, self.notes, self.clock]
        self.history: list[tuple[str, str]] = []

    # -- planner ---------------------------------------------------------
    def plan(self, goal: str) -> str:
        goal = goal.strip()
        if not goal:
            return "Give me a goal, for example: plan: learn machine learning"
        steps = [
            f"Define what success looks like for: {goal}",
            "Break it into small tasks you can finish in one sitting",
            "Add the first task with: add task <your first step>",
            "Work in focused blocks and review your progress weekly",
            "Save what you learn with: remember that <lesson>",
        ]
        lines = [f"Plan for: {goal}"]
        lines += [f"{index}. {step}" for index, step in enumerate(steps, start=1)]
        return "\n".join(lines)

    # -- router ----------------------------------------------------------
    def respond(self, message: str) -> str:
        text = message.strip()
        lowered = text.lower()
        reply = self._route(text, lowered)
        self.history.append((text, reply))
        return reply

    def _route(self, text: str, lowered: str) -> str:
        if lowered in {"help", "?", "commands"}:
            return HELP_TEXT

        if lowered.startswith(("calculate ", "calc ", "compute ")):
            return self.calculator.run(text.split(" ", 1)[1])

        match = re.fullmatch(r"what is ([\d\s\.\+\-\*/%\(\)\^]+)\??", lowered)
        if match:
            return self.calculator.run(match.group(1))

        match = re.match(r"(?:add task|new task|todo)\s+(.+)$", text, flags=re.IGNORECASE)
        if match:
            return self.todos.add(match.group(1))

        if lowered in {"list tasks", "show tasks", "my tasks", "tasks"}:
            return self.todos.list()

        if lowered.startswith(("complete task ", "finish task ", "done task ")):
            return self.todos.complete(text.rsplit(" ", 1)[-1])

        if lowered.startswith(("remember that ", "remember ", "note that ", "save note ")):
            note = re.sub(r"^(remember that|remember|note that|save note)\s+", "", text, flags=re.IGNORECASE)
            return self.notes.remember(note)

        match = re.match(r"what did i note about (.+?)\??$", lowered)
        if match:
            return self.notes.search(match.group(1))

        if lowered in {"show notes", "my notes", "list notes"}:
            return self.notes.search("")

        if "what time" in lowered or lowered in {"time", "date", "today"}:
            return self.clock.run()

        if lowered.startswith("plan:"):
            return self.plan(text.split(":", 1)[1])

        if lowered.startswith(("hello", "hi", "hey")):
            return "Hello! I am Jarvis. Type 'help' to see what I can do."

        return (
            "I don't know how to do that yet. I can calculate, manage tasks, "
            "remember notes, tell the time and plan goals. Type 'help' for examples."
        )
