"""
Podinfo Microservice Test Simulator & Health Checker.
Applies stefanprodan/podinfo design patterns (health checks, fault injection,
trace propagation, echo/info APIs, podcli-style verification) for testing microservices offline.
"""

import json
import random
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple


class PodinfoConfig:
    def __init__(self, hostname: str = "podinfo-7b9d79998-x2z9k", version: str = "6.4.0", env: Optional[Dict[str, str]] = None):
        self.hostname = hostname
        self.version = version
        self.env = env or {"PODINFO_UI_COLOR": "#34577c"}


class FaultInjectionConfig:
    def __init__(self, delay_seconds: float = 0.0, error_rate: float = 0.0, fault_status_code: int = 500):
        self.delay_seconds = delay_seconds
        self.error_rate = error_rate
        self.fault_status_code = fault_status_code


class PodinfoResponse:
    def __init__(self, status_code: int, headers: Dict[str, str], body: Dict[str, Any]):
        self.status_code = status_code
        self.headers = headers
        self.body = body

    def to_json(self) -> str:
        return json.dumps(self.body)


class PodinfoSimulator:
    def __init__(self, name: str = "podinfo", config: Optional[PodinfoConfig] = None):
        self.name = name
        self.config = config or PodinfoConfig()
        self.fault_config = FaultInjectionConfig()
        self.is_ready = True
        self.is_healthy = True
        self.backends: List["PodinfoSimulator"] = []
        self.request_count = 0

    def set_ready(self, ready: bool) -> None:
        self.is_ready = ready

    def set_healthy(self, healthy: bool) -> None:
        self.is_healthy = healthy

    def set_faults(self, delay: float = 0.0, error_rate: float = 0.0, status_code: int = 500) -> None:
        self.fault_config.delay_seconds = delay
        self.fault_config.error_rate = error_rate
        self.fault_config.fault_status_code = status_code

    def add_backend(self, backend: "PodinfoSimulator") -> None:
        self.backends.append(backend)

    def handle_request(
        self, method: str, path: str, headers: Optional[Dict[str, str]] = None, body: Optional[Any] = None
    ) -> PodinfoResponse:
        self.request_count += 1
        norm_headers = {k.lower(): v for k, v in (headers or {}).items()}

        # Fault injection: delay
        if self.fault_config.delay_seconds > 0:
            time.sleep(self.fault_config.delay_seconds)

        # Fault injection: error rate
        if self.fault_config.error_rate > 0 and random.random() < self.fault_config.error_rate:
            return PodinfoResponse(
                status_code=self.fault_config.fault_status_code,
                headers={"content-type": "application/json"},
                body={"message": "Fault injected", "status": self.fault_config.fault_status_code},
            )

        # Health endpoints
        if path == "/healthz":
            if not self.is_healthy:
                return PodinfoResponse(500, {"content-type": "application/json"}, {"status": "unhealthy"})
            return PodinfoResponse(200, {"content-type": "application/json"}, {"status": "OK"})

        if path == "/readyz":
            if not self.is_ready:
                return PodinfoResponse(503, {"content-type": "application/json"}, {"status": "not ready"})
            return PodinfoResponse(200, {"content-type": "application/json"}, {"status": "OK"})

        # Info endpoint
        if path == "/api/info":
            return PodinfoResponse(
                200,
                {"content-type": "application/json"},
                {
                    "hostname": self.config.hostname,
                    "version": self.config.version,
                    "name": self.name,
                    "requests": self.request_count,
                },
            )

        # Echo endpoint
        if path == "/api/echo":
            trace_id = norm_headers.get("x-request-id", str(uuid.uuid4()))
            res_body = {
                "name": self.name,
                "hostname": self.config.hostname,
                "version": self.config.version,
                "method": method.upper(),
                "headers": norm_headers,
                "body": body,
                "trace_id": trace_id,
            }
            return PodinfoResponse(
                200,
                {"content-type": "application/json", "x-request-id": trace_id},
                res_body,
            )

        # Headers endpoint
        if path == "/api/headers":
            return PodinfoResponse(200, {"content-type": "application/json"}, {"headers": norm_headers})

        # Dynamic delay endpoint
        if path.startswith("/api/delay/"):
            sec = float(path.split("/")[-1])
            time.sleep(sec)
            return PodinfoResponse(200, {"content-type": "application/json"}, {"delay": sec, "status": "OK"})

        # Dynamic status endpoint
        if path.startswith("/api/status/"):
            code = int(path.split("/")[-1])
            return PodinfoResponse(code, {"content-type": "application/json"}, {"status_code": code})

        # Chaining endpoint
        if path == "/api/chain":
            trace_id = norm_headers.get("x-request-id", f"trace-{uuid.uuid4().hex[:8]}")
            chain_headers = dict(norm_headers)
            chain_headers["x-request-id"] = trace_id

            backend_responses = []
            for backend in self.backends:
                b_res = backend.handle_request(method, "/api/echo", headers=chain_headers, body=body)
                backend_responses.append(
                    {
                        "backend": backend.name,
                        "status_code": b_res.status_code,
                        "response": b_res.body,
                    }
                )

            return PodinfoResponse(
                200,
                {"content-type": "application/json", "x-request-id": trace_id},
                {
                    "name": self.name,
                    "trace_id": trace_id,
                    "backends": backend_responses,
                },
            )

        return PodinfoResponse(404, {"content-type": "application/json"}, {"error": "Not Found", "path": path})


