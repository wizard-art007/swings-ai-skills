"""
HyperFrames Simulator - Deterministic HTML Video Engine and AI Editing Agent.
Captures core technique of heygen-com/hyperframes:
HTML/CSS frame sequence composition, keyframe interpolation, seeking, and AI agent editing.
"""

import json
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Any


@dataclass
class Keyframe:
    time: float  # offset in seconds relative to element start
    styles: Dict[str, Any]


@dataclass
class MediaElement:
    element_id: str
    tag: str  # e.g., "div", "h1", "p", "img"
    content: str
    start_time: float  # seconds
    duration: float  # seconds
    styles: Dict[str, Any] = field(default_factory=dict)
    keyframes: List[Keyframe] = field(default_factory=list)

    def is_active(self, current_time: float) -> bool:
        return self.start_time <= current_time < (self.start_time + self.duration)

    def get_interpolated_styles(self, current_time: float) -> Dict[str, Any]:
        if not self.is_active(current_time):
            return {}

        rel_time = current_time - self.start_time
        base_styles = dict(self.styles)

        if not self.keyframes:
            return base_styles

        sorted_kf = sorted(self.keyframes, key=lambda k: k.time)

        if rel_time <= sorted_kf[0].time:
            base_styles.update(sorted_kf[0].styles)
            return base_styles

        if rel_time >= sorted_kf[-1].time:
            base_styles.update(sorted_kf[-1].styles)
            return base_styles

        for i in range(len(sorted_kf) - 1):
            kf1 = sorted_kf[i]
            kf2 = sorted_kf[i + 1]
            if kf1.time <= rel_time <= kf2.time:
                factor = (rel_time - kf1.time) / (kf2.time - kf1.time) if kf2.time > kf1.time else 0.0
                for prop, val2 in kf2.styles.items():
                    val1 = kf1.styles.get(prop, base_styles.get(prop))
                    if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
                        base_styles[prop] = round(val1 + (val2 - val1) * factor, 3)
                    else:
                        base_styles[prop] = val2 if factor >= 0.5 else val1
                break

        return base_styles


class HyperFramesProject:
    def __init__(self, width: int = 1920, height: int = 1080, fps: float = 30.0, total_duration: float = 10.0):
        self.width = width
        self.height = height
        self.fps = fps
        self.total_duration = total_duration
        self.elements: List[MediaElement] = []

    def add_element(self, element: MediaElement) -> None:
        self.elements.append(element)

    def get_element(self, element_id: str) -> Optional[MediaElement]:
        for el in self.elements:
            if el.element_id == element_id:
                return el
        return None

    def remove_element(self, element_id: str) -> bool:
        initial_count = len(self.elements)
        self.elements = [el for el in self.elements if el.element_id != element_id]
        return len(self.elements) < initial_count

    @property
    def total_frames(self) -> int:
        return int(round(self.total_duration * self.fps))

    def render_frame_html(self, frame_index: int) -> str:
        current_time = frame_index / self.fps
        active_html_parts = []

        for el in self.elements:
            if el.is_active(current_time):
                styles = el.get_interpolated_styles(current_time)
                style_str = "; ".join(f"{k}: {v}" for k, v in styles.items())
                elem_html = f'<{el.tag} id="{el.element_id}" style="{style_str}">{el.content}</{el.tag}>'
                active_html_parts.append(elem_html)

        elements_str = "\n  ".join(active_html_parts)
        container_style = f"width: {self.width}px; height: {self.height}px; position: relative; overflow: hidden;"
        return (
            f'<!-- Frame {frame_index} (t={current_time:.3f}s) -->\n'
            f'<div class="hyperframes-viewport" style="{container_style}">\n'
            f'  {elements_str}\n'
            f'</div>'
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "total_duration": self.total_duration,
            "elements": [
                {
                    "element_id": el.element_id,
                    "tag": el.tag,
                    "content": el.content,
                    "start_time": el.start_time,
                    "duration": el.duration,
                    "styles": el.styles,
                    "keyframes": [{"time": k.time, "styles": k.styles} for k in el.keyframes]
                }
                for el in self.elements
            ]
        }


class HyperFramesAgent:
    def __init__(self, project: HyperFramesProject):
        self.project = project

    def edit(self, prompt: str, llm_fn: Callable[[str], str]) -> Dict[str, Any]:
        """
        Send project summary and prompt to fake LLM function, parse instruction JSON,
        and update project state deterministically.
        """
        system_context = {
            "instruction": "Transform user prompt into video project edit commands.",
            "project_state": self.project.to_dict(),
            "user_prompt": prompt
        }
        
        prompt_str = json.dumps(system_context, indent=2)
        llm_response = llm_fn(prompt_str)
        
        try:
            edit_data = json.loads(llm_response)
        except json.JSONDecodeError as err:
            return {"success": False, "error": f"Invalid JSON response from LLM: {err}"}

        actions_performed = []
        for action in edit_data.get("actions", []):
            op = action.get("op")
            if op == "add_element":
                el_data = action.get("data", {})
                keyframes = [Keyframe(time=k["time"], styles=k["styles"]) for k in el_data.get("keyframes", [])]
                el = MediaElement(
                    element_id=el_data["element_id"],
                    tag=el_data.get("tag", "div"),
                    content=el_data.get("content", ""),
                    start_time=float(el_data.get("start_time", 0.0)),
                    duration=float(el_data.get("duration", 5.0)),
                    styles=el_data.get("styles", {}),
                    keyframes=keyframes
                )
                self.project.add_element(el)
                actions_performed.append(f"added element {el.element_id}")

            elif op == "update_element":
                el_id = action.get("element_id")
                el = self.project.get_element(el_id)
                if el:
                    updates = action.get("data", {})
                    if "content" in updates:
                        el.content = updates["content"]
                    if "styles" in updates:
                        el.styles.update(updates["styles"])
                    if "start_time" in updates:
                        el.start_time = float(updates["start_time"])
                    if "duration" in updates:
                        el.duration = float(updates["duration"])
                    actions_performed.append(f"updated element {el_id}")

            elif op == "remove_element":
                el_id = action.get("element_id")
                if self.project.remove_element(el_id):
                    actions_performed.append(f"removed element {el_id}")

            elif op == "set_project_props":
                props = action.get("data", {})
                if "total_duration" in props:
                    self.project.total_duration = float(props["total_duration"])
                if "fps" in props:
                    self.project.fps = float(props["fps"])
                actions_performed.append("updated project settings")

        return {
            "success": True,
            "actions_performed": actions_performed,
            "element_count": len(self.project.elements)
        }
