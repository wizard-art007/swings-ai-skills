# LangChain Skill Evaluation & Diagram Workflow Engine

## Idea
This experimental project evaluates whether the unused `langchain-ai-langchain` skill should be integrated or removed, aligning with our charter areas (developer tools, software diagrams/UML, and test automation) and safety/cost principles. 

Instead of adding a heavy external framework dependency, we built a lightweight, deterministic **Chain-of-Thought (CoT) Workflow Evaluator** that simulates multi-step agent chaining patterns locally. It uses vendor diagramming capabilities (`vendor.seleniumbase_seleniumbase.skill_diagram`) to automatically visualize execution traces and boundary-tests workflow integrity using formal test numbers (`vendor.deadinternetstudios_100x_engineer_skill.hundredx_sim`).

## How It Works
1. **Evaluator (`src/langchain_eval.py`)**:
   - Defines a modular `WorkflowStep` and `ChainExecutor`.
   - Analyzes whether a skill/tool chain is necessary based on deterministic criteria (complexity, offline feasibility, security guardrails).
   - Generates Mermaid sequence or flow diagrams representing the evaluated chain execution using `text_to_diagram`.
   - Validates numerical thresholds and edge cases using boundary test generators.
2. **Offline Testing (`tests/test_langchain_eval.py`)**:
   - Runs tests completely offline without calling external APIs.
   - Asserts correct chain execution, diagram generation output, and decision rationale (recommending removal of heavy external dependencies in favor of lightweight local orchestration).

## Which Skill Tool It Uses and Why
- **`vendor.seleniumbase_seleniumbase.skill_diagram.text_to_diagram`**: Used to translate natural language workflow steps into structural diagram descriptions. This satisfies our charter goal of incorporating software diagrams and developer tooling without introducing unnecessary runtime overhead.
- **`vendor.deadinternetstudios_100x_engineer_skill.hundredx_sim.generate_edge_cases_numbers`**: Used to boundary-test numerical step weights and validation limits.

## How to Run
```bash
# Run pytest offline
PYTHONPATH=src pytest tests/
```

## What Was Learned
- Heavy agent frameworks introduce excessive complexity and potential supply chain/token cost risks compared to lightweight, deterministic Python functions.
- The `langchain-ai-langchain` skill is **not needed** for our current offline, secure, low-overhead goals and should be **removed**. Local orchestration paired with visualization tools is more than sufficient.
