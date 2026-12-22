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

Use this skill when the task involves: agent-skills, ai-agents, claude-code, code-review, codex.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
# gstack **gstack: ship agent-written code you can trust.** Review that catches blocking bugs, a guard that catches destructive commands, and a PR that carries its own evidence. gstack tests itself in public against the same model running without it, and deletes the skills that lose. Inside Claude Code, Codex CLI (`$` mentions), and other coding agents, gstack gives you slash-command roles: `/office-hours` pushes back on your idea, `/review` catches production bugs in your diff, `/qa` tests in a real browser, and `/gstack-ship` runs the review panel, tests, and opens the PR. Start on any local diff with `/review`, or run `/gstack-ship` when ready to open a PR. Free and MIT-licensed, built by [Garry Tan](https://x.com/garrytan), President & CEO of [Y Combinator](https://www.ycombinator.com/), for daily use. **Read next:** [Every eval, wins and losses](https://github.com/garrytan/gstack-evals) · [Four-week factory audit (4,552 PRs)](docs/research/2026-12-four-week-factory-audit.md) · [How one person's agent crews merged 197 PRs in 14 days, and what that number hides](capy/README.md) · [Why gstack](docs/why-gstack.md) ## Measured - **`/gstack-ship` review panel caught 78.9% of planted bugs vs 42.2% for one plain read on Claude Opus 5.5 (Nov 23, 2026).** Across 30 real gstack PRs with planted bugs (3 trials each, 90 per arm), the `/gstack-ship` first-pass review panel caught 71 of 90 (78.9%) on Claude Opus 5.5 against 38 of 90 (42.2%) for one plain review prompt (+36.7 [...]
