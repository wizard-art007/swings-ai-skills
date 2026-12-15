import sys
import os
import pytest

# Ensure scripts/ is in sys.path as required by project rules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts")))

from testcafe_sim import Selector, expect, Page, TestController, TestCaseGenerator


def test_selector_creation():
    sel = Selector("#submit-btn", timeout_ms=2000)
    assert sel.css_selector == "#submit-btn"
    assert sel.timeout_ms == 2000
    sel.with_text("Submit")
    assert sel._text == "Submit"


def test_fluent_assertions_success():
    expect("hello world").contains("world")
    expect(42).eq(42)
    expect(True).ok()
    expect(None).not_.ok()
    expect("apple").not_.eq("orange")


def test_fluent_assertions_failure():
    with pytest.raises(AssertionError):
        expect(10).eq(20)

    with pytest.raises(AssertionError):
        expect(False).ok()

    with pytest.raises(AssertionError):
        expect("hello").not_.contains("hello")


def test_page_interactions():
    page = Page("https://example.com")
    btn = Selector("#btn").set_exists(True)
    page.register_element("#btn", btn)

    page.click("#btn")
    page.type_text("#btn", "new value")
    page.wait(500)

    assert page.url == "https://example.com"


def test_page_action_failure():
    page = Page("https://example.com")
    with pytest.raises(RuntimeError):
        page.click("#missing-element")


def test_test_controller_fixture():
    page = Page("https://app.test")
    btn = Selector("#submit").set_exists(True)
    page.register_element("#submit", btn)

    t = TestController(page)
    t.type_text("#submit", "data").click("#submit").wait(100)
    assert page.elements["#submit"]._text == "data"


def test_test_case_generator():
    suite = TestCaseGenerator.generate_login_suite("myapp")
    assert len(suite) == 2
    assert "successful login" in suite[0]["name"]
    assert suite[0]["steps"][0]["action"] == "navigate"
    assert suite[1]["expected"]["error"] == "Invalid credentials"
