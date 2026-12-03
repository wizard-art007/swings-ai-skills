import sys
sys.path.insert(0, 'src')
from app.postmortem import generate_actions
def test_generate_actions():
    issues = [{"file": "deploy.yml", "change": "timeout reduced"}]
    actions = generate_actions(issues)
    assert "actions" in actions
