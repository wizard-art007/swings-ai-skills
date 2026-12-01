# Agent Trace Sequence & Token Auditor

Analyze multi-agent execution traces to generate token cost estimates, step summaries, and PlantUML sequence diagrams for AI system auditing.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. trace_summary_and_tokens: Parse execution messages, summarize agent steps, and estimate LLM token counts.
2. trace_sequence_exporter: Convert step interactions between agents into a structured PlantUML sequence diagram.
3. audit_report_generator: Combine agent trace analysis, token metrics, and sequence diagram markup into a Markdown audit report.

## Skill tools used (copied into src/vendor/, with their licences)

- affaan-m-ecc/agent_memory_summarizer.py (sha256 c64df3cca089f2cd)
- affaan-m-ecc/ecc_agent_harness.py (sha256 17dcf3a7de3e1c07)
- affaan-m-ecc/ecc_diagram.py (sha256 d5f795e3330328d6)
- juliusbrussee-caveman/llm_token_budget_estimator.py (sha256 3af09232471d9182)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
