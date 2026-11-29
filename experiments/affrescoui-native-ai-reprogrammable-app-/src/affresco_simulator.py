import sys
import os

# Ensure vendor modules are reachable
VENDOR_DIR = os.path.join(os.path.dirname(__file__), 'vendor')
if VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.agents365_ai_drawio_skill.diagram_helper import text_to_mermaid, sanitize_id


class AffrescoAppSimulator:
    """Offline simulator for a self-reprogrammable UI architecture."""

    def __init__(self, app_name: str = "DemoApp"):
        self.app_name = app_name
        self.components = {
            "header": {"type": "NavigationBar", "status": "active", "theme": "default"},
            "main_view": {"type": "DashboardGrid", "status": "active", "theme": "default"},
            "footer": {"type": "StatusBar", "status": "active", "theme": "default"}
        }
        self.reprogram_history = []

    def process_prompt(self, prompt: str) -> dict:
        """Route prompt using Haystack router and reconfigure UI state accordingly."""
        route_result = route_prompt(prompt)
        agent_type = route_result.get("agent", "default")
        
        # Determine reconfiguration action based on prompt keywords and routed agent
        action_type = "layout_update"
        target_component = "main_view"
        
        prompt_lower = prompt.lower()
        if "header" in prompt_lower or "nav" in prompt_lower:
            target_component = "header"
            self.components["header"]["theme"] = "ai-reprogrammed-dark"
        elif "footer" in prompt_lower or "status" in prompt_lower:
            target_component = "footer"
            self.components["footer"]["status"] = "ai-optimized"
        else:
            self.components["main_view"]["theme"] = f"ai-adaptive-{agent_type}"

        record = {
            "prompt": prompt,
            "routed_agent": agent_type,
            "target": target_component,
            "state_snapshot": dict(self.components)
        }
        self.reprogram_history.append(record)
        return record

    def export_topology_mermaid(self) -> str:
        """Export current UI component topology as a Mermaid diagram using diagram_helper."""
        lines = []
        for name, data in self.components.items():
            safe_name = sanitize_id(name)
            safe_type = sanitize_id(data['type'])
            lines.append(f"{safe_name}[{safe_type} ({data['theme']})]")
        
        # Add flow relationship
        lines.append("header --> main_view")
        lines.append("main_view --> footer")
        
        raw_text = "\n".join(lines)
        return text_to_mermaid(raw_text, diagram_style="default")
