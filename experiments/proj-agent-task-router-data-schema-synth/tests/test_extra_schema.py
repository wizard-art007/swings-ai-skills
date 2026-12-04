import sys
sys.path.insert(0, 'src')
from app.schema import build_schema_for_task


def test_build_schema_for_task_normal():
    res = build_schema_for_task('User and order management')
    assert 'erd' in res
    assert 'tables' in res


def test_build_schema_for_task_edge_cases():
    res_empty = build_schema_for_task('')
    assert 'erd' in res_empty
    assert 'tables' in res_empty

    res_none = build_schema_for_task(None)
    assert 'erd' in res_none
    assert 'tables' in res_none

    res_invalid_type = build_schema_for_task(12345)
    assert 'erd' in res_invalid_type
    assert 'tables' in res_invalid_type
