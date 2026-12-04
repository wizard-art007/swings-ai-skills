# AI Agent Flaky Execution Diagnostic Router

Analyze multi-step agent logs and test executions to identify flaky failure patterns, route diagnostic prompts, and produce visual sequence analysis reports.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. trace_summarizer_and_router: Summarize multi-step agent execution traces and determine diagnostic agent routing.
2. flaky_pattern_detector: Detect intermittent flaky execution patterns from logs and generate PlantUML sequence diagrams.
3. diagnostic_report_generator: Synthesize execution trace summaries, flaky pattern detections, and diagnostic routing into a formatted report.

## Skill tools used (copied into src/vendor/, with their licences)

- affaan-m-ecc/agent_memory_summarizer.py (sha256 c64df3cca089f2cd)
- affaan-m-ecc/ecc_agent_harness.py (sha256 17dcf3a7de3e1c07)
- affaan-m-ecc/ecc_diagram.py (sha256 d5f795e3330328d6)
- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/flake_hunter.py (sha256 630c9f0c8e094492)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
