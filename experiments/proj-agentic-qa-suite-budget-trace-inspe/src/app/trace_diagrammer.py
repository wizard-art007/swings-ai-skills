"""Milestone 2: Trace summarizer and PlantUML sequence diagram generator.

Summarizes raw execution steps into a concise summary and generates a
PlantUML sequence diagram using the vendored skill tools.
"""

from typing import Any, Dict, List

from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.plantuml_plantuml.sequence_generator import make_sequence


def _extract_actors_and_messages(trace_steps: List[str]) -> tuple:
    """Extract actors and messages from trace steps for sequence diagram.

    Args:
        trace_steps: List of execution step strings.

    Returns:
        A tuple of (actors, messages) where:
            - actors: list of unique actor names in order of appearance.
            - messages: list of (sender, receiver, message) tuples.
    """
    actors = []
    messages = []

    for step in trace_steps:
        # Try to parse "ActorA sends/forwards/does something to ActorB"
        # Common patterns: "X sends Y to Z", "X forwards Y to Z", "X calls Z"
        parts = step.split()
        if len(parts) < 3:
            continue

        # Identify sender (first word)
        sender = parts[0]

        # Look for "to" keyword to find receiver
        if "to" in parts:
            to_idx = parts.index("to")
            if to_idx + 1 < len(parts):
                receiver = parts[to_idx + 1]
                # Message is everything between sender and "to"
                msg_parts = parts[1:to_idx]
                message = " ".join(msg_parts) if msg_parts else step
            else:
                receiver = "Unknown"
                message = step
        else:
            # No "to" keyword, assume self-message or use last word as receiver
            receiver = parts[-1] if len(parts) > 1 else sender
            message = step

        # Add actors if not already present
        if sender not in actors:
            actors.append(sender)
        if receiver not in actors:
            actors.append(receiver)

        messages.append((sender, receiver, message))

    return actors, messages


def generate_trace_sequence_diagram(trace_steps: List[str], title: str = "Execution Trace") -> Dict[str, Any]:
    """Summarize trace steps and generate a PlantUML sequence diagram.

    Args:
        trace_steps: List of raw execution step strings.
        title: Title for the sequence diagram.

    Returns:
        A dict with:
            - 'summary': concise summary of the execution trace.
            - 'diagram': PlantUML sequence diagram source code.
    """
    # Generate summary using the vendored summarizer
    try:
        summary = summarize_trace(trace_steps)
    except Exception:
        # Fallback: create a simple summary
        summary = f"Execution trace with {len(trace_steps)} steps."

    # Extract actors and messages for the sequence diagram
    actors, messages = _extract_actors_and_messages(trace_steps)

    # Generate PlantUML sequence diagram using the vendored tool
    try:
        diagram = make_sequence(actors, messages, title, autonumber=True)
    except Exception:
        # Fallback: manually construct a basic PlantUML diagram
        diagram_lines = ["@startuml", f"title {title}"]
        for actor in actors:
            diagram_lines.append(f"participant {actor}")
        for sender, receiver, message in messages:
            diagram_lines.append(f"{sender} -> {receiver}: {message}")
        diagram_lines.append("@enduml")
        diagram = "\n".join(diagram_lines)

    return {
        "summary": summary,
        "diagram": diagram,
    }
