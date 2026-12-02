import sys
sys.path.insert(0, 'src')
from app.schema_gen import create_erd
def test_create_erd():
    res = create_erd('users and orders')
    assert isinstance(res, str)
    assert len(res) > 0