import sys
import pytest

sys.path.insert(0, "scripts")

from podinfo_sim import (
    PodinfoSimulator,
    PodinfoConfig,
    PodcliChecker,
    MicroserviceTestGenerator,
)


@pytest.fixture
def podinfo():
    return PodinfoSimulator("frontend-pod", PodinfoConfig(hostname="pod-abc-123", version="6.4.0"))


def test_basic_endpoints(podinfo):
    # Info endpoint
    res = podinfo.handle_request("GET", "/api/info")
    assert res.status_code == 200
    assert res.body["name"] == "frontend-pod"
    assert res.body["hostname"] == "pod-abc-123"
    assert res.body["requests"] == 1

    # Health & Readiness defaults
    assert podinfo.handle_request("GET", "/healthz").status_code == 200
    assert podinfo.handle_request("GET", "/readyz").status_code == 200

    # Echo endpoint
    echo_res = podinfo.handle_request("POST", "/api/echo", headers={"x-request-id": "req-100"}, body={"msg": "hello"})
    assert echo_res.status_code == 200
    assert echo_res.body["method"] == "POST"
    assert echo_res.body["trace_id"] == "req-100"
    assert echo_res.body["body"] == {"msg": "hello"}

    # Dynamic status endpoint
    assert podinfo.handle_request("GET", "/api/status/404").status_code == 404
    assert podinfo.handle_request("GET", "/api/status/503").status_code == 503

    # Unknown route
    assert podinfo.handle_request("GET", "/api/unknown").status_code == 404


def test_health_check_states(podinfo):
    # Test unhealthy liveness
    podinfo.set_healthy(False)
    res_liveness = podinfo.handle_request("GET", "/healthz")
    assert res_liveness.status_code == 500
    assert res_liveness.body["status"] == "unhealthy"

    # Test unready state
    podinfo.set_ready(False)
    res_readiness = podinfo.handle_request("GET", "/readyz")
    assert res_readiness.status_code == 503
    assert res_readiness.body["status"] == "not ready"


def test_podcli_checker_retry_logic(podinfo):
    # Initially healthy
    result = PodcliChecker.check_health(podinfo, path="/readyz", retries=3)
    assert result.success is True
    assert result.status_code == 200
    assert result.attempts == 1

    # Unready failure
    podinfo.set_ready(False)
    result_fail = PodcliChecker.check_health(podinfo, path="/readyz", retries=3, backoff=0.001)
    assert result_fail.success is False
    assert result_fail.status_code == 503
    assert result_fail.attempts == 3
    assert "HTTP 503" in result_fail.error


def test_fault_injection(podinfo):
    podinfo.set_faults(error_rate=1.0, status_code=502)
    res = podinfo.handle_request("GET", "/api/info")
    assert res.status_code == 502
    assert res.body["message"] == "Fault injected"


def test_trace_propagation_and_chaining():
    frontend = PodinfoSimulator("frontend")
    backend1 = PodinfoSimulator("backend-auth")
    backend2 = PodinfoSimulator("backend-db")

    frontend.add_backend(backend1)
    frontend.add_backend(backend2)

    success, visited = PodcliChecker.verify_trace_propagation(frontend, "trace-abc-xyz")
    assert success is True
    assert visited == ["frontend", "backend-auth", "backend-db"]


def test_resilience_matrix_generator():
    frontend = PodinfoSimulator("frontend")
    backend = PodinfoSimulator("backend")
    matrix = MicroserviceTestGenerator.generate_resilience_matrix([frontend, backend])
    assert len(matrix) == 8
    assert matrix[0]["service"] == "frontend"
    assert matrix[0]["type"] == "health"
    assert matrix[4]["service"] == "backend"
