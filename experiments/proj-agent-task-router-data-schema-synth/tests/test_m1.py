import sys
sys.path.insert(0, 'src')
from app.router import route_task

def test_route_task():
    res = route_task('Search docs and calculate vector similarity')
    assert 'agent' in res
    assert res['agent'] != ''
