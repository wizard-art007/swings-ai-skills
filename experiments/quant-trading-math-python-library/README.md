# Quant Trading Math Python Library

An offline experimental Python library implementing core quantitative trading math formulas and strategy risk analysis, inspired by open-source quant mathematics repositories.

## Features
- **Sharpe Ratio Calculation**: Evaluates risk-adjusted returns against a customizable risk-free rate.
- **Maximum Drawdown**: Measures peak-to-trough historical asset declines.
- **Position Sizing**: Computes fixed-fractional risk sizing based on account balance, entry price, and stop loss.
- **Strategy Visualizer**: Integrates vendor skills (`from vendor.seleniumbase_seleniumbase.skill_diagram import text_to_diagram`) to generate Mermaid diagram representations for quant strategy execution pipelines.

## Skill Integration
This project imports and utilizes `text_to_diagram` from `vendor.seleniumbase_seleniumbase.skill_diagram` to automatically generate visual architecture flowcharts for quantitative trading strategies.

## How to Run
Run pytest offline:
```bash
pytest tests/
```

## What Was Learned
- Implementing deterministic financial calculations (Sharpe, Drawdown, Position sizing) ensures robust offline risk modeling.
- Reusing existing vendor skill tools (like Mermaid diagram generation) enables rapid architectural visualization without writing diagram parsing logic from scratch.
