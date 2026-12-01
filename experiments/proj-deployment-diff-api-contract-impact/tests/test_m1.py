import sys
sys.path.insert(0, 'src')
from app.impact_analyzer import assess_diff_impact

def test_assess_diff_impact():
    diff_text = "--- a/api/users.py\n+++ b/api/users.py\n@@ -1,3 +1,3 @@\n-def get_user():\n+def get_user_v2():\n     return {'id': 1}\n"
    feature_text = "Feature: User API\nScenario: Get User Profile\nGiven path '/api/users'\nWhen method GET\nThen status 200\n"
    result = assess_diff_impact(diff_text, feature_text)
    assert result["modified_files_count"] == 1
    assert len(result["scenarios"]) == 1
    assert result["impacted"] is True
