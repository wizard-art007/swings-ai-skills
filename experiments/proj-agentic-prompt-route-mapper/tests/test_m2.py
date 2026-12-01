import sys
sys.path.insert(0, 'src')
from app.router_mapper import generate_map

def test_generate_map():
    routes = ['data: sql_agent']
    mermaid = generate_map(routes)
    assert 'graph TD' in mermaid
    assert 'data-->sql_agent' in mermaid.replace(' ', '')