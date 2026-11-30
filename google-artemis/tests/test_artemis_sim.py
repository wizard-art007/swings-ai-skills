import sys

sys.path.insert(0, "scripts")

from artemis_sim import (
    ActionType,
    ArtemisRunner,
    MockAndroidDevice,
    Step,
    TargetSelector,
    UIElement,
    UIState,
)


def create_sample_device():
    home_screen = UIState(
        screen_name="HomeScreen",
        elements=[
            UIElement(element_id="btn_maps", text="Google Maps", resource_id="com.google.maps:id/icon"),
            UIElement(element_id="search_box", text="Search here", clickable=True),
        ],
    )

    results_screen = UIState(
        screen_name="SearchResultsScreen",
        elements=[
            UIElement(element_id="route_title", text="Route to Destination", clickable=False),
            UIElement(element_id="btn_start_nav", text="Start Navigation", clickable=True),
        ],
    )

    device = MockAndroidDevice(home_screen)
    device.add_screen(results_screen)
    device.register_transition("HomeScreen", "btn_maps", "SearchResultsScreen")
    return device


def test_target_selector_resolution():
    state = UIState(
        screen_name="TestScreen",
        elements=[
            UIElement(element_id="btn_submit", text="Submit Form", resource_id="app.pkg:id/submit"),
            UIElement(element_id="txt_header", text="Welcome User"),
        ],
    )

    # Match by exact element_id
    sel1 = TargetSelector("btn_submit")
    res1 = sel1.resolve(state)
    assert res1 is not None
    assert res1.element_id == "btn_submit"

    # Match by resource_id
    sel2 = TargetSelector("app.pkg:id/submit")
    res2 = sel2.resolve(state)
    assert res2 is not None
    assert res2.element_id == "btn_submit"

    # Match by text substring
    sel3 = TargetSelector("Welcome")
    res3 = sel3.resolve(state)
    assert res3 is not None
    assert res3.element_id == "txt_header"

    # Non-existent query
    sel4 = TargetSelector("non_existent_element")
    assert sel4.resolve(state) is None


def test_mock_device_actions_and_navigation():
    device = create_sample_device()

    # Click maps button to navigate
    ok, msg = device.execute_action(ActionType.CLICK, "Google Maps")
    assert ok is True
    assert device.get_current_state().screen_name == "SearchResultsScreen"

    # Check state on new screen
    ok, msg = device.execute_action(ActionType.ASSERT_TEXT, "route_title", payload="Route to Destination")
    assert ok is True


def test_type_text_action():
    home_screen = UIState(
        screen_name="Home",
        elements=[UIElement(element_id="input_field", text="", clickable=True)],
    )
    device = MockAndroidDevice(home_screen)

    ok, msg = device.execute_action(ActionType.TYPE_TEXT, "input_field", payload="Coldplay - Yellow")
    assert ok is True
    assert device.typed_values["input_field"] == "Coldplay - Yellow"


def test_artemis_runner_successful_plan():
    device = create_sample_device()
    runner = ArtemisRunner(max_retries=2)

    plan = [
        Step(name="Open Maps", action_type=ActionType.CLICK, target_query="btn_maps"),
        Step(
            name="Verify Route Header",
            action_type=ActionType.ASSERT_TEXT,
            target_query="route_title",
            expected_text="Route to Destination",
        ),
        Step(name="Start Navigation", action_type=ActionType.CLICK, target_query="btn_start_nav"),
    ]

    report = runner.run_plan(device, plan)
    assert report["passed"] is True
    assert report["total_steps"] == 3
    assert report["passed_steps"] == 3
    assert report["failed_steps"] == 0
    assert len(report["logcat"]) > 0


def test_artemis_runner_failed_step_with_retries():
    device = create_sample_device()
    runner = ArtemisRunner(max_retries=2)

    plan = [
        Step(name="Click Nonexistent", action_type=ActionType.CLICK, target_query="missing_button"),
    ]

    report = runner.run_plan(device, plan)
    assert report["passed"] is False
    assert report["failed_steps"] == 1
    assert report["results"][0]["attempts"] == 2
    assert report["results"][0]["success"] is False
