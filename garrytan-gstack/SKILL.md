---
name: garrytan-gstack
description: Ship agent-written code you can trust: review, QA, a destructive-command guard and PRs that carry their own evidence, for Claude Code and other coding agents.
source: https://github.com/garrytan/gstack
license: MIT
stars: 145293
language: TypeScript
topics: agent-skills, ai-agents, claude-code, code-review, codex
saved: 2026-12-22
---

# garrytan/gstack

## Summary
`gstack` is a toolkit designed for coding agents (such as Claude Code and Codex CLI) to ensure agent-written code is reliable before merging. It provides a suite of slash-command roles including `/office-hours` for pushing back on design ideas, `/review` for catching blocking bugs in diffs, `/qa` for real-browser testing, and `/gstack-ship` to run review panels, execute tests, and open evidence-backed PRs. It features a destructive-command guard and self-testing mechanisms.

## When to use
- Reviewing agent-generated code diffs to catch production and blocking bugs.
- Executing automated QA checks and real-browser testing within coding agent workflows.
- Safeguarding against destructive commands before running shell scripts or terminal instructions.
- Shipping pull requests that require automated evidence and verification logs.

## How to use
- **Simulation script:** Run `python3 gstack_ship_sim.py` to test review panel flows and simulated pull-request verification checks within sandbox limits.
- **Agent Integration:** Invoke slash commands within supported environments (e.g., `/review`, `/qa`, `/gstack-ship`) to trigger built-in agent guard rails and review loops.

## Limitations
- Relies on external agent execution context (such as Claude Code or Codex CLI) for full interactive slash-command behavior.
- Destructive-command guard runs within sandbox constraints and should not replace hard infrastructure-level permissions.
- Test coverage and evidence generation depend heavily on the accuracy of underlying test suites and model performance.