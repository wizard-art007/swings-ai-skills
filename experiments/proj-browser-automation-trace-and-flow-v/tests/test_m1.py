import sys
sys.path.insert(0, 'src')
from app.browser_flow import parse_browser_steps

def test_parse_browser_steps():
    desc = 'Navigate to login page. Enter credentials. Click submit. Verify dashboard loaded.'
    spec = parse_browser_steps(desc)
    assert isinstance(spec, dict)
    assert 'steps' in spec
    assert len(spec['steps']) == 4
