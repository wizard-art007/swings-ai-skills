---
name: lsdefine-genericagent
description: Self-evolving agent: grows skill tree from 3.3K-line seed, achieving full system control with 6x less token consumption
source: https://github.com/lsdefine/GenericAgent
license: MIT
stars: 14574
language: Python
topics: ai-agent, automation, autonomous-agent, browser-automation, claude, computer-control, desktop-automation, gemini, lightweight, llm-agent, memory-system, python, self-evolving, skill-tree, task-automation
saved: 2026-12-16
---

# lsdefine/GenericAgent

## Summary from README
**GenericAgent** is a minimal, self-evolving autonomous agent framework built on ~3K lines of seed code, 9 atomic tools, and a ~100-line agent loop. It grants LLMs system-level control over local computers, browsers, terminals, filesystems, and mobile devices (via ADB), crystallizing successful execution paths into reusable skills.

## When to use
Use this skill when the task involves:
- AI agent and autonomous task automation
- Browser, desktop, or terminal automation
- Self-evolving agent workflows and dynamic skill tree generation
- System-level control and multi-modal computer use (screen vision, keyboard/mouse input)

## How to use
Run the existing simulation and integration tests via the provided script in the sandbox environment:

```bash
python genericagent_sim.py
```

To inspect or clone the source repository on demand:
```python
# Within the python runtime or sandbox script:
from core.repo import ensure_repo
ensure_repo("lsdefine-genericagent")
```

## Limitations
- Operates strictly within sandboxed limits; desktop, browser, and ADB controls require appropriate environment stubs or container permissions.
- Relies on underlying LLM capabilities for decision-making within the ~100-line agent loop.
- Self-evolving skill trees must be verified against predefined acceptance criteria to maintain safety and output quality.