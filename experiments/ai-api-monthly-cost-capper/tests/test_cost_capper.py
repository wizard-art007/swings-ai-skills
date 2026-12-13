import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from cost_capper import CostCapper


@pytest.fixture
def temp_ledger(tmp_path):
    ledger_file = tmp_path / "test_ledger.json"
    return str(ledger_file)


def test_cost_calculation(temp_ledger):
    capper = CostCapper(ledger_path=temp_ledger, monthly_limit=10.0)
    cost = capper.calculate_cost("gpt-4o", 1000, 1000)
    # 1000 * 0.005/1k + 1000 * 0.015/1k = 0.005 + 0.015 = 0.020
    assert pytest.approx(cost, 0.0001) == 0.02


def test_record_usage_and_spend(temp_ledger):
    capper = CostCapper(ledger_path=temp_ledger, monthly_limit=10.0)
    assert capper.get_current_month_spend() == 0.0

    record = capper.record_usage("gpt-4o", 1000, 1000)
    assert record["cost"] > 0
    assert capper.get_current_month_spend() == record["cost"]


def test_circuit_breaker_cap(temp_ledger):
    capper = CostCapper(ledger_path=temp_ledger, monthly_limit=0.01)
    # First call will exceed or reach limit
    capper.record_usage("gpt-4o", 2000, 1000)

    with pytest.raises(PermissionError):
        capper.record_usage("gpt-4o", 100, 100)


def test_vendor_diagram_integration(temp_ledger):
    capper = CostCapper(ledger_path=temp_ledger, monthly_limit=10.0)
    url = capper.generate_architecture_diagram()
    assert isinstance(url, str)
    assert "kroki.io" in url
