from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.plantuml_stdlib_c4_plantuml.c4_plantuml_generator import text_to_spec

def extract_architecture_description(diff_text: str) -> str:
    """
    Parses a git diff and extracts a structured description 
    of changed components for C4 architecture generation.
    """
    if not diff_text or not isinstance(diff_text, str):
        return ""

    file_diffs = parse_git_diff(diff_text)
    
    summary_parts = []
    for file_diff in file_diffs:
        # Extract filename as the component name
        component = getattr(file_diff, 'filename', 'unknown_component')
        
        # Collect added tokens to infer added dependencies/features
        added_lines = [line.strip() for line in getattr(file_diff, 'added_lines', [])]
        added_content = " ".join(added_lines)
        
        summary_parts.append(f"Component {component} contains changes including: {added_content}")

    description = " ".join(summary_parts)
    
    # Ensure we return a description string compatible with downstream C4 tools
    return description
