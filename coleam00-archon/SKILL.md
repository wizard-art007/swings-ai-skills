---
name: coleam00-archon
description: The first open-source harness builder for AI coding. Make AI coding deterministic and repeatable.
source: https://github.com/coleam00/Archon
license: MIT
stars: 24081
language: TypeScript
topics: ai, automation, bun, claude, cli, coding-assistant, developer-tools, typescript, workflow-engine, yaml
saved: 2026-12-08
---

# coleam00/Archon

## Summary from README
Archon is an open-source harness builder for AI coding designed to make AI-assisted development deterministic and repeatable. By defining software development life cycle (SDLC) processes and custom workflows in YAML, Archon orchestrates AI agents, scripts, and human-in-the-loop decision gates. It ensures that tasks—such as going from an issue to a merged pull request—follow the exact same sequence of steps, checks, and validations every time, featuring built-in governance, event logging, and queue management.

## When to use
- When you need to enforce a deterministic, repeatable workflow for AI coding agents (e.g., plan, implement, review, test, PR).
- When orchestrating multi-step automation pipelines using YAML configuration and TypeScript engines.
- When managing human-in-the-loop decision gates for automated software delivery pipelines.
- When integrating AI agent tasks with local scripts, queues, and persistent event logs.

## How to use
- Ensure the repository is available using the skill framework (`ensure_repo(coleam00-archon)`).
- Run the workflow simulator script to test and evaluate configurations:
  ```bash
  python3 archon_workflow_sim.py
  ```
- Define or modify YAML workflow specifications to govern agent execution, verification steps, and approval gates.
- Execute workflows through the Archon CLI using Bun/TypeScript environments.

## Limitations
- Requires a properly configured TypeScript/Bun runtime environment to execute core orchestration features.
- AI agent outputs inside workflow steps remain dependent on the underlying model's judgment and prompt design.
- Complex workflows require careful management of state, approval queues, and database logging to avoid pipeline stalls.