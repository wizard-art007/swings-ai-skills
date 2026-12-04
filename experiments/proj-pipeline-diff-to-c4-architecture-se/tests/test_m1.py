import sys
sys.path.insert(0, 'src')
from app.diff_to_spec import extract_architecture_description

def test_extract_architecture_description():
    diff = """diff --git a/src/api.py b/src/api.py
index 1234567..89abcde 100644
--- a/src/api.py
+++ b/src/api.py
@@ -1,3 +1,4 @@
+import requests
 def get_user():
     pass
"""
    desc = extract_architecture_description(diff)
    assert "api" in desc.lower()
    assert "requests" in desc.lower()
