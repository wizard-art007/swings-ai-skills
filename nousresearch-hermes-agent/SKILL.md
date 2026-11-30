---
name: nousresearch-hermes-agent
description: The agent that grows with you
source: https://github.com/NousResearch/hermes-agent
license: MIT
stars: 267019
language: Python
topics: ai, ai-agent, ai-agents, anthropic, chatgpt, claude, claude-code, codex, hermes, hermes-agent, llm, nous-research, openai
saved: 2026-11-30
---

# NousResearch/hermes-agent

Use this skill when the task involves: ai, ai-agent, ai-agents, anthropic, chatgpt, claude, claude-code, codex, hermes, hermes-agent.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
# Hermes Agent ☤ Hermes Agent | Hermes Desktop **The self-improving AI agent built by [Nous Research](https://nousresearch.com).** It's the only agent with a built-in learning loop — it creates skills from experience, improves them during use, nudges itself to persist knowledge, searches its own past conversations, and builds a deepening model of who you are across sessions. Run it on a $5 VPS, a GPU cluster, or serverless infrastructure that costs nearly nothing when idle. It's not tied to your laptop — talk to it from Telegram while it works on a cloud VM. Use any model you want — [Nous Portal](https://portal.nousresearch.com), OpenRouter, OpenAI, your own endpoint, and [many others](https://hermes-agent.nousresearch.com/docs/integrations/providers). Switch with `hermes model` — no code changes, no lock-in. A real terminal interfaceFull TUI with multiline editing, slash-command autocomplete, conversation history, interrupt-and-redirect, and streaming tool output. Lives where you doTelegram, Discord, Slack, WhatsApp, Signal, and CLI — all from a single gateway process. Voice memo transcription, cross-platform conversation continuity. A closed learning loopAgent-curated memory with periodic nudges. Autonomous skill creation after complex tasks. Skills self-improve during use. FTS5 session search with LLM summarization for cross-session recall. Honcho dialectic user modeling. Compatible with the agentskills.io open standard. Scheduled automationsBuilt-in cron scheduler [...]

## When to use
- Building, configuring, or extending autonomous AI agents with self-improving learning loops.
- Integrating multi-platform chat gateways (Telegram, Discord, Slack, WhatsApp, Signal) with LLM backends.
- Managing agent memory, skill creation, cron-scheduled automations, and cross-session FTS5 search.
- Running agent simulations or validating agent behavior via existing scripts like `hermes_agent_sim.py`.

## How to use
- Ensure the repository is available in your workspace using the standard loader: `ensure_repo("nousresearch-hermes-agent")`.
- Execute the simulation script to test agent interaction loops:
  ```bash
  python hermes_agent_sim.py
  ```
- Configure model providers and switches via CLI commands according to the project's gateway and integration documentation.

## Limitations
- Requires proper API keys and provider endpoints configured in the environment to execute model inferences.
- Autonomous skill creation and memory persistence depend on reliable storage backends and correct sandbox permissions.
- Multi-platform gateway integrations require active webhook/bot token configurations for external services (e.g., Telegram, Discord).