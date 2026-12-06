import sys
sys.path.insert(0, 'src')
from app.report_generator import generate_test_health_report

def test_generate_test_health_report():
    feature_text = '''
    Feature: Order API
    Scenario: Create Order
      Then status 200
    '''
    responses = {'Create Order': {'order_id': 123}}
    run_logs = ['[ERROR] Test Create Order failed on attempt 2']
    execution_results = {'Create Order': ['PASS', 'FAIL', 'PASS']}
    trace_events = [
        'Step 1: Sent POST request to /orders',
        'Step 2: Received status 200',
        'Step 3: Retry triggered due to network glitch',
        'Step 4: Scenario marked flaky'
    ]
    report = generate_test_health_report(
        feature_text=feature_text,
        responses=responses,
        execution_results=execution_results,
        run_logs=run_logs,
        trace_events=trace_events
    )
    assert report['status'] == 'COMPLETED'
    assert 'trace_summary' in report
    assert 'flaky_summary' in report
    assert 'contract_summary' in report
