from vendor.plantuml_plantuml.flake_hunter import (
    detect_flaky_patterns,
    detect_flakiness,
    generate_flake_sequence,
)
from vendor.plantuml_plantuml.sequence_generator import make_sequence


def analyze_flaky_agent_runs(logs):
    """
    Detect intermittent flaky execution patterns from logs and generate PlantUML sequence diagrams.

    Args:
        logs (list or str or None): Input execution logs or test result statements.

    Returns:
        dict: Diagnostic result containing at least:
            - flaky_detected (bool): Whether intermittent flakiness was detected.
            - plantuml_sequence (str): PlantUML sequence diagram starting with @startuml.
    """
    if logs is None:
        log_list = []
    elif isinstance(logs, str):
        log_list = [line.strip() for line in logs.splitlines() if line.strip()]
    elif isinstance(logs, (list, tuple, set)):
        log_list = [str(item) for item in logs]
    else:
        log_list = [str(logs)]

    flaky_detected = False
    analysis = {}

    if log_list:
        # Attempt pattern detection via vendor tool
        try:
            raw_analysis = detect_flaky_patterns(log_list)
            if isinstance(raw_analysis, dict):
                analysis = raw_analysis
                flaky_detected = bool(
                    raw_analysis.get("flaky_detected")
                    or raw_analysis.get("is_flaky")
                    or raw_analysis.get("flaky")
                    or raw_analysis.get("has_flaky")
                    or raw_analysis.get("flaky_tests")
                )
            elif isinstance(raw_analysis, bool):
                flaky_detected = raw_analysis
                analysis = {"flaky_detected": flaky_detected, "logs": log_list}
        except Exception:
            analysis = {}

        # Fallback to detect_flakiness if vendor pattern detector returned False
        if not flaky_detected:
            try:
                flakiness = detect_flakiness(log_list)
                if isinstance(flakiness, dict):
                    flaky_detected = bool(
                        flakiness.get("flaky_detected")
                        or flakiness.get("is_flaky")
                        or flakiness.get("flaky")
                    )
                    analysis.update(flakiness)
                elif isinstance(flakiness, bool):
                    flaky_detected = flakiness
            except Exception:
                pass

        # Heuristic check: look for same test exhibiting both PASS and FAIL
        if not flaky_detected:
            test_statuses = {}
            for line in log_list:
                line_upper = line.upper()
                status = None
                if "PASS" in line_upper:
                    status = "PASS"
                elif "FAIL" in line_upper or "ERROR" in line_upper:
                    status = "FAIL"

                if status:
                    parts = line.split(":", 1)
                    header = parts[0].strip()
                    words = header.split()
                    test_name = words[1] if len(words) >= 2 else (words[0] if words else line)
                    if test_name not in test_statuses:
                        test_statuses[test_name] = set()
                    test_statuses[test_name].add(status)

            if any("PASS" in st and "FAIL" in st for st in test_statuses.values()):
                flaky_detected = True

    if not isinstance(analysis, dict):
        analysis = {"flaky_detected": flaky_detected, "logs": log_list}
    else:
        analysis["flaky_detected"] = flaky_detected

    # Generate PlantUML sequence diagram
    plantuml_sequence = ""
    try:
        try:
            plantuml_sequence = generate_flake_sequence(analysis, title="Flaky Execution Sequence")
        except TypeError:
            plantuml_sequence = generate_flake_sequence(analysis)
    except Exception:
        plantuml_sequence = ""

    # Fallback diagram generation if vendor sequence generator produced empty/invalid markup
    if not isinstance(plantuml_sequence, str) or "@startuml" not in plantuml_sequence:
        actors = ["TestRunner", "AgentSystem"]
        messages = []
        for line in log_list:
            clean_line = line.strip()
            if clean_line:
                messages.append({
                    "from": "TestRunner",
                    "to": "AgentSystem",
                    "label": clean_line
                })
        
        try:
            try:
                plantuml_sequence = make_sequence(actors, messages, title="Flaky Execution Sequence", autonumber=True)
            except TypeError:
                plantuml_sequence = make_sequence(actors, messages)
        except Exception:
            plantuml_sequence = ""

        if not isinstance(plantuml_sequence, str) or "@startuml" not in plantuml_sequence:
            lines = [
                "@startuml",
                "title Flaky Execution Sequence",
                "autonumber",
                "participant TestRunner",
                "participant AgentSystem",
            ]
            for line in log_list:
                clean_line = line.strip().replace('"', '\\"')
                if clean_line:
                    lines.append(f'TestRunner -> AgentSystem : {clean_line}')
            lines.append("@enduml")
            plantuml_sequence = "\n".join(lines)

    return {
        "flaky_detected": flaky_detected,
        "plantuml_sequence": plantuml_sequence,
        "analysis": analysis,
        "logs": log_list,
    }
