import sys
sys.path.insert(0, 'src')
from app.schema import build_schema_for_task

def test_build_schema_for_task():
    res = build_schema_for_task('User and order management')
    assert 'erd' in res
    assert 'tables' in res
