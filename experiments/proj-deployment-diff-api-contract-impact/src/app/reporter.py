from vendor.plantuml_plantuml.sequence_generator import make_sequence
from app.impact_analyzer import assess_diff_impact
from app.contract_checker import evaluate_contract_risk


def generate_pipeline_report(service_name: str, diff_text: str, feature_text: str, actual_payload: dict, expected_pattern: dict) -> dict:
    """
    Generate PlantUML sequence diagrams depicting impacted API contract interactions
    and build a unified pipeline safety report.
    """
    impact_result = assess_diff_impact(diff_text, feature_text)
    risk_result = evaluate_contract_risk(actual_payload, expected_pattern, diff_text)

    risk_score = risk_result.get("risk_score", 0)
    deployment_safe = bool(risk_result.get("matches", True) and risk_score < 70)

    actors = [service_name, "API Gateway", "Client"]
    messages = [
        ("Client", service_name, "HTTP Request"),
        (service_name, "API Gateway", "Response & Contract Validation")
    ]
    
    sequence_diagram = make_sequence(actors, messages, title=f"{service_name} Impact Sequence", autonumber=True)

    summary = {
        "service_name": service_name,
        "impact": impact_result,
        "risk": risk_result,
        "deployment_safe": deployment_safe
    }

    return {
        "summary": summary,
        "sequence_diagram": sequence_diagram,
        "deployment_safe": deployment_safe
    }
