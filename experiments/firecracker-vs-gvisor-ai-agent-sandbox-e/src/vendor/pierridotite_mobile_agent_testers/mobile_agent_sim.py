"""Simulated mobile exploratory testing agent inspired by pierridotite/mobile-agent-testers.

Simulates persona-driven mobile agents testing iOS and Android app screen graphs,
evaluating UI flows, accessibility targets, layout overflows, and localization defects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class DeviceConfig:
    platform: str  # "ios" or "android"
    width: int = 390
    height: int = 844
    locale: str = "en_US"
    font_scale: float = 1.0
    high_contrast: bool = False

    @property
    def min_touch_target_dp(self) -> int:
        return 44 if self.platform.lower() == "ios" else 48


@dataclass
class Persona:
    id: str
    name: str
    device: DeviceConfig
    goals: List[str] = field(default_factory=list)
    patience: int = 5


@dataclass
class UIElement:
    element_id: str
    role: str  # "button", "text", "input", "image", "icon"
    text: str = ""
    bounds: Tuple[int, int, int, int] = (0, 0, 50, 50)  # (x, y, width, height)
    content_description: Optional[str] = None
    enabled: bool = True
    visible: bool = True
    clickable: bool = False

    @property
    def is_interactive(self) -> bool:
        return self.clickable or self.role in {"button", "input", "icon"}


@dataclass
class Screen:
    screen_id: str
    title: str = ""
    elements: List[UIElement] = field(default_factory=list)

    def find_element(self, element_id: str) -> Optional[UIElement]:
        for el in self.elements:
            if el.element_id == element_id:
                return el
        return None

    def find_by_text(self, text_query: str) -> Optional[UIElement]:
        q = text_query.strip().lower()
        for el in self.elements:
            if q in el.text.lower() or (el.content_description and q in el.content_description.lower()):
                return el
        return None


@dataclass
class Issue:
    category: str  # "broken_flow", "translation", "layout", "accessibility"
    severity: str  # "critical", "warning", "info"
    message: str
    screen_id: str
    element_id: Optional[str] = None


@dataclass
class AgentStepResult:
    step_number: int
    screen_id: str
    action: str
    target_id: Optional[str]
    success: bool
    detail: str


@dataclass
class AgentReport:
    persona_id: str
    platform: str
    executed_steps: List[AgentStepResult] = field(default_factory=list)
    issues: List[Issue] = field(default_factory=list)
    goal_achieved: bool = False

    def issues_by_category(self, category: str) -> List[Issue]:
        return [i for i in self.issues if i.category == category]


class MobileApp:
    """Mock mobile application state graph."""

    def __init__(self, screens: Dict[str, Screen], transitions: Optional[Dict[Tuple[str, str], str]] = None):
        self.screens = screens
        # transitions: (current_screen_id, clicked_element_id) -> next_screen_id
        self.transitions = transitions or {}

    def get_screen(self, screen_id: str) -> Optional[Screen]:
        return self.screens.get(screen_id)

    def transition(self, current_screen_id: str, element_id: str) -> Optional[str]:
        return self.transitions.get((current_screen_id, element_id))


class MobileAgent:
    """Exploratory AI agent tester emulating a user persona."""

    def __init__(self, persona: Persona):
        self.persona = persona

    def audit_screen(self, screen: Screen) -> List[Issue]:
        issues: List[Issue] = []
        min_target = self.persona.device.min_touch_target_dp
        scale = self.persona.device.font_scale
        untranslated_pattern = re.compile(r"(\{\{.*?\}\}|^[A-Z0-9_]{4,}$|^MISSING_)")

        for el in screen.elements:
            x, y, w, h = el.bounds
            scaled_w = int(w * (scale if el.role in {"text", "button"} else 1.0))
            scaled_h = int(h * (scale if el.role in {"text", "button"} else 1.0))

            # 1. Accessibility Checks
            if el.is_interactive:
                if w < min_target or h < min_target:
                    issues.append(
                        Issue(
                            category="accessibility",
                            severity="warning",
                            message=f"Touch target ({w}x{h}dp) smaller than minimum ({min_target}dp) on {self.persona.device.platform}",
                            screen_id=screen.screen_id,
                            element_id=el.element_id,
                        )
                    )
            if (el.role in {"image", "icon"} or (el.is_interactive and not el.text)) and not el.content_description:
                issues.append(
                    Issue(
                        category="accessibility",
                        severity="warning",
                        message="Missing accessibility label/content description",
                        screen_id=screen.screen_id,
                        element_id=el.element_id,
                    )
                )

            # 2. Layout Checks
            if (x + scaled_w) > self.persona.device.width or (y + scaled_h) > self.persona.device.height:
                issues.append(
                    Issue(
                        category="layout",
                        severity="critical",
                        message=f"Element overflows screen bounds ({x + scaled_w}x{y + scaled_h} exceeds {self.persona.device.width}x{self.persona.device.height})",
                        screen_id=screen.screen_id,
                        element_id=el.element_id,
                    )
                )

            # 3. Translation Checks
            if el.text and untranslated_pattern.search(el.text.strip()):
                issues.append(
                    Issue(
                        category="translation",
                        severity="critical",
                        message=f"Possible missing translation token found: '{el.text}'",
                        screen_id=screen.screen_id,
                        element_id=el.element_id,
                    )
                )

        return issues

    def run_flow(self, app: MobileApp, start_screen_id: str, target_goal: str) -> AgentReport:
        report = AgentReport(persona_id=self.persona.id, platform=self.persona.device.platform)
        current_screen_id = start_screen_id
        step = 0
        seen_screens: Set[str] = set()

        while step < self.persona.patience:
            step += 1
            screen = app.get_screen(current_screen_id)
            if not screen:
                report.issues.append(
                    Issue(
                        category="broken_flow",
                        severity="critical",
                        message=f"Screen {current_screen_id} not found in application",
                        screen_id=current_screen_id,
                    )
                )
                report.executed_steps.append(
                    AgentStepResult(step, current_screen_id, "screen_load", None, False, "Screen missing")
                )
                break

            # Audit screen if newly visited
            if current_screen_id not in seen_screens:
                issues = self.audit_screen(screen)
                report.issues.extend(issues)
                seen_screens.add(current_screen_id)

            # Check if target goal is met
            if target_goal.lower() in screen.title.lower() or screen.find_by_text(target_goal):
                report.goal_achieved = True
                report.executed_steps.append(
                    AgentStepResult(step, current_screen_id, "reach_goal", None, True, f"Goal '{target_goal}' satisfied")
                )
                break

            # Choose action towards goal: look for interactive element matching goals
            chosen_el = None
            for goal_keyword in self.persona.goals:
                candidate = screen.find_by_text(goal_keyword)
                if candidate and candidate.is_interactive:
                    chosen_el = candidate
                    break

            # If no direct goal match, choose first clickable element
            if not chosen_el:
                clickables = [e for e in screen.elements if e.is_interactive]
                if clickables:
                    chosen_el = clickables[0]

            if not chosen_el:
                report.issues.append(
                    Issue(
                        category="broken_flow",
                        severity="critical",
                        message="Stuck: no interactive elements available to progress flow",
                        screen_id=current_screen_id,
                    )
                )
                report.executed_steps.append(
                    AgentStepResult(step, current_screen_id, "interact", None, False, "No clickable elements")
                )
                break

            if not chosen_el.enabled:
                report.issues.append(
                    Issue(
                        category="broken_flow",
                        severity="critical",
                        message=f"Target element '{chosen_el.element_id}' is disabled, blocking flow",
                        screen_id=current_screen_id,
                        element_id=chosen_el.element_id,
                    )
                )
                report.executed_steps.append(
                    AgentStepResult(step, current_screen_id, "tap", chosen_el.element_id, False, "Element disabled")
                )
                break

            next_screen = app.transition(current_screen_id, chosen_el.element_id)
            if not next_screen:
                report.issues.append(
                    Issue(
                        category="broken_flow",
                        severity="warning",
                        message=f"No transition mapped for tap on element '{chosen_el.element_id}'",
                        screen_id=current_screen_id,
                        element_id=chosen_el.element_id,
                    )
                )
                report.executed_steps.append(
                    AgentStepResult(step, current_screen_id, "tap", chosen_el.element_id, False, "Dead-end transition")
                )
                break

            report.executed_steps.append(
                AgentStepResult(step, current_screen_id, "tap", chosen_el.element_id, True, f"Navigated to {next_screen}")
            )
            current_screen_id = next_screen

        return report


class FleetRunner:
    """Executes multiple agent personas across iOS and Android configurations."""

    def __init__(self, app: MobileApp):
        self.app = app

    def run_fleet(self, personas: List[Persona], start_screen_id: str, goal: str) -> Dict[str, Any]:
        reports: List[AgentReport] = []
        for p in personas:
            agent = MobileAgent(p)
            report = agent.run_flow(self.app, start_screen_id, goal)
            reports.append(report)

        all_issues: List[Issue] = []
        for r in reports:
            all_issues.extend(r.issues)

        summary = {
            "total_agents": len(personas),
            "goals_achieved": sum(1 for r in reports if r.goal_achieved),
            "issues_count": len(all_issues),
            "issues_by_category": {
                "broken_flow": len([i for i in all_issues if i.category == "broken_flow"]),
                "layout": len([i for i in all_issues if i.category == "layout"]),
                "translation": len([i for i in all_issues if i.category == "translation"]),
                "accessibility": len([i for i in all_issues if i.category == "accessibility"]),
            },
            "reports": reports,
        }
        return summary


def create_default_personas() -> List[Persona]:
    """Provides representative iOS and Android test personas."""
    return [
        Persona(
            id="ios_standard",
            name="iOS Standard User",
            device=DeviceConfig(platform="ios", width=390, height=844, font_scale=1.0),
            goals=["Login", "Continue", "Checkout"],
        ),
        Persona(
            id="android_large_text",
            name="Android High Accessibility User",
            device=DeviceConfig(platform="android", width=412, height=915, font_scale=1.5, high_contrast=True),
            goals=["Login", "Continue", "Checkout"],
        ),
        Persona(
            id="ios_compact",
            name="iOS Mini User",
            device=DeviceConfig(platform="ios", width=360, height=780, font_scale=1.2),
            goals=["Continue", "Submit"],
        ),
    ]
