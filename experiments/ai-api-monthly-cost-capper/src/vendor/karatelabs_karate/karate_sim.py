"""
Karate Sim: Offline API testing and fuzzy JSON contract matcher helper inspired by Karate DSL.
"""

import json
import re
from typing import Any, Callable, Dict, List, Optional, Tuple, Union


class MatchResult:

    def __init__(self, passed: bool, error: str = ""):
        self.passed = passed
        self.error = error

    def __bool__(self) -> bool:
        return self.passed

    def __repr__(self) -> str:
        return f"MatchResult(passed={self.passed}, error={repr(self.error)})"


def match_pattern(actual: Any, expected: Any) -> MatchResult:
    """Fuzzy JSON contract matching supporting Karate markers:

    - '#string', '#number', '#boolean', '#array', '#object', '#present',
    '#ignore'
    - '#regex <pattern>'
    - '#array <pattern>' (e.g. '#array #number')
    - Exact matches for primitives, nested dicts, and lists.
    """
    if isinstance(expected, str) and expected.startswith("#"):
        marker = expected.strip()

        if marker == "#ignore" or marker == "#":
            return MatchResult(True)

        if marker == "#present":
            if actual is not None:
                return MatchResult(True)
            return MatchResult(False, "Expected non-null value for #present")

        if marker == "#string":
            if isinstance(actual, str):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Expected string, got {type(actual).__name__} ({repr(actual)})",
            )

        if marker == "#number":
            if isinstance(actual, (int, float)) and not isinstance(
                actual, bool
            ):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Expected number, got {type(actual).__name__} ({repr(actual)})",
            )

        if marker == "#boolean":
            if isinstance(actual, bool):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Expected boolean, got {type(actual).__name__} ({repr(actual)})",
            )

        if marker == "#array":
            if isinstance(actual, list):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Expected array, got {type(actual).__name__} ({repr(actual)})",
            )

        if marker == "#object":
            if isinstance(actual, dict):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Expected object, got {type(actual).__name__} ({repr(actual)})",
            )

        if marker.startswith("#regex "):
            pattern = marker[7:].strip()
            if actual is None:
                return MatchResult(False, "Cannot match regex against None")
            if re.search(pattern, str(actual)):
                return MatchResult(True)
            return MatchResult(
                False,
                f"Value {repr(actual)} did not match regex {repr(pattern)}",
            )

        if marker.startswith("#array "):
            elem_pattern = marker[7:].strip()
            if not isinstance(actual, list):
                return MatchResult(
                    False,
                    f"Expected array for {marker}, got {type(actual).__name__}",
                )
            for idx, item in enumerate(actual):
                res = match_pattern(item, elem_pattern)
                if not res:
                    return MatchResult(
                        False,
                        f"Array item at index {idx} failed match: {res.error}",
                    )
            return MatchResult(True)

    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return MatchResult(
                False, f"Expected dict object, got {type(actual).__name__}"
            )
        for k, v in expected.items():
            if k not in actual:
                if v == "#ignore":
                    continue
                return MatchResult(False, f"Missing key '{k}' in response")
            res = match_pattern(actual[k], v)
            if not res:
                return MatchResult(False, f"At key '{k}': {res.error}")
        return MatchResult(True)

    if isinstance(expected, list):
        if not isinstance(actual, list):
            return MatchResult(
                False, f"Expected list, got {type(actual).__name__}"
            )
        if len(actual) != len(expected):
            return MatchResult(
                False,
                f"List length mismatch: expected {len(expected)}, got {len(actual)}",
            )
        for idx, (act_item, exp_item) in enumerate(zip(actual, expected)):
            res = match_pattern(act_item, exp_item)
            if not res:
                return MatchResult(False, f"At index [{idx}]: {res.error}")
        return MatchResult(True)

    if actual == expected:
        return MatchResult(True)

    return MatchResult(False, f"Expected {repr(expected)}, got {repr(actual)}")


