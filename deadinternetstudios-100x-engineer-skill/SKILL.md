---
name: deadinternetstudios-100x-engineer-skill
description: 100x is a skill by a former Cursor engineer that turns prompts into formally verified, production-ready code
source: https://github.com/DeadInternetStudios/100x-engineer-skill
license: MIT
stars: 6815
language: JavaScript
topics: agent-skill, agent-tools, agentic-engineering, ai-agent-skills, ai-code-review, ai-coding-agent, ai-skills, claude-code-plugins, claude-code-skill, codex-cli, codex-skill, cursor-ai, formal-methods, formal-verification, model-checking, openai-codex, property-based-testing, skill-library, verification, windsurf
saved: 2026-12-14
---

# DeadInternetStudios/100x-engineer-skill

## Summary from README
# 100x ENGINEER SKILL ### No more "almost works" agentic coding
*100x is a skill by a former Cursor engineer that turns prompts into formally verified, production-ready code.* It splits work into small blocks, formally verifies each one, and checks that the blocks integrate correctly.

## When to use
- Tasks requiring rigorous agentic code generation where "almost works" is insufficient.
- Implementing features that benefit from formal methods, property-based testing, and model checking.
- Code review and verification pipelines within developer tools or AI coding agents.

## How to use
Run the simulation and verification harness using the existing Python script:
```bash
python3 hundredx_sim.py
```
Integrate the verification workflow into your agent pipeline to split prompts into verified blocks.

## Limitations
- Requires strict adherence to formal specifications; poorly defined prompts will fail verification checks.
- Computationally heavier than standard code generation due to formal methods and property-based testing overhead.