import sys
sys.path.insert(0, 'src')
from app.deployment_report import generate_deployment_report

def test_generate_deployment_report():
    pipeline_desc = "Start -> Build -> Test -> Deploy -> End"
    contracts = [
        {"name": "health_check", "actual": {"status": "ok"}, "expected": {"status": "ok"}},
        {"name": "user_api", "actual": {"id": 1, "name": "test"}, "expected": {"id": "?", "name": "test"}}
    ]
    report = generate_deployment_report(pipeline_desc, contracts)
    assert "bpmn" in report
    assert "contracts" in report
    assert report["contracts"]["health_check"]["valid"] is True
    assert report["contracts"]["user_api"]["valid"] is True
