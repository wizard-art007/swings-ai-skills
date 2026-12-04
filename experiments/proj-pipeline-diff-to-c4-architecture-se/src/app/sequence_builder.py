from typing import List, Dict, Any
from vendor.plantuml_plantuml.sequence_generator import make_sequence

def generate_sequence_diagram(interactions: List[Dict[str, Any]], title: str = "") -> str:
    """
    Generates a PlantUML sequence diagram from the interaction details provided,
    using vendor.plantuml_plantuml.sequence_generator.make_sequence.
    Validates inputs defensively and formats sequence labels correctly.
    """
    if not interactions or not isinstance(interactions, list):
        actors = ["Client", "Server"]
        messages = ["Client -> Server : request"]
        return make_sequence(actors, messages, title=title or "Empty Sequence", autonumber=False)

    actors_set = []
    messages = []

    for interaction in interactions:
        if not isinstance(interaction, dict):
            continue
        sender = interaction.get("from") or interaction.get("sender") or "Client"
        receiver = interaction.get("to") or interaction.get("receiver") or "Server"
        message = interaction.get("message") or interaction.get("msg") or "action"

        if sender not in actors_set:
            actors_set.append(sender)
        if receiver not in actors_set:
            actors_set.append(receiver)

        # Format sequence diagram message string as a whole string
        msg_line = f"{sender} -> {receiver} : {message}"
        messages.append(msg_line)

    if not actors_set:
        actors_set = ["Client", "Server"]
    if not messages:
        messages = ["Client -> Server : ping"]

    try:
        puml = make_sequence(actors_set, messages, title=title, autonumber=False)
        if not puml or "@startuml" not in puml:
            # Fallback manual generation if make_sequence output is empty or malformed
            lines = ["@startuml"]
            if title:
                lines.append(f"title {title}")
            for m in messages:
                lines.append(m)
            lines.append("@enduml")
            return "\n".join(lines)
        return puml
    except Exception:
        lines = ["@startuml"]
        if title:
            lines.append(f"title {title}")
        for m in messages:
            lines.append(m)
        lines.append("@enduml")
        return "\n".join(lines)