class HealthCheckResult:
    def __init__(self, success: bool, status_code: int, attempts: int, latency_ms: float, error: Optional[str] = None):
        self.success = success
        self.status_code = status_code
        self.attempts = attempts
        self.latency_ms = latency_ms
        self.error = error


class PodcliChecker:
    """Simulates podcli health checking, retries, and trace propagation verification."""

    @staticmethod
    def check_health(
        simulator: PodinfoSimulator, path: str = "/readyz", retries: int = 3, backoff: float = 0.001
    ) -> HealthCheckResult:
        start_time = time.time()
        last_status = 0
        last_error = None

        for attempt in range(1, retries + 1):
            res = simulator.handle_request("GET", path)
            last_status = res.status_code
            if res.status_code == 200:
                elapsed = (time.time() - start_time) * 1000
                return HealthCheckResult(True, 200, attempt, elapsed)
            else:
                last_error = f"HTTP {res.status_code}: {res.body.get('status', 'Error')}"
            if attempt < retries and backoff > 0:
                time.sleep(backoff)

        elapsed = (time.time() - start_time) * 1000
        return HealthCheckResult(False, last_status, retries, elapsed, error=last_error)

    @staticmethod
    def verify_trace_propagation(frontend: PodinfoSimulator, trace_id: str) -> Tuple[bool, List[str]]:
        headers = {"x-request-id": trace_id}
        res = frontend.handle_request("GET", "/api/chain", headers=headers)
        if res.status_code != 200:
            return False, []

        visited = [frontend.name]
        for backend_data in res.body.get("backends", []):
            b_resp = backend_data.get("response", {})
            if b_resp.get("trace_id") == trace_id:
                visited.append(backend_data.get("backend"))

        expected_count = 1 + len(frontend.backends)
        return len(visited) == expected_count, visited


class MicroserviceTestGenerator:
    """Generates test cases for microservice resilience testing."""

    @staticmethod
    def generate_resilience_matrix(simulators: List[PodinfoSimulator]) -> List[Dict[str, Any]]:
        test_cases = []
        for sim in simulators:
            test_cases.append(
                {"service": sim.name, "type": "health", "fault": "none", "expected_status": 200}
            )
            test_cases.append(
                {"service": sim.name, "type": "readiness", "fault": "unready", "expected_status": 503}
            )
            test_cases.append(
                {"service": sim.name, "type": "delay", "fault": "delay_0.05", "expected_status": 200}
            )
            test_cases.append(
                {"service": sim.name, "type": "fault_injection", "fault": "error_500", "expected_status": 500}
            )
        return test_cases
