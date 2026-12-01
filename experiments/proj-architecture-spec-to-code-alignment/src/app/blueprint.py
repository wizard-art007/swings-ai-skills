"""Architecture-to-Code Alignment & Blueprint Generator milestone implementation."""

from typing import Dict, Any, List
from app.arch_spec import generate_arch_diagram
from app.code_model import extract_code_model


def build_alignment_blueprint(arch_spec: str, source_code: str, engine: str = 'mermaid') -> Dict[str, Any]:
    """Reconcile architecture components against code classes and generate a unified markdown blueprint report.

    Args:
        arch_spec: Architecture specification text.
        source_code: Python source code string.
        engine: Diagram engine ('mermaid' or 'plantuml').

    Returns:
        A dictionary containing 'aligned_components', 'missing_components', 'coverage_pct',
        'diagram', and 'report_markdown'.
    """
    # Parse architecture spec to get components/lines
    arch_data = generate_arch_diagram(arch_spec, engine=engine)
    arch_lines = arch_data.get('lines', [])

    # Extract all unique component names mentioned in the arch spec
    # Lines are typically like "OrderService -> PaymentGateway" or "ComponentA"
    arch_components: List[str] = []
    for line in arch_lines:
        # Split by common relationship arrows or spaces
        for token in line.replace('->', ' ').replace('-->', ' ').replace('->', ' ').split():
            token = token.strip()
            if token and token not in ('-', '>', '-->', '->', '->>', '--'):
                if token not in arch_components:
                    arch_components.append(token)

    # Extract code model classes
    code_model = extract_code_model(source_code)
    code_classes = code_model.get('classes', [])

    # Reconcile aligned vs missing components
    aligned_components: List[str] = []
    missing_components: List[str] = []

    for comp in arch_components:
        if comp in code_classes:
            if comp not in aligned_components:
                aligned_components.append(comp)
        else:
            if comp not in missing_components:
                missing_components.append(comp)

    total_count = len(arch_components)
    aligned_count = len(aligned_components)
    coverage_pct = (float(aligned_count) / float(total_count) * 100.0) if total_count > 0 else 0.0

    # Generate markdown blueprint report
    diagram_code = arch_data.get('diagram', '')
    report_lines = [
        "# Architecture & Code Alignment Blueprint",
        "",
        "## Architecture Diagram",
        f"```{engine}",
        diagram_code,
        "```",
        "",
        "## Alignment Summary",
        f"- **Total Architecture Components:** {total_count}",
        f"- **Aligned Components:** {aligned_count}",
        f"- **Coverage:** {coverage_pct:.1f}%",
        "",
        "### Aligned Components",
    ]
    for comp in aligned_components:
        report_lines.append(f"- {comp} (Implemented)")

    report_lines.append("")
    report_lines.append("### Missing Components")
    for comp in missing_components:
        report_lines.append(f"- {comp} (Not Found in Code)")

    report_markdown = "\n".join(report_lines)

    return {
        'aligned_components': aligned_components,
        'missing_components': missing_components,
        'coverage_pct': coverage_pct,
        'diagram': diagram_code,
        'report_markdown': report_markdown
    }

