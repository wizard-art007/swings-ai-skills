"""
End-to-End Test Health Summarizer & Report Generator.

Combines contract validation, flaky execution traces, and log diagnostics
into a compact executive summary and comprehensive test health report.
"""

from app.contract_validator import validate_feature_contracts
from app.flaky_analyzer import analyze_test_flakiness
from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.affaan_m_ecc.ecc_diagram import text_to_mermaid


def generate_test_health_report(
    feature_text="",
    responses=None,
    execution_results=None,
    run_logs=None,
    trace_events=None
):
    """
    Generate a comprehensive end-to-end test health report combining contract validation,
    flaky test analysis, execution logs, and trace summarization.

    Args:
        feature_text (str): BDD feature scenario text.
        responses (dict): API responses mapped by scenario name.
        execution_results (dict): Test outcomes across multiple runs.
        run_logs (list): Test execution log lines.
        trace_events (list): Trace events or steps during execution.

    Returns:
        dict: Test health report containing status and detailed summaries.
    """
    if responses is None:
        responses = {}
    if execution_results is None:
        execution_results = {}
    if run_logs is None:
        run_logs = []
    if trace_events is None:
        trace_events = []

    # 1. Contract validation summary
    contract_summary = validate_feature_contracts(feature_text, responses)

    # 2. Flaky execution analysis
    flaky_summary = analyze_test_flakiness(execution_results, run_logs)

    # 3. Trace summary using vendor agent memory summarizer
    trace_summary = ""
    if trace_events:
        try:
            trace_summary = summarize_trace(trace_events)
        except Exception:
            trace_summary = "\n".join(str(e) for e in trace_events)
    else:
            trace_summary = "No trace events recorded."

    # 4. Optional mermaid diagram generation from trace or logs
    diagram_source = ""
    try:
        diagram_source = text_to_mermaid("End-to-end test execution with potential flaky failures and contract validation")
    except Exception:
        diagram_source = ""

    return {
        'status': 'COMPLETED',
        'contract_summary': contract_summary,
        'flaky_summary': flaky_summary,
        'trace_summary': trace_summary,
        'diagram_source': diagram_source,
        'total_logs_processed': len(run_logs),
        'total_traces_processed': len(trace_events)
    }

