"""
Multi-Format Pipeline Diagram Generator.

Generates both OpenHeart Mermaid diagrams and Next-AI-DrawIO diagram markup
from parsed pipeline structures.
"""

from vendor.ahmadhassan_bted_openheart.openheart_helper import text_to_diagram
from vendor.dayuanjiang_next_ai_draw_io.next_ai_draw_io_helper import text_to_diagram_source


def _build_pipeline_description(pipeline_data: dict) -> str:
    """
    Builds a textual description of the pipeline from structured data.
    Handles both simple list of stage names and list of stage dicts.
    """
    stages = pipeline_data.get("stages", [])
    if not stages:
        return "Empty Pipeline"

    stage_names = []
    for stage in stages:
        if isinstance(stage, dict):
            name = stage.get("name", "Unknown Stage")
        elif isinstance(stage, str):
            name = stage
        else:
            name = str(stage)
        stage_names.append(name)

    # Format as a sequence: Stage1 -> Stage2 -> Stage3
    return " -> ".join(stage_names)


def generate_pipeline_diagrams(pipeline_data: dict) -> dict:
    """
    Generates Mermaid and DrawIO diagram sources from a parsed pipeline structure.

    Args:
        pipeline_data: A dictionary containing pipeline structure, e.g.,
                       {'stages': ['Build', 'Test', 'Publish']} or
                       {'stages': [{'id': 1, 'name': 'Build'}, ...]}

    Returns:
        A dictionary with keys:
        - 'mermaid': Mermaid diagram source string
        - 'drawio_source': DrawIO diagram source string
    """
    description = _build_pipeline_description(pipeline_data)

    # Generate Mermaid diagram using OpenHeart skill
    mermaid_source = text_to_diagram(description, "flowchart")

    # Generate DrawIO source using Next-AI-DrawIO skill
    drawio_source = text_to_diagram_source(description)

    return {
        "mermaid": mermaid_source,
        "drawio_source": drawio_source
    }
