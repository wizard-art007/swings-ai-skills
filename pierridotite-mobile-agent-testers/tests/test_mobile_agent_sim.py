import sys
from pathlib import Path

# Insert scripts folder into sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from mobile_agent_sim import (
    DeviceConfig,
    Persona,
    UIElement,
    Screen,
    Issue,
    MobileApp,
    MobileAgent,
    FleetRunner,
    create_default_personas,
)


def test_device_config_target_dp():
    ios_dev = DeviceConfig(platform="ios")
    android_dev = DeviceConfig(platform="android")

    assert ios_dev.min_touch_target_dp == 44
    assert android_dev.min_touch_target_dp == 48


def test_accessibility_audit_touch_target_and_missing_label():
    persona = Persona(
        id="a11y_tester",
        name="Accessibility Tester",
        device=DeviceConfig(platform="android", width=400, height=800),
    )
    agent = MobileAgent(persona)

    screen = Screen(
        screen_id="home",
        title="Home Screen",
        elements=[
            # Small interactive button (30x30 < 48dp on Android)
            UIElement(element_id="btn_back", role="button", text="<", bounds=(10, 10, 30, 30), clickable=True),
            # Icon button without text or content_description
            UIElement(element_id="icon_cart", role="icon", bounds=(350, 10, 48, 48), clickable=True),
            # Valid button
            UIElement(
                element_id="btn_ok",
                role="button",
                text="OK",
                content_description="Confirm action",
                bounds=(10, 100, 100, 50),
                clickable=True,
            ),
        ],
    )

    issues = agent.audit_screen(screen)
    a11y_issues = [i for i in issues if i.category == "accessibility"]

    # One for small touch target on btn_back, one for missing description on icon_cart
    assert len(a11y_issues) == 2
    small_target = next(i for i in a11y_issues if i.element_id == "btn_back")
    assert "smaller than minimum" in small_target.message

    missing_desc = next(i for i in a11y_issues if i.element_id == "icon_cart")
    assert "Missing accessibility label" in missing_desc.message


def test_layout_audit_bounds_overflow_with_font_scale():
    persona = Persona(
        id="scaled_user",
        name="Scaled User",
        device=DeviceConfig(platform="ios", width=320, height=568, font_scale=1.5),
    )
    agent = MobileAgent(persona)

    screen = Screen(
        screen_id="checkout",
        elements=[
            # x=200, width=100. Scaled: 200 + 100*1.5 = 350 > 320 -> overflow!
            UIElement(element_id="long_button", role="button", text="Proceed to Payment", bounds=(200, 50, 100, 50)),
        ],
    )

    issues = agent.audit_screen(screen)
    layout_issues = [i for i in issues if i.category == "layout"]
    assert len(layout_issues) == 1
    assert "overflows screen bounds" in layout_issues[0].message


def test_translation_audit_untranslated_tokens():
    persona = Persona(
        id="i18n_user",
        name="i18n User",
        device=DeviceConfig(platform="android", locale="de_DE"),
    )
    agent = MobileAgent(persona)

    screen = Screen(
        screen_id="profile",
        elements=[
            UIElement(element_id="header", role="text", text="{{user_greeting}}", bounds=(10, 10, 200, 40)),
            UIElement(element_id="badge", role="text", text="MISSING_LOCALE_KEY", bounds=(10, 60, 200, 40)),
            UIElement(element_id="ok_label", role="text", text="Willkommen", bounds=(10, 120, 200, 40)),
        ],
    )

    issues = agent.audit_screen(screen)
    trans_issues = [i for i in issues if i.category == "translation"]
    assert len(trans_issues) == 2
    el_ids = {i.element_id for i in trans_issues}
    assert el_ids == {"header", "badge"}


def test_broken_flow_disabled_element():
    persona = Persona(
        id="tester",
        name="Tester",
        device=DeviceConfig(platform="ios"),
        goals=["Continue"],
    )
    agent = MobileAgent(persona)

    screen1 = Screen(
        screen_id="form",
        title="Form",
        elements=[
            UIElement(element_id="btn_continue", role="button", text="Continue", enabled=False, clickable=True),
        ],
    )

    app = MobileApp(
        screens={"form": screen1},
        transitions={("form", "btn_continue"): "success"},
    )

    report = agent.run_flow(app, start_screen_id="form", target_goal="Success")
    assert not report.goal_achieved
    assert any(i.category == "broken_flow" and "disabled" in i.message for i in report.issues)


def test_successful_multi_screen_flow():
    persona = Persona(
        id="ios_user",
        name="iOS User",
        device=DeviceConfig(platform="ios"),
        goals=["Login", "View Cart"],
    )
    agent = MobileAgent(persona)

    screen_login = Screen(
        screen_id="login",
        title="Login Screen",
        elements=[
            UIElement(element_id="btn_login", role="button", text="Login", bounds=(50, 100, 100, 50), clickable=True),
        ],
    )
    screen_dashboard = Screen(
        screen_id="dashboard",
        title="Dashboard",
        elements=[
            UIElement(element_id="btn_cart", role="button", text="View Cart", bounds=(50, 100, 100, 50), clickable=True),
        ],
    )
    screen_cart = Screen(
        screen_id="cart",
        title="Cart Summary",
        elements=[
            UIElement(element_id="cart_title", role="text", text="Your Cart Items", bounds=(50, 50, 200, 50)),
        ],
    )

    app = MobileApp(
        screens={
            "login": screen_login,
            "dashboard": screen_dashboard,
            "cart": screen_cart,
        },
        transitions={
            ("login", "btn_login"): "dashboard",
            ("dashboard", "btn_cart"): "cart",
        },
    )

    report = agent.run_flow(app, start_screen_id="login", target_goal="Cart Summary")
    assert report.goal_achieved
    assert len(report.executed_steps) == 3


def test_fleet_runner_multi_agent():
    personas = create_default_personas()
    assert len(personas) == 3

    screen1 = Screen(
        screen_id="welcome",
        title="Welcome",
        elements=[
            UIElement(element_id="btn_next", role="button", text="Continue", bounds=(10, 10, 50, 50), clickable=True),
            UIElement(element_id="untrans", role="text", text="MISSING_TAG", bounds=(10, 80, 100, 30)),
        ],
    )
    screen2 = Screen(
        screen_id="checkout",
        title="Checkout",
        elements=[
            UIElement(element_id="title", role="text", text="Finish Checkout", bounds=(10, 10, 100, 30)),
        ],
    )

    app = MobileApp(
        screens={"welcome": screen1, "checkout": screen2},
        transitions={("welcome", "btn_next"): "checkout"},
    )

    fleet = FleetRunner(app)
    results = fleet.run_fleet(personas, start_screen_id="welcome", goal="Checkout")

    assert results["total_agents"] == 3
    assert results["goals_achieved"] == 3
    assert results["issues_by_category"]["translation"] >= 3  # All personas detected untranslated text
