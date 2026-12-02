---
name: builderio-agent-native
description: A framework for building agentic apps
source: https://github.com/BuilderIO/agent-native
license: MIT
stars: 7817
language: TypeScript
topics: agent-framework, agent-native, agentic-ai, agents, ai, ai-agents, framework, generative-ui, mcp, open-source, react, typescript
saved: 2026-12-02
---

# BuilderIO/agent-native

Use this skill when the task involves: agent-framework, agent-native, agentic-ai, agents, ai, ai-agents, framework, generative-ui, mcp, open-source.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
Agent-Native is an open-source TypeScript framework for building agents that pair autonomous work with a purpose-built UI. Define each capability once as an action: the agent uses it as a tool, and the UI calls it from code.

Key architectural concepts include:
- **Shared actions**: Define capabilities once so both the agent (as a tool) and the UI (via code calls) share the same validation, permissions, and implementation.
- **Shared data**: Work done by the agent appears immediately in the UI, and work done in the UI is fully available to the agent.
- **Generative UI & MCP**: Built-in support for interactive React components and Model Context Protocol integrations.

## When to use
- Building full-stack agentic applications in TypeScript that require both autonomous execution and rich, interactive user interfaces.
- Integrating AI agents with Model Context Protocol (MCP) servers or custom tools where state and validation must be shared securely between backend agent runs and frontend UI components.
- Rapidly scaffolding chat-based or workspace-based agent templates using `@agent-native/core`.

## How to use
Run existing integration scripts or scaffold a new project using the framework CLI:

```bash
# Scaffold a new standalone agent app with a chat template
npx --yes @agent-native/core@latest create my-agent --standalone --template chat

# Run existing simulation and test scripts
python3 agent_native_sim.py
```

## Limitations
- Requires TypeScript / React familiarity and Node.js runtime environments.
- Designed specifically for TypeScript-based agent workflows; not directly applicable to Python or other backend-only agent runtimes without integration wrappers.
- Autonomous behaviors and UI components are tightly coupled around the framework's shared action schema.