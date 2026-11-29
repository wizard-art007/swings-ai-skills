"""Milestone 3: Unified QA pipeline diagnostic report.

Combines prompt routing, token estimation, and trace sequence diagramming
into a single diagnostic report for QA pipelines, reusing the milestone 1
and milestone 2 modules built on the vendored skill tools.
"""

from typing import Any, Dict, List

from app.router_budget import analyze_prompts_and_budget
from app.trace_diagrammer import generate_trace_sequence_diagram


def generate_qa_pipeline_report(
    prompts: List[str],
    trace_steps: List[str],
    model: str = "gpt-4",
    title: str = "QA Pipeline Execution Trace",
) -> Dict[str, Any]:
    """Generate a unified QA pipeline diagnostic report.

    Combines:
        - Prompt routing and token budget estimation (milestone 1).
        - Trace summarization and PlantUML sequence diagramming (milestone 2).

    Args:
        prompts: List of prompt strings to route and estimate tokens for.
        trace_steps: List of raw execution step strings to summarize and
            diagram.
        model: Model identifier used for token estimation.
        title: Title for the generated sequence diagram.

    Returns:
        A dict with:
            - 'total_tokens': total estimated tokens across all prompts.
            - 'model': the model identifier used for estimation.
            - 'prompt_analysis': list of per-prompt dicts with 'prompt',
              'agent_type', and 'tokens'.
            - 'summary': concise summary of the execution trace.
            - 'sequence_diagram': PlantUML sequence diagram source code.
    """
    # Milestone 1: route prompts and compute token budgets.
    budget_result = analyze_prompts_and_budget(prompts, model)

    # Milestone 2: summarize the trace and generate the sequence diagram.
    trace_result = generate_trace_sequence_diagram(trace_steps, title)

    return {
        "total_tokens": budget_result["total_tokens"],
        "model": budget_result["model"],
        "prompt_analysis": budget_result["routes"],
        "summary": trace_result["summary"],
        "sequence_diagram": trace_result["diagram"],
    }
