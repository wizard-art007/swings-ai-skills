import sys
import os
import pytest

# Ensure scripts/ is in sys.path per instructions
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts")))

from appium_simulator import (
    SessionCapabilities,
    WebElement,
    WebDriverSession,
    NoSuchElementError,
    ElementNotInteractableError,
    LoginSamplePage,
)


def test_session_capabilities_defaults():
    caps = SessionCapabilities({"platformName": "iOS"})
    assert caps.get("platformName") == "iOS"
    assert caps.get("automationName") == "XCUITest" or caps.get("automationName") == "UiAutomator2"


def test_web_element_interactions():
    el = WebElement("elem-1", "accessibility id", "test-btn", {"text": "Click Me"})
    assert el.py_get_attribute("text") == "Click Me"
    
    el.click()
    el.send_keys("Updated Text")
    assert el.py_get_attribute("text") == "Updated Text"


def test_disabled_element_raises_error():
    el = WebElement("elem-2", "accessibility id", "disabled-btn")
    el.enabled = False
    with pytest.raises(ElementNotInteractableError):
        el.click()
    with pytest.raises(ElementNotInteractableError):
        el.send_keys("hello")


def test_webdriver_find_and_wait():
    dom = [
        WebElement("e1", "accessibility id", "username-input"),
        WebElement("e2", "accessibility id", "password-input"),
        WebElement("e3", "accessibility id", "login-button"),
    ]
    caps = SessionCapabilities({"platformName": "Android"})
    session = WebDriverSession(caps, dom)

    found = session.find_element("accessibility id", "username-input")
    assert found.element_id == "e1"

    with pytest.raises(NoSuchElementError):
        session.find_element("accessibility id", "nonexistent")

    # Test explicit wait helper
    result = session.wait_for(lambda s: s.find_element("accessibility id", "login-button"), timeout_sec=1.0)
    assert result.element_id == "e3"


def test_page_object_login_flow():
    dom = [
        WebElement("e1", "accessibility id", "username-input"),
        WebElement("e2", "accessibility id", "password-input"),
        WebElement("e3", "accessibility id", "login-button"),
    ]
    caps = SessionCapabilities({"platformName": "Android"})
    session = WebDriverSession(caps, dom)

    page = LoginSamplePage(session)
    page.login("test_user", "secret_pass")

    user_el = session.find_element("accessibility id", "username-input")
    pass_el = session.find_element("accessibility id", "password-input")

    assert user_el.py_get_attribute("text") == "test_user"
    assert pass_el.py_get_attribute("text") == "secret_pass"
    assert "find_element(accessibility id=username-input)" in session.command_log
