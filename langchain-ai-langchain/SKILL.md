---
name: langchain-ai-langchain
description: The agent engineering platform.
source: https://github.com/langchain-ai/langchain
license: MIT
stars: 150965
language: Python
topics: agents, ai, ai-agents, anthropic, chatgpt, deepagents, enterprise, framework, gemini, generative-ai, langchain, langgraph, llm, multiagent, open-source, openai, pydantic, python, rag, typescript
saved: 2026-12-20
---

# langchain-ai/langchain

## Summary
LangChain is a framework for building agents and LLM-powered applications. It connects interoperable components and third-party integrations to simplify AI application development and future-proof workflows.

## When to use
- Building LLM-powered applications, chat interfaces, and intelligent agents.
- Orchestrating multi-step prompt chains with various model providers (OpenAI, Anthropic, Gemini).
- Integrating external tools, retrievers, and memory components into language model workflows.

## How to use

### Installation
```bash
uv add langchain
```

### Quickstart Example
```python
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-5.5")
result = model.invoke("Hello, world!")
print(result)
```

## Limitations
- High abstraction layers can occasionally obscure fine-grained control over underlying API payloads.
- Rapid ecosystem evolution (frequent updates across sub-packages like `langchain-core` and `langgraph`) requires careful dependency management.
- Execution depends on external LLM provider availability, rate limits, and latency.