# Autonomous SDLC Agent Workflow & Token Budget Planner

Orchestrate multi-stage software delivery workflows while enforcing token budgets and summarizing agent activity.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Stage Token Budget Guard: Calculate per-stage prompt token usage and verify that workflow definitions respect token budget constraints.
2. Archon SDLC Orchestrator: Drive multi-stage SDLC workflows using Archon workflow simulation while guarding against token overruns.
3. Workflow Trace Summarizer and Auditor: Generate an audit report of workflow progress and memory traces using ECC trace summarization.

## Skill tools used (written by Swings AI, copied into src/vendor/; see NOTICE.md in each folder)

- affaan-m-ecc/agent_memory_summarizer.py (sha256 c64df3cca089f2cd)
- affaan-m-ecc/ecc_agent_harness.py (sha256 17dcf3a7de3e1c07)
- affaan-m-ecc/ecc_diagram.py (sha256 d5f795e3330328d6)
- coleam00-archon/archon_workflow_sim.py (sha256 289cbe9e14dffe3a)
- juliusbrussee-caveman/llm_token_budget_estimator.py (sha256 3af09232471d9182)
