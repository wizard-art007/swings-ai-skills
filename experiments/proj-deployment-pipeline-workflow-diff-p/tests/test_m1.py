import sys
import pytest

sys.path.insert(0, 'src')

def test_analyze_pipeline_diff():
    from app.diff_analyzer import summarize_pipeline_diff

    diff_data = """--- a/deploy.sh
+++ b/deploy.sh
@@ -1,4 +1,5 @@
 # Step 1: Build docker image
+# Step 2: Run vulnerability scan
 # Step 3: Deploy to staging
 # Step 4: Run smoke tests
"""
    result = summarize_pipeline_diff(diff_data)
    assert result["file_count"] == 1
    assert "vulnerability scan" in result["added_steps"][0].lower()
    assert result["total_additions"] == 1