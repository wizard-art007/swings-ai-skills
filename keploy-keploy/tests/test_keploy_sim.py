import sys
import pytest

sys.path.insert(0, 'scripts')

from keploy_sim import (
    KeployEngine,
    KeployMode,
    HttpRequest,
    HttpResponse,
    KeployMismatchError,
    TestCaseNotFoundError,
)


def mock_external_service(request: HttpRequest) -> HttpResponse:
    if request.url == "https://api.example.com/users":
        return HttpResponse(
            status_code=201,
            headers={"content-type": "application/json"},
            body={"id": "usr_123", "name": request.body.get("name") if request.body else None, "status": "active"},
        )
    return HttpResponse(status_code=404, body={"error": "Not found"})


def test_record_and_replay_flow():
    engine = KeployEngine(mode=KeployMode.RECORD)

    req = HttpRequest(
        method="POST",
        url="https://api.example.com/users",
        body={"name": "Alice", "timestamp": "2026-12-24T12:00:00Z"},
    )

    # 1. Record mode
    resp = engine.handle_call("Create User", req, mock_external_service)
    assert resp.status_code == 201
    assert resp.body["id"] == "usr_123"
    assert len(engine.test_cases) == 1

    # 2. Switch to TEST mode
    engine.set_mode(KeployMode.TEST)

    # Replay call with slightly different timestamp (should pass because timestamp is noise)
    test_req = HttpRequest(
        method="POST",
        url="https://api.example.com/users",
        body={"name": "Alice", "timestamp": "2026-12-24T12:05:00Z"},
    )

    replayed_resp = engine.handle_call("Create User", test_req)
    assert replayed_resp.status_code == 201
    assert replayed_resp.body["name"] == "Alice"

    report = engine.generate_report()
    assert report["replayed_passed"] == 1
    assert report["replayed_failed"] == 0


def test_mismatch_detection():
    engine = KeployEngine(mode=KeployMode.RECORD)
    req = HttpRequest(method="GET", url="https://api.example.com/users")
    engine.handle_call("Get Users", req, mock_external_service)

    engine.set_mode(KeployMode.TEST)

    mismatched_req = HttpRequest(method="POST", url="https://api.example.com/users")
    with pytest.raises(KeployMismatchError):
        engine.handle_call("Get Users", mismatched_req)

    assert engine.failed_tests == 1


def test_export_import_json():
    engine = KeployEngine(mode=KeployMode.RECORD)
    req = HttpRequest(method="POST", url="https://api.example.com/users", body={"name": "Bob"})
    engine.handle_call("Create Bob", req, mock_external_service)

    json_data = engine.export_test_suite_json()
    assert "keploy/v1" in json_data
    assert "Create Bob" in json_data

    new_engine = KeployEngine(mode=KeployMode.TEST)
    new_engine.import_test_suite_json(json_data)

    test_req = HttpRequest(method="POST", url="https://api.example.com/users", body={"name": "Bob"})
    resp = new_engine.replay_interaction(test_req)
    assert resp.status_code == 201


def test_reset_state():
    engine = KeployEngine(mode=KeployMode.RECORD)
    req = HttpRequest(method="GET", url="https://api.example.com/users")
    engine.handle_call("Get Users", req, mock_external_service)

    engine.set_mode(KeployMode.TEST)
    engine.handle_call("Get Users", req)
    assert engine.passed_tests == 1

    engine.reset_state()
    assert engine.passed_tests == 0
    assert engine._replay_index == 0


def test_test_case_not_found():
    engine = KeployEngine(mode=KeployMode.TEST)
    req = HttpRequest(method="GET", url="https://api.example.com/empty")
    with pytest.raises(TestCaseNotFoundError):
        engine.replay_interaction(req)


def test_off_mode():
    engine = KeployEngine(mode=KeployMode.OFF)
    req = HttpRequest(method="POST", url="https://api.example.com/users", body={"name": "Charlie"})
    resp = engine.handle_call("Create Charlie", req, mock_external_service)

    assert resp.status_code == 201
    assert len(engine.test_cases) == 0
