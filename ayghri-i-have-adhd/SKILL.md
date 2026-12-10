---
name: ayghri-i-have-adhd
description: A skill to stop your coding agent from burying the answer. ADHD-friendly output.
source: https://github.com/ayghri/i-have-adhd
license: MIT
stars: 65808
language: Python
topics: adhd, claude-, claude-code-plugin, claude-skills, developer-tools, productivity
saved: 2026-12-10
---

# ayghri/i-have-adhd

## Summary
The `ayghri/i-have-adhd` skill enforces concise, action-first, and numbered outputs for coding assistants, eliminating conversational filler, preamble, and postamble ("Hope this helps!").

## When to use
- When configuring coding agents or CLI assistants to provide direct, low-cognitive-load responses.
- When you want to prevent agents from burying the core answer behind paragraphs of analysis and pleasantries.
- For tasks requiring clear, step-by-step instructions and immediate action items.

## How to use
Run the included simulator script to format text or test output structures according to the ADHD-friendly rules:

```bash
python adhd_formatter_sim.py --input "path/to/agent_response.txt"
```

To install or integrate the skill into your coding assistant workflow, reference the repository's `AGENTS.md` or follow the instructions in `INSTALL.md` from the cloned source repository.

## Limitations
- This skill modifies the formatting and tone of the assistant's output rather than changing core logical capabilities.
- Relies on the host assistant adhering to system prompt constraints regarding output structure.