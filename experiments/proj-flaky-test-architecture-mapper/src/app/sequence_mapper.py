from vendor.plantuml_plantuml.sequence_generator import make_sequence
from app.flaky_analyzer import analyze_flakiness


def generate_flaky_sequence(flaky_report, title="Flaky Test Execution Sequence", autonumber=True) -> str:
    """
    Generate a PlantUML sequence diagram from flaky test analysis report or snippet.
    """
    if isinstance(flaky_report, str):
        flaky_report = analyze_flakiness(flaky_report)

    if not isinstance(flaky_report, dict):
        flaky_report = {}

    actors = flaky_report.get('actors')
    messages = flaky_report.get('messages')

    if not actors:
        actors = ['Test', 'System', 'External']

    if messages is None:
        messages = []
        messages.append({'from': 'Test', 'to': 'System', 'text': 'Execute Test'})
        patterns = flaky_report.get('patterns', [])
        for p in patterns:
            if isinstance(p, dict):
                label = p.get('name') or p.get('type') or str(p)
            else:
                label = str(p)
            messages.append({'from': 'Test', 'to': 'External', 'text': label})
        messages.append({'from': 'System', 'to': 'Test', 'text': 'Return result'})

    try:
        return make_sequence(actors, messages, title=title, autonumber=autonumber)
    except Exception:
        # Fallback formatting if vendor make_sequence expects tuple format
        formatted_msgs = []
        for m in messages:
            if isinstance(m, dict):
                formatted_msgs.append((m.get('from', 'Test'), m.get('to', 'System'), str(m.get('text', ''))))
            elif isinstance(m, (list, tuple)):
                formatted_msgs.append((str(m[0]), str(m[1]), str(m[2])))
            else:
                formatted_msgs.append(('Test', 'System', str(m)))
        return make_sequence(actors, formatted_msgs, title=title, autonumber=autonumber)
