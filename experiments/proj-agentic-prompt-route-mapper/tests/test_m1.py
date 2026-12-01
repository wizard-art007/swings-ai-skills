import sys
sys.path.insert(0, 'src')
from app.router_mapper import extract_routes

def test_extract_routes():
    routes = ['math: calculator', 'code: coder']
    spec = extract_routes(routes)
    assert 'math' in spec['nodes']
    assert 'coder' in spec['nodes']