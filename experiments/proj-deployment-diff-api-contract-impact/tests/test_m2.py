import sys
sys.path.insert(0, 'src')
from app.contract_checker import evaluate_contract_risk

def test_evaluate_contract_risk():
    actual_payload = {"id": 101, "status": "active"}
    expected_pattern = {"id": "#number", "status": "#string"}
    diff_text = "--- a/status.py\n+++ b/status.py\n@@ -1 +1 @@\n-status = 'pending'\n+status = 'active'\n"
    res = evaluate_contract_risk(actual_payload, expected_pattern, diff_text)
    assert res["matches"] is True
    assert "risk_score" in res
    assert res["risk_level"] in ["LOW", "MEDIUM", "HIGH"]
