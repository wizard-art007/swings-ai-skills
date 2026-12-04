# Pipeline Diff & Sequence Trace Auditor

Automate the generation of deployment impact documentation by mapping code changes to process flows and visualizing the resulting execution sequences.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Diff-to-Process Mapper: Parse a git diff and map changed files to a BPMN process description.
2. BPMN Generation: Generate valid BPMN 2.0 XML from the mapped process description.
3. Sequence Trace Generator: Generate a PlantUML sequence diagram representing the execution flow of the deployment steps.
4. Documentation Kit Builder: Combine diff parsing, BPMN generation, and sequence tracing into a single documentation kit output.

## Skill tools used (copied into src/vendor/, with their licences)

- agents365-ai-drawio-skill/bpmn_generator.py (sha256 54a58aeb42e2bdd1)
- agents365-ai-drawio-skill/diagram_helper.py (sha256 29c4ff502e9c4e7f)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/flake_hunter.py (sha256 630c9f0c8e094492)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
