# Pipeline Diff to C4 Architecture & Sequence Doc Kit

Automate the generation of C4 architecture and sequence diagrams from git diffs to document deployment pipeline changes.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. M1: Diff to Architecture Spec: Parse a git diff and extract a structured description of the changed components for C4 generation.
2. M2: C4 Diagram Generation: Generate a C4-PlantUML diagram source from the extracted architecture description.
3. M3: Sequence Diagram Generation: Generate a PlantUML sequence diagram from the interaction details in the diff.
4. M4: Documentation Kit Assembly: Combine diff parsing, C4 generation, and sequence generation into a single documentation kit output.

## Skill tools used (copied into src/vendor/, with their licences)

- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/flake_hunter.py (sha256 630c9f0c8e094492)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- plantuml-stdlib-c4-plantuml/c4_generator.py (sha256 f980d90801b26253)
- plantuml-stdlib-c4-plantuml/c4_plantuml_generator.py (sha256 86e56c8a10c024da)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
