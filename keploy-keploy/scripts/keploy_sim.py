"""
Keploy Simulator: An offline API Record & Replay test framework.
Simulates Keploy's eBPF/traffic capture & mock virtualizer in pure Python.
"""

import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Union, Callable
from enum import Enum


class KeployMode(str, Enum):
    RECORD = "RECORD"
    TEST = "TEST"
    OFF = "OFF"


class KeployMismatchError(Exception):
    """Raised when replayed request does not match recorded request."""
    pass


class TestCaseNotFoundError(Exception):
    """Raised when no matching recorded test case is found during replay."""
    pass


@dataclass
class HttpRequest:
    method: str
    url: str
    headers: Dict[str, str] = field(default_factory=dict)
    body: Any = None


@dataclass
class HttpResponse:
    status_code: int
    headers: Dict[str, str] = field(default_factory=dict)
    body: Any = None


@dataclass
class KeployTestCase:
    id: str
    name: str
    request: HttpRequest
    response: HttpResponse
    noise_fields: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "request": asdict(self.request),
            "response": asdict(self.response),
            "noise_fields": self.noise_fields,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KeployTestCase":
        return cls(
            id=data["id"],
            name=data["name"],
            request=HttpRequest(**data["request"]),
            response=HttpResponse(**data["response"]),
            noise_fields=data.get("noise_fields", []),
        )


def _strip_noise(data: Any, noise_fields: List[str]) -> Any:
    """Recursively removes noise fields (dynamic timestamps, UUIDs, etc.) from dicts/lists."""
    if isinstance(data, dict):
        return {
            k: _strip_noise(v, noise_fields)
            for k, v in data.items()
            if k not in noise_fields
        }
    elif isinstance(data, list):
        return [_strip_noise(item, noise_fields) for item in data]
    return data


class KeployEngine:
    """
    Main Keploy Record & Replay engine.
    Supports recording API interactions and replaying them deterministically in test mode.
    """

    def __init__(self, mode: Union[KeployMode, str] = KeployMode.RECORD):
        self.mode = KeployMode(mode)
        self.test_cases: List[KeployTestCase] = []
        self._replay_index: int = 0
        self.global_noise: List[str] = ["timestamp", "req_id", "created_at", "updated_at"]
        self.passed_tests: int = 0
        self.failed_tests: int = 0

    def set_mode(self, mode: Union[KeployMode, str]) -> None:
        self.mode = KeployMode(mode)
        self.reset_state()

    def reset_state(self) -> None:
        """Resets replay index and assertion statistics to prevent cross-test contamination."""
        self._replay_index = 0
        self.passed_tests = 0
        self.failed_tests = 0

    def add_noise_field(self, field_name: str) -> None:
        if field_name not in self.global_noise:
            self.global_noise.append(field_name)

    def record_interaction(
        self, name: str, request: HttpRequest, response: HttpResponse, noise_fields: Optional[List[str]] = None
    ) -> KeployTestCase:
        tc_id = f"test-{len(self.test_cases) + 1}"
        combined_noise = list(set(self.global_noise + (noise_fields or [])))
        tc = KeployTestCase(
            id=tc_id,
            name=name,
            request=request,
            response=response,
            noise_fields=combined_noise,
        )
        self.test_cases.append(tc)
        return tc

    def replay_interaction(self, request: HttpRequest) -> HttpResponse:
        if self._replay_index >= len(self.test_cases):
            self.failed_tests += 1
            raise TestCaseNotFoundError(
                f"No matching recorded test case for index {self._replay_index}."
            )

        tc = self.test_cases[self._replay_index]
        noise = list(set(self.global_noise + tc.noise_fields))

        if request.method.upper() != tc.request.method.upper() or request.url != tc.request.url:
            self.failed_tests += 1
            raise KeployMismatchError(
                f"Request mismatch: Expected {tc.request.method} {tc.request.url}, got {request.method} {request.url}"
            )

        actual_body = _strip_noise(request.body, noise)
        expected_body = _strip_noise(tc.request.body, noise)

        if actual_body != expected_body:
            self.failed_tests += 1
            raise KeployMismatchError(
                f"Body mismatch for {request.url}: Expected {expected_body}, got {actual_body}"
            )

        self.passed_tests += 1
        self._replay_index += 1
        return tc.response

    def handle_call(
        self,
        name: str,
        request: HttpRequest,
        actual_fetcher: Optional[Callable[[HttpRequest], HttpResponse]] = None,
    ) -> HttpResponse:
        """
        Executes an API call based on current mode:
        - RECORD: Calls actual_fetcher, records request/response, returns response.
        - TEST: Replays matching response from recorded test cases without calling actual_fetcher.
        - OFF: Calls actual_fetcher directly without recording or replaying.
        """
        if self.mode == KeployMode.RECORD:
            if actual_fetcher is None:
                raise ValueError("actual_fetcher is required in RECORD mode")
            response = actual_fetcher(request)
            self.record_interaction(name, request, response)
            return response
        elif self.mode == KeployMode.TEST:
            return self.replay_interaction(request)
        else:
            if actual_fetcher is None:
                raise ValueError("actual_fetcher is required in OFF mode")
            return actual_fetcher(request)

    def export_test_suite_json(self) -> str:
        data = {
            "version": "keploy/v1",
            "test_cases": [tc.to_dict() for tc in self.test_cases],
        }
        return json.dumps(data, indent=2)

    def import_test_suite_json(self, json_str: str) -> None:
        data = json.loads(json_str)
        tc_list = data.get("test_cases", [])
        self.test_cases = [KeployTestCase.from_dict(tc) for tc in tc_list]
        self.reset_state()

    def generate_report(self) -> Dict[str, Any]:
        return {
            "total_recorded": len(self.test_cases),
            "replayed_passed": self.passed_tests,
            "replayed_failed": self.failed_tests,
            "mode": self.mode.value,
        }
