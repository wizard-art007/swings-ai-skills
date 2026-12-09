"""TestCafe-inspired offline E2E test automation and assertion simulator in Python.

Applies concepts from DevExpress TestCafe: fluent assertions, test fixture
structuring, page-object modelling, retry/wait handling, and test-case generation.
"""

import time
import requests
from typing import List, Callable, Any, Optional, Dict


class Selector:
    """Simulates TestCafe Selector for querying elements on a simulated page."""

    def __init__(self, css_selector: str, timeout_ms: int = 1000):
        self.css_selector = css_selector
        self.timeout_ms = timeout_ms
        self._exists = True
        self._visible = True
        self._text = ""

    def with_text(self, text: str) -> "Selector":
        self._text = text
        return self

    def set_exists(self, exists: bool) -> "Selector":
        self._exists = exists
        return self

    def set_visible(self, visible: bool) -> "Selector":
        self._visible = visible
        return self


class Assertion:
    """Fluent assertion builder inspired by TestCafe testing capabilities."""

    def __init__(self, actual: Any):
        self.actual = actual
        self._negated = False

    @property
    def not_(self) -> "Assertion":
        self._negated = not self._negated
        return self

    def eq(self, expected: Any) -> "Assertion":
        cond = (self.actual == expected)
        if self._negated:
            if cond:
                raise AssertionError(f"Expected {self.actual!r} NOT to equal {expected!r}")
        else:
            if not cond:
                raise AssertionError(f"Expected {self.actual!r} to equal {expected!r}")
        return self

    def ok(self) -> "Assertion":
        cond = bool(self.actual)
        if self._negated:
            if cond:
                raise AssertionError(f"Expected {self.actual!r} NOT to be truthy")
        else:
            if not cond:
                raise AssertionError(f"Expected {self.actual!r} to be truthy")
        return self

    def contains(self, substring: str) -> "Assertion":
        cond = substring in str(self.actual)
        if self._negated:
            if cond:
                raise AssertionError(f"Expected {self.actual!r} NOT to contain {substring!r}")
        else:
            if not cond:
                raise AssertionError(f"Expected {self.actual!r} to contain {substring!r}")
        return self


def expect(actual: Any) -> Assertion:
    """Entry point for fluent assertions."""
    return Assertion(actual)


class Page:
    """Simulates a browser Page in TestCafe with actions, waits, and assertions."""

    def __init__(self, url: str):
        self.url = url
        self.cookies: Dict[str, str] = {}
        self.storage: Dict[str, str] = {}
        self.elements: Dict[str, Selector] = {}

    def register_element(self, selector: str, sel_obj: Selector) -> None:
        self.elements[selector] = sel_obj

    def navigate_to(self, url: str) -> "Page":
        self.url = url
        return self

    def click(self, selector: str) -> "Page":
        if selector not in self.elements or not self.elements[selector]._exists:
            raise RuntimeError(f"Action 'click' failed: Element '{selector}' not found.")
        return self

    def type_text(self, selector: str, text: str) -> "Page":
        if selector not in self.elements or not self.elements[selector]._exists:
            raise RuntimeError(f"Action 'type' failed: Element '{selector}' not found.")
        self.elements[selector]._text = text
        return self

    def wait(self, duration_ms: int) -> "Page":
        # Simulate wait time safely without heavy blocking in unit tests
        if duration_ms < 0:
            raise ValueError("Wait duration cannot be negative.")
        return self


class TestController:
    """Simulates the TestCafe test controller fixture passed to test functions."""

    def __init__(self, page: Page):
        self.page = page

    def click(self, selector: str) -> "TestController":
        self.page.click(selector)
        return self

    def type_text(self, selector: str, text: str) -> "TestController":
        self.page.type_text(selector, text)
        return self

    def wait(self, duration_ms: int) -> "TestController":
        self.page.wait(duration_ms)
        return self


class TestCaseGenerator:
    """Generates structured E2E test cases based on page specifications."""

    @staticmethod
    def generate_login_suite(app_name: str) -> List[Dict[str, Any]]:
        return [
            {
                "name": f"{app_name} - successful login",
                "steps": [
                    {"action": "navigate", "url": f"https://{app_name}.local/login"},
                    {"action": "type", "selector": "#username", "value": "admin"},
                    {"action": "type", "selector": "#password", "value": "secret"},
                    {"action": "click", "selector": "#login-btn"},
                ],
                "expected": {"url": f"https://{app_name}.local/dashboard"}
            },
            {
                "name": f"{app_name} - invalid credentials",
                "steps": [
                    {"action": "navigate", "url": f"https://{app_name}.local/login"},
                    {"action": "type", "selector": "#username", "value": "baduser"},
                    {"action": "type", "selector": "#password", "value": "wrong"},
                    {"action": "click", "selector": "#login-btn"},
                ],
                "expected": {"error": "Invalid credentials"}
            }
        ]
