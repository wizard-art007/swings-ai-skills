"""Flaky Visualizer module combining Karate simulator patterns and PlantUML sequence diagram generation."""

from typing import List, Dict, Any
from vendor.karatelabs_karate.karate_sim import parse_karate_feature, match_pattern
from vendor.plantuml_plantuml.sequence_generator import make_sequence


def parse_flaky_records(text: str) -> List[str]:
    """Parse feature or trace descriptions into flaky test detection records

    using karate simulator patterns.
    """
    if not text or not isinstance(text, str):
        return []

    scenarios = parse_karate_feature(text)
    records: List[str] = []

    for sc in scenarios:
        scenario_name = getattr(sc, "name", "unknown scenario")
        steps = getattr(sc, "steps", [])
        
        # Evaluate match patterns if present
        matched_results = []
        for step in steps:
            if isinstance(step, str) and step.strip().startswith("* match"):
                # Example step format: * match actual == expected
                parts = step.strip().split()
                if len(parts) >= 4:
                    actual = parts[2]
                    expected = parts[3]
                    m_res = match_pattern(actual, expected)
                    matched_results.append((step, m_res))

        record_desc = f"Scenario: {scenario_name} (Steps: {len(steps)}, Matches: {len(matched_results)})"
        records.append(record_desc)

    # Fallback if no structured Karate scenarios parsed but text is non-empty
    if not records and text.strip():
        for line in text.splitlines():
            if line.strip():
                records.append(f"RawRecord: {line.strip()}")

    return records


def generate_flaky_sequence(actors: List[str], messages: List[str], title: str = "", autonumber: bool = False) -> str:
    """Generate a PlantUML sequence diagram for flaky test execution traces

    using the PlantUML sequence_generator skill tool.
    """
    if not isinstance(actors, list):
        actors = []
    if not isinstance(messages, list):
        messages = []
    if not isinstance(title, str):
        title = str(title) if title is not None else ""
    if not isinstance(autonumber, bool):
        autonumber = bool(autonumber)

    # Ensure all actors and messages are validated / formatted as whole strings
    safe_actors = [str(a) for a in actors]
    safe_messages = [str(m) for m in messages]

    return make_sequence(safe_actors, safe_messages, title=title, autonumber=autonumber)
