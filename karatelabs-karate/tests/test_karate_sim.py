import sys

sys.path.insert(0, "scripts")

import pytest
from karate_sim import (
    KarateRunner,
    KarateScenario,
    MockApiServer,
    match_pattern,
    parse_karate_feature,
)


def test_match_pattern_primitives():
    assert match_pattern(100, 100)
    assert match_pattern("hello", "hello")
    assert not match_pattern("hello", "world")
    assert not match_pattern(100, "100")


def test_match_pattern_fuzzy_types():
    assert match_pattern("text", "#string")
    assert not match_pattern(123, "#string")

    assert match_pattern(42, "#number")
    assert match_pattern(3.14, "#number")
    assert not match_pattern("42", "#number")
    assert not match_pattern(True, "#number")

    assert match_pattern(True, "#boolean")
    assert match_pattern(False, "#boolean")
    assert not match_pattern(1, "#boolean")

    assert match_pattern([1, 2], "#array")
    assert not match_pattern({"a": 1}, "#array")

    assert match_pattern({"a": 1}, "#object")
    assert not match_pattern([1, 2], "#object")

    assert match_pattern("anything", "#present")
    assert match_pattern(0, "#present")
    assert not match_pattern(None, "#present")

    assert match_pattern("anything", "#ignore")
    assert match_pattern(None, "#ignore")


def test_match_pattern_regex():
    assert match_pattern("user@example.com", r"#regex ^[a-z]+@[a-z]+\.[a-z]+$")
    assert not match_pattern("invalid-email", r"#regex ^[a-z]+@[a-z]+\.[a-z]+$")
    assert not match_pattern(None, r"#regex ^[0-9]+$")


def test_match_pattern_typed_array():
    assert match_pattern([1, 2, 3], "#array #number")
    assert not match_pattern([1, "2", 3], "#array #number")
    assert not match_pattern("not a list", "#array #number")


def test_match_pattern_dict_and_list():
    schema = {
        "id": "#number",
        "name": "#string",
        "active": "#boolean",
        "tags": "#array #string",
        "optional": "#ignore",
    }
    actual_valid = {
        "id": 101,
        "name": "Alice",
        "active": True,
        "tags": ["admin", "dev"],
    }
    actual_invalid = {
        "id": "101",
        "name": "Alice",
        "active": True,
        "tags": ["admin", 123],
    }

    assert match_pattern(actual_valid, schema)
    res = match_pattern(actual_invalid, schema)
    assert not res
    assert "At key 'id'" in res.error or "At key 'tags'" in res.error


def test_karate_scenario_builder():
    scenario = (
        KarateScenario("Get User Profile")
        .path("/users/42")
        .method("GET")
        .header("Authorization", "Bearer secret")
        .status(200)
        .match("response", {"id": 42, "name": "#string"})
    )

    assert scenario.name == "Get User Profile"
    assert scenario.req_path == "/users/42"
    assert scenario.req_method == "GET"
    assert scenario.req_headers["Authorization"] == "Bearer secret"
    assert scenario.exp_status == 200
    assert len(scenario.matches) == 1


def test_karate_runner_execution():
    server = MockApiServer()

    def user_handler(headers, body):
        if headers.get("Authorization") != "Bearer token123":
            return 401, {"error": "Unauthorized"}
        return 200, {"id": 42, "username": "karate_dev", "role": "admin"}

    server.add_route("GET", "/api/user", user_handler)

    runner = KarateRunner(server)

    scenario_pass = (
        KarateScenario("Valid Auth")
        .path("/api/user")
        .method("GET")
        .header("Authorization", "Bearer token123")
        .status(200)
        .match("response", {"id": 42, "username": "#string", "role": "admin"})
    )

    res_pass = runner.execute(scenario_pass)
    assert res_pass.passed
    assert res_pass.status_code == 200

    scenario_fail_status = (
        KarateScenario("Invalid Auth").path("/api/user").method("GET").status(200)
    )
    res_fail = runner.execute(scenario_fail_status)
    assert not res_fail.passed
    assert "Status mismatch" in res_fail.errors[0]


def test_parse_karate_feature():
    feature_dsl = """
    # Feature file comment
    Feature: User Endpoint Test

    Scenario: Retrieve User Info
      Given path /users/10
      When method GET
      Then status 200
      And match response == {"id": 10, "status": "#string"}
    """

    server = MockApiServer()
    server.add_route(
        "GET", "/users/10", lambda h, b: (200, {"id": 10, "status": "active"})
    )

    scenarios = parse_karate_feature(feature_dsl)
    assert len(scenarios) == 1

    runner = KarateRunner(server)
    res = runner.execute(scenarios[0])
    assert res.passed
    assert res.response == {"id": 10, "status": "active"}
