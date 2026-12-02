"""
Browser Automation Trace and Flow Visualizer - Milestone 1 Parser
Parses browser automation test step descriptions into a structured flow specification.
"""

def parse_browser_steps(description: str) -> dict:
    """
    Parse a test description string into a structured flow specification.
    Splits by periods or newlines, cleans up each step, and returns a dict with 'steps'.
    """
    if not isinstance(description, str):
        return {"steps": []}
    
    # Split description into raw parts based on periods or newlines
    raw_parts = []
    for line in description.split('\n'):
        for part in line.split('.'):
            stripped = part.strip()
            if stripped:
                raw_parts.append(stripped)
                
    steps = []
    for idx, part in enumerate(raw_parts, start=1):
        steps.append({
            "id": idx,
            "action": part
        })
        
    return {
        "steps": steps
    }
