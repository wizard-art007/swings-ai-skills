import sys
sys.path.insert(0, 'src')
from app.pipeline_mapper import map_diff_to_process

def test_map_diff_to_process():
    diff = "--- a/main.py\n+++ b/main.py\n@@ -1,3 +1,4 @@\n def main():\n+    print('hello')\n     pass"
    result = map_diff_to_process(diff)
    assert 'main.py' in result
    assert 'process' in result.lower()
