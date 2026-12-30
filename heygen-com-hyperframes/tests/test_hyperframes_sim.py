import json
import sys
sys.path.insert(0, 'scripts')

import pytest
from hyperframes_sim import (
    HyperFramesProject,
    MediaElement,
    Keyframe,
    HyperFramesAgent
)


def test_media_element_interpolation():
    el = MediaElement(
        element_id="title",
        tag="h1",
        content="Welcome to HyperFrames",
        start_time=0.0,
        duration=5.0,
        styles={"font-size": "32px", "opacity": 0.0},
        keyframes=[
            Keyframe(time=0.0, styles={"opacity": 0.0}),
            Keyframe(time=2.0, styles={"opacity": 1.0}),
        ]
    )

    assert not el.is_active(-1.0)
    assert el.is_active(1.0)
    assert not el.is_active(5.0)

    # Interpolation at t=1.0s (halfway between 0s and 2s)
    styles = el.get_interpolated_styles(1.0)
    assert styles["opacity"] == 0.5
    assert styles["font-size"] == "32px"

    # Interpolation at t=2.0s
    styles_end = el.get_interpolated_styles(2.0)
    assert styles_end["opacity"] == 1.0


def test_project_frame_html_rendering():
    project = HyperFramesProject(width=1920, height=1080, fps=30.0, total_duration=10.0)
    el = MediaElement(
        element_id="header",
        tag="h2",
        content="AI Video Demo",
        start_time=0.0,
        duration=3.0,
        styles={"color": "#ffffff"}
    )
    project.add_element(el)

    assert project.total_frames == 300
    html_frame_0 = project.render_frame_html(0)
    assert '<h2 id="header" style="color: #ffffff">AI Video Demo</h2>' in html_frame_0
    assert 'class="hyperframes-viewport"' in html_frame_0

    # Frame after element duration (t = 4.0s = frame 120)
    html_frame_120 = project.render_frame_html(120)
    assert 'id="header"' not in html_frame_120


def test_agent_edit_success():
    project = HyperFramesProject()
    initial_el = MediaElement(
        element_id="caption",
        tag="p",
        content="Old text",
        start_time=0.0,
        duration=4.0
    )
    project.add_element(initial_el)
    agent = HyperFramesAgent(project)

    def fake_llm(prompt_input: str) -> str:
        return json.dumps({
            "actions": [
                {
                    "op": "update_element",
                    "element_id": "caption",
                    "data": {"content": "Updated caption text", "styles": {"font-size": "24px"}}
                },
                {
                    "op": "add_element",
                    "data": {
                        "element_id": "subtitle",
                        "tag": "span",
                        "content": "Subtitle text",
                        "start_time": 1.0,
                        "duration": 3.0,
                        "styles": {"color": "yellow"}
                    }
                }
            ]
        })

    result = agent.edit("Make caption bigger and add subtitle", fake_llm)
    assert result["success"] is True
    assert len(result["actions_performed"]) == 2
    assert project.get_element("caption").content == "Updated caption text"
    assert project.get_element("caption").styles["font-size"] == "24px"
    assert project.get_element("subtitle") is not None


def test_agent_edit_invalid_json():
    project = HyperFramesProject()
    agent = HyperFramesAgent(project)

    def broken_llm(prompt_input: str) -> str:
        return "This is not valid json response"

    result = agent.edit("Change title", broken_llm)
    assert result["success"] is False
    assert "Invalid JSON" in result["error"]


def test_agent_remove_element_and_project_props():
    project = HyperFramesProject()
    el = MediaElement(element_id="logo", tag="img", content="logo.png", start_time=0.0, duration=10.0)
    project.add_element(el)
    agent = HyperFramesAgent(project)

    def fake_llm(prompt_input: str) -> str:
        return json.dumps({
            "actions": [
                {"op": "remove_element", "element_id": "logo"},
                {"op": "set_project_props", "data": {"fps": 60.0, "total_duration": 15.0}}
            ]
        })

    result = agent.edit("Remove logo and make video 60fps 15s", fake_llm)
    assert result["success"] is True
    assert project.get_element("logo") is None
    assert project.fps == 60.0
    assert project.total_duration == 15.0
