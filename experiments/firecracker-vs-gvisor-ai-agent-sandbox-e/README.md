# Firecracker vs GVisor AI Agent Sandbox Evaluator

A lightweight Python experimental project that simulates and compares security boundaries, isolation overhead metrics, and execution tradeoffs between Firecracker (microVM-based) and gVisor (kernel-intercept/sandbox-based) architectures for running untrusted AI agent code.

## Idea & Background
AI agents frequently need to execute arbitrary, generated code or interact with external environments. Choosing the right sandbox architecture is critical:
- **Firecracker**: Provides hardware-level virtualization via KVM microVMs, offering robust isolation and dedicated kernels, but with higher startup latency and memory overhead.
- **gVisor**: Provides user-space kernel interception (Sentry), offering fast startup and lower resource footprint, but with a shared host kernel attack surface.

This tool models these metrics based on incoming agent workloads and execution trace summaries.

## Vendor Skill Integration
This project imports and uses:
1. `from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt` - Routes agent prompt workloads to determine execution categories (returns a dictionary containing routing details).
2. `from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace` - Summarizes agent execution steps (expects a list of dictionaries with step keys).

## How to Run
Run tests using pytest:
```bash
PYTHONPATH=src pytest tests/
```

## What Was Learned
- Vendor tools have specific return contracts (e.g., `route_prompt` returns a dictionary, and `summarize_trace` expects trace items as dictionaries with `"step"` keys). Properly adapting inputs and handling return types ensures robust integration without modifying vendor code.
```
