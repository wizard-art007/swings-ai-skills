---
name: graphify-labs-graphify
description: Turn any codebase, with its docs, SQL schemas, configs, and PDFs, into a queryable knowledge graph. A /graphify skill for Claude Code, Cursor, Codex, and Gemini CLI: local deterministic AST parsing, e
source: https://github.com/Graphify-Labs/graphify
license: Apache-2.0
stars: 167674
language: Python
topics: ai-agents, antigravity, ast, claude-code, code-analysis, code-search, codex, cursor, developer-tools, gemini, graphify, graphrag, knowledge-graph, leiden, llm, mcp, openclaw, rag, skills, tree-sitter
saved: 2027-01-01
---

# Graphify-Labs/graphify

## Summary from README
Graphify turns codebases, documentation, SQL schemas, configs, and binary assets into a queryable knowledge graph. It provides local deterministic AST parsing via tree-sitter for code, and semantic passes for docs and media, maintaining an always-on graph across the SDLC to replace traditional file grepping with graph traversal and explicit/inferred edge tracking.

## When to use
- Mapping and querying complex codebases across multiple languages and files without relying on vector embeddings.
- Tracing explicit (`EXTRACTED`) and inferred (`INFERRED`) dependencies between code components, docs, schemas, and configurations.
- Providing consistent context for AI coding assistants (Claude Code, Cursor, Codex, Gemini CLI) across sessions.
- Analyzing repository structures using local deterministic AST parsers.

## How to use
- Clone or ensure the repository source is available via `ensure_repo(skill)`.
- Run simulations or verify integration using the provided script:
  ```bash
  python graphify_sim.py
  ```
- Execute graph generation and query commands within supported assistant environments or CLI interfaces per project configuration.

## Limitations
- Semantic passes for non-code assets (PDFs, images, videos, docs) require assistant model capabilities or configured API keys.
- Graph generation performance scales with repository size and complexity during AST parsing and graph traversal operations.