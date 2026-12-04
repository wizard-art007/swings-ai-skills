from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import to_mermaid

def analyze_pipeline_failure(diff_text: str, error_log: str) -> dict:
    """
    Analyze deployment pipeline diffs and route failure prompts to remediation agents.
    Validates input attributes and data types carefully against expected interfaces.
    """
    if not isinstance(diff_text, str):
        diff_text = str(diff_text) if diff_text is not None else ""
    if not isinstance(error_log, str):
        error_log = str(error_log) if error_log is not None else ""

    # Parse git diff using the vendor skill tool
    diff_summary = parse_git_diff(diff_text)

    # Combine context for routing or route the error prompt directly
    routing_prompt = f"{error_log} | Changes: {diff_text}"
    agent_routing = route_prompt(routing_prompt)

    return {
        "diff_summary": diff_summary,
        "agent": agent_routing,
        "error_log": error_log
    }

def generate_failure_diagram(spec: dict) -> str:
    """
    Generate a workflow diagram visualizing the pipeline failure route and impacted components.
    Accepts a graph specification with 'nodes' and 'edges' and returns Mermaid markup.
    """
    if not isinstance(spec, dict):
        spec = {}
    
    nodes = spec.get('nodes', [])
    edges = spec.get('edges', [])
    
    # Ensure nodes and edges are lists
    if not isinstance(nodes, list):
        nodes = []
    if not isinstance(edges, list):
        edges = []
        
    # Build a clean spec for the diagram helper
    clean_spec = {
        'nodes': nodes,
        'edges': edges
    }
    
    # Generate Mermaid markup
    return to_mermaid(clean_spec, style="default", direction="TD")
