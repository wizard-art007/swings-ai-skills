import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from quant_math import (
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    calculate_position_size,
    QuantStrategyVisualizer
)


def test_calculate_sharpe_ratio():
    returns = [0.01, 0.02, -0.005, 0.015, 0.008]
    sr = calculate_sharpe_ratio(returns, risk_free_rate=0.001)
    assert isinstance(sr, float)
    assert sr > 0.0

    # Edge cases
    assert calculate_sharpe_ratio([]) == 0.0
    assert calculate_sharpe_ratio([0.01]) == 0.0
    assert calculate_sharpe_ratio([0.01, 0.01, 0.01]) == 0.0  # Zero variance


def test_calculate_max_drawdown():
    prices = [100, 105, 102, 95, 98, 110]
    mdd = calculate_max_drawdown(prices)
    # Peak was 105, dropped to 95 -> drawdown = (105 - 95) / 105 = 10 / 105 ≈ 0.0952
    assert 0.09 < mdd < 0.10

    assert calculate_max_drawdown([]) == 0.0
    assert calculate_max_drawdown([100]) == 0.0


def test_calculate_position_size():
    # Account $10,000, risk 1% ($100), entry $50, stop loss $48 (risk $2/share) -> 50 shares
    shares = calculate_position_size(10000.0, 1.0, 50.0, 48.0)
    assert shares == 50

    # Invalid cases
    assert calculate_position_size(10000.0, 1.0, 48.0, 50.0) == 0
    assert calculate_position_size(10000.0, 1.0, 50.0, 50.0) == 0


def test_quant_strategy_visualizer():
    diagram = QuantStrategyVisualizer.generate_strategy_diagram("MomentumAlpha", ["SMA", "RSI"])
    assert isinstance(diagram, str)
    assert len(diagram) > 0
    assert "graph" in diagram or "classDiagram" in diagram or "sequenceDiagram" in diagram
