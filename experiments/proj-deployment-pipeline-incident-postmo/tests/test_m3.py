import sys
sys.path.insert(0, 'src')
from app.postmortem import verify_deployment_contract
def test_verify_deployment_contract():
    actual = '{"status": "failed", "code": 500}'
    expected = '{"status": "#string", "code": 500}'
    matched = verify_deployment_contract(actual, expected)
    assert matched is True
