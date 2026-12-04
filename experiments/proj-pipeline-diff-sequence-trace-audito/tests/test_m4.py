import sys
sys.path.insert(0, 'src')
from app.pipeline_mapper import build_doc_kit

def test_build_doc_kit():
    diff = "--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n+import os"
    kit = build_doc_kit(diff)
    assert 'bpmn' in kit
    assert 'sequence' in kit
    assert 'app.py' in kit['bpmn']
