"""
ARTEMIS Simulator: Reactive Android Automation & Diagnostic Test Runner.
Simulates natural language / step-based UI automation, multimodal element targeting,
observe-and-act loops with retries, and diagnostic report generation inspired by google/artemis.
"""

from dataclasses import dataclass, field
from enum import Enum
import re
from typing import Any, Dict, List, Optional, Tuple


class ActionType(Enum):
    CLICK = "click"
    TYPE_TEXT = "type_text"
    ASSERT_TEXT = "assert_text"
    ASSERT_VISIBLE = "assert_visible"
    WAIT_FOR_ELEMENT = "wait_for_element"


@dataclass
class UIElement:
    element_id: str
    text: str = ""
    resource_id: str = ""
    bounds: Tuple[int, int, int, int] = (0, 0, 100, 100)  # x1, y1, x2, y2
    clickable: bool = True
    visible: bool = True
    enabled: bool = True


@dataclass
class UIState:
    screen_name: str
    elements: List[UIElement] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)

    def find_element_by_id(self, elem_id: str) -> Optional[UIElement]:
        for el in self.elements:
            if el.element_id == elem_id or el.resource_id == elem_id:
                return el
        return None

    def find_element_by_text(self, text: str, exact: bool = False) -> Optional[UIElement]:
        for el in self.elements:
            if exact and el.text == text:
                return el
            elif not exact and text.lower() in el.text.lower():
                return el
        return None


class TargetSelector:
    """Multimodal selector strategy: exact ID -> resource ID -> exact text -> partial text -> regex match."""

    def __init__(self, query: str):
        self.query = query

    def resolve(self, state: UIState) -> Optional[UIElement]:
        if not state.elements:
            return None

        # 1. Exact element_id match
        for el in state.elements:
            if el.element_id == self.query:
                return el

        # 2. Exact resource_id match
        for el in state.elements:
            if el.resource_id == self.query:
                return el

        # 3. Exact text match
        for el in state.elements:
            if el.text == self.query:
                return el

        # 4. Partial text match (case-insensitive)
        for el in state.elements:
            if self.query.lower() in el.text.lower():
                return el

        # 5. Regex fallback match
        try:
            pattern = re.compile(self.query, re.IGNORECASE)
            for el in state.elements:
                if pattern.search(el.text) or pattern.search(el.element_id):
                    return el
        except re.error:
            pass

        return None


@dataclass
class Step:
    name: str
    action_type: ActionType
    target_query: str
    text_input: Optional[str] = None
    expected_text: Optional[str] = None


@dataclass
class StepResult:
    step_name: str
    action_type: str
    target_query: str
    success: bool
    attempts: int
    message: str
    screen_name: str


class MockAndroidDevice:
    """Simulates an Android device environment with reactive UI state transitions."""

    def __init__(self, initial_state: UIState):
        self.current_state = initial_state
        self.screens: Dict[str, UIState] = {initial_state.screen_name: initial_state}
        self.logcat: List[str] = ["System booted", f"Initial screen: {initial_state.screen_name}"]
        self.transitions: Dict[Tuple[str, str], str] = {}  # (screen_name, target_query) -> new_screen_name
        self.typed_values: Dict[str, str] = {}

    def add_screen(self, state: UIState):
        self.screens[state.screen_name] = state

    def register_transition(self, from_screen: str, target: str, to_screen: str):
        self.transitions[(from_screen, target)] = to_screen

    def get_current_state(self) -> UIState:
        return self.current_state

    def log(self, message: str):
        self.logcat.append(message)

    def execute_action(self, action_type: ActionType, target_query: str, payload: Optional[str] = None) -> Tuple[bool, str]:
        selector = TargetSelector(target_query)
        element = selector.resolve(self.current_state)

        if action_type in (ActionType.CLICK, ActionType.TYPE_TEXT, ActionType.ASSERT_VISIBLE):
            if not element:
                self.log(f"ERROR: Target '{target_query}' not found on screen '{self.current_state.screen_name}'")
                return False, f"Element '{target_query}' not found"

            if not element.visible:
                self.log(f"ERROR: Target '{target_query}' is not visible")
                return False, f"Element '{target_query}' is invisible"

        if action_type == ActionType.CLICK:
            if not element.clickable:
                self.log(f"ERROR: Element '{target_query}' is not clickable")
                return False, f"Element '{target_query}' is not clickable"

            self.log(f"Clicked on element: {element.element_id} ({element.text})")

            # Check for screen transition
            key_by_query = (self.current_state.screen_name, target_query)
            key_by_id = (self.current_state.screen_name, element.element_id)

            next_screen = self.transitions.get(key_by_query) or self.transitions.get(key_by_id)
            if next_screen and next_screen in self.screens:
                self.current_state = self.screens[next_screen]
                self.log(f"Navigated to screen: {next_screen}")
            return True, f"Successfully clicked '{target_query}'"

        elif action_type == ActionType.TYPE_TEXT:
            if payload is None:
                return False, "No text payload provided for type_text action"
            element.text = payload
            self.typed_values[element.element_id] = payload
            self.log(f"Typed '{payload}' into {element.element_id}")
            return True, f"Typed '{payload}' into {target_query}"

        elif action_type == ActionType.ASSERT_TEXT:
            if not element:
                return False, f"Element '{target_query}' not found for text assertion"
            if payload and payload not in element.text:
                return False, f"Expected text '{payload}' not in element text '{element.text}'"
            return True, f"Text assertion passed for '{target_query}'"

        elif action_type == ActionType.ASSERT_VISIBLE:
            return True, f"Element '{target_query}' is visible"

        elif action_type == ActionType.WAIT_FOR_ELEMENT:
            if element and element.visible:
                return True, f"Element '{target_query}' is ready"
            return False, f"Element '{target_query}' not ready yet"

        return False, f"Unsupported action type: {action_type}"


class ArtemisRunner:
    """Reactive observe-act-verify runner with retry loop and diagnostic report generation."""

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    def run_plan(self, device: MockAndroidDevice, plan: List[Step]) -> Dict[str, Any]:
        results: List[StepResult] = []
        overall_success = True

        for step in plan:
            success = False
            attempts = 0
            last_msg = ""

            for attempt in range(1, self.max_retries + 1):
                attempts = attempt
                payload = step.text_input if step.action_type == ActionType.TYPE_TEXT else step.expected_text
                ok, msg = device.execute_action(step.action_type, step.target_query, payload)
                last_msg = msg

                if ok:
                    success = True
                    break

            step_res = StepResult(
                step_name=step.name,
                action_type=step.action_type.value,
                target_query=step.target_query,
                success=success,
                attempts=attempts,
                message=last_msg,
                screen_name=device.get_current_state().screen_name,
            )
            results.append(step_res)

            if not success:
                overall_success = False
                device.log(f"Step '{step.name}' failed after {attempts} attempt(s): {last_msg}")
                break

        passed_count = sum(1 for r in results if r.success)
        failed_count = len(results) - passed_count

        return {
            "passed": overall_success,
            "total_steps": len(plan),
            "passed_steps": passed_count,
            "failed_steps": failed_count,
            "results": [
                {
                    "step_name": r.step_name,
                    "action_type": r.action_type,
                    "target_query": r.target_query,
                    "success": r.success,
                    "attempts": r.attempts,
                    "message": r.message,
                    "screen_name": r.screen_name,
                }
                for r in results
            ],
            "logcat": device.logcat,
        }
