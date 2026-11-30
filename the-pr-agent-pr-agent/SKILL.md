---
name: the-pr-agent-pr-agent
description: 🚀 PR Agent: The Original Open-Source PR Reviewer. This project is not the Qodo free tier.
source: https://github.com/The-PR-Agent/pr-agent
license: MIT
stars: 16760
language: Python
topics: ai, anthropic, code-review, coding-assistant, devtools, ollama, openai, pull-request, pull-requests
saved: 2026-11-30
---

# The-PR-Agent/pr-agent

Use this skill when the task involves: ai, anthropic, code-review, coding-assistant, devtools, ollama, openai, pull-request, pull-requests.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
The Original Open-Source PR Reviewer --- This repository contains the open-source PR Agent Project. It is not the Qodo offering for open-source projects. PR-Agent is an open-source, AI-powered code review agent and a community-maintained legacy project of Qodo. It is distinct from Qodo's primary AI code review offering, which provides a feature-rich, context-aware experience. Qodo offers a free version for open-source projects and integrates seamlessly with GitHub, GitLab, Bitbucket, and Azure DevOps for high-quality automated reviews. ## Sponsors PR-Agent is a community-maintained open-source project, with its ongoing development supported by our sponsors. If you'd like to support the project, consider [becoming a sponsor](https://github.com/sponsors/naorpeled). 🥇 Gold Sponsor Free version of Qodo for open-source projects ## Table of Contents - [Getting Started](#getting-started) - [Why Use PR-Agent?](#why-use-pr-agent) - [Features](#features) - [See It in Action](#see-it-in-action) - [How It Works](#how-it-works) - [Data Privacy](#data-privacy) - [Contributing](#contributing) ## Getting Started > [!NOTE] > **Docker Hub namespace migration.** Releases `0.34.2` and later are published under [`pragent/pr-agent`](https://hub.docker.com/r/pragent/pr-agent). Older releases (up to and including `v0.31`) remain available at the legacy [`codiumai/pr-agent`](https://hub.docker.com/r/codiumai/pr-agent) namespace as a frozen archive — no new images are pushed there. Update any [...]

## When to use
- Automated AI code reviews for GitHub, GitLab, Bitbucket, or Azure DevOps pull requests.
- Providing developer assistant workflows via CLI or Docker for code analysis, description generation, and feedback.
- Interfacing with LLM backends (OpenAI, Anthropic, Ollama) to evaluate code changes.

## How to use
Run the existing simulation script to test or execute PR-Agent workflows in the sandbox:
```bash
python pr_agent_sim.py
```
For full integration, configure environment variables for your chosen LLM provider (e.g., `OPENAI_KEY` or `ANTHROPIC_KEY`) and run the tool via its supported CLI or Docker image (`pragent/pr-agent`).

## Limitations
- Requires valid API credentials for supported LLM providers (OpenAI, Anthropic, etc.).
- Performance and review quality depend heavily on the context window and capabilities of the underlying model.
- Operates strictly within sandbox limits and cannot access external private repositories without proper authentication tokens.