from typing import Dict, Any
from .diff_to_spec import extract_architecture_description
from .c4_builder import generate_c4_diagram
from .sequence_builder import generate_sequence_diagram


def build_doc_kit(diff_text: str) -> Dict[str, Any]:
    """
    Combines diff parsing, C4 generation, and sequence generation into a single
    documentation kit output.

    Args:
        diff_text: A unified git diff string.

    Returns:
        A dictionary containing:
            - "c4_diagram": PlantUML C4 diagram source string
            - "sequence_diagram": PlantUML sequence diagram source string
            - "architecture_description": The extracted architecture description
    """
    if not diff_text or not isinstance(diff_text, str):
        diff_text = ""

    # Step 1: Extract architecture description from the diff
    description = extract_architecture_description(diff_text)

    # Step 2: Generate C4 diagram from the description
    c4_diagram = generate_c4_diagram(description)

    # Step 3: Derive interaction details for the sequence diagram
    # We parse the diff to extract component interactions
    interactions = _extract_interactions(diff_text)
    sequence_diagram = generate_sequence_diagram(interactions, title="Pipeline Change Sequence")

    return {
        "c4_diagram": c4_diagram,
        "sequence_diagram": sequence_diagram,
        "architecture_description": description,
    }


def _extract_interactions(diff_text: str) -> list:
    """
    Extracts a list of interaction dictionaries from the diff text.
    Each interaction is a dict with 'from', 'to', and 'message' keys.
    """
    if not diff_text or not isinstance(diff_text, str):
        return []

    interactions = []
    current_file = None

    for line in diff_text.splitlines():
        # Detect file header to identify the component
        if line.startswith("diff --git"):
            parts = line.split()
            if len(parts) >= 4:
                current_file = parts[3].lstrip("b/")
            continue

        # Detect added lines (starting with + but not +++)
        if line.startswith("+") and not line.startswith("+++"):
            added_content = line[1:].strip()
            if added_content:
                # Create an interaction representing the change
                sender = "Diff"
                receiver = current_file or "Component"
                message = added_content
                interactions.append({
                    "from": sender,
                    "to": receiver,
                    "message": message,
                })

    return interactions
