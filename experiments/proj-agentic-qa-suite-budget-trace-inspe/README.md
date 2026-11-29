# Agentic QA Suite Budget & Trace Inspector

Analyze AI agent prompts to estimate token budgets and summarize execution traces into PlantUML sequence diagrams for QA pipelines.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. prompt_router_estimator: Route incoming prompts to targeted agent types and calculate token budgets per prompt and batch total.
2. trace_summarizer_diagram: Summarize raw execution steps into a concise summary and generate a PlantUML sequence diagram.
3. agent_qa_pipeline_report: Combine prompt routing, token estimation, and trace sequence diagramming into a unified QA pipeline diagnostic report.

## Skill tools used (copied into src/vendor/, with their licences)

- affaan-m-ecc/agent_memory_summarizer.py (sha256 c64df3cca089f2cd)
- affaan-m-ecc/ecc_agent_harness.py (sha256 17dcf3a7de3e1c07)
- affaan-m-ecc/ecc_diagram.py (sha256 d5f795e3330328d6)
- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- juliusbrussee-caveman/llm_token_budget_estimator.py (sha256 3af09232471d9182)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
