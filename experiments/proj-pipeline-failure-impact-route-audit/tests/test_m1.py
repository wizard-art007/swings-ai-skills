import sys
sys.path.insert(0, 'src')
from app.auditor import analyze_pipeline_failure
def test_analyze_pipeline_failure():
    diff = 'diff --git a/deploy.yml b/deploy.yml\n+ - step: publish-docker'
    result = analyze_pipeline_failure(diff, 'Publish step failed with timeout')
    assert 'agent' in result
    assert result['diff_summary'] is not None