"""Flaky execution sequence diagram generator module."""

from vendor.plantuml_plantuml.sequence_generator import make_sequence


def generate_flaky_sequence_diagram(flaky_report, title="Flaky Test Sequence", autonumber=True):
    """
    Generate PlantUML sequence diagrams illustrating execution and retry steps of flaky test suites.

    Args:
        flaky_report (dict or list): Report containing flaky test details.
        title (str): Diagram title.
        autonumber (bool): Whether to enable PlantUML autonumbering.

    Returns:
        str: PlantUML sequence diagram string starting with @startuml and ending with @enduml.
    """
    flaky_tests = _extract_flaky_tests(flaky_report)

    actors = ["TestRunner"]
    messages = []

    if not flaky_tests:
        actors.append("TestSuite")
        messages.append(("TestRunner", "TestSuite", "No flaky tests detected"))
    else:
        for tid, details in flaky_tests.items():
            if tid not in actors:
                actors.append(tid)

            if isinstance(details, dict):
                history = details.get("history")
                pattern = details.get("pattern", "retry_pass")
                attempts = details.get("attempts", 2)
            else:
                history = None
                pattern = str(details)
                attempts = 2

            if history and isinstance(history, list):
                for run in history:
                    if isinstance(run, dict):
                        att = run.get("attempt", 1)
                        out = str(run.get("outcome", "unknown")).upper()
                        messages.append(("TestRunner", tid, f"Execute Attempt {att}"))
                        messages.append((tid, "TestRunner", f"Outcome: {out}"))
            elif pattern == "retry_pass":
                num_attempts = 2
                if isinstance(attempts, int) and attempts > 1:
                    num_attempts = attempts
                elif isinstance(attempts, str) and attempts.isdigit():
                    num_attempts = int(attempts)

                for att in range(1, num_attempts):
                    messages.append(("TestRunner", tid, f"Execute Attempt {att}"))
                    messages.append((tid, "TestRunner", "FAIL (Retry Triggered)"))
                messages.append(("TestRunner", tid, f"Retry Attempt {num_attempts}"))
                messages.append((tid, "TestRunner", "PASS (Flaky Pass)"))
            elif pattern == "inconsistent_commit":
                messages.append(("TestRunner", tid, "Run Commit A"))
                messages.append((tid, "TestRunner", "PASS"))
                messages.append(("TestRunner", tid, "Run Commit B"))
                messages.append((tid, "TestRunner", "FAIL (Inconsistent Outcome)"))
            else:
                messages.append(("TestRunner", tid, f"Execute ({pattern})"))
                messages.append((tid, "TestRunner", f"Flaky Result ({pattern})"))

    try:
        puml = make_sequence(actors, messages, title=title, autonumber=autonumber)
    except TypeError:
        try:
            puml = make_sequence(actors, messages, title, autonumber)
        except Exception:
            puml = _manual_make_sequence(actors, messages, title, autonumber)
    except Exception:
        puml = _manual_make_sequence(actors, messages, title, autonumber)

    if not isinstance(puml, str) or "@startuml" not in puml:
        puml = _manual_make_sequence(actors, messages, title, autonumber)

    return puml


def _extract_flaky_tests(flaky_report):
    """Extract normalized flaky tests dict from various report formats."""
    if not flaky_report:
        return {}

    if isinstance(flaky_report, (list, tuple)):
        res = {}
        for idx, item in enumerate(flaky_report):
            if isinstance(item, dict):
                tid = item.get("test_id", f"test_{idx}")
                res[str(tid)] = dict(item)
            elif item:
                res[str(item)] = {"pattern": "flaky"}
        return res

    if not isinstance(flaky_report, dict):
        return {}

    raw_tests = flaky_report.get("flaky_tests")
    if raw_tests is None:
        raw_tests = flaky_report.get("flaky_summary")

    if raw_tests is None:
        res = {}
        for k, v in flaky_report.items():
            if k not in ("total_flaky", "total_tests", "flaky_rate", "risk_level", "coverage_delta"):
                if isinstance(v, dict):
                    res[str(k)] = dict(v)
                else:
                    res[str(k)] = {"pattern": str(v)}
        return res

    res = {}
    if isinstance(raw_tests, dict):
        for tid, details in raw_tests.items():
            if isinstance(details, dict):
                res[str(tid)] = dict(details)
            else:
                res[str(tid)] = {"pattern": str(details)}
    elif isinstance(raw_tests, (list, tuple)):
        for idx, item in enumerate(raw_tests):
            if isinstance(item, dict):
                tid = item.get("test_id", f"test_{idx}")
                res[str(tid)] = dict(item)
            elif item:
                res[str(item)] = {"pattern": "flaky"}
    return res


def _manual_make_sequence(actors, messages, title, autonumber):
    """Fallback generator for PlantUML sequence diagram."""
    lines = ["@startuml"]
    if title:
        lines.append(f"title {title}")
    if autonumber:
        lines.append("autonumber")
    for actor in actors:
        lines.append(f"participant {actor}")
    for sender, receiver, msg in messages:
        lines.append(f"{sender} -> {receiver} : {msg}")
    lines.append("@enduml")
    return "\n".join(lines)
