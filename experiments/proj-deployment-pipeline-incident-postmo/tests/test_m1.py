import sys
sys.path.insert(0, 'src')
from app.postmortem import parse_deployment_diff
def test_parse_deployment_diff():
    diff = "diff --git a/deploy.yml b/deploy.yml\n--- a/deploy.yml\n+++ b/deploy.yml\n@@ -1,3 +1,3 @@\n- timeout: 30\n+ timeout: 5"
    res = parse_deployment_diff(diff)
    assert len(res) > 0
