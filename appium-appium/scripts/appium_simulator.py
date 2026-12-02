"""Appium-inspired cross-platform test automation simulator.

Applies mobile/desktop test automation patterns: capability parsing,
WebDriver-like fluent session commands, wait/retry logic, and page-object
pattern simulations for offline testing.
"""

import time
from typing import Any, Callable, Dict, List, Optional


class SessionCapabilities:
    """Manages desired capabilities for a simulated automation session."""

    def __init__(self, caps: Optional[Dict[str, Any]] = None) -> None:
        self.caps: Dict[str, Any] = caps or {}
        if "platformName" not in self.caps:
            self.caps["platformName"] = "Android"
        if "automationName" not in self.caps:
            self.caps["automationName"] = "UiAutomator2"

    def get(self, key: str, default: Any = None) -> Any:
        return self.caps.get(key, default)


class WebElement:
    """Represents a located element in the automation hierarchy."""

    def __init__(self, element_id: str, locator: str, value: str, attributes: Optional[Dict[str, Any]] = None) -> None:
        self.element_id = element_id
        self.locator = locator
        self.value = value
        self.attributes = attributes or {}
        self.displayed = True
        self.enabled = True

    def click(self) -> "WebElement":
        if not self.enabled:
            raise ElementNotInteractableError(f"Element {self.element_id} is not enabled.")
        return self

    def send_keys(self, text: str) -> "WebElement":
        if not self.enabled:
            raise ElementNotInteractableError(f"Element {self.element_id} is not enabled.")
        self.attributes["text"] = text
        return self

    py_get_attribute = lambda self, name: self.attributes.get(name)


class NoSuchElementError(Exception):
    """Raised when an element cannot be found."""
    pass


class ElementNotInteractableError(Exception):
    """Raised when an element is disabled or hidden."""
    pass


class WebDriverSession:
    """Simulates a W3C WebDriver session with explicit wait and find capabilities."""

    def __init__(self, capabilities: SessionCapabilities, dom_tree: Optional[List[WebElement]] = None) -> None:
        self.capabilities = capabilities
        self.dom_tree = dom_tree or []
        self.command_log: List[str] = []

    def find_element(self, locator: str, value: str) -> WebElement:
        self.command_log.append(f"find_element({locator}={value})")
        for el in self.dom_tree:
            if el.locator == locator and el.value == value:
                if el.displayed:
                    return el
        raise NoSuchElementError(f"Could not find element with {locator}='{value}'")

    def find_elements(self, locator: str, value: str) -> List[WebElement]:
        self.command_log.append(f"find_elements({locator}={value})")
        results = []
        for el in self.dom_tree:
            if el.locator == locator and el.value == value:
                if el.displayed:
                    results.append(el)
        return results

    def wait_for(self, condition: Callable[["WebDriverSession"], Any], timeout_sec: float = 2.0, poll_freq: float = 0.05) -> Any:
        """Wait and retry helper patterned after WebDriverWait."""
        end_time = time.time() + timeout_sec
        last_exc: Optional[Exception] = None
        while time.time() < end_time:
            try:
                res = condition(self)
                if res:
                    return res
            except (NoSuchElementError, ElementNotInteractableError) as e:
                last_exc = e
            time.sleep(poll_freq)
        raise TimeoutError(f"Condition timed out after {timeout_sec}s. Last error: {last_exc}")


class PageObjectBase:
    """Base class for Page Object pattern implementation."""

    def __init__(self, driver: WebDriverSession) -> None:
        self.driver = driver
        self.on_load()

    def on_load(self) -> None:
        """Hook called when page loads to verify current context."""
        pass


class LoginSamplePage(PageObjectBase):
    """Sample Page Object for a mobile/desktop login screen."""

    def on_load(self) -> None:
        # Wait for username field to be present upon load
        self.driver.wait_for(lambda d: d.find_element("accessibility id", "username-input"))

    def login(self, username: str, password: str) -> None:
        user_el = self.driver.find_element("accessibility id", "username-input")
        user_el.send_keys(username)

        pass_el = self.driver.find_element("accessibility id", "password-input")
        pass_el.send_keys(password)

        login_btn = self.driver.find_element("accessibility id", "login-button")
        login_btn.click()
