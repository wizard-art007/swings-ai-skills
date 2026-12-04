import sys
sys.path.insert(0, 'src')
from app.doc_kit import build_doc_kit

def test_build_doc_kit():
    diff = """diff --git a/src/api.py b/src/api.py
index 1234567..89abcde 100644
--- a/src/api.py
+++ b/src/api.py
@@ -1,3 +1,4 @@
+import requests
 def get_user():
     pass
"""
    kit = build_doc_kit(diff)
    assert "c4_diagram" in kit
    assert "sequence_diagram" in kit
    assert "@startuml" in kit["c4_diagram"]
    assert "@startuml" in kit["sequence_diagram"]