class KarateScenario:
    """Fluent API test builder inspired by Karate syntax."""

    def __init__(self, name: str = "Scenario"):
        self.name = name
        self.req_path: str = "/"
        self.req_method: str = "GET"
        self.req_headers: Dict[str, str] = {}
        self.req_body: Any = None
        self.exp_status: int = 200
        self.matches: List[Tuple[Optional[str], Any]] = []

    def path(self, path_str: str) -> "KarateScenario":
        self.req_path = path_str
        return self

    def method(self, verb: str) -> "KarateScenario":
        self.req_method = verb.upper()
        return self

    def header(self, key: str, value: str) -> "KarateScenario":
        self.req_headers[key] = value
        return self

    def body(self, payload: Any) -> "KarateScenario":
        self.req_body = payload
        return self

    def status(self, code: int) -> "KarateScenario":
        self.exp_status = code
        return self

    def match(
        self, json_path: Optional[str], pattern: Any
    ) -> "KarateScenario":
        self.matches.append((json_path, pattern))
        return self


class ScenarioResult:

    def __init__(
        self,
        name: str,
        passed: bool,
        status_code: int,
        response: Any,
        errors: List[str],
    ):
        self.name = name
        self.passed = passed
        self.status_code = status_code
        self.response = response
        self.errors = errors

    def __repr__(self) -> str:
        return f"ScenarioResult(name={repr(self.name)}, passed={self.passed}, errors={self.errors})"


class MockApiServer:
    """In-memory mock API handler for offline execution."""

    def __init__(self):
        self.routes: Dict[
            Tuple[str, str],
            Callable[[Dict[str, str], Any], Tuple[int, Any]],
        ] = {}

    def add_route(
        self,
        method: str,
        path: str,
        handler: Callable[[Dict[str, str], Any], Tuple[int, Any]],
    ) -> None:
        self.routes[(method.upper(), path)] = handler

    def handle(
        self, method: str, path: str, headers: Dict[str, str], body: Any
    ) -> Tuple[int, Any]:
        key = (method.upper(), path)
        if key in self.routes:
            return self.routes[key](headers, body)
        return 404, {"error": f"Route not found: {method} {path}"}


class KarateRunner:
    """Executes KarateScenario against a mock API server."""

    def __init__(self, server: MockApiServer):
        self.server = server

    def execute(self, scenario: KarateScenario) -> ScenarioResult:
        errors = []
        status_code, response_body = self.server.handle(
            scenario.req_method,
            scenario.req_path,
            scenario.req_headers,
            scenario.req_body,
        )

        if status_code != scenario.exp_status:
            errors.append(
                f"Status mismatch: expected {scenario.exp_status}, got {status_code}"
            )

        for target_path, expected_pattern in scenario.matches:
            target_val = response_body
            if target_path and target_path != "response":
                clean_path = target_path.lstrip("$.").lstrip("response.")
                if clean_path and clean_path != "response":
                    parts = clean_path.split(".")
                    curr = response_body
                    found = True
                    for part in parts:
                        if isinstance(curr, dict) and part in curr:
                            curr = curr[part]
                        else:
                            errors.append(
                                f"Path '{target_path}' not found in response"
                            )
                            found = False
                            break
                    if not found:
                        continue
                    target_val = curr

            res = match_pattern(target_val, expected_pattern)
            if not res:
                errors.append(
                    f"Match failed for '{target_path or 'response'}': {res.error}"
                )

        return ScenarioResult(
            name=scenario.name,
            passed=len(errors) == 0,
            status_code=status_code,
            response=response_body,
            errors=errors,
        )


def parse_karate_feature(feature_text: str) -> List[KarateScenario]:
    """Parse simplified Karate DSL feature text into KarateScenario objects."""
    scenarios = []
    current_scenario: Optional[KarateScenario] = None

    for line in feature_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("Scenario:"):
            scenario_name = line[9:].strip()
            current_scenario = KarateScenario(name=scenario_name)
            scenarios.append(current_scenario)
            continue

        if current_scenario is None:
            continue

        if line.startswith("Given path "):
            current_scenario.path(line[11:].strip())
        elif line.startswith("When method "):
            current_scenario.method(line[12:].strip())
        elif line.startswith("Then status "):
            current_scenario.status(int(line[12:].strip()))
        elif line.startswith("And header "):
            kv = line[11:].strip().split("=", 1)
            if len(kv) == 2:
                current_scenario.header(kv[0].strip(), kv[1].strip())
        elif "match " in line and "==" in line:
            parts = line.split("match ", 1)[1].split("==", 1)
            target = parts[0].strip()
            pattern_str = parts[1].strip()
            try:
                pattern_val = json.loads(pattern_str)
            except Exception:
                pattern_val = pattern_str.strip('"\'')
            current_scenario.match(target, pattern_val)

    return scenarios
