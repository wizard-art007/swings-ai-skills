"""Architecture Diagram & Spec Parser milestone implementation."""

from typing import Dict, Any, List
from vendor.tt_a1i_archify.archify_helper import generate_diagram, parse_text_lines


def generate_arch_diagram(spec_text: str, engine: str = 'mermaid', kind: str = 'flowchart') -> Dict[str, Any]:
    """Parse architecture descriptions and generate multi-engine diagram representations.

    Args:
        spec_text: Architecture description text.
        engine: Diagram engine ('mermaid' or 'plantuml').
        kind: Diagram kind/type.

    Returns:
        A dictionary containing 'diagram' (str), 'lines' (list of str), and 'engine' (str).
    """
    diagram_source = generate_diagram(spec_text, engine=engine, kind=kind)
    lines = parse_text_lines(spec_text)
    
    return {
        'diagram': diagram_source,
        'lines': lines,
        'engine': engine
    }
