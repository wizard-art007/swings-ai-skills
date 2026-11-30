from vendor.plantuml_plantuml.sequence_generator import make_sequence


def generate_flaky_sequence(flaky_report: dict) -> str:
    """
    Generate a PlantUML sequence diagram from a flaky test analysis report.
    Shows actors (e.g., Test, System, External, API) and messages representing flaky interactions.
    """
    if not isinstance(flaky_report, dict):
        flaky_report = {}

    raw_actors = flaky_report.get('actors', [])
    if not isinstance(raw_actors, (list, tuple)):
        raw_actors = []

    actors = []
    for a in raw_actors:
        if isinstance(a, str) and a not in actors:
            actors.append(a)

    raw_messages = flaky_report.get('messages', [])
    if not isinstance(raw_messages, (list, tuple)):
        raw_messages = []

    formatted_messages = []
    for msg in raw_messages:
        if isinstance(msg, dict):
            src = str(msg.get('from', 'Test'))
            dst = str(msg.get('to', 'System'))
            txt = str(msg.get('text') or msg.get('label') or msg.get('message') or 'Interaction')
            formatted_messages.append({'from': src, 'to': dst, 'text': txt, 'label': txt, 'message': txt})
        elif isinstance(msg, (list, tuple)) and len(msg) >= 2:
            src = str(msg[0])
            dst = str(msg[1])
            txt = str(msg[2]) if len(msg) >= 3 else 'Interaction'
            formatted_messages.append({'from': src, 'to': dst, 'text': txt, 'label': txt, 'message': txt})

    # If no messages provided, derive from patterns
    if not formatted_messages:
        patterns = flaky_report.get('patterns', [])
        if isinstance(patterns, (list, tuple)):
            for p in patterns:
                p_str = str(p).lower()
                if 'sleep' in p_str:
                    formatted_messages.append({'from': 'Test', 'to': 'System', 'text': 'Sleep / Delay call', 'label': 'Sleep / Delay call', 'message': 'Sleep / Delay call'})
                elif 'network' in p_str or 'api' in p_str:
                    formatted_messages.append({'from': 'Test', 'to': 'External', 'text': 'Network request', 'label': 'Network request', 'message': 'Network request'})
                elif 'random' in p_str:
                    formatted_messages.append({'from': 'Test', 'to': 'System', 'text': 'Generate random value', 'label': 'Generate random value', 'message': 'Generate random value'})
                elif 'concurrenc' in p_str:
                    formatted_messages.append({'from': 'Test', 'to': 'System', 'text': 'Async thread execution', 'label': 'Async thread execution', 'message': 'Async thread execution'})

        if not formatted_messages:
            formatted_messages.append({'from': 'Test', 'to': 'System', 'text': 'Execute flaky step', 'label': 'Execute flaky step', 'message': 'Execute flaky step'})

    # Infer missing actors from message participants
    for msg in formatted_messages:
        s = msg['from']
        d = msg['to']
        if s not in actors:
            actors.append(s)
        if d not in actors:
            actors.append(d)

    if not actors:
        actors = ['Test', 'System', 'External']

    # Try vendor sequence generator tool first
    try:
        try:
            puml = make_sequence(actors, formatted_messages)
        except TypeError:
            puml = make_sequence(actors, formatted_messages, None, False)
        except Exception:
            tuple_messages = [(m['from'], m['to'], m['text']) for m in formatted_messages]
            try:
                puml = make_sequence(actors, tuple_messages)
            except TypeError:
                puml = make_sequence(actors, tuple_messages, None, False)

        if isinstance(puml, str) and '@startuml' in puml and 'participant' in puml:
            return puml
    except Exception:
        pass

    # Fallback PlantUML construction
    lines = ['@startuml']
    for actor in actors:
        lines.append(f"participant {actor}")
    for msg in formatted_messages:
        src = msg['from']
        dst = msg['to']
        txt = msg['text']
        lines.append(f"{src} -> {dst} : {txt}")
    lines.append('@enduml')
    return '\n'.join(lines)
