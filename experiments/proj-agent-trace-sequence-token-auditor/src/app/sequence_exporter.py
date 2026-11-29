import inspect
from vendor.plantuml_plantuml.sequence_generator import make_sequence


def _parse_interactions(interactions):
    """
    Helper function to parse interaction structures (dicts, tuples, or strings)
    into clean actor lists and normalized message representations.
    """
    if not interactions:
        return [], [], []

    parsed_tuples = []
    parsed_dicts = []
    actors = []

    for item in interactions:
        if isinstance(item, dict):
            sender = str(
                item.get("sender")
                or item.get("from")
                or item.get("source")
                or item.get("agent")
                or "User"
            )
            receiver = str(
                item.get("receiver")
                or item.get("to")
                or item.get("target")
                or "Agent"
            )
            text_val = item.get("text")
            if text_val is None:
                text_val = item.get("message")
            if text_val is None:
                text_val = item.get("content", "")
            text = str(text_val)
        elif isinstance(item, (list, tuple)):
            sender = str(item[0]) if len(item) > 0 else "User"
            receiver = str(item[1]) if len(item) > 1 else "Agent"
            text = str(item[2]) if len(item) > 2 else ""
        else:
            sender = "User"
            receiver = "Agent"
            text = str(item)

        if sender and sender not in actors:
            actors.append(sender)
        if receiver and receiver not in actors:
            actors.append(receiver)

        parsed_tuples.append((sender, receiver, text))
        parsed_dicts.append({
            "sender": sender,
            "receiver": receiver,
            "text": text,
            "from": sender,
            "to": receiver,
            "message": text
        })

    return actors, parsed_tuples, parsed_dicts


def export_trace_sequence(interactions, title=None, autonumber=False):
    """
    Convert step interactions between agents into a structured PlantUML sequence diagram.

    :param interactions: List of interaction dicts or tuples representing agent communications.
    :param title: Optional title for the sequence diagram.
    :param autonumber: Boolean flag to enable autonumbering in PlantUML.
    :return: PlantUML string starting with @startuml and ending with @enduml.
    """
    actors, parsed_tuples, parsed_dicts = _parse_interactions(interactions)

    # Attempt to utilize the imported skill tool make_sequence
    for msgs in [parsed_tuples, parsed_dicts, interactions]:
        if msgs is None:
            continue
        try:
            # Try positional call
            res = make_sequence(actors, msgs, title, autonumber)
            if isinstance(res, str) and "@startuml" in res and "@enduml" in res:
                return res
        except Exception:
            pass

        try:
            # Try keyword call
            res = make_sequence(actors, msgs, title=title, autonumber=autonumber)
            if isinstance(res, str) and "@startuml" in res and "@enduml" in res:
                return res
        except Exception:
            pass

    # Defensive fallback implementation ensuring valid PlantUML output
    lines = ["@startuml"]
    if title:
        lines.append(f"title {title}")
    if autonumber:
        lines.append("autonumber")
    for actor in actors:
        lines.append(f"participant {actor}")
    for sender, receiver, text in parsed_tuples:
        lines.append(f"{sender} -> {receiver} : {text}")
    lines.append("@enduml")
    return "\n".join(lines)
