import sys
sys.path.insert(0, 'src')
from app.auditor import parse_release_diff

def test_parse_release_diff():
    diff_text = "diff --git a/deploy.json b/deploy.json\n+ {\"version\": \"1.0.0\", \"status\": \"ready\"}"
    parsed = parse_release_diff(diff_text)
    assert len(parsed) > 0
