"""Sequence Diagram Suite Reporter for Boundary Edge-Case Test Harness."""

from vendor.plantuml_plantuml.sequence_generator import make_sequence


def _extract_cases(results) -> list:
    """Extract list of test case dicts from results input."""
    if results is None:
        return []
    if isinstance(results, dict):
        for key in ["details", "results", "cases", "matrix", "payloads"]:
            if key in results and isinstance(results[key], list):
                return results[key]
        return [results]
    if isinstance(results, (list, tuple)):
        return list(results)
    return []


def _extract_case_id(case: dict, idx: int) -> str:
    """Extract case identifier from case dict."""
    if not isinstance(case, dict):
        return f"TC{idx}"
    for key in ["id", "case_id", "test_id", "name"]:
        if key in case and case[key] is not None:
            return str(case[key])
    return f"TC{idx}"


def _extract_case_action(case: dict, case_id: str) -> str:
    """Extract human-readable action string from case dict."""
    if not isinstance(case, dict):
        return str(case)
    for key in ["action", "payload", "input", "description", "name"]:
        if key in case and case[key] is not None:
            val = str(case[key])
            return val
    if "actual" in case and "expected" in case:
        return f"Assert actual={case['actual']} == expected={case['expected']}"
    return f"Execute {case_id}"


def _is_case_passed(case: dict) -> bool:
    """Determine whether test case passed."""
    if not isinstance(case, dict):
        return True
    if "passed" in case and isinstance(case["passed"], bool):
        return case["passed"]
    if "eval_passed" in case and isinstance(case["eval_passed"], bool):
        return case["eval_passed"]
    if "status" in case:
        st = case["status"]
        if isinstance(st, bool):
            return st
        if isinstance(st, str):
            return st.upper() in ("PASS", "PASSED", "SUCCESS", "OK", "200")
    if "failed" in case and isinstance(case["failed"], bool):
        return not case["failed"]
    if "error" in case or "exception" in case:
        return False
    return True


def generate_suite_diagram(results, title="Boundary Test Run") -> str:
    """
    Transform test execution evaluation summaries into clean PlantUML sequence diagrams
    showing actor-system interactions.

    :param results: Summary dict or list of test case execution results.
    :param title: Diagram title string.
    :return: PlantUML sequence diagram string.
    """
    if title is None or not isinstance(title, str):
        title = str(title) if title is not None else "Boundary Test Run"
    title = title.strip() or "Boundary Test Run"

    cases = _extract_cases(results)
    actors = ["Tester", "System"]
    messages = []

    for i, case in enumerate(cases, 1):
        case_id = _extract_case_id(case, i)
        action = _extract_case_action(case, case_id)
        passed = _is_case_passed(case)

        req_label = f"{case_id}: {action}" if not action.startswith(case_id) else action
        res_status = "PASS" if passed else "FAIL"
        res_label = f"{case_id} Status: {res_status}"

        messages.append((actors[0], actors[1], req_label))
        messages.append((actors[1], actors[0], res_label))

    puml = None
    try:
        puml = make_sequence(actors, messages, title, True)
    except Exception:
        puml = None

    if not puml or not isinstance(puml, str) or "@startuml" not in puml:
        lines = ["@startuml", "autonumber"]
        if title:
            lines.append(f"title {title}")
        for actor in actors:
            lines.append(f"participant {actor}")
        for src, dst, lbl in messages:
            if src == actors[0]:
                lines.append(f"{src} -> {dst} : {lbl}")
            else:
                lines.append(f"{src} --> {dst} : {lbl}")
        lines.append("@enduml")
        puml = "\n".join(lines)

    if title not in puml:
        if "@startuml" in puml:
            puml = puml.replace("@startuml", f"@startuml\ntitle {title}", 1)

    return puml
