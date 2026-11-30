import sys
sys.path.insert(0, 'src')
from app.contract_guard import evaluate_contract_drift

def test_evaluate_contract_drift():
    diff_text = """diff --git a/api/schema.json b/api/schema.json
--- a/api/schema.json
+++ b/api/schema.json
@@ -1,3 +1,3 @@
-{"status": "ok", "token": "abc"}
+{"status": "ok", "token": 123}
"""
    expected_pattern = {"status": "ok", "token": "#string"}
    actual_payload = {"status": "ok", "token": 123}
    
    res = evaluate_contract_drift(diff_text, expected_pattern, actual_payload)
    assert res["has_diff"] is True
    assert res["pattern_matched"] is False
    assert len(res["mismatches"]) > 0
