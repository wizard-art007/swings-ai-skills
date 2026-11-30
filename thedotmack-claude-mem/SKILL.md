---
name: thedotmack-claude-mem
description: Persistent Context Across Sessions for Every Agent –  Captures everything your agent does during sessions, compresses it with AI, and injects relevant context back into future sessions. Works with Cla
source: https://github.com/thedotmack/claude-mem
license: Apache-2.0
stars: 120668
language: TypeScript
topics: ai, ai-agents, ai-memory, anthropic, artificial-intelligence, chromadb, claude, claude-agent-sdk, claude-agents, claude-code, claude-code-plugin, claude-skills, embeddings, long-term-memory, mem0, memory-engine, openmemory, rag, sqlite, supermemory
saved: 2026-11-30
---

# thedotmack/claude-mem

## Summary from README
Your coding agent forgets everything between sessions. Claude-Mem remembers for it. It runs a second agent beside your primary agent that takes notes while it works. The next session starts with a short index of what matters, and pulls in the details only when it needs them. Works with Claude Code, Codex, Cursor, OpenCode, and many other agents.

## When to use
Use this skill when the task involves:
- Maintaining persistent context across multiple development sessions for AI coding agents.
- Setting up long-term memory, retrieval-augmented generation (RAG), and embeddings for agent state.
- Integrating memory tools with Claude Code, Cursor, or other supported AI developer tools.
- Managing local SQLite or ChromaDB vector stores for agent note-taking and historical tracking.

## How to use
To initialize or interact with the Claude-Mem system, use the available installation and simulation tools:

1. **Installation:**
   If running in an automated context or interactive terminal setup:
   ```bash
   npx claude-mem install --setup browser
   ```
   For unattended terminals, the installer skips interactive prompts automatically.

2. **Simulation / Verification:**
   Run the existing simulation script to test memory capture and retrieval integration:
   ```bash
   python3 claude_mem_sim.py
   ```

## Limitations
- Relies on external embeddings and local database storage (SQLite/ChromaDB), which must be properly configured within free/local resource limits.
- While automatic session recording is natively supported for agents like Claude Code and Cursor, other supported tools (such as Copilot CLI, Goose, Roo Code, Warp, and Zed) can search memory but do not automatically record session activity without additional configuration.
- Generated context and summaries depend on underlying AI model outputs and require adherence to sandbox safety and data guard rails.