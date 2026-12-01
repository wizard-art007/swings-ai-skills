import sys
sys.path.insert(0, 'src')
from app.reporter import generate_pipeline_report

def test_generate_pipeline_report():
    diff_text = "--- a/auth.py\n+++ b/auth.py\n@@ -1 +1 @@\n-token = None\n+token = 'xyz'\n"
    feature_text = "Feature: Auth API\nScenario: Login\nGiven path '/login'\nWhen method POST\nThen status 200\n"
    actual_data = {"token": "xyz"}
    expected_data = {"token": "#string"}
    report = generate_pipeline_report("Auth Service", diff_text, feature_text, actual_data, expected_data)
    assert "summary" in report
    assert "@startuml" in report["sequence_diagram"]
    assert "Auth Service" in report["sequence_diagram"]
    assert report["deployment_safe"] is True
