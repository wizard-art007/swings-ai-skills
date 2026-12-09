"""Archon SDLC Orchestrator.

Drives multi-stage SDLC workflows using the Archon workflow simulation while
guarding against token overruns.

The orchestrator:
  1. Estimates the token cost of the task specification (title + description)
     and aborts early with ``budget_exceeded`` if it already exceeds the budget.
  2. Builds an Archon SDLC workflow from the provided LLM function.
  3. Runs each requested stage, accumulating a step trace.
  4. Returns a structured result with status, per-stage outputs and the trace.

Only standard library plus the vendored skill tools are used. No network,
subprocess, eval or exec.
"""

from typing import Any, Callable, Dict, List, Optional

from vendor.coleam00_archon.archon_workflow_sim import create_sdlc_workflow
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def _extract_token_count(res: Any) -> int:
    """Safely extract an integer token count from an estimate_tokens response."""
    if isinstance(res, (int, float)):
        return int(res)
    if isinstance(res, dict):
        for key in (
            "total_tokens",
            "tokens",
            "token_count",
            "prompt_tokens",
            "estimated_tokens",
        ):
            if key in res and isinstance(res[key], (int, float)):
                return int(res[key])
    return 0


def _estimate_tokens_for_text(text: str, model: str) -> int:
    """Estimate the token count for a single text prompt.

    Tries the vendored estimator first (both as a chat message and as a raw
    string) and falls back to a conservative word-count heuristic so that the
    guard never under-reports a large prompt.
    """
    if not isinstance(text, str):
        text = "" if text is None else str(text)

    if text.strip():
        # Preferred: wrap in a chat message structure.
        try:
            msgs = [{"role": "user", "content": text}]
            tokens = _extract_token_count(estimate_tokens(msgs, model=model))
            if tokens > 0:
                return tokens
        except Exception:
            pass

        # Fallback: pass the raw string.
        try:
            tokens = _extract_token_count(estimate_tokens(text, model=model))
            if tokens > 0:
                return tokens
        except Exception:
            pass

    # Defensive heuristic: ~4 chars per token, but never below word count.
    if text.strip():
        char_estimate = max(1, len(text) // 4)
        word_estimate = len(text.strip().split())
        return max(char_estimate, word_estimate)

    return 0


def _build_stage_prompt(task_spec: Dict[str, Any], stage: str, context: str) -> str:
    """Build a deterministic prompt for a single SDLC stage."""
    title = str(task_spec.get("title", "") or "")
    description = str(task_spec.get("description", "") or "")
    parts = [
        f"Stage: {stage}",
        f"Task: {title}",
        f"Description: {description}",
    ]
    if context:
        parts.append(f"Context: {context}")
    return "\n".join(parts)


def _safe_llm_call(llm_fn: Callable[[str], str], prompt: str) -> str:
    """Invoke the LLM function defensively, returning a string result."""
    try:
        result = llm_fn(prompt)
    except Exception as exc:  # pragma: no cover - defensive
        return f"error: {exc}"
    if result is None:
        return ""
    if not isinstance(result, str):
        return str(result)
    return result


def run_budgeted_workflow(
    task_spec: Dict[str, Any],
    llm_fn: Callable[[str], str],
    max_tokens: int = 4096,
    model: str = "gpt-4",
) -> Dict[str, Any]:
    """Run a multi-stage SDLC workflow under a token budget.

    Args:
        task_spec: Dict with ``title``, ``description`` and ``stages`` (a list
            of stage names).
        llm_fn: Callable that takes a prompt string and returns a response.
        max_tokens: Upper bound for total workflow token usage.
        model: Model identifier used for token estimation.

    Returns:
        A dict with:
          - ``status``: ``"completed"`` or ``"budget_exceeded"``.
          - ``stages``: mapping of stage name -> response (empty on overrun).
          - ``steps_trace``: list of step records (one per executed stage).
          - ``total_tokens``: estimated total token usage.
          - ``max_tokens``: the budget that was applied.
    """
    # Defensive handling of malformed inputs.
    if not isinstance(task_spec, dict):
        task_spec = {}

    stages: List[str] = []
    raw_stages = task_spec.get("stages")
    if isinstance(raw_stages, (list, tuple)):
        for s in raw_stages:
            if s is None:
                continue
            stages.append(str(s))
    elif isinstance(raw_stages, str) and raw_stages.strip():
        stages.append(raw_stages)

    # --- Budget guard: estimate the base cost of the task specification. ---
    title = str(task_spec.get("title", "") or "")
    description = str(task_spec.get("description", "") or "")
    base_prompt = f"Task: {title}\nDescription: {description}"
    base_tokens = _estimate_tokens_for_text(base_prompt, model=model)

    # If the base specification alone already exceeds the budget, abort early.
    if base_tokens > max_tokens:
        return {
            "status": "budget_exceeded",
            "stages": {},
            "steps_trace": [],
            "total_tokens": base_tokens,
            "max_tokens": max_tokens,
        }

    # --- Build the Archon SDLC workflow from the LLM function. ---
    try:
        workflow = create_sdlc_workflow(llm_fn)
    except Exception:
        workflow = None

    stages_out: Dict[str, str] = {}
    steps_trace: List[Dict[str, Any]] = []
    total_tokens = base_tokens
    budget_exceeded = False

    for idx, stage in enumerate(stages):
        # Build the prompt for this stage, including prior context.
        context = ""
        if stages_out:
            last_stage = list(stages_out.keys())[-1]
            context = f"Previous stage '{last_stage}' produced: {stages_out[last_stage]}"

        prompt = _build_stage_prompt(task_spec, stage, context)
        stage_tokens = _estimate_tokens_for_text(prompt, model=model)

        # Guard: if adding this stage would exceed the budget, stop.
        if total_tokens + stage_tokens > max_tokens:
            budget_exceeded = True
            break

        # Execute the stage. Prefer the Archon workflow if it exposes a usable
        # run interface; otherwise fall back to the LLM function directly.
        response = ""
        if workflow is not None:
            try:
                if hasattr(workflow, "run"):
                    response = _safe_llm_call(
                        lambda p, _w=workflow: _w.run(p), prompt
                    )
                elif hasattr(workflow, "execute"):
                    response = _safe_llm_call(
                        lambda p, _w=workflow: _w.execute(p), prompt
                    )
                elif callable(workflow):
                    response = _safe_llm_call(workflow, prompt)
            except Exception:
                response = ""

        if not response:
            response = _safe_llm_call(llm_fn, prompt)

        stages_out[stage] = response
        total_tokens += stage_tokens

        steps_trace.append(
            {
                "index": idx + 1,
                "stage": stage,
                "tokens": stage_tokens,
                "response": response,
            }
        )

    status = "budget_exceeded" if budget_exceeded else "completed"

    return {
        "status": status,
        "stages": stages_out,
        "steps_trace": steps_trace,
        "total_tokens": total_tokens,
        "max_tokens": max_tokens,
    }
