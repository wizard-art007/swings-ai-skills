import sys
sys.path.insert(0, 'src')
from app.schema_gen import render_git_flow
def test_render_git_flow():
    res = render_git_flow('feature branch changes')
    assert isinstance(res, str)
    assert 'graph' in res