import sys
import pytest

sys.path.insert(0, 'src')

def test_audit_deployment_pipeline():
    from app.pipeline_auditor import audit_pipeline_pr

    diff_data = """--- a/pipeline.yml
+++ b/pipeline.yml
@@ -1,3 +1,5 @@
 - step: lint
 - step: unit_tests
+- step: security_audit
+- step: publish_package
"""
    report = audit_pipeline_pr(diff_data, base_steps=["lint", "unit_tests"])
    assert "bpmn_xml" in report
    assert report["added_step_count"] == 2
    assert report["risk_level"] in ["LOW", "MEDIUM", "HIGH"]
    assert report["bpmn_xml"].startswith("<")