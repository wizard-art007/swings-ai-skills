# Prelude 9B Open European Model Analysis

An offline script and analysis tool to evaluate inference metrics, prompt routing, and architectural layouts for the Prelude 9B open European language model, integrated with open-source vendor skill tools.

## Features
- **Prompt Routing**: Routes user prompts/queries using `deepset_ai_haystack`'s `route_prompt` tool, extracting category or agent type strings.
- **Token Budget Estimation**: Estimates token consumption for inference requests using `juliusbrussee_caveman`'s `estimate_tokens`.
- **Architectural Diagram Generation**: Generates Mermaid or PlantUML architecture flow diagrams representing the Prelude 9B pipeline using `tt_a1i_archify`.

## Skill Tools Used
- `vendor.deepset_ai_haystack.agent_prompt_router.route_prompt`: Used to categorize and route user queries. Note: returns a dictionary (e.g. `{'agent_type': '...'}` or similar structure depending on version), which our wrapper normalizes cleanly into a string type for analysis workflows.
- `vendor.juliusbrussee_caveman.llm_token_budget_estimator.estimate_tokens`: Used to compute prompt and response token overhead for inference metrics.
- `vendor.tt_a1i_archify.archify_helper.text_to_mermaid`: Used to visualize inference and routing flows as Mermaid diagrams.

## How to Run
```bash
# Run tests offline via pytest
PYTHONPATH=src pytest tests/
```

## What Was Learned
Integrating multiple disparate vendor tools into a cohesive local analyzer for European open-weight models helps streamline offline benchmarking, token budget planning, and visualization generation without external dependencies.
