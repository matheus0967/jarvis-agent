"""Command-line interface: one-shot mode and an interactive chat."""

from __future__ import annotations

import sys

from .agent import JarvisAgent


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    agent = JarvisAgent()

    if args:
        print(agent.respond(" ".join(args)))
        return 0

    print("Jarvis Agent — type 'help' for commands, 'exit' to quit.")
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message.lower() in {"exit", "quit", "bye"}:
            print("Jarvis: Goodbye!")
            break
        if message:
            print(f"Jarvis: {agent.respond(message)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
