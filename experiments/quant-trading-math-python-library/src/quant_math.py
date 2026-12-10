"""
Quant Trading Math Library (Offline Experiment)
Implements quantitative trading math formulas and generates visual strategy architecture
using the vendor diagram skill tools.
"""

import math
from vendor.seleniumbase_seleniumbase.skill_diagram import text_to_diagram


def calculate_sharpe_ratio(returns: list[float], risk_free_rate: float = 0.0) -> float:
    """Calculate the annualized or period Sharpe Ratio given a series of returns."""
    if not returns or len(returns) < 2:
        return 0.0
    mean_return = sum(returns) / len(returns)
    excess_returns = [r - risk_free_rate for r in returns]
    mean_excess = sum(excess_returns) / len(excess_returns)
    
    variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
    std_dev = math.sqrt(variance) if variance > 0 else 0.0
    
    if std_dev == 0.0:
        return 0.0
    return mean_excess / std_dev


def calculate_max_drawdown(prices: list[float]) -> float:
    """Calculate the maximum drawdown from a sequence of asset prices."""
    if not prices or len(prices) < 2:
        return 0.0
    peak = prices[0]
    max_dd = 0.0
    for price in prices:
        if price > peak:
            peak = price
        drawdown = (peak - price) / peak if peak > 0 else 0.0
        if drawdown > max_dd:
            max_dd = drawdown
    return max_dd


def calculate_position_size(account_size: float, risk_per_trade_pct: float, entry_price: float, stop_loss_price: float) -> int:
    """Calculate fixed-fractional risk position size (number of shares/units)."""
    if entry_price <= 0 or stop_loss_price <= 0 or entry_price <= stop_loss_price:
        return 0
    risk_amount = account_size * (risk_per_trade_pct / 100.0)
    risk_per_share = entry_price - stop_loss_price
    if risk_per_share <= 0:
        return 0
    shares = int(risk_amount / risk_per_share)
    return max(0, shares)


class QuantStrategyVisualizer:
    """Generates Mermaid architecture diagrams for quantitative strategies using vendor skill."""
    
    @staticmethod
    def generate_strategy_diagram(strategy_name: str, indicators: list[str]) -> str:
        """Uses text_to_diagram from seleniumbase skill to render quant workflow diagram source."""
        ind_list = ", ".join(indicators)
        description = f"Quant Strategy {strategy_name} with indicators {ind_list}"
        mermaid_src = text_to_diagram(description)
        return mermaid_src
