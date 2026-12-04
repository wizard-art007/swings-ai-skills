"""Integrated Deployment Report module.

Combines pipeline flow documentation (BPMN XML) and API contract validation
into a single report dictionary as required by Milestone 3.
"""

from .pipeline_doc import generate_pipeline_bpmn
from .contract_guard import validate_contract


def generate_deployment_report(pipeline_desc, contracts):
    """Generate an integrated deployment report combining pipeline BPMN and contract validation results.

    Parameters
    ----------
    pipeline_desc : str
        Text description of the pipeline (e.g., "Start -> Build -> Test -> Deploy -> End").
    contracts : list[dict]
        List of contract validation items, where each item has "name", "actual", and "expected" keys.

    Returns
    -------
    dict
        A dictionary containing:
        - "bpmn": The generated BPMN 2.0 XML string for the pipeline.
        - "contracts": A dictionary mapping contract names to their validation results.
    """
    bpmn_xml = generate_pipeline_bpmn(pipeline_desc)
    
    contract_results = {}
    if contracts:
        for contract in contracts:
            name = contract.get("name")
            actual = contract.get("actual")
            expected = contract.get("expected")
            if name:
                contract_results[name] = validate_contract(actual, expected)

    return {
        "bpmn": bpmn_xml,
        "contracts": contract_results
    }
