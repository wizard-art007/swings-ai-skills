import sys
sys.path.insert(0, 'src')
from app.triage import extract_failure_context

def test_extract_failure_context():
    diff = """diff --git a/src/pipeline.py b/src/pipeline.py
index 1234567..89abcde 100644
--- a/src/pipeline.py
+++ b/src/pipeline.py
@@ -1,3 +1,4 @@
 def deploy():
-    return 'ok'
+    return 'fail'
+    raise Exception('boom')
"""
    context = extract_failure_context(diff)
    assert 'src/pipeline.py' in context['files']
    assert 'raise Exception' in context['changes']
