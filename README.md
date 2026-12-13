<div align="center">

  <img src="assets/banner.svg" alt="Jarvis Agent" width="100%"/>

  <br/><br/>

  <img src="https://img.shields.io/badge/Python-000000?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/AI_Agent-000000?style=for-the-badge&logo=github&logoColor=white" alt="AI Agent"/>
  <img src="https://img.shields.io/badge/License-MIT-000000?style=for-the-badge" alt="MIT License"/>

</div>

## About

**Jarvis Agent** is a small personal agent written in Python. It understands
natural commands, chooses the right **tool**, and answers — with a calculator,
a task manager, long-term **memory** (notes) and a goal **planner**.

It runs **fully offline with no API key**. The decision layer is a transparent
rule-based router, designed so it can later be replaced by a language model
that reads the same tool descriptions and decides which tool to call.

This project is part of my studies in **Artificial Intelligence at FIAP** and
**Systems Development at ETEC**, and my interest in intelligent agents and
automation.

## Features

- 🧮 **Calculator tool** — safe arithmetic evaluation (no `eval`)
- ✅ **Task manager** — add, list and complete tasks, saved as JSON
- 🧠 **Memory** — save notes and search them later
- 🕐 **Clock tool** — current date and time
- 🗺️ **Planner** — break a goal into concrete next steps
- 💬 **Two modes** — interactive chat or one-shot commands

## Quick Start

```bash
git clone https://github.com/matheus0967/jarvis-agent.git
cd jarvis-agent
pip install -e .
jarvis-agent
```

Or run it without installing:

```bash
PYTHONPATH=src python -m jarvis_agent
```

## Usage

Interactive mode:

```text
Jarvis Agent — type 'help' for commands, 'exit' to quit.
You: add task study Python
Jarvis: Added task 1: study Python
You: calculate 15 * (3 + 2)
Jarvis: 15 * (3 + 2) = 75
You: remember that my exam is on Friday
Jarvis: Saved to memory: my exam is on Friday
You: what did I note about exam?
Jarvis: - my exam is on Friday
You: plan: learn machine learning
Jarvis: Plan for: learn machine learning
1. Define what success looks like for: learn machine learning
...
```

One-shot mode:

```bash
jarvis-agent "what is 6 * 7?"
# 6 * 7 = 42
```

## How It Works

```mermaid
flowchart LR
    U[User message] --> R{Router}
    R --> C[Calculator tool]
    R --> T[Task manager]
    R --> M[Memory / notes]
    R --> K[Clock tool]
    R --> P[Planner]
    C --> A[Answer]
    T --> A
    M --> A
    K --> A
    P --> A
```

Each tool is a small class with a `name`, a `description` and a `run` method —
the same shape agent frameworks expose to a language model. That makes the
next step (an LLM deciding which tool to call) a focused change in
`agent.py`, not a rewrite.

## Project Structure

```text
jarvis-agent/
├── assets/
│   └── banner.svg
├── src/
│   └── jarvis_agent/
│       ├── __init__.py
│       ├── __main__.py
│       ├── agent.py      # router + planner
│       ├── cli.py        # interactive and one-shot CLI
│       └── tools.py      # calculator, tasks, notes, clock
├── tests/
│   └── test_agent.py
├── LICENSE
├── pyproject.toml
└── README.md
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] LLM router (OpenAI / local models) with tool calling
- [ ] n8n webhook tool — trigger automations from chat
- [ ] English-practice mode with corrections
- [ ] Voice input and output
- [ ] Web interface

## Author

**Matheus Garcia** — Artificial Intelligence student at FIAP, Systems
Development student at ETEC.

[GitHub](https://github.com/matheus0967) ·
[LinkedIn](https://www.linkedin.com/in/matheus-garcia-alves-08b553405/)

## License

MIT — see [LICENSE](LICENSE).
