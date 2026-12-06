# AI Agent Context Window Manager & Prompt Router

Route user prompts to agent roles while summarizing execution memory traces and managing LLM token budgets.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. prompt_router: Route incoming user prompts to target agent types and estimate prompt token costs.
2. memory_compressor: Compress agent execution history traces into concise prompt context and evaluate token savings.
3. orchestrator: Integrate prompt routing, trace memory compression, and context budget validation into an execution plan.

## Skill tools used (written by Swings AI, copied into src/vendor/; see NOTICE.md in each folder)

- affaan-m-ecc/agent_memory_summarizer.py (sha256 c64df3cca089f2cd)
- affaan-m-ecc/ecc_agent_harness.py (sha256 17dcf3a7de3e1c07)
- affaan-m-ecc/ecc_diagram.py (sha256 d5f795e3330328d6)
- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- juliusbrussee-caveman/llm_token_budget_estimator.py (sha256 3af09232471d9182)
