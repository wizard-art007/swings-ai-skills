import sys
sys.path.insert(0, 'src')
from app.contract_guard import validate_contract

def test_validate_contract():
    actual = {"status": "ok", "data": {"id": 123, "name": "test"}}
    expected = {"status": "ok", "data": {"id": "?", "name": "test"}}
    result = validate_contract(actual, expected)
    assert result["valid"] is True
    assert result["mismatches"] == []

def test_validate_contract_mismatch():
    actual = {"status": "error", "data": {"id": 123}}
    expected = {"status": "ok", "data": {"id": "?"}}
    result = validate_contract(actual, expected)
    assert result["valid"] is False
    assert len(result["mismatches"]) > 0
