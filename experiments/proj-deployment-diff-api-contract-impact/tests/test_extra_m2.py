import sys
sys.path.insert(0, 'src')
from app.contract_checker import evaluate_contract_risk

def test_contract_mismatch_high_risk():
    actual_payload = {"id": "not_a_number", "status": "active"}
    expected_pattern = {"id": "#number", "status": "#string"}
    diff_text = ""
    res = evaluate_contract_risk(actual_payload, expected_pattern, diff_text)
    assert res["matches"] is False
    assert res["risk_level"] == "HIGH"

def test_large_diff_increases_risk():
    actual_payload = {"id": 101, "status": "active"}
    expected_pattern = {"id": "#number", "status": "#string"}
    diff_lines = []
    for i in range(10):
        diff_lines.append(f"--- a/file{i}.py\n+++ b/file{i}.py\n@@ -1 +1 @@\n-old_line_{i}\n+new_line_{i}\n")
    diff_text = "".join(diff_lines)
    res = evaluate_contract_risk(actual_payload, expected_pattern, diff_text)
    assert res["matches"] is True
    assert res["risk_level"] in ["MEDIUM", "HIGH"]
